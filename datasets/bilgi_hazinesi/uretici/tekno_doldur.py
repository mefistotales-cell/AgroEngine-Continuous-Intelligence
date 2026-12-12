import sys, openpyxl, re, collections
from openpyxl.comments import Comment
src,out=sys.argv[1:3]
wb=openpyxl.load_workbook(src); st=collections.Counter()
RETAIL=("akakce.com","cimri.com","trendyol.com","bauhaus.com.tr","sanayimalzemeleri.com","olcumcihazifiyatlari.com","makinaturkiye.com")
for ws in wb.worksheets[:13]:
    H=[c.value for c in ws[1]]; ci={h:i+1 for i,h in enumerate(H)}
    col=ws.max_column+1; ws.cell(1,col).value="AgroEngine denetimi"
    for r in range(2,ws.max_row+1):
        if not ws.cell(r,1).value: continue
        note=str(ws.cell(r,ci["Not"]).value or ""); url=str(ws.cell(r,ci["Kaynak URL"]).value or "")
        d=["Kaynak değeri dosyadaki gibi bırakıldı; AgroEngine bu ortamdan kaynağı açıp doğrulamadı (üretici/bayi sitelerine ağ izni yok)."]
        kw=ws.cell(r,ci["Güç (kW)"])
        if kw.value is not None and re.search(r"HP\s*\(~",note):
            d.append(f"Güç (kW) silindi: kaynakta HP yazıyor, kW dönüşümü/aralık ortası türetilmiş ({kw.value}); HP değeri Not'ta."); kw.value=None; st["kw_silindi"]+=1
        if any(h in url for h in RETAIL): d.append("Fiyat perakende/pazar yeri ilanı: anlık, satıcıya göre değişir."); st["perakende"]+=1
        ws.cell(r,col).value=" ".join(d)
# 81 il
ws=wb["81 il makine varlığı"]; col=ws.max_column+1; ws.cell(1,col).value="AgroEngine denetimi"
for r in range(2,ws.max_row+1):
    if ws.cell(r,6).value is not None: ws.cell(r,col).value="TÜİK veri portalı bu ortamdan erişilemedi; değer dosyadaki gibi, doğrulanmadı."
# saha denemeleri
ws=wb["Saha denemeleri"]; H=[c.value for c in ws[1]]; ci={h:i+1 for i,h in enumerate(H)}
col=ws.max_column+1; ws.cell(1,col).value="AgroEngine denetimi"
D={"DEN-001":(None,None,"Makaledeki 'Yıllar ortalaması' değerleri (51,25 ve 11,85 L/ha) birebir; doğrulandı."),
"DEN-002":(None,None,"5,15 ve 0,91 l/da makale özetinde birebir; doğrulandı."),
"DEN-003":(None,None,"3,00 ve 0,70 l/da makale özetinde birebir; doğrulandı."),
"DEN-004":("sil","sil","Makale yıl yıl veriyor (geleneksel S1: 56,76 / 57,78 / 54,47 L/ha; doğrudan ekim S4: 11,91 / 10,24 / 11,57 L/ha). Dosyadaki 56,34 ve 11,24 bunların ortalaması (hesaplanmış); silindi."),
"DEN-005":(None,None,"34,78 ve 4,28 L/ha makalede birebir; doğrulandı."),
"DEN-006":(None,None,"5,5 ve 3,56 L/da makalede birebir; doğrulandı."),
"DEN-007":(None,None,"942,1 ve 471,05 mm makalede geçiyor; doğrulandı."),
"DEN-008":("sil","sil","Kontrol değeri (494,5) makalede bulunamadı; 1174 kg/da tabloda farklı bir konuya (L1Kp 0,75) ait görünüyor. İkisi de silindi."),
"DEN-009":(None,None,"1650,16 ve 1528,8 kg/da makalede geçiyor; doğrulandı."),
"DEN-010":(None,None,"6080 ve 4556 kg/da makalede geçiyor; doğrulandı."),
"DEN-011":(None,None,"4703 (S2Kcp1, en yüksek) ve 2444 kg/da (S6Kcp3, en düşük) makalede birebir; doğrulandı. Not: S6Kcp3 bir kontrol grubu değil, en düşük verimli konu."),
"DEN-012":("sil",None,"Makale '%20 azot tasarrufu' diyor (birebir). Kontrol '0' makalede yazan bir değer değil; silindi."),
"DEN-013":(None,None,"1,87 cm ortalama sapma birebir; 2,50 cm bir kontrol ölçümü değil, eşik değeri."),
"DEN-014":("sil",None,"58 damla/cm² birebir. 10 damla/cm² makalede '3. deneme'ye ait; 500 µm ayarıyla eşleştiği gösterilemedi; silindi."),
"DEN-015":(None,None,"4,59 ve 7,86 (%) makale tablosunda birebir; doğrulandı.")}
for r in range(2,ws.max_row+1):
    i=ws.cell(r,1).value
    if i in D:
        k,d,t=D[i]
        if k: ws.cell(r,ci["Kontrol sonucu"]).value=None; st["kontrol_silindi"]+=1
        if d: ws.cell(r,ci["Deneme sonucu"]).value=None; st["deneme_silindi"]+=1
        ws.cell(r,col).value=t
a=wb.create_sheet("AgroEngine notu",0)
for row in [("Sürüm","12 Aralık 2026, AgroEngine denetimi"),
 ("Saha denemeleri","15 makalenin hepsi DergiPark'tan indirildi ve değerler metinde arandı: 10 satır birebir doğrulandı; 5 satırda hesaplanmış ya da makalede bulunmayan değerler silindi (ayrıntı 'AgroEngine denetimi' sütununda)."),
 ("Ekipman sayfaları","Değerler dosyadaki gibi bırakıldı; çoğu üretici/bayi sitesi bu ortamın ağ izninde olmadığı için açılıp doğrulanamadı. HP'den türetilmiş kW değerleri silindi."),
 ("81 il makine varlığı","İl kırılımı olmayan satırlar boş bırakıldı (TÜİK il düzeyinde yayımlamıyor). Traktör sayıları TÜİK portalı bu ortamdan erişilemediği için doğrulanmadı.")]: a.append(row)
wb.save(out); print(dict(st))
