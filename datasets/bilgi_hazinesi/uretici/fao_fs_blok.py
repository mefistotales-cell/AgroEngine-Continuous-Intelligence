import json
d=json.load(open('xl_kod/fao_fs.json'))
KEEP={'Cereal import dependency ratio (percent) (3-year average)':'Tahıl ithalat bağımlılık oranı (%, 3 yıllık ort.)',
 'Percent of arable land equipped for irrigation (percent) (3-year average)':'Sulama altyapılı ekilebilir arazi payı (%, 3 yıllık ort.)',
 'Average protein supply (g/cap/day) (3-year average)':'Ortalama protein arzı (g/kişi/gün, 3 yıllık ort.)',
 'Average supply of protein of animal origin (g/cap/day) (3-year average)':'Hayvansal protein arzı (g/kişi/gün, 3 yıllık ort.)',
 'Average fat supply (g/cap/day) (3-year average)':'Ortalama yağ arzı (g/kişi/gün, 3 yıllık ort.)',
 'Share of dietary energy supply derived from cereals, roots and tubers (percent) (3-year average)':'Enerji arzında tahıl, kök ve yumruların payı (%, 3 yıllık ort.)',
 'Incidence of caloric losses at retail distribution level (percent)':'Perakende dağıtımda kalori kaybı (%)',
 'Value of food imports in total merchandise exports (percent) (3-year average)':'Gıda ithalatının toplam mal ihracatına oranı (%, 3 yıllık ort.)',
 'Prevalence of undernourishment (percent) (3-year average)':'Yetersiz beslenme yaygınlığı (%, 3 yıllık ort.)',
 'Gross domestic product per capita, PPP, (constant 2021 international $)':'Kişi başı GSYH, SAGP (sabit 2021 uluslararası $)'}
def yil(y): return f"{y[:4]}-{y[4:]}" if len(y)==8 else y
def son(y): return int(y[4:]) if len(y)==8 else int(y)
R=[]; W={}
for ar,it,el,u,y,v,f in d:
    if it not in KEEP: continue
    if f=='E' and son(y)>2023: continue
    if ar=='World': W[(it,y)]=(v,f)
    else: R.append([it,KEEP[it],y,v,f])
R=[r+list(W.get((r[0],r[2]),(None,None))) for r in R]
code="\n# ===== FAOSTAT Food Security indicators (editör yüklemesi 2026-12-12) =====\nFAOFS = "+repr(R)+"\n"+r'''
M["faofs"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/FS", baslik="FAOSTAT Suite of Food Security Indicators (FS), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M["faofs"]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M["faofs"]["url"], Lisans=M["faofs"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)",
    Not="Yalnız tarım/gıda arzıyla ilgili 10 gösterge girildi; sağlık göstergeleri ve 'modelled estimates' başlıklı göstergeler girilmedi. FAO bayrağı E olan ve 2024 sonrasını kapsayan dönemler (anlık tahmin) çıkarıldı.", **mk("faofs", "Künye"))
for it, ad, y_, v, fl, wv, wf in FAOFS:
    yy = f"{y_[:4]}-{y_[4:]}" if len(y_) == 8 else y_
    if wv is None: continue
    kiyas("faofs", "FS, " + it, yy, ad, float(v), "Dünya", float(wv), ad.split("(")[-1].rstrip(")") if "(" in ad else "",
          yfark="Aynı kaynak (FAO)", not_=f"DİKKAT: {yy} değeri, 2026 değil. Türkiye bayrağı {fl} ({'FAO hesaplaması/türetilmiş gösterge' if fl == 'E' else 'uluslararası kuruluş verisi'}), dünya bayrağı {wf}.")
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "Food Security indicators" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok',len(R),sum(1 for r in R if r[5] is not None))
