import json
MK = "# ===== TUTARLILIK SONİŞLEMİ"
BAS = "# ===== FAOSTAT Trade: Crops and Livestock (TCL)"
src = open('xl_kod/ek2.py', encoding='utf-8').read()
assert src.count(MK) == 1 and BAS not in src
d = [o for o in json.load(open('xl_kod/fao_tcl.json')) if o[5] in ('A', 'X')]
code = "\n" + BAS + " (editör yüklemesi 2026-12-12) =====\nFAOTCL = " + repr(d) + "\n" + r'''
M["faotcl"] = dict(doi=None, url="https://www.fao.org/faostat/en/#data/TCL", baslik="FAOSTAT Trade: Crops and Livestock Products (TCL), toplu indirme", yazar="FAO", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, toplu CSV)", Kaynak_lisansı="CC BY 4.0 (FAO istatistik veri tabanları lisansı; dosyada ayrıca belirtilmemiş)", Doğrulama_durumu="Toplu CSV'den birebir okundu"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Başlık=M["faotcl"]["baslik"], Yazar="FAO", Yayın_yılı=2025, Dil="İngilizce", Tam_metin_URL=M["faotcl"]["url"], Lisans=M["faotcl"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (istatistik veri tabanı)", Güvenilirlik="Uluslararası resmî istatistik (FAO)",
    Not="Veri tabanı. Türkiye 2000-2024 bitkisel/hayvansal ürün ithalat-ihracat miktar ve değerleri (dünya toplamı, ortak ülke kırılımı yok). Yalnız A (resmî, birincil TÜİK) ve X bayraklı değerler girildi; FAO tahmini (E) ve modelle doldurulmuş (I) değerler girilmedi.", **mk("faotcl", "Künye"))
_TB = {"t": "ton", "An": "baş", "1000 An": "bin baş", "No": "adet"}
for item, el, unit, y_, v, fl in FAOTCL:
    akis = "İthalat" if el.startswith("Import") else "İhracat"
    gv = "Uluslararası resmî istatistik: " + ("resmî (FAO bayrağı A; birincil TÜİK)" if fl == "A" else "uluslararası kuruluş verisi (FAO bayrağı X)")
    nt = f"DİKKAT: {y_} değeri, 2026 değil."
    if el.endswith("value"):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} — ticaret değeri [FAO TCL]", HS_kodu="FAO CPC kalemi", Partner_ülke="Dünya", Akış=akis, Değer=v, Para_birimi="USD (bin)", Güvenilirlik=gv, Not=nt, **mk("faotcl", "TCL, " + el))
    else:
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"{item} — ticaret miktarı [FAO TCL]", HS_kodu="FAO CPC kalemi", Partner_ülke="Dünya", Akış=akis, Miktar=v, Birim=_TB[unit], Güvenilirlik=gv, Not=nt, **mk("faotcl", "TCL, " + el))
'''
open('xl_kod/ek2.py', 'w', encoding='utf-8').write(src.replace(MK, code + "\n" + MK))
print("TCL satır", len(d))
