"""ERA5-Land il serisi: birikim kuralı, maskeli hücre, depodaki çıktılar."""
import csv
import gzip
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import era5land_il as e  # noqa: E402

D = Path(__file__).resolve().parents[1] / "datasets" / "iklim"


def test_birikimli_toplam_ertesi_gun_00_utc_degeridir():
    np = pytest.importorskip("numpy")
    gun = 2
    # 1 hücre; tp her saat 0,1 mm birikir, 00 UTC'de önceki günün 24 saatlik toplamı durur
    tp = np.zeros((gun * 24, 1, 1))
    tp[0] = 0.005          # 1. günün 00 UTC'si: önceki ayın son günü (bu aya yazılmaz)
    tp[1:24] = np.arange(1, 24).reshape(-1, 1, 1) * 0.0001
    tp[24] = 0.0024        # 2. günün 00 UTC'si: 1. günün toplamı 2,4 mm
    tp[25:48] = np.arange(1, 24).reshape(-1, 1, 1) * 0.0002
    a = {"t2m": np.full((gun * 24, 1, 1), 273.15), "tp": tp, "e": -tp / 2}
    for k in ("swvl1", "swvl2", "swvl3", "swvl4"):
        a[k] = np.full((gun * 24, 1, 1), 0.3)
    sonraki = {"tp": np.array([[0.0048]]), "e": np.array([[-0.0024]])}
    h = e.ay_gunluk([date(2015, 1, 1), date(2015, 1, 2)], a, sonraki)
    assert h["yagis_mm"][:, 0].tolist() == pytest.approx([2.4, 4.8])
    assert h["buharlasma_mm"][:, 0].tolist() == pytest.approx([1.2, 2.4])
    assert h["t2m_ort_c"][:, 0].tolist() == pytest.approx([0.0, 0.0])
    # Son ayın ertesi yoksa son günün toplamı uydurulmaz
    h = e.ay_gunluk([date(2015, 1, 1), date(2015, 1, 2)], a, None)
    assert h["yagis_mm"][0, 0] == pytest.approx(2.4) and np.isnan(h["yagis_mm"][1, 0])


def test_maskeli_hucre_paydadan_duser_ve_kapsamada_gorunur():
    np = pytest.importorskip("numpy")
    enlem, boylam = np.array([37.0]), np.array([35.0, 35.1])
    tablo = [(1, "Adana", 37.0, 35.0, 3.0, 1.0), (1, "Adana", 37.0, 35.1, 1.0, 3.0),
             (1, "Adana", 40.0, 30.0, 4.0, 0.0)]  # ızgara dışı
    pl, W, top = e.matrisler(enlem, boylam, tablo)
    V = np.array([[10.0, 20.0], [10.0, np.nan]])
    ort, kap = e.il_ortalamasi(V, W["tarim"], top["tarim"])
    assert ort[:, 0].tolist() == pytest.approx([17.5, 10.0])
    assert kap[0] == pytest.approx(0.25)  # en kötü gün: 1/4 tarım ağırlığı
    ort, kap = e.il_ortalamasi(V, W["alan"], top["alan"])
    assert ort[0, 0] == pytest.approx(12.5) and kap[0] == pytest.approx(3 / 8)


def _oku(ad):
    with gzip.open(D / ad, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_depodaki_ciktilar_manifestle_tutar():
    m = json.loads((D / "era5land_il_manifest.json").read_text(encoding="utf-8"))
    assert m["girdi_dosyalari"] == 132 and m["il_sayisi"] == 81
    assert m["gun_araligi"] == ["2015-01-01", "2025-12-31"]
    gun = (date(2025, 12, 31) - date(2015, 1, 1)).days + 1
    assert m["gunluk_satir"] == 81 * gun
    # Yalnız 2025-12-31'in birikimli toplamları eksik (2026-01-01 00 UTC yok)
    assert m["eksik_gunluk_deger"]["yagis_mm"] == m["eksik_gunluk_deger"]["buharlasma_mm"] == 81
    assert m["eksik_gunluk_deger"]["t2m_ort_c"] == 0
    for ad in ("era5land_il_aylik.csv.gz", "era5land_il_yillik.csv.gz", "era5land_il_gunluk_ornek.csv.gz"):
        assert m["ciktilar"][ad]["sha256"] == hashlib.sha256((D / ad).read_bytes()).hexdigest()
    aylik = _oku("era5land_il_aylik.csv.gz")
    assert len(aylik) == 81 * 132 * 2 == m["ciktilar"]["era5land_il_aylik.csv.gz"]["satir"]
    assert {r["agirlik"] for r in aylik} == {"alan", "tarim"}
    assert all(float(r["yagis_toplam_mm"]) >= 0 and 0 < float(r["kapsama"]) <= 1 for r in aylik)
    son = [r for r in aylik if r["yil"] == "2025" and r["ay"] == "12"]
    assert all(r["yagis_gun_sayisi"] == "30" for r in son)
    assert len(_oku("era5land_il_yillik.csv.gz")) == 81 * 11 * 2
    ornek = _oku("era5land_il_gunluk_ornek.csv.gz")
    assert {int(r["plaka"]) for r in ornek} == set(e.ORNEK_ILLER) and len(ornek) == 4 * gun
