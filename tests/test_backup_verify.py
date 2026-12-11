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


def _keyed(path):
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect(str(path))
    con.execute("CREATE TABLE intake_versions (id INT PRIMARY KEY, ad VARCHAR, deger DOUBLE)")
    con.execute("INSERT INTO intake_versions VALUES (1, 'a', 1.5), (2, 'b', NULL), (3, 'c', 2.0)")
    con.close()


def test_profile_types_keys_fingerprint_roundtrip(tmp_path):
    _keyed(tmp_path / "research.duckdb")
    m = bv.manifest(tmp_path)
    p = m["profiles"]["research.duckdb"]["intake_versions"]
    assert p["rows"] == 3 and p["columns"] == [["id", "INTEGER"], ["ad", "VARCHAR"], ["deger", "DOUBLE"]]
    assert p["keys"] == [{"type": "PRIMARY KEY", "columns": ["id"], "duplicates": 0}]
    # geri yükleme: dosya kopyası birebir aynı profili verir
    restore = tmp_path / "restore"
    restore.mkdir()
    for f in ("research.duckdb", "manifest.json"):
        (restore / f).write_bytes((tmp_path / f).read_bytes())
    assert bv.verify(restore) == {"intake_versions": 3}


def test_same_count_different_content_or_type_fails(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    _keyed(tmp_path / "research.duckdb")
    bv.manifest(tmp_path)
    data = json.loads((tmp_path / "manifest.json").read_text())
    data["files"].pop("research.duckdb")  # dosya özeti değil, sorgu karşılaştırması sınanıyor
    (tmp_path / "manifest.json").write_text(json.dumps(data))
    con = duckdb.connect(str(tmp_path / "research.duckdb"))
    con.execute("UPDATE intake_versions SET deger = 9.0 WHERE id = 2")  # satır sayısı aynı, içerik farklı
    con.close()
    with pytest.raises(SystemExit, match="içerik parmak izi farklı"):
        bv.verify(tmp_path)
    con = duckdb.connect(str(tmp_path / "research.duckdb"))
    con.execute("UPDATE intake_versions SET deger = NULL WHERE id = 2")
    con.execute("ALTER TABLE intake_versions ALTER deger TYPE VARCHAR")
    con.close()
    with pytest.raises(SystemExit, match="sütun ya da veri tipi farklı"):
        bv.verify(tmp_path)


def test_compare_profiles_reports_duplicates_and_missing_table():
    e = {"t": {"rows": 2, "columns": [["k", "INTEGER"]], "fingerprint": "1",
               "keys": [{"type": "UNIQUE", "columns": ["k"], "duplicates": 0}]}}
    g = {"t": dict(e["t"], keys=[{"type": "UNIQUE", "columns": ["k"], "duplicates": 1}])}
    out = bv.compare_profiles("x.duckdb", e, g)
    assert "x.duckdb/t: anahtar farklı" in out and any("1 mükerrer" in p for p in out)
    assert bv.compare_profiles("x.duckdb", e, {}) == ["x.duckdb/t: tablo yok"]


def test_backup_workflow_copies_every_database_and_never_uploads_unencrypted():
    """K-007 ve gece §17: üç veritabanı da yedekte; sır yoksa şifresiz yükleme yerine iş durur (depo herkese açık)."""
    from pathlib import Path
    wf = (Path(__file__).resolve().parents[1] / ".github/workflows/backup.yml").read_text(encoding="utf-8")
    assert "data-branch/archive/research.duckdb" in wf
    for db in bv.EXTRA_DBS:
        assert db in wf, db
    assert "şifresiz yükleniyor" not in wf and 'PKG=agroengine-archive.tar.gz"' not in wf
    assert "şifresiz paket yüklenmez" in wf
