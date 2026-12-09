"""ETc, SPI, SPEI, toprak suyu, GDD ve don. İl sayısı üretilmez."""
import math

from app.iklim_gostergeler import (
    don_gunu, etc_seri, etc_urun, gamma_cdf, gdd_gun, gdd_toplam, glo_cdf, kc_egrisi, kc_sayi,
    spei, spi, su_dengesi, _norm_ters,
)


def test_kc_aralik_secilmez_ve_egrisi_bilinen():
    assert kc_sayi("1.15-1.20") is None
    assert kc_sayi("0.25") == 0.25
    kc = kc_egrisi(0.3, 1.0, 0.5, (2, 2, 2, 2))
    assert kc == [0.3, 0.3, 0.65, 1.0, 1.0, 1.0, 0.75, 0.5]
    assert kc_egrisi("0.15-0.20", 1.0, 0.5, (2, 2, 2, 2)) is None
    assert etc_seri([2, None], [0.5, 0.5]) == [1.0, None]


def test_etc_ekim_yoksa_hesaplanmaz():
    bos = etc_urun([1, 1], 0.3, 1.0, 0.5, (1, 1, 1, 1), None)
    assert bos["durum"] == "kanıt gerekli" and bos["etc"] is None
    dolu = etc_urun([2, 2, 2, 2], 0.5, 1.0, 0.5, (1, 1, 1, 1), "2024-04-01")
    assert dolu["durum"] == "hesaplandi"
    assert dolu["etc"][0] == 1.0 and dolu["etc"][1] == 2.0


def test_gamma_ve_normal_bilinen_deger():
    assert abs(gamma_cdf(1, 1, 1) - (1 - math.exp(-1))) < 1e-6
    assert gamma_cdf(0, 2, 1) == 0
    assert abs(_norm_ters(0.5)) < 1e-9
    assert abs(_norm_ters(0.975) - 1.95996398454) < 1e-6


def test_spi_kisa_dizi_ve_siralama():
    kisa = spi([1, 2, 3])
    assert kisa["durum"] == "yetersiz" and kisa["indeks"] is None
    dizi = [10] * 29 + [0]
    assert spi(dizi)["durum"] == "yetersiz"  # 30. değer var ama yağışlı yıl tek tip; 29 eşit + 0
    # 30 yağışlı yıl, biri belirgin kurak
    yagis = [20.0] * 29 + [5.0]
    sonuc = spi(yagis)
    assert sonuc["durum"] == "hesaplandi"
    assert sonuc["indeks"][-1] < min(sonuc["indeks"][:-1])
    assert spi([None] * 30)["indeks"] is None


def test_spei_dengesi_ve_medyan():
    assert spei([1, 2], [1])["durum"] == "yetersiz"
    # simetrik denge: medyan 0, SPEI yaklaşık 0
    D_p = [10 + (i % 5) for i in range(40)]
    et = [10] * 40
    sonuc = spei(D_p, et)
    assert sonuc["durum"] == "hesaplandi"
    assert sonuc["denge"][0] == 0 or sonuc["denge"][0] == D_p[0] - 10
    xi, alpha, k = 3.0, 2.0, 0.0
    assert abs(glo_cdf(xi, xi, alpha, k) - 0.5) < 1e-9


def test_su_dengesi_denklem_85():
    assert su_dengesi([{"yagis_mm": 0, "yuzey_akisi_mm": 0, "sulama_mm": 0, "etc_mm": 1}], 100)["durum"] == "kanıt gerekli"
    gunler = [
        {"yagis_mm": 0, "yuzey_akisi_mm": 0, "sulama_mm": 0, "etc_mm": 5},
        {"yagis_mm": 40, "yuzey_akisi_mm": 0, "sulama_mm": 0, "etc_mm": 5},
        {"yagis_mm": 0, "yuzey_akisi_mm": 0, "sulama_mm": 0, "etc_mm": 10},
    ]
    s = su_dengesi(gunler, 100, kapiler_mm=0)
    assert s["dr"] == [5.0, 0.0, 10.0]
    assert s["derine_sizma"][1] == 30.0
    bos = dict(gunler[0])
    bos["etc_mm"] = None
    assert su_dengesi([bos], 100, kapiler_mm=0)["dr"] is None


def test_gdd_mevcut_tanim_ve_taban_yok():
    assert gdd_gun(36, 20, 10) == 18.0
    assert gdd_gun(10, 2, 10) == 0.0
    assert gdd_gun(20, 10, 10, 15, "kirpma") == 2.5  # (15+10)/2 - 10
    assert gdd_toplam([(None, 1)], None)["durum"] == "kanıt gerekli"
    assert gdd_gun(None, 1, 10) is None


def test_don_hava_ve_cim_boslugu():
    hava = don_gunu([1.0, -0.1, None], 0)
    assert hava["gun"] == 1 and hava["eksik"] == 1
    cim = don_gunu(None)
    assert cim["durum"] == "kanıt gerekli" and cim["gun"] is None
