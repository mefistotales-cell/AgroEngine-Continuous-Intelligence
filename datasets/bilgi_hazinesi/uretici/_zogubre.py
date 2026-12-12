
# --- Ziraat Odası Portal (ziraatodasi.gen.tr), "Yıllara Göre Gübre ve Mazot Fiyatları 2002-2022" (yayın 2021-11-19, güncelleme 2022-01-06) ---
M["zogubre"] = dict(doi=None, url="https://ziraatodasi.gen.tr/haberler/tarim-ekonomisi/yillara-gore-gubre-ve-mazot-fiyatlari/",
    baslik="Yıllara Göre Gübre ve Mazot Fiyatları 2002-2022", yazar="Ziraat Odası Portal (özel web sitesi; resmî ziraat odası değil)", yil=2021)
def mkw(sf):
    d = mk("zogubre", sf); d.update(Erişim_tarihi="2026-12-12 (web, editörün verdiği bağlantı)", Kaynak_lisansı="Tüm hakları saklıdır (sitede yazılı); yalnız olgusal değerler atıfla alındı",
        Doğrulama_durumu="Sayfa birebir okundu; birincil Bakanlık verisi doğrulanmadı"); return d
ZG = "Web sitesi derlemesi (ikincil; sitede 'Kaynak Tarım Bakanlığı' yazıyor; hakemsiz)"
GUB = ["%21 Amonyum sülfat", "%26 CAN", "Amonyum nitrat", "Üre %45 azot", "DAP", "20.20.0"]
TG1 = [(2002, 178, 194, 212, 261, 389, 279), (2003, 214, 253, 276, 340, 427, 314), (2004, 295, 301, 332, 381, 550, 394), (2005, 276, 323, 343, 463, 553, 411),
       (2006, 283, 328, 381, 512, 608, 439), (2007, 362, 385, 451, 662, 798, 542), (2008, 620, 561, 644, 836, 1839, 1221), (2009, 358, 480, 527, 693, 758, 572),
       (2010, 382, 483, 584, 694, 1011, 679), (2011, 585, 617, 746, 982, 1498, 1060), (2012, 641, 761, 880, 1178, 1465, 1054), (2013, 623, 813, 920, 1120, 1330, 960),
       (2014, 620, 879, 980, 1159, 1568, 1062), (2015, 681, 853, 982, 1176, 1825, 1260), (2016, 644, 789, 928, 1035, 1471, 1062), (2017, 708, 855, 1220, 1156, 1538, 1096),
       (2018, 1011, 977, 1250, 1664, 2383, 1587), (2019, 1219, 1222, 1850, 2018, 2654, 1892), (2020, 1700, 1380, 3000, 3600, 4000, 2800),
       ("2021 (1. yarı)", 1800, 1480, 3000, 3800, 3700, 3600), ("2021 (2. yarı)", 9796, 11200, 10250, 12178, 14600, 8320), ("2022-1", 13780, 11300, None, 20980, 21160, 12160)]
for r in TG1:
    y_ = r[0]
    for g_, v in zip(GUB, r[1:]):
        if v is None:
            continue
        ek = " Tabloda 2008 DAP '1839', 20.20.0 '1221' binlik ayırıcısız." if y_ == 2008 and g_ in ("DAP", "20.20.0") else ""
        ek += " 2021 2. yarı değerleri 1. yarının yaklaşık 3-7 katı; kaynak açıklama yapmıyor, tabloda nasılsa öyle girildi." if y_ == "2021 (2. yarı)" else ""
        ek += " '2022-1' dönemi tabloda böyle yazılı (ay/çeyrek belirtilmemiş); Amonyum nitrat hücresi boş." if y_ == "2022-1" else ""
        add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi=f"Gübre: {g_}", Fiyat=v, Para_birimi="TL", Birim="TL/ton", Fiyat_tarihi=f"{y_} (dönem ortalaması mı dönem sonu mu belirtilmemiş)",
            Güvenilirlik=ZG, Not=f"DİKKAT: {y_} değeri, 2026 değil.{ek}", **mkw("Gübre fiyatları tablosu (Ton/TL)"))
MZ = [(2002, 1.10), (2003, 1.40), (2004, 1.58), (2005, 1.96), (2006, 2.23), (2007, 2.31), (2008, 2.82), (2009, 2.46), (2010, 2.97), (2011, 3.57), (2012, 3.93), (2013, 4.26),
      (2014, 4.36), (2015, 3.86), (2016, 3.84), (2017, 4.70), (2018, 5.80), (2019, 6.43), (2020, 5.99), (2021, 7.65)]
for y_, v in MZ:
    add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi="Mazot (motorin)", Fiyat=v, Para_birimi="TL", Birim="TL/lt", Fiyat_tarihi=f"{y_} (yıllık ortalama litre fiyatı)",
        Güvenilirlik=ZG, Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" Metinde 2019 için '6,37 lira ortalaması' yazıyor; tablo 6,43." if y_ == 2019 else "")
        + (" Yazı 2021 Şubat'ta hazırlanmış (metin: pompa fiyatı KDV dahil 6,70 TL); 2021 tablo değeri sonradan güncellenmiş olabilir." if y_ == 2021 else ""),
        **mkw("Ortalama mazot satış fiyatları tablosu"))
add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl="2021 Şubat", Girdi="Mazot (motorin), pompa satış fiyatı KDV dahil", Fiyat=6.70, Para_birimi="TL", Birim="TL/lt",
    Fiyat_tarihi="2021 Şubat (ayın günü belirtilmemiş)", Güvenilirlik=ZG, Not="DİKKAT: 2021 değeri, 2026 değil. Metin: 'Bu yazının hazırlandığı 2021 Şubat ayında ise motorin pompa satış fiyatı KDV dahil 6,70 TL'.",
    **mkw("Mazot bölümü metni"))
celiski("zogubre", "Mazot metni ve tablosu", 2019, "zogubre_mazot_2019", "Mazot ortalama fiyatı 2019", "Aynı sayfa, metin", 6.37, "Aynı sayfa, tablo", 6.43, "TL/lt",
        "Aynı kaynakta metin-tablo farkı", not_=mkw("x")["Kaynak_URL"])
celiski("zogubre", "Mazot tablosu", 2020, "mazot_2020_kaynaklar", "Mazot yıllık ortalama fiyatı 2020", "Ziraat Odası Portal tablosu", 5.99, "Pamuk derlemesi Tablo 10 (bu çalışma kitabında, 'pamuk' kaydı)", 6.07, "TL/lt",
        "Kaynak/yöntem farkı (ortalama tanımı belirtilmemiş)", not_="2012-2018 değerleri de iki kaynakta 0,01-0,08 TL farklı (ör. 2012: 3,93 / 4,00).")
bulgu("zogubre", "Sayfa metni", "Web sitesi derlemesi (Tarım ve Orman Bakanlığı verisine dayandığını belirtiyor)", "Türkiye geneli yıllık fiyatlar",
      "Sayfaya göre: Bakanlık 2020 verisini yayımlamadığından 2018'e kadarki verilere bakıldığında gübre fiyatlarında 'ortalama yüzde 40' artış; mazot fiyatları 'son üç yılda neredeyse yüzde 51' arttı "
      "(2016 3,84 TL, 2017 4,7 TL, 2018 5,8 TL, 2019 6,37 TL); Türkiye'de en yoğun kullanılan gübreler DAP ve üre. Fiyat dalgalanmasının en büyük etkeni olarak döviz kuru ve girdilerin büyük kısmının ithal olması gösteriliyor.",
      "%, TL/lt", sin="Hakemsiz web sitesi; oranların hesap yöntemi ve dönemi belirsiz; 'Ziraat Odası Portal' resmî bir ziraat odası değil", yil="2016-2021", ur="Gübre ve mazot (girdi)",
      not_="DİKKAT: 2026 değil. Yayın 2021-11-19, son güncelleme 2022-01-06.")
