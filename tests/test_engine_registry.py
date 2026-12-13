import json
from pathlib import Path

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


def test_code_audit_every_module_has_one_v2_layer_and_registry_matches_code():
    """V2 §12: her app modülü 11 katmandan birinde; kayıttaki 'sunucuda çalışır' bilgisi cycle.sh ile çelişmez."""
    a = er.code_audit()
    assert a["counts"]["modules"] >= 100
    assert all(m["layer"] in er.LAYERS for m in a["modules"].values()), [n for n, m in a["modules"].items() if m["layer"] not in er.LAYERS]
    assert a["registry_issues"] == []
    assert len(er.LAYERS) == 11


def test_code_audit_resolves_package_imports_and_finds_exact_duplicates(tmp_path):
    (tmp_path / "app" / "comparison").mkdir(parents=True)
    (tmp_path / "scripts" / "server").mkdir(parents=True)
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / "config").mkdir()
    body = "def h(p):\n    x = open(p, 'rb').read()\n    return len(x)\n"
    (tmp_path / "app" / "a.py").write_text('"""A."""\nfrom app.comparison import b\n' + body, encoding="utf-8")
    (tmp_path / "app" / "comparison" / "b.py").write_text('"""B."""\n' + body, encoding="utf-8")
    (tmp_path / "app" / "c.py").write_text('"""C, hiçbir yerden çağrılmaz."""\n', encoding="utf-8")
    (tmp_path / "scripts" / "server" / "cycle.sh").write_text('step a "$PY" -m app.a "$OUT"\n', encoding="utf-8")
    reg = {"engines": [], "not_installed": [], "module_layers": {"a": "Veri toplama", "comparison.b": "Veri toplama", "c": "Kaynak keşfi"}}
    out = er.code_audit(tmp_path, reg)
    assert out["modules"]["a"]["imports"] == ["comparison.b"] and out["modules"]["comparison.b"]["imported_by"] == ["a"]
    assert out["modules"]["comparison.b"]["runs_on_server"] and not out["modules"]["comparison.b"]["server_steps"]
    assert out["duplicate_bodies"] == [["a.h", "comparison.b.h"]] and out["counts"]["unreached"] == ["c"]
    assert out["registry_issues"] == []
    reg["module_layers"].pop("c")
    assert er.code_audit(tmp_path, reg)["registry_issues"] == ["c: katman yazılmamış"]
    # modül katmanını kendi sabitiyle bildirebilir; config ile çelişirse ya da katman bilinmiyorsa sorun yazılır
    (tmp_path / "app" / "c.py").write_text('"""C."""\nV2_KATMAN = "Kaynak keşfi"\n', encoding="utf-8")
    out = er.code_audit(tmp_path, reg)
    assert out["registry_issues"] == [] and out["modules"]["c"]["layer"] == "Kaynak keşfi"
    reg["module_layers"]["c"] = "Veri toplama"
    assert er.code_audit(tmp_path, reg)["registry_issues"] == ["c: config katmanı 'Veri toplama', modül sabiti 'Kaynak keşfi'"]
    reg["module_layers"].pop("c")
    (tmp_path / "app" / "c.py").write_text('"""C."""\nV2_KATMAN = "Uydurma"\n', encoding="utf-8")
    assert er.code_audit(tmp_path, reg)["registry_issues"] == ["c: bilinmeyen katman 'Uydurma'"]


def test_contract_treats_annotated_kunye_and_withdrawal_as_kunye_but_not_findings():
    """K-013: 'künye (Europe PMC)' künyedir, geri çekme kaydı bulgu iddia etmez; bilim kaydı başka düzey iddia ederse ihlal."""
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect()
    con.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, sources VARCHAR, origin VARCHAR, payload VARCHAR)")
    src = json.dumps(["https://doi.org/1"])
    for key, v in (("a", "künye"), ("b", "künye (Europe PMC)"), ("c", "geri_cekildi"), ("d", "doğrulandı"), ("e", None), ("f", "künyesiz")):
        con.execute("INSERT INTO knowledge_entries VALUES ('research', ?, ?, 'science', ?)", [key, src, json.dumps({"verification": v})])
    k = er.contract(con, sample=10)["tables"]["knowledge_entries"]
    assert (k["total"], k["compliant"]) == (6, 3) and sorted(k["violations"]) == ["research:d", "research:e", "research:f"]


def test_europe_pmc_seed_writes_plain_kunye():
    text = (Path(__file__).resolve().parents[1] / "app/comparison/science_fulltext.py").read_text(encoding="utf-8")
    assert '"verification": "künye (Europe PMC)"' not in text and '"verification": "künye"' in text
