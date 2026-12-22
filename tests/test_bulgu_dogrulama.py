"""Bulgu doğrulama: gerçek ilişki dört sınavdan geçer; sahte, tek yıla dayanan, tekrar üretilemeyen bulgu kalır (ağ yok)."""
from datetime import date
import copy
import random

import pytest

from app import bulgu_dogrulama as bd, kesif_motoru as km, knowledge

GUN, YILLAR = date(2026, 12, 22), range(2004, 2026)
ILLER = ["Adana", "Konya", "Mersin", "Ankara", "Yozgat", "Tokat"]


def _veri(etki=.002, tohum=1):
    """(verim serisi, motorun iklimi, bağımsız iklim): iki iklim verisi aynı havayı ayrı hatayla ölçer."""
    r, a, b = random.Random(tohum), {}, {}
    for y in range(2003, 2027):
        for ay in range(1, 13):
            hava = r.gauss(0, 10)
            for il in ILLER:
                gercek = 50 + hava + r.gauss(0, 2)
                a["yağış", il, y, ay] = gercek + r.gauss(0, 2)
                b["yağış", il, y, ay] = gercek * 1.1 + r.gauss(0, 3)
    ortak = {y: r.gauss(0, .03) for y in YILLAR}
    seri = {("arpa", il): {y: 1 + .02 * (y - 2004) + ortak[y] + r.gauss(0, .01) + etki * sum(a["yağış", il, y, m] for m in (4, 5, 6)) for y in YILLAR} for il in ILLER}
    return seri, a, b


def _bulgu(seri, iklim):
    h = bd._seriler(seri, iklim, {"urun": "arpa", "olcu": "yağış", "aylar": [4, 5, 6]}, list(YILLAR), 18)
    r, m = bd._r(h, list(YILLAR))
    return km._bulgu({"urun": "arpa", "olcu": "yağış", "mevsim": "ilkbahar", "h": h, "m": m, "r": r, "p": .01, "rler": {il: r for il in h}}, seri, iklim, list(YILLAR))


def test_gercek_iliski_veri_yontem_ve_tekrardan_gecer():
    seri, iklim, era5 = _veri()
    b = _bulgu(seri, iklim)
    assert bd.veri_sinavi(seri, era5, b)["gecti"] is True
    y = bd.yontem_sinavi(seri, iklim, b)
    assert y["gecti"] is True and y["uyum_yuzde"] > 60
    assert bd.tekrar_sinavi(seri, iklim, b, [2004, 2025], True)["gecti"] is True


def test_bagimsiz_iklimde_cikmayan_iliski_kalir():
    seri, iklim, _ = _veri()
    assert bd.veri_sinavi(seri, _veri(tohum=9)[2], _bulgu(seri, iklim))["gecti"] is False
    assert bd.veri_sinavi(seri, {}, _bulgu(seri, iklim))["gecti"] is None  # veri yoksa kaldı denmez


def test_tek_yila_dayanan_bulgu_yontem_sinavindan_kalir():
    seri, iklim, _ = _veri(etki=0)
    for il in ILLER:  # tek uç yıl: hem çok yağışlı hem çok verimli
        seri["arpa", il][2014] += 2
        for m in (4, 5, 6):
            iklim["yağış", il, 2014, m] += 200
    b = _bulgu(seri, iklim)
    y = bd.yontem_sinavi(seri, iklim, b)
    assert b["r"] > .5 and y["gecti"] is False and y["en_etkili_yil"] == 2014


def test_sayisi_tutmayan_bulgu_tekrardan_kalir_veri_degistiyse_bekler():
    seri, iklim, _ = _veri()
    b = {**_bulgu(seri, iklim), "etki_yuzde": 99.0}
    assert bd.tekrar_sinavi(seri, iklim, b, [2004, 2025], True)["gecti"] is False
    assert bd.tekrar_sinavi(seri, iklim, b, [2004, 2025], False)["gecti"] is None


def _kayit(b, kaynaklar=None):
    e = km.kayit(b, [2004, 2025], "ozet")
    return {**e, "sources": kaynaklar or e["sources"]}


def test_kaynak_sinavi_dosyayi_ve_sayilari_tutturur(monkeypatch):
    seri, iklim, _ = _veri()
    b = _bulgu(seri, iklim)
    e = _kayit(b)
    assert all(bd.dosya_tutuyor(o) for o in km.OLCU)  # depodaki gerçek iklim dosyaları kaynak kaydıyla aynı
    assert bd.kaynak_sinavi(e, b, {"arpa": (100, 100)})["gecti"] is True
    assert bd.kaynak_sinavi(e, b, {"arpa": (100, 90)})["gecti"] is False
    assert bd.kaynak_sinavi(_kayit(b, [km.KAYNAKLAR["tuik"]]), b, {"arpa": (100, 100)})["gecti"] is False
    assert bd.kaynak_sinavi(e, b, {})["gecti"] is None
    monkeypatch.setattr(bd, "dosya_tutuyor", lambda *a: False)
    assert bd.kaynak_sinavi(e, b, {"arpa": (100, 100)})["gecti"] is False


@pytest.mark.parametrize("deger,sonuc", [((True,) * 4, bd.DOGRU), ((True, True, True, None), bd.EKSIK), ((None, False, True, True), bd.YANLIS)])
def test_hukum_dort_sinavi_birlikte_ister(deger, sonuc):
    assert bd.hukum({s: {"gecti": d} for s, d in zip(bd.SINAVLAR, deger)}) == sonuc


def test_sonuc_ayri_kayittir_bulguyu_degistirmez_ve_yinelenmez(tmp_path, monkeypatch):
    seri, iklim, era5 = _veri()
    hazine, ozet = tmp_path / "h.duckdb", km.veri_ozeti(seri, iklim)
    bulgu = km.kayit(_bulgu(seri, iklim), [2004, 2025], ozet)
    knowledge.store(hazine, [bulgu], "2026-12-22")
    monkeypatch.setattr(km, "verim_oku", lambda *a: (seri, {}))
    monkeypatch.setattr(km, "iklim_oku", lambda *a: iklim)
    monkeypatch.setattr(bd, "era5_oku", lambda *a: era5)
    monkeypatch.setattr(bd, "tuik_tutarliligi", lambda *a: {"arpa": (10, 10)})
    r = bd.calistir(tmp_path, "yok", hazine, GUN)
    assert r["sonuc"] == {bd.DOGRU: 1} and r["yeni_kayit"] == 1 and r["publish_enabled"] is False
    (k,) = knowledge.latest(hazine, ["verification"])
    assert k["payload"]["verdict"] == bd.DOGRU and "neden değildir" in k["payload"]["finding"] and bd.ERA5 in k["sources"]
    (b,) = knowledge.latest(hazine, ["discovery"])
    assert b["payload"] == copy.deepcopy(bulgu["payload"])
    assert bd.calistir(tmp_path, "yok", hazine, date(2026, 12, 23))["yeni_kayit"] == 0


def test_eski_sonuca_donus_de_yazilir(tmp_path):
    seri, iklim, _ = _veri()
    e, hazine = _kayit(_bulgu(seri, iklim)), tmp_path / "h.duckdb"
    knowledge.store(hazine, [], "2026-12-22")
    for gecti, beklenen in ((True, bd.DOGRU), (False, bd.YANLIS), (True, bd.DOGRU), (True, bd.DOGRU)):
        k = bd.kayit(e, {s: {"gecti": gecti} for s in bd.SINAVLAR})
        knowledge.store(hazine, bd.degisenler(hazine, [k]), "2026-12-22")
        assert knowledge.latest(hazine, ["verification"])[0]["payload"]["verdict"] == beklenen
    assert len(knowledge.surumler(hazine, ["verification"])) == 3


def test_bulgu_yoksa_dosya_okunmaz(tmp_path):
    knowledge.store(tmp_path / "h.duckdb", [], "2026-12-22")
    assert bd.calistir(tmp_path, "yok", tmp_path / "h.duckdb", GUN)["bulgu"] == 0
