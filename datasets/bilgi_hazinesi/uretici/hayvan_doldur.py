import sys, json, openpyxl, collections
from openpyxl.comments import Comment
src,out,fiyatf=sys.argv[1:4]
UFE="https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019"
price={}
for x in json.load(open(fiyatf)):
    if x['donem'].startswith('2026') and x['deger']:
        k=x['madde_kodu']
        if k not in price or x['donem']>price[k]['donem']: price[k]=x
P={("Koyun","Besi"):("01_45_11","kg canlı"),("Keçi","Besi"):("01_45_12","kg canlı"),("Tavuk","Yumurta"):("01_47_21_00_00","adet yumurta"),
   ("Bal arısı","Bal"):("01_49_21","kg süzme bal"),("Alabalık","Yetiştiricilik"):("03_00_24_00_01","kg balık"),
   ("Türk somonu","Yetiştiricilik"):("03_00_23_00_01","kg balık"),("Levrek","Yetiştiricilik"):("03_00_23_00_05","kg balık"),
   ("Çipura","Yetiştiricilik"):("03_00_23_00_03","kg balık")}
NOTE={("Sığır","Süt"):"01_41_20_00_01",("Koyun","Süt"):"01_45_21",("Keçi","Süt"):"01_45_22",("Sığır","Besi"):"01_42_1",("Sığır","Damızlık"):"01_41_10"}
NOTE_WHY={"01_41_20_00_01":"birim kg, şablon litre; çevrilmedi","01_45_21":"birim kg, şablon litre; çevrilmedi","01_45_22":"birim kg, şablon litre; çevrilmedi",
          "01_42_1":"canlı ağırlık fiyatı, şablon karkas; çevrilmedi","01_41_10":"süt ineği canlı baş fiyatı; gebe düve fiyatı değil"}
wb=openpyxl.load_workbook(src); st=collections.Counter()
for ws in wb.worksheets:
    H=[c.value for c in ws[1]]
    if "Hayvan türü" not in H: continue
    ci={h:i+1 for i,h in enumerate(H)}
    KEEP=("Plaka","İl","Hayvan türü","Faaliyet / ürün","İlçe","Yıl","Güvenilirlik","Not")
    for r in range(2,ws.max_row+1):
        tur=ws.cell(r,ci["Hayvan türü"]).value; fa=ws.cell(r,ci["Faaliyet / ürün"]).value
        for h in H:
            if h not in KEEP: ws.cell(r,ci[h]).value=None; ws.cell(r,ci[h]).comment=None
        notlar=[]; g="Kaynaklı maliyet değeri bulunamadı (boş = bilinmiyor)."
        if (tur,fa) in P and P[(tur,fa)][0] in price:
            code,unit=P[(tur,fa)]; x=price[code]
            ws.cell(r,ci["Üretim birimi"]).value=unit
            c=ws.cell(r,ci["Birim satış fiyatı (TL)"]); c.value=float(x['deger'])
            c.comment=Comment(f"TÜİK aylık ortalama üretici fiyatı, Türkiye geneli, {x['donem']} ({x['madde_adi']}, {x['birim']}). İl fiyatı değildir.","AgroEngine")
            ws.cell(r,ci["Kaynak URL"]).value=UFE; st["fiyat"]+=1
            notlar.append(f"Satış fiyatı: TÜİK {x['donem']} Türkiye geneli ({x['madde_adi']}).")
            g="Satış fiyatı resmî (TÜİK, Türkiye geneli); maliyet kaynağı yok."
        elif (tur,fa) in NOTE and NOTE[(tur,fa)] in price:
            x=price[NOTE[(tur,fa)]]
            notlar.append(f"TÜİK {x['donem']} Türkiye geneli üretici fiyatı: {x['deger'].replace('.',',')} {x['birim']} ({x['madde_adi']}); hücreye yazılmadı: {NOTE_WHY[NOTE[(tur,fa)]]}.")
            ws.cell(r,ci["Kaynak URL"]).value=UFE; st["not_fiyat"]+=1
        ws.cell(r,ci["Güvenilirlik"]).value=g
        ws.cell(r,ci["Not"]).value=" ".join(notlar+["Model tahmini (referans işletme × il katsayısı) silindi."])
for name in ("Kılavuz","Kaynaklar ve Yöntem"):
    if name in wb.sheetnames: del wb[name]
a=wb.create_sheet("Açıklama",0)
for row in [("Sürüm","12 Aralık 2026, AgroEngine: yalnız kaynaklı değerler (editör kararı)"),
 ("Kural","Referans işletme × il katsayısı ile üretilmiş bütün maliyet, gelir, ırk, sistem ve adet değerleri silindi. Boş = bilinmiyor."),
 ("Birim satış fiyatı","TÜİK aylık ortalama üretici fiyatı (Türkiye geneli, 2026'daki son ay); yalnız birimi şablonla aynı olan faaliyetlerde: koyun ve keçi besi (kg canlı), tavuk yumurtası (adet), bal (kg), alabalık, Türk somonu, levrek, çipura (kg)."),
 ("Yazılmayanlar","Süt fiyatları TÜİK'te kg, şablonda litre; sığır fiyatı canlı ağırlık, şablonda karkas. Çevrilmedi, Not sütununda değeriyle yazıldı."),
 ("Boş kalanlar","İl × faaliyet düzeyinde hayvancılık maliyeti yayımlayan kaynak bulunamadı; uydurulmadı."),
 ("Kaynak",UFE)]: a.append(row)
wb.save(out); print(dict(st))
