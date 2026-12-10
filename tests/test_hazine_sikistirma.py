"""Hazine köprüsü: 80 MB eşiğini geçen arşiv içerik ve kısıtlar korunarak sıkıştırılır; hiçbir satır silinmez."""
import duckdb
import pytest

from app import consistency as c


def _arsiv(path, n=20000):
    """Parça parça yazılıp yarısı silinmiş tablo: yeniden yazım dosyayı küçültür."""
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload VARCHAR, "
                   "PRIMARY KEY (kind, key, digest))")
        for j in range(0, n, 1000):
            db.execute("INSERT INTO knowledge_entries SELECT 'research', 'k' || (i + ?), 'd' || (i + ?), "
                       "md5(i::VARCHAR) || md5((i + 1)::VARCHAR) FROM range(?) t(i)", [j, j, min(1000, n - j)])
            db.execute("CHECKPOINT")
        db.execute("DELETE FROM knowledge_entries WHERE hash(key) % 2 = 0")
        db.execute("CHECKPOINT")


def test_esik_altinda_dokunulmaz(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a, 100)
    once = a.read_bytes()
    assert c.shrink_if_large(a) is None and a.read_bytes() == once
    assert c.shrink_if_large(tmp_path / "yok.duckdb", limit=0) is None


def test_esik_ustunde_kucultur_icerik_ve_anahtar_korunur(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a)
    parmak = c._fingerprint(a)
    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] and r["after"] < r["before"]
    assert a.stat().st_size == r["after"] and c._fingerprint(a) == parmak
    assert not list(tmp_path.glob("*.shrink*"))
    with duckdb.connect(str(a)) as db:
        k, d = db.execute("SELECT key, digest FROM knowledge_entries LIMIT 1").fetchone()
        with pytest.raises(duckdb.ConstraintException):  # mükerrer engeli yerinde
            db.execute("INSERT INTO knowledge_entries VALUES ('research', ?, ?, 'z')", [k, d])


def test_kucultmezse_eski_dosya_kalir(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    _arsiv(a, 500)
    sayac = iter([({"t": 1}, []), ({"t": 2}, [])])  # içerik farklı görünürse yer değiştirmez
    monkeypatch.setattr(c, "_fingerprint", lambda p: next(sayac))
    once = a.stat().st_size
    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is False and r["same_content"] is False and a.stat().st_size == once
    assert not list(tmp_path.glob("*.shrink*"))


def test_run_komutu_sikistirma_hatasinda_durmaz(tmp_path, monkeypatch, capsys):
    a = tmp_path / "research.duckdb"
    _arsiv(a, 10)
    monkeypatch.setattr(c, "run", lambda archive: ([], {}))
    monkeypatch.setattr(c, "shrink_if_large", lambda archive: (_ for _ in ()).throw(RuntimeError("disk")))
    c.main(["run", "--archive", str(a)])
    assert "Hazine sıkıştırılamadı: disk" in capsys.readouterr().out
