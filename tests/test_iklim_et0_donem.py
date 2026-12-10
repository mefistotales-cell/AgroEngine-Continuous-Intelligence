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


def _yil_dosyasi(dizin, yil, eksik_gun=False):
    import calendar
    import datetime as dt

    d = Path(dizin) / f"agera5-et0-yil-{yil}"
    d.mkdir(parents=True)
    gun = 366 if calendar.isleap(yil) else 365
    satir = []
    for i in range(gun - (1 if eksik_gun else 0)):
        t = (dt.date(yil, 1, 1) + dt.timedelta(days=i)).isoformat()
        for p in range(1, 82):
            satir.append({"tarih": t, "il_plaka": str(p), "il": f"İl{p}", "et0_nokta_mm_gun": "2",
                          "nokta_enlem": "37", "nokta_boylam": "35", "et0_il_alan_agirlikli_mm_gun": "1",
                          "il_gecerli_grid_alan_payi": "1"})
    _yaz(d / f"agera5_et0_81il_{yil}.csv.gz", satir)
    (d / f"agera5_et0_{yil}_metaveri.json").write_text("{}", encoding="utf-8")


def test_donem_isle(tmp_path):
    import json

    from app.iklim_et0 import donem_isle

    for y in (1983, 1984):
        _yil_dosyasi(tmp_path / "ham", y)
    hedef = {k: tmp_path / f"{k}.csv.gz" for k in ("aylik", "yillik")}
    den = donem_isle(tmp_path / "ham", tmp_path / "g.csv.gz", 1983, 1984, hedef["aylik"], hedef["yillik"],
                     tmp_path / "m.json")
    assert den["gunluk_satir"] == 81 * 731 and den["kayit"] == {"aylik": 81 * 24, "yillik": 81 * 2}
    m = json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))
    assert len(m["ham_dosyalar"]) == 4 and m["donem"] == [1983, 1984]
    with gzip.open(hedef["yillik"], "rt", encoding="utf-8") as f:
        assert {float(r["deger"]) for r in csv.DictReader(f)} == {365.0, 366.0, 730.0, 732.0}


def test_donem_eksik_yil_ve_gun(tmp_path):
    from app.iklim_et0 import donem_isle

    _yil_dosyasi(tmp_path / "a", 1983)
    with pytest.raises(ValueError, match="Eksik yıllar"):
        donem_isle(tmp_path / "a", tmp_path / "g.csv.gz", 1983, 1984, tmp_path / "x", tmp_path / "y", tmp_path / "z")
    _yil_dosyasi(tmp_path / "b", 1983, eksik_gun=True)
    with pytest.raises(ValueError, match="Beklenen"):
        donem_isle(tmp_path / "b", tmp_path / "g.csv.gz", 1983, 1983, tmp_path / "x", tmp_path / "y", tmp_path / "z")


def test_depodaki_1981_2014_ozeti():
    import json

    from app.iklim_et0 import DONEM_AYLIK, DONEM_MANIFEST, DONEM_YILLIK, sha256_file

    m = json.loads(DONEM_MANIFEST.read_text(encoding="utf-8"))
    assert m["denetimler"]["gunluk_satir"] == 81 * 12418 and m["kayit"] == {"aylik": 33048, "yillik": 2754}
    assert m["aylik_sha256"] == sha256_file(DONEM_AYLIK) and m["yillik_sha256"] == sha256_file(DONEM_YILLIK)
    assert len(m["ham_dosyalar"]) == 102


def test_istasyon_karsilastirmasi_tagem_dsi():
    import statistics as st

    from app.iklim_et0 import ROOT

    with open(ROOT / "datasets/iklim/et0_istasyon_karsilastirma_tagem_dsi.csv", encoding="utf-8") as f:
        satir = list(csv.DictReader(f))
    assert len(satir) == 78 and len({r["il"] for r in satir}) == 78
    sapma = [float(r["sapma_tek_hucre_yuzde"]) for r in satir]
    assert abs(st.median(sapma) - 2.4) < 0.05
    for r in satir:
        hesap = (float(r["agera5_tek_hucre_mm_yil_1985_2014"]) - float(r["rehber_et0_mm_yil"])) / float(r["rehber_et0_mm_yil"]) * 100
        assert abs(hesap - float(r["sapma_tek_hucre_yuzde"])) < 0.1, r["il"]


def test_kahramanmaras_a_kabi_saha_verisi():
    import json

    from app.iklim_et0 import ROOT

    with open(ROOT / "datasets/iklim/kahramanmaras_a_kabi_usta2024.csv", encoding="utf-8") as f:
        satir = list(csv.DictReader(f))
    assert len(satir) == 246 and satir[0]["tarih"] == "2020-07-01" and satir[-1]["tarih"] == "2021-10-31"
    for r in satir:
        assert abs(float(r["eto_fao56_mm_gun"]) / float(r["epan_mm_gun"]) - float(r["kp"])) < 0.002, r["tarih"]
    k = json.loads((ROOT / "datasets/iklim/kahramanmaras_a_kabi_karsilastirma.json").read_text(encoding="utf-8"))
    hepsi = k["sonuc"]["hepsi"]["saha_eto_vs_agera5_hucre"]
    assert hepsi["n"] == 246 and hepsi["bias"] < 0 and hepsi["r"] > 0.9
    toplam = sum(float(r["eto_fao56_mm_gun"]) for r in satir) / len(satir)
    assert abs(toplam - hepsi["ort_ref"]) < 0.01
