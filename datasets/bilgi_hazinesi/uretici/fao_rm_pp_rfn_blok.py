import json
rm=[o for o in json.load(open('xl_kod/fao_rm.json')) if o[5] in('A','X')]
pp0=json.load(open('xl_kod/fao_pp.json')); seen=set(); pp=[]
for o in pp0:
    if o[1].startswith('Producer Price (LCU'): continue
    k=(o[0],o[1],o[3])
    if k in seen: continue
    seen.add(k)
    if o[5]=='I': continue
    pp.append(o)
rf=[o for o in json.load(open('xl_kod/fao_rfn.json')) if o[5] in('A','X') or (o[5]=='E' and o[1].startswith('Use per'))]
code="\n# ===== FAOSTAT Machinery (RM), Producer Prices (PP), Fertilizers by Nutrient (RFN) (editör yüklemesi 2026-12-12) =====\nFAORM = "+repr(rm)+"\nFAOPP = "+repr(pp)+"\nFAORFN = "+repr(rf)+"\n"+r'''
for _k, _u, _b, _n in (("faorm", "https://www.fao.org/faostat/en/#data/RM", "FAOSTAT Inputs: Machinery (RM), toplu indirme", "Türkiye kullanımdaki makine sayıları 1961-2008/09 (birincil TÜİK) ve makine ticareti. FAO tahmini (E) değerler girilmedi."),
                       ("faopp", "https://www.fao.org/faostat/en/#data/PP", "FAOSTAT Prices: Producer Prices (PP), toplu indirme", "Yıllık üretici fiyatı SLC (TL) ve USD/ton; aylık LCU satırları ve modelle doldurulmuş (I) değerler girilmedi. Üretici fiyat endeksi (bayrak E, FAO hesaplaması) Fiyat endeksi sayfasında."),
                       ("faorfn", "https://www.fao.org/faostat/en/#data/RFN", "FAOSTAT Inputs: Fertilizers by Nutrient (RFN), toplu indirme", "N, P2O5, K2O; üretim, ticaret, tarımsal kullanım (A/X). Alan/kişi başı kullanım oranları FAO hesaplaması (E). FAO tahmini ithalat/ihracat (E) ve modelle doldurulmuş (I) değerler girilmedi.")):
    M[_k] = dict(doi=None, url=_u, baslik=_b, yazar="FAO", yil=2025, web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
    add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=_b, Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=_u, Lisans=M[_k]["web"]["Kaynak_lisansı"],
        Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)", Not="Veri tabanı. " + _n, **mk(_k, "Künye"))
FB = {"A": "resmî (FAO bayrağı A; birincil TÜİK)", "X": "uluslararası kuruluş verisi (FAO bayrağı X)", "E": "FAO hesaplaması (bayrak E; oran/endeks, tahmin/projeksiyon değil)"}
for item, el, unit, y_, v, fl in FAORM:
    nt = f"DİKKAT: {y_} değeri, 2026 değil."
    gv = "Uluslararası resmî istatistik: " + FB[fl]
    if el == "In Use":
        add("Makine varlığı", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Makine_türü=f"{item} [FAO]", Adet=v, Güvenilirlik=gv,
            Not=nt + " Mekanizasyon SPB Ek Tablo 1-3 ile aynı birincil kaynak (TÜİK); örtüşen yıllarda değerler aynı olmalı.", **mk("faorm", "RM, In Use"))
    else:
        akis = "İthalat" if el.startswith("Import") else "İhracat"
        if unit == "No":
            add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} [FAO]", HS_kodu="FAO makine kalemi", Partner_ülke="Dünya", Akış=akis, Miktar=v, Birim="adet", Güvenilirlik=gv, Not=nt, **mk("faorm", "RM, " + el))
        else:
            add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} [FAO, değer]", HS_kodu="FAO makine kalemi", Partner_ülke="Dünya", Akış=akis, Değer=v, Para_birimi="USD (bin)", Güvenilirlik=gv, Not=nt, **mk("faorm", "RM, " + el))
for item, el, unit, y_, v, fl in FAOPP:
    nt = f"DİKKAT: {y_} değeri, 2026 değil."
    gv = "Uluslararası resmî istatistik: " + FB[fl]
    if el.startswith("Producer Price Index"):
        add("Fiyat endeksi", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Endeks=f"FAO üretici fiyat endeksi: {item}", Baz_yıl="2014-2016 = 100", Değer=v, Seri_kodu="FAOSTAT PP",
            Güvenilirlik=gv, Not=nt, **mk("faopp", "PP, Producer Price Index"))
    else:
        pb = "USD" if "USD" in el else "TL"
        add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item}", Pazar="Üretici fiyatı (FAO, yıllık)", Fiyat=v, Para_birimi=pb, Birim="ton", Güvenilirlik=gv,
            Not=nt + (" SLC: 2005 YTL dönüşümüne göre standartlaştırılmış TL (eski lira değerleri 1.000.000'a bölünmüş)." if pb == "TL" else ""), **mk("faopp", "PP, " + el))
for item, el, unit, y_, v, fl in FAORFN:
    nt = f"DİKKAT: {y_} değeri, 2026 değil. Besin maddesi (saf N, P2O5, K2O) cinsinden; ticari gübre tonajı değil."
    gv = "Uluslararası resmî istatistik: " + FB[fl]
    if el in ("Import quantity", "Export quantity"):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Gübre besin maddesi: {item}", HS_kodu="FAO gübre kalemi", Partner_ülke="Dünya", Akış="İthalat" if el.startswith("Import") else "İhracat",
            Miktar=v, Birim="ton besin maddesi", Güvenilirlik=gv, Not=nt, **mk("faorfn", "RFN, " + el))
    elif el.startswith("Use per"):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Gübre besin maddesi: {item} — {el} [FAO]", Verim=v, Verim_birimi=unit, Güvenilirlik=gv, Not=nt, **mk("faorfn", "RFN, " + el))
    else:
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Gübre besin maddesi: {item} — {'üretim' if el == 'Production' else 'tarımsal kullanım'} [FAO]", Üretim=v, Üretim_birimi="ton besin maddesi",
            Güvenilirlik=gv, Not=nt, **mk("faorfn", "RFN, " + el))
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "FAOSTAT Machinery (RM)" not in s
s=s.replace(mark,code+"\n"+mark)
a='"mekan_traktor_tarimda_2000": KZ + "941.835 kullanılır: Ek Tablo 2\'de güç sınıflarının toplamı bu değere birebir eşit; Tablo 17\'deki 942.441\'in kırılımı yok. 2001-2016 iki tablo aynı.",'
assert s.count(a)==1
s=s.replace(a,a[:-2]+' FAOSTAT RM (birincil TÜİK) 2000 için de 941.835 veriyor (bağımsız doğrulama).",')
open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(rm),len(pp),len(rf))
