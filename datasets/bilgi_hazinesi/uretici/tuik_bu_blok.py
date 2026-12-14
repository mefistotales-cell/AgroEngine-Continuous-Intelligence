import json
MK="# ===== TUTARLILIK SONİŞLEMİ"; BAS="# ===== TÜİK BİTKİSEL ÜRETİM 1. TAHMİNİ 2026"
p='xl_kod/ek2.py'; s=open(p,encoding='utf-8').read(); assert s.count(MK)==1 and BAS not in s
rows=json.load(open('xl_kod/tuik_bu26.json'))
code="\n"+BAS+" (editör yüklemesi 2026-12-12) =====\nTBU26 = "+repr([r[0:1]+r[2:4] for r in rows])+"\n"+r'''
M["tuik_bu26"] = dict(doi=None, url="https://data.tuik.gov.tr (TÜİK haber bülteni: Bitkisel Üretim 1. Tahmini, 2026; istatistiksel tablo 1)", baslik="Bitkisel Üretim 1. Tahmini, 2026 (Tablo 1)", yazar="TÜİK (veri kaynağı: Tarım ve Orman Bakanlığı)", yil=2026,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi, TÜİK xlsx)", Kaynak_lisansı="TÜİK; kaynak gösterilerek kullanılabilir", Doğrulama_durumu="TÜİK xlsx birebir okundu; grup toplamları alt kalemlerle birebir tutuyor"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2026, Başlık=M["tuik_bu26"]["baslik"], Yazar=M["tuik_bu26"]["yazar"], Yayın_yılı=2026, Dil="Türkçe", Tam_metin_URL=M["tuik_bu26"]["url"], Lisans=M["tuik_bu26"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (resmî istatistik)", Güvenilirlik="Resmî istatistik (TÜİK)",
    Not="196 kalem, 2025 ve 2026 (1. tahmin) üretim miktarı (ton). Toplama yem bitkileri dahil değil. Tablodaki yüzde değişim sütunu girilmedi (değerlerden türetilebilir).", **mk("tuik_bu26", "Künye"))
_GRUP = {"Toplam", "Tahıllar ve diğer bitkisel ürünler", "Tahıllar", "Patates, kuru baklagiller, yenilebilir kök ve yumrular", "Kuru baklagiller", "Yüksek nişasta içerikli yumru ve kökler", "Yağlı tohumlar",
         "Tekstilde kullanılan ham bitkiler", "Parfümeri, eczacılık ve benzeri alanlarda kullanılan bitkiler, hayvan yemi bitkilerinin tohumları", "Meyveler, içecek ve baharat bitkileri", "Diğer meyveler ve sert kabuklular",
         "Tropikal ve subtropikal meyveler", "Turunçgiller", "Diğer meyveler", "Taş çekirdekli meyveler", "Diğer taze meyveler", "Zeytin  ve sert kabuklular", "Baharat bitkileri", "Sebzeler", "Yumru ve kök sebzeler",
         "Meyvesi için yetiştirilen sebzeler", "Baklagil sebzeleri", "Başka yerde sınıflandırılmamış diğer sebzeler", "Yaprağı yenen sebzeler"}
for ad, v25, v26 in TBU26:
    ur = ("Bitkisel üretim (grup toplamı): " if ad in _GRUP else "") + ad.replace("  ", " ") + " [TÜİK]"
    for y_, v, nt in ((2025, v25, "DİKKAT: 2025 değeri, 2026 değil. TÜİK 2026 1. tahmin bülteninde karşılaştırma yılı olarak verilen 2025 üretimi."),
                      (2026, v26, "2026 yılı değeri: TÜİK Bitkisel Üretim 1. Tahmini (sezon içi resmî ön tahmin; model projeksiyonu değil, ancak kesinleşmiş üretim de değil; 2. tahmin ve kesin sonuçlarla revize edilebilir).")):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur, Üretim=v, Üretim_birimi="ton",
            Güvenilirlik="Resmî istatistik (TÜİK; veri TOB)" + (" — 1. tahmin" if y_ == 2026 else ""),
            Not=nt + (" Grup toplamı: alt kalemlerin toplamına birebir eşit (denetlendi)." if ad in _GRUP else "") + (" Toplama yem bitkileri dahil değil." if ad == "Toplam" else ""), **mk("tuik_bu26", "Tablo 1"))
bulgu("tuik_bu26", "Tablo 1", "Resmî üretim tahmini (TÜİK/TOB)", "Türkiye, 2025 ve 2026 (1. tahmin)", "Bitkisel üretim 2026'da %16,5 artışla 139,65 milyon ton (2025: 119,89 milyon ton) tahmin ediliyor. Buğday 22,75 milyon ton (+%26,7), arpa 9,0 milyon ton (+%50), pamuk (kütlü) 1,31 milyon ton (−%32,5), mısır 8,0 milyon ton (−%5,9). Meyvede 2025 don kaybının telafisi: kayısı +%292,7, kiraz +%255,7, elma +%93,6, fındık 715.350 ton (+%62,2).", "ton; %", yil=2026, ur="Bitkisel üretim",
      sin="2026 değerleri 1. tahmin; kesinleşmiş üretim değil.", not_="Yüzdeler tablodaki değerlerden; meyvedeki yüksek artışlar 2025'teki düşük bazdan kaynaklanıyor (neden yorumu belgenin değil, Claude'un çıkarımı değil: yalnız taban etkisi aritmetiği).")
'''
open(p,'w',encoding='utf-8').write(s.replace(MK,code+"\n"+MK)); print('eklendi',len(rows))
