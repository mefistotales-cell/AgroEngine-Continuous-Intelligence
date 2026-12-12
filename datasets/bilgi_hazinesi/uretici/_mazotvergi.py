
# --- Aktaş, İpek & Işık 2010, Tarım Ekonomisi Dergisi 16(1):19-24 (mazot vergi ve destekleri) ---
M["mazotvergi"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; Tarım Ekonomisi Dergisi 2010; 16(1): 19-24)",
    baslik="Türkiye'de Tarım Sektöründe Kullanılan Mazota Yönelik Vergi ve Destekler", yazar="Erkan Aktaş, Selçuk İpek, Serkan Işık", yil=2010)
m = M["mazotvergi"]
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2010, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2010, Dil="Türkçe (İngilizce özet)", Tam_metin_URL=m["url"], Lisans=LIS0,
    Geri_çekilme_durumu="Kontrol edilmedi", Kaynak_URL=m["url"], Belge_sayfası="Künye, s.19", Erişim_tarihi=YUK, Kaynak_lisansı=LIS0, Güvenilirlik=GV, Doğrulama_durumu=PD,
    Not="İkincil veriye dayalı betimsel çalışma (literatür taraması).")
C1 = {"Japonya": (21, 4, 2, 2), "İtalya": (24, 12, 8, 7), "Polonya": (68, 24, 12, 11), "Almanya": (8, 8, 8, 12), "Fransa": (16, 13, 13, 15), "İspanya": (79, 39, 27, 20),
      "ABD": (36, 40, 41, 38), "Kanada": (89, 77, 69, 72), "Brezilya": (249, 97, 80, 81), "Hindistan": (1651, 439, 171, 87), "Çin": (811, 134, 159, 150),
      "Gelişmiş ülkeler (GÜ)": (46, 37, 32, 34), "Gelişmekte olan ülkeler (GOÜ)": (560, 229, 154, 115), "Dünya": (88, 66, 57, 57)}
TRC1 = (262, 65, 40, 28)
for ul, vals in C1.items():
    for y_, tv, dv in zip((1970, 1980, 1990, 2000), TRC1, vals):
        kiyas("mazotvergi", "Çizelge 1, s.20", y_, "Traktör başına düşen tarım alanı", tv, ul, dv, "ha/traktör (çizelge başlığında 'Traktör Sayısı/Ha' yazıyor; metin 'bir traktöre düşen tarım alanı ... hektar')",
              uy="Aynı tablo, aynı kaynak (FAO 2008)", not_=f"DİKKAT: {y_} değeri, 2026 değil.")
for y_, bf, mf, par, ao in [(1975, 2.7, 2.5, "1.080000", "100.00"), (1980, 10.6, 26.0, "0.407692", "37.75"), (1985, 63.5, 165.0, "0.384848", "35.63"), (1990, 509.5, 1455.0, "0.350172", "32.42"),
                            (1995, 8745.5, 18817.0, "0.464766", "43.03"), (2000, 99750.0, 441500.0, "0.225934", "20.92"), (2005, 360000.0, 2100000.0, "0.171429", "15.87"), (2008, 0.5, 2.9, "0.171186", "15.85")]:
    pb = "YTL (2008; dipnot 1 TMO)" if y_ == 2008 else "TL (eski TL)"
    dn = f"DİKKAT: {y_} değeri, 2026 değil. Tablodaki buğday/mazot paritesi {par}, artış oranı (1975=100) {ao}." + (" 2005 değerleri eski TL ile yazılmış (YTL'ye geçiş yılı)." if y_ == 2005 else "")
    add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Buğday", Pazar="Üretici/alım fiyatı (tabloda tanım yok; kaynak TÜİK, 2008 TMO)", Fiyat=bf, Para_birimi=pb, Birim="TL/kg",
        Güvenilirlik="Hakemli makale (ikincil; birincil TÜİK, TMO)", Not=dn, **mk("mazotvergi", "Çizelge 2, s.20"))
    add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi="Mazot (motorin)", Fiyat=mf, Para_birimi=pb, Birim="TL/lt", Fiyat_tarihi=f"{y_} (tabloda ortalama/dönem belirtilmemiş)",
        Güvenilirlik="Hakemli makale (ikincil; birincil TÜİK)", Not=dn, **mk("mazotvergi", "Çizelge 2, s.20"))
for ur_, tr_, ab, aby in [("Buğday", 20.4, 3.7, 1998), ("Pamuk", 19.5, 5.9, 1997), ("Mısır", 35.0, 11.1, 1997), ("Çeltik", 32.0, 14.3, 2000)]:
    kiyas("mazotvergi", "Çizelge 3, s.21", "1999 (TR) / " + str(aby) + " (ABD)", f"{ur_}: mazotun toplam üretim masrafı içindeki payı", tr_, "ABD", ab, "%",
          yfark=f"Farklı yıllar (Türkiye 1999, ABD {aby}) ve farklı çalışmalar (TR: Yavuz vd. 2001; ABD: USDA bültenleri)", uy="Düşük (yıl ve yöntem farkı)",
          not_="DİKKAT: 2026 değil. PDF metninde pamuk '19 5', mısır '35 0' gibi ondalık işaretsiz; metin %19.5 ve %35.0 diyor.")
for ul, p in [("İngiltere", 65), ("Norveç", 52), ("İtalya", 51), ("Fransa", 53), ("Almanya", 56), ("Portekiz", 49), ("Hollanda", 50), ("İspanya", 44), ("Polonya", 50),
              ("Yunanistan", 42), ("Japonya", 30), ("ABD", 17), ("Meksika", 13)]:
    kiyas("mazotvergi", "Şekil 2, s.22", 2007, "Verginin mazot fiyatı içindeki payı", 52, ul, p, "%", uy="Aynı grafik (OECD 2008)",
          not_="DİKKAT: 2007 değeri, 2026 değil. Değerler grafik üzerindeki yüzde etiketlerinden okundu; çubuk uzunlukları (USD) okunmadı.")
for ul, v in [("Çin", 0.556), ("Romanya", 1.171), ("Rusya", 0.617), ("Arjantin", 0.614), ("Brezilya", 0.829)]:
    kiyas("mazotvergi", "s.21 metin", "2007 (TR) / 2006 (diğer)", "Mazot fiyatı", 1.795, ul, v, "ABD doları (birim hacim metinde yazılmamış; litre olduğu varsayılmadı)",
          yfark="Türkiye 2007, karşılaştırılan ülke 2006", uy="Düşük (yıl farkı)", not_="DİKKAT: 2026 değil. Metin: Türkiye 2007'de önemli tarım ülkeleri içinde en yüksek mazot fiyatı (1.795 ABD doları).")
for y_, ur_, tut, birim, uyg in [(2003, "Tüm ürünler (ÇKS kayıtlı arazi)", 3.9, "YTL/da", "Dekara ortalama 8 lt mazot kabulü"),
        (2005, "Sebze, meyve, süs bitkileri, özel çayır-mera, orman alanları", 1.5, "YTL/da", "Dekara 5 lt mazot tüketimi esas"),
        (2005, "Hububat, yem bitkileri, baklagiller, yumru bitkiler", 2.4, "YTL/da", "Dekara 8 lt mazot tüketimi esas"),
        (2005, "Yağlı tohumlu ve endüstri bitkileri", 4.5, "YTL/da", "Dekara 15 lt mazot tüketimi esas")]:
    destek("mazotvergi", "s.22 metin", y_, ur_, "Mazot desteği", tut, "YTL", birim, uyg=uyg,
           not_=f"DİKKAT: {y_} değeri, 2026 değil. Makale Dellal vd. 2007'den (TEPGE yayın no 163) aktarıyor." + (" Metin: 1 dekar için gerekli 11.2 YTL mazot bedelinin 3.9 YTL'si destek." if y_ == 2003 else " Metin: 2005'te çiftçinin kullandığı mazotun %15'i desteklendi."))
destek("mazotvergi", "s.22 metin", 2007, "Tüm ürünler (ÇKS kayıtlı, 2006 DGD alan çiftçiler)", "Mazot desteği (toplam ödeme)", 468, "YTL", "milyon YTL (toplam)",
       mev="Bakanlar Kurulu Kararı, RG 7 Ocak 2007", not_="DİKKAT: 2007 değeri, 2026 değil. 2008 desteği (BKK, RG 26 Mart 2008) metne göre '2007 yılı kadar'.")
for y_, v, ft, n_ in [(2003, 1.4, "2003 (ortalama)", "s.22 metin"), (2005, 1.950, "2005 (ortalama)", "s.22 metin"), (2007, 2.59, "2007 (fiyat; ortalama denmiyor)", "s.22 metin"),
                      (2008, 2.90, "2008 (ortalama)", "s.22 metin"), (2008, 2.3, "2008 sonu", "s.21 metin")]:
    add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi="Mazot (motorin)", Fiyat=v, Para_birimi="YTL" if y_ != 2008 or v != 2.3 else "TL", Birim="TL/lt", Fiyat_tarihi=ft,
        Güvenilirlik=GV, Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" Metin: 1998'de 118.000 TL/lt (11.8 kuruş) olan mazot 2008 sonunda 2.3 TL/lt; litre fiyatının ~%52'si vergi (Taşyürek 2007)." if v == 2.3 else ""),
        **mk("mazotvergi", n_))
celiski("mazotvergi", "s.22 metin", 2008, "mazot_2008_makale_portal", "Mazot ortalama fiyatı 2008", "Aktaş vd. 2010 (metin)", 2.90, "ziraatodasi.gen.tr tablosu", 2.82, "TL/lt",
        "Kaynak/ortalama tanımı farkı")
bulgu("mazotvergi", "s.19-23", "Betimsel literatür taraması; ikincil veriler", "Türkiye geneli",
      "2008'de tarımda mazot kullanımı 3.22 milyar litre (Enerji Bak. verisine dayanarak). 2007'de akaryakıttan alınan vergi tahmini 26 milyar TL, toplam vergi gelirinin ~%14'ü. "
      "Pompa fiyatının %50'sinden fazlası vergi (ÖTV ve KDV; ÖTV'li fiyat KDV matrahı). 2000'e kadar nispi, sonra maktu vergi. Son on yılda mazotun vergisiz fiyatı nominal 38 kat, vergiler 24 kat, toplam fiyat 20 kat arttı. "
      "OECD'de 1993-2005 ortalama enerji fiyatı artışı ABD doları bazında %5.3, Türkiye'de %55.3. Türkiye mazot fiyatında OECD'de üçüncü. "
      "1 kg buğdayla 1975'te 1.07 lt mazot alınırken 2000'lerde 0.32 lt, 2008'de 0.17 lt. Çukurova pamuk arzında mazot fiyatının kısa dönem esnekliği -0.95 (Aktaş 2006). "
      "2007'de 0.468 milyar YTL mazot desteğine karşılık tarım mazotundan ~4.2 milyar YTL vergi (1 birim desteğe ~9 birim vergi); tarım mazot bedelinin (8.0 milyar YTL) %5.8'i desteklendi. "
      "2008'de vergi ~4.8 milyar YTL, desteklenen pay %5.0, 1 birim desteğe ~10 birim vergi. 2000 itibarıyla Türkiye traktör sayısında dünyada dokuzuncu; traktör sayısı bir milyonu aştı.",
      "%, litre, YTL, kat", sin="Betimsel; oranların bir kısmı yazarların kaba hesabı ('hesaplanabilir', 'yaklaşık'); 2003-2008 dönemi", yil="1975-2008", ur="Mazot (girdi)",
      not_="DİKKAT: 1975-2008 dönemi, 2026 değil.")
