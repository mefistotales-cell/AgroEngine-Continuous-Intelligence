import json

import pytest

from app.hayvancilik_hazine import ozet, persist

duckdb = pytest.importorskip("duckdb")


def valid_record(identity):
    return dict(kayit_id=identity, deger=0, olcum_turu="olcum",
                kaynak_url="https://example.org/data", yayin_tarihi="2025",
                erisim_tarihi="2026-12-10", ulke="TR", tur="sut", kalem="sut",
                gosterge="fiyat", donem="2025", birim="TL/L", kanit_duzeyi="K2",
                lisans="unknown", koken_id="test", yontem="test")


def test_archive_import_idempotent(tmp_path):
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)) as db:
        db.execute("CREATE TABLE existing_data (value INTEGER)")
        db.execute("INSERT INTO existing_data VALUES (42)")
    source = tmp_path / "records.jsonl"
    record = valid_record("hv-test")
    source.write_text(json.dumps(record), encoding="utf-8")
    assert persist(archive, source)["yeni"] == 1
    assert persist(archive, source)["yeni"] == 0
    record["deger"] = 10
    source.write_text(json.dumps(record), encoding="utf-8")
    assert persist(archive, source)["degisen"] == 1
    assert persist(archive, source)["degisen"] == 0
    assert ozet(archive)["toplam"] == 1
    with duckdb.connect(str(archive)) as db:
        assert db.execute("SELECT deger FROM livestock_records").fetchone()[0] == "0"
        assert db.execute("SELECT value FROM existing_data").fetchone()[0] == 42
        assert db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0] == 2


def test_duplicate_rejected(tmp_path):
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)):
        pass
    source = tmp_path / "records.jsonl"
    source.write_text("\n".join(json.dumps(valid_record("a")) for _ in range(2)), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        persist(archive, source)
    assert ozet(archive)["toplam"] == 0


def test_missing_archive_not_created(tmp_path):
    archive = tmp_path / "missing.duckdb"
    with pytest.raises(FileNotFoundError):
        persist(archive)
    assert not archive.exists()


def test_invalid_record_no_write(tmp_path):
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)):
        pass
    source = tmp_path / "records.jsonl"
    bad = valid_record("bad")
    bad["deger"] = "NaN"
    source.write_text(json.dumps(valid_record("ok")) + "\n" + json.dumps(bad), encoding="utf-8")
    with pytest.raises(ValueError, match="Non-finite"):
        persist(archive, source)
    assert ozet(archive)["toplam"] == 0


def test_real_archive_roundtrip(tmp_path):
    from app.hayvancilik import yukle, raporlar
    from app.hayvancilik_hazine import KAYITLAR
    import shutil

    records = yukle(KAYITLAR)
    assert len(records) >= 30000
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)) as db:
        db.execute("CREATE TABLE existing_data AS SELECT 42 AS value")
    backup = tmp_path / "backup.duckdb"
    shutil.copy2(archive, backup)
    first = persist(archive)
    second = persist(archive)
    assert first["yeni"] == len(records)
    assert second["yeni"] == second["degisen"] == 0
    with duckdb.connect(str(archive), read_only=True) as db:
        restored = [json.loads(row[0]) for row in db.execute(
            "SELECT payload FROM livestock_records ORDER BY kayit_id").fetchall()]
        assert db.execute("SELECT value FROM existing_data").fetchone()[0] == 42
    expected = sorted(records, key=lambda row: row["kayit_id"])
    assert restored == expected
    assert raporlar(restored) == raporlar(expected)
    from app.kayit import summarize
    with duckdb.connect(str(archive), read_only=True) as db:
        counts = summarize(db)
        assert counts["hayvancılık_kaydı"] > 0
        assert counts["hayvancılık_kaydı"] <= len(records)
    recovered = tmp_path / "recovered.duckdb"
    shutil.copy2(backup, recovered)
    with duckdb.connect(str(recovered), read_only=True) as db:
        assert db.execute("SELECT value FROM existing_data").fetchone()[0] == 42
        assert "livestock_records" not in {row[0] for row in db.execute("SHOW TABLES").fetchall()}


def test_shared_counter_conflicting_values(tmp_path):
    from app.kayit import summarize
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)):
        pass
    source = tmp_path / "records.jsonl"
    a = valid_record("a")
    b = dict(a, kayit_id="b", deger=10)
    c = dict(a, kayit_id="c", olcum_turu="model")
    source.write_text("\n".join(map(json.dumps, [a, b, c])), encoding="utf-8")
    persist(archive, source)
    with duckdb.connect(str(archive), read_only=True) as db:
        counts = summarize(db)
        assert counts["hayvancılık_kaydı"] == 1
        assert counts["çelişkili_anahtar"] == 1
        assert db.execute("SELECT count(DISTINCT logical_key) FROM livestock_identity").fetchone()[0] == 1



def test_shared_counter_deduplicates_across_tables(tmp_path):
    from app.kayit import summarize

    archive = tmp_path / "research.duckdb"
    source = tmp_path / "records.jsonl"
    record = valid_record("a")
    source.write_text(json.dumps(record), encoding="utf-8")
    with duckdb.connect(str(archive)) as db:
        db.execute("""
            CREATE TABLE indicator_verifications
            (source VARCHAR, metric VARCHAR, subject VARCHAR, region VARCHAR, period VARCHAR, value VARCHAR)
        """)
        db.execute("INSERT INTO indicator_verifications VALUES (?, ?, ?, ?, ?, ?)",
                   [record["kaynak_url"], record["gosterge"], record["kalem"],
                    record["ulke"], record["donem"], str(record["deger"])])
    persist(archive, source)
    with duckdb.connect(str(archive), read_only=True) as db:
        counts = summarize(db)
    assert counts["hayvancılık_kaydı"] == 1
    assert counts["tablo_bazında"]["livestock_records"]["tekil"] == 1
    assert counts["tablo_bazında"]["indicator_verifications"]["tekil"] == 1


def test_shared_counter_matches_regional_statistics_by_product_name(tmp_path):
    """regional_statistics groups by product code; the shared livestock key uses the product name like other tables."""
    from app.kayit import summarize

    archive = tmp_path / "research.duckdb"
    source = tmp_path / "records.jsonl"
    record = valid_record("a") | {"kalem": "milk", "gosterge": "fiyat|tl"}
    source.write_text(json.dumps(record), encoding="utf-8")
    with duckdb.connect(str(archive)) as db:
        db.execute("""
            CREATE TABLE regional_statistics
            (source VARCHAR, province VARCHAR, product_code VARCHAR, product VARCHAR,
             year VARCHAR, metric VARCHAR, measure VARCHAR, value VARCHAR)
        """)
        db.execute("INSERT INTO regional_statistics VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   [record["kaynak_url"], record["ulke"], "0882", "milk", record["donem"], "fiyat", "tl", "0"])
    persist(archive, source)
    with duckdb.connect(str(archive), read_only=True) as db:
        counts = summarize(db)
    assert counts["tablo_bazında"]["regional_statistics"]["tekil"] == 1
    assert counts["hayvancılık_kaydı"] == 1
