import json
from datetime import date

import pytest

from app import target_progress as tp

TARGETS = {"note": "", "start": "2026-12-07", "milestones": [{"date": "2027-01-07", "name": "x"}], "not_measured": [],
           "metrics": [{"id": "verified_records", "name": "Doğrulanmış", "kind": "count", "targets": {"2027-01-07": 3100}},
                       {"id": "duplicate_rate", "name": "Mükerrer", "kind": "percent_max", "targets": {"2027-01-07": 2}},
                       {"id": "cycle_success_rate", "name": "Döngü", "kind": "percent_min", "targets": {"2027-01-07": 98}}]}


def test_evaluate_pace_and_unmeasured():
    measured = {"metrics": {"verified_records": 50, "duplicate_rate": 1.0, "cycle_success_rate": None}}
    rows = {r["id"]: r for r in tp.evaluate(measured, TARGETS, date(2026, 12, 8))}
    assert rows["verified_records"]["expected_by_now"] == 100 and rows["verified_records"]["status"] == "geride"
    assert rows["duplicate_rate"]["status"] == "yolunda"
    assert rows["cycle_success_rate"]["status"].startswith("ölçülmüyor")


def test_knowledge_status_ladder():
    assert tp._status_of_knowledge("research", "science", {"verification": "künye"}) == "künye"
    assert tp._status_of_knowledge("editor_correction", "editor", {}) == "editör onaylı"
    # sistemin her kart için yazdığı "öneri" kaydı onay değildir
    assert tp._status_of_knowledge("recommendation_outcome", "system", {"gap_id": "g", "status": "open", "outcome": "öneri"}) == "aday"
    assert tp._status_of_knowledge("technology", "curated", {}) == "aday"  # açık onay yoksa aday
    assert tp._status_of_knowledge("technology", "curated", {"review_status": "onaylandı"}) == "editör onaylı"


def test_measure_counts_only_verified(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.knowledge import DDL as KDDL
    from app.pdf_tables import VERIFY_DDL
    from app.cost_discovery import DDL as CDDL
    from app.server_sync import RUNS_DDL
    db = duckdb.connect(str(tmp_path / "a.duckdb"))
    for ddl in (KDDL, VERIFY_DDL, CDDL, RUNS_DDL):
        db.execute(ddl)
    k = "INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)"
    pub = {"title": "T", "year": 2020, "citation": "Yazar, A. (2020). Dergi, 1(1): 1-9.", "verification": "künye"}
    tech = {"name": "Damla", "description": "d", "countries": ["İsrail"], "stage": "ticari"}
    db.execute(k, ["research", "doi:1", "a", json.dumps(pub), '["https://doi.org/10.1000/abc"]', "science", "2026-12-01"])
    db.execute(k, ["technology", "t1", "b", json.dumps(tech), '["https://x.org/damla"]', "curated", "2026-12-01"])
    db.execute(k, ["technology", "t2", "c", json.dumps(tech), '["https://x.org/damla"]', "curated", "2026-12-01"])  # mükerrer
    db.execute(k, ["editor_correction", "e1", "d", json.dumps({"rule": "r"}), "[]", "editor", "2026-12-01"])
    v = "INSERT INTO indicator_verifications VALUES (?,?,?,?,?,?,?,?,?,?,?)"
    db.execute(v, ["https://a/x.pdf", "crop_yield", "wheat", "Türkiye", "2025", "322", "doğrulandı", "s3", False, "t", "t"])
    db.execute(v, ["https://a/x.pdf", "crop_yield", "maize", "Türkiye", "2025", "900", "aday", "s4", False, "t", "t"])
    db.execute("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, status, "
               "first_seen, last_seen) VALUES ('https://b/y.pdf','İl','Kars (il)','wheat','total_cost','m','2026','9','TL/kg','r','aday','t','t')")
    db.execute("INSERT INTO server_runs (ts, status) VALUES ('20261207T120000Z','ok'), ('20261207T160000Z','failed')")
    m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["verified_records"] == 2  # gösterge doğrulaması + editör düzeltmesi; aday/künye sayılmaz
    assert m["status_counts"]["künye"] == 1 and m["status_counts"]["editör onaylı"] == 1
    # yeni anahtar: 3 bilgi satırı (editör düzeltmesi ölçüm değildir) + 2 doğrulama + 1 maliyet = 6 satır, 1 mükerrer
    assert m["metrics"]["scientific_publications"] == 1 and m["metrics"]["technology_records"] == 1  # t2 mükerrer: sayılmaz
    assert m["metrics"]["duplicate_rate"] == 16.67 and m["metrics"]["duplicate_rate_eski_yontem"] == 25.0
    assert m["metrics"]["cost_products"] == 1 and m["metrics"]["cost_provinces"] == 1
    assert m["metrics"]["cycle_success_rate"] == 50.0
    db.close()
    rep = tp.record(tmp_path / "a.duckdb", tmp_path / "p.json", today=date(2026, 12, 8))
    assert json.loads((tmp_path / "p.json").read_text())["metrics"]["verified_records"] == 2
    assert "| Doğrulanmış benzersiz bilgi kaydı (eski bileşik ölçü" in tp.render(rep)


def test_cost_products_split_candidate_approved_historical(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.cost_discovery import DDL as CDDL
    db = duckdb.connect(str(tmp_path / "c.duckdb"))
    db.execute(CDDL)
    ins = ("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, status, "
           "first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)")
    rows = [("https://a/1", "wheat", "total_cost", "2026", "aday"), ("https://a/2", "maize", "total_cost", "2025", "onaylı"),
            ("https://a/3", "cotton", "price", "2026", "aday"),  # fiyat maliyet sayılmaz
            ("https://a/4", "barley", "total_cost", "2019", "aday"),  # yalnız tarihsel
            ("https://a/5", "soy", "total_cost", "2026", "reddedildi")]
    for src, prod, item, period, st in rows:
        db.execute(ins, [src, "TEPGE", "Türkiye", prod, item, "m", period, "9", "TL/kg", "r", st, "t", "t"])
    m = tp.measure(db, date(2026, 12, 8))["metrics"]
    assert m["cost_products"] == 2 and m["cost_products_candidate"] == 1 and m["cost_products_approved"] == 1
    assert m["cost_products_historical"] == 1
    db.close()


def test_render_separates_cross_verified_and_editor_approved():
    rep = {"day": "2026-12-08", "rule": "r", "status_counts": {"aday": 1, "künye": 0, "doğrulandı": 3, "editör onaylı": 2},
           "metrics": {"cross_verified": 3, "cross_transfer": 2, "conflicts": 1}, "targets": [], "not_measured": []}
    text = tp.render(rep)
    assert "Editör onaylı: 2" in text and "Aktarım tutarlılığı (aynı kökenli yayıncılar" in text


def test_factory_three_numbers_and_weekly_drafts(tmp_path):
    """A2 doğrulandı, A1 eşleşti ve tutarlı, aktarım tutarlılığı ayrı; B son 7 günde editör onaylı taslak."""
    duckdb = pytest.importorskip("duckdb")
    consistency = pytest.importorskip("app.consistency")  # #164 ile gelir
    from datetime import date
    from app import cross_verify
    if not hasattr(cross_verify, "tolerances"):
        pytest.skip("#163 ile gelir")
    from app.knowledge import DDL as KDDL
    db = duckdb.connect(str(tmp_path / "a.duckdb"))
    db.execute(cross_verify.DDL)
    db.execute("ALTER TABLE cross_verifications ADD COLUMN IF NOT EXISTS evidence_kind VARCHAR")
    for i, st in enumerate(("doğrulandı", "aktarım tutarlılığı", "aktarım tutarlılığı", "çelişkili")):
        db.execute("INSERT INTO cross_verifications (key, domain, metric, subject, region, period, unit, status) VALUES (?,?,?,?,?,?,?,?)",
                   [str(i), "indicator", "crop_yield", "wheat", "türkiye", str(2020 + i), "kg/ha", st])
    db.execute(consistency.DDL)
    for i, st in enumerate((consistency.OK, consistency.OK, consistency.JUMP, consistency.UNTESTED)):
        db.execute("INSERT INTO consistency_checks (key, status) VALUES (?, ?)", [str(i), st])
    db.execute(KDDL)
    for i, at in enumerate(("2026-12-07T10:00:00Z", "2026-11-20T10:00:00Z")):
        p = {"status": "editör onayladı", "issue": 40 + i, "at": at}
        db.execute("INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)",
                   ["recommendation_outcome", str(i), str(i), json.dumps(p), "[]", "editor", date(2026, 12, 7)])
    rep = tp.report(db, today=date(2026, 12, 8))
    db.close()
    m = rep["metrics"]
    assert (m["a2_independent_verified"], m["a1_consistent_records"], m["cross_transfer"], m["b_approved_drafts_week"]) == (1, 2, 2, 1)
    assert m["a1_review"] == {consistency.JUMP: 1} and m["a1_jump_groups"] == 1 and m["a1_untested"] == 1
    assert m["a2_tolerances"]["usda.gov"] == 5.0
    text = tp.render(rep)
    assert "A2 doğrulandı (bağımsız iki köken" in text and "hedef kapsam (81 il × 23 ürün (editör onaylı)" in text and "usda.gov 5" in text
    assert "sıçrama işaretli 1, 1 grupta" in text and "test edilemedi (sayılmaz): 1" in text
    targets = {r["id"]: r for r in rep["targets"]}
    assert targets["a1_cell_coverage_pct"]["target"] == 100 and targets["a2_independent_verified"]["target"] == 300
    assert targets["a1_province_coverage_pct"]["target"] == 100 and targets["a1_product_coverage_pct"]["target"] == 100
    assert "a1_province_threshold_count" not in targets and "a1_product_threshold_count" not in targets
    assert targets["a1_consistent_records"]["target"] == 5000  # editör kararı, 22 Aralık 2026
    assert targets["solved_problems"]["target"] == 42 and targets["solved_problems"]["value"] is None  # sunucu özeti yok: ölçülmüyor
    assert targets["b_approved_drafts_week"]["status"] == "geride"  # 1 < 10


def test_tuik_series_reported_separately_not_verified(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app import tuik_sdmx
    db = duckdb.connect(str(tmp_path / "t.duckdb"))
    db.execute(tuik_sdmx.DDL)
    db.execute("INSERT INTO tuik_observations VALUES ('DF_X','labor_wage','s','{}','2025','1500','TRY','https://nsiws.tuik.gov.tr/x','c','t','t')")
    m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["tuik_series"] == {"labor_wage": 1} and m["metrics"]["verified_records"] == 0
    db.close()


def test_render_shows_threshold_count_beside_full_coverage():
    rep = {"day": "d", "rule": "r", "status_counts": {}, "not_measured": [], "targets": [
        {"id": "a1_province_coverage_pct", "name": "A1 kapsam: 81 ilin tam kapsanan yüzdesi", "value": 1.2,
         "target": 100, "due": "2027-01-07", "status": "geride", "expected_by_now": "—"},
    ], "metrics": {
        "a2_tolerances": {}, "a1_cell_coverage_pct": 40.0, "a1_province_coverage_pct": 1.2,
        "a1_product_coverage_pct": 0.0, "a1_consistent_records": 10, "a1_coverage_threshold": 0.9,
        "a1_province_threshold_count": 12, "a1_product_threshold_count": 4,
    }}
    text = tp.render(rep)
    assert "81 ilin %1.2'i, 23 ürünün %0.0'i tam kapsandı." in text
    assert "Hücrelerinin en az %90'ı kapsanan il 12, ürün 4." in text
    assert "| A1 kapsam: 81 ilin tam kapsanan yüzdesi | 1.2 | 100 (2027-01-07) |" in text
    dumped = json.dumps(rep["metrics"])
    assert '"a1_province_threshold_count": 12' in dumped and '"a1_product_threshold_count": 4' in dumped


def test_render_names_tuik_series_line():
    rep = {"day": "d", "rule": "r", "status_counts": {}, "metrics": {"tuik_series": {"labor_wage": 279}}, "targets": [], "not_measured": []}
    assert "TÜİK SDMX serileri (fiyat/ücret/endeks/süt; doğrulanmış sayıya katılmaz): labor_wage 279" in tp.render(rep)


def test_cost_products_exclude_forecasts_and_split_turkey(tmp_path):
    """USDA ERS '2027F' gibi tahmin dönemi gözlenmiş maliyet değildir; Türkiye kaynaklı güncel ürün ayrı sayılır."""
    duckdb = pytest.importorskip("duckdb")
    from app.cost_discovery import DDL as CDDL
    db = duckdb.connect(str(tmp_path / "c.duckdb"))
    db.execute(CDDL)
    ins = ("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, status, "
           "first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)")
    rows = [("https://www.ers.usda.gov/f.csv", "ABD", "oats", "2027F"),  # yalnız tahmin
            ("https://www.ers.usda.gov/f.csv", "ABD", "maize", "2026F"),
            ("https://www.ers.usda.gov/c.csv", "ABD", "maize", "2025"),  # ABD, güncel
            ("https://news.example.com/a", "Adana (il)", "wheat", "2026"),  # il: Türkiye
            ("https://dergipark.org.tr/x.pdf", "makaledeki bölge", "dairy", "2025")]  # .tr kaynak: Türkiye
    for src, region, prod, period in rows:
        db.execute(ins, [src, "k", region, prod, "total_cost", f"m-{period}", period, "9", "u", "r", "aday", "t", "t"])
    m = tp.measure(db, date(2026, 12, 8))["metrics"]
    assert m["cost_products"] == 3  # maize, wheat, dairy; oats yalnız tahmin
    assert m["cost_products_forecast_only"] == 1 and m["cost_products_turkey"] == 2
    assert m["cost_products_historical"] == 0
    db.close()


def test_cozulen_sorun_sunucu_ozetinden_okunur(tmp_path):
    arsiv = tmp_path / "research.duckdb"
    assert tp.cozulen_sorun(None) is None and tp.cozulen_sorun(arsiv) is None
    (tmp_path / "server-status.json").write_text(json.dumps({"cozum_uretici": None}))
    assert tp.cozulen_sorun(arsiv) is None
    (tmp_path / "server-status.json").write_text(json.dumps({"cozum_uretici": {"cozulen": ["a", "b"]}}))
    assert tp.cozulen_sorun(arsiv) == 2


def test_cozum_hedefi_sorun_listesiyle_ayni():
    from app.arastirma_kuyrugu import SORUN_DOSYASI
    hedef = next(m for m in json.loads(tp.TARGETS.read_text(encoding="utf-8"))["metrics"] if m["id"] == "solved_problems")
    assert set(hedef["targets"].values()) == {len(json.loads(SORUN_DOSYASI.read_text(encoding="utf-8"))["sorunlar"])}
