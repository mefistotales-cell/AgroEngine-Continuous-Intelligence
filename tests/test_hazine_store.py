"""Parquet hazine: gidiş-dönüş birebir, kısıtlar korunur, yalnız değişen tablo yazılır, bozuk dosya kurulmaz."""
import json

import duckdb
import pytest

from app import hazine_store as hs


def _arsiv(path):
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, recorded TIMESTAMPTZ, "
                   "payload JSON, tags VARCHAR[], meta MAP(VARCHAR, VARCHAR), score DOUBLE, PRIMARY KEY (kind, key, digest))")
        db.execute("INSERT INTO knowledge_entries VALUES "
                   "('research', 'a', 'd1', '2026-12-10 10:00:00+03', '{\"x\": 1}', ['yem'], MAP {'k': 'v'}, 1.5), "
                   "('research', 'b', 'd2', NULL, NULL, [], MAP {}, NULL), "
                   "('technology', 'c', 'd3', '2026-12-09 00:00:00+00', '[1, 2]', ['a', NULL], MAP {'ü': 'ş'}, -0.25)")
        db.execute("CREATE TABLE intake_sightings (id BIGINT UNIQUE, seen DATE, ok BOOLEAN)")
        db.execute("INSERT INTO intake_sightings SELECT i, DATE '2026-01-01' + i::INTEGER, i % 2 = 0 FROM range(500) t(i)")


def test_gidis_donus_birebir_ve_kisitlar_korunur(tmp_path):
    a, h = tmp_path / "research.duckdb", tmp_path / "hazine"
    _arsiv(a)
    r = hs.yaz(a, h)
    assert sorted(r["yazilan"]) == ["intake_sightings", "knowledge_entries"]
    m = json.loads((h / "MANIFEST.json").read_text(encoding="utf-8"))
    assert m["veritabanlari"]["research"]["tablolar"]["intake_sightings"]["satir"] == 500
    assert hs.kur(h, tmp_path / "kurulan.duckdb", "research") == {"tablo": 2, "satir": 503}
    assert hs.dogrula(a, h) == [] and hs.dogrula(tmp_path / "kurulan.duckdb", h, "research") == []
    with duckdb.connect(str(tmp_path / "kurulan.duckdb")) as db:
        with pytest.raises(duckdb.ConstraintException):
            db.execute("INSERT INTO knowledge_entries (kind, key, digest) VALUES ('research', 'a', 'd1')")
        with pytest.raises(duckdb.ConstraintException):
            db.execute("INSERT INTO intake_sightings VALUES (1, NULL, NULL)")
        assert db.execute("SELECT meta['ü'], tags FROM knowledge_entries WHERE key = 'c'").fetchone() == ("ş", ["a", None])


def test_yalniz_degisen_tablo_yazilir_ve_dusen_tablo_kaldirilir(tmp_path):
    a, h = tmp_path / "research.duckdb", tmp_path / "hazine"
    _arsiv(a)
    hs.yaz(a, h)
    once = (h / "research" / "intake_sightings.parquet").read_bytes()
    assert hs.yaz(a, h)["yazilan"] == []
    with duckdb.connect(str(a)) as db:
        db.execute("INSERT INTO knowledge_entries (kind, key, digest) VALUES ('research', 'yeni', 'd9')")
    r = hs.yaz(a, h)
    assert r["yazilan"] == ["knowledge_entries"] and "intake_sightings" in r["ayni"]
    assert (h / "research" / "intake_sightings.parquet").read_bytes() == once
    with duckdb.connect(str(a)) as db:
        db.execute("DROP TABLE intake_sightings")
    assert hs.yaz(a, h)["kaldirilan"] == ["intake_sightings"]
    assert not (h / "research" / "intake_sightings.parquet").exists()


def test_ozet_sira_ve_saat_diliminden_bagimsiz(tmp_path):
    a, b = tmp_path / "a.duckdb", tmp_path / "b.duckdb"
    for p, sira in ((a, "ASC"), (b, "DESC")):
        with duckdb.connect(str(p)) as db:
            db.execute("SET TimeZone = 'Europe/Istanbul'")
            db.execute(f"CREATE TABLE t AS SELECT i, TIMESTAMPTZ '2026-12-10 12:00:00+00' + to_minutes(i) AS z "
                       f"FROM range(100) r(i) ORDER BY i {sira}")
    with hs._baglan(a, read_only=True) as x, hs._baglan(b, read_only=True) as y:
        assert hs.ozet(x, "t") == hs.ozet(y, "t")


def test_bozuk_parquet_kurulmaz_yarim_dosya_kalmaz(tmp_path):
    a, h = tmp_path / "research.duckdb", tmp_path / "hazine"
    _arsiv(a)
    hs.yaz(a, h)
    m = json.loads((h / "MANIFEST.json").read_text(encoding="utf-8"))
    m["veritabanlari"]["research"]["tablolar"]["intake_sightings"]["satir"] = 499
    (h / "MANIFEST.json").write_text(json.dumps(m), encoding="utf-8")
    hedef = tmp_path / "kur.duckdb"
    with pytest.raises(ValueError, match="intake_sightings"):
        hs.kur(h, hedef, "research")
    assert not hedef.exists() and not list(tmp_path.glob("*.kuruluyor*"))
    assert hs.main(["dogrula", str(a), str(h)]) == 1
    with pytest.raises(FileNotFoundError):
        hs.kur(h, hedef, "yok")


def test_gecersiz_ad_reddedilir(tmp_path):
    with pytest.raises(ValueError):
        hs.yaz(tmp_path / "research.duckdb", tmp_path / "h", ad="x; DROP")
