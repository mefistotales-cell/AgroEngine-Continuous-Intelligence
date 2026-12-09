#!/usr/bin/env python3
"""ESA WorldCover 2021 v200 (10 m) -> 81 il tarım alanı ve AgERA5 0,1° hücre ağırlıkları.

Tarım alanı = WorldCover sınıf 40 (Cropland). Hesap:
  1. Her 10 m karo, 24x24 piksellik bloklara (0,002°) toplanır: blokta kaç piksel
     sınıf 40, kaç piksel geçerli (0 = veri yok).
  2. İl sınırları (geoBoundaries gbOpen TUR ADM1, basitleştirilmiş; SHA-256 denetimli)
     0,002° ızgaraya merkez kuralıyla rasterleştirilir.
  3. Alan, enleme göre düzeltilmiş hücre alanıyla (WGS84 küresel yaklaşık) km² olur.
  4. 0,002° hücreler AgERA5 0,1° hücrelerine (merkezler 0,1'in katları, kenarlar ,05)
     tam oturur; her (il, AgERA5 hücresi) için tarım alanı km² yazılır.

Girdi: ham/worldcover/*.tif, ham/tur_adm1.geojson, il_merkezleri.json
Çıktı: cikti/1_worldcover_tarim/il_tarim_alani.csv, agera5_hucre_tarim_agirliklari.csv

Depo içinde çalıştırılmaz: editörün 9 Aralık 2026 paket dizininde (ham/, cikti/) elle çalıştırıldı; ağ kullanmaz,
karolar önceden indirilmiş olmalıdır. Çıktılar `datasets/iklim/worldcover_*` ve `app.iklim_et0 isle` girdisidir.
"""
import csv
import glob
import json
import math
import pathlib
import re

import numpy as np
import rasterio
from rasterio import features
from rasterio.transform import from_origin
from rasterio.windows import Window
from shapely.geometry import shape

K = pathlib.Path(__file__).resolve().parent.parent
CIKTI = K / "cikti" / "1_worldcover_tarim"
CIKTI.mkdir(parents=True, exist_ok=True)

ADIM = 0.002                      # ara ızgara (derece)
BLOK = 24                         # 10 m karo pikseli = 1/12000°, 24 piksel = 0,002°
BATI, DOGU, GUNEY, KUZEY = 24.0, 45.0, 33.0, 45.0
NX = round((DOGU - BATI) / ADIM)  # 10500
NY = round((KUZEY - GUNEY) / ADIM)  # 6000
TARIM = 40

tarim = np.zeros((NY, NX), dtype=np.uint16)
gecerli = np.zeros((NY, NX), dtype=np.uint16)

for yol in sorted(glob.glob(str(K / "ham" / "worldcover" / "*.tif"))):
    m = re.search(r"_N(\d\d)E(\d\d\d)_", yol)
    lat0, lon0 = int(m.group(1)), int(m.group(2))
    with rasterio.open(yol) as r:
        assert r.width == r.height == 36000, yol
        assert abs(r.transform.a - 1 / 12000) < 1e-12 and abs(r.transform.c - lon0) < 1e-9
        assert abs(r.transform.f - (lat0 + 3)) < 1e-9
        satir0 = round((KUZEY - (lat0 + 3)) / ADIM)
        sutun0 = round((lon0 - BATI) / ADIM)
        SERIT = BLOK * 100
        for s in range(0, 36000, SERIT):
            a = r.read(1, window=Window(0, s, 36000, SERIT))
            n = a.reshape(100, BLOK, 1500, BLOK)
            t = (n == TARIM).sum(axis=(1, 3), dtype=np.uint16)
            g = (n != 0).sum(axis=(1, 3), dtype=np.uint16)
            rs = satir0 + s // BLOK
            tarim[rs:rs + 100, sutun0:sutun0 + 1500] += t
            gecerli[rs:rs + 100, sutun0:sutun0 + 1500] += g
    print("karo", pathlib.Path(yol).name, flush=True)

katalog = json.loads((K / "il_merkezleri.json").read_text(encoding="utf-8"))
geo = json.loads((K / "ham" / "tur_adm1.geojson").read_text(encoding="utf-8"))
geometri = {f["properties"]["shapeName"]: f["geometry"] for f in geo["features"]}
iller = sorted(katalog["iller"], key=lambda i: i["plaka"])
donusum = from_origin(BATI, KUZEY, ADIM, ADIM)
il_izgara = features.rasterize(
    ((shape(geometri[i["kaynak_ad"]]), i["plaka"]) for i in iller),
    out_shape=(NY, NX), transform=donusum, fill=0, dtype="uint8",
)

enlem = KUZEY - ADIM * (np.arange(NY) + 0.5)
hucre_km2 = (ADIM * 111.320 * np.cos(np.radians(enlem))) * (ADIM * 110.574)  # satır başına
piksel_km2 = (hucre_km2 / (BLOK * BLOK))[:, None]
tarim_km2 = tarim * piksel_km2
gecerli_km2 = gecerli * piksel_km2
alan_km2 = np.broadcast_to(hucre_km2[:, None], (NY, NX))

# AgERA5 hücre indisleri (merkez = indis * 0,1)
sut_hucre = (np.arange(NX) + round((BATI + 0.05) / ADIM)) // 50
sat_hucre = (round((KUZEY + 0.05) / ADIM) - 1 - np.arange(NY)) // 50

with (CIKTI / "il_tarim_alani.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["plaka", "il", "il_alani_km2", "worldcover_gecerli_km2", "tarim_alani_km2", "tarim_payi"])
    for il in iller:
        m = il_izgara == il["plaka"]
        a, g, t = alan_km2[m].sum(), gecerli_km2[m].sum(), tarim_km2[m].sum()
        w.writerow([il["plaka"], il["ad"], round(a, 1), round(g, 1), round(t, 2), round(t / g, 4) if g else ""])

with (CIKTI / "agera5_hucre_tarim_agirliklari.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["plaka", "il", "hucre_enlem", "hucre_boylam", "il_hucre_alani_km2", "tarim_alani_km2"])
    for il in iller:
        satir, sutun = np.nonzero(il_izgara == il["plaka"])
        anahtar = sat_hucre[satir] * 10000 + sut_hucre[sutun]
        ak = np.unique(anahtar)
        t = np.bincount(np.searchsorted(ak, anahtar), weights=tarim_km2[satir, sutun], minlength=len(ak))
        a = np.bincount(np.searchsorted(ak, anahtar), weights=alan_km2[satir, sutun], minlength=len(ak))
        for k, tt, aa in zip(ak, t, a):
            w.writerow([il["plaka"], il["ad"], round((k // 10000) * 0.1, 1), round((k % 10000) * 0.1, 1),
                        round(aa, 3), round(tt, 3)])

np.savez_compressed(K / "ara_tarim_izgara.npz", tarim=tarim, gecerli=gecerli, il=il_izgara)
print("BITTI")
