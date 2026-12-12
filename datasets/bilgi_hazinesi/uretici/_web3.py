
# --- Bismil Haber, "Gübre, Mazot ve Kütlü Pamuk Fiyatları karşılaştırması 20 yıl-2004-2025" (Musa Çelebi, 2025-08-31) ---
M["bismil"] = dict(doi=None, url="https://www.bismilhaber.com.tr/gubre-mazot-ve-kutlu-pamuk-fiyatlari-karsilastirmasi-20-yil-2004-2025",
    baslik="Gübre, Mazot ve Kütlü Pamuk Fiyatları karşılaştırması 20 yıl-2004-2025", yazar="Musa Çelebi (Bismil Haber, Bilgi Analiz)", yil=2025,
    web=dict(Erişim_tarihi="2026-12-12 (web, editörün verdiği bağlantı)", Kaynak_lisansı="Her hakkı saklıdır (sitede yazılı); yalnız olgusal değerler atıfla alındı",
             Doğrulama_durumu="Sayfa birebir okundu; birincil kaynak belirtilmemiş"))
BG = "Yerel haber sitesi (ikincil; birincil kaynak belirtilmemiş; hakemsiz)"
for y_, v in [(2004, 1100), (2005, 980), (2006, 1150), (2007, 1200), (2008, 1350), (2009, 1450), (2010, 1550), (2011, 1600), (2012, 1300), (2013, 1350), (2014, 1350),
              (2015, 1950), (2016, 1700), (2017, 2700), (2018, 3350), (2019, 3800), (2020, 5500), (2021, 11300), (2022, 14200), (2023, 18500), (2024, 24000)]:
    add("Ürün fiyat", "Diyarbakır", İlçe_veya_alt_bölge="Bismil", Yıl=y_, Ürün="Pamuk (kütlü)", Pazar="Çırçır fiyatı (Bismil), Kasım ayı", Fiyat=v, Para_birimi="TL", Birim="TL/ton",
        Güvenilirlik=BG, Not=f"DİKKAT: {y_} değeri, 2026 değil. Kaynak: 'Fiyatlar Kasım ayları baz aldı'. Tabloda '1 Ton' yazıyor; metin aynı değeri '1 kg' için kullanıyor (bkz. Veri çelişki)."
        + (" 2004 için eski TL/YTL ayrımı belirtilmemiş." if y_ == 2004 else "") + (" Kaynakta '(Pamuğun Altın çağı)' notu." if y_ == 2021 else ""), **mk("bismil", "Kütlü pamuk fiyat listesi"))
celiski("bismil", "Pamuk listesi ve karşılaştırma metni", 2004, "bismil_pamuk_birim", "Kütlü pamuk fiyat birimi", "Liste ('2004-1.100 TL (1 Ton)')", "1.100 TL/ton",
        "Metin ('2004 yılında 1 kg Kütlü pamuk 1.100 TL')", "1.100 TL/kg", "TL", "Birim yazım hatası olasılığı",
        not_="Metindeki 'DAP 550 TL ... 1 kg kütlü pamuk ile 2 kg DAP' karşılaştırması ton fiyatlarıyla yapılmış görünüyor. Değerler liste gibi TL/ton girildi.")
for y_, ur_, dap in [("2022-2", 14000, 15500), (2023, 14500, 20000), ("2024-1", 15000, 22600), ("2024 (2. yarı)", 16500, 24000), ("2025-1", 20200, 26400), ("2025-2", 27000, 35000)]:
    for g_, v in (("Gübre: Üre %45 azot", ur_), ("Gübre: DAP", dap)):
        add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi=g_, Fiyat=v, Para_birimi="TL", Birim="TL/ton", Fiyat_tarihi=f"{y_} (dönem tanımı kaynakta yok; '2024-1)' yazımı kaynakta böyle)",
            Güvenilirlik=BG, Not=f"DİKKAT: {y_} değeri, 2026 değil. 2004-2021 satırları ziraatodasi.gen.tr tablosuyla aynı (2008 DAP hariç: 1830/1839) olduğundan tekrar girilmedi.", **mk("bismil", "Yıllar bazında gübre fiyatları tablosu"))
celiski("bismil", "Gübre tablosu", "2022-1", "gubre_2022_1_portallar", "Üre ve DAP fiyatı, '2022-1' dönemi", "ziraatodasi.gen.tr (2022-01 güncel)", "Üre 20.980 / DAP 21.160", "bismilhaber.com.tr (2025)",
        "Üre 13.000 / DAP 14.800", "TL/ton", "Kaynak farkı; dönem tanımı belirsiz")
celiski("bismil", "Gübre tablosu", 2008, "gubre_dap_2008_portallar", "DAP fiyatı 2008", "ziraatodasi.gen.tr", 1839, "bismilhaber.com.tr (metin ve tablo)", 1830, "TL/ton", "Aktarım/yazım farkı")
for g_, v, deg in [("Gübre: DAP 18-46", 35000, "zam sonrası"), ("Gübre: 20.20.0", 22000, "1.000 TL artış"), ("Gübre: 20.20.ZN", 23200, "1.300 TL artış"),
                   ("Gübre: Üre", 27000, "500 TL artış"), ("Gübre: CAN", 13300, "değişmedi")]:
    add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Girdi=g_, Fiyat=v, Para_birimi="TL", Birim="TL/ton", Fiyat_tarihi="2025 (Tarım Kredi Kooperatifleri zammı; tarih yazılmamış, haber 2025-08-31)",
        Güvenilirlik=BG, Not=f"DİKKAT: 2025 değeri, 2026 değil. Tarım Kredi Kooperatifleri liste fiyatı ('bildirildi'); kaynak: {deg}." + (" CAN için 'ton başına' yazılmamış." if "CAN" in g_ else ""),
        **mk("bismil", "Tarım Kredi gübre fiyatları bölümü"))
for y_, v in [(2021, 8.65), (2022, 30.44), (2023, 25.10), (2024, 42.70), (2025, 54.30)]:
    add("Girdi fiyat", "Diyarbakır", İlçe_veya_alt_bölge="İl geneli (kaynak 'DİYARBAKIR' başlığı)", Yıl=y_, Girdi="Mazot (motorin)", Fiyat=v, Para_birimi="TL", Birim="TL/lt",
        Fiyat_tarihi=f"{y_} ('ortalama litre fiyatı'; tanım verilmemiş)", Güvenilirlik=BG,
        Not=f"DİKKAT: {y_} değeri, 2026 değil. Kaynakta ondalık ayırıcı nokta ('{v:.2f}'). 2004-2020 satırları ziraatodasi.gen.tr Türkiye tablosuyla aynı olduğundan tekrar girilmedi.", **mk("bismil", "Akaryakıt fiyatları tablosu"))
celiski("bismil", "Akaryakıt tablosu", 2021, "mazot_2021_portallar", "Mazot ortalama fiyatı 2021", "ziraatodasi.gen.tr (Türkiye)", 7.65, "bismilhaber.com.tr (Diyarbakır başlığı altında)", 8.65, "TL/lt",
        "Kaynak/kapsam farkı veya yazım farkı (2004-2020 satırları iki sayfada aynı)")

# --- Karekod, "Yıllara Göre Gübre Fiyatları 1964-2026: DAP, Üre ve 20.20.0" (Muharrem Eminoğlu, 2026-10-01) ---
M["karekod"] = dict(doi=None, url="https://www.karekod.org/blog/yillara-gore-gubre-fiyatlari/", baslik="Yıllara Göre Gübre Fiyatları 1964-2026: DAP, Üre ve 20.20.0",
    yazar="Muharrem Eminoğlu (karekod.org)", yil=2026,
    web=dict(Erişim_tarihi="2026-12-12 (web, editörün verdiği bağlantı)", Kaynak_lisansı="Belirtilmemiş (sayfada lisans ibaresi yok); yalnız olgusal değerler atıfla alındı",
             Doğrulama_durumu="Sayfa birebir okundu; sayfanın andığı birincil kaynaklar (TBMM tutanakları, TAGEM Gübre Sektör Politika Belgeleri, TZOB) açılıp doğrulanmadı"))
KG = "Web sitesi derlemesi (ikincil; birincil olarak TBMM, DPT, TOB TAGEM politika belgeleri ve TZOB gösterilmiş; hakemsiz)"
def kk(y_, g_, v, pb, birim, ft, sf, ek=""):
    add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi=g_, Fiyat=v, Para_birimi=pb, Birim=birim, Fiyat_tarihi=ft, Güvenilirlik=KG,
        Not=(f"DİKKAT: {y_} değeri, 2026 değil. " if y_ != 2026 else "Eylül 2026 değeri. ") + ek, **mk("karekod", sf))
for y_, a, b_, c_ in [(1964, 63, 60, 45), (1970, 60, 71, 45), (1971, 60, 71, 45), (1972, 60, 71, 45), (1973, 60, 71, 45), (1974, 188, 221, 113.6)]:
    for g_, v in (("Gübre: Amonyum sülfat", a), ("Gübre: Amonyum nitrat" + (" (kireçli)" if y_ == 1964 else " %26"), b_), ("Gübre: Süperfosfat", c_)):
        kk(y_, g_, v, "Kuruş (dönemin TL'si)", "kuruş/kg", f"{y_} (resmî perakende fiyatı)", "1964-1975 tablosu", "Dönemin para birimi; bugünkü TL ile karşılaştırılamaz.")
for g_, v in (("Gübre: DAP", 245), ("Gübre: Üre", 275)):
    kk(1975, g_, v, "Kuruş (dönemin TL'si)", "kuruş/kg", "1975 (resmî perakende fiyatı)", "1964-1975 tablosu", "Dönemin para birimi; bugünkü TL ile karşılaştırılamaz.")
GK = ["Gübre: Amonyum sülfat", "Gübre: Amonyum nitrat %26", "Gübre: Üre", "Gübre: DAP", "Gübre: 20.20.0"]
for r in [(1980, 6, 7.5, 14.5, 20, 14), (1985, 37, 44, 77, 107, 74), (1990, 250, 363, 479, 562, 431), (1995, 4170, 5245, 7175, 8730, 6570), (1998, 18750, 25750, 27500, 51500, 33500),
          (1999, 31000, 33500, 39500, 79500, 53500), (2000, 70083, 78125, 104083, 150167, 110417), (2001, None, None, 193541, 261870, 201017)]:
    for g_, v in zip(GK, r[1:]):
        if v is not None:
            kk(r[0], g_, v, "TL (eski TL, 2005 öncesi)", "TL/kg", f"{r[0]} (dönemin TL/kg fiyatı)", "1980-2001 tablosu", "Eski Türk lirası; 1 Ocak 2005'te altı sıfır atıldı, bugünkü TL ile doğrudan karşılaştırılamaz.")
GK2 = ["Gübre: Amonyum sülfat", "Gübre: CAN %26", "Gübre: Üre", "Gübre: DAP", "Gübre: 20.20.0"]
for r in [(2002, 162, 176, 237, 354, 254), (2003, 194.5, 230, 309, 388, 285), (2004, 268, 274, 346, 500, 358), (2005, 251, 294, 421, 503, 374), (2006, 257, 298, 465, 553, 399),
          (2007, 329, 350, 602, 725, 493), (2008, 564, 510, 760, 1672, 1110), (2009, 325, 436, 630, 689, 520), (2010, 387, 470, 692, 982, 660), (2011, 585, 617, 982, 1498, 1060),
          (2012, 641, 761, 1178, 1465, 1054), (2013, 623, 813, 1120, 1330, 960), (2014, 620, 879, 1159, 1568, 1062), (2015, 681, 853, 1176, 1825, 1260), (2016, 574, 676, 913, 1360, 984),
          (2017, 709, 865, 1156, 1538, 1096), (2018, 1011, 977, 1664, 2383, 1587), (2019, 1219, 1222, 2018, 2654, 1892), (2020, 1282, 1435, 2195, 2647, 1974),
          (2021, 3188, 3267, 5412, 6201, 4059), (2022, 7353, 7687, 13232, 15227, 10336), (2023, 6696, 8300, 12623, 17575, 12170)]:
    for g_, v in zip(GK2, r[1:]):
        kk(r[0], g_, v, "TL", "TL/ton", f"{r[0]} (yıllık ortalama)", "2002-2023 tablosu",
           "Sayfa: aynı yıl için farklı resmî seriler varsa daha yeni resmî politika belgesindeki değer tercih edilmiş.")
GK3 = ["Gübre: Amonyum sülfat %21", "Gübre: Amonyum nitrat %26", "Gübre: Üre", "Gübre: DAP", "Gübre: 20.20.0"]
for r in [(2024, 9419, 9753, 14631, 23520, 15193), (2025, 12393, 13617, 25655, 35583, 22574), (2026, 19282, 23040, 29158, 48356, 31279)]:
    for g_, v in zip(GK3, r[1:]):
        kk(r[0], g_, v, "TL", "TL/ton", f"{r[0]} Eylül (Türkiye ortalaması)", "2024-2026 tablosu", "Yıllık ortalama değil, Eylül ayı Türkiye ortalaması.")
for y_, g_, a, b_ in [(2002, "DAP", 389, 354), (2016, "DAP", 1471, 1360), (2020, "DAP", 4000, 2647), (2020, "Üre %45", 3600, 2195), (2008, "DAP", 1839, 1672)]:
    celiski("karekod", "2002-2023 tablosu", y_, f"gubre_{g_.split()[0].lower()}_{y_}_zo_karekod", f"{g_} fiyatı {y_}", "ziraatodasi.gen.tr (kaynak: Tarım Bakanlığı)", a,
            "karekod.org (yıllık ortalama; daha yeni resmî politika belgesi tercih edilmiş)", b_, "TL/ton", "Seri/revizyon farkı (karekod 'farklı baskılarda revizyon' notu düşüyor)",
            not_="Birincil kaynak: TOB TAGEM Gübre Sektör Politika Belgesi 2018-2022 ve 2023-2027 (karekod'un listelediği); açılıp doğrulanmadı.")
bulgu("karekod", "Giriş ve SSS bölümleri", "Web sitesi derlemesi (TBMM tutanakları, DPT, TOB, TZOB)", "Türkiye geneli fiyat serileri",
      "Sayfaya göre kimyasal gübre Türkiye'ye 1928'de ithalatla girdi, yerli üretim 1939'da başladı. 1970-1973 arası temel gübre fiyatları sabit, 1974'te sert artış. "
      "2002-2023 nominal artış (sayfanın hesabı): üre %5.226, DAP %4.865, 20.20.0 %4.691, CAN %26 %4.616, amonyum sülfat %4.033 (enflasyondan arındırılmamış). "
      "Eylül 2025-Eylül 2026 (sayfanın hesabı): amonyum nitrat %26 %69,2, amonyum sülfat %55,6, 20.20.0 %38,6, DAP %35,9, üre %13,7 artış. Amonyum sülfat 'şeker gübresi' olarak da biliniyor.",
      "%, TL/ton", sin="Hakemsiz web sitesi; oranlar sayfanın kendi hesabı (bizim hesabımız değil); birincil belgeler doğrulanmadı", yil="1928-2026", ur="Gübre (girdi)",
      not_="Birincil kaynak adayları sayfada listeli: TAGEM Gübre Sektör Politika Belgesi 2018-2022 ve 2023-2027, SBB 'Tarımda Girdi Kullanımı' (Nebi Çelik), TZOB Eylül girdi fiyat açıklamaları.")
