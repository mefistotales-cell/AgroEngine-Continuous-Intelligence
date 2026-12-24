"""app/editor_hafizasi.py: paneldeki kararlar sonraki yazıların yazarına ulaşır, reddedilen konu yeniden yazılmaz (ağ ve model yok)."""
from __future__ import annotations

import json

import pytest

from app import cozum_uretici as cu, editor_hafizasi as eh, panel_besleme as pb, panel_rbac, uygulanabilirlik, yazi_masasi as ym
from app.analysis_queue import Queue
from tests.ornek_yazi import UYGUN, yazi
from tests.test_cozum_uretici import T0, _cevap
from tests.test_cozum_uretici import _hazine as _sorun_hazinesi
from tests.test_panel_besleme import YONETICI
from tests.test_yazi_masasi import _hazir
from tests.test_yenilik_takibi import _opener


@pytest.fixture(autouse=True)
def _ortam(tmp_path, monkeypatch):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "panel.sqlite3"))
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])


def _k(karar, gerekce="", baslik="Mısırda damla sulama", konu="", gun="2026-12-23"):
    return {"konu": konu, "baslik": baslik, "karar": karar, "gerekce": gerekce, "gun": gun}


def _v(*kararlar, ornekler=()):
    return {"kararlar": list(kararlar), "ornekler": list(ornekler)}


def _yaz(db, kararlar=None):
    cagri = []

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(yazi())
    return ym.calistir(None, db, db, rota=rota, denetci=lambda *a, **k: json.dumps(UYGUN), opener=_opener(), kararlar=kararlar), cagri


@pytest.mark.parametrize("madde, tur", [
    ("Üçüncü halka kaybolmuş, geçiş kopuk", "akis"), ("Teknik terimler anlaşılmıyor", "dil"), ("Yüzde 77 sayısını çıkar", "sayi"),
    ("Bu iddianın kaynağı yok", "kaynak"), ("Aynı cümle iki kez geçiyor", "tekrar"), ("Türkiye'de nasıl uygulanacağı belli değil", "uyum"),
    ("Konu gereksiz, yazmaya değmez", "konu"), ("Buna bir bak istersen", "diger"),
    ("Karşılaştırma olmayacak", "kiyas"), ("Hangi ilde yapıldığı yazılmamış", "sayi"), ("Neden sonuç ilişkisi kurulmamış", "akis"), ("Son paragraf öncekini aynen söylüyor", "tekrar")])
def test_uyari_turu_sozcuklerinden_okunur(madde, tur):
    assert tur in eh.turleri(madde)


def test_gerekce_maddelerine_bolunur_kisa_soz_sayilmaz():
    assert eh.maddeler("1. Giriş kopuk olmuş.\n2) Yüzde 77 sayısını çıkar; başlığı sadeleştir\n- Olmamış") == ["Giriş kopuk olmuş.", "Yüzde 77 sayısını çıkar", "başlığı sadeleştir"]


def test_yazara_en_sik_uyari_once_ve_editorun_sozuyle_gider():
    v = _v(_k("duzeltme", "Geçişler kopuk, akmıyor"), _k("duzeltme", "Yüzde 77 sayısını çıkar", "Buğdayda ekim"), _k("ret", "Paragraflar arasında geçiş yok"), _k("onay"),
           ornekler=[{"once": "a", "sonra": "b"}])
    g = eh.yazara(v, "buğday")
    assert [(x["kac_kez"], x["editorun_sozu"][0]) for x in g["editor_kurallari"]] == [(2, "Paragraflar arasında geçiş yok"), (1, "Yüzde 77 sayısını çıkar")]
    assert g["editor_ornekleri"] == [{"once": "a", "sonra": "b"}]
    assert eh.yazara(None) == eh.yazara({}) == eh.yazara(_v(_k("onay"))) == {}, "uyarı yoksa yazarın gördüğü metin değişmez"


def test_ayni_urune_soylenmis_soz_once_gelir_boy_sinirli():
    v = _v(_k("duzeltme", "Geçiş kopuk: pamuk", "Pamukta sulama"), *(_k("duzeltme", f"Geçiş kopuk {i} " + "x" * 900, "Mısırda ekim") for i in range(9)))
    (kural,) = eh.yazara(v, "pamuk")["editor_kurallari"][:1]
    assert kural["editorun_sozu"][0] == "Geçiş kopuk: pamuk" and kural["kac_kez"] == 10 and len(kural["editorun_sozu"]) == eh.EN_COK_SOZ
    assert len(json.dumps(eh.yazara(v, "pamuk"))) < 6000


def test_konu_secimi_uyarisi_yazara_gitmez_secime_gider():
    v = _v(_k("ret", "Konu gereksiz, yazmaya değmez", "Mısırda tohum kaplama ile çimlenme", "yazi|a"))
    assert eh.yazara(v) == {} and eh.reddedilen(v) == {"yazi|a"}
    r = eh.konu_retleri(v)
    assert eh.benzer_ret("Mısır tohumunda kaplama ve çimlenme hızı", r) and not eh.benzer_ret("Pamuk tohumunda kaplama ve çimlenme hızı", r)
    assert not eh.benzer_ret("Mısırda damla sulama", r)
    assert eh.konu_retleri(_v(_k("ret", "Geçişler kopuk, akmıyor"))) == [], "üslubu yüzünden reddedilen konu geriye düşmez"


def test_son_karar_gecerlidir():
    v = _v(_k("ret", "Geçişler kopuk", konu="yazi|a"), _k("duzeltme", "Girişi düzelt lütfen", konu="yazi|a"))
    assert eh.reddedilen(v) == set()


def test_ozet_yalniz_sayi_tasir():
    v = _v(_k("onay", gun="2026-12-14"), _k("duzeltme", "GİZLİ geçiş kopuk"), _k("ret", "Konu gereksiz olmuş", "GİZLİ başlık", "yazi|GİZLİ"), ornekler=[{"once": "GİZLİ", "sonra": "GİZLİ"}])
    o = eh.ozet(v)
    assert o["kararlar"] == {"onay": 1, "duzeltme": 1, "ret": 1} and o["uyarilar"] == {"akis": 1, "konu": 1} and o["elle_duzeltilen_cumle"] == 1
    assert o["haftalar"] == {"2026-51": {"onay": 1, "duzeltme": 0, "ret": 0}, "2026-52": {"onay": 0, "duzeltme": 1, "ret": 1}}
    assert "GİZLİ" not in json.dumps(o, ensure_ascii=False) and eh.ozet({}) == {"okundu": False}


def test_panel_karari_sonraki_yazinin_yazarina_ulasir(tmp_path):
    """Uçtan uca: editör bir yazıda düzeltme ister; sistem başka bir yazıyı yazarken bu uyarıyı görür, metni hazineye yazmaz."""
    db = _hazir(tmp_path)
    assert _yaz(db)[1][0].get("editor_kurallari") is None and pb.besle(db)["eklenen"] == 1
    (ilk,) = panel_rbac.get_approval_queue(YONETICI)
    gerekce = "Üçüncü halka kaybolmuş, geçiş kopuk."
    panel_rbac.request_revision(YONETICI, ilk["id"], gerekce)
    panel_rbac.update_content(YONETICI, ilk["id"], {"summary": ilk["summary"].replace("Temmuz ortasında", "Temmuzun tam ortasında", 1)})
    v = json.loads(json.dumps(pb.editor_kararlari()))
    assert [(k["karar"], k["gerekce"]) for k in v["kararlar"]] == [("duzeltme", gerekce)] and v["kararlar"][0]["konu"].startswith("yazi|")
    assert len(v["ornekler"]) == 1 and "Temmuzun tam" in v["ornekler"][0]["sonra"] and "Temmuzun" not in v["ornekler"][0]["once"]
    assert YONETICI.username not in json.dumps(v)

    (tmp_path / "iki").mkdir()
    yeni = _hazir(tmp_path / "iki")
    r, cagri = _yaz(yeni, v)
    assert r["yazi"] == 1 and cagri[0]["editor_kurallari"][0]["editorun_sozu"] == [gerekce] and "editor_istegi" not in cagri[0]
    assert r["editor_hafizasi"]["kararlar"]["duzeltme"] == 1 and gerekce not in json.dumps([r, Queue.load(yeni).tasks], ensure_ascii=False, default=str)


def test_reddedilen_konu_yeniden_yazilmaz_istek_varsa_yazilir(tmp_path):
    db = _hazir(tmp_path)
    _yaz(db), pb.besle(db)
    panel_rbac.reject_content(YONETICI, panel_rbac.get_approval_queue(YONETICI)[0]["id"], "Konu gereksiz olmuş")
    v = pb.editor_kararlari()
    (tmp_path / "iki").mkdir()
    r, cagri = _yaz(_hazir(tmp_path / "iki"), v)
    assert (r["reddedilen"], r["yazi"]) == (1, 0) and cagri == []


def test_benzeri_reddedilen_konu_elenmez_sona_iner(tmp_path, monkeypatch):
    sira = []
    monkeypatch.setattr(eh, "benzer_ret", lambda metin, retler: metin == "ilk")
    konu = lambda ad: {"anahtar": ad, "puan": 9 if ad == "ilk" else 5, "tarih": "2026-12-23", "doi": [], "notlar": {}, "arama": "", "urun_metni": ad, "ulke": "", "iliski": {}}
    monkeypatch.setattr(ym, "_arastirma_konulari", lambda *a: [konu("ilk"), konu("son")])
    monkeypatch.setattr(ym, "_uymayan", lambda k: sira.append(k["anahtar"]) or True)
    r, _ = _yaz(_hazir(tmp_path), _v())
    assert sira == ["son", "ilk"] and r["geriye_dusen"] == 1 and r["uymayan"] == 2


def test_cozum_yazari_da_onceki_uyarilari_gorur(tmp_path):
    db, gelen = _sorun_hazinesi(tmp_path), []

    def rota(p, system=None, validate=None):
        gelen.append((system == cu.SISTEM, json.loads(p)))
        return json.dumps(_cevap() if system == cu.SISTEM else yazi("sorun", kaynak=(1, 2)))
    r = cu.calistir(None, db, db, str(tmp_path / "k.sqlite"), rota=rota, simdi=T0, denetci=lambda *a, **k: json.dumps(UYGUN), kararlar=_v(_k("duzeltme", "Geçişler kopuk, akmıyor")))
    assert r["cozum"] == 1 and r["duzeltme_istegi"] == 0
    assert [("editor_istegi" in y, "editor_kurallari" in y) for _, y in gelen] == [(False, False), (False, True)]


def test_panel_ucu_yalniz_sunucuya_acik_kapaliysa_bos():
    from fastapi import HTTPException
    from starlette.requests import Request

    from app import api
    istek = lambda *b: api.editor_kararlari(Request({"type": "http", "headers": [(x.encode(), b"x") for x in b]}))
    assert istek("host") == {"kararlar": [], "ornekler": []}
    for baslik in ("cf-ray", "x-forwarded-for"):
        with pytest.raises(HTTPException) as h:
            istek("host", baslik)
        assert h.value.status_code == 404
    assert eh.kararlar("http://127.0.0.1:9/editor-kararlari") == {}
