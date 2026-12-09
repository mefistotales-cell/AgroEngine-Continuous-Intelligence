"""Madde 10 (9 Aralık 2026): aday kayıtların dört yönlü denetimi (app/target_progress.py audit)."""
import io
import json
import zipfile

import pytest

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
    # FAOSTAT ile TÜİK aynı sayıyı yayımlıyor: tek kayıt; doğrulanabilen (FAOSTAT toplu dosyası) temsilci olur
    fao = next(v for k, v in by.items() if k == "i1")
    assert fao["içerik"].startswith("geçti: FAOSTAT") and fao["mükerrerlik"] == "geçti"
    assert by["i2"]["mükerrerlik"].startswith("kaldı: mükerrer")
    assert by["i2"]["içerik"].startswith("denetlenemedi: dinamik portal")
    cost = next(v for k, v in by.items() if k.startswith(CSV))
    assert cost["içerik"] == "geçti: CSV satırında dönem ve değer"
    assert by["g1|https://blocked.example/p"]["erişim"] == "kaldı: robots izin vermedi"
    assert by["g3|https://down.example/x"]["erişim"] == "kaldı: erişilemedi"
    s = rep["summary"]
    assert s["geçti"] == 3 and s["toplam"] == 10 and s["kaldı"] == 7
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
    assert g["doğrulandı (A2, eski kural)"] == 2 and g["katı G3"] == 1 and g["K1 kökeni tek kalan"] == 1


def test_number_and_title_matching():
    assert tp.number_in_text("7101.800000", "x 7.101,80 y") and tp.number_in_text("2.72", "yem 2,72 TL")
    assert not tp.number_in_text("12", "123") and not tp.number_in_text("230", "1230")
    assert tp.number_in_text("2457845", "2.457.845 ton")
    assert tp.title_in_text("İzmir'de Pamuk Hasadı Başladı...", "<p>izmir'de pamuk hasadı başladı bugün</p>")
    assert not tp.title_in_text("Wheat harvest record", "corn prices fall")
