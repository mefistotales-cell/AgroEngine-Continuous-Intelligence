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
