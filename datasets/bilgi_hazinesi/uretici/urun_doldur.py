import sys, json, openpyxl, collections
from openpyxl.comments import Comment
src, out, tuikf, fiyatf, cosf = sys.argv[1:6]
MEDAS="https://biruni.tuik.gov.tr/medas/"
UFE="https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019"
M={ # şablon ürünü -> TÜİK MEDAS ürün adları
"Buğday (ekmeklik)":["Buğday, Durum Buğdayı Hariç"],"Buğday (makarnalık)":["Durum Buğdayı"],"Arpa":["Arpa (Biralık)","Arpa (Diğer)"],
"Mısır (dane)":["Mısır"],"Çeltik":["Çeltik"],"Çavdar":["Çavdar"],"Yulaf":["Yulaf"],"Tritikale":["Triticale"],"Darı":["Darı"],"Sorgum":["Sorgum"],
"Karabuğday":["Kara Buğday"],"Nohut":["Nohut, Kuru"],"Kırmızı mercimek":["Mercimek, Kuru (Kırmızı)"],"Yeşil mercimek":["Mercimek, Kuru (Yeşil)"],
"Bakla":["Bakla, Kuru (İnsan Tüketimi İçin)","Bakla, Kuru (Yemlik)"],"Bezelye":["Bezelye, Kuru"],"Börülce":["Börülce, Kuru"],
"Pamuk":["Pamuk, Çırçırlanmamış (Kütlü)"],"Ayçiçeği (yağlık)":["Ayçiçeği Tohumu (Yağlık)"],"Ayçiçeği (çerezlik)":["Ayçiçeği Tohumu (Çerezlik)"],
"Soya":["Soya Fasulyesi"],"Kanola":["Kanola Veya Kolza Tohumu"],"Susam":["Susam Tohumu"],"Yer fıstığı":["Yerfıstığı, Kabuklu"],"Aspir":["Aspir Tohumu"],
"Şeker pancarı":["Şeker Pancarı"],"Tütün":["Tütün, İşlenmemiş"],"Haşhaş":["Haşhaş Kapsülü (Haşhaş Kellesi)","Haşhaş Tohumu"],
"Keten":["Keten Tohumu","Keten, Lif"],"Kenevir":["Kenevir Tohumu","Kenevir, Lif"],"Yonca":["Yonca (Yeşilot)"],
"Fiğ":["Fiğ (Adi) (Yeşil Ot)","Fiğ (Macar) (Yeşil Ot)","Fiğ (Diğer) (Yeşil Ot)","Fiğ (Adi) Tohumu","Fiğ (Macar) Tohumu","Fiğ (Diğer) Tohumu"],
"Korunga":["Korunga (Yeşilot)"],"Silajlık mısır":["Mısır (Slaj)"],"Yem bezelyesi":["Bezelye (Yemlik)"],"Yem şalgamı":["Yem Şalgamı"],
"İtalyan çimi":["İtalyan Çimi (Yemlik)"],"Üçgül":["Üçgül (Yeşilot)"],"Yem sorgumu":["Sorgum (Yeşilot)"],
"Domates":["Domates (Sofralık)","Domates (Salçalık)"],"Biber":["Biber (Dolmalık)","Biber (Salçalık, Kapya)","Biber (Sivri)","Biber (Çarliston)"],
"Patlıcan":["Patlıcan"],"Salatalık":["Hıyar (Sofralık)","Hıyar (Turşuluk)"],"Kabak":["Kabak (Sakız)"],"Bal kabağı":["Bal Kabağı"],"Karpuz":["Karpuz"],
"Kavun":["Kavun"],"Patates":["Patates (Tatlı Patates Hariç)"],"Tatlı patates":["Tatlı Patates"],"Kuru soğan":["Soğan (Kuru)"],"Taze soğan":["Soğan (Taze)"],
"Sarımsak":["Sarımsak (Kuru)","Sarımsak (Taze)"],"Havuç":["Havuç"],"Turp":["Turp (Bayır)","Turp (Beyaz)","Turp (Kırmızı)"],"Şalgam":["Şalgam"],
"Pırasa":["Pırasa"],"Lahana":["Lahana (Beyaz)","Lahana (Kara Yaprak)","Lahana (Brüksel)"],"Kırmızı lahana":["Lahana (Kırmızı)"],"Karnabahar":["Karnabahar"],
"Brokoli":["Brokoli"],"Marul":["Marul (Göbekli)","Marul (Kıvırcık)","Marul (İceberg)"],"Ispanak":["Ispanak"],"Pazı":["Pazı"],"Roka":["Roka"],
"Maydanoz":["Maydanoz"],"Dereotu":["Dereotu"],"Tere":["Tere"],"Kereviz":["Kereviz (Kök)","Kereviz (Sap)"],"Enginar":["Enginar"],"Bamya":["Bamya"],
"Taze fasulye":["Fasulye, Taze"],"Taze bezelye":["Bezelye, Taze"],"Taze bakla":["Bakla, Taze"],"Kuşkonmaz":["Kuşkonmaz"],"Mantar":["Mantar (Kültür)"],
"Elma":["Elma (Amasya)","Elma (Golden)","Elma (Granny Smith)","Elma (Starking)","Diğer Elmalar"],"Armut":["Armut"],"Ayva":["Ayva"],"Şeftali":["Şeftali"],
"Nektarin":["Nektarin"],"Kayısı":["Kayısı"],"Erik":["Erik"],"Kiraz":["Kiraz"],"Vişne":["Vişne"],
"Üzüm (sofralık)":["Sofralık Üzüm, Çekirdekli","Sofralık Üzüm, Çekirdeksiz"],"Üzüm (kurutmalık)":["Kurutmalık Üzüm, Çekirdekli","Kurutmalık Üzüm, Çekirdeksiz"],
"Üzüm (şaraplık)":["Şaraplık Üzümler"],"Zeytin (sofralık)":["Sofralık Zeytinler"],"Zeytin (yağlık)":["Yağlık Zeytinler (Zeytinyağı Üretimi İçin)"],
"Portakal":["Portakal (Washington)","Portakal (Yafa)","Diğer Portakallar"],"Mandalina":["Mandalina (Satsuma)","Mandalina (Klemantin)","Mandalina (King)","Mandalina (Diğer)"],
"Limon":["Limon Ve Misket Limonu"],"Greyfurt":["Greyfurt (Altıntop)"],"Turunç":["Turunç"],"Nar":["Nar"],"İncir":["İncir (Yaş)"],"Dut":["Dut"],"Çilek":["Çilek"],
"Ahududu":["Ahududu"],"Böğürtlen":["Böğürtlen"],"Yaban mersini":["Maviyemiş"],"Kivi":["Kivi"],"Muz":["Muz, Plantain Ve Benzerleri"],"Avokado":["Avokado"],
"Trabzon hurması":["Trabzon Hurması (Cennet Elması)"],"Yeni dünya":["Yenidünya (Malta Eriği)"],"Hünnap":["Hünnap"],"Keçiboynuzu":["Keçiboynuzu (Harnup)"],
"Antep fıstığı":["Şam Fıstığı (Antep Fıstığı)"],"Fındık":["Fındık"],"Ceviz":["Ceviz"],"Badem":["Badem"],"Kestane":["Kestane"],
"Kekik":["Kekik, İşlenmemiş"],"Adaçayı":["Adaçayı"],"Lavanta":["Lavanta"],"Nane":["Nane"],"Kimyon":["Kimyon, İşlenmemiş"],"Anason":["Anason, İşlenmemiş"],
"Rezene":["Rezene, İşlenmemiş"],"Kişniş":["Kişniş, İşlenmemiş"],"Çörek otu":["Çörek Otu Tohumu"],"Safran":["Safran , İşlenmemiş"],"Gül":["Gül, Yağlık"],
"Defne":["Defne Yaprağı, İşlenmemiş"],"Melisa":["Oğul Otu (Melisa)"],"Papatya":["Papatya"],"Biberiye":["Kuşdili Bitkisi (Biberiye)"],"Çay":["Çay Yaprakları"],
"Sumak":["Sumak, İşlenmemiş"],"Kapari":["Kapari, İşlenmemiş"]}
F={ # şablon ürünü -> TÜİK madde fiyatı kodu (yalnız bire bir)
"Mısır (dane)":"01_11_20_00_00","Arpa":"01_11_31","Çeltik":"01_12_10_00_00","Nohut":"01_11_73_00_00","Kırmızı mercimek":"01_11_74_00_01",
"Yeşil mercimek":"01_11_74_00_02","Soya":"01_11_81_00_00","Yer fıstığı":"01_11_82_00_00","Şeker pancarı":"01_13_71_00_00","Tütün":"01_15_10_00_00",
"Pamuk":"01_16_11_00_01","Kırmızı lahana":"01_13_12_00_02","Karnabahar":"01_13_13_00_01","Brokoli":"01_13_13_00_02","Ispanak":"01_13_16_00_00",
"Karpuz":"01_13_21_00_00","Kavun":"01_13_29_00_00","Salatalık":"01_13_32","Patlıcan":"01_13_33_00_00","Domates":"01_13_34","Kabak":"01_13_39_00_02",
"Havuç":"01_13_41_00_01","Taze soğan":"01_13_43_00_01","Kuru soğan":"01_13_43_00_02","Pırasa":"01_13_44_00_01","Patates":"01_13_51_00_00",
"Taze fasulye":"01_11_61_00_01","Taze bezelye":"01_11_62_00_00","Muz":"01_22_12_00_00","İncir":"01_22_14_00_00","Greyfurt":"01_23_11_00_01",
"Limon":"01_23_12_00_00","Portakal":"01_23_13","Mandalina":"01_23_14_02","Elma":"01_24_10","Armut":"01_24_21_00_00","Kayısı":"01_24_23_00_01",
"Kiraz":"01_24_24_00_01","Şeftali":"01_24_25_00_00","Nektarin":"01_24_26_00_00","Erik":"01_24_27_00_00","Çilek":"01_25_13_00_00","Fındık":"01_25_33_00_00",
"Antep fıstığı":"01_25_34_00_00","Ceviz":"01_25_35_00_00","Nar":"01_25_90_00_03","Çay":"01_27_12_00_00"}
T=collections.defaultdict(dict)
for prov,prod,metric,unit,val,_,_ in json.load(open(tuikf)):
    T[(prov,prod)][(metric,unit)]=val
price={}
for x in json.load(open(fiyatf)):
    if x['donem'].startswith('2026') and x['deger'] not in ('',None):
        k=x['madde_kodu']
        if k not in price or x['donem']>price[k]['donem']: price[k]=x
cos=json.load(open(cosf)); docs={d['id']:d for d in cos['documents']}
# açık kaynak değerleri (tüm dönemler) -> (il, ilçe, şablon ürünü, yıl, sütun)
CROP={"buğday":"Buğday (tür belirtilmemiş)","arpa":"Arpa","nohut":"Nohut","yeşil mercimek":"Yeşil mercimek","kuru soğan":"Kuru soğan",
 "şeker pancarı":"Şeker pancarı","patates":"Patates","pamuk":"Pamuk","mısır":"Mısır (dane)","limon":"Limon","fındık":"Fındık","domates (salçalık)":"Domates"}
ITEM={"seed":"Tohum / fide TL/da","fertilizer":"Gübre TL/da","pesticide":"Zirai mücadele TL/da","diesel":"Mazot TL/da","land_rent":"Kira TL/da",
 "machinery_rent":"Makine TL/da","harvest":"Hasat TL/da","harvest_haul":"Hasat TL/da","harvest_transport":"Hasat TL/da","water_fee":"Sulama TL/da",
 "total_cost":"Toplam TL/da","total_cost_gross":"Toplam TL/da","unit_cost":"Birim maliyet TL/kg"}
COS=[]; NOTX=collections.defaultdict(list)
for v in cos['values']:
    il=v['province']
    if il=="Türkiye": continue
    if v['crop']=="zeytin": urun="Zeytin (yağlık)" if v['document'].startswith("agronews-2026-gemlik") else "Zeytin (tür belirtilmemiş)"
    else: urun=CROP.get(v['crop'])
    if not urun: continue
    yil=v['period'] if v['period']!="belirtilmedi" else "dönem belirtilmemiş"
    key=(il,v.get('district') or "İl geneli",urun,yil)
    col=ITEM.get(v['item'])
    if col and ((col.endswith("TL/da") and v['unit']=="TL/da") or (col.endswith("TL/kg") and v['unit']=="TL/kg")):
        COS.append((v['id'],key,col))
    elif v['unit'] in ("TL/da","TL/kg"):
        NOTX[key].append(f"{v['item_label']}: {v['value_text']}"+("" if str(v['value_text']).rstrip().endswith(("TL","lira")) else " TL")+f" ({v['unit']})")
    else:
        NOTX[key].append(f"{v['item_label']}: {v['value_text']} ({v['unit']}; birim şablonla uyuşmuyor)")
V={v['id']:v for v in cos['values']}
wb=openpyxl.load_workbook(src); ws=wb["Maliyet Girişi"]
H=[c.value for c in ws[1]]; ci={h:i+1 for i,h in enumerate(H)}
CLEAR=[h for h in H if h not in ("Plaka","İl","Ürün grubu","Ürün","İlçe","Yıl","Not / güvenilirlik")]
def norm(p): return "Hakkari" if p=="Hakkâri" else p
def fmt(v):
    try:
        f=float(v); return f"{f:,.0f}".replace(",",".") if f>=100 else str(v).replace(".",",")
    except: return str(v)
stats=collections.Counter()
def setc(r,col,val,yorum):
    c=ws.cell(r,ci[col]); c.value=val; c.comment=Comment(yorum,"AgroEngine"); stats[col]+=1
nrow=ws.max_row
# şablonda olmayan (il, ilçe, ürün, yıl) için satır ekle
keys=dict.fromkeys([k for _,k,_ in COS]+list(NOTX))
idx={(ws.cell(r,ci["İl"]).value,ws.cell(r,ci["İlçe"]).value,ws.cell(r,ci["Ürün"]).value,str(ws.cell(r,ci["Yıl"]).value)):r for r in range(2,nrow+1)}
GRP={"Buğday (tür belirtilmemiş)":"Tahıl","Zeytin (tür belirtilmemiş)":"Meyve"}
for il,ilce,urun,yil in keys:
    if (il,ilce,urun,yil) in idx: continue
    base=next((r for r in range(2,nrow+1) if ws.cell(r,ci["İl"]).value==il),2)
    row=[None]*len(H); row[ci["Plaka"]-1]=ws.cell(base,ci["Plaka"]).value; row[ci["İl"]-1]=il
    gr=next((ws.cell(r,ci["Ürün grubu"]).value for r in range(2,nrow+1) if ws.cell(r,ci["Ürün"]).value==urun),GRP.get(urun))
    row[ci["Ürün grubu"]-1]=gr; row[ci["Ürün"]-1]=urun; row[ci["İlçe"]-1]=ilce; row[ci["Yıl"]-1]=int(yil) if yil.isdigit() else yil
    ws.append(row); idx[(il,ilce,urun,yil)]=ws.max_row
for r in range(2,ws.max_row+1):
    il=norm(ws.cell(r,ci["İl"]).value); urun=ws.cell(r,ci["Ürün"]).value; ilce=ws.cell(r,ci["İlçe"]).value
    for h in CLEAR: 
        c=ws.cell(r,ci[h]); c.value=None; c.comment=None
    urls=[]; notlar=[]
    y26=str(ws.cell(r,ci["Yıl"]).value)=="2026"
    if y26 and ilce=="İl geneli" and urun in M:
        parts=[]
        for p in M[urun]:
            d=T.get((il,p),{})
            if not d: continue
            s=[]
            for (m,u),lab in ((("crop_production","Ton"),"üretim"),(("sown_area","Dekar"),"ekilen alan"),(("harvested_area","Dekar"),"hasat alanı"),(("orchard_area","Dekar"),"meyvelik alanı"),(("crop_yield","Kg/Dekar"),"verim"),(("crop_yield","Kg/Meyve Veren Ağaç"),"verim")):
                if (m,u) in d: s.append(f"{lab} {fmt(d[(m,u)])} {u.replace('Dekar','da').replace('Kg/','kg/')}")
            parts.append(f"{p}: "+", ".join(s))
        if len(M[urun])==1 and ("crop_yield","Kg/Dekar") in T.get((il,M[urun][0]),{}):
            v=float(T[(il,M[urun][0])][("crop_yield","Kg/Dekar")])
            if v>0: setc(r,"Verim kg/da",v,f"TÜİK MEDAS 2025 il verimi ({M[urun][0]}); şablon yılı 2026, veri yılı 2025."); urls.append(MEDAS)
        if parts:
            notlar.append("TÜİK MEDAS 2025: "+" | ".join(parts)); urls.append(MEDAS) if MEDAS not in urls else None; stats["tuik_uretim_notu"]+=1
        else:
            notlar.append("TÜİK MEDAS 2025 il kaydında bu ürün yok."); stats["tuik_kayit_yok"]+=1
    elif y26 and ilce=="İl geneli":
        notlar.append("TÜİK MEDAS'ta bire bir karşılığı yok.")
    if y26 and urun in F and F[urun] in price and ilce=="İl geneli":
        x=price[F[urun]]
        setc(r,"Satış TL/kg",float(x['deger']),f"TÜİK aylık ortalama üretici fiyatı, Türkiye geneli, {x['donem']} ({x['madde_adi']}). İl fiyatı değildir."); urls.append(UFE)
    rk=(ws.cell(r,ci["İl"]).value,ilce,urun,str(ws.cell(r,ci["Yıl"]).value))
    for vid,key,col in COS:
        if key==rk:
            v=V[vid]; dd=docs[v['document']]
            setc(r,col,v['value'],f"{dd['publisher']} ({dd['published']}), dönem {v['period']}: {v['item_label']} = «{v['value_text']}» {v['unit']}. Resmî değil (ara kaynak).")
            if dd['url'] not in urls: urls.append(dd['url'])
            notlar.append(f"{col}: {v['item_label']} ({dd['publisher'][:40]}, {v['period']})")
    if rk in NOTX:
        notlar.append("Şablonda sütunu olmayan kalemler (kaynakta birebir): "+"; ".join(NOTX[rk]))
    if all(ws.cell(r,ci[h]).value is None for h in CLEAR if h.endswith("TL/da") or h=="Birim maliyet TL/kg") and not (rk in NOTX): notlar.append("Maliyet: kaynaklı değer bulunamadı (boş = bilinmiyor).")
    if rk[3]!="2026" and (rk in NOTX or any(k==rk for _,k,_ in COS)):
        notlar.insert(0,f"DİKKAT: {rk[3]} dönemi değerleri, 2026 değil.")
    ws.cell(r,ci["Not / güvenilirlik"]).value=" | ".join(notlar)
# açıklama ve kaynak sayfaları
for name in ("Açıklama","Kaynaklar ve Yöntem"):
    if name in wb.sheetnames: del wb[name]
a=wb.create_sheet("Açıklama")
for row in [("Sürüm","12 Aralık 2026, AgroEngine: yalnız kaynaklı değerler (editör kararı)"),
 ("Kural","Model tahmini (ulusal referans × il katsayısı) ve ölçeklenmiş kalemler silindi. Boş = bilinmiyor; sıfır yazılmaz."),
 ("Hücre notları","Doldurulan her hücrenin açıklamasında kaynak, dönem ve kapsam yazılıdır."),
 ("Verim kg/da","TÜİK MEDAS 2025 il verimi; yalnız TÜİK'in kg/da yayımladığı ve şablon ürününe bire bir karşılık gelen ürünlerde. Hesaplama yok (üretim/alan bölünmedi)."),
 ("Satış TL/kg","TÜİK aylık ortalama üretici fiyatı (Türkiye geneli), 2026'daki son gözlem ayı. İl fiyatı değildir; tüm il satırlarında aynıdır."),
 ("Maliyet kalemleri","Yalnız 2026 dönemli, belgede birebir yazan açık kaynak değerleri (config/cost_open_sources.json); hepsi resmî değil, ara kaynak."),
 ("Not sütunu","TÜİK 2025 il üretim, alan ve verim değerleri alt ürün adlarıyla (toplanmadan) yazıldı; 'kaydı yok' ifadesi TÜİK il tablosunda ürünün bulunmadığını gösterir."),
 ("Eklenen satırlar","Kaynağın ilçe ya da 2026 dışı dönem verdiği değerler ayrı satırda, kendi İlçe ve Yıl değeriyle; 2026 dışı satırların notu DİKKAT ile başlar. Ürün türü belirtilmeyen kaynaklar (buğday, Artvin zeytini) «tür belirtilmemiş» satırında."),
 ("Eski dönem","Editör kararı (12 Aralık 2026): 2026 dışı kaynaklı değerler de girildi; enflasyon ya da endeksle güncellenmedi."),
 ("Boş kalanlar","İl × ürün düzeyinde maliyet yayımlayan kaynak bulunamadı; uydurulmadı.")]: a.append(row)
k=wb.create_sheet("Kaynaklar")
k.append(("Kaynak","Kapsam","Adres"))
k.append(("TÜİK MEDAS, bitkisel üretim istatistikleri","2025, il, üretim/alan/verim","https://biruni.tuik.gov.tr/medas/"))
k.append(("TÜİK Tarım Ürünleri Üretici Fiyatları (madde fiyatları)","2026 aylık, Türkiye geneli",UFE))
for vid in dict.fromkeys([V[c[0]]['document'] for c in COS]):
    dd=docs[vid]; k.append((dd['publisher'],f"{dd['published']} — {dd.get('kind','')} (resmî değil)",dd['url']))
seen=set(); 
for row in list(k.iter_rows(min_row=2,values_only=True)): pass
wb.save(out); print(dict(stats), "satır", ws.max_row-1)
