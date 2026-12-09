"""Madde 10 (9 Aralık 2026): aday kayıtların dört yönlü denetimi (app/target_progress.py audit)."""
import io
import json
import zipfile

import pytest
from datetime import date

from app import robots_gate
from app import target_progress as tp
from app.open_data import FAO_BULK

DEV = "https://news.example/a"
DEV2 = "https://mirror.example/a"
CSV = "https://data.example/cost.csv"
FAO = "https://www.fao.org/faostat/en/#data/QCL?area=223&item=15&year=2020"


def _archive(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    path = tmp_path / "a.duckdb"
    db = duckdb.connect(str(path))
    db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, "
               "origin VARCHAR, recorded DATE)")
    rows = [("development", "d1", "x", {"title": "Wheat harvest hits record in Kansas"}, [DEV], "intake"),
            ("development", "d2", "x", {"title": "Wheat harvest hits record in Kansas"}, [DEV2], "intake"),  # aynı haber
            ("source_reliability", "s1", "x", {"source": "news.example", "fetch": "ok"}, [], "system"),
            ("institutional_gap", "g1", "x", {"title": "Türkiye karşılığı bulunamadı"}, [DEV], "system"),
            ("editor_correction", "e1", "x", {"note": "düzeltme"}, [DEV], "editor")]  # editör onaylı: aday değil
    for kind, key, dg, p, s, o in rows:
        db.execute("INSERT INTO knowledge_entries VALUES (?, ?, ?, ?, ?, ?, DATE '2026-12-08')",
                   [kind, key, dg, json.dumps(p), json.dumps(s), o])
    db.execute("CREATE TABLE indicator_observations (identity VARCHAR, metric VARCHAR, region VARCHAR, period VARCHAR, payload JSON)")
    for ident, src, rec in (("i1", FAO, "FAOSTAT QCL area=223 item=15 element=5510 year=2020"),
                            ("i2", "https://veriportali.tuik.gov.tr/tr/statistical-themes", "TD 6.1_2 satır 1")):
        db.execute("INSERT INTO indicator_observations VALUES (?, 'crop_production', 'Türkiye', '2020', ?)",
                   [ident, json.dumps({"metric": "crop_production", "subject": "wheat", "region": "Türkiye", "period": "2020",
                                       "unit": "t", "value": "20500000", "source": src, "source_record": rec})])
    db.execute("CREATE TABLE cost_observations (source VARCHAR, institution VARCHAR, region VARCHAR, product VARCHAR, item VARCHAR, "
               "label VARCHAR, period VARCHAR, value VARCHAR, unit VARCHAR, record VARCHAR, status VARCHAR)")
    db.execute(f"INSERT INTO cost_observations VALUES ('{CSV}', 'X', 'ABD', 'cotton', 'total_cost', 'Total', '2017', '723.42', "
               "'usd/acre', 'r', 'aday'), ('https://data.example/gone.pdf', 'X', 'ABD', 'corn', 'total_cost', 'Total', '2018', "
               "'1.5', 'usd/acre', 'r', 'reddedildi')")
    db.execute("CREATE TABLE turkey_candidates (gap_id VARCHAR, url VARCHAR, title VARCHAR)")
    db.execute("INSERT INTO turkey_candidates VALUES ('g1', 'https://blocked.example/p', 'Bir sayfa'), "
               "('g2', 'https://blocked.example/p', 'Bir sayfa'), ('g3', 'https://down.example/x', 'Başka')")
    db.execute("CREATE TABLE cross_verifications (key VARCHAR, domain VARCHAR, metric VARCHAR, subject VARCHAR, region VARCHAR, "
               "period VARCHAR, unit VARCHAR, value VARCHAR, status VARCHAR, origins JSON)")
    db.execute("""INSERT INTO cross_verifications VALUES
        ('k1', 'indicator', 'm', 'wheat', 'türkiye', '2020', 't', '1', 'doğrulandı', '["TÜİK", "USDA FAS (ataşe tahmini)"]'),
        ('k2', 'indicator', 'm', 'wheat', 'türkiye', '2021', 't', '1', 'doğrulandı', '["IGC", "USDA FAS (ataşe tahmini)"]'),
        ('k3', 'indicator', 'm', 'wheat', 'türkiye', '2022', 't', '1', 'aktarım tutarlılığı', '["TÜİK"]')""")
    db.close()
    return path


def _bulk():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("Production_Crops_Livestock_E_All_Data_(Normalized).csv",
                   '"Area Code","Item Code","Element Code","Year","Unit","Value"\n"223","15","5510","2020","t","20500000"\n')
    return buf.getvalue()


def _fetch(url):
    if url.endswith("/robots.txt"):
        if "blocked.example" in url:
            return 200, b"User-agent: *\nDisallow: /\n", "text/plain"
        return 404, b"", ""
    pages = {DEV: (200, b"<html><h1>Wheat harvest hits record in Kansas</h1></html>", "text/html"),
             DEV2: (200, b"<html>bambaska bir sayfa</html>", "text/html"),
             CSV: (200, b'"Item","Year","Value"\n"Total",2017,723.42\n', "text/csv"),
             FAO_BULK: (200, _bulk(), "application/zip"),
             "https://veriportali.tuik.gov.tr/tr/statistical-themes": (200, b"<html>portal</html>", "text/html")}
    return pages.get(url, (None, b"timeout", ""))


def test_candidates_equal_reported_aday(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    db = duckdb.connect(str(_archive(tmp_path)), read_only=True)
    cands = tp.candidates(db)
    assert len(cands) == tp.measure(db)["status_counts"]["aday"] == 10  # 4 bilgi + 2 gösterge + 1 maliyet + 3 arama sonucu
    assert not any(c["id"].startswith("editor_correction") for c in cands)  # editör onaylı aday değildir
    assert not any("gone.pdf" in c["id"] for c in cands)  # reddedilen maliyet sayılmaz


def test_offline_audit_never_passes_and_engine_output_fails_origin(tmp_path):
    rep, cands = tp.audit(_archive(tmp_path), network=False)
    assert rep["summary"]["geçti"] == 0  # ağ denetimi yapılmadan hiçbir kayıt geçti sayılmaz
    by = {c["id"]: c["checks"] for c in cands}
    assert by["source_reliability|s1"]["köken"].startswith("kaldı: motor çıktısı")
    assert by["institutional_gap|g1"]["köken"].startswith("kaldı: motor çıktısı")
    assert by["development|d1"]["erişim"] == tp.NOT_CHECKED


def test_network_audit_counts_each_failure_separately(tmp_path):
    robots_gate.clear()
    rep, cands = tp.audit(_archive(tmp_path), network=True, fetch=_fetch, delay=0, cache=str(tmp_path / "c.json"), log=lambda *_: None)
    by = {c["id"]: c["checks"] for c in cands}
    assert by["development|d1"] == {"köken": "geçti", "mükerrerlik": "geçti", "erişim": "geçti", "içerik": "geçti: başlık sayfada"}
    assert by["development|d2"]["mükerrerlik"].startswith("kaldı: mükerrer")  # aynı haber başka adreste: tek kayıt
    # Kayıt tanımı (9 Aralık 2026): anahtar kaynağı içerir. FAOSTAT ile TÜİK aynı sayıyı yayımlasa da iki ayrı kaynaktır: iki kayıt
    fao = next(v for k, v in by.items() if k == "i1")
    assert fao["içerik"].startswith("geçti: FAOSTAT") and fao["mükerrerlik"] == "geçti"
    assert by["i2"]["mükerrerlik"] == "geçti"
    assert by["i2"]["içerik"].startswith("geçti: depodaki TÜİK tablo gözlemiyle")  # config/official_tables.json
    cost = next(v for k, v in by.items() if k.startswith(CSV))
    assert cost["içerik"] == "geçti: CSV satırında dönem ve değer"
    assert by["g1|https://blocked.example/p"]["erişim"] == "denetlenemedi: robots.txt izin vermedi"  # aşılmaz
    assert by["g3|https://down.example/x"]["erişim"] == "kaldı: erişilemedi"
    s = rep["summary"]
    assert s["geçti"] == 4 and s["toplam"] == 10 and s["kaldı"] == 6  # i2 (TÜİK) artık FAOSTAT'ın mükerreri değil: ayrı kaynak
    assert json.loads((tmp_path / "c.json").read_text(encoding="utf-8"))  # önbellek yazıldı (kaldığı yerden sürer)


def test_max_urls_leaves_rest_unchecked_not_passed(tmp_path):
    robots_gate.clear()
    rep, cands = tp.audit(_archive(tmp_path), network=True, fetch=_fetch, delay=0, max_urls=1, log=lambda *_: None)
    assert sum(c["checks"]["erişim"] == tp.NOT_CHECKED for c in cands) >= 5
    assert rep["summary"]["geçti"] <= 1


def test_strict_g3_excludes_own_origin():
    duckdb = pytest.importorskip("duckdb")
    db = duckdb.connect()
    db.execute("CREATE TABLE cross_verifications (status VARCHAR, origins JSON, region VARCHAR)")
    db.execute("""INSERT INTO cross_verifications VALUES ('doğrulandı', '["TÜİK", "USDA FAS (ataşe tahmini)"]', 'türkiye'),
                  ('doğrulandı', '["IGC", "USDA FAS (ataşe tahmini)"]', 'türkiye'), ('çelişkili', '["IGC", "USDA"]', 'türkiye')""")
    g = tp.strict_g3(db)
    # editör kararı: USDA FAS ataşe tahmini öngörüdür → IGC + USDA FAS da katı G3 değildir
    assert g["doğrulandı (A2, eski kural)"] == 2 and g["katı G3"] == 0 and g["K1 kökeni tek kalan"] == 2
    g2 = tp.strict_g3(db, exclude_forecast=False)
    assert g2["katı G3"] == 1


def test_number_and_title_matching():
    assert tp.number_in_text("7101.800000", "x 7.101,80 y") and tp.number_in_text("2.72", "yem 2,72 TL")
    assert not tp.number_in_text("12", "123") and not tp.number_in_text("230", "1230")
    assert tp.number_in_text("2457845", "2.457.845 ton")
    assert tp.title_in_text("İzmir'de Pamuk Hasadı Başladı...", "<p>izmir'de pamuk hasadı başladı bugün</p>")
    assert not tp.title_in_text("Wheat harvest record", "corn prices fall")


def test_counting_turkey_numeric_only():
    cands = [
        {"table": "indicator_observations", "id": "tr", "type": "sayı", "url": "https://www.fao.org/x", "region": "Türkiye",
         "metric": "crop_yield", "subject": "wheat", "origin": "dış kaynak", "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "indicator_observations", "id": "eg", "type": "sayı", "url": "https://www.fao.org/y", "region": "Mısır",
         "metric": "crop_yield", "subject": "wheat", "origin": "dış kaynak", "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "cost_observations", "id": "us", "type": "sayı", "url": "https://www.ers.usda.gov/z.csv", "region": "ABD",
         "origin": "dış kaynak", "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "knowledge_entries", "id": "development|n", "type": "development", "url": "https://news/x",
         "region": "Türkiye", "origin": "dış kaynak", "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "cost_observations", "id": "adana", "type": "sayı", "url": "https://www.bloomberght.com/x",
         "region": "Adana (il)", "label": "brüt üretim maliyeti", "origin": "dış kaynak",
         "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "cost_observations", "id": "dp", "type": "sayı", "url": "https://dergipark.org.tr/x", "region": "belirtilmedi",
         "origin": "dış kaynak", "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "cost_observations", "id": "usk", "type": "sayı", "url": "https://ulusalsutkonseyi.org.tr/OCAK-2026-MALIYET.pdf",
         "region": "belirtilmedi", "item": "feed", "label": "KARMA YEM", "origin": "dış kaynak",
         "checks": {k: "geçti" for k in tp.CHECKS}},
        {"table": "indicator_observations", "id": "fail", "type": "sayı", "url": "https://www.fao.org/q", "region": "Türkiye",
         "origin": "dış kaynak", "checks": {**{k: "geçti" for k in tp.CHECKS}, "içerik": "kaldı: değer kaynakta bulunamadı"}},
    ]
    out = tp.counting(cands)
    assert out["sayılan (5.000 hedefi: Türkiye, sayısal, kaynakla doğrulanmış)"] == 3  # tr, adana, usk
    assert out["dünya karşılaştırması"] == 2  # Mısır FAOSTAT, ABD USDA
    assert out["sinyal (haber/arama sonucu)"] == 1  # haber başlığı
    assert out["kapsam belirlenmedi"] == 1
    assert out["dört denetimi geçmeyen"] == 1
    chains = out["Türkiye sorununa katkı (sayılanlar)"]
    assert chains[tp.CHAIN_CLIMATE] == 2 and chains[tp.CHAIN_LIVESTOCK] == 1


def test_gap_entries_robots_tepge_first():
    cands = [
        {"table": "turkey_candidates", "id": "a", "url": "https://www.example.nz/a",
         "checks": {"erişim": "denetlenemedi: robots.txt izin vermedi"}},
        {"table": "cost_observations", "id": "b", "url": "https://arastirma.tarimorman.gov.tr/tepge/x.pdf",
         "checks": {"erişim": "denetlenemedi: robots.txt izin vermedi"}},
        {"table": "cost_observations", "id": "c", "url": "https://ok.example/x", "checks": {"erişim": "geçti"}},
    ]
    gaps = tp.gap_entries(cands)
    assert [g["alan_adı"] for g in gaps] == ["arastirma.tarimorman.gov.tr", "www.example.nz"]
    assert gaps[0]["öncelik"] == 1 and "elle indirme" in gaps[0]["izlenecek_yol"]


def test_frost_k2_only_editor_first_line():
    comments = ["**Grup visne-01** (10 kayıt)\nk2-kabul: grup:sahte",  # ilk satır değil: karar değil
                "k2-kabul: grup:armut-01\n...", "k2-kabul: `il|ilce|urun`", "k2-ret: grup:armut-02 neden",
                "k2-kabul: grup:armut-03", "k2-ret: grup:armut-03 sonradan ret"]
    ok, no = tp.frost_k2_accepted(comments)
    assert ok == ["grup:armut-01", "il|ilce|urun"] and "grup:armut-03" in no


def test_official_tables_local_check(tmp_path):
    path = tmp_path / "o.json"
    path.write_text(json.dumps({"files": [{"sheet": "TD 6.1_2", "sha256": "abc123def456789"}], "observations": [
        {"metric": "crop_production", "subject": "apple", "period": "2001", "unit": "t", "value": "2450000",
         "source_record": "TD 6.1_2 (SHA-256 abc123def456), satır 6"}]}), encoding="utf-8")
    c = {"url": "https://veriportali.tuik.gov.tr/tr/statistical-themes", "locator": "TD 6.1_2 (SHA-256 abc), satır 6",
         "metric": "crop_production", "subject": "apple", "period": "2001", "unit": "t", "value": "2450000",
         "checks": {}}
    bad = {**c, "value": "1", "checks": {}}
    tp.check_official_tables([c, bad], path)
    assert c["checks"]["içerik"].startswith("geçti: depodaki TÜİK tablo gözlemiyle")
    assert bad["checks"]["içerik"].startswith("kaldı")


def test_non_primary_cost_not_counted():
    c = {"table": "cost_observations", "id": "adana", "type": "sayı", "url": "https://www.bloomberght.com/x",
         "region": "Adana (il)", "label": "brüt üretim maliyeti", "origin": "dış kaynak",
         "method": "birlik/oda hesabı, resmî değil (Adana Çiftçiler Birliği basın açıklaması; Bloomberg HT haber aktarımı)",
         "checks": {k: "geçti" for k in tp.CHECKS}}
    out = tp.counting([c])
    assert out["birincil belge değil (haber aktarımı; sayılmaz)"] == 1
    assert out["sayılan (5.000 hedefi: Türkiye, sayısal, kaynakla doğrulanmış)"] == 0


def _pace_db(tmp_path, editor_days, cmp_days=(), ke_audit=0, decisions=0):
    duckdb = pytest.importorskip("duckdb")
    db = duckdb.connect(str(tmp_path / "p.duckdb"))
    db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, "
               "origin VARCHAR, recorded DATE)")
    for i, d in enumerate(editor_days):
        db.execute("INSERT INTO knowledge_entries VALUES ('editor_correction', ?, 'x', '{}', '[]', 'editor', ?)", [f"e{i}", d])
    db.execute("CREATE TABLE audit_results (issue INTEGER, week VARCHAR, item_key VARCHAR, source_table VARCHAR, "
               "verdict VARCHAR, recorded_at TIMESTAMP)")
    for i, d in enumerate(cmp_days):
        db.execute("INSERT INTO audit_results VALUES (1, 'w', ?, 'comparisons', 'doğru', ?)", [f"c{i}|d", d])
    for i in range(ke_audit):
        db.execute("INSERT INTO audit_results VALUES (1, 'w', ?, 'knowledge_entries', 'doğru', TIMESTAMP '2026-12-08')", [f"k{i}"])
    db.execute("CREATE TABLE decisions (key VARCHAR, verdict VARCHAR, decided_at TIMESTAMP)")
    for i in range(decisions):
        db.execute("INSERT INTO decisions VALUES (?, 'doğru', TIMESTAMP '2026-12-08')", [f"d{i}"])
    return db


def test_approval_pace_short_history_no_weekly_rate(tmp_path):
    db = _pace_db(tmp_path, ["2026-12-06", "2026-12-07", "2026-12-08"], cmp_days=["2026-12-08"], ke_audit=2, decisions=3)
    p = tp.editor_approval_pace(db, today=date(2026, 12, 9), frost_k2=0)
    assert p["son 7 günde editör onayı (700 tanımı, tekil)"] == 4  # 3 editör + 1 karşılaştırma
    assert p["ayrı satırlar (tüm zamanlar)"] == {"örneklem denetimi: bilgi kaydı 'doğru' (künye doğruluğu; sayılmaz)": 2,
                                                 "#170 editör kararları (A1 incelemesi; sayılmaz)": 3}
    assert p["verinin kapsadığı gün"] == 4 and p["ölçülen haftalık hız (son 7 gün)"] is None
    assert "yalnız 4 günü" in p["uyarı"]
    assert p["kalan gün"] == 29
    assert p["don K2 editör kabulü (#205, ayrı satır)"] == 0


def test_approval_pace_early_warning(tmp_path):
    db = _pace_db(tmp_path, ["2026-11-20"] + ["2026-12-08"] * 4)
    p = tp.editor_approval_pace(db, today=date(2026, 12, 9))
    assert p["verinin kapsadığı gün"] == 20 and p["ölçülen haftalık hız (son 7 gün)"] == 4
    assert p["uyarı"].startswith("ERKEN UYARI")
    assert "Onay hızı" in "\n".join(tp.render_pace(p))


def test_dergipark_cost_counted_as_turkey_separate_line():
    ok = {k: "geçti" for k in tp.CHECKS}
    cands = [{"table": "cost_observations", "id": f"dp{i}", "type": "sayı", "url": "https://dergipark.org.tr/x",
              "region": "belirtilmedi" if i else "makaledeki bölge", "institution": "DergiPark (hakemli makale)",
              "label": "Toplam masraf", "origin": "dış kaynak", "checks": dict(ok)} for i in range(2)]
    cands.append({"table": "cost_observations", "id": "usk", "type": "sayı", "url": "https://ulusalsutkonseyi.org.tr/x.pdf",
                  "region": "belirtilmedi", "institution": "Ulusal Süt Konseyi", "item": "feed", "label": "KARMA YEM",
                  "origin": "dış kaynak", "checks": dict(ok)})
    out = tp.counting(cands)
    assert out["sayılan (5.000 hedefi: Türkiye, sayısal, kaynakla doğrulanmış)"] == 3
    assert out["kapsam belirlenmedi"] == 0
    assert out["sayılanlar, kaynak grubuna göre"] == {"DergiPark makale maliyeti (editör kararı)": 2,
                                                       "USK (Ulusal Süt Konseyi)": 1}


def test_editor_approvals_deduplicated(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    db = duckdb.connect(str(tmp_path / "d.duckdb"))
    db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, "
               "origin VARCHAR, recorded DATE)")
    rows = [("editor_correction", "g1", "2026-12-07"), ("recommendation_outcome", "g1", "2026-12-08"),  # aynı eksik, iki tür
            ("editor_correction", "draft-g1", "2026-12-08"),  # draft kopyası
            ("editor_correction", "g2", "2026-12-07"), ("editor_correction", "g3", "2026-12-07")]
    for kind, key, d in rows:
        db.execute("INSERT INTO knowledge_entries VALUES (?, ?, ?, '{}', '[]', 'editor', ?)", [kind, key, kind + key, d])
    db.execute("INSERT INTO knowledge_entries VALUES ('recommendation_outcome', 'x', 'd', "
               "'{\"status\": \"öneri\", \"outcome\": \"öneri\"}', '[]', 'system', DATE '2026-12-08')")  # sistem önerisi onay değil
    assert tp.measure(db, date(2026, 12, 9))["status_counts"]["editör onaylı"] == 3  # g1, g2, g3
    assert tp.approval_key("draft-g1") == "g1"
    p = tp.editor_approval_pace(db, today=date(2026, 12, 9))
    assert p["toplam (700 tanımı, tekil, tüm zamanlar)"] == 3 and p["bugün editör onaylı (status_counts)"] == 3


def test_g3_analysis_does_not_change_strict_rule_and_counts_options(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    db = duckdb.connect(str(tmp_path / "g.duckdb"))
    db.execute("CREATE TABLE cross_verifications (key VARCHAR, status VARCHAR, publishers JSON, origins JSON, region VARCHAR, "
               "period VARCHAR, spread_pct DOUBLE)")
    ins = "INSERT INTO cross_verifications VALUES (?, 'doğrulandı', ?, ?, 'türkiye', ?, ?)"
    both = '["TÜİK", "USDA FAS (ataşe tahmini)"]'
    db.execute(ins, ["a", '["tuik.gov.tr", "usda.gov"]', both, "2020", 0.5])  # B'ye girer
    db.execute(ins, ["b", '["fao.org", "usda.gov"]', both, "2020", 3.0])  # tolerans dışı (genel %1)
    db.execute(ins, ["c", '["tuik.gov.tr", "usda.gov"]', both, "2099", 0.2])  # tamamlanmamış dönem
    db.execute(ins, ["d", '["igc.org", "usda.gov"]', '["IGC", "USDA FAS (ataşe tahmini)"]', "2020", 0.1])  # TÜİK dışı iki köken
    ga = tp.g3_analysis(db)
    assert ga["toplam (doğrulandı, A2)"] == 4
    assert ga["katı G3"] == 0 == tp.strict_g3(db)["katı G3"]  # kural değişmedi
    assert ga["koşul başına takılan"]["K-a"] == 3 and ga["koşul başına takılan"]["K-b"] == 4 and ga["koşul başına takılan"]["K-c"] == 1
    assert ga["tek koşul gevşetilirse"] == {"yalnız K-a gevşer": 0, "yalnız K-b gevşer": 1, "ikisi birden": 4}
    assert ga["öneri A (A2, G3'ten ayrı etiket)"] == 4
    assert ga["öneri B (A + tamamlanmış dönem + genel tolerans)"] == 2  # a ve d


def test_tuik_raw_manifest_matches_official_tables_and_schema(tmp_path):
    jsonschema = pytest.importorskip("jsonschema")
    from app import official_tables as ot
    root = ot.OUT.parent.parent
    manifest = json.loads((root / "datasets/official/tuik/manifest.json").read_text(encoding="utf-8"))
    schema = json.loads((root / "config/schemas/tuik_raw_manifest.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(manifest, schema)
    assert {f["sheet"]: f["sha256"] for f in manifest["files"]} == {f["sheet"]: f["sha256"] for f in ot.load()["files"]}
    rep = ot.verify_raw()
    assert not any(r["durum"].startswith("hata") for r in rep)


def test_add_raw_rejects_unknown_sha_and_verifies_known(tmp_path):
    from app import official_tables as ot
    raw = b"sentetik tablo"
    import hashlib
    sha = hashlib.sha256(raw).hexdigest()
    man = tmp_path / "manifest.json"
    man.write_text(json.dumps({"files": [{"file": "t.xls", "sheet": "TD X", "sha256": sha, "in_repo": False,
                                          "size_bytes": None}]}), encoding="utf-8")
    good, bad = tmp_path / "in.xls", tmp_path / "bad.xls"
    good.write_bytes(raw)
    bad.write_bytes(b"baska")
    rep = ot.add_raw([str(good), str(bad)], manifest=man, directory=tmp_path)
    assert rep[0]["durum"] == "eklendi: SHA manifestle aynı" and rep[1]["durum"].startswith("reddedildi")
    assert (tmp_path / "t.xls").read_bytes() == raw
    assert json.loads(man.read_text(encoding="utf-8"))["files"][0]["in_repo"] is True


def _raw_manifest(tmp_path, sha):
    man = tmp_path / "manifest.json"
    man.write_text(json.dumps({"files": [{"file": "t.xls", "sheet": "TD X", "sha256": sha, "source_url": "https://x",
                                          "in_repo": False, "size_bytes": None}]}), encoding="utf-8")
    return man


def test_verify_raw_reports_verified_when_sha_matches_config(tmp_path, monkeypatch):
    import hashlib
    from app import official_tables as ot
    raw = b"ayni dosya"
    sha = hashlib.sha256(raw).hexdigest()
    man = _raw_manifest(tmp_path, sha)
    (tmp_path / "t.xls").write_bytes(raw)
    monkeypatch.setattr(ot, "load", lambda: {"files": [{"sheet": "TD X", "sha256": sha}]})
    assert [r["durum"] for r in ot.verify_raw(manifest=man, directory=tmp_path)] == ["doğrulandı"]


def test_add_raw_new_version_keeps_old_record(tmp_path, monkeypatch):
    import hashlib
    from app import official_tables as ot
    old_sha = hashlib.sha256(b"eski").hexdigest()
    man = _raw_manifest(tmp_path, old_sha)
    new = tmp_path / "indirilen.xls"
    new.write_bytes(b"yeni dosya")
    new_sha = hashlib.sha256(b"yeni dosya").hexdigest()
    rep = ot.add_raw([str(new)], manifest=man, directory=tmp_path, sheets={"indirilen.xls": "TD X"},
                     source_url="https://veriportali.tuik.gov.tr/api/tr/data/downloads?t=i", downloaded_by="test")
    assert rep[0]["durum"] == "yeni sürüm olarak eklendi"
    files = json.loads(man.read_text(encoding="utf-8"))["files"]
    assert len(files) == 2
    assert files[0]["sha256"] == old_sha and files[0]["version_status"] == "eski sürüm"
    assert files[1]["sha256"] == new_sha and files[1]["version_status"] == "yeni sürüm"
    assert files[1]["repo_file"] != "t.xls" and (tmp_path / files[1]["repo_file"]).read_bytes() == b"yeni dosya"
    assert not (tmp_path / "t.xls").exists()  # eski dosyanın üzerine yazılmadı
    monkeypatch.setattr(ot, "load", lambda: {"files": [{"sheet": "TD X", "sha256": old_sha}]})
    states = [r["durum"] for r in ot.verify_raw(manifest=man, directory=tmp_path)]
    assert states == ["eski sürüm, ham dosya yok", "yeni sürüm: config/official_tables.json farklı SHA taşıyor"]


def test_add_raw_without_sheet_still_rejects_unknown(tmp_path):
    from app import official_tables as ot
    man = _raw_manifest(tmp_path, "a" * 64)
    bad = tmp_path / "b.xls"
    bad.write_bytes(b"baska")
    assert ot.add_raw([str(bad)], manifest=man, directory=tmp_path)[0]["durum"].startswith("reddedildi")
