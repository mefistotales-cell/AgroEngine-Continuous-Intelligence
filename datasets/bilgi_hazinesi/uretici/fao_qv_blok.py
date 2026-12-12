import json
d=[o for o in json.load(open('xl_kod/fao_qv.json')) if o[5]=='A' and 'current' in o[1]]
code="\n# ===== FAOSTAT Value of Production (editör yüklemesi 2026-12-12) =====\nFAOQV = "+repr(d)+"\n"+r'''
M["faoqv"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/QV", baslik="FAOSTAT Value of Agricultural Production (QV), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M["faoqv"]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M["faoqv"]["url"], Lisans=M["faoqv"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)",
    Not="Yalnız cari fiyatlı brüt üretim değeri ve FAO bayrağı A (resmî) satırlar girildi; sabit fiyatlı seriler ve tahmini (E) değerler girilmedi.", **mk("faoqv", "Künye"))
for item, el, unit, y_, v, fl in FAOQV:
    pb = "bin TL (cari)" if "SLC" in el else "bin USD (cari)"
    add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} — brüt üretim değeri [FAO]", Üretim=v, Üretim_birimi=pb,
        Güvenilirlik="Uluslararası resmî istatistik: resmî rakam (FAO bayrağı A; birincil TÜİK bitkisel/hayvansal üretim değeri)",
        Not=f"DİKKAT: {y_} değeri, 2026 değil. Cari fiyat; enflasyondan arındırılmamış (TL serisi yıllar arası kıyasta yanıltıcı).", **mk("faoqv", "QV, " + el))
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "Value of Production" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(d))
