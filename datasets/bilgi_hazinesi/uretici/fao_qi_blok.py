import json
d=json.load(open('xl_kod/fao_qi.json'))
AG=('Agriculture','Crops','Livestock','Food','Non Food','Cereals, primary','Milk, Total','Meat indigenous, total')
Q=[o for o in d if o[1] in AG]
code="\n# ===== FAOSTAT Production Indices (editör yüklemesi 2026-12-12) =====\nFAOQI = "+repr(Q)+"\n"+r'''
M["faoqi"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/QI", baslik="FAOSTAT Production Indices (QI), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M["faoqi"]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M["faoqi"]["url"], Lisans=M["faoqi"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)", Not="Veri tabanı. Yalnız toplu endeksler (tarım, bitkisel, hayvansal, gıda, gıda dışı, tahıl, süt, et) girildi; ürün düzeyi endeksler girilmedi.", **mk("faoqi", "Künye"))
_w = {(o[1], o[2], o[4]): o[5] for o in FAOQI if o[0] == "World"}
for ar, item, el, unit, y_, v, fl in FAOQI:
    if ar != "Türkiye" or v in ("", None): continue
    kisa = "kişi başı brüt üretim endeksi" if "per capita" in el else "brüt üretim endeksi"
    add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"FAO {kisa}: {item}", Üretim=float(v), Üretim_birimi="endeks (2014-2016 = 100)",
        Güvenilirlik="Uluslararası resmî istatistik: FAO hesaplaması (bayrak E; FAO'nun türettiği endeks, tahmin/projeksiyon değil)",
        Not=f"DİKKAT: {y_} değeri, 2026 değil. Fiyat endeksi değil, hacim endeksi.", **mk("faoqi", "QI, " + el))
    wv = _w.get((item, el, y_))
    if wv and item == "Agriculture":
        kiyas("faoqi", "QI, " + el, int(y_), f"Tarımsal {kisa} (2014-2016 = 100)", float(v), "Dünya", float(wv), "endeks", yfark="Aynı kaynak ve baz dönem", not_=f"DİKKAT: {y_} değeri, 2026 değil.")
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "Production Indices" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(Q))
