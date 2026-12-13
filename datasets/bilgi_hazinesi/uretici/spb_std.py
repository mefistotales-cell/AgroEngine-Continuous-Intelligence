"""SPB hücre kayıtlarını (spb_hucre.py çıktısı) tablo bazlı eşleme yapılandırmasına (spb_esleme.py) göre standart hazine sayfalarına aktarır.
Kullanım: python3 -I spb_std.py <hucre.json> <spb_esleme.py> <cikti.json> <rapor.json>
Kurallar: değer belgedeki yazımdan TR sayı biçimiyle okunur, hesaplanmaz; projeksiyon tabloları ve yapı uyarılı tablolar aktarılmaz
(yapılandırmada 'gorsel' notuyla açıkça onaylanmadıkça); 'doğrulanamadı' hücreler aktarılmaz; her satırın notu tablo/satır/sütun/yazım içerir.
Çıktı: [{sayfa, il, alanlar, belge, tablo, pdf_sayfa, dogrulama}]; rapor: tablo başına işlenen/aktarılan/dışlanan sayıları ve nedenleri."""
import sys, json, re, collections, runpy
hucre, cfgp, out, rap = sys.argv[1:5]
R = json.load(open(hucre, encoding="utf-8"))
C = runpy.run_path(cfgp)
CFG, IL = C["CFG"], C.get("ILLER", set())
YIL = re.compile(r"\b((?:19|20)\d{2})\b")
by = collections.defaultdict(list)
for r in R:
    by[(r["belge"], r["tablo"])].append(r)
OUT, RAP = [], {}

def fmt(t, ctx):
    return t.format(**ctx) if isinstance(t, str) else t

for key, rs in by.items():
    b, t = key
    rp = RAP.setdefault(f"{b}|{t}", dict(belge=b, tablo=t, baslik=rs[0]["tablo_basligi"], islenen=len(rs), aktarilan=0, disarida=collections.Counter(), sayfa=None))
    c = CFG.get(key)
    if rs[0]["projeksiyon"]:
        rp["disarida"]["projeksiyon/tahmin tablosu (kural: girilmez)"] += len(rs); continue
    if c is None:
        rp["disarida"]["standart sayfa eşlemesi yok (yalnız hücre sayfasında)"] += len(rs); continue
    if c.get("atla"):
        rp["disarida"][c["atla"]] += len(rs); continue
    if [u for u in rs[0]["yapi_uyarilari"] if not u.startswith("Docling sütun/satır yapısı bozuk")] and not c.get("gorsel"):
        rp["disarida"]["yapı uyarısı: " + "; ".join(rs[0]["yapi_uyarilari"])] += len(rs); continue
    if c.get("yan_yana"):  # yan yana parçalar: listedeki sütunlardaki hücre, sağındaki parçanın satır etiketidir (yıl)
        ks = c["yan_yana"] if isinstance(c["yan_yana"], (list, tuple)) else [c["yan_yana"]]
        etk = {(k, r["sayfa"], r["satir"]): r["belgedeki_yazim"] for r in rs for k in ks if r["sutun"] == k}
        yeni = []
        for r in rs:
            if r["sutun"] in ks:
                rp["disarida"]["yan yana tablonun sonraki parçasının satır etiketi (yıl) hücresi"] += 1
                continue
            sol = [k for k in ks if k < r["sutun"]]
            if sol:
                key = (max(sol), r["sayfa"], r["satir"])
                if key not in etk or not etk[key].strip():
                    rp["disarida"]["yan yana sonraki parçada etiket yok (boş satır)"] += 1
                    continue
                r = dict(r, satir_etiketi=etk[key], yil=etk[key])
            yeni.append(r)
        rs = yeni
    if c.get("sutun_adi"):
        rs = [dict(r, sutun_basligi=c["sutun_adi"].get(r["sutun"], r["sutun_basligi"])) for r in rs]
    if c.get("satir_adi"):  # Docling'in kaybettiği satır grup adı: {(pdf sayfa, satır no): etiket}, yalnız sayfa metniyle doğrulanmış olanlar
        rs = [dict(r, satir_etiketi=c["satir_adi"].get((r["sayfa"], r["satir"]), r["satir_etiketi"])) for r in rs]
    rp["sayfa"] = c["s"]
    rp["sayfalar"] = collections.Counter()
    for r in rs:
        if r["dogrulama"] == "küme_doğrulandı" and not c.get("gorsel"):
            rp["disarida"]["satır hizası doğrulanmadı (yalnız sayı kümesi uyuştu; görsel kontrol yok)"] += 1; continue
        if r["dogrulama"] == "doğrulanamadı":
            rp["disarida"]["iki okuma uyuşmadı (doğrulanamadı)"] += 1; continue
        if r["sayi"] is None:
            rp["disarida"]["sayı okunamadı: " + "; ".join(r["uyarilar"])] += 1; continue
        R_, C_ = r["satir_etiketi"], r["sutun_basligi"]
        for a, bb in c.get("bas", {}).items():
            C_ = C_.replace(a, bb); R_ = R_.replace(a, bb)
        yil = c.get("yil") or r["yil"]
        if not yil:
            m = YIL.search(R_) or YIL.search(C_)
            yil = m.group(1) if m else None
        yil = int(re.match(r"\d{4}", yil).group(0)) if isinstance(yil, str) else yil
        # eksen etiketi (yıl olmayan)
        D = C_ if (r["yil"] and r["yil"] == r["satir_etiketi"]) or (YIL.fullmatch(R_.split(" / ")[0] or "") and not YIL.fullmatch(C_ or "")) else R_
        cp, rpp = (C_ or "").split(" / "), (R_ or "").split(" / ")
        ctx = dict(R=R_, C=C_, D=D, T=r["tablo_basligi"], Y=yil, C0=cp[0], C1=cp[-1], R0=rpp[0], R1=rpp[-1])
        f = {k: fmt(v, ctx) for k, v in c.get("f", {}).items()}
        if c.get("urun_orta"):  # 'Akış / Ürün / Ölçü' biçimli satır etiketinde ortadaki parça üründür
            f["Ürün"] = rpp[1]
        vf, il, atla, sh = c.get("v"), c.get("il", "Türkiye"), None, c["s"]
        kural_alani = set()
        for eksen, rx, ov in c.get("kural", []):
            hedef = {"R": R_, "C": C_, "D": D}[eksen]
            if re.search(rx, hedef or ""):
                if "_atla" in ov:
                    atla = ov["_atla"]; break
                for k2, v2 in ov.items():
                    if k2 == "_v": vf = v2
                    elif k2 == "_s": sh = v2
                    elif k2 == "_il": il = fmt(v2, ctx)
                    else: f[k2] = fmt(v2, ctx); kural_alani.add(k2)
                if not c.get("cok_kural"):
                    break
        if atla:
            rp["disarida"][atla] += 1; continue
        if sh != c["s"]:  # kural kaydı başka sayfaya yönlendirdi: ana sayfanın sabit alanları o sayfada yok, yalnız kuralın koyduğu alanlar kalır
            f = {k: v for k, v in f.items() if k in kural_alani}
        if c.get("dunya"):
            ulke = R_ if c["dunya"] == "R" else C_
            if not re.fullmatch(r"(?i)türkiye\*?|turkiye", (ulke or "").strip()):
                rp["disarida"]["dünya tablosu: Türkiye dışı ülke/bölge (hücre sayfasında)"] += 1; continue
        if il == "R":
            il = R_
        if c.get("il_kontrol") and il not in IL and il != "Türkiye":
            rp["disarida"][f"il adı eşleşmedi: {il}"] += 1; continue
        if not yil and c.get("yil_gerekli", True):
            rp["disarida"]["yıl belirlenemedi"] += 1; continue
        if vf is None:
            rp["disarida"]["değer alanı belirlenemedi"] += 1; continue
        f[vf] = r["sayi"]
        f["Yıl"] = yil
        notlar = [f"{t} '{r['tablo_basligi']}' (PDF s.{r['sayfa']}); satır: '{r['satir_etiketi']}'; sütun: '{r['sutun_basligi']}'; belgedeki yazım: '{r['belgedeki_yazim']}'."]
        notlar.append(f"Belge içi kaynak satırı: {r['belge_ici_kaynak']}." if r["belge_ici_kaynak"] else "Tabloda kaynak satırı yok: değer belgenin kendisine dayanır (birincil veri kaynağı belirtilmemiş).")
        if r["uyarilar"]:
            notlar.append("Okuma notu: " + "; ".join(r["uyarilar"]) + ".")
        if c.get("not_"):
            notlar.append(fmt(c["not_"], ctx))
        if c.get("gorsel"):
            notlar.append("Görsel inceleme: " + c["gorsel"])
        dg = {"satır_doğrulandı": "Docling tablo ızgarası ve pdftotext satırı birebir uyuştu (iki bağımsız okuma)",
              "küme_doğrulandı": "Docling ve pdftotext sayıları tablo düzeyinde uyuştu; satır hizası ayrıca kontrol edildi (görsel/düzen notuna bakınız)" if c.get("gorsel") else
              "Docling ve pdftotext sayıları tablo düzeyinde uyuştu (satır düzeyi doğrulanmadı)",
              "pdftotext_yapı_doğrulandı": "Değerler pdftotext satırlarından (Docling ızgarası sütun kaydırmıştı); sayı kümesi Docling ile birebir aynı, sütun adları Docling başlığından",
              "görsel_doğrulandı": "Sayfa görüntüsüyle kontrol edildi (elle okuma ya da üçüncü okuma ile Docling farkı görüntüden çözüldü)",
              "iki_okuma_uyumlu": "pdfplumber ızgara okuması ve Docling aynı değeri verdi",
              "pdftotext_belirteci_uyumlu": "pdfplumber ızgara okuması; Docling okuyamadı, değer aynı sayfanın pdftotext metninde var"}[r["dogrulama"]]
        if r.get("gorsel"):
            notlar.append("Görsel okuma: " + r["gorsel"])
        OUT.append(dict(sayfa=sh, il=il, alanlar=f, belge=b, tablo=t, pdf_sayfa=r["sayfa"], dogrulama=dg, not_=" ".join(notlar),
                        hucre=[b, t, r["sayfa"], r["satir"], r["sutun"]]))
        rp["aktarilan"] += 1
        rp["sayfalar"][sh] += 1
json.dump(OUT, open(out, "w", encoding="utf-8"), ensure_ascii=False)
for v in RAP.values():
    v["disarida"] = dict(v["disarida"]); v["sayfalar"] = dict(v.get("sayfalar") or {}); v["disarida_toplam"] = sum(v["disarida"].values())
    assert v["aktarilan"] + v["disarida_toplam"] == v["islenen"], v
json.dump(RAP, open(rap, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
oz = collections.Counter()
for v in RAP.values():
    oz[(v["belge"], "işlenen")] += v["islenen"]; oz[(v["belge"], "aktarılan")] += v["aktarilan"]; oz[(v["belge"], "dışarıda")] += v["disarida_toplam"]
for k in sorted(oz): print(k, oz[k])
print("sayfa dağılımı", collections.Counter(o["sayfa"] for o in OUT))
