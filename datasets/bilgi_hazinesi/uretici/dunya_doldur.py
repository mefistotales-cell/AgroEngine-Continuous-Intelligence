"""Dünya bilgi hazinesi şablonunu (248 ülke) yalnız kaynaklı verilerle doldurur.
Kurallar Türkiye hazinesiyle aynı: değer uydurulmaz/dönüştürülmez; boş = bilinmiyor; 2026 dışı her değer
'DİKKAT: X değeri, 2026 değil.' notu taşır; FAO'da I (modelle doldurulmuş) ve E (tahmin) miktarlar girilmez.
Kullanım: python3 dunya_doldur.py SABLON.xlsx FAO_KLASORU CIKTI.xlsx
"""
import sys, csv, io, zipfile, collections, json, os
import openpyxl, pycountry
from openpyxl.styles import Font
from openpyxl.cell import WriteOnlyCell

src, fao, out = sys.argv[1:4]
tpl = openpyxl.load_workbook(src, read_only=True)
H = {ws.title: [c for c in next(ws.iter_rows(max_row=1, values_only=True))] for ws in tpl.worksheets}
KILAVUZ = [list(r) for r in tpl["Kılavuz"].iter_rows(values_only=True)]
seed = [(r[0], r[1]) for r in tpl["Üretim verim"].iter_rows(min_row=2, values_only=True) if r[0]]
AD = dict(seed)
ROWS = collections.defaultdict(list)
UNM = collections.Counter()
YS = [str(y) for y in range(2015, 2025)]


def add(sheet, iso, **kv):
    if iso not in AD:
        UNM[(sheet, iso)] += 1
        return
    hdr = H[sheet]
    row = [None] * len(hdr)
    row[0] = iso
    row[1] = AD[iso]
    for k, v in kv.items():
        k = k.replace("_", " ")
        if k not in hdr:
            raise KeyError((sheet, k))
        row[hdr.index(k)] = v
    ROWS[sheet].append(row)


def iso_of(m49):
    c = pycountry.countries.get(numeric=m49.strip("'"))
    return c.alpha_3 if c else None


def oku(zipad, ad):
    with zipfile.ZipFile(os.path.join(fao, zipad)) as zf:
        with zf.open(ad) as fh:
            yield from csv.DictReader(io.TextIOWrapper(fh, encoding="latin-1"))


LIS = "CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)"
ERS = "2026-12-12 (editör yüklemesi, toplu CSV)"
DOG = "Toplu CSV'den birebir okundu"
GV = {"A": "Uluslararası resmî istatistik: resmî rakam (FAO bayrağı A)",
      "X": "Uluslararası resmî istatistik: uluslararası kuruluştan alınmış rakam (FAO bayrağı X)"}
DK = {y: f"DİKKAT: {y} değeri, 2026 değil." for y in YS}
SAY = collections.Counter()
ATLA = collections.Counter()


def src_kv(url, sf):
    return dict(Kaynak_URL=url, Belge_sayfası=sf, Erişim_tarihi=ERS, Kaynak_lisansı=LIS, Doğrulama_durumu=DOG)


# 1) QCL: üretim, alan, verim, hayvan sayısı (yalnız A/X)
URL_QCL = "https://www.fao.org/faostat/en/#data/QCL"
for x in oku("qcl.zip", "Production_Crops_Livestock_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso:
        continue
    el, unit = x["Element"], x["Unit"]
    ur = f"{x['Item']} [FAO, CPC {x['Item Code (CPC)'].strip(chr(39))}]"
    for y in YS:
        v = x.get("Y" + y)
        if v in (None, ""):
            continue
        f = x.get("Y" + y + "F")
        if f not in GV:
            ATLA[("QCL", f)] += 1
            continue
        v = float(v)
        v = int(v) if v.is_integer() else v
        kv = dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Güvenilirlik=GV[f], Not=DK[y], **src_kv(URL_QCL, "QCL, " + el))
        if el == "Production":
            add("Üretim verim", iso, Ürün=ur, Üretim=v, Üretim_birimi=unit, **kv)
        elif el == "Area harvested":
            add("Üretim verim", iso, Ürün=ur, Alan=v, Alan_birimi=unit, **kv)
        elif el == "Yield":
            add("Üretim verim", iso, Ürün=ur, Verim=v, Verim_birimi=unit, **kv)
        elif el.startswith("Yield"):
            add("Üretim verim", iso, Ürün=ur + f" — {el}", Verim=v, Verim_birimi=unit, **kv)
        else:
            add("Üretim verim", iso, Ürün=ur + f" — {el}", Üretim=v, Üretim_birimi=unit, **kv)
        SAY["QCL"] += 1

# 2) PP: üretici fiyatları (LCU ve USD; SLC LCU ile aynı seri olduğundan alınmadı; endeks ayrı)
URL_PP = "https://www.fao.org/faostat/en/#data/PP"
for x in oku("pp.zip", "Prices_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso:
        continue
    el = x["Element"]
    if "SLC" in el:
        continue
    ay = x["Months"]
    ur = f"{x['Item']} [FAO, CPC {x['Item Code (CPC)'].strip(chr(39))}]"
    for y in YS:
        v = x.get("Y" + y)
        if v in (None, ""):
            continue
        f = x.get("Y" + y + "F")
        v = float(v)
        v = int(v) if v.is_integer() else v
        if el.startswith("Producer Price Index"):
            if f in ("I",):
                ATLA[("PP endeks", f)] += 1
                continue
            add("Fiyat endeksi", iso, İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Endeks=f"Üretici fiyat endeksi: {x['Item']}", Baz_yıl="2014-2016 = 100",
                Ay=None if ay == "Annual value" else ay, Değer=v, Seri_kodu=f"FAO PP {x['Item Code']}",
                Güvenilirlik="Uluslararası resmî istatistik: FAO hesaplaması (bayrak E; endeks, tahmin/projeksiyon değil)" if f == "E" else GV.get(f, f"FAO bayrağı {f}"),
                Not=DK[y], **src_kv(URL_PP, "PP, " + el))
            SAY["PP endeks"] += 1
            continue
        if f not in GV:
            ATLA[("PP", f)] += 1
            continue
        pb = "USD" if "USD" in el else "Yerel para birimi (LCU)"
        add("Ürün fiyat", iso, İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Ürün=ur, Pazar="Üretici fiyatı (FAO)" + ("" if ay == "Annual value" else f", {ay}"),
            Fiyat=v, Para_birimi=pb, Birim=f"{pb}/ton", Güvenilirlik=GV[f], Not=DK[y], **src_kv(URL_PP, "PP, " + el))
        SAY["PP"] += 1

# 3) TCL: ülke toplam ithalat/ihracat (partner = Dünya); miktar ve değer aynı satırda
URL_TCL = "https://www.fao.org/faostat/en/#data/TCL"
TC = {}
for x in oku("tcl.zip", "Trade_CropsLivestock_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso:
        continue
    el = x["Element"]
    ak = "İthalat" if el.startswith("Import") else ("İhracat" if el.startswith("Export") else None)
    if ak is None:
        ATLA[("TCL öğe", el)] += 1
        continue
    deger = "value" in el
    ur = f"{x['Item']} [FAO, CPC {x['Item Code (CPC)'].strip(chr(39))}]"
    for y in YS:
        v = x.get("Y" + y)
        if v in (None, ""):
            continue
        f = x.get("Y" + y + "F")
        if f not in GV:
            ATLA[("TCL", f)] += 1
            continue
        v = float(v)
        v = int(v) if v.is_integer() else v
        d = TC.setdefault((iso, ur, y, ak), {})
        if deger:
            d["Değer"] = v; d["Para_birimi"] = "USD (bin)" if x["Unit"] in ("1000 USD", "1000 US$") else x["Unit"]; d["fd"] = f
        else:
            d["Miktar"] = v; d["Birim"] = x["Unit"]; d["fm"] = f
for (iso, ur, y, ak), d in TC.items():
    fl = {d.get("fm"), d.get("fd")} - {None}
    gv = GV[fl.pop()] if len(fl) == 1 else "Uluslararası resmî istatistik: miktar bayrağı " + str(d.get("fm")) + ", değer bayrağı " + str(d.get("fd"))
    add("Ticaret", iso, İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Ürün=ur, HS_kodu=None, Partner_ülke="Dünya", Akış=ak,
        Miktar=d.get("Miktar"), Birim=d.get("Birim"), Değer=d.get("Değer"), Para_birimi=d.get("Para_birimi"), Güvenilirlik=gv, Not=DK[y],
        **src_kv(URL_TCL, "TCL, " + ak + " quantity/value"))
    SAY["TCL satır"] += 1
del TC

# 4) RFN: gübre (besin maddesi) — tarımsal kullanım Girdi kullanım'a, üretim/ticaret Üretim verim/Ticaret'e (A/X)
URL_RFN = "https://www.fao.org/faostat/en/#data/RFN"
for x in oku("rfn.zip", "Inputs_FertilizersNutrient_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso:
        continue
    el = x["Element"]
    for y in YS:
        v = x.get("Y" + y)
        if v in (None, ""):
            continue
        f = x.get("Y" + y + "F")
        if f not in GV:
            ATLA[("RFN", f)] += 1
            continue
        v = float(v)
        v = int(v) if v.is_integer() else v
        kv = dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Güvenilirlik=GV[f], Not=DK[y], **src_kv(URL_RFN, "RFN, " + el))
        if el == "Agricultural Use":
            add("Girdi kullanım", iso, Ürün="Tarım (toplam)", Girdi=f"Gübre: {x['Item']}", Miktar=v, Birim=x["Unit"], **kv)
        elif el == "Production":
            add("Üretim verim", iso, Ürün=f"Gübre üretimi: {x['Item']} [FAO RFN]", Üretim=v, Üretim_birimi=x["Unit"], **kv)
        elif el in ("Import quantity", "Export quantity"):
            add("Ticaret", iso, Ürün=f"Gübre: {x['Item']} [FAO RFN]", Partner_ülke="Dünya", Akış="İthalat" if el.startswith("Import") else "İhracat",
                Miktar=v, Birim=x["Unit"], **kv)
        else:
            ATLA[("RFN öğe", el)] += 1
            continue
        SAY["RFN"] += 1


# 5) QV: brüt üretim değeri (yalnız A; cari bin US$)
URL_QV = "https://www.fao.org/faostat/en/#data/QV"
for x in oku("qv.zip", "Value_of_Production_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso or x["Element"] != "Gross Production Value (current thousand US$)":
        continue
    ur = f"{x['Item']} [FAO, CPC {x['Item Code (CPC)'].strip(chr(39))}] — brüt üretim değeri"
    for y in YS:
        v = x.get("Y" + y)
        if v in (None, ""):
            continue
        f = x.get("Y" + y + "F")
        if f not in GV:
            ATLA[("QV", f)] += 1
            continue
        v = float(v); v = int(v) if v.is_integer() else v
        add("Üretim verim", iso, İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Ürün=ur, Üretim=v, Üretim_birimi="bin US$ (cari)", Güvenilirlik=GV[f], Not=DK[y],
            **src_kv(URL_QV, "QV, Gross Production Value (current thousand US$)"))
        SAY["QV"] += 1

# 6) FS: gıda güvenliği göstergeleri (ek sayfa; X resmî/uluslararası, E = FAO hesaplanmış oran/gösterge)
H["Gıda güvenliği (ek)"] = ["ISO3", "Ülke veya bölge", "İlçe veya alt bölge", "Yıl", "Gösterge", "Değer", "Birim", "Kaynak URL", "Belge sayfası", "Erişim tarihi", "Kaynak lisansı", "Güvenilirlik", "Doğrulama durumu", "Not"]
URL_FS = "https://www.fao.org/faostat/en/#data/FS"
YS3 = {f"{a}{a + 2}": f"{a}-{a + 2}" for a in range(2013, 2023)}
for x in oku("fs.zip", "Food_Security_Data_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso:
        continue
    for yk, yl in [(y, y) for y in YS] + list(YS3.items()):
        v = x.get("Y" + yk)
        if v in (None, ""):
            continue
        f = x.get("Y" + yk + "F")
        if f not in ("X", "E", "A"):
            ATLA[("FS", f)] += 1
            continue
        try:
            v = float(v); v = int(v) if v.is_integer() else v
        except ValueError:
            pass
        gv = "Uluslararası resmî istatistik: FAO hesaplaması (bayrak E; oran/gösterge, tahmin/projeksiyon değil)" if f == "E" else GV[f]
        add("Gıda güvenliği (ek)", iso, İlçe_veya_alt_bölge="Ülke geneli", Yıl=yl, Gösterge=x["Item"], Değer=v, Birim=x["Unit"], Güvenilirlik=gv,
            Not=f"DİKKAT: {yl} değeri, 2026 değil." + (" Üç yıllık ortalama." if "-" in yl else ""), **src_kv(URL_FS, "FS, " + x["Element"]))
        SAY["FS"] += 1

# 7) ASTI: tarımsal araştırmacılar (Bilimsel bulgu)
URL_AS = "https://www.fao.org/faostat/en/#data/ASTI"
for x in oku("asti.zip", "ASTI_Researchers_E_All_Data.csv"):
    iso = iso_of(x["Area Code (M49)"])
    if not iso or x["Degree"] != "Total" or x["Sex"] != "Total" or not x["Institution"].startswith("Government, Higher"):
        continue
    for y in YS:
        v = x.get("Y" + y)
        if v in (None, ""):
            continue
        f = x.get("Y" + y + "F")
        if f not in GV:
            ATLA[("ASTI", f)] += 1
            continue
        fte = x["Indicator"].endswith("(FTE)")
        add("Bilimsel bulgu", iso, İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Ürün_veya_tür="Tarım (Ar-Ge insan kaynağı)", Yöntem="ASTI anketi (FAO/IFPRI)", Örneklem="Kamu, yükseköğretim ve kâr amacı gütmeyen kurumlar",
            Sonuç=f"{x['Indicator']}: {float(v):g}", Birim="FTE" if fte else "FTE / 100.000 tarım çalışanı", Sayfa_tablo="ASTI Researchers", Güvenilirlik=GV[f], Not=DK[y],
            **src_kv(URL_AS, "ASTI Researchers"))
        SAY["ASTI"] += 1

_n0 = sum(len(v) for v in ROWS.values())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dunya_belge.py"), encoding="utf-8").read())
SAY["belge satırı"] = sum(len(v) for v in ROWS.values()) - _n0

# --- yaz ---
SINIR = 1_048_000
wb = openpyxl.Workbook(write_only=True)
bold = Font(bold=True)


def hdr(ws, vals):
    ws.append([WriteOnlyCell(ws, value=v) for v in vals] if False else [_b(ws, v) for v in vals])


def _b(ws, v):
    c = WriteOnlyCell(ws, value=v)
    c.font = bold
    return c


ozet = []
for ad in H:
    if ad == "Kılavuz":
        ws = wb.create_sheet(ad)
        for r in KILAVUZ:
            ws.append(r)
        ws.append([])
        ws.append(["AgroEngine notu", "2026-12-12: FAOSTAT toplu CSV'lerinden (QCL, PP, TCL, RFN, QV, FS, ASTI) 2015-2024 değerleri ve belge tabloları (Özüdoğru 2021, Ken vd. 2026, Yolcu vd. 2008) girildi. Bayrak I ve E miktarlar girilmedi; "
                   "endekslerde FAO hesaplaması (E) girildi. Bölge/toplam satırları ve artık var olmayan ülkeler (ör. Sudan (former), China toplamı) alınmadı."])
        continue
    rows = ROWS.get(ad, [])
    have = {r[0] for r in rows}
    n = len(rows)
    for iso, ulke in (seed if not ad.endswith("(ek)") else []):
        if iso not in have:
            rows.append([iso, ulke] + [None] * (len(H[ad]) - 2))
    rows.sort(key=lambda r: (r[0], str(r[4] or ""), str(r[3] or "")))
    parca = [rows[i:i + SINIR] for i in range(0, len(rows), SINIR)] or [[]]
    for i, p in enumerate(parca):
        ws = wb.create_sheet(ad if i == 0 else f"{ad} ({i + 1})"[:31])
        hdr(ws, H[ad])
        for r in p:
            ws.append(r)
    ozet.append((ad, n, len(have)))
ac = wb.create_sheet("AgroEngine açıklama")
hdr(ac, ["Sayfa", "Kaynaklı satır", "Verisi olan ülke", "Açıklama"])
for t, n, k in ozet:
    ac.append([t, n, k, "Dolduruldu (FAOSTAT)." if n else "Henüz kaynaklı veri girilmedi."])
wb.save(out)
for t, n, k in ozet:
    if n:
        print(f"{t:24s} {n:8d} {k:4d}")
print("sayım", dict(SAY))
print("atlanan", ATLA.most_common(15))
print("eşleşmeyen ISO", UNM.most_common(10))
