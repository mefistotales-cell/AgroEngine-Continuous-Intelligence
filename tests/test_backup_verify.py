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
