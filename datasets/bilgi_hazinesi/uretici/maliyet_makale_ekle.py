# Editörün yüklediği makalelerdeki il maliyetlerini 81 il ürün maliyet dosyasına ekler (yalnız belgedeki değerler).
import sys
import openpyxl
from openpyxl.comments import Comment
src, out = sys.argv[1:3]
wb = openpyxl.load_workbook(src)
ws = wb["Maliyet Girişi"]
H = [c.value for c in ws[1]]
ci = {h: i + 1 for i, h in enumerate(H)}
MAL = dict(url="doğrulanmadı (editör yüklemesi; ASEAD 2019, 6(10):136-147)",
           ad="Acarsoy Bilgin N., Örmeci Kart M.Ç., Mısırlı A., Toraman E. 2019. Malatya İlinde Organik ve Konvansiyonel Kayısı Yetiştiriciliği Yapan İşletmelerin Ekonomik Açıdan Karşılaştırılması. ASEAD 6(10):136-147")
PIR = dict(url="doğrulanmadı (editör yüklemesi; Ege Üniv. Ziraat Fak. Derg. 2007, 44(1):149-162)",
           ad="Engindeniz S. 2007. İzmir'de pırasa üretiminin ekonomik analizi üzerine bir araştırma. Ege Üniv. Ziraat Fak. Derg. 44(1):149-162")
ROWS = []
for sis, n, sul, gub, ila, isc, maz, sig, dig, top, ver, fiy, gsud, bk in [
        ("Organik", 35, 66.48, 67.19, 110.57, 593.06, 69.92, 168.79, 115.10, 1191.10, 262.58, 10.72, 2815.14, 1624.04),
        ("Konvansiyonel", 17, 75.21, 80.24, 114.97, 683.53, 47.46, 124.25, 110.33, 1235.99, 297.90, 9.63, 2867.96, 1631.98),
        ("Genel ortalama (organik + konvansiyonel)", 52, 68.28, 69.89, 111.48, 611.76, 65.27, 159.58, 114.12, 1200.38, 269.89, 10.47, 2826.06, 1625.68)]:
    ROWS.append(dict(il="Malatya", urun="Kayısı", ilce="Anket köyleri (il geneli)", yil=2018, sis=sis, src=MAL, sf="Tablo 5-6, s.142-143",
        vals={"Gübre TL/da": gub, "Zirai mücadele TL/da": ila, "Mazot TL/da": maz, "İşçilik TL/da": isc, "Sulama TL/da": sul,
              "Diğer TL/da": dig, "Toplam TL/da": top, "Verim kg/da": ver, "Satış TL/kg": fiy},
        not_=(f"DİKKAT: 2018 üretim yılı değerleri, 2026 değil. Anket, {n} işletme; tek ürün bütçe analizi. Verim KURU kayısı kg/da; satış fiyatı kuru kayısı üretici fiyatı. "
              f"Toplam = toplam değişken masraf (sabit masraf, kira, amortisman yok). Diğer = 'pazarlama, kurutma...'. "
              f"Şablonda sütunu olmayan kalemler (kaynakta birebir): sigorta {sig} TL/da; GSÜD {gsud} TL/da; brüt kâr {bk} TL/da (net gelir değil). "
              f"Kaynak: {MAL['ad']}. Yayın adresi doğrulanmadı.")))
ROWS.append(dict(il="İzmir", urun="Pırasa", ilce="Ödemiş, Torbalı, Bayındır, Menemen (27 üretici)", yil="2005-2006", sis=None, src=PIR, sf="Çizelge 1, 3, 4; s.152-157",
    vals={"Tohum / fide TL/da": 47.07, "Gübre TL/da": 38.78, "Zirai mücadele TL/da": 13.76, "Sulama TL/da": 47.23, "Kira TL/da": 107.37, "Hasat TL/da": 129.31,
          "Toplam TL/da": 605.54, "Verim kg/da": 3690.74, "Birim maliyet TL/kg": 0.16, "Satış TL/kg": 0.35, "Net gelir TL/da": 675.97},
    not_=("DİKKAT: 2005-2006 dönemi değerleri, 2026 değil. Para birimi YTL (belgedeki gibi; TL sütunlarına çevrilmeden yazıldı). Sulama = 'Su (elektrik, mazot vb.)'. "
          "Şablonda sütunu olmayan kalemler (YTL/da): toprak işleme 28.04, fide yetiştirme 39.44, dikim 29.92, çapalama 10.78, ot ayıklama 22.45, yıkama 6.52, taşıma 10.92, "
          "işgücü+çekigücü toplamı 287.45, değişken masraflar 440.74, faiz 44.07, yönetim karşılığı 13.22, brüt üretim değeri 1281.51, brüt marj 840.77. "
          f"Kaynak: {PIR['ad']}. Yayın adresi doğrulanmadı.")))
idx = {}
for r in range(2, ws.max_row + 1):
    idx[(ws.cell(r, ci["İl"]).value, ws.cell(r, ci["Ürün"]).value, ws.cell(r, ci["İlçe"]).value, str(ws.cell(r, ci["Yıl"]).value), ws.cell(r, ci["Üretim sistemi"]).value)] = r
eklenen = 0
for d in ROWS:
    k = (d["il"], d["urun"], d["ilce"], str(d["yil"]), d["sis"])
    if k in idx:
        r = idx[k]
    else:
        base = next(r for r in range(2, ws.max_row + 1) if ws.cell(r, ci["İl"]).value == d["il"] and ws.cell(r, ci["Ürün"]).value == d["urun"])
        row = [None] * len(H)
        for c in ("Plaka", "İl", "Ürün grubu", "Ürün"):
            row[ci[c] - 1] = ws.cell(base, ci[c]).value
        row[ci["İlçe"] - 1] = d["ilce"]; row[ci["Yıl"] - 1] = d["yil"]; row[ci["Üretim sistemi"] - 1] = d["sis"]
        ws.append(row); r = ws.max_row; idx[k] = r; eklenen += 1
    for col, v in d["vals"].items():
        c = ws.cell(r, ci[col]); c.value = v
        c.comment = Comment(f"{d['src']['ad']}, {d['sf']}, dönem {d['yil']}: «{v}». Editör yüklemesi; yayın adresi doğrulanmadı.", "AgroEngine")
    ws.cell(r, ci["Kaynak URL"]).value = d["src"]["url"]
    ws.cell(r, ci["Not / güvenilirlik"]).value = d["not_"] + " Güvenilirlik: hakemli makale (anket)."
ks = wb["Kaynaklar"]
var = {ks.cell(r, 1).value for r in range(2, ks.max_row + 1)}
for s_, kap in ((MAL, "2018 üretim yılı, Malatya, kayısı (organik/konvansiyonel) anket maliyeti"), (PIR, "2005-2006, İzmir, pırasa anket maliyeti (YTL)")):
    if s_["ad"] not in var:
        ks.append([s_["ad"], kap, s_["url"]])
wb.save(out)
print("eklenen satır", eklenen, "toplam", ws.max_row - 1)
