"""CHIRPS il betiği: ağırlık tablosu (gerçek veri) ve il ortalaması hesabı."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chirps_il  # noqa: E402


def test_agirlik_tablosu_81_il_ve_worldcover_toplamlari():
    a = chirps_il.agirliklar()
    assert sorted(a) == list(range(1, 82))
    alan = sum(h[2] for v in a.values() for h in v)
    tarim = sum(h[3] for v in a.values() for h in v)
    # WorldCover 2021 + geoBoundaries ADM1 ara ızgarasından (0,002°): 775.948 km², ekili alan 194.529 km²
    assert alan == pytest.approx(775_948, abs=5)
    assert tarim == pytest.approx(194_529, abs=5)
    assert sum(h[2] for h in a[42]) == pytest.approx(40_614, abs=5)  # Konya il alanı
    assert sum(h[3] for h in a[42]) == pytest.approx(18_705, abs=5)  # Konya ekili alanı
    assert sum(h[3] for h in a[53]) < 1  # Rize: WorldCover sınıf 40 (tek yıllık ekili) yok denecek kadar az
    for v in a.values():
        for la, lo, _, _ in v:
            # 0,05° CHIRPS hücre merkezi: x.025 / x.075
            assert round(la * 1000) % 50 == 25 and round(lo * 1000) % 50 == 25


def test_il_ortalamasi_eksik_hucreyi_cikarir_ve_kapsamayi_yazar():
    np = pytest.importorskip("numpy")
    enlem = np.array([40.025, 39.975])
    boylam = np.array([30.025, 30.075])
    agirlik = {1: [(40.025, 30.025, 3.0, 1.0), (39.975, 30.075, 1.0, 0.0)],
               2: [(39.975, 30.025, 2.0, 2.0)]}
    deger = np.array([[10.0, 0.0], [99.0, 2.0]])
    eksik = np.array([[False, False], [True, False]])
    satir = chirps_il.il_ortalamalari(enlem, boylam, [("2020-01-01", deger, eksik)], agirlik)
    assert satir[0] == ["2020-01-01", 1, 8.0, 1.0, 10.0, 1.0]
    # 2. ilin tek hücresi eksik: değer uydurulmaz
    assert satir[1] == ["2020-01-01", 2, "", "", "", ""]


def test_aylik_toplam_eksik_gunde_bos_kalir():
    gun = [{"tarih": f"2020-02-{d:02d}", "plaka": "6", "yagis_mm_alan": "1.0", "yagis_mm_tarim": "2.0"}
           for d in range(1, 30)]
    gun[3]["yagis_mm_tarim"] = ""
    assert chirps_il.aylik_toplamlar(gun) == [[2020, 2, 6, 29.0, 0, "", 1]]
    # 2021 şubatı 28 gün; 27 gün gelirse eksik 1
    gun2 = [{"tarih": f"2021-02-{d:02d}", "plaka": "6", "yagis_mm_alan": "1", "yagis_mm_tarim": "1"} for d in range(1, 28)]
    assert chirps_il.aylik_toplamlar(gun2) == [[2021, 2, 6, "", 1, "", 1]]


def test_normal_yalniz_1991_2020_ve_yillik_tam_ise():
    aylik = [[y, m, 1, 10.0, 0, 5.0, 0] for y in range(1985, 2026) for m in range(1, 13)]
    aylik = [r if not (r[0] == 2000 and r[1] == 3) else [2000, 3, 1, "", 2, 5.0, 0] for r in aylik]
    n = chirps_il.normaller(aylik)
    assert n[0] == [1, 0, "", "", 60.0, 30]
    assert n[3] == [1, 3, 10.0, 29, 5.0, 30]
