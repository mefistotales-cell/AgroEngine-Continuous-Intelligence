#!/usr/bin/env python3
"""AgERA5 v2 FAO-56 ET₀ -> 81 il, TARIM ALANI ağırlıklı günlük ortalama, 2015–2025.

Ağırlık: her (il, AgERA5 0,1° hücresi) için ESA WorldCover 2021 tarım alanı km²
(worldcover_tarim.py çıktısı). Değeri olmayan (deniz vb.) hücreler dışarıda kalır;
"gecerli_tarim_payi" o gün geçerli ET₀ taşıyan tarım alanının ildeki tüm tarım
alanına oranıdır. Karşılaştırma için aynı hücrelerin il alanı ağırlıklı ortalaması da
yazılır. Eksik gün doldurulmaz.

Girdi: ham/et0nc/Ham_NetCDF/agera5_et0_turkiye_grid_YYYY.zip (AgroEngine #230 çıktısı)

Depo içinde çalıştırılmaz: editörün 9 Aralık 2026 paket dizininde (ham/, cikti/) elle çalıştırıldı; ağ kullanmaz,
karolar önceden indirilmiş olmalıdır. Çıktılar `datasets/iklim/worldcover_*` ve `app.iklim_et0 isle` girdisidir.
"""
import csv
import gzip
import pathlib
import re
import sys
import zipfile
from collections import defaultdict

import netCDF4
import numpy as np

K = pathlib.Path(__file__).resolve().parent.parent
CIKTI = K / "cikti" / "1_worldcover_tarim"
LAT0, LON0, NY, NX = 42.1, 25.6, 65, 195

agirlik = defaultdict(list)
iller = {}
with (CIKTI / "agera5_hucre_tarim_agirliklari.csv").open(encoding="utf-8") as f:
    for r in csv.DictReader(f):
        iy = round((LAT0 - float(r["hucre_enlem"])) / 0.1)
        ix = round((float(r["hucre_boylam"]) - LON0) / 0.1)
        iller[int(r["plaka"])] = r["il"]
        if 0 <= iy < NY and 0 <= ix < NX:
            agirlik[int(r["plaka"])].append((iy, ix, float(r["tarim_alani_km2"]), float(r["il_hucre_alani_km2"])))
plakalar = sorted(iller)
idx = {p: (np.array([a[0] for a in agirlik[p]]), np.array([a[1] for a in agirlik[p]]),
           np.array([a[2] for a in agirlik[p]]), np.array([a[3] for a in agirlik[p]])) for p in plakalar}

aylik = defaultdict(lambda: [0.0, 0, 0.0, 0])
yol = CIKTI / "et0_il_tarim_agirlikli_gunluk_2015_2025.csv.gz"
with gzip.open(yol, "wt", newline="", encoding="utf-8") as o:
    w = csv.writer(o)
    w.writerow(["tarih", "plaka", "il", "et0_tarim_agirlikli_mm_gun", "gecerli_tarim_payi", "et0_il_alan_agirlikli_mm_gun"])
    for yil in range(2015, 2026):
        z = zipfile.ZipFile(K / "ham" / "et0nc" / "Ham_NetCDF" / f"agera5_et0_turkiye_grid_{yil}.zip")
        adlar = sorted(n for n in z.namelist() if n.endswith(".nc"))
        for ad in adlar:
            tarih = re.search(r"_AgERA5_(\d{8})_", ad).group(1)
            with netCDF4.Dataset("bellek", memory=z.read(ad)) as d:
                lat = d.variables["lat"][:]
                assert abs(lat[0] - LAT0) < 1e-6 and len(lat) == NY
                v = np.ma.filled(d.variables["ReferenceET_PenmanMonteith_FAO56"][0].astype("f8"), np.nan)
            gun = f"{tarih[:4]}-{tarih[4:6]}-{tarih[6:]}"
            for p in plakalar:
                iy, ix, wt, wa = idx[p]
                x = v[iy, ix]
                ok = ~np.isnan(x)
                tt, ta = wt[ok].sum(), wa[ok].sum()
                e_t = float((x[ok] * wt[ok]).sum() / tt) if tt > 0 else None
                e_a = float((x[ok] * wa[ok]).sum() / ta) if ta > 0 else None
                pay = tt / wt.sum() if wt.sum() > 0 else None
                w.writerow([gun, p, iller[p], "" if e_t is None else round(e_t, 3),
                            "" if pay is None else round(pay, 4), "" if e_a is None else round(e_a, 3)])
                a = aylik[(p, gun[:4], gun[5:7])]
                if e_t is not None:
                    a[0] += e_t; a[1] += 1
                if e_a is not None:
                    a[2] += e_a; a[3] += 1
        print("yil", yil, len(adlar), "gun", flush=True)

with (CIKTI / "et0_il_tarim_agirlikli_aylik_2015_2025.csv").open("w", newline="", encoding="utf-8") as o:
    w = csv.writer(o)
    w.writerow(["plaka", "il", "yil", "ay", "gun_sayisi", "et0_tarim_agirlikli_toplam_mm", "et0_il_alan_agirlikli_toplam_mm"])
    for (p, y, m), a in sorted(aylik.items()):
        w.writerow([p, iller[p], y, m, a[1], round(a[0], 1) if a[1] else "", round(a[2], 1) if a[3] else ""])
print("BITTI")
