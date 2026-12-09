"""Kayıt tanımı (docs/KAYIT_TANIMI.md, editör kararı 9 Aralık 2026): tekillik anahtarı, çelişki, mükerrer oranı,
künye sayımı, hedefler ve iklim sayımı."""
import csv
import gzip
import json
from datetime import date
from pathlib import Path

import pytest

from app import iklim_katmani as ik
from app import kayit
from app import target_progress as tp

ROOT = Path(__file__).resolve().parents[1]
duckdb = pytest.importorskip("duckdb")


def _db():
    from app.cost_discovery import DDL as CDDL
    from app.knowledge import DDL as KDDL
    from app.pdf_tables import VERIFY_DDL
    db = duckdb.connect()
    for ddl in (KDDL, VERIFY_DDL, CDDL):
        db.execute(ddl)
    db.execute("CREATE TABLE indicator_observations (identity VARCHAR, metric VARCHAR, region VARCHAR, period VARCHAR, payload JSON)")
    return db


def _obs(db, ident, source, value, unit="t", region="Şanlıurfa", subject="wheat", period="2020", metric="crop_production"):
    db.execute("INSERT INTO indicator_observations VALUES (?, ?, ?, ?, ?)", [ident, metric, region, period, json.dumps(
        {"metric": metric, "subject": subject, "region": region, "period": period, "unit": unit, "value": value, "source": source})])


def test_key_has_source_and_ignores_value_unit_and_spelling():
    a = kayit.anahtar("https://www.fao.org/faostat/x", "Şanlıurfa", "Wheat", "2020", "crop_production")
    b = kayit.anahtar("https://data.fao.org/y", "ŞANLIURFA", "wheat", "2020", "Crop_Production")
    assert a == b and a[0] == "fao.org" and a[1] == "şanlıurfa"
    assert a != kayit.anahtar("https://biruni.tuik.gov.tr/medas", "Şanlıurfa", "wheat", "2020", "crop_production")  # kaynak farklı
    assert a != kayit.anahtar("https://fao.org/x", "Şanlıurfa", "wheat", "2021", "crop_production")  # dönem farklı
    assert kayit.anahtar("x", "Türkiye", "a", "2020", "m") == kayit.anahtar("x", "turkey", "a", "2020", "m")  # depodaki il/ülke takma adları


def test_same_key_same_value_is_duplicate_and_different_value_is_conflict_one_record():
    db = _db()
    _obs(db, "1", "https://fao.org/a", "100", unit="t")
    _obs(db, "2", "https://fao.org/b", "100.0", unit="1000 t")  # aynı anahtar, aynı değer (birim anahtarda değil): mükerrer
    _obs(db, "3", "https://fao.org/c", "250")  # aynı anahtar, farklı değer: çelişkili
    _obs(db, "4", "https://tuik.gov.tr/a", "100")  # başka kaynak: ayrı kayıt
    _obs(db, "5", "https://fao.org/d", "", period="2021")  # değeri olmayan satır kayıt değil
    s = kayit.summarize(db)
    t = s["tablo_bazında"]["indicator_observations"]
    assert (t["satır"], t["tekil"], t["mükerrer"], t["çelişkili anahtar"]) == (4, 2, 2, 1)
    assert s["çelişkili_anahtar"] == 1 and s["çelişkiler"][0]["değerler"] == ["100", "250"]
    assert s["mükerrer_oranı"] == 50.0


def test_duplicate_rate_spans_record_tables_and_skips_engine_outputs():
    db = _db()
    k = "INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)"
    dev = {"title": "Haber", "region": "ABD"}
    db.execute(k, ["development", "a", "1", json.dumps(dev), '["https://x.org/a"]', "intake", "2026-12-01"])
    db.execute(k, ["development", "b", "1", json.dumps(dev), '["https://x.org/b"]', "intake", "2026-12-01"])  # aynı kaynak, aynı başlık
    db.execute(k, ["source_reliability", "s1", "1", json.dumps({"source": "x.org"}), "[]", "system", "2026-12-01"])  # motor çıktısı
    db.execute(k, ["source_reliability", "s2", "1", json.dumps({"source": "x.org"}), "[]", "system", "2026-12-01"])
    db.execute(k, ["editor_correction", "e1", "1", json.dumps({"target": "t"}), "[]", "editor", "2026-12-01"])  # karar, ölçüm değil
    _obs(db, "1", "https://fao.org/a", "1")
    _obs(db, "2", "https://fao.org/b", "1")
    db.execute("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, status, "
               "first_seen, last_seen) VALUES ('https://b/y.pdf','İl','Kars (il)','wheat','total_cost','m','2026','9','TL/kg','r','aday','t','t'), "
               "('https://b/y.pdf','İl','Kars (il)','wheat','total_cost','m','2026','9','TL/da','r','aday','t','t'), "
               "('https://b/z.pdf','İl','Kars (il)','wheat','total_cost','m','2026','',   'TL/da','r','aday','t','t')")  # değersiz satır sayılmaz
    s = kayit.summarize(db)
    assert s["tablo_bazında"]["knowledge_entries"]["satır"] == 2 and s["tablo_bazında"]["knowledge_entries"]["mükerrer"] == 1
    assert s["tablo_bazında"]["cost_observations"]["satır"] == 2 and s["tablo_bazında"]["cost_observations"]["mükerrer"] == 1
    assert s["satır"] == 6 and s["mükerrer"] == 3 and s["mükerrer_oranı"] == 50.0
    m = tp.measure(db, date(2026, 12, 8))["metrics"]
    assert m["duplicate_rate"] == 50.0 and "duplicate_rate_eski_yontem" in m  # eski ad çalışmaya devam eder
    assert m["duplicate_detail"]["çelişkili_anahtar"] == 0


def test_large_tables_use_sql_grouping_with_product_code():
    from app.official_tables import MEDAS_DDL
    db = _db()
    db.execute(MEDAS_DDL)
    ins = "INSERT INTO regional_statistics VALUES ('TÜİK MEDAS','g','crop_yield','Verim','Kg/Dekar',?,?,?, 'Adana',?,'2020',?,'sha')"
    db.execute(ins, ["01.1", "Buğday", None, "1", "300"])
    db.execute(ins, ["01.2", "Arpa", None, "1", "280"])  # ürün adı boş ama kod farklı: ayrı kayıt, çelişki değil
    db.execute(ins, ["01.1", "Buğday", None, "99", "310"])  # aynı il adı ve ürün kodu, farklı değer: çelişkili
    s = kayit.summarize(db)
    t = s["tablo_bazında"]["regional_statistics"]
    assert (t["satır"], t["tekil"], t["çelişkili anahtar"]) == (3, 2, 1)
    assert s["çelişkiler"][0]["tablo"] == "regional_statistics"


def test_livestock_records_counted_from_unique_keys():
    db = _db()
    _obs(db, "1", "https://fao.org/a", "5", subject="cattle", metric="head")
    _obs(db, "2", "https://fao.org/a", "5", subject="cattle", metric="head")  # mükerrer
    _obs(db, "3", "https://fao.org/a", "5", subject="sheep", metric="head")
    _obs(db, "4", "https://fao.org/a", "5", subject="wheat", metric="head")
    assert kayit.summarize(db)["hayvancılık_kaydı"] == 2


def test_persistent_link_and_citation_rules():
    assert kayit.persistent_link({"doi": "10.1000/xyz123"}, []) == "doi:10.1000/xyz123"
    assert kayit.persistent_link({}, ["https://doi.org/10.24925/turjaf.v6i10.1339-1346.1825"]).startswith("doi:10.24925/")
    assert kayit.stable_url("https://dergipark.org.tr/en/download/article-file/1161694")
    assert not kayit.stable_url("https://x.org")  # ana sayfa
    assert not kayit.stable_url("http://x.org/a")  # https değil
    assert not kayit.stable_url("https://x.org/search?q=buğday")  # arama sayfası
    assert not kayit.stable_url("https://x.org/a?session=1")
    assert kayit.persistent_link({}, ["https://x.org"]) is None
    full = {"title": "T", "year": 2020, "citation": "Yazar (2020)"}
    assert kayit.kunye_durumu("research", full, ["https://doi.org/10.1/x"]) == (True, [])
    assert kayit.kunye_durumu("research", {**full, "authors": ["A"], "venue": "Dergi", "citation": ""}, ["https://doi.org/10.1/x"])[0]
    ok, missing = kayit.kunye_durumu("research", {"title": "T"}, ["https://x.org"])
    assert not ok and missing == ["yıl", "atıf", "kalıcı bağlantı"]
    assert kayit.kunye_durumu("research", {**full, "year": "yakında"}, ["https://doi.org/10.1/x"])[1] == ["yıl"]
    tech = {"name": "Damla", "description": "d", "countries": ["İsrail"], "stage": "ticari"}
    assert kayit.kunye_durumu("technology", tech, ["https://x.org/damla"])[0]
    assert kayit.kunye_durumu("technology", {**tech, "countries": []}, ["https://x.org/damla"])[1] == ["countries"]


def test_incomplete_entries_reported_as_eksik_kunye_not_counted():
    db = _db()
    k = "INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)"
    good = {"title": "A", "year": 2021, "citation": "X (2021)"}
    db.execute(k, ["research", "r1", "1", json.dumps(good), '["https://doi.org/10.1/a"]', "curated", "2026-12-01"])
    db.execute(k, ["research", "r2", "1", json.dumps({"title": "B", "year": 2021}), '["https://doi.org/10.1/b"]', "science", "2026-12-01"])
    db.execute(k, ["research", "r3", "1", json.dumps({**good, "title": "C"}), '["https://x.org"]', "curated", "2026-12-01"])
    db.execute(k, ["technology", "t1", "1", json.dumps({"name": "Damla"}), '["https://x.org/damla"]', "curated", "2026-12-01"])
    m = tp.measure(db, date(2026, 12, 8))["metrics"]
    assert m["scientific_publications"] == 1 and m["scientific_publications_eksik_kunye"] == 2
    assert m["technology_records"] == 0 and m["technology_records_eksik_kunye"] == 1
    assert m["eksik_kunye_nedenleri"]["research"] == {"atıf": 1, "kalıcı bağlantı": 1}
    out = tp.render({"day": "2026-12-08", "rule": "r", "status_counts": {}, "metrics": m, "targets": [], "not_measured": []})
    assert "Eksik künye (sayılmaz): bilimsel yayın 2, teknoloji 1" in out and "Kayıt tanımı (anahtar:" in out


def test_render_survives_old_report_without_record_fields():
    out = tp.render({"day": "2026-12-08", "rule": "r", "status_counts": {}, "metrics": {}, "targets": [], "not_measured": []})
    assert "Kayıt tanımı (anahtar:" not in out


def _cand(i, source, value, unit="t", table="indicator_observations"):
    return {"table": table, "id": i, "type": "sayı", "url": source, "value": value, "unit": unit, "origin": "dış kaynak",
            "checks": {"erişim": "geçti", "içerik": "geçti", "köken": "geçti", "mükerrerlik": tp.NOT_CHECKED},
            "dedup": [("kayıt", *tp.kayit_anahtari(source, "Adana", "wheat", "2020", "crop_production"))]}


def test_audit_flags_conflict_keeps_both_counts_one():
    c = [_cand("a", "https://fao.org/1", "100"), _cand("b", "https://fao.org/2", "200"), _cand("c", "https://fao.org/3", "100.00"),
         _cand("d", "https://tuik.gov.tr/1", "100")]
    tp.audit_duplicates(c)
    by = {x["id"]: x["checks"]["mükerrerlik"] for x in c}
    assert by["a"] == "geçti" and by["d"] == "geçti"  # temsilci ve başka kaynak: ikisi birer kayıt
    assert by["b"].startswith("kaldı: mükerrer, çelişkili")  # çelişkili: iki satır saklı, tek kayıt
    assert by["c"].startswith("kaldı: mükerrer (")  # aynı değer: salt mükerrer
    assert c[0]["çelişki"] and c[1]["çelişki"] and "çelişki" not in c[3]
    cl = tp.conflict_list(c)
    assert len(cl) == 1 and [r["değer"] for r in cl[0]["satırlar"]] == ["100", "200"] and cl[0]["satırlar"][0]["temsilci"]
    s = tp.audit_summary(c)
    assert s["ilk_kalma_nedeni"]["mükerrerlik: kaldı: mükerrer, çelişkili"] == 1
    assert s["ilk_kalma_nedeni"]["mükerrerlik: kaldı: mükerrer"] == 1
    rep = {"archive_sha256": "0" * 64, "network": False, "summary": s, "conflicts": cl,
           "strict_g3": {"doğrulandı (A2, eski kural)": 0, "katı G3": 0, "K1 kökeni tek kalan": 0, "köken dağılımı": {}},
           "counting": {}, "editor_approved": 0, "frost_k2": {}, "approval_pace": None, "g3_analysis": None}
    assert "Çelişkili kayıt (aynı anahtar, farklı değer; tek kayıt sayılır): 1 anahtar" in tp.render_audit(rep)


def test_audit_report_contains_conflicts(tmp_path):
    path = tmp_path / "a.duckdb"
    db = duckdb.connect(str(path))
    db.execute("CREATE TABLE indicator_observations (identity VARCHAR, metric VARCHAR, region VARCHAR, period VARCHAR, payload JSON)")
    _obs(db, "i1", "https://fao.org/a", "100")
    _obs(db, "i2", "https://fao.org/b", "300")
    db.close()
    rep, cands = tp.audit(path, network=False)
    assert len(rep["conflicts"]) == 1 and {r["değer"] for r in rep["conflicts"][0]["satırlar"]} == {"100", "300"}
    assert sum(1 for c in cands if c["checks"]["mükerrerlik"] == "geçti") == 1  # tek kayıt


def test_targets_json_has_directive_targets():
    t = {m["id"]: m for m in json.loads((ROOT / "config/targets.json").read_text(encoding="utf-8"))["metrics"]}
    assert max(t["duplicate_rate"]["targets"].values()) < 1  # direktif: %1'in altı (percent_max: değer ≤ hedef)
    assert t["duplicate_rate"]["targets"] == {"2027-01-07": 0.99}
    assert t["livestock_records"]["targets"] == {"2027-03-07": 500} and t["livestock_records"]["kind"] == "count"
    assert t["technology_records"]["targets"]["2027-03-07"] == 250
    assert t["feasibility_studies"]["targets"]["2027-06-07"] == 25
    for k in ("livestock_records", "technology_records", "duplicate_rate", "scientific_publications"):
        assert "KAYIT_TANIMI" in t[k]["note"]


def _read(name):
    with gzip.open(ROOT / "datasets/iklim" / name, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_climate_key_has_source_counts_measured_aggregates_not_fixed_thresholds():
    rows = _read("agera5_il_yillik.csv.gz")
    keys = ik.kayit_anahtarlari(rows)
    assert all(k[0] == "copernicus-agera5" for k in keys)  # kaynak anahtarın başında
    assert {k[4] for k in keys} == set(ik.GOSTERGELER) and not {k[4] for k in keys} & set(ik.KAYIT_SAYILMAYAN)
    assert {"don_gunu_tmin_lt0", "tmean_ort_c", "yagis_toplam_mm"} <= set(ik.GOSTERGELER)  # ölçülmüş günlük değerlerin toplulaştırması sayılır
    assert len(keys) == len(set(keys)) == 81 * 11 * len(ik.GOSTERGELER)
    monthly = ik.kayit_anahtarlari(_read("agera5_il_aylik.csv.gz"))
    assert len(monthly) == len(set(monthly)) == 81 * 132 * len(ik.GOSTERGELER)
    # kaynak farklıysa aynı il × yıl × gösterge ayrı kayıttır
    other = [{**rows[0], "kaynak_id": "nasa-power"}]
    assert ik.kayit_anahtarlari(rows[:1])[0] != ik.kayit_anahtarlari(other)[0]
    # değersiz hücre kayıt değildir
    assert len(ik.kayit_anahtarlari([{**rows[0], "tmean_ort_c": ""}])) == len(ik.GOSTERGELER) - 1


def test_climate_manifest_matches_key_counts():
    m = json.loads((ROOT / "datasets/iklim/agera5_manifest.json").read_text(encoding="utf-8"))
    assert m["kayit_sayisi_yillik"] == len(ik.kayit_anahtarlari(_read("agera5_il_yillik.csv.gz")))
    assert m["kayit_sayisi_aylik"] == len(ik.kayit_anahtarlari(_read("agera5_il_aylik.csv.gz")))
    assert m["kayit_anahtari"] == ik.KAYIT_ANAHTARI and m["kayit_kurali"].startswith("kayıt = kaynak + il + gösterge + yıl")
