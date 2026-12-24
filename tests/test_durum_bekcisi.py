"""app/durum_bekcisi.py: bozulan hafıza dosyası motorlardan önce fark edilir, silinmez, son sağlam kopya geri gelir."""
from datetime import datetime, timedelta, timezone
import json
import os
import sqlite3
from contextlib import closing

import pytest

from app import durum_bekcisi as db

T = datetime(2026, 12, 23, 21, 0, tzinfo=timezone.utc)


def _sqlite(yol, n=300):
    with closing(sqlite3.connect(yol)) as c, c:
        c.execute("CREATE TABLE IF NOT EXISTS is_ (k INTEGER PRIMARY KEY, v TEXT)")
        c.executemany("INSERT INTO is_ (v) VALUES (?)", [("x" * 200,)] * n)


def _say(yol):
    with closing(sqlite3.connect(yol)) as c:
        return c.execute("SELECT count(*) FROM is_").fetchone()[0]


@pytest.fixture
def state(tmp_path):
    (tmp_path / "neden").mkdir()
    (tmp_path / "havuz.json").write_text('{"konular": {"a": 1}}', encoding="utf-8")
    (tmp_path / "neden" / "resmi-kanit.json").write_text('{"kanit": [1, 2]}', encoding="utf-8")
    _sqlite(tmp_path / "kuyruk.sqlite3")
    return tmp_path


def test_saglam_dosyaya_dokunulmaz_ve_degismeyen_yeniden_kopyalanmaz(state):
    once = {y: y.read_bytes() for y in state.rglob("*") if y.is_file()}
    r = db.calistir(state, T)
    assert (r["bakilan"], r["kopyalanan"], r["onarilan"], r["yedeksiz"]) == (3, 3, [], []) and r["publish_enabled"] is False
    assert all(y.read_bytes() == v for y, v in once.items())
    assert db.calistir(state, T)["kopyalanan"] == 0 and not (state / db.KENAR).exists()


@pytest.mark.parametrize("boz", [lambda v: b"", lambda v: v[:len(v) // 2], lambda v: b"\x00\xff\x13bozuk" * 40])
def test_bozulan_dosya_kenara_alinir_son_saglam_kopya_gelir(state, boz):
    db.calistir(state, T)
    saglam = (state / "havuz.json").read_bytes()
    bozuk = {}
    for ad in ("havuz.json", "neden/resmi-kanit.json", "kuyruk.sqlite3"):
        bozuk[ad] = boz((state / ad).read_bytes())
        (state / ad).write_bytes(bozuk[ad])
    r = db.calistir(state, T + timedelta(hours=1))
    assert {x["dosya"] for x in r["onarilan"]} == set(bozuk) and not r["yedeksiz"]
    assert (state / "havuz.json").read_bytes() == saglam and _say(state / "kuyruk.sqlite3") == 300
    kenar = {y.name: y.read_bytes() for y in (state / db.KENAR).iterdir()}
    assert kenar["20261223T220000Z-neden-resmi-kanit.json"] == bozuk["neden/resmi-kanit.json"]  # bozuk hâli silinmedi
    assert db.calistir(state, T + timedelta(hours=2))["onarilan"] == []


def test_gecerli_json_ama_yanlis_bicim_de_bozuktur(state):
    db.calistir(state, T)
    (state / "havuz.json").write_text("[null, 1]", encoding="utf-8")
    r = db.calistir(state, T + timedelta(hours=1))
    assert "dict beklenirken list" in r["onarilan"][0]["neden"] and json.loads((state / "havuz.json").read_text())["konular"] == {"a": 1}


def test_kopyasi_olmayan_bozuk_dosya_bildirilir_motor_bastan_kurar(state):
    (state / "havuz.json").write_text('{"kon', encoding="utf-8")
    r = db.calistir(state, T)
    assert [x["dosya"] for x in r["yedeksiz"]] == ["havuz.json"] and not (state / "havuz.json").exists()
    assert [y.name for y in (state / db.KENAR).iterdir()] == ["20261223T210000Z-havuz.json"]


def test_bozuk_dosya_saglam_kopyanin_ustune_yazilmaz(state):
    db.calistir(state, T)
    (state / "havuz.json").write_text("", encoding="utf-8")
    os.utime(state / "havuz.json", (9e8, 9e8))
    db.calistir(state, T + timedelta(hours=1))
    assert json.loads((state / db.KOPYA / "havuz.json").read_text()) == {"konular": {"a": 1}}


def test_elle_silinen_dosya_geri_getirilmez(state):
    db.calistir(state, T)
    (state / "havuz.json").unlink()
    r = db.calistir(state, T + timedelta(hours=1))
    assert not (state / "havuz.json").exists() and r["onarilan"] == r["yedeksiz"] == []


def test_yazan_surec_varken_dosya_bozuk_sayilmaz(state):
    with closing(sqlite3.connect(state / "kuyruk.sqlite3")) as c:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("BEGIN IMMEDIATE")
        c.execute("INSERT INTO is_ (v) VALUES ('yarim')")
        r = db.calistir(state, T)
        c.rollback()
    assert r["onarilan"] == r["yedeksiz"] == [] and _say(state / "kuyruk.sqlite3") == 300


def test_bozuk_tuik_dosyasi_ayni_dongude_yeniden_iner(state):
    (state / "tuik.duckdb").write_bytes(b"bozuk")
    (state / "stamps").mkdir()
    (state / "stamps" / "tuik_tazele").touch()
    r = db.calistir(state, T)
    assert r["yedeksiz"][0]["dosya"] == "tuik.duckdb" and not (state / "stamps" / "tuik_tazele").exists()


def test_kopya_alinamazsa_dongu_surer(state, monkeypatch):
    monkeypatch.setattr(db, "_kopyala", lambda *a: (_ for _ in ()).throw(OSError(28, "No space left on device")))
    r = db.calistir(state, T)
    assert len(r["kopya_hatasi"]) == 3 and r["onarilan"] == []


def test_komut_raporu_yazar(state, tmp_path):
    db.main([str(tmp_path / "out"), "--state", str(state)])
    assert json.loads((tmp_path / "out" / db.RAPOR).read_text())["bakilan"] == 3
