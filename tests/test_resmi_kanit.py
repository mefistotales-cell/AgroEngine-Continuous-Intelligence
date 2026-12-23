"""Resmî belge okuyucu: kanıtı Bakanlık belgesinden kendisi bulur, neden motoru hafızaya yazar (ağ yok)."""
from datetime import date
import json
import sqlite3

import pytest

from app import cause_evidence as ce, cause_groups, knowledge, neden_motoru as nm, resmi_kanit as rk, tob_belge

GUN = date(2026, 12, 22)
KOK = "https://arastirma.tarimorman.gov.tr/tepge/Belgeler/"
MERCIMEK = "yaygin:2025:lentil:crop_production:Ton:düşüş"
CUMLE = "2025 yılında mercimek üretimi kuraklık nedeniyle bir önceki yıla göre azalmıştır."


class _Izin:
    def __init__(self, izin=True):
        self.izin = izin

    def can_fetch(self, ajan, url):
        return self.izin


@pytest.fixture
def ortam(tmp_path, monkeypatch):
    durum = tmp_path / "tob.sqlite3"
    db = sqlite3.connect(durum)
    db.execute("CREATE TABLE belge(url TEXT PRIMARY KEY, kaynak_id TEXT, il TEXT, uzanti TEXT, metin TEXT, ilk_gorulme TEXT, sayfa_sha256 TEXT)")
    for url, metin in ((KOK + "Kuru%20Baklagil%20%C3%9Cr%C3%BCn%20Raporu%202026-447.pdf", "Kuru Baklagil"), (KOK + "Kuru%20Baklagil%202019.pdf", ""),
                       (KOK + "Bal%202026.pdf", "Arıcılık"), ("https://ornek.com/mercimek-2025.pdf", "Mercimek 2025")):
        db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", (url, "tepge", None, "pdf", metin, "2026-12-01", None))
    db.commit()
    db.close()
    metin = {"bloklar": [{"kind": "text", "text": "Giriş bölümü. " + CUMLE + " Fiyat arttı.", "page": 12}]}
    monkeypatch.setattr(tob_belge, "pdfplumber_var", lambda: True)
    monkeypatch.setattr(tob_belge, "pdfplumber_cozumle", lambda data, cfg: (metin["bloklar"], []))
    return tmp_path, durum, metin


def _calis(ortam, gun=GUN, izin=True, istek=None):
    kok, durum, _ = ortam

    def indir(url):
        (istek if istek is not None else []).append(url)
        return {"data": b"%PDF-1.7"}
    return rk.calistir(kok / "out", durum, kok / "neden", gun=gun, indir=indir, robots_for=lambda u: _Izin(izin), uyku=lambda s: None)


def test_butun_gruplarin_urun_adi_yazili():
    assert {r["product_slug"] for r in cause_groups.load_ranking()} <= set(rk.URUN)
    acik = {g["group_key"] for g in ce.evaluate(ce.load())["groups"] if g["durum"] == "açıklandı"}
    assert not acik & {g["group_key"] for g in rk.gruplar(ce.load())}  # açıklanmış grup için belge aranmaz


def test_bulunan_neden_hafizaya_girer(ortam):
    kok, _, _ = ortam
    istek = []
    r = _calis(ortam, istek=istek)
    assert len(istek) == 1 and "2026-447" in istek[0]  # yalnız Bakanlık alan adı, uyan ürün ve yıl
    assert (r["yeni_kanit"], r["kanitli_grup"], r["publish_enabled"]) == (1, 1, False)
    h = kok / "research.duckdb"
    knowledge.store(h, [], "2026-12-01")
    n = nm.calistir(kok / "out", h, kok / "neden", gun=GUN)
    assert n["aciklanan"] == 16
    e = next(e for e in knowledge.latest(h, ["research"]) if e["key"] == "neden:" + MERCIMEK)
    assert CUMLE in e["payload"]["finding"] and "s. 12" in e["payload"]["finding"] and e["sources"] == [istek[0]]


def test_okunan_belge_yeniden_indirilmez_ve_kanit_ikilenmez(ortam):
    _calis(ortam)
    istek = []
    assert _calis(ortam, date(2026, 12, 29), istek=istek)["secilen_belge"] == 0 and istek == []
    assert _calis(ortam, date(2027, 12, 29), istek=istek)["toplam_kanit"] == 1 and len(istek) == 1


def test_robots_yasagi_asilmaz(ortam):
    istek = []
    r = _calis(ortam, izin=False, istek=istek)
    assert istek == [] and r["belge"] == {"robots yasağı": 1} and r["yeni_kanit"] == 0


def test_yasakli_belge_parti_yeri_tutmaz(ortam, monkeypatch):
    """22 Aralık 2026: sekiz yerin sekizi yasaklı belgeye gitti, motor boş döndü. Yasaklı atlanır, izinli okunur."""
    kok, durum, _ = ortam
    db = sqlite3.connect(durum)
    for i in range(12):  # adında aranan yıl geçer; sıralamada izinli belgenin önüne düşer
        db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", (KOK + f"A/Kuru%20Baklagil%202025-{i:02d}.pdf", "tepge", None, "pdf", "", "2026-12-01", None))
    db.commit()
    db.close()

    class Kural:
        def can_fetch(self, ajan, url):
            return "/A/" not in url
    istek = []

    def indir(url):
        istek.append(url)
        return {"data": b"%PDF-1.7"}
    r = rk.calistir(kok / "out", durum, kok / "neden", gun=GUN, indir=indir, robots_for=lambda u: Kural(), uyku=lambda s: None)
    assert r["belge"] == {"robots yasağı": 12, "okundu": 1} and r["yeni_kanit"] == 1 and len(istek) == 1 and "/A/" not in istek[0]


@pytest.mark.parametrize("cumle", [
    "2025 yılında mercimek üretimi bir önceki yıla göre azalmıştır, kuraklık da görülmüştür.",  # neden bağı yok
    "2025 yılında kuraklık nedeniyle mercimek üretiminin azalması beklenmektedir.",
    "2025 yılında Kanada mercimek üretimi kuraklık nedeniyle azalmıştır.",
    "2021 yılındaki kuraklık nedeniyle mercimek üretimi 2025 yılına kadar azalmıştır.",
    "2025 yılında kuraklık nedeniyle mercimek üretimi azalmış, nohut üretimi ise artmıştır.",
    "2025 yılında mercimek üretimi yağış nedeniyle artmıştır.",  # grubun yönü düşüş
    "Mercimek üretimi kuraklık nedeniyle önceki yıla göre azalmıştır.",  # yıl yazmıyor
])
def test_belirsiz_cumle_kanit_sayilmaz(cumle):
    g = [x for x in rk.gruplar(ce.load()) if x["group_key"] == MERCIMEK]
    assert rk.cumlelerden([{"text": CUMLE, "page": 1}], KOK + "a.pdf", g, GUN)
    assert rk.cumlelerden([{"text": cumle, "page": 1}], KOK + "a.pdf", g, GUN) == []


def test_baska_adresten_otomatik_kanit_reddedilir(ortam):
    kok, _, _ = ortam
    _calis(ortam)
    p = kok / "neden" / rk.DOSYA
    oto = json.loads(p.read_text(encoding="utf-8"))
    oto["kanit"][0]["kanit"]["source_url"] = "https://tarimorman.gov.tr.ornek.com/a.pdf"
    assert any("Bakanlık alan adından" in s for s in ce.problems(rk.birlestir(ce.load(), oto)))
