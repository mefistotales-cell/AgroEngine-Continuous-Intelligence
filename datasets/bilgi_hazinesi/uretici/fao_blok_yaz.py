import json
D=json.load(open('xl_kod/fao.json'))
T=[t for t in D['T'] if t['f'] in('A','X')]
EXC=len(D['T'])-len(T)
FD=dict(T=[[t['item'],t['cpc'],t['el'],t['unit'],t['y'],t['v'],t['f']] for t in T],
        W={k:v for k,v in D['W'].items()},
        ast=[[r['Indicator'],r['Year'],r['Value'],r['Flag']] for r in D['ast']],
        cmp=[[r['Area'],r['Indicator'],r['Year'],r['Value'],r['Flag']] for r in D['cmp']])
code="\n# ===== FAOSTAT QCL + ASTI (editör yüklemesi 2026-12-12) =====\nFAOD = "+repr(FD)+"\n"+r'''
M["faoqcl"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/QCL", baslik="FAOSTAT Production: Crops and livestock products (QCL), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
M["asti"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/ASTI", baslik="FAOSTAT ASTI Researchers (tarımsal Ar-Ge araştırmacıları), toplu indirme", yazar="FAO / IFPRI ASTI", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
for _k in ("faoqcl", "asti"):
    m = M[_k]
    add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
        Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)", Not="Veri tabanı; hakemli makale değil.", **mk(_k, "Künye"))
FBAY = {"A": "resmî rakam (FAO bayrağı A; birincil TÜİK)", "X": "uluslararası kuruluştan alınmış rakam (FAO bayrağı X)"}
for item, cpc, el, unit, y_, v, fl in FAOD["T"]:
    ur_ = f"{item} [FAO, CPC {cpc}]"
    nt = f"DİKKAT: {y_} değeri, 2026 değil. " if y_ != "2026" else ""
    nt += "FAO tahmini (E) ve modelle doldurulmuş (I) değerler girilmedi."
    kv = dict(İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Güvenilirlik="Uluslararası resmî istatistik: " + FBAY[fl], Not=nt)
    if el == "Production": add("Üretim verim", TG, Ürün=ur_, Üretim=v, Üretim_birimi=unit, **kv, **mk("faoqcl", "QCL, Production"))
    elif el == "Area harvested": add("Üretim verim", TG, Ürün=ur_, Alan=v, Alan_birimi=unit, **kv, **mk("faoqcl", "QCL, Area harvested"))
    elif el == "Yield": add("Üretim verim", TG, Ürün=ur_, Verim=v, Verim_birimi=unit, **kv, **mk("faoqcl", "QCL, Yield"))
    elif el.startswith("Yield"): add("Üretim verim", TG, Ürün=ur_ + f" — {el}", Verim=v, Verim_birimi=unit, **kv, **mk("faoqcl", "QCL, " + el))
    else: add("Üretim verim", TG, Ürün=ur_ + f" — {el}", Üretim=v, Üretim_birimi=unit, **kv, **mk("faoqcl", "QCL, " + el))
_tr23 = {(t[0]): t[5] for t in FAOD["T"] if t[2] == "Production" and t[4] == "2023"}
for item, tv in sorted(_tr23.items()):
    w = FAOD["W"].get(item, {}).get("2023")
    if not w or not w[0]: continue
    wv = float(w[0])
    if wv <= 0: continue
    kiyas("faoqcl", "QCL, Production 2023", 2023, f"{item} üretimi", tv, "Dünya toplamı", wv, "ton", yfark="Aynı kaynak (FAOSTAT QCL)",
          not_=f"DİKKAT: 2023 değeri, 2026 değil. Türkiye payı %{100*tv/wv:.1f}. Dünya bayrağı {w[1] or '-'} (bölge toplamları FAO hesaplaması).")
for ind, y_, v, fl in FAOD["ast"]:
    for ar, ind2, y2, v2, fl2 in FAOD["cmp"]:
        if ind2 == ind and y2 == y_:
            kiyas("asti", "ASTI Researchers", int(y_), "Tarımsal araştırmacı: " + ("tam zaman eşdeğeri (FTE)" if ind.endswith("(FTE)") else "100.000 tarım çalışanı başına FTE"),
                  float(v), ar, float(v2), "FTE" if ind.endswith("(FTE)") else "FTE / 100.000 tarım çalışanı", yfark="Aynı kaynak (ASTI); kamu + yükseköğretim + kâr amacı gütmeyen",
                  not_=f"DİKKAT: {y_} değeri, 2026 değil. Türkiye bayrağı {fl}, karşılaştırılan {fl2}.")
bulgu("asti", "ASTI Researchers", "ASTI anketi (FAO/IFPRI)", "Türkiye", "Tarımsal araştırmacı sayısı (FTE): " + "; ".join(f"{y} {float(v):,.1f}" for i, y, v, f in FAOD["ast"] if i.endswith("(FTE)")) + ". 100.000 tarım çalışanı başına: " +
      "; ".join(f"{y} {float(v):.1f}" for i, y, v, f in FAOD["ast"] if not i.endswith("(FTE)")) + ". 2013-2020 arası Türkiye verisi yok.", "FTE", yil="2009-2023", ur="Tarım (Ar-Ge insan kaynağı)",
      not_="DİKKAT: 2009-2023 değerleri, 2026 değil. 2009-2012 bayrak X, 2021-2023 bayrak A.")
# Kırmızı et: TÜİK 2020 (SPB) ile güncel FAO (TÜİK revizyonu) farkı
for tur, fi, spb in (("Sığır eti", "Meat of cattle with the bone, fresh or chilled", {"2018": "1.003.859", "2019": "1.075.479"}),
                     ("Koyun eti", "Meat of sheep, fresh or chilled", {"2018": "100.831", "2019": "109.382"}), ("Keçi eti", "Meat of goat, fresh or chilled", {"2018": "13.603", "2019": "16.536"})):
    for y_ in ("2018", "2019"):
        fv = [t[5] for t in FAOD["T"] if t[0] == fi and t[2] == "Production" and t[4] == y_]
        if fv:
            celiski("faoqcl", "QCL ve Kırmızı Et SPB Tablo 10", int(y_), f"kirmizi_fao_{tur.split()[0].lower()}_{y_}", f"{tur} üretimi {y_}", "Kırmızı Et SPB 2020 Tablo 10 (TÜİK 2020)", spb[y_],
                    "FAOSTAT QCL güncel (bayrak A, birincil TÜİK)", f"{fv[0]:,.0f}".replace(",", "."), "ton", "Yöntem revizyonu (TÜİK kırmızı et hesaplama yöntemini değiştirdi; SPB metni bunu önceden haber veriyor)")
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"; assert s.count(mark)==1 and "FAOSTAT QCL + ASTI" not in s
s=s.replace(mark,code+"\n"+mark)
upd=r'''KARAR2.update({
 "uzum_uretim_2012": KZ + "4.234.305 kullanılır: Çizelge 7 'geçici' veri; Çizelge 4 kesinleşmiş değer. FAOSTAT QCL de 2012 için 4.234.305 ton veriyor (bağımsız doğrulama).",
 "pamuk_2000/01": KT + "Alan için FAOSTAT 2000: 654.177 ha, 2005: 546.040 ha; TÜİK serisi (Özüdoğru) FAO ile tutuyor, ICAC sezon tanımı farklı. Türkiye içi analizde TÜİK, ülke kıyasında ICAC.",
 "pamuk_2005/06": KT + "Alan için FAOSTAT 2005: 546.040 ha (TÜİK serisiyle tutuyor). ICAC Ağustos-Temmuz sezonu ve lif tanımı farklı. Türkiye içi analizde TÜİK, ülke kıyasında ICAC.",
 "tzob2008_patates_2007": KK + "Tablo 3 değeri (4.246.207 ton) kullanılır. Not: güncel FAOSTAT 2007 için 4.227.726 ton veriyor (TÜİK sonradan revize etmiş olabilir); güncel analizde FAO/TÜİK güncel değeri tercih edin.",
 "kirmizi_uretim_toplam_2018": KK + "SPB içi seçim: tür bileşenlerinin toplamı (1.118.695). Ancak güncel FAOSTAT (TÜİK revizyonu) 2018 için çok daha yüksek: sığır 1.281.234, koyun 291.179, keçi 82.839 ton (Veri çelişki: kirmizi_fao_*). Güncel analizde FAO/TÜİK revize seriyi kullanın.",
 "kirmizi_uretim_toplam_2019": KZ + "SPB içi: 1.201.470 (bileşen toplamı = Tablo 26). Güncel FAOSTAT (TÜİK revizyonu) 2019'u çok daha yüksek veriyor (sığır 1.330.169, koyun 316.170 ton); güncel analizde revize seriyi kullanın.",
})
for _t in ("sığır", "koyun", "keçi"):
    for _y in ("2018", "2019"):
        KARAR2[f"kirmizi_fao_{_t}_{_y}"] = KT + "TÜİK kırmızı et yöntemini değiştirdi ve geçmiş yılları revize etti; SPB 2020 eski yöntemin, FAOSTAT güncel revize serinin değeri. Güncel analiz ve 2026'ya uzanan seri için FAO/TÜİK revize değerini, SPB tablolarıyla iç tutarlılık için SPB değerini kullanın; iki seri karıştırılmaz."
'''
m2='_hv = H["Veri çelişki"]'; assert s.count(m2)==1
s=s.replace(m2,upd+m2)
open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok')
