import json
from pathlib import Path

import pytest

from app import feasibility as fz

ROOT = Path(__file__).resolve().parents[1]


def test_real_case_and_evidence_link(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import date
    from app.cost_discovery import DDL as CDDL
    from app import target_progress as tp
    assumptions = json.loads((ROOT / "config/scenario_assumptions.json").read_text(encoding="utf-8"))
    path = tmp_path / "a.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(CDDL)
        ins = ("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, "
               "status, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)")
        db.execute(ins, ["https://arastirma.tarimorman.gov.tr/x.pdf", "TEPGE", "Türkiye", "maize", "price", "Mısır fiyatı", "2026",
                         "11", "TL/kg", "s4", "aday", "t", "t"])
    rep = fz.run(assumptions, path, {"6eb8f8b6d6911011": ["maize"]}, runs=200)
    assert rep["cases"] == 1 and rep["new_versions"] == 1 and not rep["errors"]
    study = rep["studies"][0]
    assert study["evidence_available_for"] == {"price": "editör onayı bekleyen kanıt"}  # aday: kendiliğinden kullanılmaz
    assert fz.run(assumptions, path, {"6eb8f8b6d6911011": ["maize"]}, runs=200)["new_versions"] == 0  # aynı girdi: yeni sürüm yok
    with duckdb.connect(str(path)) as db:
        row = db.execute("SELECT status, npv, input_sources FROM feasibility_studies").fetchone()
        assert row[0] == "hesaplanan" and isinstance(row[1], float) and all(v.startswith("https://") for v in json.loads(row[2]).values())
        assert tp.measure(db, date(2026, 12, 8))["metrics"]["feasibility_studies"] == 1


def test_unsourced_case_is_reported_not_computed(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    path = tmp_path / "a.duckdb"
    duckdb.connect(str(path)).close()
    bad = {"assumptions": {"g": {"economics": {"name": "x", "currency": "TRY", "unit": "da",
                                               "params": {"capex": {"value": 1, "kind": "varsayım", "source": "kaynaksız"}}}}}}
    rep = fz.run(bad, path, runs=10)
    assert rep["new_versions"] == 0 and "g" in rep["errors"]
