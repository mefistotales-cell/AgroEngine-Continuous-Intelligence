#!/usr/bin/env python3
"""Bağımsız doğrulama: AgroEngine'in bulgularını sistemin hiçbir kodunu kullanmadan yeniden hesaplar.

Yalnız standart Python ister; `app` modüllerini çağırmaz, ağa çıkmaz, bir şey yazmaz. Okuduğu dosyalar depodadır:
  datasets/official/medas_il.csv.gz        TÜİK il üretimi ve alanı (biruni.tuik.gov.tr/medas)
  datasets/iklim/chirps_il_aylik.csv.gz    CHIRPS v3 il yağışı (chc.ucsb.edu/data/chirps3)
  config/sebep_sonuc.json               hangi TÜİK satırı hangi üründür

Sorulan soru: ilkbaharı (nisan-haziran) yağışlı geçen yılda ilin verimi kendi eğiliminin üstünde mi? Her ilde verim ve yağıştan
yıllık eğilim çıkarılır, kalanların korelasyonu alınır, iller ortalanır. Yılların yağışı 2000 kez karıştırılır; p, rastgele sıralamanın
en az bu kadar güçlü ilişki verme oranıdır. İlişki neden değildir.

Kullanım (depo kökünden): python3 scripts/bagimsiz_dogrula.py
"""
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path
from random import Random
from statistics import correlation, linear_regression, mean
from math import exp, log

KOK = Path(__file__).resolve().parents[1]
URUNLER, AYLAR, ILK, DENEME = ("arpa", "buğday", "çavdar"), (4, 5, 6), 2004, 2000


def oku(yol):
    with gzip.open(KOK / yol, "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def verimler():
    """{ürün: {il plakası: {yıl: ln(ton / alan)}}}; ülke üretiminin binde beşinden azını veren il alınmaz."""
    ad = {c: u[0] for u in json.loads((KOK / "config/sebep_sonuc.json").read_text(encoding="utf-8"))["urunler"] if u[0] in URUNLER for c in u[2]}
    ham = defaultdict(float)
    for r in oku("datasets/official/medas_il.csv.gz"):
        if r["product_name"] in ad and r["value"] and int(r["year"]) >= ILK:
            ham[ad[r["product_name"]], r["province_code"], int(r["year"]), r["metric"]] += float(r["value"])
    uretim, seri = defaultdict(float), defaultdict(lambda: defaultdict(dict))
    for (u, il, y, m), ton in list(ham.items()):
        alan = (ham.get((u, il, y, "harvested_area")) or ham.get((u, il, y, "sown_area"))) if m == "crop_production" and ton > 0 else None
        if alan:
            seri[u][il][y] = log(ton / alan)
            uretim[u, il] += ton
    return {u: {il: s for il, s in iller.items() if uretim[u, il] >= PAY * sum(v for (a, _), v in uretim.items() if a == u)} for u, iller in seri.items()}


def yagis():
    ay = {(r["plaka"], int(r["yil"]), int(r["ay"])): float(r["yagis_mm_tarim"]) for r in oku("datasets/iklim/chirps_il_aylik.csv.gz") if r["yagis_mm_tarim"]}
    return lambda il, y: sum(ay[il, y, a] for a in AYLAR) if all((il, y, a) in ay for a in AYLAR) else None


def egilimsiz(yillar, v):
    m, c = linear_regression(yillar, v)
    return [b - c - m * a for a, b in zip(yillar, v)]


def sina(seri, yag, tohum=7):
    son = max(y for s in seri.values() for y in s)
    yillar = list(range(ILK, son + 1))
    iller = []
    for il, s in seri.items():
        ys = [y for y in yillar if y in s and yag(il, y) is not None]
        if len(ys) >= len(yillar) - EKSIK:
            iller.append((ys, egilimsiz(ys, [s[y] for y in ys]), egilimsiz(ys, [yag(il, y) for y in ys])))
    r = mean(correlation(v, x) for _, v, x in iller)
    rng, buyuk = Random(tohum), 0
    for _ in range(DENEME):
        d = dict(zip(yillar, rng.sample(yillar, len(yillar))))
        t = []
        for ys, v, x in iller:
            es = dict(zip(ys, x))
            t.append(correlation(v, [es.get(d[y], 0.0) for y in ys]))
        buyuk += abs(mean(t)) >= abs(r)
    egim = sum(a * b for _, v, x in iller for a, b in zip(v, x)) / sum(b * b for _, _, x in iller for b in x)
    return {"il": len(iller), "yillar": (ILK, son), "r": r, "p": (buyuk + 1) / (DENEME + 1), "100 mm fazla yağışta verim farkı %": 100 * (exp(100 * egim) - 1),
            "aynı yönde il %": 100 * mean(correlation(v, x) * r > 0 for _, v, x in iller)}


PAY, EKSIK = 0.005, 4

if __name__ == "__main__":
    yag = yagis()
    for urun, seri in sorted(verimler().items()):
        s = sina(seri, yag)
        print(f"{urun}: {s['il']} il, {s['yillar'][0]}-{s['yillar'][1]}, r={s['r']:.2f}, p={s['p']:.4f}, "
              f"+100 mm için verim farkı %{s['100 mm fazla yağışta verim farkı %']:.1f}, aynı yönde il %{s['aynı yönde il %']:.0f}")
