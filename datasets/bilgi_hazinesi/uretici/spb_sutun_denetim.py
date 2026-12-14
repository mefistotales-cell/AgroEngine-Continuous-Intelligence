"""SPB hücrelerinde sütun eşleşmesi denetimi: Docling hücresinin (satır etiketi, sütun başlığı, değer) üçlüsünü
aynı sayfanın pdfplumber çizgili ızgara okumasıyla karşılaştırır. Boş hücreli tablolarda pdftotext satır doğrulaması
yalnız sayı sırasını tutar; değerin hangi sütuna düştüğünü bu denetim gösterir.

Kullanım: python3 -I spb_sutun_denetim.py <hucre.json> <belge> <pdf> [<rapor.json>]
hucre.json yerinde güncellenir: her denetlenen hücreye 'sutun_denetimi' alanı eklenir:
  'uyumlu'      : Docling sütunu pdfplumber sütununa (satırında tek geçen değerlerin çoğunluk konumuyla) eşlendi ve
                  pdfplumber bu satırda aynı değeri o sütunda okudu
  'uyumsuz'     : değer aynı satırda başka sütunda (kayma) ya da Docling sütun başlığı pdfplumber'da başka sütunun
                  başlığı (başlık kayması); dogrulama 'doğrulanamadı' yapılır
  'denetlenemedi': sayfada çizgili tablo yok ya da satır/başlık eşleşmedi (dogrulama değişmez; not düşülür)
"""
import sys, json, re, collections, unicodedata
import pdfplumber

hp, belge, pdf = sys.argv[1:4]
rap_p = sys.argv[4] if len(sys.argv) > 4 else None
H = json.load(open(hp, encoding="utf-8"))


def nrm(s):
    s = unicodedata.normalize("NFC", (s or "").replace("\n", " "))
    return re.sub(r"[^0-9a-zçğıöşü%$]", "", s.lower().replace("i̇", "i"))


def sayi(s):
    return re.sub(r"\s", "", s or "")


tablolar = collections.defaultdict(list)
for i, r in enumerate(H):
    if r["belge"] == belge and r.get("docling_sira") is not None:
        tablolar[(r["tablo"], r["sayfa"], r["docling_sira"])].append(i)

RAP = {}
with pdfplumber.open(pdf) as P:
    for (tab, sf, dsira), idx in tablolar.items():
        page = P.pages[sf - 1]
        try:
            pts = page.extract_tables()
        except Exception:
            pts = []
        dv = {sayi(H[i]["belgedeki_yazim"]) for i in idx}
        best, bo = None, 0
        for t in pts:
            tv = {sayi(c) for row in t for c in row if c}
            o = len(dv & tv) / max(1, len(dv))
            if o > bo:
                best, bo = t, o
        say = collections.Counter()
        if not best or bo < 0.6:
            for i in idx:
                H[i]["sutun_denetimi"] = "denetlenemedi"
            RAP[f"{tab}|{sf}|{dsira}"] = dict(sonuc="çizgili tablo bulunamadı", ortusme=round(bo, 2), hucre=len(idx))
            continue
        # başlık satırları: ilk veri satırından (bir yıl ya da etiket + sayı) önceki satırlar; her sütuna soldaki en yakın başlık adı
        ilk = next((k for k, row in enumerate(best) if sum(1 for c in row[1:] if c and re.fullmatch(r"[-\d.,\s*%]+", c.strip())) >= 1
                    and not all(re.fullmatch(r"(19|20)\d\d", (c or "").strip()) for c in row[1:] if c)), len(best))
        ad = [[] for _ in best[0]]
        for row in best[:ilk]:
            son = None
            for k, c in enumerate(row):
                if c is not None and c.strip():
                    son = c
                if son is not None and k < len(ad):
                    ad[k].append(son)
        basad = [" / ".join(dict.fromkeys(a)) for a in ad]
        govde = best[ilk:]
        # 1) Docling satırı -> pdfplumber satırı: etiket eşleşmesi, yoksa en çok ortak değer
        dsat = collections.defaultdict(list)
        for i in idx:
            dsat[int(H[i]["satir"])].append(i)
        eslesen = {}
        for ds, ii in dsat.items():
            vals = collections.Counter(sayi(H[i]["belgedeki_yazim"]) for i in ii)
            etk = next((H[i]["satir_etiketi"].split(" / ")[-1] for i in ii if H[i]["satir_etiketi"]), "")
            enb, eo = None, 0
            for k, rw in enumerate(govde):
                rc = collections.Counter(sayi(c) for c in rw if c)
                o = sum((vals & rc).values()) + (0.5 if etk and nrm(next((c for c in rw if c and c.strip()), "")) == nrm(etk) else 0)
                if o > eo:
                    enb, eo = k, o
            if enb is not None and eo >= max(1, 0.5 * sum(vals.values())):
                eslesen[ds] = govde[enb]
        # 2) Docling sütunu -> pdfplumber sütunu: satırında tek geçen değerlerin çoğunluk konumu
        oy = collections.defaultdict(collections.Counter)
        for i in idx:
            rw = eslesen.get(int(H[i]["satir"]))
            if rw is None:
                continue
            v = sayi(H[i]["belgedeki_yazim"])
            yer = [k for k, c in enumerate(rw) if c and sayi(c) == v]
            if len(yer) == 1:
                oy[int(H[i]["sutun"])][yer[0]] += 1
        harita = {}
        for j, c in oy.items():
            k, n = c.most_common(1)[0]
            if n >= 1 and n / sum(c.values()) >= 0.6:
                harita[j] = k
        # 3) başlık denetimi (sütun düzeyi): Docling başlığındaki yıl ya da kategori pdfplumber'da başka sütunun başlığıysa şüpheli
        def son(x):
            return nrm(x.split(" / ")[-1])
        pson = [son(x) for x in basad]
        # birleşik başlık hücresi veri sütunundan bir iki sütun kayık durabilir: sütunun adı en yakın dolu başlık
        ham = [son(c or "") for c in (best[ilk - 1] if ilk else [])]
        def yakin(k):
            dolu = [kk for kk, x in enumerate(ham) if x]
            if not dolu:
                return set()
            m = min(abs(kk - k) for kk in dolu)
            return {ham[kk] for kk in dolu if abs(kk - k) == m}
        suphe = {}
        for j, k in harita.items():
            dh = next((H[i]["sutun_basligi"] for i in idx if int(H[i]["sutun"]) == j), "")
            d = son(dh)
            if not d or k >= len(pson) or not pson[k]:
                continue
            if d == pson[k] or d in nrm(basad[k]) or pson[k] in nrm(dh):
                continue
            baska = [kk for kk, x in enumerate(pson) if kk != k and x and x == d]
            if baska and d not in yakin(k):
                suphe[j] = f"Docling başlığı '{dh}' pdfplumber'da {baska[0] + 1}. sütunun başlığı; değerler ise '{basad[k]}' sütununda"
        ters = set(harita.values())
        for i in idx:
            r = H[i]
            j = int(r["sutun"])
            rw = eslesen.get(int(r["satir"]))
            v = sayi(r["belgedeki_yazim"])
            if rw is None:
                r["sutun_denetimi"] = "denetlenemedi"; say["satır eşleşmedi"] += 1; continue
            if j not in harita:
                r["sutun_denetimi"] = "denetlenemedi"; say["sütun eşleşmedi"] += 1; continue
            k = harita[j]
            pv = sayi(rw[k]) if k < len(rw) and rw[k] else ""
            if j in suphe:
                r["sutun_denetimi"] = "uyumsuz"; say["uyumsuz (başlık)"] += 1
                r["uyarilar"] = r["uyarilar"] + [suphe[j]]; r["dogrulama"] = "doğrulanamadı"
            elif pv == v:
                r["sutun_denetimi"] = "uyumlu"; say["uyumlu"] += 1
            elif any(sayi(c) == v and kk != k and kk in ters for kk, c in enumerate(rw) if c):
                r["sutun_denetimi"] = "uyumsuz"; say["uyumsuz (kayma)"] += 1
                r["uyarilar"] = r["uyarilar"] + [f"pdfplumber bu sütunun ({basad[k] if k < len(basad) else k}) bu satırında '{rw[k]}' okudu; Docling değeri '{r['belgedeki_yazim']}' aynı satırın başka sütununda"]
                r["dogrulama"] = "doğrulanamadı"
            else:
                r["sutun_denetimi"] = "denetlenemedi"; say["değer eşlenen sütunda yok"] += 1
        RAP[f"{tab}|{sf}|{dsira}"] = dict(ortusme=round(bo, 2), hucre=len(idx), **say)

json.dump(H, open(hp, "w", encoding="utf-8"), ensure_ascii=False)
top = collections.Counter()
for v in RAP.values():
    for k, n in v.items():
        if isinstance(n, int) and k not in ("hucre", "ortusme"):
            top[k] += n
    if "sonuc" in v:
        top["tablo: çizgili tablo yok"] += 1
print(dict(top))
if rap_p:
    json.dump(RAP, open(rap_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
