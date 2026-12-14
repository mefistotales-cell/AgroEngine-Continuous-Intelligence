"""TOPRAKSU belirsiz satırlarını kelime konumuyla sütunlara eşler (pdftotext -bbox).
Kullanım: python3 -I topraksu_konum.py <pdf> <gubre.json> <cikti.json>"""
import sys, json, re, subprocess, html
pdf, gj, out = sys.argv[1:4]
G = json.load(open(gj))
WRE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
sonuc = []
for a in G["atlanan"]:
    s = a["sayfa"]
    x = subprocess.run(["pdftotext", "-bbox", "-f", str(s), "-l", str(s), pdf, "-"], capture_output=True, text=True).stdout
    ws = [(float(p), float(q), float(r), float(t), html.unescape(w)) for p, q, r, t, w in WRE.findall(x)]
    # sınıf başlıkları: aralık biçimli kelimeler (ör. 0.0-10.0, 10.1-20.0, 30+, 9+) — başlık satırı tablo başındaki en üst eşleşen satır
    kl = [w for w in ws if re.match(r"^\d+(\.\d+)?-\d+(\.\d+)?$|^\d+\+$|^-\d+(\.\d+)?$", w[4])]
    # '0.0 -10.0' gibi ayrık yazımları birleştir
    bas = sorted(kl, key=lambda w: (round(w[1]), w[0]))
    y0 = bas[0][1] if bas else None
    bas = [w for w in bas if abs(w[1] - y0) < 3]
    # bitki adı + tarım şekli ile satırı bul
    bitki, sekil = [c.strip() for c in a["satir"].split("|")][:2]
    ilk = bitki.split()[0]
    aday = [w for w in ws if w[4].startswith(ilk.rstrip("."))]
    sat = None
    for w in aday:
        ayni = [v for v in ws if abs((v[1] + v[3]) / 2 - (w[1] + w[3]) / 2) < 2.5]
        if any(v[4] == sekil for v in ayni):
            sat = sorted(ayni, key=lambda v: v[0]); break
    if not sat:
        sonuc.append(dict(a, durum="satır bulunamadı")); continue
    sek_x = next(v[2] for v in sat if v[4] == sekil)
    hucre = [v for v in sat if v[0] > sek_x]
    merk = [((w[0] + w[2]) / 2, w[4]) for w in bas]
    es = []
    for v in hucre:
        c = (v[0] + v[2]) / 2
        j = min(range(len(merk)), key=lambda k: abs(merk[k][0] - c))
        es.append(dict(deger=v[4], sinif=merk[j][1], uzaklik=round(abs(merk[j][0] - c), 1)))
    sonuc.append(dict(a, siniflar=[m[1] for m in merk], eslesme=es))
json.dump(sonuc, open(out, "w"), ensure_ascii=False, indent=1)
for r in sonuc:
    print(r["cizelge"], r["satir"][:30], "->", [(e["sinif"], e["deger"], e["uzaklik"]) for e in r.get("eslesme", [])], r.get("siniflar"), r.get("durum", ""))
