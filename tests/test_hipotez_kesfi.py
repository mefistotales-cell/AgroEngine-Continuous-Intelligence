"""Konu ve hipotez keşfi: her konu kaynaklı ve tekil, her hipotez kaynağa ve yönteme bağlı; sınanmamış hipotez bulgu sayılmaz."""
import copy
from datetime import datetime, timezone
import json
import math
import random
import sqlite3

import pytest

from app import hipotez_kesfi as hk, konu_kesfi as kk

SIMDI = datetime(2026, 12, 23, tzinfo=timezone.utc)
AYAR, KURAL = kk.ayar(), hk.kurallar()


def _yayin(doi, baslik, cumle="", yil=2024, yer=""):
    return {"doi": doi, "title": baslik, "finding": cumle, "year": yil, "location": yer}


def _yaylar(*p):
    return kk.yayinlar([_yayin(f"10.1000/{i}", *x) for i, x in enumerate(p)])


def _bul(yay, nesne, etken, sonuc):
    return [t for t in kk.adaylar(yay, AYAR, 2026) if (t["nesne"], t["etken"], t["sonuc"]) == (nesne, etken, sonuc)]


# ---------------------------------------------------------------- konu
def test_alan_hedefleri_editor_tablosudur():
    assert [a["hedef"] for a in AYAR["alanlar"]] == [120, 120, 100, 120, 100, 100, 100, 70, 70, 50, 50, 50]


def test_konu_ayni_cumlede_kanit_ister():
    var = _yaylar(("Drip irrigation in cotton", "Drip irrigation increased cotton yield."))
    yok = _yaylar(("Drip irrigation in cotton", "Cotton yield was measured."))
    urun_yok = _yaylar(("Drip irrigation in arid zones", "Drip irrigation increased yield of cotton."))
    t = _bul(var, "pamuk", "damla sulama", "verimi")[0]
    assert t["soru"] == "Damla sulama pamukta verimi nasıl etkiler?" and t["kaynaklar"][0]["doi"] == "10.1000/0" and t["kaynaklar"][0]["yon"] == 1
    assert not _bul(yok, "pamuk", "damla sulama", "verimi") and not _bul(urun_yok, "pamuk", "damla sulama", "verimi")


def test_salma_sulama_su_baskini_su_verimliligi_verim_sayilmaz():
    y = _yaylar(("Flood irrigation in wheat", "Flood irrigation increased water productivity."))
    assert not [t for t in kk.adaylar(y, AYAR, 2026) if t["etken"].startswith("aşırı yağış") or t["sonuc"] == "verimi"]


@pytest.mark.parametrize("cumle, beklenen", [("mulch increased yield", 1), ("mulch reduced yield", -1), ("mulch had no significant effect on yield", 0),
                                             ("mulch and yield were studied", None), ("reduced water increased yield", None)])
def test_yon_okuma(cumle, beklenen):
    import re
    assert kk.yon(cumle, re.compile("yield")) == beklenen


def test_ortam_olan_etkenin_yonu_okunmaz():
    t = _bul(_yaylar(("Zinc in wheat", "Zinc increased yield under drought.")), "bugday", "kuraklık", "verimi")[0]
    assert t["kaynaklar"][0]["yon"] is None


def test_geri_cekilen_ve_duzeltme_yayini_alinmaz():
    k = [_yayin("10.1/a", "Correction: mulch in wheat"), {**_yayin("10.1/b", "Mulch in wheat"), "geri_cekildi": True}, _yayin("", "Mulch in wheat")]
    assert kk.yayinlar(k) == {}


def test_bosluk_kaynaktan_hesaplanir():
    k = [{"yon": 1, "tr": False, "yil": 2015}, {"yon": -1, "tr": False, "yil": 2012}]
    assert kk.bosluk(k, 2026)[1] == ["celiski", "turkiye_yok", "eski"]
    assert kk.bosluk([{"yon": 1, "tr": True, "yil": 2025}] * 2, 2026)[1] == ["kosul"]


def test_tekrarlar_elenir_ve_hafizadaki_soru_yeniden_acilmaz():
    y = _yaylar(("Cover crop and no-till in maize", "No-till increased maize yield."), ("Mulch in tomato", "Mulch increased tomato yield."))
    aday = kk.adaylar(y, AYAR, 2026)
    konular, sayac = kk.sec(aday, AYAR)
    uclu = [(t["nesne"], t["etken"], t["sonuc"]) for t in konular]
    assert len(set(uclu)) == len(uclu) and len({t["kimlik"] for t in konular}) == len(konular) and sayac["ayni_kanit"] >= 1
    assert ("domates", "malç", "verimi") in uclu
    az, s = kk.sec(aday, AYAR, ["Domates malç verimi"])
    assert ("domates", "malç", "verimi") not in [(t["nesne"], t["etken"], t["sonuc"]) for t in az] and s["hafizada_var"] >= 1
    assert all(t["kaynaklar"] and t["bosluk"] and t["veri"]["tanim"] and "_kanit" not in t for t in konular)


def test_hedef_dolmazsa_sayi_uydurulmaz():
    konular, _ = kk.sec(kk.adaylar(_yaylar(("Mulch in tomato", "Mulch increased tomato yield.")), AYAR, 2026), AYAR)
    assert 1 <= len(konular) < 5


# ---------------------------------------------------------------- veri sınaması
ILLER = [f"İl{i}" for i in range(12)]
YILLAR = range(2004, 2026)


def _iklim(tohum):
    r = random.Random(tohum)
    hava = {(y, a): r.gauss(0, 1) for y in range(2002, 2028) for a in range(1, 13)}
    return {(o, il, y, a): t + s * (h + 0.3 * r.gauss(0, 1)) for (y, a), h in hava.items() for i, il in enumerate(ILLER)
            for o, t, s in (("yağış", 60 + 5 * i, 10), ("sıcaklık", 15 + i, 1))}


def _seri(iklim, etki, urun="arpa"):
    r = random.Random(5)
    return {(urun, il): {y: 5 + 0.01 * (y - 2004) + etki * (hk.deger(iklim, "yağış", il, y, 0, [4, 5]) - 120) / 20 + r.gauss(0, 0.03) for y in YILLAR} for il in ILLER}


def _hipotez(yon=1, **ek):
    return {"kimlik": "hip-1", "yon": yon, "sinama": {"urun": "arpa", "olcu": "yağış", "kayma": 0, "aylar": [4, 5], **ek}}


@pytest.mark.parametrize("etki, yon, durum", [(0.2, 1, hk.DOGRU), (0.2, -1, hk.CURUK), (0.0, 1, hk.YETERSIZ)])
def test_veri_sinamasi_dogruyu_tersi_ve_yoku_ayirir(etki, yon, durum):
    ik, h = _iklim(1), _hipotez(yon)
    hk.sina([h], _seri(ik, etki), ik, ik, karistirma=300)
    assert h["durum"] == durum, h["sonuc"]
    if durum == hk.DOGRU:
        assert h["sonuc"]["ayri_donem"]["p"] <= 0.05 and h["sonuc"]["ilk_donem_r"] > 0


def test_ikinci_kaynak_gostermezse_tekrarlandi_denmez():
    ik, h = _iklim(1), _hipotez()
    hk.sina([h], _seri(ik, 0.2), ik, {k: -v for k, v in ik.items()}, karistirma=300)
    assert h["durum"] == hk.DESTEK and "tekrarlanmadı" in h["sonuc"]["neden"]


def test_verisi_olmayan_urun_sinanmis_gorunmez():
    ik, h = _iklim(1), _hipotez()
    hk.sina([h], _seri(ik, 0.2, "pamuk"), ik, ik, karistirma=50)
    assert h["durum"] == hk.SINANAMAZ


def test_bolgesel_hipotez_iki_il_grubunu_karsilastirir():
    ik = _iklim(1)
    guclu, zayif = _seri(ik, 0.2), _seri(ik, 0.0)
    seri = {k: (guclu if int(k[1][2:]) < 6 else zayif)[k] for k in guclu}
    h = _hipotez(ayrac="uzun yıllar yağışı", guclu="düşük")
    hk.sina([h], seri, ik, ik, karistirma=300)
    assert h["durum"] == hk.DOGRU and h["sonuc"]["r_guclu"] > h["sonuc"]["r_oteki"] + 0.4


def test_duzensizlik_ve_eksik_ay():
    ik = {("yağış", "A", 2020, a): 10.0 for a in range(1, 5)}
    assert math.isclose(hk.deger(ik, "yağış düzensizliği", "A", 2020, 0, [1, 2, 3, 4]), 25)
    assert hk.deger(ik, "yağış", "A", 2020, 0, [4, 5]) is None
    assert hk.donem(-1, [12, 13, 14]) == "aralık–şubat" and hk.donem(-1, [10, 11]) == "önceki yılın ekim–kasım"


# ---------------------------------------------------------------- hipotez ve kalite
def _tam(**ek):
    return {"kimlik": "hip-x", "tur": "turkiye_boslugu", "nesne": "a", "hipotez": "Malç Türkiye koşullarında domateste verimi artırır.", "yon": 1, "olcum": "verimi", "bagimsiz_degisken": "malç",
            "sonuc_degiskeni": "verim", "kaynaklar": [{"doi": "10.1000/1", "tr": False}], "veri": "yeni ölçüm gerekli", "yanlislama": "x", "dogrulama": "x", "sinir": ["x"], "alternatif": ["x"], **ek}


@pytest.mark.parametrize("bozuk, neden", [({"kaynaklar": []}, "kaynak"), ({"kaynaklar": [{"doi": "yok", "tr": False}]}, "kaynak"), ({"olcum": ""}, "ölçülebilirlik"), ({"veri": ""}, "veri"),
                                          ({"yanlislama": ""}, "yanlışlama"), ({"dogrulama": ""}, "doğrulama"), ({"sinir": []}, "belirsizlik"), ({"yon": None}, "yön")])
def test_kalite_kapisi_eksigi_bekletir(bozuk, neden):
    assert hk.kalite(_tam(), [], []) == []
    g, b = hk.kur([], [_tam(**bozuk)], 300)
    assert g == [] and b[0]["durum"] == hk.BEKLIYOR and any(neden in e for e in b[0]["eksik"])


def test_ayni_hipotez_iki_kez_girmez():
    g, b = hk.kur([], [_tam(), _tam(kimlik="hip-y")], 300)
    assert len(g) == 1 and "özgünlük" in b[0]["eksik"][0]


def test_her_veri_kurali_urunu_ve_yonu_belli():
    v = hk.veri_hipotezleri(KURAL, {}, {})
    assert len(v) == len({h["kimlik"] for h in v}) == 212
    assert all(h["yon"] in (1, -1) and h["gerekce"] and h["yanlislama"] and h["alternatif"] for h in v)


def test_yayinla_sinama_yalniz_yeni_yayini_sayar():
    h = _tam(durum=hk.YAYIN_BEKLE, izle={"nesne": "domates", "etken": "malç", "sonuc": "verimi", "tr": True})
    ara = {("domates", "malç", "verimi"): {"kaynaklar": [{"doi": "10.1000/1", "yon": 1, "tr": True}, *({"doi": f"10.2/{i}", "yon": 1, "tr": i > 0} for i in range(3))]}}
    hk.yayinla_sina(h, ara)
    assert h["durum"] == hk.YAYIN_BEKLE and h["sonuc"]["yeni_yayin"] == 2
    ara["domates", "malç", "verimi"]["kaynaklar"].append({"doi": "10.2/9", "yon": 1, "tr": True})
    assert hk.yayinla_sina(h, ara) and h["durum"] == "yeni yayınlar destekliyor" and not hk.yayinla_sina(h, ara)
    for s in ara["domates", "malç", "verimi"]["kaynaklar"]:
        s["yon"] = -1
    hk.yayinla_sina(h, ara)
    assert h["durum"] == hk.CURUK


# ---------------------------------------------------------------- uçtan uca
@pytest.fixture
def ortam(tmp_path, monkeypatch):
    ik = _iklim(1)
    monkeypatch.setattr(hk.km, "verim_oku", lambda db: (_seri(ik, 0.2), {"arpa": "barley", "buğday": "wheat"}))
    monkeypatch.setattr(hk, "iklim_oku", lambda dizin: (ik, ik))
    yay = _yaylar(("Rainfall and barley", "Rainfall increased barley yield."), *((f"Mulch in tomato {i}", "Mulch increased tomato yield.") for i in range(4)))

    def calis(yay=yay, gun=23):
        return hk.calistir(tmp_path, None, None, tmp_path / "d.sqlite3", karistirma=100, simdi=SIMDI.replace(day=gun), yay=yay)
    return tmp_path, yay, calis


def _satirlar(yol):
    c = sqlite3.connect(yol)
    s = {t: c.execute(f"SELECT * FROM {t} ORDER BY kimlik").fetchall() for t in ("kesif_konu", "kesif_hipotez")}
    c.close()
    return s


def test_ikinci_calisma_hicbir_satiri_degistirmez(ortam):
    d, _, calis = ortam
    r = calis(gun=23)
    once = _satirlar(d / "d.sqlite3")
    assert calis(gun=24)["durum"] == r["durum"] and _satirlar(d / "d.sqlite3") == once
    assert r["publish_enabled"] is False and r["tekrarlanan"] - r["sonuctan_dogup_tekrarlanan"] == 1 and "bulgu değildir" in r["etiket"]
    assert json.loads((d / "hipotez-kesfi.json").read_text(encoding="utf-8")) == r


def test_yarida_kesilen_calisma_kaldigi_yerden_surer(ortam, monkeypatch):
    d, _, calis = ortam
    asil = hk.sina
    monkeypatch.setattr(hk, "sina", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("kesildi")))
    with pytest.raises(RuntimeError):
        calis()
    s = _satirlar(d / "d.sqlite3")
    assert s["kesif_konu"] and any(x[1] == hk.KUYRUK for x in s["kesif_hipotez"])
    monkeypatch.setattr(hk, "sina", asil)
    calis()
    assert not any(x[1] == hk.KUYRUK for x in _satirlar(d / "d.sqlite3")["kesif_hipotez"])


def test_yeni_yayin_yeni_konu_ekler_eskiler_durur(ortam):
    d, yay, calis = ortam
    calis()
    once = {x[0] for x in _satirlar(d / "d.sqlite3")["kesif_konu"]}
    yeni = copy.deepcopy(yay) | {k.replace("1000", "1001"): v for k, v in _yaylar(("Biochar in pepper", "Biochar increased pepper yield.")).items()}
    calis(yeni, 24)
    assert once < {x[0] for x in _satirlar(d / "d.sqlite3")["kesif_konu"]}


def test_yapay_zekasiz_sinamalar_ogrenme_defterine_girer(ortam):
    from app import ogrenme_defteri as od
    d, yay, _ = ortam
    calis = lambda gun: hk.calistir(d, None, None, d / "d.sqlite3", karistirma=100, simdi=SIMDI.replace(day=gun), yay=yay, defter=d / "defter.sqlite3")
    r = calis(23)
    k = od.oku(d / "defter.sqlite3")
    assert len(k) == r["defter"]["yeni"] == r["arastirmasi_tamamlanan"] + r["art_arda_yil"]["sinanan"] > 0 and calis(24)["defter"]["yeni"] == 0
    assert any(x["hukum"] == od.TUTTU and x["kosul"]["urun"] for x in k)
    zayif = [x for x in k if x["hukum"] == od.ZAYIF]
    assert zayif and not any(x["hukum"] == od.ZAYIF for x in od.ilgili(zayif[0]["hipotez"], k)) and od.ilgili(zayif[0]["hipotez"], k, zayif=True, n=50)


def test_sinanan_her_iliskiden_yeni_hipotez_dogar_eski_hukum_degismez(ortam):
    from app import ogrenme_defteri as od
    d, yay, _ = ortam
    r = hk.calistir(d, None, None, d / "d.sqlite3", karistirma=100, simdi=SIMDI, yay=yay, defter=d / "defter.sqlite3")
    depo = hk.Depo(d / "d.sqlite3")
    h = depo.oku("kesif_hipotez")
    depo.kapat()
    yeni = {k: x for k, x in h.items() if x.get("kusak")}
    assert r["sonuctan_dogan"] == len(yeni) > 0 and not any(x["durum"] == hk.KUYRUK for x in yeni.values())
    for x in yeni.values():
        ata = h[x["ata"]]
        assert x["yon"] == ata["yon"] and x["sinama"] != ata["sinama"] and x["kusak"] == ata.get("kusak", 0) + 1, "beklenen yön sınamadan önce bellidir"
        assert x["kusak"] == 1 or ata["durum"] == hk.DOGRU, "ilk kuşaktan sonra yalnız tutandan inilir"
    kok = [x for x in h.values() if x.get("sinama") and not x.get("kusak") and x["durum"] not in (hk.BEKLIYOR, hk.SINANAMAZ)]
    assert all(x["sonuc"]["aile"] == len(kok) for x in kok), "yeni hipotezler eskilerin tesadüf sınırına karışmaz"
    bagli = [x for x in od.oku(d / "defter.sqlite3") if x["onceki_kayitlar"]]
    assert bagli and all(o.startswith("kesif:") for x in bagli for o in x["onceki_kayitlar"])


def test_turetilen_donem_ve_yer():
    h = {"a": {"kimlik": "a", "hipotez": "X.", "yon": -1, "durum": hk.YETERSIZ, "kaynaklar": [], "sinama": {"urun": "buğday", "olcu": "sıcaklık", "kayma": 0, "aylar": [5, 6]}}}
    h["b"] = h["a"] | {"kimlik": "b", "durum": hk.DOGRU, "sinama": h["a"]["sinama"] | {"olcu": "yağış", "aylar": [4, 5]}}
    y = hk.turet(h, 1)
    ay = lambda olcu: sorted(x["sinama"]["aylar"] for x in y if "ayrac" not in x["sinama"] and x["sinama"]["olcu"] == olcu)
    assert ay("sıcaklık") == [[4, 5, 6], [5], [6]], "hasattan sonraki ay eklenmez"
    assert ay("yağış") == [[4], [5]], "tutan ilişkinin dönemi uzatılmaz; aynı sonuç yinelenir"
    assert [(x["sinama"]["ayrac"], x["sinama"]["guclu"]) for x in y if "ayrac" in x["sinama"]] == [("uzun yıllar sıcaklığı", "yüksek"), ("uzun yıllar yağışı", "düşük")]
    assert not hk.turet(h | {x["kimlik"]: x for x in y}, 1), "kurulan yeniden kurulmaz"
    assert not hk.turet({x["kimlik"]: x | {"durum": hk.YETERSIZ} for x in y}, 2)
