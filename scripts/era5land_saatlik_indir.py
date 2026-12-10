#!/usr/bin/env python3
"""ERA5-Land saatlik, Türkiye kutusu: CDS'ten ay ay sırayla indir (her ay bir NetCDF ZIP).

Veri kümesi `reanalysis-era5-land`; 7 değişken, 24 saat, alan K 42,2 B 25,5 G 35,8 D 44,9. CDS aynı veri kümesi
için tek kuyruk izin verir; istekler sırayla gider, inmiş ay atlanır. Anahtar ~/.cdsapirc ya da CDSAPI_URL/CDSAPI_KEY
ortam değişkenlerinden gelir; depoya yazılmaz.

Ham dosyalar main dalına girmez: `veri-era5-land-saatlik` GitHub Release ekine konur ve
`datasets/iklim/era5land_saatlik/manifest.json` dosyasına bayt ve SHA-256 ile yazılır
(indirme ve doğrulama: `scripts/era5land_saatlik_getir.py`).

    python scripts/era5land_saatlik_indir.py ÇIKTI_DİZİNİ [İLK_YIL [SON_YIL]]
"""
import calendar
import sys
import time
import zipfile
from pathlib import Path

ALAN = [42.2, 25.5, 35.8, 44.9]
DEGISKENLER = ["2m_temperature", "volumetric_soil_water_layer_1", "volumetric_soil_water_layer_2",
               "volumetric_soil_water_layer_3", "volumetric_soil_water_layer_4",
               "total_evaporation", "total_precipitation"]


def istek(yil, ay):
    return {"variable": DEGISKENLER, "year": str(yil), "month": f"{ay:02d}",
            "day": [f"{g:02d}" for g in range(1, calendar.monthrange(yil, ay)[1] + 1)],
            "time": [f"{h:02d}:00" for h in range(24)], "area": ALAN,
            "data_format": "netcdf", "download_format": "zip"}


def ay_indir(istemci, kok, yil, ay, deneme=5):
    hedef = Path(kok) / str(yil) / f"era5land_tr_{yil}_{ay:02d}.zip"
    if hedef.exists() and zipfile.is_zipfile(hedef):
        return hedef
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef.with_suffix(".part")
    for i in range(1, deneme + 1):
        try:
            istemci.retrieve("reanalysis-era5-land", istek(yil, ay), str(gecici))
            if not zipfile.is_zipfile(gecici):
                raise RuntimeError("bozuk zip")
            gecici.rename(hedef)
            return hedef
        except Exception as e:  # CDS kuyruk ya da ağ hatası: bekleyip yeniden dene
            print(f"  {yil}-{ay:02d} deneme {i} hata: {e}", flush=True)
            time.sleep(60 * i)
    raise SystemExit(f"{yil}-{ay:02d} indirilemedi")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    kok = Path(argv[0] if argv else "veri")
    ilk = int(argv[1]) if len(argv) > 1 else 2015
    son = int(argv[2]) if len(argv) > 2 else ilk
    import cdsapi  # yalnız indirmede gerekir

    istemci = cdsapi.Client(quiet=True)
    for yil in range(ilk, son + 1):
        for ay in range(1, 13):
            t = time.time()
            f = ay_indir(istemci, kok, yil, ay)
            print(f"{yil}-{ay:02d} ok {f.stat().st_size / 1e6:.0f} MB {time.time() - t:.0f} sn", flush=True)
    print("HEPSI TAMAM", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
