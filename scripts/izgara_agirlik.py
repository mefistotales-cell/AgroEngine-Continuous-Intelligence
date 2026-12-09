"""WorldCover 2021 ara ızgarasından (0,002°) il × hücre ağırlıkları (elle, depo dışında çalışır).

Girdi: worldcover_tarim ara çıktısı (npz: tarim, gecerli sayaçları ve il rasterı; 0,002°,
batı 24,0, kuzey 45,0). Hedef ızgara adımı 0,002'nin tam katı olmalı ve kenarları
0,002 ızgarasına oturmalıdır (CHIRPS 0,05°: kenarlar 0,05'in katları).
Çıktı: plaka, hucre_enlem, hucre_boylam (hücre merkezi), il_hucre_alani_km2, tarim_alani_km2.
WorldCover 2021 tek yıllık haritadır; geçmiş ve sonraki yıllar için SABİT REFERANS olarak kullanılır.
"""
import argparse
import csv
import gzip

import numpy as np

ADIM, BATI, KUZEY, BLOK = 0.002, 24.0, 45.0, 24


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("npz")
    p.add_argument("cikti")
    p.add_argument("--hucre", type=float, default=0.05)
    p.add_argument("--kenar", type=float, default=0.0, help="hücre kenarlarının 0'dan kayması (CHIRPS 0)")
    a = p.parse_args(argv)
    z = np.load(a.npz)
    tarim, il = z["tarim"], z["il"]
    ny, nx = il.shape
    k = round(a.hucre / ADIM)
    assert abs(k * ADIM - a.hucre) < 1e-9
    enlem = KUZEY - ADIM * (np.arange(ny) + 0.5)
    hucre_km2 = (ADIM * 111.320 * np.cos(np.radians(enlem))) * (ADIM * 110.574)
    tarim_km2 = tarim * (hucre_km2 / (BLOK * BLOK))[:, None]
    ofs_x = round((BATI - a.kenar) / ADIM) % k
    ofs_y = round((a.kenar - KUZEY) / ADIM) % k
    sat = (np.arange(ny) + ofs_y) // k
    sut = (np.arange(nx) + ofs_x) // k
    with gzip.open(a.cikti, "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["plaka", "hucre_enlem", "hucre_boylam", "il_hucre_alani_km2", "tarim_alani_km2"])
        for plaka in range(1, 82):
            r, c = np.nonzero(il == plaka)
            anahtar = sat[r] * 100000 + sut[c]
            ak, ters = np.unique(anahtar, return_inverse=True)
            alan = np.bincount(ters, weights=hucre_km2[r])
            tar = np.bincount(ters, weights=tarim_km2[r, c])
            for kk, aa, tt in zip(ak, alan, tar):
                sy, sx = divmod(int(kk), 100000)
                lat = KUZEY - (sy * k - ofs_y + k / 2) * ADIM
                lon = BATI + (sx * k - ofs_x + k / 2) * ADIM
                w.writerow([plaka, f"{lat:.3f}", f"{lon:.3f}", round(aa, 4), round(tt, 4)])


if __name__ == "__main__":
    main()
