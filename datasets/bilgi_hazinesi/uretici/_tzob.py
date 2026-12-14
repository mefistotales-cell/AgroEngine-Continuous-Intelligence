
# --- TZOB 2008 Yaş Sebze ve Meyve Raporu (Aralık 2008; TÜİK, FAO, AKİB, TKB verileri) ---
M["tzob2008"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TZOB, www.tzob.org.tr)", baslik="Yaş Sebze ve Meyve Raporu Aralık-2008", yazar="Türkiye Ziraat Odaları Birliği (TZOB)", yil=2008)
m = M["tzob2008"]; TZG = "Kurum raporu (TZOB; hakemsiz)"
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2008, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2008, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=LIS0,
    Geri_çekilme_durumu="Uygulanmaz (kurum raporu)", Kaynak_URL=m["url"], Belge_sayfası="Kapak, s.1-21", Erişim_tarihi=YUK, Kaynak_lisansı=LIS0, Güvenilirlik=TZG, Doğrulama_durumu=PD,
    Not="Hakemli makale değil; üretici örgütü raporu. Tablolar TÜİK, FAO, AKİB ve Tarım ve Köyişleri Bakanlığı'ndan aktarılmış (ikincil).")
T2_ = [("Yumuşak çekirdekliler", 2513450, 3046300, 2442778, 2925773), ("Taş çekirdekliler", 2931900, 3260500, 3462767, 3038999), ("Turunçgiller", 2707500, 2913000, 3220435, 2988664),
       ("Sert kabuklular", 592000, 835000, 997713, 881841), ("Üzümsü meyveler", 4220600, 4660675, 4866977, 4484667), ("Toplam meyve", 12965450, 14715475, 14990670, 14319944),
       ("Yaprağı yenen sebzeler", 1685550, 1781850, 1807657, 1679042), ("Meyvesi yenen sebzeler", 19769000, 20776500, 20419952, 20099626), ("Baklagil sebzeleri", 756000, 793500, 774030, 723795),
       ("Soğansı, yumru, kök sebzeler (patates ve yer elması dahil)", 7787060, 7056367, 7056114, 7212354), ("Diğer sebzeler", 142012, 154012, 191405, 207204),
       ("Toplam sebze", 30139622, 30562229, 30249158, 29922021), ("Yaş sebze ve meyve genel toplam", 43105072, 45277704, 45239828, 44241965)]
for r in T2_:
    for y_, v in zip((2004, 2005, 2006, 2007), r[1:]):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=r[0], Üretim=v, Üretim_birimi="ton", Güvenilirlik="Kurum raporu (ikincil; birincil TÜİK)",
            Not=f"DİKKAT: {y_} değeri, 2026 değil. Ürün grubu toplamı.", **mk("tzob2008", "Tablo 2, s.2"))
T3M = [("Üzüm", 3612781, "25,2"), ("Elma", 2457845, "17,2"), ("Portakal", 1426965, "10,0"), ("Zeytin", 1075854, "7,5"), ("Mandalina", 744339, "5,2"), ("Limon", 651767, "4,6"),
       ("Kayısı", 557572, "3,9"), ("Şeftali", 539435, "3,8"), ("Fındık", 530000, "3,7"), ("Kiraz", 398141, "2,8"), ("Armut", 356281, "2,5"), ("Çilek", 250316, "1,7"), ("Erik", 240874, "1,7"),
       ("İncir", 210152, "1,5"), ("Muz", 189107, "1,3"), ("Vişne", 180917, "1,3"), ("Ceviz", 172572, "1,2"), ("Greyfurt", 162621, "1,1"), ("Nar", 106560, "0,7"), ("Ayva", 95015, "0,7"),
       ("Antep fıstığı", 73416, "0,5"), ("Dut", 61665, "0,4"), ("Kestane", 55100, "0,4"), ("Badem", 50753, "0,4"), ("Zerdali", 32160, "0,2"), ("Trabzon hurması", 23713, "0,2"),
       ("Kivi", 15242, "0,1"), ("Yenidünya (Malta eriği)", 12415, "0,1"), ("Keçiboynuzu", 12097, "0,1"), ("Kızılcık", 9722, "0,1"), ("İğde", 4324, "0,0"), ("Muşmula", 4217, "0,0"),
       ("Turunç", 2972, "0,0"), ("Ahududu", 2103, "0,0"), ("Avakado", 931, "0,0")]
T3S = [("Domates", 9945043, "33,2"), ("Patates", 4246207, "14,2"), ("Karpuz", 3796680, "12,7"), ("Soğan (kuru)", 1859442, "6,2"), ("Hıyar", 1674580, "5,6"), ("Kavun", 1661130, "5,6"),
       ("Patlıcan", 863737, "2,9"), ("Biber (sivri)", 727190, "2,4"), ("Biber (salçalık)", 674788, "2,3"), ("Havuç", 641953, "2,1"), ("Fasulye", 519968, "1,7"), ("Lahana (baş)", 464645, "1,6"),
       ("Biber (dolmalık)", 357246, "1,2"), ("Kabak (sakız)", 267142, "0,9"), ("Pırasa", 256397, "0,9"), ("Ispanak", 235731, "0,8"), ("Marul (göbekli)", 226723, "0,8"), ("Soğan (taze)", 185140, "0,6"),
       ("Marul (kıvırcık)", 140808, "0,5"), ("Turp (kırmızı)", 138615, "0,5"), ("Karnıbahar", 135145, "0,5"), ("Lahana (kırmızı)", 101649, "0,3"), ("Bezelye", 87743, "0,3"),
       ("Lahana (yaprak)", 79990, "0,3"), ("Sarımsak (kuru)", 74290, "0,2"), ("Balkabağı", 70740, "0,2"), ("Marul (aysberg)", 60528, "0,2"), ("Barbunya", 58710, "0,2"), ("Maydanoz", 48972, "0,2"),
       ("Bakla", 43273, "0,1"), ("Bamya", 36992, "0,1"), ("Enginar", 33807, "0,1"), ("Kabak (çerezlik)", 31262, "0,1"), ("Acur", 24358, "0,1"), ("Sarımsak (taze)", 23905, "0,1"),
       ("Mantar (kültür)", 23426, "0,1"), ("Brokoli", 17360, "0,1"), ("Turp (bayır)", 17196, "0,1"), ("Kereviz (kök)", 15348, "0,1"), ("Börülce", 14101, "0,0"), ("Nane", 9376, "0,0"),
       ("Pancar (kırmızı)", 8564, "0,0"), ("Pazı", 6497, "0,0"), ("Semizotu", 3311, "0,0"), ("Dereotu", 2637, "0,0"), ("Roka", 2557, "0,0"), ("Kereviz (sap)", 2068, "0,0"), ("Tere", 1952, "0,0"),
       ("Şalgam", 1628, "0,0"), ("Lahana (Brüksel)", 1394, "0,0"), ("Yerelması", 66, "0,0"), ("Kuşkonmaz", 11, "0,0")]
for grp, rows in (("meyve", T3M), ("sebze", T3S)):
    for ur_, v, pay in rows:
        ek = " Kaynakta binlik ayırıcısız '4246207' yazıyor." if ur_ == "Patates" else ""
        ek += " Kaynakta 'Marum (Aysberg)' yazıyor." if ur_ == "Marul (aysberg)" else ""
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=2007, Ürün=ur_, Üretim=v, Üretim_birimi="ton", Güvenilirlik="Kurum raporu (ikincil; birincil TÜİK)",
            Not=f"DİKKAT: 2007 değeri, 2026 değil. Toplam {grp} üretimindeki payı (kaynaktaki gibi) %{pay}.{ek}", **mk("tzob2008", "Tablo 3, s.3"))
YIL4 = (1998, 1999, 2000, 2001, 2002, 2003, 2004, 2005, 2006, 2007)
T4_ = [("Üzüm", 3600, 3400, 3600, 3250, 3500, 3650, 3500, 3850, 4000, 3613), ("Elma", 2450, 2500, 2400, 2450, 2200, 2600, 2100, 2570, 2002, 2458),
       ("Portakal", 970, 1100, 1070, 1250, 1250, 1250, 1300, 1445, 1536, 1427), ("Mandarin", 480, 500, 560, 580, 590, 550, 670, 715, 791, 744),
       ("Limon", 390, 520, 460, 510, 525, 550, 600, 600, 710, 652), ("Şeftali", 410, 400, 430, 460, 455, 460, 372, 510, 553, 539), ("Armut", 360, 360, 380, 360, 340, 370, 320, 360, 318, 357),
       ("Kayısı", 490, 335, 530, 470, 315, 440, 320, 860, 460, 558), ("İncir", 255, 275, 240, 235, 250, 280, 275, 285, 290, 210), ("Kiraz", 195, 250, 230, 250, 210, 265, 245, 280, 310, 398),
       ("Greyfurt", 100, 140, 130, 135, 125, 135, 135, 150, 180, 162), ("Karpuz, kavun", 5815, 5725, 5805, 6350, 6395, 5950, 5575, 5795, 5571, 5458),
       ("Domates", 8290, 8956, 8890, 8425, 9450, 9820, 9440, 10050, 9855, 9945), ("Patates", 5250, 6000, 5370, 5000, 5200, 5300, 4800, 4200, 4397, 4206),
       ("Kuru soğan", 2270, 2500, 2200, 2150, 2050, 1750, 2040, 2070, 1765, 1859), ("Hıyar", 1475, 1650, 1825, 1740, 1670, 1780, 1725, 1745, 1800, 1675),
       ("Biber", 1400, 1462, 1480, 1560, 1750, 1790, 1700, 1829, 1842, 1759), ("Patlıcan", 915, 976, 924, 945, 955, 935, 900, 930, 924, 864),
       ("Taze fasulye", 455, 471, 514, 490, 515, 545, 582, 555, 564, 520), ("Havuç", 232, 239, 235, 230, 235, 405, 438, 388, 395, 642)]
for r in T4_:
    for y_, v in zip(YIL4, r[1:]):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=r[0], Üretim=v, Üretim_birimi="'Ton' (tablo başlığı; değerler bin ton ölçeğinde görünüyor)", Güvenilirlik="Kurum raporu (ikincil; birincil TÜİK)",
            Not=f"DİKKAT: {y_} değeri, 2026 değil. Tablo 4 başlığı 'Ton' diyor ama değerler Tablo 3 ile karşılaştırınca bin ton ölçeğinde (ör. Üzüm 2007: Tablo 4 '3.613', Tablo 3 '3.612.781'). Değer tablodaki gibi girildi, dönüştürülmedi.",
            **mk("tzob2008", "Tablo 4, s.4"))
celiski("tzob2008", "Tablo 3 s.3 ve Tablo 4 s.4", 2007, "tzob2008_tablo4_birim", "Tablo 4 üretim birimi", "Tablo 4 başlığı ('Ton'), Üzüm 2007", 3613, "Tablo 3, Üzüm 2007", 3612781, "ton",
        "Birim yazım hatası olasılığı (bin ton)", not_="Tablo 4'ün tüm değerleri 'Ton' başlığıyla girildi; editör birimi netleştirmeli.")
celiski("tzob2008", "Tablo 3 s.3 ve Tablo 4 s.4", 2007, "tzob2008_patates_2007", "Patates üretimi 2007", "Tablo 3", 4246207, "Tablo 4 ('Ton' başlıklı)", 4206, "ton / tablo başlığı",
        "Aynı raporda iki tabloda farklı değer (bin ton varsayılsa bile 4.246 ≠ 4.206)")
for y_, se, me, to in [(2000, 748125979, 472600919, 1220726898), (2001, 779358331, 474081000, 1253439331), (2002, 812257295, 484134641, 1296391936), (2003, 841460320, 490300185, 1331760505),
                       (2004, 873417121, 511513857, 1384930978), (2005, 891182896, 516623229, 1407806125), (2006, 889742585, 496351369, 1386093954), (2007, 893432504, 499711349, 1393143853)]:
    tr_ = dict(zip((2004, 2005, 2006, 2007), T2_[-1][1:])).get(y_)
    kiyas("tzob2008", "Tablo 1 s.1; Tablo 2 s.2", y_, "Yaş sebze ve meyve toplam üretimi", tr_, "Dünya", to, "ton (Tablo 1 başlığında 'Mt' yazıyor, değerler tonla uyumlu)",
          yfark="Türkiye TÜİK, Dünya FAO" if tr_ else None, uy="Aynı rapor, farklı birincil kaynak",
          not_=f"DİKKAT: {y_} değeri, 2026 değil. Dünya sebze {se}, meyve {me} (Tablo 1, FAO)." + ("" if tr_ else " Türkiye değeri raporda bu yıl için yok."))
for y_, sm, sd, mm, md, tm, td in [(2005, 563070, 272988, 1238631, 694368, 1801700, 967356), (2006, 694768, 340828, 1414805, 810336, 2109572, 1151164),
                                   (2007, 1007837, 553063, 1186777, 918520, 2194614, 1471583)]:
    for ur_, mq, dg in (("Yaş sebze (toplam)", sm, sd), ("Yaş meyve (toplam)", mm, md), ("Yaş sebze ve meyve (toplam)", tm, td)):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Partner_ülke="Dünya", Akış="İhracat", Miktar=mq, Birim="ton", Değer=dg, Para_birimi="USD (bin)",
            Güvenilirlik="Kurum raporu (ikincil; birincil AKİB)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("tzob2008", "Tablo 5, s.5"))
for y_, su, si, pu, pi in [(1995, 1252, 316, 15312, 5646), (2000, 855, 1140, 23275, 15524), (2001, 1048, 883, 17669, 3126), (2002, 1249, 1148, 21375, 14147), (2003, 992, 764, 27885, 7570),
                           (2004, 1412, 2034, 38518, 8580), (2005, 1942, 1691, 63901, 9712), (2006, 2524, 3452, 93337, 17893)]:
    for ur_, u_, i_ in (("Sebze tohumluğu", su, si), ("Patates tohumluğu", pu, pi)):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Üretim=u_, Üretim_birimi="ton", Güvenilirlik="Kurum raporu (ikincil; birincil Tarım ve Köyişleri Bakanlığı)",
            Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" Kaynakta ithalat '1148' binlik ayırıcısız." if y_ == 2002 and ur_.startswith("Sebze") else ""), **mk("tzob2008", "Tablo 6, s.6"))
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Partner_ülke="Dünya", Akış="İthalat", Miktar=i_, Birim="ton",
            Güvenilirlik="Kurum raporu (ikincil; birincil Tarım ve Köyişleri Bakanlığı)", Not=f"DİKKAT: {y_} değeri, 2026 değil. Değer (USD) kaynakta yok.", **mk("tzob2008", "Tablo 6, s.6"))
SF = "Sertifikalı fidan ile bahçe tesisi desteği"
for y_, mev, ur_, tut, uyg in [
        (2005, "Tebliğ 2005/20", "Yarı bodur kiraz, bodur elma, bodur armut fidanı", 160, "Meyve/asma için en az 5 da kapama bağ-bahçe; çilek için en az 3 da"),
        (2005, "Tebliğ 2005/20", "Bağ, üzümsü meyveler, çilek ve yarı bodur elma fidanı", 100, "Meyve/asma için en az 5 da kapama bağ-bahçe; çilek için en az 3 da"),
        (2005, "Tebliğ 2005/20", "Diğer meyve türleri", 30, "Meyve/asma için en az 5 da kapama bağ-bahçe; çilek için en az 3 da"),
        (2006, "Tebliğ 2006/19", "Virüsten ari meyve fidanı", 300, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2006, "Tebliğ 2006/19", "Zeytin, narenciye, nar, kivi, badem, ceviz", 250, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2006, "Tebliğ 2006/19", "Diğer meyve türleri ve bağ tesisi", 200, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2007, "Tebliğ 2007/15", "Zeytin (gemlik çeşidi)", 45, "Bakanlıkça belirlenen tür ve çeşitler"),
        (2007, "Tebliğ 2007/15", "Sertifikalı antep fıstığı anacı", 50, "Bakanlıkça belirlenen tür ve çeşitler"),
        (2008, "Tebliğ 2008/40", "Virüsten ari meyve fidanı", 200, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2008, "Tebliğ 2008/40", "Narenciye, yarı bodur ve tam bodur meyve fidanı; narenciyede aşılama ile çeşit değiştirme", 150, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2008, "Tebliğ 2008/40", "Diğer meyve türleri ve bağ tesisi", 120, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2008, "Tebliğ 2008/40", "Zeytin fidanı", 100, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2008, "Tebliğ 2008/40", "Zeytin (gemlik çeşidi)", 40, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da"),
        (2008, "Tebliğ 2008/40", "Sertifikalı antep fıstığı anacı", 30, "Bodur/yarı bodur en az 5 da; diğer meyve ve asma en az 10 da; çilek en az 3 da")]:
    ek = " Kaynakta 2008/40 için birim yalnız 'zeytin fidanı ile bahçe tesisi için 100' diye yazıyor (YTL/da yazılmamış, cümlenin bağlamından)." if tut == 100 else ""
    destek("tzob2008", "s.7-8 metin", y_, ur_, SF, tut, "YTL", "YTL/da", uyg=uyg, mev=mev, gv=TZG,
           not_=f"DİKKAT: {y_} değeri, 2026 değil. TZOB raporunun aktardığı tebliğ tutarı; Resmî Gazete'den doğrulanmadı.{ek} Rapor: 2008/40 ile bir önceki tebliğe göre tutarlarda 'türlere göre %60-%11'e varan' düşüş.")
bulgu("tzob2008", "s.1-6 metin", "Kurum raporu; ikincil veri derlemesi ve TZOB değerlendirmesi", "Türkiye geneli (TÜİK, FAO, AKİB, TKB verileri)",
      "Dünya yaş sebze-meyve üretiminde önde gelenler (2007): Çin %39, AB %8,9, Hindistan %8,9, ABD %4,5, Brezilya %3,3, Türkiye %2,6, İran %2; Türkiye üretimi AB'nin yaklaşık üçte biri. "
      "2006 TÜİK: ~26 milyon ha tarım alanının %3,3'ü sebze, %6'sı meyve, %2'si bağ, %2,8'i zeytin; bitkisel üretim miktarında sebze %32,5, meyve %15,6. "
      "Sebze tarımında son 20 yılda ekim alanı %35, üretim %88, verim %39 arttı (Şeniz vd.). 2007 kuraklığı: TZOB tahminiyle tarıma zarar 5 milyar YTL, tarımda %7,3 küçülme, yaş sebze-meyve üretiminde %2,2 gerileme. "
      "Üretimin yaklaşık %5'i ihraç ediliyor. 2007 ihracat pazarları: Rusya %34, Almanya %11, Romanya %9, Ukrayna %7, Suudi Arabistan %5, Bulgaristan, Hollanda, Polonya, İngiltere %3'er (AKİB 2007). "
      "Ürünlere göre 2007 ihracat payları: domates %22, limon %13, mandarin %11, kiraz-vişne %10, üzüm %9, portakal %6, greyfurt %5, biber %5 (kaynaktaki listede bazı ürünler iki kez farklı oranla geçiyor). "
      "Rusya 7 Haziran 2008'de zirai ilaç kalıntısı gerekçesiyle domates, patlıcan, patates, üzüm, limon ithalatını durdurdu; iç piyasada domates 2 kuruşa kadar geriledi. "
      "Tohumluğun verim artışındaki payı ortalama ~%25 (bazen %40); örtü altı sebze tohumlarının tamamına yakını hibrit, büyük ölçüde İsrail, Hollanda, ABD, Fransa'dan ithal; ~30 yerli F1 hibrit çeşidin kullanım payı ~%2.",
      "%, ton, YTL", sin="Kurum raporu (hakemsiz); bazı oranlar TZOB tahmini; 2008 öncesi veriler", yil="2006-2008", ur="Yaş sebze ve meyve",
      not_="DİKKAT: 2006-2008 dönemi, 2026 değil.")
bulgu("tzob2008", "s.9-17 metin", "Kurum raporu; mevzuat ve kamu araştırmalarının aktarımı", "Türkiye geneli",
      "Seralar açıkta yetiştiriciliğe göre 2-5 kat fazla ürün. TKB TÜGEM araştırmasına göre elektrikle ısıtılan seralarda elektrik gideri toplam ürün maliyetinin %50'sine kadar çıkıyor; sebze üretiminde bir fide için toplam maliyetin %24'ü LPG ile ısıtma gideri. "
      "AB'de kullanılmayan, Türkiye'de ruhsatlı 135 bitki koruma aktif maddesinden 75'i 1 Ocak 2009'dan itibaren yasak; 2009 sonunda 6, 2010 sonunda 54 madde daha yasaklanacak. "
      "Püskürtülen ilacın ~%50-80'i hedefe ulaşmıyor. 2007 Pestisit Kalıntı Denetim ve İzleme Programı: 15.921 numune, limit üstü kalıntı oranı %1,7 (AB'de %4-6 olduğu belirtiliyor). "
      "Kumluca (Antalya) ilaç kalıntısı projesi (23.08.2003 protokol): kontrollü üretim alanı 250 da'dan 1500 da'a çıktı, kalıntı bulunmadı. "
      "Organik tarım alanı payı 2006'da (geçiş dahil) %0,7; Organik Tarım Strateji Belgesi hedefi 2013'te %3; organik ürün sayısı ilk yıllarda 8, 2007'de 200'ü aştı. "
      "Hal kesintileri: %8 komisyon, komisyonun KDV'si (1,44), belediye payı hal içi %2 / hal dışı %15, stopaj hal içi %2 / hal dışı %4, Bağ-Kur %1, diğer masraflar için %5. "
      "Hal kanunu tasarısı: doğrudan üreticiden alınan mal için belediye rüsumu %15'ten %2'ye, halde satılanda %1; semt pazarının en az %10'u üreticiye. "
      "AB'de sebze-meyve üretiminin ~%40'ı ~1400 üretici örgütüyle pazarlanıyor (Belçika ve Hollanda ~%70, İspanya %50, Fransa %55, İtalya %30; TKB).",
      "%, adet, da", sin="Kurum raporu (hakemsiz); aktarılan araştırmaların künyesi verilmemiş", yil="2003-2009", ur="Yaş sebze ve meyve",
      not_="DİKKAT: 2003-2009 dönemi, 2026 değil. Mevzuat bilgisi 2008 itibarıyla; sonradan değişmiş olabilir.")
