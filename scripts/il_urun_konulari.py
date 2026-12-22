"""Veriden konu: TÜİK il-ürün serilerinde (2004-2025) sebebi sorulacak değişimi bulur, en önemli 988 konuyu yazar.

Ölçü üç yıllık ortalamalardır: 2013-2015 ile 2023-2025. Verim = üretim / hasat alanı (sebzede ekilen alan, meyvede meyve veren
ağaç). Sinyal yalnız "burada sorulacak bir şey var" der; nedeni göstermez. Yılda bir, TÜİK yeni yılı yayımlayınca elle çalıştırılır.

    python scripts/il_urun_konulari.py --hazine <data dalının archive/hazine dizini>
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import mean

KOK = Path(__file__).resolve().parents[1]
CIKTI = KOK / "datasets" / "soru_talimati" / "il_urun_konulari.csv"
KONU_SAYISI, KONU_BASI_SINYAL = 988, 2
ESKI, YENI = range(2013, 2016), range(2023, 2026)
OLCU = ("crop_production", "harvested_area", "sown_area", "bearing_trees", "orchard_area")


def sinyaller(seri, ulke):
    """seri/ulke: {yil: (üretim, payda, alan)}. [(sinyal, eski, yeni, büyüklük)]; büyüklük 0-1."""
    def ort(s, yillar, f):
        v = [f(s[y]) for y in yillar if y in s and s[y][1]]
        return mean(v) if len(v) == len(yillar) else None
    verim, alan = (lambda x: x[0] * 1000 / x[1]), (lambda x: x[2])
    e, y, uy = ort(seri, ESKI, verim), ort(seri, YENI, verim), ort(ulke, YENI, verim)
    ae, ay = ort(seri, ESKI, alan), ort(seri, YENI, alan)
    out = []
    if e and y:
        d = y / e - 1
        if d <= -0.10:
            out.append(("verim_dususu", e, y, min(1, -d * 2)))
        elif abs(d) <= 0.05:
            out.append(("verim_duraklama", e, y, 0.6))
        elif d >= 0.40:
            out.append(("basari", e, y, min(1, d)))
        v = [verim(seri[k]) for k in range(2013, 2026) if k in seri and seri[k][1]]
        fark = [abs(b / a - 1) for a, b in zip(v, v[1:]) if a]
        if len(fark) >= 10 and mean(fark) >= 0.25:
            out.append(("dalgalanma", min(v), max(v), min(1, mean(fark) * 2)))
    if y and uy and y <= 0.7 * uy:
        out.append(("verim_acigi", uy, y, 1 - y / uy))
    if ae and ay is not None and ay <= 0.6 * ae:
        out.append(("alan_kaybi", ae, ay, 1 - ay / ae))
    elif ae and ay and ay >= 2 * ae:
        out.append(("yayilma", ae, ay, min(1, ay / ae / 4)))
    return out


def konular(satirlar, urunler):
    """satirlar: (ürün adı, il, yıl, ölçü, değer). Önem = ilin ülke üretimindeki payı × sinyalin büyüklüğü."""
    cesit = {c: u[0] for u in urunler for c in u[2]}
    ham = defaultdict(lambda: defaultdict(float))
    for ad, il, yil, olcu, deger in satirlar:
        if ad in cesit and olcu in OLCU and deger not in (None, ""):
            ham[cesit[ad], il, int(yil)][olcu] += float(deger)
    seri, ulke = defaultdict(dict), defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0.0]))
    for (u, il, yil), d in ham.items():
        payda = d.get("bearing_trees") or d.get("harvested_area") or d.get("sown_area") or 0
        alan = d.get("orchard_area") or d.get("sown_area") or 0
        seri[u, il][yil] = (d.get("crop_production", 0), payda, alan)
        for i, x in enumerate(seri[u, il][yil]):
            ulke[u][yil][i] += x
    aday = []
    for (u, il), s in seri.items():
        pay = max(mean(s.get(y, (0, 0, 0))[0] / ulke[u][y][0] if ulke[u][y][0] else 0 for y in d) for d in (ESKI, YENI))
        if pay < 0.003:
            continue
        for sinyal, e, y, b in sorted(sinyaller(s, ulke[u]), key=lambda x: -x[3])[:KONU_BASI_SINYAL]:
            aday.append((pay ** 0.5 * b, u, il, sinyal, round(e, 1), round(y, 1), round(pay * 100, 2)))
    return [a[1:] for a in sorted(aday, key=lambda a: (-a[0], a[1:4]))[:KONU_SAYISI]], len(aday)


def main(argv=None):
    import duckdb
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--hazine", required=True)
    a = p.parse_args(argv)
    urunler = json.loads((KOK / "config" / "sebep_sonuc.json").read_text(encoding="utf-8"))["urunler"]
    satirlar = duckdb.sql(f"SELECT product_name, province, year, metric, value FROM '{a.hazine}/tuik/regional_statistics.parquet'").fetchall()
    k, aday = konular(satirlar, urunler)
    with open(CIKTI, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["urun", "il", "sinyal", "eski", "yeni", "ulke_payi_yuzde"])
        w.writerows(k)
    print(json.dumps({"aday": aday, "konu": len(k)}))


if __name__ == "__main__":
    main()
