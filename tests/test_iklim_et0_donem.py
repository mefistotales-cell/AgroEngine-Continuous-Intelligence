"""AgERA5 ET₀ özeti 1981–2014 paketine de uygulanır. Eksik ayın toplamı yazılmaz."""
import csv
import gzip
from pathlib import Path

import pytest

from app.iklim_et0 import AYLIK, ozet_yaz


def _yaz(yol, satirlar):
    with gzip.open(yol, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)


def test_eksik_ay_toplami_yok_ve_depo_korunur(tmp_path):
    satirlar = []
    for gun in range(1, 29):
        satirlar.append({
            "tarih": f"1981-02-{gun:02d}", "il_plaka": "1", "il": "Adana",
            "et0_nokta_mm_gun": "1.5", "nokta_enlem": "37.0", "nokta_boylam": "35.3",
            "et0_il_alan_agirlikli_mm_gun": "1.0", "il_gecerli_grid_alan_payi": "1",
        })
    # ocakta tek gün: toplam yazılmamalı
    satirlar.append({
        "tarih": "1981-01-15", "il_plaka": "1", "il": "Adana",
        "et0_nokta_mm_gun": "9", "nokta_enlem": "37.0", "nokta_boylam": "35.3",
        "et0_il_alan_agirlikli_mm_gun": "9", "il_gecerli_grid_alan_payi": "1",
    })
    gunluk = tmp_path / "gunluk.csv.gz"
    _yaz(gunluk, satirlar)
    with pytest.raises(ValueError):
        ozet_yaz(gunluk, AYLIK.parent)
    denetim = ozet_yaz(gunluk, tmp_path / "cikti")
    assert denetim["aylik_satir"] == 2  # şubat, iki yöntem
    assert denetim["yillik_satir"] == 0
    with gzip.open(tmp_path / "cikti" / "agera5_et0_il_aylik.csv.gz", "rt", encoding="utf-8") as f:
        aylar = list(csv.DictReader(f))
    assert {int(r["ay"]) for r in aylar} == {2}
    assert all(float(r["deger"]) in (28.0, 42.0) for r in aylar)
