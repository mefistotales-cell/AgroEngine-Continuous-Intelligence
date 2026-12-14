"""V7 §19: kârlılık ve başabaş (agroengine_hesap.karlilik)."""
import pytest

from app import agroengine_hesap as h

SRC = "https://www.tepge.gov.tr/rapor.pdf"


def _cost(low=1000.0, high=1000.0, kira=300.0, years=(2024,), indexed=False):
    return {"complete": True, "total_range": [low, high], "price_years": list(years), "mixed_price_years": len(years) > 1,
            "contains_indexed_estimates": indexed,
            "components": {"kira": {"low": kira, "high": kira}, "gübre": {"low": low - kira, "high": high - kira}}}


def _v(value, unit, year=2024):
    return {"value": value, "unit": unit, "source": SRC, "year": year}


def test_tam_hesap_destekli_ve_desteksiz_ayri():
    r = h.karlilik(_cost(), _v(500, "kg/da"), _v(3, "TL/kg"), destek=_v(100, "TL/da"))
    a, b = r["desteksiz"], r["destekli"]
    assert a["gelir"] == 1500 and a["net_kar"] == [500, 500] and a["brut_kar"] == [800, 800]
    assert a["birim_maliyet_tl_kg"] == [2, 2] and a["basabas_fiyat_tl_kg"] == [2, 2]
    assert a["basabas_verim_kg_da"] == [pytest.approx(1000 / 3)] * 2
    assert b["gelir"] == 1600 and b["net_kar"] == [600, 600] and b["basabas_verim_kg_da"] == [300, 300]
    assert r["olcum_turu"] == "kaynaklı girdilerle hesap" and r["nedenler"] == []


def test_karisik_yil_senaryo_olarak_isaretlenir():
    r = h.karlilik(_cost(years=(2022,)), _v(500, "kg/da", 2022), _v(3, "TL/kg", 2025))
    assert r["olcum_turu"] == h.SCENARIO_LABEL
    assert h.karlilik(_cost(indexed=True), _v(500, "kg/da"), _v(3, "TL/kg"))["olcum_turu"] == h.SCENARIO_LABEL
    assert r["destekli"] is None and any("destek" in n for n in r["nedenler"])


def test_eksik_ya_da_kaynaksiz_girdi_sonuc_vermez():
    eksik = h.karlilik({"complete": False, "total_range": None}, _v(500, "kg/da"), _v(3, "TL/kg"))
    assert eksik["desteksiz"] is None and "yalnız fiyattan" in eksik["nedenler"][0]
    kaynaksiz = h.karlilik(_cost(), {"value": 500, "unit": "kg/da", "source": "http://x"}, _v(3, "TL/kg"))
    assert kaynaksiz["desteksiz"] is None
    birim = h.karlilik(_cost(), _v(0.5, "t/da"), _v(3, "TL/kg"))
    assert birim["desteksiz"] is None and "birim" in birim["nedenler"][0]
    assert h.karlilik(_cost(), None, None)["desteksiz"] is None


def test_aralik_ve_ek_sabit_gider():
    r = h.karlilik(_cost(900, 1100), _v(500, "kg/da"), _v(3, "TL/kg"), sabit_ek=[{"ad": "amortisman", **_v(100, "TL/da")}],
                   satilabilir_oran={"value": 0.8, "unit": "oran", "source": SRC})
    d = r["desteksiz"]
    assert d["toplam_maliyet"] == [1000, 1200] and d["sabit_gider"] == [400, 400]
    assert d["gelir"] == 1200 and d["net_kar"] == [0, 200]


def test_makine_hasat_nakliye_depolama_degisken_kalem():
    ek = [{"ad": "hasat", **_v(80, "TL/da")}, {"ad": "nakliye", **_v(20, "TL/da")}]
    d = h.karlilik(_cost(), _v(500, "kg/da"), _v(3, "TL/kg"), degisken_ek=ek)
    assert d["desteksiz"]["toplam_maliyet"] == [1100, 1100] and d["desteksiz"]["degisken_gider"] == [800, 800]
    assert d["ek_degisken_kalemler"] == {"hasat": 80, "nakliye": 20}
    bad = h.karlilik(_cost(), _v(500, "kg/da"), _v(3, "TL/kg"), degisken_ek=[{"ad": "keyfi", **_v(1, "TL/da")}])
    assert bad["desteksiz"] is None and "tanımsız" in bad["nedenler"][0]
