"""AQUASTAT toplu verisini yazar: Dünya çalışma kitabı (şablondaki 248 ülke) ve Türkiye satırları (JSON; Türkiye hazinesine aquastat bloğuyla girer).
Kullanım: python3 -I aquastat_yaz.py DUNYA_SABLON.xlsx AQUASTAT.csv CIKTI.xlsx TUR_CIKTI.json"""
import sys, os, json, collections
import openpyxl
from openpyxl.styles import Font
from openpyxl.cell import WriteOnlyCell
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aquastat
from fao_ek import GEN_H

src, csvy, out, turj = sys.argv[1:5]
tpl = openpyxl.load_workbook(src, read_only=True)
AD = {r[0]: r[1] for r in tpl["Üretim verim"].iter_rows(min_row=2, values_only=True) if r[0]}
HDR = ["ISO3", "Ülke veya bölge"] + GEN_H
wb = openpyxl.Workbook(write_only=True)
ws = wb.create_sheet(aquastat.SAYFA)
cs = []
for v in HDR:
    c = WriteOnlyCell(ws, value=v); c.font = Font(bold=True); cs.append(c)
ws.append(cs)
TUR, YOK, n = [], collections.Counter(), 0
for iso, sayfa, kv in aquastat.kayitlar(csvy):
    if iso == "TUR":
        TUR.append([sayfa, kv]); continue
    if iso not in AD:
        YOK[iso] += 1; continue
    row = [None] * len(HDR); row[0], row[1] = iso, AD[iso]
    for k, v in kv.items():
        row[HDR.index(k.replace("_", " "))] = v
    ws.append(row); n += 1
ac = wb.create_sheet("AgroEngine açıklama")
for r in [["Konu", "Açıklama"],
          ["Kaynak", "FAO AQUASTAT toplu indirme (editör yüklemesi AQUASTAT_Statistics_Bulk_Download_-_Review_English.zip, SHA-256 0b8f462d…; zip içindeki tek dosya CSV). Tüm yıllar (1958-2023)."],
          ["Bayrak kuralı", "I (taşıma/enterpolasyon) ve W (WaPOR uydu modeli türevi) hiç girilmedi. E (AQUASTAT tahmini) miktarlarda girilmedi; yalnız yüzde, oran, kişi başı ve endeks göstergelerinde girildi. A ve X girildi."],
          ["Satır sayıları", f"Dünya sayfası {n}; bayrağa göre kabul {dict(aquastat.SAY)}; atlanan {dict(aquastat.ATLA)}"],
          ["Şablonda olmayan ülke", "; ".join(f"{k}: {v}" for k, v in YOK.most_common()) + f" | Türkiye satırları ({len(TUR)}) Türkiye hazinesine ayrıldı."],
          ["Yıl uyarısı", "Her satırın Not sütununda: 2026 değeri değildir."]]:
    ac.append(r)
wb.save(out)
json.dump(TUR, open(turj, "w", encoding="utf-8"), ensure_ascii=False)
print("dünya", n, "TUR", len(TUR), "SAY", dict(aquastat.SAY), "ATLA", dict(aquastat.ATLA), "YOK", YOK.most_common(10))
