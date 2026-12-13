"""Su Ürünleri SPB Ek Tablo 20 (PDF s.110) ve 21 (s.111): yan yana iki il yarısı; pdfplumber çizgili ızgara okuması,
Docling ile hücre hücre karşılaştırma. Çıktı: spb_hucre ELLE json biçimi {"tablolar": {tablo: [[il, başlık, yazım, doğrulama, sayfa], ...]}}."""
import sys, json, re, pdfplumber
pdf, dj, out = sys.argv[1:4]
dock = {}
for r in json.load(open(dj, encoding="utf-8")):
    if r["belge"] == "suurun2" and r["tablo"] in ("Docling tablo 84", "Docling tablo 85"):
        dock.setdefault(r["tablo"], []).append(r)
res, rap = {}, {}
with pdfplumber.open(pdf) as p:
    for tab, sf in (("Docling tablo 84", 110), ("Docling tablo 85", 111)):
        page = p.pages[sf - 1]
        tok = set(re.findall(r"[\d.,]+", page.extract_text() or ""))
        t = page.extract_tables()[0]
        bas = t[0]
        dv = {}  # Docling: (sol/sağ yarı, satır) -> değerler
        for r in dock[tab]:
            dv.setdefault((r["satir"], r["sutun"]), r["belgedeki_yazim"])
        sat, c = [], {}
        for i, row in enumerate(t[1:], start=1):
            yarilar = ((0, (1, 2, 3)), (5, (6, 7, 8))) if len(bas) == 9 else ((0, (1, 2, 3)), (4, (5, 6, 7)))
            if row[0] == "TOPLAM" and len(bas) == 8:  # s.111 birleşik TOPLAM satırı: görüntüde İçsu | Deniz | Toplam olarak yayılmış
                for h, v in zip(("İçsu", "Deniz", "Toplam"), [x for x in row[1:] if x]):
                    c["görsel_doğrulandı"] = c.get("görsel_doğrulandı", 0) + 1
                    sat.append(["TOPLAM", h, v.strip(), "görsel_doğrulandı", sf])
                continue
            for yari, (ic, vc) in enumerate(yarilar):
                il = (row[ic] or "").strip()
                for k in vc:
                    v = (row[k] or "").strip()
                    if not v:
                        continue
                    if not il:  # birleşik TOPLAM satırı ayrı ele alınır
                        continue
                    d = dv.get((i, k - 1 if len(bas) == 9 and k > 4 else k))
                    dg = "iki_okuma_uyumlu" if d == v else ("pdftotext_belirteci_uyumlu" if v in tok else "doğrulanamadı")
                    c[dg] = c.get(dg, 0) + 1
                    sat.append([il, bas[k].replace("\n", " ").strip(), v, dg, sf])
        res[tab] = sat
        rap[tab] = dict(c, satir=len(t) - 1, bas=bas, son=t[-2:])
# Ek Tablo 3-10 (Docling 66-73): yan yana 'İhracat yapan ülkeler | 2020-2023 | İthalat yapan ülkeler | 2020-2023'
GT = [("Docling tablo %d" % (66 + i), sf, j) for i, (sf, j) in enumerate([(101, 0), (101, 1), (101, 2), (102, 0), (102, 1), (102, 2), (103, 0), (103, 1)])]
for r in json.load(open(dj, encoding="utf-8")):
    if r["belge"] == "suurun2" and r["tablo"] in [g[0] for g in GT]:
        dock.setdefault(r["tablo"], []).append(r)
with pdfplumber.open(pdf) as p:
    for tab, sf, j in GT:
        page = p.pages[sf - 1]
        tok = set(re.findall(r"[\d.,]+", page.extract_text() or ""))
        t = page.extract_tables()[j]
        yil = t[1]
        dv = {(r["satir_etiketi"], r["sutun"]): r["belgedeki_yazim"] for r in dock[tab]}
        sat, c = [], {}
        for row in t[2:]:
            for akis, ic, vc in (("İhracat", 0, (1, 2, 3, 4)), ("İthalat", 5, (6, 7, 8, 9))):
                ulke = (row[ic] or "").replace("\n", " ").strip()
                for k in vc:
                    v = (row[k] or "").strip()
                    if not v or not ulke:
                        continue
                    d = dv.get(((row[0] or "").replace("\n", " ").strip(), k))
                    v2 = re.sub(r"\s+[^\d\s.,]+$", "", v)  # pdfplumber komşu sütundaki ülke adının ilk harfini hücreye katabiliyor
                    if v2 != v and d == v2:
                        v = v2
                    dg = "iki_okuma_uyumlu" if d == v else ("pdftotext_belirteci_uyumlu" if v in tok else "doğrulanamadı")
                    c[dg] = c.get(dg, 0) + 1
                    sat.append([ulke, f"{akis} / {yil[k]}", v, dg, sf])
        res[tab] = sat
        rap[tab] = dict(c, satir=len(t) - 2)
# Ek Tablo 11-14 (Docling 74[+75], 76, 77, 78): 'Tür | 2014..2023' çizgili tablolar; Ek T14'te DENİZ/İÇSU grup satırları
ET = [("Docling tablo 74", [(103, 2), (104, 0)]), ("Docling tablo 76", [(105, 0)]), ("Docling tablo 77", [(105, 1)]), ("Docling tablo 78", [(106, 0)])]
for r in json.load(open(dj, encoding="utf-8")):
    if r["belge"] == "suurun2" and r["tablo"] in [g[0] for g in ET]:
        dock.setdefault(r["tablo"], []).append(r)
with pdfplumber.open(pdf) as p:
    for tab, parcalar in ET:
        dv = {}
        for r in dock[tab]:
            dv.setdefault((r["satir_etiketi"], r["sutun_basligi"]), set()).add(r["belgedeki_yazim"])
        sat, c = [], {}
        for sf, j in parcalar:
            page = p.pages[sf - 1]
            tok = set(re.findall(r"[\d.,]+", page.extract_text() or ""))
            t = page.extract_tables()[j]
            yil, grup = t[0], None
            for row in t[1:]:
                ad = (row[0] or "").replace("\n", " ").strip()
                if ad and not any((x or "").strip() for x in row[1:]):
                    grup = ad  # DENİZ / İÇSU grup başlığı
                    continue
                for k in range(1, len(row)):
                    v = (row[k] or "").strip()
                    if not v or v == "-":  # '-' belgede değer yok demektir (Docling hücre katmanı da '-' hücrelerini almıyor)
                        continue
                    d = dv.get((ad, yil[k]), set())
                    dg = "iki_okuma_uyumlu" if v in d and len(d) == 1 else ("pdftotext_belirteci_uyumlu" if v in tok else "doğrulanamadı")
                    c[dg] = c.get(dg, 0) + 1
                    sat.append([f"{grup} / {ad}" if grup and ad != "TOPLAM" else ad, yil[k], v, dg, sf])
        res[tab] = sat
        rap[tab] = dict(c, satir=len(sat))
json.dump({"tablolar": res}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(json.dumps(rap, ensure_ascii=False, indent=1))
