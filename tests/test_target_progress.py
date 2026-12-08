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
    db.execute(k, ["research", "doi:1", "a", json.dumps({"title": "T", "verification": "künye"}), '["https://doi.org/1"]', "science", "2026-12-01"])
    db.execute(k, ["technology", "t1", "b", json.dumps({"name": "Damla"}), '["https://x.org"]', "curated", "2026-12-01"])
    db.execute(k, ["technology", "t2", "c", json.dumps({"name": "Damla"}), '["https://x.org"]', "curated", "2026-12-01"])  # mükerrer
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
    assert m["metrics"]["scientific_publications"] == 1 and m["metrics"]["duplicate_rate"] == 25.0
    assert m["metrics"]["cost_products"] == 1 and m["metrics"]["cost_provinces"] == 1
    assert m["metrics"]["cycle_success_rate"] == 50.0
    db.close()
    rep = tp.record(tmp_path / "a.duckdb", tmp_path / "p.json", today=date(2026, 12, 8))
    assert json.loads((tmp_path / "p.json").read_text())["metrics"]["verified_records"] == 2
    assert "| Doğrulanmış benzersiz bilgi kaydı |" in tp.render(rep)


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
    assert "Doğrulandı (bağımsız iki köken): 3" in text and "doğrulanmış sayısına girmez): 2" in text and "Editör onaylı: 2" in text


def test_tuik_series_reported_separately_not_verified(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app import tuik_sdmx
    db = duckdb.connect(str(tmp_path / "t.duckdb"))
    db.execute(tuik_sdmx.DDL)
    db.execute("INSERT INTO tuik_observations VALUES ('DF_X','labor_wage','s','{}','2025','1500','TRY','https://nsiws.tuik.gov.tr/x','c','t','t')")
    m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["tuik_series"] == {"labor_wage": 1} and m["metrics"]["verified_records"] == 0
    db.close()


def test_render_names_tuik_series_line():
    rep = {"day": "d", "rule": "r", "status_counts": {}, "metrics": {"tuik_series": {"labor_wage": 279}}, "targets": [], "not_measured": []}
    assert "TÜİK SDMX serileri (fiyat/ücret/endeks/süt; doğrulanmış sayıya katılmaz): labor_wage 279" in tp.render(rep)
