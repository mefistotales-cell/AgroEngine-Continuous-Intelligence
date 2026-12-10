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


# --- Bilimsel kanıt bağlantısı (science_evidence) ---

def _finding(title, text, subjects=("maize",), level="B3", location="Adana, Türkiye", table=True):
    return {"key": "k-" + title[:5], "doi": "10.1/" + title[:5], "title": title, "subjects": list(subjects), "science_level": level,
            "b4_candidate": False, "location": location,
            "results": [{"text": text, "section": "results", "anchor": "s3", "numbers": [{"value": "12", "unit": "%"}],
                         "table_match": [{"value": "12", "label": "Table 2"}] if table else []}]}


_CASE = {"name": "Mısırda karık yerine yüzey damla sulama", "params": {
    "yield_gain": {"value": 1, "kind": "varsayım", "source": "https://x.org"},
    "price": {"value": 1, "kind": "ölçülmüş", "source": "https://x.org"},
    "capex": {"value": 1, "kind": "ölçülmüş", "source": "https://x.org"}}}


def test_science_evidence_requires_product_and_intervention():
    from app.feasibility import science_evidence
    breeding = _finding("Maize hybrid breeding gains", "Grain yield increased by 12% in new hybrids.")
    drip = _finding("Drip irrigation of maize in Cukurova", "Grain yield increased by 12% under drip compared with furrow.")
    wheat = _finding("Drip irrigation of wheat", "Grain yield increased by 12%.", subjects=("wheat",))
    ev = science_evidence(_CASE, [breeding, drip, wheat], ["maize"])
    m = ev.pop("_match")
    assert m["papers_same_product"] == 2 and m["papers_same_product_and_intervention"] == 1
    assert list(ev) == ["yield_gain"]  # fiyat cümlesi yok; capex bilimsel sonuçtan okunmaz
    e = ev["yield_gain"]
    assert e["use"] == "editör onayı bekleyen bilimsel kanıt adayı" and e["current_kind"] == "varsayım"
    assert e["evidence"][0]["doi"] == drip["doi"] and e["evidence"][0]["turkey"] == "Türkiye çalışması"


def test_science_evidence_foreign_study_not_turkey():
    from app.feasibility import science_evidence
    f = _finding("Drip irrigation maize", "Yield increased by 12% with drip.", location="Nebraska, USA")
    ev = science_evidence(_CASE, [f], ["maize"])
    assert "Türkiye etkisi sayılmaz" in ev["yield_gain"]["evidence"][0]["turkey"]


def test_science_evidence_never_changes_inputs():
    import copy
    from app.feasibility import science_evidence
    case = copy.deepcopy(_CASE)
    science_evidence(case, [_finding("Drip maize", "Yield increased by 12% with drip.")], ["maize"])
    assert case == _CASE


def test_science_report_on_archive(tmp_path):
    import json
    import duckdb
    from app import feasibility, knowledge
    db = tmp_path / "r.duckdb"
    p = {"title": "Drip irrigation of maize", "subjects": ["maize"], "finding": "x", "location": "Adana, Türkiye", "design": "y",
         "doi": "10.1/d", "science_level": "B3", "revision": 2,
         "evidence": {"status": "incelendi", "methods": {}, "results": [
             {"text": "Grain yield increased by 12% under drip irrigation.", "section": "results", "numbers": [], "table_match": []}],
             "limitations": []}}
    e = knowledge.entry("research", "sci-1", p, ["https://doi.org/10.1/d"], "science")
    knowledge.store(db, [e], "2026-12-10")
    rep = feasibility.science_report({"assumptions": {"g1": {"economics": _CASE}}}, db)
    c = rep["cases"][0]
    assert c["match"]["papers_same_product_and_intervention"] == 1 and "yield_gain" in c["science_evidence"]
    assert c["without_evidence"] == ["price"] and rep["publish_enabled"] is False
    json.dumps(rep)
    with duckdb.connect(str(db), read_only=True) as con:  # salt okur: yeni tablo yok
        assert "feasibility_studies" not in {r[0] for r in con.execute("SHOW TABLES").fetchall()}
