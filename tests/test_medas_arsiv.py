"""MEDAS il tablosu research.duckdb'den kardeş tuik.duckdb'ye taşınır; okuyucular aynı sonucu alır (10 Aralık 2026)."""
import pytest

duckdb = pytest.importorskip("duckdb")

from app import consistency, official_tables as ot  # noqa: E402

SATIRLAR = [("TÜİK MEDAS", "Sebzeler", "crop_production", "Üretim Miktarı", "Ton", "01.13.34.00.01", "Domates (Sofralık)",
             "tomato", "Adana", "1", str(yil), str(100 + yil), "abc123def456") for yil in range(2004, 2026)]


def _eski_hazine(path):
    with duckdb.connect(str(path)) as db:
        db.execute(ot.MEDAS_DDL)
        db.executemany("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", SATIRLAR)
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR)")
        db.execute("INSERT INTO knowledge_entries VALUES ('research', 'k1')")


def test_tasima_satirlari_korur_hazineden_duser_ve_tekrar_etmez(tmp_path):
    arsiv = tmp_path / "research.duckdb"
    _eski_hazine(arsiv)
    assert ot.migrate_medas(arsiv) is True
    with duckdb.connect(str(arsiv), read_only=True) as db:
        tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        assert "regional_statistics" not in tablolar and "knowledge_entries" in tablolar
        assert db.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0] == 1
    with duckdb.connect(str(tmp_path / "tuik.duckdb"), read_only=True) as db:
        assert sorted(db.execute("SELECT * FROM regional_statistics").fetchall()) == sorted(SATIRLAR)
    assert ot.migrate_medas(arsiv) is False  # ikinci çalıştırma bir şey yapmaz


def test_okuyucu_kardes_dosyadan_ayni_satirlari_alir(tmp_path):
    arsiv = tmp_path / "research.duckdb"
    _eski_hazine(arsiv)
    with duckdb.connect(str(arsiv), read_only=True) as db:
        once = sorted(map(str, consistency.load(db)))
    ot.migrate_medas(arsiv)
    with duckdb.connect(str(arsiv), read_only=True) as db:
        assert sorted(map(str, consistency.load(db))) == once and len(once) == len(SATIRLAR)
        assert "regional_statistics" in {r[0] for r in db.execute("SHOW TABLES").fetchall()}  # geçici görünüm
    with duckdb.connect(str(arsiv), read_only=True) as db:  # görünüm dosyaya yazılmaz
        assert db.execute("SELECT count(*) FROM duckdb_views() WHERE view_name='regional_statistics' AND NOT temporary").fetchone()[0] == 0


def test_kardes_dosya_yoksa_okuyucu_bos_doner(tmp_path):
    arsiv = tmp_path / "research.duckdb"
    with duckdb.connect(str(arsiv)) as db:
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR)")
    with duckdb.connect(str(arsiv), read_only=True) as db:
        assert consistency.load(db) == [] and ot.medas_view(db) is False


def test_hedefte_eksik_satir_varsa_hazineden_dusurulmez(tmp_path):
    arsiv = tmp_path / "research.duckdb"
    _eski_hazine(arsiv)
    with duckdb.connect(str(tmp_path / "tuik.duckdb")) as db:  # hedefte daha az satır: üzerine yazılmaz, düşürme de olmaz
        db.execute(ot.MEDAS_DDL)
        db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", SATIRLAR[0])
    with pytest.raises(RuntimeError):
        ot.migrate_medas(arsiv)
    with duckdb.connect(str(arsiv), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM regional_statistics").fetchone()[0] == len(SATIRLAR)


def test_store_medas_tuik_dosyasina_yazar(tmp_path, monkeypatch):
    arsiv = tmp_path / "research.duckdb"
    _eski_hazine(arsiv)
    ot.store_medas(arsiv)
    with duckdb.connect(str(arsiv), read_only=True) as db:
        assert "regional_statistics" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    with duckdb.connect(str(tmp_path / "tuik.duckdb"), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM regional_statistics").fetchone()[0] > 0
