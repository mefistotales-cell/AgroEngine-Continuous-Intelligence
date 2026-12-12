M["sut"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB TAGEM Süt Sektör Politika Belgesi 2018-2022)",
    baslik="Süt Sektör Politika Belgesi 2018-2022", yazar="T.C. Tarım ve Orman Bakanlığı, TAGEM", yil=2018,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
SUG = "Resmî kamu yayını (ikincil; birincil TÜİK)"
m = M["sut"]
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2018, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2018, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik="Resmî kamu yayını (TOB TAGEM)",
    Not="Hakemli makale değil; resmî sektör politika belgesi. Tablo 23-26 (2018-2022 üretim ve ihtiyaç tahminleri) projeksiyon olduğundan girilmedi; dünya tabloları (Tablo 1-7, Ek Tablo 1-3) bu turda girilmedi. "
        "Editör aynı PDF'i iki kez yükledi (aynı MD5); bir kez işlendi.", **mk("sut", "Künye"))
def sutu(y_, ur_, x, birim, sf, not_=None, gv=SUG, il=TG, ilce=TGI, alan=None, alan_b=None, verim=None, verim_b=None):
    add("Üretim verim", il, İlçe_veya_alt_bölge=ilce, Yıl=y_, Ürün=ur_, Üretim=nd(x) if x is not None else None, Üretim_birimi=birim if x is not None else None,
        Alan=alan, Alan_birimi=alan_b, Verim=verim, Verim_birimi=verim_b, Güvenilirlik=gv, Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" " + not_ if not_ else ""), **mk("sut", sf))
Y8 = (2000, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)
for tur, s_ in (("Sığır", "5.280 3.998 4.361 4.761 5.431 5.607 5.609 5.560 5.432 5.969"), ("Koyun", "15.920 10.166 10.584 11.561 13.068 14.287 14.524 15.363 15.149 17.503"),
                ("Keçi", "3.793 2.427 2.581 2.968 3.502 3.943 4.400 4.578 4.555 4.964"), ("Manda", "70 38 35 40 47 52 55 63 63 69"), ("Toplam", "25.062 16.629 17.563 19.396 22.049 23.890 24.589 25.540 25.200 28.505")):
    for y_, x in zip(Y8, s_.split()):
        sutu(y_, f"Sağılan hayvan sayısı: {tur}", x, "bin baş (hayvan sayısı)", "Tablo 8, s.24")
for tur, s_ in (("İnek", "1.654 2.508 2.848 2.899 2.942 2.970 3.031 3.046 3.090 3.143"), ("Koyun", "49 78 77 77 77 77 77 77 77 76"), ("Keçi", "58 105 106 108 105 105 105 105 105 105"),
                ("Manda", "962 1.002 1.014 1.009 1.000 999 996 996 1.001 1.006")):
    for y_, x in zip(Y8, s_.split()):
        sutu(y_, f"Çiğ süt verimi: {tur}", None, None, "Tablo 10, s.26", "Kaynak TÜİK, TEPGE hesaplamaları.", verim=nd(x), verim_b="litre/baş/yıl (sağılan hayvan başına)")
for y_, v in SUTD["e4"].items():
    for i, tur in enumerate(["Toplam", "Koyun", "Kıl keçisi", "Tiftik keçisi", "İnek", "Manda"]):
        sutu(y_, f"Çiğ süt üretimi: {tur}", v[i], "ton", "Ek Tablo 4 (Tablo 9 ile 2000, 2005, 2010-2017 aynı)" if y_ in Y8 else "Ek Tablo 4")
for y_, v in SUTD["e5"].items():
    for i, tur in enumerate(["Koyun", "Kıl keçisi", "Tiftik keçisi", "Sığır", "Manda"]):
        sutu(y_, f"Canlı hayvan sayısı: {tur}", v[i], "baş (hayvan sayısı)", "Ek Tablo 5", "Ek Tablo 5'te 1963-1972 satırları iki kez basılmış; değerler aynı, bir kez girildi." if 1963 <= y_ <= 1972 else None)
for i, ur_ in enumerate(["Toplanan çiğ inek sütü", "İçme sütü", "Peynir", "Yoğurt", "Ayran", "Tereyağı", "Süt tozu"]):
    for y_, s_ in zip(range(2010, 2018), ["6.197 993 437 834 367 34 72", "7.074 1.165 519 1.007 459 38 79", "7.932 1.250 564 1.053 508 38 82", "7.939 1.298 600 1.081 506 42 79",
                                          "8.626 1.311 633 1.101 599 46 111", "8.934 1.379 666 1.123 627 52 113", "9.213 1.445 661 1.174 685 58 124", "9.112 1.549 690 1.172 717 59 133"]):
        sutu(y_, ur_ if i == 0 else f"Süt ürünü üretimi: {ur_}", s_.split()[i], "bin ton", "Tablo 12, s.27")
for y_, s_ in zip(Y8, ["1.817 1.504", "2.028 1.355", "3.537 2.310", "3.898 2.837", "4.393 3.065", "5.195 3.062", "5.658 3.782", "5.433 3.764", "5.900 4.214", "6.255 5.061"]):
    a, b = s_.split()
    sutu(y_, "Karma yem üretimi: süt yemi", a, "bin ton", "Tablo 18, s.33", gv="Resmî kamu yayını (ikincil; birincil TÜRKİYEMBİR)")
    sutu(y_, "Karma yem üretimi: besi yemi", b, "bin ton", "Tablo 18, s.33", gv="Resmî kamu yayını (ikincil; birincil TÜRKİYEMBİR)")
for ulke, s_ in (("AB", "0,30 0,36 0,41 0,48 0,43 0,49 0,49 0,34 0,32 0,42"), ("ABD", "0,27 0,33 0,36 0,44 0,41 0,41 0,53 0,38 0,36 0,39"), ("Türkiye", "0,21 0,33 0,50 0,42 0,46 0,50 0,49 0,42 0,38 0,36")):
    for y_, x in zip((2002,) + Y8[1:], s_.split()):
        if ulke == "Türkiye":
            add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Çiğ inek sütü", Pazar="Üretici fiyatı", Fiyat=num_(x), Para_birimi="USD", Birim="USD/kg",
                Güvenilirlik="Resmî kamu yayını (ikincil; birincil USK)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("sut", "Tablo 11, s.26"))
        else:
            tr = "0,21 0,33 0,50 0,42 0,46 0,50 0,49 0,42 0,38 0,36".split()[list((2002,) + Y8[1:]).index(y_)]
            kiyas("sut", "Tablo 11, s.26", y_, "Çiğ süt üretici fiyatı", num_(tr), ulke, num_(x), "USD/kg",
                  not_=f"DİKKAT: {y_} değeri, 2026 değil. Kaynak dairy.ahdb.org.uk / nass.usda.gov / USK.")
Y19 = (2000, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016)
for kal, s_, ur_ in (("Çiğ süt üretici fiyatı", "0,22 0,63 0,91 0,80 0,89 0,93 1,04 1,16 1,15", "Çiğ inek sütü"), ("Et fiyatı", "2,81 8,19 15,36 14,6 15,37 16,19 18,07 22,67 24,22", "Kırmızı et (sığır)")):
    for y_, x in zip(Y19, s_.split()):
        add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Pazar=kal, Fiyat=num_(x), Para_birimi="TL", Birim="TL/kg", Güvenilirlik="Resmî kamu yayını (TOB TAGEM; alt kaynak tabloda belirtilmemiş)",
            Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" 2000 değerinin YTL'ye çevrilmiş olup olmadığı belirtilmemiş." if y_ == 2000 else "") + (" Tablo dipnotu (*/**) metne aktarılmamış." if y_ == 2016 else ""),
            **mk("sut", "Tablo 19, s.33"))
for gir, s_ in (("Süt yemi", "0,97 0,31 0,49 0,61 0,71 0,73 0,76 0,78 0,84"), ("Besi yemi", "0,93 0,3 0,47 0,58 0,65 0,71 0,74 0,75 0,8")):
    for y_, x in zip(Y19, s_.split()):
        add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi=gir, Fiyat=num_(x), Para_birimi="TL", Birim="TL/kg", Fiyat_tarihi=str(y_), Güvenilirlik="Resmî kamu yayını (TOB TAGEM)",
            Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" 2000 değeri (0,97 / 0,93) 2005 değerinden (0,31 / 0,3) yüksek; birim veya para birimi farkı olabilir, belgedeki gibi bırakıldı." if y_ == 2000 else ""),
            **mk("sut", "Tablo 19, s.33"))
add("Hayvancılık maliyet", TG, İlçe_veya_alt_bölge=TGI, Yıl=2013, Tür="Sığır", Üretim_sistemi="Süt", Toplam_maliyet=0.90, Para_birimi="TL/kg (çiğ süt)", Güvenilirlik="Resmî kamu yayını (ikincil; birincil USK, Grafik 1)",
    Not="DİKKAT: 2013 değeri, 2026 değil. Metin: '2013 yılında 0,90 TL/Kg olan çiğ süt maliyeti'. Kalem kırılımı yok.", **mk("sut", "s.31 metin (Grafik 1)"))
add("Hayvancılık maliyet", TG, İlçe_veya_alt_bölge=TGI, Yıl=2017, Tür="Sığır", Üretim_sistemi="Süt", Toplam_maliyet=1.13, Para_birimi="TL/kg (çiğ süt)", Güvenilirlik="Resmî kamu yayını (ikincil; birincil USK, Grafik 1)",
    Not="DİKKAT: 2017 değeri, 2026 değil. Metin: '2017 yılında %25,6 artışla 1,13 TL/Kg'. Kalem kırılımı yok.", **mk("sut", "s.31 metin (Grafik 1)"))
UL13 = ["Katar", "Irak", "Libya", "KKTC", "Moritanya", "Suriye", "Gürcistan", "Azerbaycan", "Afganistan", "Türkmenistan", "Diğer", "Dünya"]
T13 = ["2 16 7 5 4 3 3 8 4 22.296", "0 2.602 3.189 4.132 5.960 8.722 11.432 7.570 8.593 9.381", "0 0 173 8.511 8.434 1.075 781 2.179 4.838 3.071", "26 298 450 1.249 1.024 1.365 1.080 1.382 1.554 1.666",
       "0 0 0 345 166 502 1.039 561 671 941", "0 0 24 32 145 181 145 727 394 512", "3 22 8 41 76 126 190 193 208 475", "2 225 640 821 1.049 741 939 705 493 326",
       "0 23 3 18 64 210 142 37 55 296", "6 79 221 263 404 450 632 509 448 255", "201 1.649 1.672 2.069 6.770 4.440 2.913 1.170 1.649 1.423", "239 4.914 6.387 17.486 24.095 17.813 19.296 15.041 18.909 40.642"]
for u, s_ in zip(UL13, T13):
    for y_, x in zip(Y8, s_.split()):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Süt (içme sütü / çiğ süt; GTİP belirtilmemiş)", HS_kodu="belirtilmemiş (muhtemelen 0401; varsayılmadı)", Partner_ülke=u, Akış="İhracat",
            Miktar=nd(x), Birim="ton", Güvenilirlik=SUG, Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" 'Dünya' tablodaki 'Toplam' satırıdır." if u == "Dünya" else ""), **mk("sut", "Tablo 13, s.28"))
for y_, v in SUTD["e6"].items():
    for akis, mq, d in (("İhracat", v[0], v[2]), ("İthalat", v[1], v[3])):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Süt (GTİP belirtilmemiş)", HS_kodu="belirtilmemiş", Partner_ülke="Dünya", Akış=akis, Miktar=nd(mq), Birim="kg", Değer=nd(d), Para_birimi="USD",
            Güvenilirlik=SUG, Not=f"DİKKAT: {y_} değeri, 2026 değil. Birim kg (Tablo 13 ton)." , **mk("sut", "Ek Tablo 6, s.88"))
for akis, sf, urs, rows in (("İhracat", "Tablo 14, s.28", ["Peynir", "Peynir altı suyu", "Dondurma", "Süt tozu", "Yoğurt, ayran, kefir", "Tereyağı", "Süt ürünleri toplam"],
                              ["4.751 298 1.624 292 237 96 7.298", "13.484 11.672 4.018 686 2.282 100 32.241", "26.782 9.589 10.915 924 11.988 273 60.471", "30.525 14.643 12.059 10.030 10.411 637 78.306",
                               "35.154 18.838 15.158 1.319 8.625 381 79.475", "39.760 32.974 16.091 4.652 8.938 509 102.925", "43.167 41.208 14.336 14.080 4.382 418 117.592", "41.398 24.057 16.665 8.279 7.446 371 98.217",
                               "45.618 33.737 15.795 56.378 6.217 334 158.079", "48.194 42.721 14.799 32.677 11.439 1.167 150.997"]),
                             ("İthalat", "Tablo 15, s.29", ["Peynir", "Tereyağı", "Süt tozu", "Yoğurt, ayran, kefir", "Peynir altı suyu", "Dondurma", "Süt ürünleri toplam"],
                              ["5.723 3.865 7.216 98 1.365 56 18.324", "5.228 6.193 9.703 260 391 784 22.559", "5.204 11.998 12.462 43 377 1.503 31.587", "5.948 10.666 2.683 46 227 1.554 21.124",
                               "6.901 15.950 73 81 267 752 24.024", "8.011 19.977 43 250 388 779 29.449", "9.554 22.481 82 1.534 1.128 1.068 35.846", "10.923 20.060 106 529 1.156 1.878 34.653",
                               "10.590 13.883 180 51 868 827 26.399", "9.342 9.794 94 109 582 395 20.316"])):
    for y_, r in zip(Y8, rows):
        for ur_, x in zip(urs, r.split()):
            add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, HS_kodu="belirtilmemiş", Partner_ülke="Dünya", Akış=akis, Miktar=nd(x), Birim="ton", Güvenilirlik=SUG,
                Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("sut", sf))
bulgu("sut", "Tablo 16-17, s.30-31 ve metin", "TÜİK/TEPGE ve TOB idari kayıt", "Türkiye süt sığırcılığı", "Kişi başı çiğ süt üretimi (kg; 2000, 2005, 2010-2017): 151, 161, 184, 201, 230, 238, 241, 239, 234, 257. "
      "Süt sığırcılığı işletmeleri (sığır sayısı grubu: 2015 işletme/%; 2016 işletme/%): 1-5 837.246/61,12, 689.971/58; 6-9 287.599/20,99, 225.717/19; 10-19 175.795/12,83, 165.040/13,9; 20-49 53.845/3,93, 87.407/7,3; "
      "50-99 11.511/0,84, 16.551/1,4; 100-199 2.701/0,20, 3.778/0,3; 200+ 1.174/0,09, 1.161/0,09; toplam 1.369.871 / 1.189.625. 10.10.2015 itibarıyla 6.684 onaylı süt işletmesi (toplama merkezleri dahil); 2016 süt işleme tesisi 1.669. "
      "2011 sağılan sığırların %39,2'si kültür, %41,2'si melez, %19,5'i yerli ırk.", "kg/kişi, adet, %", yil="2000-2017", ur="Süt (inek ağırlıklı)", not_="DİKKAT: 2000-2017 değerleri, 2026 değil.")
SIL = "; ".join(f"{k} {v[0]} tesis / {v[1]} t/yıl" for k, v in SUTD["il"].items())
bulgu("sut", "Ek Tablo 7, s.89-92", "İdari kayıt (2016)", "81 il süt işleme tesisleri", "İllere göre süt işleme tesisi sayısı ve yıllık işleme kapasitesi (2016) — " + SIL + ". Tablo toplamı 1.669 tesis / 70.033.911 t/yıl.",
      "adet, ton/yıl", yil=2016, ur="Süt işleme", sin="Bazı il kapasiteleri (Kırklareli 10.769.727, Ankara 9.561.358, Zonguldak 9.542.560, Samsun 7.919.953 t/yıl) çok yüksek; proje kapasitesi olabilir, belgedeki gibi bırakıldı",
      not_="DİKKAT: 2016 değeri, 2026 değil. İl satırlarının kapasite toplamı tablo toplamından 11 ton farklı (70.033.922); tesis sayıları toplamı tutuyor.")
bulgu("sut", "Tablo 22, s.42", "İdari kayıt (2015)", "Türkiye süt üretici örgütleri", "1163 sayılı kanun: KöyKoop 20 bağlı koop./1.874 üye; HayKoop 33/1.988; OrKoop 27/2.437; TüskoopBir 13/1.169; Tarkoop 13/880. 5996 sayılı kanun ıslah birlikleri: damızlık sığır 81, damızlık koyun-keçi 80, damızlık manda 20 (üye sayısı '-'). "
      "5200 sayılı kanun: Süt Üreticileri Birliği (SÜTBİR) 308 birlik, 450.000 üye.", "adet, kişi", yil=2015, ur="Süt", not_="DİKKAT: 2015 değeri, 2026 değil.")
for prog, yat, isl, lim, sf in (("TCZB/TKK: Damızlık süt sığırı yetiştiriciliği", 100, 50, "750.000", "Tablo 20, s.34"), ("TCZB/TKK: Damızlık etçi ve kombine sığır yetiştiriciliği (750.001-5.000.000 TL)", 75, 50, "750.001-5.000.000", "Tablo 20, s.34"),
                                ("TCZB/TKK: Damızlık etçi ve kombine sığır yetiştiriciliği (5.000.001-12.500.000 TL)", 50, 25, "5.000.0001-12.500.000 (tabloda yazıldığı gibi)", "Tablo 20, s.34"),
                                ("TCZB/TKK: Yaygın hayvansal üretim", 75, 50, "200.000", "Tablo 20, s.34"), ("TCZB/TKK: Büyükbaş hayvan yetiştiriciliği", 50, 25, "3.000.000", "Tablo 20, s.34"),
                                ("TCZB/TKK: Küçükbaş hayvan yetiştiriciliği", 100, 75, "5.000.000", "Tablo 20, s.34"), ("Tarımsal amaçlı kooperatifler: Damızlık süt sığırı yetiştiriciliği", 100, 50, "7.500.000", "Tablo 21, s.35"),
                                ("Tarımsal amaçlı kooperatifler: Büyükbaş hayvan besiciliği", 75, 50, "5.000.000", "Tablo 21, s.35"), ("Tarımsal amaçlı kooperatifler: Küçükbaş hayvan besiciliği", 100, 50, "5.000.000", "Tablo 21, s.35")):
    destek("sut", sf, 2017, "Süt / hayvancılık", "Düşük faizli kredi (faiz indirim oranı): " + prog, yat, "%", "yatırım dönemi faiz indirim oranı (%)", mev="Bakanlar Kurulu Kararı 2016/9665",
           not_=f"DİKKAT: 2016/9665 kararı (kaynak Anonim 2017/d), 2026 değil. İşletme dönemi/kredisi indirim oranı %{isl}; kredi üst limiti {lim} TL.", gv="Resmî kamu yayını (TOB TAGEM)")
