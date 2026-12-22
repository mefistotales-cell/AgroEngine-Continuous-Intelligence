"""Yazı masası: haber değerine göre seçim, uygulanabilirlik dosyası, yazı ve kuyruk (ağ ve model yok)."""
from __future__ import annotations

import json

import pytest

from app import knowledge, makale, uygulanabilirlik, yazi_masasi as ym, yenilik_takibi as yt
from app.analysis_queue import Queue
from tests.ornek_yazi import UYGUN, yazi
from tests.test_yenilik_takibi import CIKTI, _hazine, _opener, _rota as _sirali

DUZELT = {"verdict": "düzeltilmeli", "issues": ["Kesinlik abartılı"]}


@pytest.fixture(autouse=True)
def _agsiz(monkeypatch):
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])


def _hazir(tmp_path, **degis):
    db = _hazine(tmp_path)
    yt.calistir(None, db, db, rota=_sirali({**CIKTI, **degis}), opener=_opener())
    return db


def _denetci(*kararlar):
    sira = list(kararlar)
    return lambda payload, system, validate: json.dumps(sira.pop(0))


def _calis(db, *yazilar, denetci=(UYGUN,), **ek):
    cagri, sira = [], list(yazilar) or [yazi()]

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
    r = ym.calistir(None, db, db, rota=rota, denetci=denetci if callable(denetci) else _denetci(*denetci), opener=_opener(), **ek)
    return r, cagri


def _gorev(db):
    return next(t for t in Queue.load(db).tasks.values() if t["kind"] == "yazi")


def test_yazi_uygulanabilirlik_dosyasiyla_yazilir_ve_tekrar_yazilmaz(tmp_path):
    db = _hazir(tmp_path)
    r, cagri = _calis(db, yazi(ek="Su kullanımı yüzde 38 azaldı."))
    assert r["yazi"] == 1 and r["publish_enabled"] is False
    assert [k["tur"] for k in cagri[0]["kaynaklar"]] == ["ana araştırma", "Türkiye üretimi", "Türkiye iklimi"], "pamuk haritası dosyada"
    notlar = cagri[0]["notlar"]
    assert notlar["fayda"] == CIKTI["fayda"] and notlar["nasil_uygulanir"] == CIKTI["nasil_uygulanir"]
    assert "bilinmiyor" not in json.dumps(notlar, ensure_ascii=False) and "turkey_fit" not in notlar["yenilik"]
    s = _gorev(db)["result"]
    assert s["bicim"] == makale.BICIM and s["kategori"] == "Araştırma yazısı" and "?" not in s["govde"] and "https://doi.org/10.1234/drip.0" in s["govde"]
    r, cagri = _calis(db, denetci=())
    assert (r["konu"], r["aday"]) == (1, 0) and cagri == [], "aynı girdiyle yapay zekâ ikinci kez çağrılmaz"


def test_eski_bicimdeki_yazi_yeniden_yazilir(tmp_path):
    db = _hazir(tmp_path)
    q = Queue.load(db)
    konu = next(e["key"] for e in knowledge.latest(db, ["technology"]) if e["origin"] == yt.KAYNAK)
    q.done("yazi", konu, "eski-girdi", {"status": "editor_review", "govde": "Kısaca\nSorun ne", "baslik": "Eski"})
    q.save()
    assert _calis(db)[0]["yazi"] == 1 and _gorev(db)["result"]["bicim"] == makale.BICIM


def test_uydurma_sayi_duzeltmeye_gider(tmp_path):
    r, cagri = _calis(_hazir(tmp_path), yazi(ek="Gelir yüzde 77 arttı."), yazi())
    assert r["yazi"] == 1 and "77" in cagri[1]["duzeltmeler"][0] and cagri[1]["onceki_yazi"]


def test_denetimden_gecmeyen_yazi_editore_gitmez(tmp_path):
    db = _hazir(tmp_path)
    r, _ = _calis(db, denetci=(DUZELT, DUZELT, DUZELT))
    assert r["yazi"] == 0 and r["denetimden_gecmedi"] == 1
    assert _gorev(db)["status"] == "pending" and "Kesinlik abartılı" in _gorev(db)["last_error"]


def test_denetim_kesintisinde_yazi_bekler_saglayici_yoksa_gorev_acilmaz(tmp_path):
    def hata(*a, **k):
        raise RuntimeError("HTTP 429")
    db = _hazir(tmp_path)
    r, _ = _calis(db, denetci=hata)
    assert r["yazi"] == 0 and r["hata"] == 1

    def yok(*a, **k):
        raise RuntimeError("Model credentials or model ID not configured")
    (tmp_path / "b").mkdir()
    db = _hazir(tmp_path / "b")
    r = ym.calistir(None, db, db, rota=yok, opener=_opener())
    assert r["bekleyen"] == 1 and r["hata"] == 0 and not [t for t in Queue.load(db).tasks.values() if t["kind"] == "yazi"]


def _kart(sorun="", sonuclar=(), **r):
    return {"record": {"name": "n", "species": "", "field_trial": "", "evidence_level": "", **r}, "sorun": sorun, "sonuclar": list(sonuclar)}


@pytest.mark.parametrize("kart, secilir", [
    (_kart(species="pamuk", field_trial="iki sezon tarla denemesi"), True),
    (_kart(species="muz", evidence_level="bahçe denemesi", sonuclar=[{"sayi": "12"}]), True),
    (_kart(species="süt sığırı", field_trial="ahır denemesi", sorun="yem pahalı"), True),
    (_kart(species="pamuk", evidence_level="laboratuvar çalışması", sonuclar=[{"sayi": "3"}]), False),
    (_kart(species="mısır", name="TELA GDO'lu mısır", field_trial="tarla denemesi", sonuclar=[{"sayi": "40"}]), False),
    (_kart(species="soya", principle="transgenic soybean line", field_trial="tarla denemesi"), False),
    (_kart(species="böcek unu"), False),
    (_kart(species="şarap", field_trial="Saha veya sera denemesi belirtilmemiş"), False),
])
def test_haber_degeri(kart, secilir):
    assert (ym.haber_degeri(kart) is not None) is secilir


def test_haber_degeri_yuksek_konu_once_yazilir(tmp_path):
    db = _hazine(tmp_path, n=2)
    zayif = {**CIKTI, "ad": "Pamukta örtü", "saha_denemesi": "tarla denemesi", "sonuclar": []}
    yt.calistir(None, db, db, rota=_sirali(zayif, {**CIKTI, "ad": "Damla"}), opener=_opener())
    r, cagri = _calis(db, en_cok=1)
    assert (r["konu"], r["aday"], r["bekleyen"]) == (2, 1, 1) and cagri[0]["notlar"]["yenilik"]["name"] == "Damla"


def test_editorun_onayladigi_eksik_soru_cevap_degil_yazi_olur(tmp_path):
    db, inceleme = _hazine(tmp_path), tmp_path / "reviewed"
    inceleme.mkdir()
    q = Queue.load(db)
    for ad, konu in (("a1", "Drip irrigation spreads in cotton"), ("b2", "TELA maize, a genetically modified crop"), ("c3", "FAOSTAT karşılaştırması")):
        doi = [] if ad == "c3" else [{"url": f"https://doi.org/10.1234/{ad}", "excerpt": "cotton"}]
        (inceleme / f"{ad}.json").write_text(json.dumps({"review_status": "reviewed", "gap": konu, "sources": doi}), encoding="utf-8")
        q.done("draft", ad, "g", {"status": "editor_review", "draft": "Hangi sorunu çözüyor?"})
    q.save()
    r, cagri = _calis(db, incelenen=inceleme)
    assert (r["konu"], r["yazi"]) == (1, 1) and cagri[0]["notlar"]["dunyadaki_gelisme"].startswith("Drip")
    assert _gorev(db)["subject"] == "taslak|a1"
