import json

import pytest

from app import engine_registry as er


def test_registry_consistent():
    reg = er.registry()
    names = [e["name"] for e in reg["engines"]]
    assert len(names) == len(set(names))
    for e in reg["engines"]:
        for out in e["outputs"]:
            assert out.split(":")[0] in er.TABLES, (e["name"], out)  # katkısı ölçülebilir tablolar
    active_ai = [e for e in reg["engines"] if e["kind"] != "klasik" and e["status"] == "aktif"]
    assert all(e["fallback"] for e in active_ai)  # yapay zekâlı her motorun yapay zekâsız yolu tanımlı
    assert {"Redis / LangGraph / Temporal", "Restic"} <= {n["name"] for n in reg["not_installed"]}


def test_contributions_and_loss():
    reg = er.registry()
    prev = {"intake_versions": 10, "intake_sightings": 20, "indicator_observations": 5}
    cur = {"intake_versions": 13, "intake_sightings": 26, "indicator_observations": 4}
    out = er.contributions(cur, prev, reg)
    assert out["research_memory"]["new_records"] == 9
    assert out["indicators"]["loss"] == {"indicator_observations": -1}  # hazine küçüldüyse kayıp görünür
    assert er.contributions(cur, None, reg)["research_memory"]["note"] == "ilk ölçüm"


def test_store_counts_and_contract(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app import knowledge
    db_path = tmp_path / "r.duckdb"
    good = knowledge.entry("research", "doi:1|g", {"title": "t", "subjects": ["wheat"], "finding": "künye", "location": "-",
                                                   "design": "-", "verification": "künye"}, ["https://doi.org/1"], origin="science")
    knowledge.store(db_path, [good], "2026-12-08")
    con = duckdb.connect(str(db_path))
    con.execute("INSERT INTO knowledge_entries VALUES ('development','x','d', ?, '[]', 'intake', '2026-12-08')", [json.dumps({"title": "t"})])
    counts = er.store_counts(con)
    assert counts["knowledge_entries"] == 2 and counts["knowledge_entries:origin=science"] == 1
    c = er.contract(con)
    con.close()
    k = c["tables"]["knowledge_entries"]
    assert (k["total"], k["compliant"], k["violations"]) == (2, 1, ["development:x"]) and c["percent"] == 50.0
