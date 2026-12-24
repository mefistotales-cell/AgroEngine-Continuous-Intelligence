"""Paneldeki "Düzeltme iste" yazara gider, yazı yeniden yazılıp onay kuyruğuna döner (ağ ve model yok)."""
from __future__ import annotations

import json

import pytest

from app import cozum_uretici as cu, duzeltme_istegi as di, makale, panel_besleme as pb, panel_rbac, uygulanabilirlik, yazi_masasi as ym
from app.analysis_queue import Queue
from tests.ornek_yazi import COK_UYDURMA, UYGUN, yazi
from tests.test_cozum_uretici import T0, _cevap
from tests.test_cozum_uretici import _hazine as _sorun_hazinesi
from tests.test_panel_besleme import YONETICI
from tests.test_yazi_masasi import _hazir
from tests.test_yenilik_takibi import _opener

GEREKCE = "Üçüncü halka kaybolmuş; Etiyopya verisinin ülkesini yaz. Yüzde 77 sayısını çıkar."


@pytest.fixture(autouse=True)
def _ortam(tmp_path, monkeypatch):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "panel.sqlite3"))
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])


def _istekler():
    """Panelin verdiği yanıt, döngünün okuduğu biçimde."""
    return {x["konu"]: x for x in json.loads(json.dumps(pb.duzeltme_istekleri()))}


def _yaz(db, *yazilar, istekler=None):
    cagri, sira = [], list(yazilar) or [yazi()]

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
    return ym.calistir(None, db, db, rota=rota, denetci=lambda *a, **k: json.dumps(UYGUN), opener=_opener(), istekler=istekler), cagri


def _bekleyen():
    return panel_rbac.get_approval_queue(YONETICI)


def test_istek_yazara_gider_yazi_yenilenip_onaya_doner(tmp_path):
    db = _hazir(tmp_path)
    assert _yaz(db)[0]["yazi"] == 1 and pb.besle(db)["eklenen"] == 1
    (ilk,) = _bekleyen()
    assert _istekler() == {}, "istek yokken yazar bir şey yapmaz"
    panel_rbac.request_revision(YONETICI, ilk["id"], GEREKCE)

    istek = _istekler()
    r, cagri = _yaz(db, yazi(baslik="Suyu köke vermek: kuyuyu koruyan ikinci yol"), istekler=istek)
    assert r["yazi"] == r["duzeltme_istegi"] == 1
    assert cagri[0]["editor_istegi"] == GEREKCE and "Temmuz ortasında" in cagri[0]["editorun_okudugu_yazi"] and "Kaynaklar\n" not in cagri[0]["editorun_okudugu_yazi"]
    assert pb.besle(db)["eklenen"] == 1
    (yeni,) = _bekleyen()
    assert panel_rbac.get_content(YONETICI, ilk["id"])["status"] == "arsivlendi", "eski sürüm kuyrukta kalmaz, metni durur"
    assert yeni["title"].startswith("Suyu köke vermek") and yeni["status"] == "onay_bekliyor" and not yeni["approver"]
    assert yeni["source_verification_note"].startswith("Düzeltme isteğiniz üzerine yeniden yazıldı.")
    assert GEREKCE not in json.dumps(Queue.load(db).tasks, ensure_ascii=False, default=str), "gerekçe hazineye yazılmaz"

    # Aynı istek ikinci kez yazdırmaz; panel kapalıyken (istek okunamaz) yazı eski hâline dönmez.
    assert _yaz(db, istekler=_istekler())[1] == [] and _yaz(db)[1] == []
    # Yeni hâline ikinci istek gelirse yeniden yazılır.
    panel_rbac.request_revision(YONETICI, yeni["id"], "Giriş kopuk")
    r, cagri = _yaz(db, istekler=_istekler())
    assert r["yazi"] == 1 and cagri[0]["editor_istegi"] == "Giriş kopuk"


def test_istekteki_sayi_kaynak_yerine_gecmez(tmp_path):
    db = _hazir(tmp_path)
    _yaz(db), pb.besle(db)
    panel_rbac.request_revision(YONETICI, _bekleyen()[0]["id"], GEREKCE)
    _, cagri = _yaz(db, yazi(ek=COK_UYDURMA), yazi(), istekler=_istekler())
    assert "Kaynaklarda geçmeyen sayı: 77" in cagri[1]["duzeltmeler"][0] and cagri[1]["editor_istegi"] == GEREKCE


def test_yarim_kalan_duzeltme_panel_kapaliyken_bekler_acilinca_surer(tmp_path):
    db = _hazir(tmp_path)
    _yaz(db), pb.besle(db)
    panel_rbac.request_revision(YONETICI, _bekleyen()[0]["id"], GEREKCE)
    istek = _istekler()

    def kesik(*a, **k):
        raise RuntimeError("Tüm sağlayıcılar başarısız")
    ym.calistir(None, db, db, rota=kesik, denetci=kesik, opener=_opener(), istekler=istek)
    r, cagri = _yaz(db)
    assert (r["yazi"], r["bekleyen"]) == (0, 1) and cagri == []
    q = Queue.load(db)
    next(iter(t for t in q.tasks.values() if t["kind"] == "yazi"))["updated_at"] = T0.replace(year=2020, tzinfo=None)
    q.save()
    assert _yaz(db, istekler=istek)[0]["duzeltme_istegi"] == 1


def test_elle_duzeltilen_yazi_istekten_cikar(tmp_path):
    db = _hazir(tmp_path)
    _yaz(db), pb.besle(db)
    kimlik = _bekleyen()[0]["id"]
    panel_rbac.request_revision(YONETICI, kimlik, GEREKCE)
    panel_rbac.update_content(YONETICI, kimlik, {"summary": "Editörün metni"})
    panel_rbac.submit_for_approval(YONETICI, kimlik)
    assert _istekler() == {}


def test_cozum_yazisinda_istek_yaziyi_yamalar_cozumleme_bastan_yapilmaz(tmp_path):
    """Editör, 24 Aralık 2026: "sistem baştan okumasın". Yapısı saklanmamış eski yazıda çözümleme isteğe göre yeniden yapılır."""
    db, gelen = _sorun_hazinesi(tmp_path), []

    def calis(istekler=None):
        gelen.clear()

        def rota(p, system=None, validate=None):
            gelen.append(json.loads(p))
            return json.dumps(_cevap() if system == cu.SISTEM else yazi("sorun", kaynak=(1, 2)))
        return cu.calistir(None, db, db, str(tmp_path / "k.sqlite"), rota=rota, simdi=T0, denetci=lambda *a, **k: json.dumps(UYGUN), istekler=istekler)
    assert calis()["cozum"] == 1 and pb.besle(db)["eklenen"] == 1
    panel_rbac.request_revision(YONETICI, _bekleyen()[0]["id"], GEREKCE)
    q = Queue.load(db)
    gorev = next(t for t in q.tasks.values() if t["kind"] == "cozum")
    saklanan = gorev["result"].pop("taslak")
    assert saklanan["cozumleme"]["cozumler"]
    q.touched.add(gorev["task_id"])
    q.save()
    r = calis(_istekler())
    assert r["duzeltme_istegi"] == r["cozum"] == 1 and [g["editor_istegi"] for g in gelen] == [GEREKCE] * 2
    q = Queue.load(db)
    gorev = next(t for t in q.tasks.values() if t["kind"] == "cozum")
    assert makale.istekten_kalan(gorev, {"editor_istegi": GEREKCE})["cozumleme"] == gorev["result"]["taslak"]["cozumleme"]
    assert calis(_istekler())["guncel"] == 1 and calis()["guncel"] == 1 and gelen == []


def test_panel_ucu_yalniz_sunucuya_acik():
    from fastapi import HTTPException
    from starlette.requests import Request

    from app import api
    istek = lambda *b: api.duzeltme_istekleri(Request({"type": "http", "headers": [(x.encode(), b"x") for x in b]}))
    assert [r.endpoint for r in api.app.routes if r.path == "/duzeltme-istekleri"] == [api.duzeltme_istekleri] and istek("host") == []
    for baslik in ("cf-ray", "x-forwarded-for"):
        with pytest.raises(HTTPException) as h:
            istek("host", baslik)
        assert h.value.status_code == 404
    assert di.istekler("http://127.0.0.1:9/duzeltme-istekleri") == {}, "panel kapalıysa döngü durmaz"
