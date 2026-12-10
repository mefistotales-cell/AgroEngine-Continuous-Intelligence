import json

import pytest

from app.hayvancilik_hazine import ozet, persist

duckdb = pytest.importorskip("duckdb")


def test_archive_import_idempotent(tmp_path):
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)) as db:
        db.execute("CREATE TABLE existing_data (value INTEGER)")
        db.execute("INSERT INTO existing_data VALUES (42)")
    source = tmp_path / "records.jsonl"
    record = {"kayit_id": "hv-test", "deger": 0, "olcum_turu": "olcum"}
    source.write_text(json.dumps(record), encoding="utf-8")
    assert persist(archive, source)["yeni"] == 1
    assert persist(archive, source)["yeni"] == 0
    record["deger"] = 10
    source.write_text(json.dumps(record), encoding="utf-8")
    assert persist(archive, source)["degisen"] == 1
    assert ozet(archive)["toplam"] == 1
    with duckdb.connect(str(archive)) as db:
        assert db.execute("SELECT deger FROM livestock_records").fetchone()[0] == "0"
        assert db.execute("SELECT value FROM existing_data").fetchone()[0] == 42


def test_duplicate_rejected(tmp_path):
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)):
        pass
    source = tmp_path / "records.jsonl"
    source.write_text('{"kayit_id":"a"}\n{"kayit_id":"a"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        persist(archive, source)
    assert ozet(archive)["toplam"] == 0


def test_missing_archive_not_created(tmp_path):
    archive = tmp_path / "missing.duckdb"
    with pytest.raises(FileNotFoundError):
        persist(archive)
    assert not archive.exists()
