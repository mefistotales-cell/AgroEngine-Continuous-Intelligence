import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import backup_verify as bv  # noqa: E402


def test_manifest_and_verify_roundtrip(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect(str(tmp_path / "research.duckdb"))
    con.execute("CREATE TABLE intake_versions (x INT)")
    con.execute("INSERT INTO intake_versions VALUES (1), (2)")
    con.close()
    (tmp_path / "gaps-registry.json").write_text(json.dumps({"gaps": [{"id": "a"}]}))
    m = bv.manifest(tmp_path)
    assert m["tables"] == {"intake_versions": 2} and m["gaps"] == 1
    assert bv.verify(tmp_path) == {"intake_versions": 2}
    (tmp_path / "gaps-registry.json").write_text("{}")
    with pytest.raises(SystemExit, match="özet tutmuyor"):
        bv.verify(tmp_path)


def _db(path, tables):
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect(str(path))
    for name, rows in tables.items():
        con.execute(f"CREATE TABLE {name} (x INT)")
        con.execute(f"INSERT INTO {name} SELECT * FROM range({rows})")
    con.close()


def test_manifest_counts_every_table_and_extra_archives(tmp_path):
    """Listede olmayan yeni tablolar (ör. hayvancılık) ve ek arşivler (TÜİK, tutarlılık) de denetlenir."""
    _db(tmp_path / "research.duckdb", {"intake_versions": 2, "livestock_records": 3})
    _db(tmp_path / "tuik.duckdb", {"tuik_observations": 4})
    _db(tmp_path / "consistency.duckdb", {"consistency_checks": 5})
    m = bv.manifest(tmp_path)
    assert m["tables"] == {"intake_versions": 2, "livestock_records": 3}
    assert m["databases"] == {"tuik.duckdb": {"tuik_observations": 4},
                              "consistency.duckdb": {"consistency_checks": 5}}
    assert set(m["files"]) == {"research.duckdb", "tuik.duckdb", "consistency.duckdb"}
    assert bv.verify(tmp_path) == {"intake_versions": 2, "livestock_records": 3}


def test_verify_fails_when_new_table_shrinks(tmp_path):
    _db(tmp_path / "research.duckdb", {"intake_versions": 2, "livestock_records": 3})
    bv.manifest(tmp_path)
    data = json.loads((tmp_path / "manifest.json").read_text())
    data["tables"]["livestock_records"] = 4
    data["files"].pop("research.duckdb")
    (tmp_path / "manifest.json").write_text(json.dumps(data))
    with pytest.raises(SystemExit, match="livestock_records: 3 < 4"):
        bv.verify(tmp_path)


def test_verify_fails_when_extra_archive_missing_or_shrinks(tmp_path):
    _db(tmp_path / "research.duckdb", {"intake_versions": 2})
    _db(tmp_path / "tuik.duckdb", {"tuik_observations": 4})
    bv.manifest(tmp_path)
    data = json.loads((tmp_path / "manifest.json").read_text())
    data["databases"]["tuik.duckdb"]["tuik_observations"] = 5
    data["files"].pop("tuik.duckdb")
    (tmp_path / "manifest.json").write_text(json.dumps(data))
    with pytest.raises(SystemExit, match="tuik.duckdb/tuik_observations: 4 < 5"):
        bv.verify(tmp_path)
    (tmp_path / "tuik.duckdb").unlink()
    data["files"]["tuik.duckdb"] = "0" * 64
    (tmp_path / "manifest.json").write_text(json.dumps(data))
    with pytest.raises(SystemExit, match="tuik.duckdb: geri yüklemede yok"):
        bv.verify(tmp_path)


def test_verify_accepts_old_manifest_without_databases(tmp_path):
    _db(tmp_path / "research.duckdb", {"intake_versions": 2})
    data = bv.manifest(tmp_path)
    data.pop("databases")
    (tmp_path / "manifest.json").write_text(json.dumps(data))
    assert bv.verify(tmp_path) == {"intake_versions": 2}
