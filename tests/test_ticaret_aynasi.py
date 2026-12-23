"""Dış ticaret aynası: iki gümrük bildirimi (ağ yok, sahte Comtrade ve Comext yanıtı)."""
import json
import urllib.error
import urllib.parse

import duckdb
import pytest

from app import cross_verify as cv, open_data as od, ticaret_aynasi as t
from app.engine_registry import LAYERS

ULKELER = [276, 380, 250, 528, 826, 643]  # 276, 380 ve 528 AB üyesidir


def _satir(kod, ulke, ton, ihracat, **ek):
    return {"cmdCode": kod, "partnerCode": ulke if ihracat else 792, "reporterCode": 792 if ihracat else ulke, "netWgt": ton * 1000, "partner2Code": 0, "motCode": 0,
            "customsCode": "C00", "isNetWgtEstimated": False, **ek}


def _getir(veri, comext=None, gunluk=None):
    def getir(adres):
        s = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(adres).query))
        if gunluk is not None:
            gunluk.append(adres)
        if "comext" in adres:
            yillar = [v for k, v in urllib.parse.parse_qsl(urllib.parse.urlsplit(adres).query) if k == "time"]
            return json.dumps({"value": {str(i): v * 10 for i, v in enumerate((comext or {}).get(s["product"], []))},
                               "dimension": {"indicators": {"category": {"index": {"QUANTITY_IN_100KG": 0}}},
                                             "time": {"category": {"index": {y: i for i, y in enumerate(yillar)}}}}})
        return json.dumps({"data": [r for k in s["cmdCode"].split(",") for r in veri(k, int(s["period"]), s["flowCode"] == "X")]})
    return getir


def test_urun_listesi_ve_sira_butun_urunleri_ve_yillari_dolasir():
    assert t.V2_KATMAN in LAYERS
    assert len({k for _, k in t.URUNLER.values()}) == len(t.URUNLER) and all(k.isdigit() and len(k) in (4, 6) for _, k in t.URUNLER.values())
    bolum = -(-len(t.URUNLER) // t.PAY)
    okunan = {(k, y) for i in range(bolum * t.YIL_CIFTI) for k in t.sira(i, 2026)[0] for y in t.sira(i, 2026)[1]}
    assert okunan == {(k, y) for k in t.URUNLER for y in range(2020, 2026)}
    assert t.sira(0, 2026)[1] == (2024, 2025) and t.sira(bolum * t.YIL_CIFTI, 2026) == t.sira(0, 2026)


def test_ortak_ulkeler_toplanir_tahmini_miktar_karsilastirmaya_girmez():
    def veri(kod, yil, ihracat):
        satir = [_satir(kod, u, 100, ihracat) for u in ULKELER]
        if ihracat:
            return [_satir(kod, 0, 900, True, isNetWgtEstimated=True), *satir, _satir(kod, 40, 50, True, isNetWgtEstimated=True), _satir(kod, 276, 7, True, motCode=1000)]
        return [*satir, _satir(kod, 40, 60, False), _satir(kod, 616, 5000, False), _satir(kod, 100, 70, False, isNetWgtEstimated=True)]
    kayit, hata = t.topla(_getir(veri, {"080550": [340, 360]}), ["lemon"], (2024, 2025), "2026-12-23", bekle=lambda s: None)
    assert hata == []
    d = {(r["region"], r["measure"]): r["value"] for r in kayit if r["period"] == "2024"}
    assert d[t.BOLGE_DUNYA, t.TR_BILDIRIM] == "900"
    assert d[t.BOLGE_ORTAK, t.TR_BILDIRIM] == d[t.BOLGE_ORTAK, t.ALICI_BILDIRIM] == "600", "tek tarafın bildirdiği, miktarı tahmin olan ve alt kırılım satırı girmez"
    assert d[t.BOLGE_AB, t.TR_BILDIRIM] == "350", "AB toplamından tahmini satır düşürülmez"
    assert d[t.BOLGE_AB, t.AB_BILDIRIM] == "340" and "6 ülke" in next(r["citation"] for r in kayit if r["region"] == t.BOLGE_ORTAK)


def test_az_ulke_ya_da_eksik_taraf_karsilastirma_uretmez():
    def veri(kod, yil, ihracat):
        return [_satir(kod, u, 10, ihracat) for u in (ULKELER if ihracat else ULKELER[:4])]
    kayit, _ = t.topla(_getir(veri), ["lemon"], (2025,), "2026-12-23", bekle=lambda s: None)
    assert kayit == []


def test_gecici_hata_yeniden_denenir_kalici_hata_raporlanir():
    sayac = []

    def getir(adres):
        sayac.append(adres)
        if len(sayac) < 3:
            raise urllib.error.HTTPError(adres, 429, "yavaş", {}, None)
        return json.dumps({"data": []})
    assert t.comtrade(getir, 2025, ["080550"], True, bekle=lambda s: None) == {"080550": {}} and len(sayac) == 3

    def yasak(adres):
        raise urllib.error.HTTPError(adres, 403, "yasak", {}, None)
    kayit, hata = t.topla(yasak, ["lemon"], (2025,), "2026-12-23", bekle=lambda s: None)
    assert kayit == [] and len(hata) == 3 and all("403" in h for h in hata)


def test_onizleme_sinirinda_istek_bolunur_tek_kodda_kesik_veri_kullanilmaz(monkeypatch):
    monkeypatch.setattr(t, "ONIZLEME_SINIRI", 8)
    adresler = []
    r = t.comtrade(_getir(lambda k, y, x: [_satir(k, u, 1, x) for u in ULKELER], gunluk=adresler), 2025, ["1", "2"], True, bekle=lambda s: None)
    assert len(adresler) == 3 and all(len(v) == 6 for v in r.values())
    monkeypatch.setattr(t, "ONIZLEME_SINIRI", 6)
    with pytest.raises(ValueError, match="önizleme sınırı"):
        t.comtrade(_getir(lambda k, y, x: [_satir(k, u, 1, x) for u in ULKELER]), 2025, ["1"], True, bekle=lambda s: None)


def _arsiv(yol, satirlar):
    with duckdb.connect(str(yol)) as db:
        db.execute(od.DDL)
        for i, (konu, bolge, olcu, deger, adres) in enumerate(satirlar):
            db.execute("INSERT INTO open_data_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                       ["k", "d", f"{konu}|{bolge}|{olcu}", konu, bolge, "2025", olcu, deger, "ton", adres, "c", f"2026122{i}T000000Z"])


def test_iki_gumruk_bildirimi_bagimsiz_koken_sayilir(tmp_path):
    db, bm, ab = tmp_path / "a.duckdb", t.COMTRADE + "x=1", t.COMEXT + "x=1"
    _arsiv(db, [("lemon", t.BOLGE_ORTAK, t.TR_BILDIRIM, "1000", bm), ("lemon", t.BOLGE_ORTAK, t.ALICI_BILDIRIM, "5000", bm),
                ("lemon", t.BOLGE_ORTAK, t.ALICI_BILDIRIM, "1030", bm),  # yayıncının düzelttiği sayı: yalnız sonuncusu geçerli
                ("apple", t.BOLGE_AB, t.TR_BILDIRIM, "4901", bm), ("apple", t.BOLGE_AB, t.AB_BILDIRIM, "378", ab), ("fig", t.BOLGE_DUNYA, t.TR_BILDIRIM, "900", bm)])
    with duckdb.connect(str(db)) as c:
        gercek = cv.collect(c)
    r = {x["subject"]: x for x in cv.neden_sinifla(cv.verify(gercek), gercek)}
    assert set(r) == {"lemon", "apple"}, "tek bildirim karşılaştırılmaz"
    assert r["lemon"]["status"] == "doğrulandı" and r["lemon"]["origins"] == ["TÜİK", cv.ALICI_GUMRUK] and r["lemon"]["domain"] == "trade"
    assert r["apple"]["status"] == "çelişkili" and r["apple"]["value"] is None and r["apple"]["neden"] == cv.NEDEN_ACIKLANAMADI
