"""Bitki Su Tüketimleri (TAGEM-DSİ 2017) Kc tablolarını kelime konumundan bağımsız okur (PDF s.83-205, iki sütunlu sayfa).
Kullanım: python3 -I bsu_kc.py <pdf> <ilk> <son> <cikti.json>
Satır: sıra no + ürün + Kc1 Kc3 Kc4. İstasyon adı dikeyde bloğun ortasında yazılır; satıra değil konuma göre kaydedilir (etiket listesi)."""
import sys, re, json, subprocess, html
pdf, ilk, son, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
WRE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
PRE = re.compile(r'<page width="([\d.]+)"')
NUM = re.compile(r"^\d+(,\d+)?$")
BOL = re.compile(r"^(\d+)\.\s+(.*BÖLGESİ)$")
kayit, etiket, sorun = [], [], []
bolge = None
for s in range(ilk, son + 1):
    x = subprocess.run(["pdftotext", "-bbox", "-f", str(s), "-l", str(s), pdf, "-"], capture_output=True, text=True).stdout
    W = float(PRE.search(x).group(1))
    ws = [(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in WRE.findall(x)]
    for yari in (0, 1):
        hw = [w for w in ws if (w[0] < W / 2) == (yari == 0)]
        hw.sort(key=lambda w: ((w[1] + w[3]) / 2, w[0]))
        satirlar, cur, y0 = [], [], None
        for w in hw:
            yc = (w[1] + w[3]) / 2
            if y0 is None or abs(yc - y0) <= 2.0:
                cur.append(w); y0 = yc if y0 is None else y0
            else:
                satirlar.append(sorted(cur)); cur, y0 = [w], yc
        if cur: satirlar.append(sorted(cur))
        urun_x = None
        for r in satirlar:
            t = " ".join(w[4] for w in r)
            m = BOL.match(t.strip())
            if m:
                bolge = (int(m.group(1)), m.group(2)); continue
            if "İstasyon" in [w[4] for w in r]:
                urun_x = next(w[2] for w in r if w[4] == "İstasyon") + 2; continue
            if "Ürün" in [w[4] for w in r] or "Adı" in [w[4] for w in r]:
                continue
            if urun_x is None: continue
            sira = r[0][4].replace(".", "") if re.match(r"^\d{1,3}(\.\d{3})*$", r[0][4]) and r[0][0] < urun_x - 30 else None
            yc = (r[0][1] + r[0][3]) / 2
            if sira is None:
                lab = [w for w in r if w[0] < urun_x]
                if lab and not any(NUM.match(w[4]) for w in r) and " ".join(w[4] for w in lab) not in ("K katsayıları", "c"):
                    etiket.append(dict(sayfa=s, yari=yari, y=yc, bolge=bolge, ad=" ".join(w[4] for w in lab)))
                continue
            lab = [w for w in r[1:] if w[2] < urun_x + 2]
            if lab:
                etiket.append(dict(sayfa=s, yari=yari, y=yc, bolge=bolge, ad=" ".join(w[4] for w in lab)))
            govde = [w for w in r[1:] if w[2] >= urun_x + 2]
            sayilar = []
            while govde and NUM.match(govde[-1][4]) and len(sayilar) < 3:
                sayilar.insert(0, govde.pop()[4])
            urun = " ".join(w[4] for w in govde)
            if len(sayilar) != 3:
                sorun.append(dict(sayfa=s, satir=" ".join(w[4] for w in r))); continue
            kayit.append(dict(sayfa=s, yari=yari, y=yc, bolge=bolge, sira=int(sira), urun=urun, kc=[float(v.replace(",", ".")) for v in sayilar]))
json.dump(dict(kayit=kayit, etiket=etiket, sorun=sorun), open(out, "w"), ensure_ascii=False)
print("satır", len(kayit), "etiket", len(etiket), "sorun", len(sorun)); [print(p) for p in sorun[:10]]
