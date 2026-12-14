import json
EL={'Import quantity':'İthalat','Export quantity':'İhracat','Food supply quantity (tonnes)':'gıda arzı','Loss':'kayıp','Feed':'yem kullanımı','Seed':'tohumluk','Processed':'işlemeye giden',
    'Other uses (non-food)':'gıda dışı kullanım','Production':'üretim'}
sua=[["SUA"]+o for o in json.load(open('xl_kod/fao_sua.json')) if o[1] in EL and o[1]!='Production' and o[5]!='I']
cb=[["CBNF"]+o for o in json.load(open('xl_kod/fao_cbnf.json')) if o[1] in EL and o[5]!='I']
code="\n# ===== FAOSTAT SUA (gıda) + Commodity Balances non-food (editör yüklemesi 2026-12-12) =====\nFAOSUA = "+repr(sua+cb)+"\nSUAEL = "+repr(EL)+"\n"+r'''
M["faosua"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/SCL", baslik="FAOSTAT Supply Utilization Accounts (SCL, ürün bazlı arz-kullanım), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
M["faocbnf"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/CB", baslik="FAOSTAT Commodity Balances (non-food) 2010-, toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
for _k, _n in (("faosua", "2015- yılları; üretim satırları QCL'den zaten girildiği için tekrarlanmadı; besin (kcal/protein/yağ), stok ve kalıntı kalemleri girilmedi."), ("faocbnf", "Gıda dışı ürünler (pamuk, tütün, deri, yün vb.), 2010-.")):
    add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M[_k]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M[_k]["url"], Lisans=M[_k]["web"]["Kaynak_lisansı"],
        Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)", Not="Veri tabanı. Modelle doldurulmuş (I) değerler girilmedi. " + _n, **mk(_k, "Künye"))
GSU = {"A": "resmî (FAO bayrağı A)", "X": "uluslararası kuruluş verisi (FAO bayrağı X; ticarette genellikle UN Comtrade)", "E": "FAO hesaplaması (bayrak E; arz-kullanım dengesi, tahmin/projeksiyon değil)"}
for kay, item, el, unit, y_, v, fl in FAOSUA:
    k = "faosua" if kay == "SUA" else "faocbnf"
    etk = "FAO SUA" if kay == "SUA" else "FAO gıda dışı bilanço"
    nt = f"DİKKAT: {y_} değeri, 2026 değil."
    gv = "Uluslararası resmî istatistik: " + GSU[fl]
    if el in ("Import quantity", "Export quantity"):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} ({etk})", HS_kodu="FAO kalemi (GTİP değil)", Partner_ülke="Dünya", Akış=SUAEL[el], Miktar=v, Birim=unit, Güvenilirlik=gv, Not=nt, **mk(k, kay + ", " + el))
    else:
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} — {SUAEL[el]} [{etk}]", Üretim=v, Üretim_birimi=unit, Güvenilirlik=gv, Not=nt, **mk(k, kay + ", " + el))
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "FAOSTAT SUA" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(sua),len(cb))
