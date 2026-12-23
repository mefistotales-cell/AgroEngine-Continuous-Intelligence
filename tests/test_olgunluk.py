"""Olgunluk karnesi: kararlılık, yazı kalitesi, saha ve yayın ölçümü (ağ ve model yok)."""
from __future__ import annotations

from datetime import datetime, timedelta
import json

import duckdb

from app import olgunluk as o
from app.analysis_queue import Queue

T0 = datetime(2026, 12, 23, 12)
PANEL = {"gunler": {"2026-12-22": 4, "2026-12-23": 5}, "bekleyen": 35, "kararlar": {"onay": 9, "duzeltme": 3, "ret": 1}}


def _ts(saat):
    return (T0 - timedelta(hours=saat)).strftime("%Y%m%dT%H%M%SZ")


def _yazi(**ek):
    return {"status": "editor_review", "baslik": "GİZLİ BAŞLIK", "editor_notlari": [], "uslup_notu": [], "cikarilan_cumleler": [], **ek}


def test_kararlilik_oran_ve_son_hata():
    r = o.kararlilik({_ts(2 * i): ["yazi_masasi"] if i in (5, 20) else [] for i in range(100)}, T0)
    assert r["hafta"] == {"dongu": 85, "hatasiz": 83, "yuzde": 97.6} and r["ay"]["dongu"] == 100
    assert r["son_hatadan_beri_saat"] == 10 and r["en_uzun_ara_saat"] == 2 and r["dusen_adimlar"] == {"Yazı masası": 2}
    assert o.kararlilik({_ts(1): []}, T0)["hafta"]["yuzde"] is None, "az döngüyle oran verilmez"
    assert o.kararlilik({}, T0)["son_hatadan_beri_saat"] is None


def test_kalite_notsuz_yaziyi_sayar_eski_kurallari_saymaz():
    r = o.kalite([_yazi()] * 6 + [_yazi(editor_notlari=["Kopuk kalmış olabilir: ayrıntı"], cikarilan_cumleler=["x", "y"])] * 4
                 + [{"status": "editor_review", "baslik": "eski"}, _yazi(status="red")])
    assert (r["yazi"], r["notsuz"], r["notsuz_yuzde"]) == (10, 6, 60.0)
    assert r["sik_notlar"] == {"Kopuk kalmış olabilir": 4, "Denetimde cümle çıkarıldı": 4}, "yazı başına bir kez, ayrıntısız"
    assert o.kalite([_yazi()])["notsuz_yuzde"] is None


def test_karne_dongude_yazilir_yazi_metni_girmez(tmp_path, monkeypatch):
    kosu, onceki, yarim = (tmp_path / "runs" / _ts(s) for s in (0, 2, 4))
    for k, satir in ((kosu, "ok a"), (onceki, "FAIL agtech"), (yarim, "FAIL match")):
        (k / "pilot-output").mkdir(parents=True)
        (k / "steps.txt").write_text(satir + "\n", encoding="utf-8")
    (onceki / "pilot-output" / "motor-bekcisi.json").write_text("{}", encoding="utf-8")
    db = kosu / "pilot-output" / "research.duckdb"
    q = Queue.load(db)
    q.clock = lambda: T0 - timedelta(days=1)
    q.done("yazi", "a", "k", _yazi())
    q.done("science", "b", "k", {"status": "editor_review", "editor_notlari": []})
    q.save()
    with duckdb.connect(str(db)) as c:
        c.execute("CREATE TABLE server_runs (ts VARCHAR, failed JSON)")
        c.executemany("INSERT INTO server_runs VALUES (?, ?)", [(_ts(6 + 2 * i), "[]") for i in range(30)])
    r = o.calistir(tmp_path / "o", db, kosu, tmp_path / "runs", simdi=T0, panel=PANEL)
    assert r["kararlilik"]["hafta"] == {"dongu": 32, "hatasiz": 31, "yuzde": 96.9}, "yarım kalan koşu sayılmaz"
    assert r["kalite"]["yazi"] == 1 and r["kalite"]["editor"] == PANEL["kararlar"] and r["yayin"] == {"onaylanan": 9, "bekleyen": 35}
    assert [x.split(":")[0] for x in r["eksikler"]] == ["Kararlılık", "Yazı kalitesi", "Saha kanıtı", "Yayın"] and "yüzde 96,9" in r["eksikler"][0]
    metin = (tmp_path / "o" / "olgunluk.json").read_text(encoding="utf-8")
    assert "GİZLİ" not in metin and json.loads(metin)["publish_enabled"] is False
    monkeypatch.setattr(o.server_sync, "panel_onay", lambda: None)
    assert o.calistir(tmp_path / "o", db, kosu, simdi=T0)["yayin"]["onaylanan"] is None, "panel kapalıyken sıfır yazılmaz"
