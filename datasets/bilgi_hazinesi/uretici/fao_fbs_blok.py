import json
EL={'Production':'üretim','Domestic supply quantity':'yurt içi arz','Food':'gıda kullanımı','Feed':'yem kullanımı','Seed':'tohumluk','Losses':'kayıplar','Processing':'işleme','Other uses (non-food)':'gıda dışı kullanım',
    'Food supply quantity (kg/capita/yr)':'kişi başı gıda arzı','Import dependency ratio':'ithalat bağımlılık oranı','Exports to supply ratio':'ihracatın arza oranı','Import quantity':'İthalat','Export quantity':'İhracat'}
d=[o for o in json.load(open('xl_kod/fao_fbs.json')) if o[1] in EL and o[5] in('E','X','A')]
code="\n# ===== FAOSTAT Food Balance Sheets (editör yüklemesi 2026-12-12) =====\nFAOFBS = "+repr(d)+"\nFBSEL = "+repr(EL)+"\n"+r'''
M["faofbs"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/FBS", baslik="FAOSTAT Food Balance Sheets (FBS, 2010-), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M["faofbs"]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M["faofbs"]["url"], Lisans=M["faofbs"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)",
    Not="Gıda bilançosu FAO'nun derlediği denge tablosudur (bayrak E). Modelle doldurulmuş (I) değerler girilmedi; kcal/protein/yağ tonajı, stok değişimi ve kalıntı kalemleri girilmedi.", **mk("faofbs", "Künye"))
GBS = {"E": "FAO derlemesi/hesaplaması (bayrak E; gıda bilançosu, tahmin/projeksiyon değil)", "X": "uluslararası kuruluş verisi (bayrak X)", "A": "resmî (bayrak A)"}
for item, el, unit, y_, v, fl in FAOFBS:
    nt = f"DİKKAT: {y_} değeri, 2026 değil. Ürün eşdeğeri (işlenmiş ürünler birincil ürüne çevrilmiş); TÜİK dış ticaret ve üretim tablolarıyla birebir aynı olmayabilir."
    gv = "Uluslararası resmî istatistik: " + GBS[fl]
    if el in ("Import quantity", "Export quantity"):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} (FAO gıda bilançosu, ürün eşdeğeri)", HS_kodu="FAO FBS kalemi (GTİP değil)", Partner_ülke="Dünya", Akış=FBSEL[el],
            Miktar=v, Birim=unit, Güvenilirlik=gv, Not=nt, **mk("faofbs", "FBS, " + el))
    else:
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} — gıda bilançosu: {FBSEL[el]} [FAO]", Üretim=v, Üretim_birimi=unit, Güvenilirlik=gv, Not=nt, **mk("faofbs", "FBS, " + el))
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "Food Balance Sheets" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(d))
