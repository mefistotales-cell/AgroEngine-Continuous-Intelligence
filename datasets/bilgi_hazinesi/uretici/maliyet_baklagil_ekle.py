# Baklagil Sektör Politika Belgesi 2019-2023 il maliyetlerini 81 il ürün maliyet dosyasına ekler (yalnız belgedeki değerler).
import sys
import openpyxl
from openpyxl.comments import Comment
src, out = sys.argv[1:3]
wb = openpyxl.load_workbook(src)
ws = wb["Maliyet Girişi"]
H = [c.value for c in ws[1]]
ci = {h: i + 1 for i, h in enumerate(H)}
BK = dict(url="doğrulanmadı (editör yüklemesi; TOB TAGEM Baklagil Sektör Politika Belgesi 2019-2023)",
          ad="T.C. Tarım ve Orman Bakanlığı TAGEM. Baklagil Sektör Politika Belgesi 2019-2023. Maliyet tabloları: Tarım İl Müdürlüğü kayıtları, 2018")
GV = "Güvenilirlik: resmî kamu yayını (Tarım İl Müdürlüğü kayıtları; yöntem ve örneklem belirtilmemiş)."
ROWS = [dict(il="Kırşehir", urun="Nohut", yil=2017, sis=None, sf="Tablo 33, s.38",
    vals={"Tohum / fide TL/da": 178.75, "Gübre TL/da": 12.00, "Zirai mücadele TL/da": 15.00, "Kira TL/da": 45.00, "Hasat TL/da": 18.00, "Toplam TL/da": 364.03, "Verim kg/da": 115.00, "Birim maliyet TL/kg": 2.51},
    not_=("DİKKAT: 2017 değerleri, 2026 değil (metin '2017 yılı'; kaynak Kırşehir Tarım İl Müdürlüğü Kayıtları, 2018). Tohum = 13 kg x 13,75 TL. Gübre = 8 kg DAP bedeli; Zirai mücadele = ilaç bedeli. "
          "Şablonda sütunu olmayan kalemler (TL/da): ilk sürüm 20,00, ekim 10,00, gübreleme işçiliği 8,00, zirai mücadele işçiliği 8,00, nakliye 15,00, bekçi 1,25, arazi vergisi 1,25, "
          "ürün masrafları toplamı 332,25, faiz (%6,565) 21,81, genel idari (%3) 9,97. Toplam = masraflar genel toplamı. Saman 20 kg/da; tali gelirler toplamı 74,92 TL; 1 da dane masrafı 289,11 TL."))]
for y_, su, ver, fiy, yan, deg, top, net, netx, mal in [(2017, "Kuru", 215.00, 2.19, 64.41, 533.95, 263.51, 270.44, 376.91, 0.93), (2017, "Sulu", 240.00, 2.71, 108.25, 759.25, 436.68, 322.57, 430.07, 1.37),
                                                    (2018, "Kuru", 180.00, 2.22, 84.56, 484.69, 315.46, 169.23, 298.53, 1.28), (2018, "Sulu", 226.00, 3.34, 126.12, 880.82, 458.70, 422.12, 548.24, 1.47)]:
    ROWS.append(dict(il="Diyarbakır", urun="Kırmızı mercimek", yil=y_, sis=su, sf="Tablo 34, s.39",
        vals={"Toplam TL/da": top, "Verim kg/da": ver, "Birim maliyet TL/kg": mal, "Satış TL/kg": fiy, "Net gelir TL/da": net},
        not_=(f"DİKKAT: {y_} değerleri, 2026 değil. Kaynak Diyarbakır Tarım İl Müdürlüğü Kayıtları, 2018. Toplam = toplam üretim masrafları (kalem kırılımı tabloda yok). "
              f"Şablonda sütunu olmayan: yan ürün geliri {yan} TL/da, toplam üretim değeri {deg} TL/da, net gelir (arazi sermaye faizi hariç) {netx} TL/da.")))
for y_, sur, ekim, ila, has, tas, dig, ver, fiy, uret, dsf, dm, gig, kira, sab, top, mal in [(2017, 37, 86, 9, 15, 10, 3, 100, 4, 400, 8.00, 160, 3.20, 35, 38, 198, 1.98),
                                                                                        (2018, 48, 68, 9, 20, 10, 3, 120, 3, 360, 7.30, 147, 2.90, 40, 43, 190, 1.58)]:
    ROWS.append(dict(il="Yozgat", urun="Yeşil mercimek", yil=y_, sis=None, sf="Tablo 35, s.40",
        vals={"Zirai mücadele TL/da": ila, "Kira TL/da": kira, "Hasat TL/da": has, "Diğer TL/da": dig, "Toplam TL/da": top, "Verim kg/da": ver, "Birim maliyet TL/kg": mal, "Satış TL/kg": fiy},
        not_=(f"DİKKAT: {y_} değerleri, 2026 değil. Kaynak Yozgat Tarım İl Müdürlüğü Kayıtları, 2018. Tabloda birim yazmıyor; değerler TL/da, kg/da, TL/kg sütunlarına belgedeki gibi yazıldı (metin maliyeti TL/kg veriyor). "
              f"Zirai mücadele = 'İlaçlama'; Diğer = 'Diğer giderler'; Toplam = üretim masrafları toplamı. Şablonda sütunu olmayan: sürüm {sur}, ekim {ekim}, pazara taşıma {tas}, döner sermaye faizi {dsf}, "
              f"değişen masraflar {dm}, genel idare {gig}, sabit masraflar {sab}, üretim değeri {uret}, yan ürün geliri 0.")))
for y_, akar, kira, dm, dmal, elek, fiy, gub, ila, isg, mak, sab, tes, su, omr, stt, toh, deg, ver, yan, mal in [
        (2017, 125.55, 110.40, 601.01, 0.16, 48.89, 3.55, 68.08, 15.74, 167.81, 14.59, 182.71, 45.04, 62.12, 8.54, 369.70, 69.44, 1193.30, 324.91, 39.90, 1.95),
        (2018, 129.55, 132.88, 665.40, 0.07, 64.01, 4.46, 80.02, 31.00, 178.68, 15.34, 204.08, 42.00, 62.72, 8.11, 369.72, 72.32, 1562.00, 345.27, 22.86, 2.07)]:
    ROWS.append(dict(il="Konya", urun="Kuru fasulye", yil=y_, sis="Sulu", sf="Tablo 36, s.41",
        vals={"Tohum / fide TL/da": toh, "Gübre TL/da": gub, "Zirai mücadele TL/da": ila, "Mazot TL/da": akar, "İşçilik TL/da": isg, "Sulama TL/da": su, "Makine TL/da": mak,
              "Verim kg/da": ver, "Birim maliyet TL/kg": mal, "Satış TL/kg": fiy},
        not_=(f"DİKKAT: {y_} değerleri, 2026 değil. Kaynak Konya Tarım İl Müdürlüğü Kayıtları, 2018. Mazot = 'Akaryakıt'; Zirai mücadele = 'İlaç'; Sulama = 'Su ücreti'; Makine = 'Makine amortisman tamir bakım'; "
              f"İşçilik = 'İşgücü'. Birim maliyet = arazi sermaye faizi hariç. Sulu: tabloda sulama tesisi ve su ücreti var. Toplam tabloda yok, boş bırakıldı (değişen {dm}, sabit {sab} TL/da). "
              f"Şablonda sütunu olmayan: arazi kira/sermaye faizi {kira} (birlikte verildiği için Kira'ya yazılmadı), elektrik {elek}, sabit tesis amortismanı {tes}, diğer malzemeler {dmal}, "
              f"sulama tesis tutarı {stt} TL/da (ekonomik ömür {omr} yıl), toplam üretim değeri {deg}, yan ürün geliri {yan} TL/da.")))
idx = {}
for r in range(2, ws.max_row + 1):
    idx[(ws.cell(r, ci["İl"]).value, ws.cell(r, ci["Ürün"]).value, ws.cell(r, ci["İlçe"]).value, str(ws.cell(r, ci["Yıl"]).value), ws.cell(r, ci["Üretim sistemi"]).value)] = r
eklenen = 0
for d in ROWS:
    ilce = "İl geneli (Tarım İl Müdürlüğü kayıtları)"
    k = (d["il"], d["urun"], ilce, str(d["yil"]), d["sis"])
    if k in idx:
        r = idx[k]
    else:
        base = next(r for r in range(2, ws.max_row + 1) if ws.cell(r, ci["İl"]).value == d["il"] and ws.cell(r, ci["Ürün"]).value == d["urun"])
        row = [None] * len(H)
        for c in ("Plaka", "İl", "Ürün grubu", "Ürün"):
            row[ci[c] - 1] = ws.cell(base, ci[c]).value
        row[ci["İlçe"] - 1] = ilce; row[ci["Yıl"] - 1] = d["yil"]; row[ci["Üretim sistemi"] - 1] = d["sis"]
        ws.append(row); r = ws.max_row; idx[k] = r; eklenen += 1
    for col, v in d["vals"].items():
        c = ws.cell(r, ci[col]); c.value = v
        c.comment = Comment(f"{BK['ad']}, {d['sf']}, dönem {d['yil']}: «{v}». Editör yüklemesi; yayın adresi doğrulanmadı.", "AgroEngine")
    ws.cell(r, ci["Kaynak URL"]).value = BK["url"]
    ws.cell(r, ci["Not / güvenilirlik"]).value = d["not_"] + " " + GV
ks = wb["Kaynaklar"]
var = {ks.cell(r, 1).value for r in range(2, ks.max_row + 1)}
if BK["ad"] not in var:
    ks.append([BK["ad"], "2017-2018, Kırşehir nohut, Diyarbakır kırmızı mercimek, Yozgat yeşil mercimek, Konya kuru fasulye (Tarım İl Müdürlüğü kayıtları)", BK["url"]])
wb.save(out)
print("eklenen satır", eklenen, "toplam", ws.max_row - 1)
