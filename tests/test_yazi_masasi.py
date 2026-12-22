"""Yazı masası: yazar, kod süzgeci, bağımsız denetçi, düzeltme turu ve kuyruk (ağ ve model yok)."""
from __future__ import annotations

import json

from app import knowledge, yazi_masasi as ym, yenilik_takibi as yt
from app.analysis_queue import Queue
from tests.test_yenilik_takibi import CIKTI, ONERI, _hazine, _opener

DOLGU = "Pamukta toprak altı damla sulama, suyu kök bölgesine borularla verir ve karık sulamayla karşılaştırılmıştır. " * 2


def _yazi(ek=""):
    return {"baslik": "Pamukta toprak altı damla sulama", "bolumler": [
        {"baslik": b, "metin": DOLGU + (ek if b == "Kısaca" else "")} for b in ym.BOLUMLER]}


def _hazir(tmp_path):
    db = _hazine(tmp_path)
    yt.calistir(None, db, db, rota=lambda p, system=None, validate=None: json.dumps(
        CIKTI if system.startswith("Sen tarım ve") else ONERI), opener=_opener())
    assert [e for e in knowledge.latest(db, ["technology"]) if e["payload"].get("oneri_taslagi")]
    return db


def _denetci(*kararlar):
    sira = list(kararlar)
    return lambda payload, system, validate: json.dumps(sira.pop(0))


UYGUN = {"verdict": "uygun", "issues": []}
DUZELT = {"verdict": "düzeltilmeli", "issues": ["Kesinlik abartılı"]}


def test_denetimden_gecen_yazi_kaydedilir_ve_tekrar_yazilmaz(tmp_path):
    db, cagri = _hazir(tmp_path), []

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(_yazi(" Su kullanımı yüzde 38 azaldı."))
    r = ym.calistir(tmp_path / "o", db, db, rota=rota, denetci=_denetci(UYGUN), opener=_opener())
    assert "Yatırım maliyeti" not in ym.BOLUMLER and "Sorun ne, neden oluyor" in ym.BOLUMLER
    assert r["yazi"] == 1 and r["publish_enabled"] is False
    s = next(t for t in Queue.load(db).tasks.values() if t["kind"] == "yazi")["result"]
    assert "Çukurova'da nasıl denenir" in s["govde"] and ym.OZET_NOTU in s["govde"] and "https://doi.org/" in s["govde"]
    assert ym.calistir(None, db, db, rota=rota, denetci=_denetci(), opener=_opener())["aday"] == 0 and len(cagri) == 1


def test_uydurma_sayi_duzeltmeye_gider(tmp_path):
    db, cagri = _hazir(tmp_path), []

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(_yazi(" Gelir yüzde 77 arttı." if len(cagri) == 1 else ""))
    assert ym.calistir(None, db, db, rota=rota, denetci=_denetci(UYGUN), opener=_opener())["yazi"] == 1
    assert "77" in cagri[1]["duzeltmeler"][0] and cagri[1]["onceki_yazi"]


def test_denetci_iki_kez_reddederse_yazi_editore_gitmez(tmp_path):
    db = _hazir(tmp_path)
    r = ym.calistir(None, db, db, rota=lambda *a, **k: json.dumps(_yazi()), denetci=_denetci(DUZELT, DUZELT), opener=_opener())
    assert r["yazi"] == 0 and r["denetimden_gecmedi"] == 1
    t = next(t for t in Queue.load(db).tasks.values() if t["kind"] == "yazi")
    assert t["status"] == "pending" and "Kesinlik abartılı" in t["last_error"]


def test_denetim_kesintisinde_yazi_bekler(tmp_path):
    def hata(*a, **k):
        raise RuntimeError("HTTP 429")
    db = _hazir(tmp_path)
    r = ym.calistir(None, db, db, rota=lambda *a, **k: json.dumps(_yazi()), denetci=hata, opener=_opener())
    assert r["yazi"] == 0 and r["hata"] == 1


def test_suzgec_bolum_ve_uzunluk():
    y = _yazi()
    assert ym.suzgec(y, "") == []
    y["bolumler"].pop()
    assert "Bölümler eksik" in ym.suzgec(y, "")[0]
