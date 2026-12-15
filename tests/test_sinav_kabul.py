"""Kabul koşusu 100 görevi çalıştırır. Kanıtsız başarı yazmaz."""
import json

from app.sinav_kabul import DURUMLAR, _ab_fiyat, _faostat_fiyat, gorev_listesi, kos


def test_yuz_gorev_calisir_ve_basari_kanit_ister(tmp_path):
    assert len(gorev_listesi()) == 100
    paket = kos(tmp_path, canli=False)
    assert paket["publish_enabled"] is False and paket["puan"] is None
    assert paket["gorev"] == 100 and paket["kostu"] == 100
    assert sum(paket["sayim"].values()) == 100
    assert set(paket["sayim"]) == set(DURUMLAR)
    assert paket["sayim"]["atlandi"] > 0
    assert paket["sayim"]["engel"] == 0
    grup = {}
    for s in paket["satirlar"]:
        assert s["kostu"] is True and s["durum"] in DURUMLAR
        assert s["sure_ms"] >= 0
        if s["durum"] == "basarili":
            assert s["kanit"]
        if s["durum"] == "engel":
            assert s["neden"]
        grup[s["grup"]] = grup.get(s["grup"], 0) + 1
    assert len(grup) == 10 and set(grup.values()) == {10}
    assert paket["sayim"]["basarili"] > 0
    assert all(s["durum"] != "engel" or (s.get("kanit") or {}).get("cagri") for s in paket["satirlar"])


def _bekleme_yok(monkeypatch):
    monkeypatch.setattr("app.sinav_kabul._bekle", lambda: None)


def test_ab_fiyat_500_sonra_gercek_satir(monkeypatch):
    _bekleme_yok(monkeypatch)
    calls = {"n": 0}

    def fake(url, timeout=20):
        calls["n"] += 1
        if calls["n"] == 1:
            return {"cagri": True, "engel": True, "code": 500, "neden": "HTTP 500: Runtime Error"}
        raw = json.dumps([{"price": "€406.41", "unit": "€/100Kg", "beginDate": "30/11/2026",
                           "memberStateCode": "IT", "category": "Cows"}]).encode()
        return {"cagri": True, "code": 200, "raw": raw}

    monkeypatch.setattr("app.sinav_kabul._get", fake)
    sonuc = _ab_fiyat("beef", True)
    assert sonuc["durum"] == "basarili"
    assert sonuc["kanit"]["deger"] == "€406.41" and sonuc["kanit"]["birim"] == "€/100Kg"
    assert sonuc["kanit"]["kaynak"].startswith("https://api.tech.ec.europa.eu/agrifood/api/beef/prices?")
    assert "HTTP 500" in sonuc["kanit"]["onceki"][0]
    assert calls["n"] == 2


def test_ab_fiyat_butun_uyeler_500_ise_engel(monkeypatch):
    _bekleme_yok(monkeypatch)

    def fake(url, timeout=20):
        return {"cagri": True, "engel": True, "code": 500, "neden": "HTTP 500: Runtime Error"}

    monkeypatch.setattr("app.sinav_kabul._get", fake)
    sonuc = _ab_fiyat("poultry", True)
    assert sonuc["durum"] == "engel"
    assert "HTTP 500" in sonuc["neden"]
    assert sonuc["kanit"]["cagri"] is True


def test_ab_fiyat_403_yeniden_denenmez(monkeypatch):
    _bekleme_yok(monkeypatch)
    calls = {"n": 0}

    def fake(url, timeout=20):
        calls["n"] += 1
        return {"cagri": True, "engel": True, "code": 403, "neden": "HTTP 403: Forbidden"}

    monkeypatch.setattr("app.sinav_kabul._get", fake)
    sonuc = _ab_fiyat("dairy", True)
    assert sonuc["durum"] == "engel" and calls["n"] == 1
    assert "403" in sonuc["neden"]


def test_faostat_zaman_asimi_release_fiyat_satiri(monkeypatch):
    _bekleme_yok(monkeypatch)

    def fake(url, timeout=20):
        return {"cagri": True, "engel": True, "neden": "TimeoutError: timed out"}

    def release(years, opener=None):
        return {"data": [{
            "Area Code": 223, "Item Code": 15, "Year": "2023", "Element Code": 5532,
            "Element": "Producer Price (USD/tonne)", "Months Code": "7021", "Months": "Annual value",
            "Unit": "USD", "Value": "291.2", "Flag": "A",
        }]}

    def bulk(years, opener=None):
        raise AssertionError("release satırı varken toplu dosya çağrılmaz")

    monkeypatch.setattr("app.sinav_kabul._get", fake)
    monkeypatch.setattr("app.comparison.faostat.fetch_price_release", release)
    monkeypatch.setattr("app.comparison.faostat.fetch_price_bulk", bulk)
    sonuc = _faostat_fiyat(True)
    assert sonuc["durum"] == "basarili"
    assert sonuc["kanit"]["etiket"] == "fiyat" and sonuc["kanit"]["deger"] == "291.2"
    assert sonuc["kanit"]["birim"] == "USD" and sonuc["kanit"]["bolge"] == "Türkiye"
    assert sonuc["kanit"]["yol"] == "release"
    assert "Prices_E_All_Data_.Normalized.zip" in sonuc["kanit"]["istek"]
    assert "TimeoutError" in sonuc["kanit"]["onceki"][0]


def test_faostat_yedek_de_dusunce_engel(monkeypatch):
    _bekleme_yok(monkeypatch)

    def fake(url, timeout=20):
        return {"cagri": True, "engel": True, "neden": "TimeoutError: timed out"}

    def release(years, opener=None):
        raise OSError("HTTP Error 404")

    def bulk(years, opener=None):
        raise TimeoutError("timed out")

    monkeypatch.setattr("app.sinav_kabul._get", fake)
    monkeypatch.setattr("app.comparison.faostat.fetch_price_release", release)
    monkeypatch.setattr("app.comparison.faostat.fetch_price_bulk", bulk)
    sonuc = _faostat_fiyat(True)
    assert sonuc["durum"] == "engel"
    assert "TimeoutError" in sonuc["neden"] and "404" in sonuc["neden"]
    assert sonuc["kanit"]["cagri"] is True
