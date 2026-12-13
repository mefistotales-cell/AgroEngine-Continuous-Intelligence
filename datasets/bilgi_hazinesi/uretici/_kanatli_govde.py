M["kanatli"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB TAGEM Kanatlı Hayvancılık Sektör Politika Belgesi 2018-2022)",
    baslik="Kanatlı Hayvancılık Sektör Politika Belgesi 2018-2022", yazar="T.C. Tarım ve Orman Bakanlığı, TAGEM", yil=2018,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
KG = "Resmî kamu yayını (ikincil; birincil TÜİK 2018a)"
m = M["kanatli"]
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2018, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2018, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik="Resmî kamu yayını (TOB TAGEM)",
    Not="Hakemli makale değil; resmî sektör politika belgesi (120 sayfa). Tablo 27-28 (2018-2022 ihtiyaç analizi) projeksiyon olduğundan girilmedi; dünya tabloları (Tablo 1-9, Ek Tablo 1-10) ve ülke kırılımlı ek tablolar (Ek Tablo 16-19) bu turda girilmedi.",
    **mk("kanatli", "Künye"))
def kud(y_, ur_, x, birim, sf, not_=None, gv=KG):
    if x == "-": return
    add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Üretim=nd(x), Üretim_birimi=birim, Güvenilirlik=gv,
        Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" " + not_ if not_ else ""), **mk("kanatli", sf))
for y_, v in KD["t10"].items():
    for i, ur_ in enumerate(["Yumurta tavuğu", "Et tavuğu", "Hindi", "Kaz", "Ördek", "Kümes hayvanları toplam"]):
        kud(y_, "Kümes hayvanı varlığı: " + ur_, v[i], "bin adet (hayvan sayısı)", "Tablo 10, s.25")
for y_, v in KD["t11"].items():
    for i, (ur_, b) in enumerate([("Kesilen tavuk sayısı", "bin adet"), ("Tavuk eti", "ton"), ("Kesilen hindi sayısı", "bin adet"), ("Hindi eti", "ton"), ("Tavuk yumurtası", "ton")]):
        kud(y_, ur_, v[i], b, "Tablo 11, s.26", "Yumurta: TÜİK standardına göre 16 adet = 1 kg." if i == 4 else None)
for y_, v in KD["ek11"].items():
    for i, (ur_, b) in enumerate([("Kümes hayvanı varlığı: tavuk ve horoz (yumurta + et tavuğu)", "bin adet (hayvan sayısı)"), ("Kümes hayvanı varlığı: hindi", "bin adet (hayvan sayısı)"), ("Tavuk yumurtası", "bin adet (yumurta)")]):
        kud(y_, ur_, v[i], b, "Ek Tablo 11", "Kaynak TÜİK 2017b İstatistik Göstergeler 1923-2011 ve TÜİK 2018a (2012-2017)." + (" 2010'dan itibaren köy tavukçuluğu yumurtası dahil değil." if i == 2 and y_ >= 2010 else ""),
            gv="Resmî kamu yayını (ikincil; birincil TÜİK)")
for y_, v in KD["ek12"].items():
    if y_ in KD["t11"]: continue
    for i, (ur_, b) in enumerate([("Kesilen tavuk sayısı", "bin adet"), ("Tavuk eti", "ton"), ("Kesilen hindi sayısı", "bin adet"), ("Hindi eti", "ton")]):
        kud(y_, ur_, v[i], b, "Ek Tablo 12", "Kaynak TÜİK 2017a.")
for y_, v in KD["t20"].items():
    kud(y_, "Mısır (kanatlı yem hammaddesi bağlamı)", v[0], "bin ton", "Tablo 20, s.37", f"Aynı tabloda mısır ithalatı {v[1]} bin ton, ithalat payı %{v[2]} (GTİP 100590000019).")
    kud(y_, "Soya fasulyesi (kanatlı yem hammaddesi bağlamı)", v[3], "bin ton", "Tablo 20, s.37", f"Aynı tabloda soya ithalatı {v[4]} bin ton, ithalat payı %{v[5]} (GTİP 120190000000).")
    for ur_, hs, mq in (("Mısır", "100590000019", v[1]), ("Soya fasulyesi", "120190000000", v[4])):
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, HS_kodu=hs, Partner_ülke="Dünya", Akış="İthalat", Miktar=nd(mq), Birim="bin ton", Güvenilirlik=KG,
            Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("kanatli", "Tablo 20, s.37"))
def ktic(y_, ur_, hs, ulke, akis, mq, birim, sf, deg=None, pb=None, not_=None):
    if mq == "-": return
    add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, HS_kodu=hs, Partner_ülke=ulke, Akış=akis, Miktar=nd(mq), Birim=birim, Değer=nd(deg) if deg else None, Para_birimi=pb,
        Güvenilirlik=KG, Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" " + not_ if not_ else ""), **mk("kanatli", sf))
for y_, v in KD["t12"].items():
    for i, (hs, ur_) in enumerate([("0207", "Kümes hayvanlarının etleri ve yenilen sakatatı"), ("0407", "Kabuklu yumurta (kuş ve kümes hayvanları)"), ("0408", "Kabuksuz yumurta ve yumurta sarısı")]):
        ktic(y_, ur_, hs, "Dünya", "İhracat", v[i], "ton", "Tablo 12, s.27", v[i + 3], "USD (bin)")
for t, sf, ur_, hs, ulk in (("t13", "Tablo 13, s.28", "Tavuk eti ve yenilen sakatatı", "0207", ["Irak", "Hong Kong", "Kongo", "Suriye", "Tacikistan", "Diğer", "Dünya"]),
                            ("t14", "Tablo 14, s.29", "Tavuk yumurtası (Gallus domesticus)", "0407", ["Irak", "Katar", "BAE", "Afganistan", "Suriye", "Diğer", "Dünya"])):
    for y_, v in KD[t].items():
        for i, u in enumerate(ulk):
            ktic(y_, ur_, hs, u, "İhracat", v[i], "ton", sf, not_="'Dünya' satırı tablodaki 'Türkiye' (toplam) sütunudur." if u == "Dünya" else None)
for y_, v in KD["ek13"].items():
    for i, ur_ in enumerate(["Tavuk eti", "Hindi eti", "Diğer kanatlı eti", "Kanatlı eti toplam"]):
        ktic(y_, ur_, "0207", "Dünya", "İhracat", v[i], "ton", "Ek Tablo 13")
for y_, v in KD["ek14"].items():
    for i, ur_ in enumerate(["Tavuk yumurtası: kuluçkalık (damızlık olmayan)", "Tavuk yumurtası: kuluçkalık damızlık", "Tavuk yumurtası: taze (diğer)", "Tavuk yumurtası toplam"]):
        ktic(y_, ur_, "0407", "Dünya", "İhracat", v[i], "ton", "Ek Tablo 14")
for y_, v in KD["ek15"].items():
    for i, ur_ in enumerate(["Tavuk yumurtası: kuluçkalık damızlık", "Tavuk yumurtası: kuluçkalık (damızlık olmayan)", "Tavuk yumurtası toplam"]):
        ktic(y_, ur_, "0407", "Dünya", "İthalat", v[i], "ton", "Ek Tablo 15", not_="İhracattan geri dönen sofralık yumurta sevkiyatları (TÜİK'te ithalat sayılan) dahil edilmemiş.")
YK = (2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)
for gir, s_ in (("Etlik piliç yemi", "489 895 1.020 1.118 1.162 1.264 1.205 1.191 1.384"), ("Yumurta tavuğu yemi", "401 664 807 855 910 1.016 1.041 1.067 1.220"),
                ("Soya (yem hammaddesi)", "- 838 1.044 1.241 1.329 1.338 1.344 1.385 1.612"), ("Mısır (yem hammaddesi)", "- 476 615 582 634 713 709 728 840")):
    for y_, x in zip(YK, s_.split()):
        if x == "-": continue
        add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Girdi=gir, Fiyat=nd(x), Para_birimi="TL", Birim="TL/ton (yıllık ortalama)", Fiyat_tarihi=str(y_),
            Güvenilirlik="Resmî kamu yayını (ikincil; birincil TÜRKİYEM-BİR 2018)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("kanatli", "Tablo 21, s.38"))
for pz, s_ in (("Üretici fiyatı", "2,36 3,99 4,08 4,65 4,85 5,31 5,08 5,37 6,04"), ("Tüketici fiyatı", "3,13 5,79 5,84 6,62 6,81 7,27 7,25 7,86 8,93")):
    for y_, x in zip(YK, s_.split()):
        add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Tavuk eti", Pazar=pz + " (yıllık ortalama)", Fiyat=num_(x), Para_birimi="TL", Birim="TL/kg",
            Güvenilirlik="Resmî kamu yayını (ikincil; birincil TÜİK 2018a; 2014-2016 TOB 2018a)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("kanatli", "Tablo 22, s.39"))
MY = "7,8 13,2 15,3 16,2 17,2 18,5 19,8 20,2 23,2".split(); UY = "8,6 12,6 15,9 18,5 18,5 21,1 23,0 22,1 24,0".split(); TY = "12,7 20,9 25,1 29,5 30,4 35,9 39,0 37,7 44,5".split()
for y_, mm, uu, tt in zip(YK, MY, UY, TY):
    add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Tavuk yumurtası", Pazar="Üretici fiyatı (yıllık ortalama)", Fiyat=num_(uu), Para_birimi="TRY kuruş", Birim="kuruş/adet",
        Güvenilirlik="Resmî kamu yayını (ikincil; birincil YUM-BİR 2018)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("kanatli", "Tablo 23, s.39"))
    add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Tavuk yumurtası", Pazar="Tüketici fiyatı (yıllık ortalama)", Fiyat=num_(tt), Para_birimi="TRY kuruş", Birim="kuruş/adet",
        Güvenilirlik="Resmî kamu yayını (ikincil; birincil TÜİK 2018)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("kanatli", "Tablo 23, s.39"))
    add("Hayvancılık maliyet", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Tür="Tavuk", Üretim_sistemi="Ticari yumurtacı", Toplam_maliyet=num_(mm), Satış_fiyatı=num_(uu), Para_birimi="TRY kuruş/adet (yumurta)",
        Güvenilirlik="Resmî kamu yayını (ikincil; birincil YUM-BİR 2018)", Not=f"DİKKAT: {y_} değeri, 2026 değil. Ortalama yumurta maliyeti ve üretici fiyatı; kalem kırılımı yok.", **mk("kanatli", "Tablo 23, s.39"))
add("Hayvancılık maliyet", TG, İlçe_veya_alt_bölge=TGI, Yıl=2017, Tür="Tavuk", Üretim_sistemi="Broiler (etlik piliç), civciv ve piliç", Yem=68.0, Hayvan_alımı=14.0, Enerji=4.8, Toplam_maliyet=100.0,
    Para_birimi="% (maliyet kalemi payı; tutar değil)", Güvenilirlik="Resmî kamu yayını (ikincil; birincil BESD-BİR 2017)",
    Not="DİKKAT: kaynak yılı BESD-BİR 2017, 2026 değil. Hayvan alımı = civciv. Diğer kalemler: iş gücü + bakım-onarım + aşınma payı 4,5; sağlık + dezenfeksiyon 2,7; genel idari 3,5; yakalama-yükleme-altlık 2,5 (birleşik oldukları için ilgili sütunlara yazılmadı). Tabloda toplam '100.0'.",
    **mk("kanatli", "Tablo 19, s.36"))
T16 = "; ".join(f"{y_}: yumurta {v[0]} adet, piliç eti {v[1]}, hindi eti {v[2]}, diğer {v[3]}, toplam kanatlı {v[4]} kg" for y_, v in KD["t16"].items())
bulgu("kanatli", "Tablo 15-16, s.30-31 ve metin", "TÜİK verilerinden hesaplama (belge)", "Türkiye geneli 2000-2017", "Kişi başı tüketim — " + T16 +
      ". Tavuk eti arz-kullanım 2017 (bin ton): üretim 2.137, toplam arz 2.140, ihracat 404, tüketim 1.736. Köy yumurtası dahil 2017 kişi başı 214 adet (YUM-BİR 2018). 2017'de tavuk etinin %19'u, yumurtanın %29'u ihraç edildi.",
      "adet/kişi, kg/kişi, bin ton", yil="2000-2017", ur="Kanatlı (tavuk eti, hindi eti, yumurta)", sin="2010'dan itibaren köy yumurtası dahil değil; 'diğer' 2017 için önceki yıl alınmış (BESD-BİR)",
      not_="DİKKAT: 2000-2017 değerleri, 2026 değil. Tablo 15 tüm yıllar: üretim 643/937/1.444/1.613/1.724/1.758/1.895/1.909/1.879/2.137; ihracat 10/44/138/234/300/358/397/334/314/404; tüketim 633/893/1.306/1.380/1.425/1.401/1.498/1.576/1.565/1.736 (2000, 2005, 2010-2017).")
T17 = "; ".join(f"{y_}: işletme {'/'.join(v['İşletme'])}, kümes {'/'.join(v['Kümes'])}" for y_, v in KD["t17"].items())
bulgu("kanatli", "Tablo 17, s.33 ve metin", "İdari kayıt (TOB 2017)", "Türkiye kanatlı işletmeleri 2006-2016", "İşletme ve kümes sayıları (kuluçkahane/damızlık/ticari etlik piliç/ticari yumurtacı/toplam) — " + T17 +
      ". 2018 kesimhane sayısı 64. Et tavuğunun %56'sı 5 ilde (Manisa %14, Balıkesir %12, Sakarya %12, Bolu %11, Mersin %8); yumurta tavuğu: Afyon %15, Konya %13, Manisa %11; hindi: Manisa %23, Bolu %23, İzmir %10; kaz: Kars %27, Muş %11, Ardahan %8; ördek: Balıkesir %24, Muş %8, Samsun %6 (2017, TÜİK 2018a). "
      "Beyaz et ve yumurtanın yaklaşık %85'i modern tesislerde; yumurta tavuğu damızlıklarının yaklaşık %90'ı ithal.", "adet, %", yil="2006-2017", ur="Kanatlı",
      not_="DİKKAT: 2006-2017 değerleri, 2026 değil. 2013 işletme toplamı tabloda 18.840 (bileşenlerle uyumsuz görünüyor; belgedeki gibi bırakıldı).")
bulgu("kanatli", "Tablo 24, s.41", "Fiyat paritesi (Tablo 21-22'den, belge hesabı)", "Türkiye 2010-2017", "1 kg tavuk eti (üretici fiyatı) ile alınabilen kg (2010-2017): etlik piliç yemi 4,46/4,00/4,16/4,17/4,20/4,22/4,51/4,36; soya 4,76/3,91/3,75/3,65/3,97/3,78/3,88/3,75; mısır 8,38/6,63/7,99/7,65/7,45/7,17/7,38/7,19. "
      "2017 kanatlı yemi kullanımı 8,9 milyon ton; mısır ihtiyacının %26'sı, soyanın %94'ü ithal. Yem KDV'si Şubat 2016'dan itibaren pek çok hammadde için kaldırıldı (önceden %8-18).", "kg/kg", yil="2010-2017", ur="Kanatlı (etlik piliç)",
      not_="DİKKAT: 2010-2017 değerleri, 2026 değil.")
for prog, yat, isl, lim in (("Kanatlı sektörü", 50, 25, 3000000), ("Kanatlı sektörü damızlık yetiştiriciliği", 100, 100, 7500000), ("Hindi besiciliği", 50, 75, 1000000)):
    destek("kanatli", "Tablo 25, s.41", 2017, "Kanatlı", "TCZB ve TKK düşük faizli kredi (faiz indirim oranı): " + prog, yat, "%", "yatırım dönemi faiz indirim oranı (%)", mev="Anonim 2017a (kredi kararı)",
           not_=f"DİKKAT: 2017 kaynağı, 2026 değil. İşletme dönemi/kredisi indirim oranı %{isl}; kredi üst limiti {lim} TL. Asgari kapasite: etlik piliç 10.000, yumurta tavuğu 7.500, kaz-ördek-bıldırcın 2.500, devekuşu 50 adet.",
           gv="Resmî kamu yayını (TOB TAGEM)")
for ur_, mik, baraj, oran in (("Kümes hayvanları etleri (sakatat hariç)", 430, "%41", "%14"), ("Kümes hayvanı etinden sosis vb. ve hazırlanmış/konserve ürünler", 550, "%50", "%13"), ("Yumurta", 40, "%65", "%10")):
    destek("kanatli", "Tablo 26, s.46", 2018, ur_, "İhracat iadesi yardımı", mik, "TL", "TL/ton" if ur_ != "Yumurta" else "TL/1000 adet", mev="Anonim 2018 (ihracat iadesi kararı)",
           not_=f"DİKKAT: 2018 kaynağı, 2026 değil. Miktar barajı {baraj}; azami ödeme oranı {oran}.", gv="Resmî kamu yayını (TOB TAGEM)")
celiski("kanatli", "Tablo 22 ve s.39 metin", 2017, "Tavuk eti tüketici fiyatı 2017", "TL/kg", "Tablo 22 (2017 sütunu)", "8,93", "s.39 metin ('2017 yılında 7,86 TL/kg')", "7,86", "TL/kg",
        "Metindeki 7,86 tabloda 2016 değeri; metin büyük olasılıkla bir yıl kaymış. Tablo değeri girildi.")
for y_, a, b in ((2012, "303.566", "304.528"), (2013, "363.142", "363.636"), (2014, "404.272", "404.512"), (2015, "337.718", "338.123"), (2016, "318.749", "319.042")):
    celiski("kanatli", "Tablo 12 ve Ek Tablo 13", y_, f"Kanatlı eti (0207) ihracat miktarı {y_}", "ton", "Tablo 12 (0207)", a, "Ek Tablo 13 (toplam)", b, "ton",
            "Aynı belgede aynı GTİP için iki farklı toplam (ikisi de TÜİK 2018a); 2000-2011 ve 2017'de iki tablo aynı. Revizyon farkı olabilir; ikisi de girildi.")
