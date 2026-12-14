"""Türkiye'de Sulanan Bitkilerin Bitki Su Tüketimleri (TAGEM-DSİ 2017) ayrıştırıcı.
pdftotext -bbox çıktısındaki kelime koordinatlarıyla 36 on günlük sütunu ve TOPLAM sütununu eşler.
Sayfalar döndürülmüş: satır = x koordinatı, sütun = y koordinatı (azalan y = okuma yönü).
Kullanım: python3 -I bsu_ayikla.py <pdf> <ilk> <son> <cikti.json>"""
import html, json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
DPI = 110
from collections import defaultdict

AYLAR = ["OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK"]
SAYI = re.compile(r"^\d{1,3}(?:\.\d{3})*\.?$")
WRE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
PAGE = re.compile(r"<page ")


def sayfalar(pdf, ilk, son):
    out = subprocess.run(["pdftotext", "-f", str(ilk), "-l", str(son), "-bbox", pdf, "-"], capture_output=True, text=True).stdout
    for i, blok in enumerate(PAGE.split(out)[1:]):
        yield ilk + i, [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WRE.findall(blok)]


def satirlar(ws, tol=1.2):
    ws = sorted(ws, key=lambda w: w[0])
    gr, cur, x0 = [], [], None
    for w in ws:
        if x0 is None or abs(w[0] - x0) <= tol:
            cur.append(w)
            x0 = w[0] if x0 is None else x0
        else:
            gr.append(cur)
            cur, x0 = [w], w[0]
    if cur:
        gr.append(cur)
    return [sorted(g, key=lambda w: -(w[1] + w[3]) / 2) for g in gr]


def ayikla(pdf, ilk, son):
    kayit, uyari = [], []
    durum = dict(baslik=None, istasyon=None)
    kirli, devam = [], []
    for pn, ws in sayfalar(pdf, ilk, son):
        adi_x = sorted(w[0] for w in ws if w[4] == "Adı")
        if any(b - a < 60 for a, b in zip(adi_x, adi_x[1:])):
            # aynı satır konumunda iki 'İstasyon Adı' başlığı: altına basılmış görünmeyen ikinci katman var
            kirli.append(dict(sayfa=pn, adi_x=[round(v, 1) for v in adi_x]))
            durum["istasyon"] = None  # sonraki sayfaya yanlış istasyon taşınmasın
            continue
        if not adi_x:
            devam.append(pn)
        rows = satirlar(ws)
        ist_bas = durum["istasyon"]  # önceki sayfadan devreden istasyon
        merk, adaylar = None, []
        for r in rows:
            metin = " ".join(w[4] for w in r)
            if "İstasyon Adı" in metin:
                m = re.search(r"İstasyon Adı\s*:\s*(.*?),\s*İstasyonun İli\s*:\s*(.*?),\s*İstasyon Numarası\s*:\s*(\d+)", metin)
                if m:
                    durum["istasyon"] = dict(ad=m.group(1).strip(), il=m.group(2).strip(), no=m.group(3), satir=metin)
            if "BÖLGESİ" in metin and ("(mm)" in metin or "mm" in metin):
                durum["baslik"] = metin
            romen = [w for w in r if w[4] in ("I", "II", "III")]
            if len(romen) >= 30:
                adaylar.append([(w[1] + w[3]) / 2 for w in romen])
        adaylar = [a for a in adaylar if len(a) == 36]
        if not adaylar:
            continue
        # birden çok başlık satırı varsa (ör. s.240'ta üst üste basılmış iki başlık) sayılara en iyi oturanı seç
        sayilar = [(w[1] + w[3]) / 2 for r in rows for w in r if SAYI.match(w[4].rstrip(".")) and w[4] != "."]
        def uyum(a):
            return sum(min(abs(c - y) for c in a) for y in sayilar if a[-1] - 20 < y < a[0] + 10)
        merk = min(adaylar, key=uyum)
        aralik = abs(merk[0] - merk[1])
        ist = ist_bas
        for r in rows:
            mt = " ".join(w[4] for w in r)
            if "İstasyon Adı" in mt:
                m = re.search(r"İstasyon Adı\s*:\s*(.*?),\s*İstasyonun İli\s*:\s*(.*?),\s*İstasyon Numarası\s*:\s*(\d+)", mt)
                if m:
                    ist = dict(ad=m.group(1).strip(), il=m.group(2).strip(), no=m.group(3), satir=mt)
            ad = []
            degerler = {}
            toplam = None
            sorun = []
            for w in r:
                yc = (w[1] + w[3]) / 2
                t = w[4]
                if not degerler and toplam is None and t != "." and yc > merk[0] + aralik * 0.6:
                    ad.append(t)
                    continue
                if t == "." or t == "":
                    continue
                t2 = t.rstrip(".") if t.endswith(".") and not re.match(r"^\d{1,3}\.\d{3}$", t) else t
                if t2.startswith("."):
                    t2 = t2.lstrip(".")
                if not SAYI.match(t2 + ("" if t2 else "x")):
                    if ad:
                        sorun.append(f"çözülemeyen hücre '{t}'")
                    continue
                v = int(t2.replace(".", ""))
                if yc < merk[35] - aralik * 0.6:  # son on günün ötesi: TOPLAM sütunu
                    toplam = v
                    continue
                j = min(range(36), key=lambda k: abs(merk[k] - yc))
                if abs(merk[j] - yc) > aralik * 0.5:
                    sorun.append(f"'{t}' sütuna eşlenemedi")
                    continue
                if j in degerler:
                    sorun.append(f"{j + 1}. on günde iki değer ({degerler[j]}, {v})")
                degerler[j] = v
            urun = " ".join(ad).strip()
            if not urun or (not degerler and toplam is None) or urun.lower().startswith(("bitkiler", "istasyon")) or ":" in urun:
                continue
            kayit.append(dict(sayfa=pn, baslik=durum["baslik"], istasyon=ist, urun=urun,
                              onlukler={str(k + 1): v for k, v in sorted(degerler.items())}, toplam=toplam, sorun=sorun))
    uyari.append(dict(kirli_sayfa=kirli, basliksiz_sayfa=devam))
    return kayit, uyari


if __name__ == "__main__":
    k, u = ayikla(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
    json.dump(dict(kayit=k, uyari=u), open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False)
    tut = sum(1 for x in k if x["toplam"] is not None and sum(x["onlukler"].values()) == x["toplam"])
    yak = sum(1 for x in k if x["toplam"] is not None and abs(sum(x["onlukler"].values()) - x["toplam"]) <= 3)
    print("satır", len(k), "toplam var", sum(1 for x in k if x["toplam"] is not None), "toplam tam tutan", tut, "±3 mm", yak,
          "sorunlu", sum(1 for x in k if x["sorun"]), "uyarı", len(u))
