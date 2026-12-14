"""V7 §11 hayvancılık ekonomik performans göstergeleri."""
import pytest

from app import hayvancilik_hesap as h

KAPSAM = "Adana, 50 baş Holstein, 2025 laktasyon"


def test_et_yem_paritesi_birimleri_ayirir():
    r = h.et_yem_paritesi(300, 12, et_birim="TL/kg canlı", yem_birim="TL/kg")
    assert r["deger"] == "25.00" and r["birim"] == "kg yem/kg canlı"
    assert h.et_yem_paritesi(300, 12, et_birim="TL/L", yem_birim="TL/kg")["durum"] == "karsilastirilamaz"


def test_yem_donusum_ve_gunluk_yem():
    assert h.yem_donusum_orani(1700, 1000, urun="canlı ağırlık", kapsam="etlik piliç 42 gün")["deger"] == "1.700"
    assert h.yem_donusum_orani(1700, None, urun="canlı ağırlık", kapsam="x")["durum"] == "kanit_gerekli"
    assert h.yem_donusum_orani(1700, 1000, urun="canlı ağırlık", kapsam="")["eksik"] == ["kapsam"]
    r = h.gunluk_yem_maliyeti([{"ad": "silaj", "kg_gun": 25, "tl_kg": 2}, {"ad": "konsantre", "kg_gun": 8, "tl_kg": 12.5}],
                              kapsam=KAPSAM)
    assert r["deger"] == "150.00"
    assert h.gunluk_yem_maliyeti([{"ad": "silaj", "kg_gun": 25}], kapsam=KAPSAM)["eksik"] == ["silaj"]


def test_uretim_ekonomisi_kar_ve_basabas():
    kalem = {"yem": 6000, "iscilik": 1500, "veteriner": 300, "enerji_su": 200, "amortisman": 1000}
    r = h.uretim_ekonomisi(kalemler=kalem, uretim=900, birim="L süt", kapsam=KAPSAM, satis_fiyati=12, yan_gelir=0)
    assert r["birim_maliyet"] == "10.00" and r["basabas_fiyat"] == "10.00"
    assert r["brut_kar"] == "2800.00" and r["net_kar"] == "1800.00" and r["sabit_gider"] == "1000.00"
    r2 = h.uretim_ekonomisi(kalemler=kalem, uretim=900, birim="L süt", kapsam=KAPSAM, yan_gelir=900)
    assert r2["basabas_fiyat"] == "9.00" and r2["net_kar"] is None
    eksik = h.uretim_ekonomisi(kalemler={"yem": 1}, uretim=10, birim="adet yumurta", kapsam=KAPSAM)
    assert eksik["durum"] == "kanit_gerekli" and "veteriner" in eksik["eksik"]
    assert h.uretim_ekonomisi(kalemler=kalem, uretim=1, birim="TL", kapsam=KAPSAM)["durum"] == "karsilastirilamaz"
    with pytest.raises(ValueError):
        h.uretim_ekonomisi(kalemler={**kalem, "yem": -1}, uretim=1, birim="kg karkas", kapsam=KAPSAM)
