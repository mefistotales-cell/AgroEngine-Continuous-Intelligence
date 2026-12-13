"""Dünya gıda dengesi çalışma kitabı: FAOSTAT FBS, SUA (SCL) ve gıda dışı ürün bilançoları (CB), 2015-2024, tüm ülkeler.
Kurallar Türkiye hazinesindeki FBS/SUA/CBNF bloklarıyla aynıdır:
- FBS: seçili öğeler, bayrak E/X/A (gıda bilançosu FAO derlemesidir; E = hesaplanmış denge, tahmin/projeksiyon değil). I girilmez.
- SUA ve CB: seçili öğeler, I dışı bayraklar; SUA'da üretim satırları QCL'de olduğu için tekrarlanmaz.
- İthalat/ihracat miktarları Ticaret sayfasına (partner = Dünya), diğer kalemler Üretim verim sayfasına.
Kullanım: python3 -I dunya_denge.py SABLON.xlsx FAO_KLASORU CIKTI.xlsx
"""
import sys, csv, io, zipfile, collections, os
import openpyxl, pycountry
from openpyxl.styles import Font
from openpyxl.cell import WriteOnlyCell

src, fao, out = sys.argv[1:4]
tpl = openpyxl.load_workbook(src, read_only=True)
H = {ws.title: list(next(ws.iter_rows(max_row=1, values_only=True))) for ws in tpl.worksheets if ws.title in ("Üretim verim", "Ticaret")}
AD = {r[0]: r[1] for r in tpl["Üretim verim"].iter_rows(min_row=2, values_only=True) if r[0]}
YS = [str(y) for y in range(2015, 2025)]
LIS = "CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)"
ERS = "2026-12-12 (editör yüklemesi, toplu CSV)"
DOG = "Toplu CSV'den birebir okundu"
SINIR = 1_048_000
SAY, ATLA, UNM = collections.Counter(), collections.Counter(), collections.Counter()
GB = {"A": "resmî (FAO bayrağı A)", "X": "uluslararası kuruluş verisi (FAO bayrağı X)",
      "E": "FAO hesaplaması (bayrak E; arz-kullanım/gıda dengesi, tahmin/projeksiyon değil)"}

FBSEL = {'Production': 'üretim', 'Domestic supply quantity': 'yurt içi arz', 'Food': 'gıda kullanımı', 'Feed': 'yem kullanımı', 'Seed': 'tohumluk',
         'Losses': 'kayıplar', 'Processing': 'işleme', 'Other uses (non-food)': 'gıda dışı kullanım',
         'Food supply quantity (kg/capita/yr)': 'kişi başı gıda arzı', 'Import dependency ratio': 'ithalat bağımlılık oranı',
         'Exports to supply ratio': 'ihracatın arza oranı', 'Import quantity': 'İthalat', 'Export quantity': 'İhracat'}
SUAEL = {'Import quantity': 'İthalat', 'Export quantity': 'İhracat', 'Food supply quantity (tonnes)': 'gıda arzı', 'Loss': 'kayıp',
         'Feed': 'yem kullanımı', 'Seed': 'tohumluk', 'Processed': 'işlemeye giden', 'Other uses (non-food)': 'gıda dışı kullanım',
         'Production': 'üretim'}
KAY = [  # (kısa, zip, csv, url, öğeler, kabul edilen bayraklar, üretim alınsın mı, etiket)
    ("FBS", "fbs.zip", "FoodBalanceSheets_E_All_Data.csv", "https://www.fao.org/faostat/en/#data/FBS", FBSEL, ("E", "X", "A"), True, "FAO gıda bilançosu, ürün eşdeğeri"),
    ("SUA", "sua.zip", "SUA_Crops_Livestock_E_All_Data.csv", "https://www.fao.org/faostat/en/#data/SCL", SUAEL, None, False, "FAO SUA"),
    ("CB", "cbnf.zip", "CommodityBalances_(non-food)_(2010-)_E_All_Data.csv", "https://www.fao.org/faostat/en/#data/CB", SUAEL, None, True, "FAO gıda dışı bilanço"),
]

wb = openpyxl.Workbook(write_only=True)
bold = Font(bold=True)


class Yazici:
    def __init__(self, ad):
        self.ad, self.hdr, self.n, self.parca, self.ws = ad, H[ad], 0, 0, None

    def _yeni(self):
        self.parca += 1
        self.ws = wb.create_sheet(self.ad if self.parca == 1 else f"{self.ad} ({self.parca})")
        cs = []
        for v in self.hdr:
            c = WriteOnlyCell(self.ws, value=v)
            c.font = bold
            cs.append(c)
        self.ws.append(cs)
        self.k = 0

    def yaz(self, iso, **kv):
        if self.ws is None or self.k >= SINIR:
            self._yeni()
        row = [None] * len(self.hdr)
        row[0], row[1] = iso, AD[iso]
        for k, v in kv.items():
            row[self.hdr.index(k.replace("_", " "))] = v
        self.ws.append(row)
        self.k += 1
        self.n += 1


UV, TC = Yazici("Üretim verim"), Yazici("Ticaret")
_iso = {}


def iso_of(m49):
    if m49 not in _iso:
        c = pycountry.countries.get(numeric=m49.strip("'"))
        _iso[m49] = c.alpha_3 if c else None
    return _iso[m49]


for kisa, zp, ad, url, EL, kabul, uretim, etk in KAY:
    with zipfile.ZipFile(os.path.join(fao, zp)) as zf, zf.open(ad) as fh:
        for x in csv.DictReader(io.TextIOWrapper(fh, encoding="latin-1")):
            el = x["Element"]
            if el not in EL or (el == "Production" and not uretim):
                continue
            iso = iso_of(x["Area Code (M49)"])
            if not iso:
                continue
            kod = (x.get("Item Code (CPC)") or x.get("Item Code (FBS)") or x.get("Item Code") or "").strip("'")
            for y in YS:
                v = x.get("Y" + y)
                if v in (None, ""):
                    continue
                f = x.get("Y" + y + "F")
                if (kabul and f not in kabul) or (not kabul and f == "I"):
                    ATLA[(kisa, f)] += 1
                    continue
                if iso not in AD:
                    UNM[(kisa, iso)] += 1
                    continue
                v = float(v)
                v = int(v) if v.is_integer() else v
                kv = dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=int(y), Kaynak_URL=url, Belge_sayfası=f"{kisa}, {el}", Erişim_tarihi=ERS,
                          Kaynak_lisansı=LIS, Güvenilirlik="Uluslararası resmî istatistik: " + GB.get(f, f"FAO bayrağı {f}"), Doğrulama_durumu=DOG,
                          Not=f"DİKKAT: {y} değeri, 2026 değil." + (" Ürün eşdeğeri; ülke ticaret ve üretim tablolarıyla birebir aynı olmayabilir." if kisa == "FBS" else ""))
                if el in ("Import quantity", "Export quantity"):
                    TC.yaz(iso, Ürün=f"{x['Item']} ({etk}, kod {kod})", HS_kodu="FAO kalemi (GTİP değil)", Partner_ülke="Dünya", Akış=EL[el],
                           Miktar=v, Birim=x["Unit"], **kv)
                else:
                    UV.yaz(iso, Ürün=f"{x['Item']} — {EL[el]} [{etk}, kod {kod}]", Üretim=v, Üretim_birimi=x["Unit"], **kv)
                SAY[kisa] += 1
    print(kisa, SAY[kisa], flush=True)

ac = wb.create_sheet("AgroEngine açıklama")
for r in [["Konu", "Açıklama"],
          ["Kapsam", "FAOSTAT FBS (2010-), SUA/SCL ve gıda dışı ürün bilançoları (CB, 2010-); 2015-2024; şablondaki 248 ülke (Türkiye ayrı Türkiye hazinesinde)."],
          ["Bayrak kuralı", "FBS: E/X/A (E = FAO'nun derlediği denge, tahmin/projeksiyon değil). SUA ve CB: I (modelle doldurulmuş) dışındaki A/X/E. I hiçbir yerde girilmedi."],
          ["Tekrar önleme", "SUA üretim satırları ana Dünya hazinesinde QCL'den girildiği için alınmadı. Besin (kcal/protein/yağ), stok değişimi ve kalıntı kalemleri alınmadı."],
          ["Satır sayıları", "; ".join(f"{k}: {v}" for k, v in SAY.items()) + f"; Üretim verim {UV.n}, Ticaret {TC.n}"],
          ["Atlanan (bayrak)", "; ".join(f"{k[0]} {k[1]}: {v}" for k, v in ATLA.most_common())],
          ["Şablonda olmayan ülke", "; ".join(f"{k[0]} {k[1]}: {v}" for k, v in UNM.most_common())]]:
    ac.append(r)
wb.save(out)
print("SAY", dict(SAY), "UV", UV.n, "TC", TC.n)
print("atlanan", ATLA.most_common())
print("eşleşmeyen", UNM.most_common(10))
