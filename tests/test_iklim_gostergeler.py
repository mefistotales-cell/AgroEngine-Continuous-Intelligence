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


def test_spei_out_of_support_left_empty():
    from app import iklim_gostergeler as g
    p = [10.0 + (i % 7) for i in range(30)] + [500.0]  # tek uç değer sınırlı dağılımın dışına düşebilir
    e = [50.0] * 31
    r = g.spei(p, e)
    assert r["durum"] == "hesaplandi"
    assert all(v is None or -6 < v < 6 for v in r["indeks"])
    assert r["sinir_disi"] == sum(v is None for v in r["indeks"])


def test_birikimli_and_il_kuraklik_counts():
    from app import iklim_gostergeler as g
    assert g._birikimli([1, 2, None, 4, 5], 2) == [None, 3, None, None, 9]
    import random
    rnd = random.Random(1)
    girdi = {(y, m): (rnd.gammavariate(2, 20), 60 + rnd.random() * 10) for y in range(1981, 2016) for m in range(1, 13)}
    rows = g.il_kuraklik(girdi, range(1981, 2016), olcekler=(1, 3))
    assert len(rows) == 35 * 12 + (35 * 12 - 2)  # 3 aylık ölçekte ilk iki ay pencereyi dolduramaz
    assert all(r["spi"] is not None for r in rows)
    assert {r["spi_uyum"] for r in rows} <= {"iyi"} | {r["spi_uyum"] for r in rows if r["spi_uyum"].startswith("zayıf")}


def test_il_kuraklik_short_or_gappy_series_not_filled():
    from app import iklim_gostergeler as g
    girdi = {(y, m): (30.0 + y % 5 + m, 50.0) for y in range(1981, 2001) for m in range(1, 13)}
    rows = g.il_kuraklik(girdi, range(1981, 2001), olcekler=(1,))
    assert all(r["spi"] is None and "en az 30 yıl" in r["neden"] for r in rows)
    girdi = {(y, m): (30.0 + (y * m) % 17, 50.0 + y % 3) for y in range(1981, 2016) for m in range(1, 13)}
    girdi[(1990, 5)] = (None, 50.0)
    rows = g.il_kuraklik(girdi, range(1981, 2016), olcekler=(1,))
    may = [r for r in rows if r["ay"] == 5]
    assert all(r["spi"] is None and "boş değer" in r["neden"] for r in may)


def test_uyum_durumu():
    from app import iklim_gostergeler as g
    assert g.uyum_durumu({"durum": "hesaplandi", "indeks": [-1.0, 1.0, -1.0, 1.0]}) == "iyi"
    assert g.uyum_durumu({"durum": "hesaplandi", "indeks": [-3.0, 3.0, -3.0, 3.0]}).startswith("zayıf")
    assert g.uyum_durumu({"durum": "kanıt gerekli"}) == ""


def test_kuraklik_arsivi_committed_matches_manifest():
    import csv
    import gzip
    import hashlib
    import json
    from pathlib import Path
    kok = Path(__file__).resolve().parents[1] / "datasets/iklim"
    m = json.loads((kok / "kuraklik_spi_spei_il_aylik_manifest.json").read_text())
    f = kok / "kuraklik_spi_spei_il_aylik.csv.gz"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == m["sha256"]
    for k, sha in m["kaynaklar"].items():
        assert hashlib.sha256((kok / k).read_bytes()).hexdigest() == sha
    assert m["iller"] == 81 and m["donem"] == [1981, 2025] and m["satir"] == 81 * (45 * 12 * 4 - (0 + 2 + 5 + 11))
    with gzip.open(f, "rt", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["il"] == "Konya" and r["olcek_ay"] == "12" and r["ay"] == "12"]
    spei = {int(r["yil"]): float(r["spei"]) for r in rows}
    assert spei[2025] < -1.5 and spei[2008] < -1.5  # bilinen kurak yıllar


def test_lmoment_location_invariant_spei_dry_month():
    """Regresyon: çizim konumlu α-PWM kaydırmaya duyarlıydı; kurak ayda (D ≈ −170 mm) SPEI'nin ss'si 1,4'e çıkıyordu."""
    import random
    from app import iklim_gostergeler as g
    random.seed(3)
    base = [random.gauss(0, 7) for _ in range(45)]
    a = g.spei([0.0] * 45, [-v for v in base])["indeks"]
    b = g.spei([0.0] * 45, [175 - v for v in base])["indeks"]
    assert a == b
    m = sum(b) / len(b)
    assert abs(m) < 0.1 and 0.85 < (sum((v - m) ** 2 for v in b) / len(b)) ** 0.5 < 1.15


def test_spei_fallback_distributions_and_calibration_subset():
    import random
    from app import iklim_gostergeler as g
    random.seed(5)
    xs = [random.gammavariate(2, 30) - 80 for _ in range(3000)]
    for ad, (pf, cdf) in g.DAGILIMLAR.items():
        idx, _ = g._donustur(xs, cdf, pf(xs))
        v = [x for x in idx if x is not None]
        assert abs(sum(v) / len(v)) < 0.05, ad
    P = [50 + i for i in range(45)]
    kal = [1991 <= y <= 2020 for y in range(1981, 2026)]
    r = g.spei(P, [0] * 45, kal=kal, yedek=True)
    assert r["durum"] == "hesaplandi" and r["dagilim"] in g.DAGILIMLAR
    assert g.spei(P[:35], [0] * 35, kal=kal[:35])["durum"] == "yetersiz"  # kalibrasyonda 30 yıldan az


def test_spi_zero_outside_calibration_not_invented():
    from app import iklim_gostergeler as g
    P = [10.0 + (i % 7) for i in range(45)]
    P[0] = 0.0  # 1981: kalibrasyon (1991–2020) dışında, kalibrasyonda hiç sıfır yok
    kal = [1991 <= y <= 2020 for y in range(1981, 2026)]
    r = g.spi(P, kal=kal)
    assert r["indeks"][0] is None and r["indeks"][1] is not None
