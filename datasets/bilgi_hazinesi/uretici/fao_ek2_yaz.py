"""FAOSTAT ek veri setlerini yazar: Dünya ek çalışma kitabı (şablondaki 248 ülke) ve Türkiye satırları (JSON, Türkiye hazinesine ek2 bloğuyla girer).
Kullanım: python3 -I fao_ek_yaz.py DUNYA_SABLON.xlsx FAO_EK_KLASORU CIKTI.xlsx TUR_CIKTI.json"""
import sys, os, json
import openpyxl
from openpyxl.styles import Font
from openpyxl.cell import WriteOnlyCell
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fao_ek, fao_ek2

src, klasor, out, turj = sys.argv[1:5]
tpl = openpyxl.load_workbook(src, read_only=True)
H = {ws.title: list(next(ws.iter_rows(max_row=1, values_only=True))) for ws in tpl.worksheets if ws.title != "Kılavuz"}
AD = {r[0]: r[1] for r in tpl["Üretim verim"].iter_rows(min_row=2, values_only=True) if r[0]}
for ad, h in {**fao_ek.EK_SAYFA, **fao_ek2.EK2_SAYFA}.items():
    H[ad] = ["ISO3", "Ülke veya bölge"] + h
SINIR = 1_048_000
wb = openpyxl.Workbook(write_only=True)
bold = Font(bold=True)
YZ = {}


class Yazici:
    def __init__(self, ad):
        self.ad, self.hdr, self.n, self.parca, self.ws, self.k = ad, H[ad], 0, 0, None, 0

    def yaz(self, iso, kv):
        if self.ws is None or self.k >= SINIR:
            self.parca += 1
            self.ws = wb.create_sheet(self.ad if self.parca == 1 else f"{self.ad} ({self.parca})"[:31])
            cs = []
            for v in self.hdr:
                c = WriteOnlyCell(self.ws, value=v); c.font = bold; cs.append(c)
            self.ws.append(cs); self.k = 0
        row = [None] * len(self.hdr)
        row[0], row[1] = iso, AD[iso]
        for k, v in kv.items():
            row[self.hdr.index(k.replace("_", " "))] = v
        self.ws.append(row); self.k += 1; self.n += 1


TUR = []
import collections
YOK = collections.Counter()
for iso, sayfa, kv in fao_ek2.kayitlar2(klasor):
    if iso == "TUR":
        TUR.append([sayfa, kv]); continue
    if iso not in AD:
        YOK[iso] += 1; continue
    if sayfa not in YZ:
        YZ[sayfa] = Yazici(sayfa)
    YZ[sayfa].yaz(iso, kv)
ac = wb.create_sheet("AgroEngine açıklama")
for r in [["Konu", "Açıklama"],
          ["Kaynak", "FAOSTAT toplu paketleri FAOSTAT_A-S_E.zip ve FAOSTAT_T-Z_E.zip (editör yüklemesi, GitHub release veri-faostat-ek, SHA-256 doğrulandı), 2. tur: 1. turda işlenmeyen setler. 2015-2024."],
          ["Bayrak kuralı", "I (modelle doldurulmuş) hiç girilmedi. E (FAO tahmini) miktar ve tutarlarda girilmedi; yalnız FAO'nun türettiği oran, endeks ve bilançolarda (CP, PD, ESB, TCLI, oranlar) girildi. FDI'da P (geçici) girilmedi."],
          ["Girilmeyen", "EI emisyon yoğunluğu ve EW gıda atığı emisyonu (model tahmini); HCES, FDIQ, MDD-W, RLIS (ülke kodu sütunu yok, yalnız anket adı); RFM gübre ticaret matrisi tüm ülkeler (2,3 milyon satır; yalnız Türkiye raportör satırları Türkiye hazinesine girdi); emisyon alt setleri (FAO tahmini); arşiv ve kesilmiş seriler (2015 öncesi)."],
          ["Satır sayıları", "; ".join(f"{k}: {v}" for k, v in sorted(fao_ek.SAY.items())) + " | sayfalar: " + "; ".join(f"{k}: {y.n}" for k, y in YZ.items())],
          ["Atlanan (bayrak)", "; ".join(f"{a} {b}: {v}" for (a, b), v in fao_ek.ATLA.most_common())],
          ["Şablonda olmayan ülke", "; ".join(f"{k}: {v}" for k, v in YOK.most_common()) + f" | Türkiye satırları ({len(TUR)}) Türkiye hazinesine ayrıldı."]]:
    ac.append(r)
wb.save(out)
json.dump(TUR, open(turj, "w", encoding="utf-8"), ensure_ascii=False)
print("SAY", dict(fao_ek.SAY)); print("sayfa", {k: y.n for k, y in YZ.items()}); print("TUR", len(TUR), collections.Counter(s for s, _ in TUR))
print("ATLA", fao_ek.ATLA.most_common(30)); print("YOK", YOK.most_common(8))
