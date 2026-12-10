#!/usr/bin/env python3
"""ERA5-Land saatlik, Türkiye 2015-2025: ay ay sırayla indir, her yılı dört çeyrek ZIP yap.

Veri kümesi `reanalysis-era5-land`; 7 değişken, 24 saat, NetCDF, alan K 42,2 B 25,5 G 35,8 D 44,9.
CDS aynı veri kümesi için tek kuyruk izin veriyor; istekler sırayla gider.
Anahtar ~/.cdsapirc ya da CDSAPI_URL/CDSAPI_KEY ortam değişkenlerinden gelir; depoya yazılmaz.
Ham dosyalar depoya girmez; GitHub Release `era5-land-saatlik-2015-2025` ek dosyası olarak durur
(`datasets/iklim/era5land_saatlik_manifest.json`).
Kullanım: python scripts/era5land_saatlik_indir.py ÇIKTI_DİZİNİ
"""
import calendar, sys, time, zipfile
from pathlib import Path
import cdsapi

ALAN = [42.2, 25.5, 35.8, 44.9]
DEGISKENLER = ["2m_temperature", "volumetric_soil_water_layer_1", "volumetric_soil_water_layer_2",
               "volumetric_soil_water_layer_3", "volumetric_soil_water_layer_4",
               "total_evaporation", "total_precipitation"]
KOK = Path(sys.argv[1] if len(sys.argv) > 1 else "veri")
AYLIK, YILLIK = KOK / "aylik", KOK / "zip"
AYLIK.mkdir(parents=True, exist_ok=True); YILLIK.mkdir(parents=True, exist_ok=True)
c = cdsapi.Client(quiet=True)

def ay_indir(yil, ay):
    hedef = AYLIK / f"era5land_tr_{yil}_{ay:02d}.zip"
    if hedef.exists() and zipfile.is_zipfile(hedef):
        return hedef
    istek = {"variable": DEGISKENLER, "year": str(yil), "month": f"{ay:02d}",
             "day": [f"{g:02d}" for g in range(1, calendar.monthrange(yil, ay)[1] + 1)],
             "time": [f"{h:02d}:00" for h in range(24)], "area": ALAN,
             "data_format": "netcdf", "download_format": "zip"}
    for deneme in range(1, 6):
        try:
            gecici = hedef.with_suffix(".part")
            c.retrieve("reanalysis-era5-land", istek, str(gecici))
            if not zipfile.is_zipfile(gecici):
                raise RuntimeError("bozuk zip")
            gecici.rename(hedef)
            return hedef
        except Exception as e:
            print(f"  {yil}-{ay:02d} deneme {deneme} hata: {e}", flush=True)
            time.sleep(60 * deneme)
    raise SystemExit(f"{yil}-{ay:02d} indirilemedi")

def yil_zip(yil):
    # 500 MB gönderim sınırı için yıl dört çeyrek ZIP'e bölünür
    for q in range(1, 5):
        cikti = YILLIK / f"era5land_tr_{yil}_c{q}.zip"
        if cikti.exists():
            continue
        gecici = cikti.with_suffix(".part")
        with zipfile.ZipFile(gecici, "w", zipfile.ZIP_STORED) as z:
            for ay in range(3 * q - 2, 3 * q + 1):
                with zipfile.ZipFile(AYLIK / f"era5land_tr_{yil}_{ay:02d}.zip") as m:
                    for ad in m.namelist():
                        z.writestr(f"{yil}/{yil}-{ay:02d}/{ad}", m.read(ad))
        gecici.rename(cikti)
        print(f"CEYREK TAMAM {cikti}", flush=True)

for yil in range(2015, 2026):
    for ay in range(1, 13):
        t = time.time()
        f = ay_indir(yil, ay)
        print(f"{yil}-{ay:02d} ok {f.stat().st_size/1e6:.0f} MB {time.time()-t:.0f} sn", flush=True)
    yil_zip(yil)
print("HEPSI TAMAM", flush=True)
