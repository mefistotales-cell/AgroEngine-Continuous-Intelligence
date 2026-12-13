import json
EL={'Production':'üretim','Domestic supply quantity':'yurt içi arz','Food':'gıda kullanımı','Feed':'yem kullanımı','Seed':'tohumluk','Losses':'kayıplar','Processing':'işleme','Other uses (non-food)':'gıda dışı kullanım',
    'Food supply quantity (kg/capita/yr)':'kişi başı gıda arzı','Import quantity':'İthalat','Export quantity':'İhracat'}
d=[o for o in json.load(open('xl_kod/fao_fbsh.json')) if o[1] in EL and o[5] in('E','X','A') and int(o[3])<=2009]
code="\n# ===== FAOSTAT Food Balance Sheets Historic (-2013, eski yöntem) (editör yüklemesi 2026-12-12) =====\nFAOFBSH = "+repr(d)+"\nFBSHEL = "+repr(EL)+"\n"+r'''
M["faofbsh"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/FBSH", baslik="FAOSTAT Food Balance Sheets Historic (FBSH, 1961-2013, eski yöntem), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M["faofbsh"]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M["faofbsh"]["url"], Lisans=M["faofbsh"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)",
    Not="Eski yöntemli gıda bilançosu. Yalnız 1961-2009 girildi: 2010-2013 yeni yöntemli FBS ile çakışıyor ve yöntem farkı nedeniyle tutmaz; 2010 sonrası için yeni FBS kullanılmalı. Modelle doldurulmuş (I) değerler girilmedi. "
        "Eski yöntemli gıda dışı bilanço dosyasındaki tüm Türkiye değerleri bayrak I (modelle doldurulmuş) olduğu için o dosyadan hiçbir satır girilmedi.", **mk("faofbsh", "Künye"))
for item, el, unit, y_, v, fl in FAOFBSH:
    nt = f"DİKKAT: {y_} değeri, 2026 değil. Eski FAO yöntemi; 2010 ve sonrası yeni yöntemli FBS ile aynı seri gibi birleştirilmemeli."
    gv = "Uluslararası resmî istatistik: " + ("FAO hesaplaması (bayrak E; gıda bilançosu, tahmin/projeksiyon değil)" if fl == "E" else f"FAO bayrağı {fl}")
    if el in ("Import quantity", "Export quantity"):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} (FAO gıda bilançosu, eski yöntem)", HS_kodu="FAO FBS kalemi (GTİP değil)", Partner_ülke="Dünya", Akış=FBSHEL[el],
            Miktar=v, Birim=unit, Güvenilirlik=gv, Not=nt, **mk("faofbsh", "FBSH, " + el))
    else:
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} — gıda bilançosu (eski yöntem): {FBSHEL[el]} [FAO]", Üretim=v, Üretim_birimi=unit, Güvenilirlik=gv, Not=nt, **mk("faofbsh", "FBSH, " + el))
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "Food Balance Sheets Historic" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(d))
