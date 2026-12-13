"""SPB tablolarını hücre düzeyine açar (Docling ızgarası) ve her satırı pdftotext ile bağımsız doğrular.
Kullanım: python3 -I spb_hucre.py <spb_tablo.json> <docling_dizini> <cikti.json> belge=pdftotext_txt ...
Her sayısal hücre için: belge, tablo (no/başlık; Docling-yalnız tablolar için 'Docling tablo N' + başlık), sayfa, satır etiketi,
sütun başlık yolu, belgedeki yazım (değiştirilmez), sayı (TR biçimi okunarak), yıl adayı, birim adayı, doğrulama durumu, uyarılar.
Doğrulama: Docling satırındaki sayı dizisi, aynı sayfadaki pdftotext satırlarından birinin (veya ardışık iki/üç satırın birleşiminin)
sayı dizisinde ardışık alt dizi olarak geçiyorsa 'satır_doğrulandı'; yalnız tablo düzeyinde kümede varsa 'küme_doğrulandı'; yoksa 'doğrulanamadı'.
Başlık uyarıları: dengesiz parantez, boş başlık, birleşik hücre tekrarı -> başlık görsel inceleme gerektirir."""
import sys, json, re, collections
NUM = re.compile(r"(?<![\w.,])[-–]?\d+(?:[.,]\d+)*(?:%)?(?![\w])")
YIL = re.compile(r"^(?:19|20)\d{2}(?:\s*[*]+)?$|^(?:19|20)\d{2}\s*[/-]\s*(?:19|20)?\d{2}$")
PAR = re.compile(r"\(([^()]{1,40})\)")
spb, dd, out = sys.argv[1], sys.argv[2], sys.argv[3]
ELLE = {}
if sys.argv[4].startswith("--elle="):
    import runpy
    ELLE = runpy.run_path(sys.argv[4][7:]).get("ELLE", {})
    sys.argv.pop(4)
TXT = dict(a.split("=", 1) for a in sys.argv[4:])
T = json.load(open(spb, encoding="utf-8"))

def nums(s):
    return [m.group(0).replace("–", "-").rstrip("%") for m in NUM.finditer(s or "")]

KURUM_SATIRI = r"\s*\(?\s*(?:TÜİK|BSGM|SGK|TRGM|UAB|FAO|TOBB|TOB|ITC|EUROSTAT|SUBİS|USK)\b[\w&,.\- ]{0,40}?\)?\s*"
def tr_sayi(s):
    s = s.strip().replace("–", "-").replace("%", "").replace(" ", "").rstrip("*")
    if re.fullmatch(r"-?\d+(?:[.,]\d+)*-\d+(?:[.,]\d+)*", s):
        return None, "aralık değeri (tek sayı değil; aktarılmadı)"
    if not re.fullmatch(r"-?\d+(?:[.,]\d+)*", s):
        return None, None
    if "," in s and "." in s:
        return float(s.replace(".", "").replace(",", ".")), None
    if "," in s:
        p = s.split(",")
        return (float(s.replace(",", ".")), None) if len(p) == 2 else (None, "çok virgüllü")
    if "." in s:
        p = s.split(".")
        if all(len(x) == 3 for x in p[1:]):
            return float(s.replace(".", "")), ("binlik nokta varsayıldı" if len(p) == 2 else None)
        return (float(s), "noktalı ondalık (TR dışı biçim)") if len(p) == 2 else (None, "belirsiz nokta")
    return float(s), None

def dedupe(xs):
    o = []
    for x in xs:
        x = re.sub(r"\s+", " ", (x or "").strip())
        if x and (not o or o[-1] != x):
            o.append(x)
    return o

R, OZ = [], collections.Counter()
SAYFA = {}
KULLANILAN = {}
for b, txtp in TXT.items():
    sayfalar = open(txtp, encoding="utf-8").read().split("\f")
    SAYFA[b] = sayfalar
    satir_sayilari = {i + 1: [nums(l) for l in sf.splitlines() if nums(l)] for i, sf in enumerate(sayfalar)}
    D = json.load(open(f"{dd}/{b}.json", encoding="utf-8"))
    D = D["tablolar"] if isinstance(D, dict) else D
    spbt = [t for t in T if t["belge"] == b]
    sf2t = collections.defaultdict(list)
    for t in spbt:
        for s in sorted({s for s, _ in t["satirlar"]}):
            sf2t[s].append(t)
    onceki = None  # (docling sözlüğü, başlık satırları ızgarası, tablo adı, başlık)
    for d in D:
        g = d["hucreler"]
        if not g:
            continue
        nr, nc = len(g), max(len(r) for r in g)
        g = [r + [""] * (nc - len(r)) for r in g]
        devam = None
        _dn = set(n for r in g for c in r for n in nums(c))
        _ov = {t["tablo"]: len(_dn & set(n for _, l in t["satirlar"] for n in nums(l))) / max(1, len(_dn)) for t in sf2t.get(d["sayfa"], [])}
        _baska = onceki and any(o >= 0.5 and o > _ov.get(onceki[2], 0) for tb, o in _ov.items() if tb != onceki[2])
        if (not _baska and not (d.get("baslik") or "").strip() and onceki and onceki[0]["sayfa"] in (d["sayfa"] - 1, d["sayfa"])
                and len(onceki[1][0]) == nc and (onceki[0].get("baslik") or "").strip()
                and (not sf2t.get(d["sayfa"]) or any(t["tablo"] == onceki[2] for t in sf2t.get(d["sayfa"], [])))):
            devam = onceki  # sayfa bölünmesi: başlıksız devam tablosu, önceki tablonun başlık satırlarını alır
            g = onceki[1] + g
            nr = len(g)
            d = dict(d, baslik_satirlari=list(range(len(onceki[1]))), baslik=onceki[0]["baslik"], devam_sira=onceki[0]["sira"])
        isnum = [[bool(re.fullmatch(r"[-–]?\d+(?:[.,]\d+)*%?\**|%\s?\d+(?:,\d+)?\**", (c or "").strip())) for c in r] for r in g]
        hdr = set(d.get("baslik_satirlari") or [])
        if not hdr:  # başlık bayrağı yoksa: ilk sayısal satıra kadar olanlar
            for i, r in enumerate(isnum):
                if sum(r) >= max(1, nc // 2):
                    break
                hdr.add(i)
        body = [i for i in range(nr) if i not in hdr]
        if not devam and hdr:
            onceki = [d, [g[i] for i in sorted(hdr)], None]
        # içindekiler / şekil listesi: veri değil
        ilk = [(g[i][0] or "").strip() for i in range(nr)]
        if sum(bool(re.match(r"^(Tablo|Şekil|Grafik|Harita|Ek Tablo)\s?\d", x)) for x in ilk) >= max(2, nr // 3) or any("....." in (c or "") for r in g for c in r):
            OZ[(b, "içindekiler_tablosu_atlandı")] += 1
            continue
        # satır başlığı sütunları: gövdede çoğunlukla sayısal olmayan soldaki sütunlar; yıl sütunu da satır başlığıdır
        def yil_sutunu(j):
            h = " ".join((g[i][j] or "") for i in hdr).strip().lower()
            v = [(g[i][j] or "").strip() for i in body if (g[i][j] or "").strip()]
            return bool(v) and (re.match(r"^(yıl|yil|yıllar|yıl/|ay|aylar|dönem|sezon)", h) or not h) and all(YIL.match(x) for x in v)
        rhc = []
        for j in range(nc):
            col = [isnum[i][j] for i in body if (g[i][j] or "").strip()]
            if (col and sum(col) / len(col) < 0.5 or yil_sutunu(j)) and (not rhc or rhc[-1] == j - 1):
                rhc.append(j)
            elif j == 0 and not col:
                rhc.append(j)
            else:
                break
        # hangi SPB tablosu
        adaylar = sf2t.get(d["sayfa"], [])
        dn = set(n for r in g for c in r for n in nums(c))
        en, eo = None, 0
        for t in adaylar:
            if t["tablo"] in KULLANILAN.get((b, d["sayfa"]), set()) and not devam:
                continue  # aynı sayfadaki başka Docling tablosu bu SPB tablosuna zaten eşlendi (ör. kanatlı s.58 Tablo 32 ve 33)
            tn = set(n for _, l in t["satirlar"] for n in nums(l))
            o = len(dn & tn) / max(1, len(dn))
            if o > eo:
                en, eo = t, o
        if en and eo >= 0.5 and not devam:
            KULLANILAN.setdefault((b, d["sayfa"]), set()).add(en["tablo"])
        tablo = en["tablo"] if en and eo >= 0.5 else f"Docling tablo {d.get('devam_sira', d['sira'])}"
        tbas = en["baslik"] if en and eo >= 0.5 else (d.get("baslik") or "")
        if devam:
            tablo, tbas = devam[2] or tablo, devam[3] if len(devam) > 3 else tbas
        elif onceki and onceki[0] is d:
            onceki[2:] = [tablo, tbas]
        kaynak = en.get("kaynak") if en and eo >= 0.5 else None
        if not kaynak and tbas:  # Docling-yalnız tablo: başlıktan sonraki ilk 'Kaynak' satırı (aynı ya da sonraki sayfa)
            metin = "\n".join(sayfalar[d["sayfa"] - 1: d["sayfa"] + 1]).splitlines()
            anah = re.sub(r"\s+", " ", tbas)[:30]
            for q, ln in enumerate(metin):
                if anah and anah in re.sub(r"\s+", " ", ln):
                    for ln2 in metin[q + 1:]:
                        if re.match(r"^\s*(Kaynak|KAYNAK)\b", ln2):
                            kaynak = ln2.strip(); break
                        if re.fullmatch(KURUM_SATIRI, ln2):  # tablo altındaki yalın kurum satırı, ör. '(TÜİK, 2024)', 'TÜİK&BSGM', 'BSGM, SGK'
                            kaynak = "Tablo altı kaynak satırı: " + ln2.strip(); break
                        if re.match(r"^\s*(Ek Tablo|Tablo)\s?\d", ln2):
                            break
                    break
        proj = bool(en and eo >= 0.5 and en.get("projeksiyon")) or bool(re.search(r"(?i)tahmin|projeksiyon|öngörü|ihtiyaç analizi|model seçim", tbas))
        # başlık yolları
        hpath = []
        uy_b = []
        for j in range(nc):
            p = dedupe([g[i][j] for i in sorted(hdr)])
            s = " / ".join(p)
            if s.count("(") != s.count(")"):
                uy_b.append(f"sütun {j}: dengesiz parantez")
            hpath.append(s)
        tum = [n for r in satir_sayilari.get(d["sayfa"], []) for n in r]
        yapi = set()
        bas_hucre = [c for i in hdr for c in g[i]]
        if any(re.fullmatch(r"[-–]?\d{1,3}(?:\.\d{3})+(?:,\d+)?", (c or "").strip()) for c in bas_hucre):
            yapi.add("başlık satırında veri sayısı var (başlık/gövde ayrımı hatalı)")
        bas_kayit = len(R)
        for i in body:
            rn = [(j, g[i][j].strip()) for j in range(nc) if j not in rhc and isnum[i][j]]
            if not rn:
                continue
            seq = [n for _, v in rn for n in nums(v)]
            ls = satir_sayilari.get(d["sayfa"], [])
            ok = False
            for k in range(len(ls)):
                for w in (1, 2, 3):
                    cat = [n for x in ls[k:k + w] for n in x]
                    if any(cat[q:q + len(seq)] == seq for q in range(len(cat) - len(seq) + 1)):
                        ok = True
                        break
                if ok:
                    break
            span = set()
            if not ok:  # birleşik hücre: Docling aynı metni yayıldığı her sütuna yazar; ardışık eşleri tek say
                tek = [rn[0]] + [rn[q] for q in range(1, len(rn)) if not (rn[q][1] == rn[q - 1][1] and rn[q][0] == rn[q - 1][0] + 1)]
                span = {rn[q][0] for q in range(1, len(rn)) if rn[q][1] == rn[q - 1][1] and rn[q][0] == rn[q - 1][0] + 1}
                seq2 = [n for _, v in tek for n in nums(v)]
                for k in range(len(ls)):
                    for w in (1, 2, 3):
                        cat = [n for x in ls[k:k + w] for n in x]
                        if span and any(cat[q:q + len(seq2)] == seq2 for q in range(len(cat) - len(seq2) + 1)):
                            ok = True
                            break
                    if ok:
                        break
                if ok:
                    rn, seq = tek, seq2
                else:
                    span = set()
            kum = collections.Counter(seq) <= collections.Counter(tum)
            dg = "satır_doğrulandı" if ok else ("küme_doğrulandı" if kum else "doğrulanamadı")
            bos_ara = any(not (g[i][j] or "").strip() for j in range(min(j for j, _ in rn), max(j for j, _ in rn) + 1) if j not in rhc)
            rl = " / ".join(dedupe([g[i][j] for j in rhc]))
            if re.fullmatch(r"(?:19|20)\d{2}\s+[-–]?\d[\d.,]*", rl):
                yapi.add("satır etiketinde yıl ile değer birleşmiş (Docling hücre birleşmesi)")
            for j, v in rn:
                sayi, uy = tr_sayi(v)
                if v.rstrip().endswith("*"):
                    uy = (uy + "; " if uy else "") + f"dipnot işareti '{v[len(v.rstrip('*')):]}' (değerin parçası değil; anlamı tablo dipnotunda)"
                hp = hpath[j]
                yil = next((x for x in (rl, hp.split(" / ")[-1] if hp else "", hp.split(" / ")[0] if hp else "") if YIL.match(x or "")), None)
                bir = PAR.findall(hp) or PAR.findall(tbas)
                if span and j in {q - 1 for q in span}:
                    uy = (uy + "; " if uy else "") + "birleşik hücre (birden çok sütuna yayılıyor; bir kez yazıldı)"
                uyar = [x for x in (uy, "satırda boş hücre (sütun kayması görsel kontrol)" if bos_ara else None) if x] + [u for u in uy_b if u.startswith(f"sütun {j}:")]
                R.append(dict(belge=b, tablo=tablo, tablo_basligi=tbas, belge_ici_kaynak=kaynak, projeksiyon=proj, sayfa=d["sayfa"], docling_sira=d["sira"],
                              satir=i, sutun=j, satir_etiketi=rl, sutun_basligi=hp, belgedeki_yazim=v, sayi=sayi, yil=yil, birim_adayi=bir[-1] if bir else None,
                              dogrulama=dg, uyarilar=uyar))
                OZ[(b, dg)] += 1
        kendi = R[bas_kayit:]
        if kendi and any(r["dogrulama"] != "satır_doğrulandı" for r in kendi) and en and eo >= 0.5:
            # pdftotext satır yapısıyla onarım: her veri satırı tam sütun sayısında olmalı, sayı kümesi Docling ile birebir aynı olmalı
            pts = [[x.strip() for x in l.split(" | ")] for s_, l in en["satirlar"] if s_ in (d["sayfa"], d["sayfa"] + 1)]
            veri = [x for x in pts if len(x) == nc and all(re.fullmatch(r"[-–]?\d+(?:[.,]\d+)*%?\**|-", y) for y in x[1:])]
            dsay = collections.Counter(n for i in body for c in g[i] for n in nums(c))
            psay = collections.Counter(n for x in veri for y in x for n in nums(y))
            if veri and dsay == psay:
                del R[bas_kayit:]
                lab = len(rhc) if rhc else 1
                for i, x in enumerate(veri):
                    rl = " / ".join(x[:lab])
                    for j in range(lab, nc):
                        v = x[j]
                        if not re.fullmatch(r"[-–]?\d+(?:[.,]\d+)*%?\**", v):
                            continue
                        sayi, uy = tr_sayi(v)
                        hp = hpath[j]
                        yil = next((z for z in (rl, hp.split(" / ")[-1] if hp else "") if YIL.match(z or "")), None)
                        bir = PAR.findall(hp) or PAR.findall(tbas)
                        R.append(dict(belge=b, tablo=tablo, tablo_basligi=tbas, belge_ici_kaynak=kaynak, projeksiyon=proj, sayfa=d["sayfa"], docling_sira=d["sira"],
                                      satir=i, sutun=j, satir_etiketi=rl, sutun_basligi=hp, belgedeki_yazim=v, sayi=sayi, yil=yil, birim_adayi=bir[-1] if bir else None,
                                      dogrulama="pdftotext_yapı_doğrulandı", uyarilar=[z for z in (uy,) if z]))
                        OZ[(b, "pdftotext_yapı_doğrulandı")] += 1
                for r in kendi:
                    OZ[(b, r["dogrulama"])] -= 1
                yapi.add("Docling sütun/satır yapısı bozuk; değerler pdftotext satırlarından, başlık Docling'den (sayı kümesi iki okumada birebir aynı)")
        for r in R[bas_kayit:]:
            r["yapi_uyarilari"] = sorted(yapi)
# görsel incelemeyle elle okunan tablolar: Docling kayıtlarının yerini alır; değer dizisi pdftotext dizisiyle karşılaştırılır
for (b, tab), e in ELLE.items():
    if b not in TXT:
        continue
    eski = [r for r in R if r["belge"] == b and r["tablo"] == tab]
    if not e.get("ek"):  # ek=True: Docling ham kayıtları korunur, görsel okuma '<tablo> [görsel: ...]' adıyla yanına eklenir
        R = [r for r in R if not (r["belge"] == b and r["tablo"] == tab)]
    tpt = [t for t in T if t["belge"] == b and t["tablo"] == tab]
    if tpt:
        tpt = tpt[0]
        ptseq = [n for _, l in tpt["satirlar"] for n in nums(l)]
    else:  # Docling-yalnız tablo: başlık/kaynak Docling kaydından, karşılaştırma dizisi o sayfanın (ve izleyenin) pdftotext metninden
        assert eski, (b, tab)
        tpt = dict(baslik=eski[0]["tablo_basligi"], kaynak=e.get("kaynak") or eski[0]["belge_ici_kaynak"], projeksiyon=eski[0]["projeksiyon"])
        sfs = SAYFA[b][e["sayfa"] - 1: e["sayfa"] + 1]
        ptseq = [n for sf in sfs for l in sf.splitlines() for n in nums(l)]
    if e.get("json"):  # üçüncü okuma (pdfplumber ızgarası) dosyadan; hücre başına doğrulama kaydı içerir
        e = dict(e, satirlar=json.load(open(e["json"], encoding="utf-8"))["tablolar"][tab])
    elseq = [n for (rl, _, v, *_) in e["satirlar"] for n in nums(v)]
    def _alt(seq):
        it = iter(seq)
        return all(any(n == m for m in it) for n in elseq)  # elle dizi, pdftotext dizisinin sıralı alt dizisi mi
    sirali = _alt(ptseq) or _alt([n for sf in SAYFA[b][e["sayfa"] - 1: e["sayfa"] + 1] for l in sf.splitlines() for n in nums(l)])
    for i, sat in enumerate(e["satirlar"]):
        rl, hp, v = sat[:3]
        dg_h = sat[3] if len(sat) > 3 else ("görsel_doğrulandı" if sirali else "doğrulanamadı")  # hücre başına doğrulama (üçüncü okuma: pdfplumber)
        sf_h = sat[4] if len(sat) > 4 else e["sayfa"]
        sayi, uy = tr_sayi(v)
        if v.rstrip().endswith("*"):
            uy = (uy + "; " if uy else "") + f"dipnot işareti '{v[len(v.rstrip('*')):]}' (değerin parçası değil; anlamı tablo dipnotunda)"
        yil = next((x for x in (rl.split(" / ")[0], hp) if YIL.match(x or "")), None)
        R.append(dict(belge=b, tablo=f"{tab} [görsel: {e['ek']}]" if e.get("ek") else tab, tablo_basligi=tpt["baslik"], belge_ici_kaynak=tpt.get("kaynak"), projeksiyon=bool(tpt.get("projeksiyon")), sayfa=sf_h,
                      docling_sira=None, satir=i, sutun=1, satir_etiketi=rl, sutun_basligi=hp, belgedeki_yazim=v, sayi=sayi, yil=yil, birim_adayi=None,
                      dogrulama=dg_h, uyarilar=[x for x in (uy,) if x], yapi_uyarilari=[], gorsel=e["gorsel"]))
        OZ[(b, dg_h)] += 1
    if not e.get("ek"):
        OZ[(b, "elle tabloya dönüşen Docling hücresi")] += len(eski)
# İngilizce sayı biçimi (virgül binlik, nokta ondalık): tablo düzeyinde belirlenir. Tabloda virgül yalnız üçlü basamak grubu olarak
# geçiyor (en az bir hücre '193,538' biçiminde, başı 0 değil) ve virgüllü ondalık ('12,5') hiç yoksa virgül binlik ayırıcıdır.
_VG = re.compile(r"-?[1-9]\d{0,2}(?:,\d{3})+")
_VD = re.compile(r"-?\d+,\d{1,2}|-?0,\d+")
_tb = collections.defaultdict(list)
for r in R:
    _tb[(r["belge"], r["tablo"])].append(r)
for (b, tab), rs in _tb.items():
    ys = [(r["belgedeki_yazim"] or "").strip().rstrip("*").replace(" ", "") for r in rs]
    if any(_VG.fullmatch(y) for y in ys) and not any(_VD.fullmatch(y) for y in ys):
        n = 0
        for r, y in zip(rs, ys):
            if _VG.fullmatch(y):
                r["sayi"] = float(y.replace(",", "")); n += 1
                r["uyarilar"] = [u for u in r["uyarilar"] if u != "binlik nokta varsayıldı"] + ["İngilizce sayı biçimi: virgül binlik ayırıcı (tablo düzeyinde belirlendi: virgül yalnız üçlü basamak grubu olarak geçiyor)"]
            elif re.fullmatch(r"-?\d+\.\d+", y):
                r["sayi"] = float(y)
                r["uyarilar"] = [u for u in r["uyarilar"] if u not in ("noktalı ondalık (TR dışı biçim)", "binlik nokta varsayıldı")] + ["İngilizce sayı biçimi: nokta ondalık ayırıcı (tablo düzeyinde)"]
        OZ[(b, "İngilizce sayı biçimli tablo: " + tab)] += n
json.dump(R, open(out, "w", encoding="utf-8"), ensure_ascii=False)
for k in sorted(OZ):
    print(k, OZ[k])
print("toplam hücre", len(R))
