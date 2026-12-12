import json
D=json.load(open('xl_kod/kirmizi.json'))
code="\n# ===== KIRMIZI ET SPB 2020-2024 (editör yüklemesi 2026-12-12) =====\nKED = "+repr(D)+"\n"+r'''
KARAR.update({
    "kirmizi_t26_ihracat_birim": KZ + "Tablo 26'daki 'ihracat (ton)' sütunu (2018: 1.166; 2019: 994) Tablo 13'teki koyun-keçi eti ihracat DEĞERİ (bin USD) ile birebir aynı; birim/sütun karışıklığı. Ton olarak kullanılmadı; kırmızı et ihracat miktarı için Tablo 13 kullanılmalı.",
    "kirmizi_t28_ihtiyac_2019": KZ + "Tablo 28'de 2019 ihtiyaç 4.043 ton yazıyor; aynı satırdaki tüketim 1.250.513 − üretim 1.201.470 = 49.043 ton. Basamak düşmesi; doğru değer 49.043 (2018 satırı aynı formülle tutuyor: 54.586).",
})
m = M["kirmizi"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB Kırmızı Et Sektör Politika Belgesi 2020-2024)",
    baslik="Kırmızı Et Sektör Politika Belgesi 2020-2024", yazar="T.C. Tarım ve Orman Bakanlığı, TEPGE", yil=2020,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2020, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2020, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik="Resmî kamu yayını (TOB)",
    Not="Hakemli makale değil. Tablo 26 ve 28'in 2020-2023 satırları tahmin olduğundan girilmedi. Tablo 27 PDF metninde boş (görsel olabilir), girilmedi. Tablo 6-7 (dünya sığır eti ticareti, 2 sütunlu miktar/değer) bu turda girilmedi.", **mk("kirmizi", "Künye"))
KG2 = lambda b: f"Resmî kamu yayını (ikincil; birincil {b})"
def dk(y_, e=None): return f"DİKKAT: {y_} değeri, 2026 değil." + (" " + e if e else "")
Y9 = ["2000", "2005", "2012", "2013", "2014", "2015", "2016", "2017", "2018", "2019"]
for tur, v in KED["t9"].items():
    for y_, x in zip(Y9, v):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Kesilen hayvan sayısı: {tur}", Üretim=nd(x), Üretim_birimi="bin baş", Güvenilirlik=KG2("TÜİK 2020"),
            Not=dk(y_, "Tabloda '1570' binlik ayraçsız." if x == "1570" else ("Tabloda '0,3' (ondalık)." if x == "0,3" else None)), **mk("kirmizi", "Tablo 9, s.15"))
for y_, v in KED["t10"].items():
    for tur, x in zip(["Koyun eti", "Keçi eti", "Sığır eti", "Manda eti", "Toplam"], v):
        nt = "2010'da TÜİK yöntem değiştirdi (mezbaha dışı kesimler eklendi); 2010 öncesiyle karşılaştırılamaz (belge metni)." if y_ == "2010" else None
        if tur == "Toplam" and y_ in ("2018", "2019"):
            nt = f"UYARI: bileşenlerin toplamı {'1.118.695' if y_=='2018' else '1.201.470'} ton; tablo toplamı {x}. Tablo 26'da {'1.118.715' if y_=='2018' else '1.201.470'} (Veri çelişki: kirmizi_uretim_toplam_{y_}). Türleri ayrı kullanın."
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Kırmızı et üretimi: {tur}", Üretim=nd(x), Üretim_birimi="ton", Güvenilirlik=KG2("TÜİK 2020"), Not=dk(y_, nt), **mk("kirmizi", "Tablo 10, s.16"))
for y_, a, b, c in (("2018", "1.118.695 (bileşen toplamı)", "1.118.745", "1.118.715 (Tablo 26)"), ("2019", "1.201.470 (bileşen toplamı; Tablo 26 ile aynı)", "1.201.397", None)):
    celiski("kirmizi", "Tablo 10, s.16 ve Tablo 26, s.43", int(y_), f"kirmizi_uretim_toplam_{y_}", f"Kırmızı et üretimi toplamı {y_}", "Tablo 10 toplam satırı", b, "Tablo 10 bileşenleri / Tablo 26", a + ("; " + c if c else ""), "ton",
            "Aynı belgede toplam satırı bileşenlerle ve başka tabloyla tutmuyor (fark 30-73 ton)", "Birincil TÜİK kaydıyla netleşmeli; tür bazında değerler tutarlı.")
CEV = {"Afyon": "Afyonkarahisar"}
for tur, isl, kap, ure, il_ in KED["t11"]:
    if il_ == "Diğer": continue
    hedef, ilce = (TG, TGI) if il_ == "Genel Toplam" else (CEV.get(il_, il_), "İl geneli")
    nt = f"Kesimhane: {isl} işletme, kurulu kapasite {kap} baş/gün." + (" Kaynakta 'Afyon'." if il_ == "Afyon" else "") + (" UYARI: Kayseri büyükbaş kapasitesi (27 işletme için 18.921 baş/gün) diğer illerin 10 katından fazla; olası yazım hatası, belgedeki gibi." if il_ == "Kayseri" and tur == "Büyükbaş" else "") \
         + (" İl satırları + 'Diğer' toplamı genel toplamla birebir tutuyor (denetlendi)." if il_ == "Genel Toplam" else "")
    add("Üretim verim", hedef, İlçe_veya_alt_bölge=ilce, Yıl=2012, Ürün=f"Kırmızı et (kesimhane üretimi): {tur}", Üretim=nd(ure), Üretim_birimi="ton/yıl", Güvenilirlik=KG2("Anonim 2018g"),
        Not=dk(2012, nt), **mk("kirmizi", "Tablo 11, s.17"))
Y12 = ["2009", "2010", "2011", "2012", "2013", "2014", "2015", "2016", "2017", "2019"]
for tur, v in KED["t12"].items():
    for y_, x in zip(Y12, v):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Ortalama karkas ağırlığı: {tur}", Verim=nd(x), Verim_birimi="kg/baş", Güvenilirlik=KG2("ESK Sektörel Değerlendirme Raporu 2020"),
            Not=dk(y_, "2018 sütunu tabloda yok." if y_ == "2019" else ("UYARI: manda 2013 değeri 139,9 kg, komşu yıllar 233-242 kg; olası yazım hatası." if tur == "Manda" and y_ == "2013" else None)), **mk("kirmizi", "Tablo 12, s.18"))
for y_, v in KED["t13"].items():
    for ur_, akis, mq, dg in (("Dana eti", "İhracat", v[0], v[1]), ("Dana eti", "İthalat", v[2], v[3]), ("Koyun ve keçi eti", "İhracat", v[4], v[5])):
        if mq == "-": continue
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=ur_, HS_kodu="büyükbaş 020120, 020130, 020220, 020230, 021020, 020110, 160250; küçükbaş 020442, 020443 (belge metni)" , Partner_ülke="Dünya", Akış=akis,
            Miktar=nd(mq), Birim="ton", Değer=nd(dg), Para_birimi="USD (bin)", Güvenilirlik=KG2("TÜİK 2020"), Not=dk(y_, "Tabloda '1166' binlik ayraçsız." if dg == "1166" else None), **mk("kirmizi", "Tablo 13, s.19"))
Y14 = ["2000", "2012", "2013", "2014", "2015", "2016", "2017", "2018", "2019"]
for ul, v in KED["t14"].items():
    for y_, x in zip(Y14, v):
        if x == "-": continue
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün="Sığır eti", HS_kodu="belgede belirtilmemiş", Partner_ülke="Dünya" if ul == "Genel Toplam" else ul, Akış="İhracat", Miktar=nd(x), Birim="kg",
            Güvenilirlik=KG2("TÜİK 2020"), Not=dk(y_, "'Bursa Ser. Böl.' ve 'Ege Ser. Bölgesi' serbest bölge, ülke değil." if "Böl" in ul else
                ("2000 genel toplamı (63.554 kg) listelenen ülkelerin toplamından (4.253 kg) çok büyük; tablo yalnız seçili ülkeleri listeliyor." if ul == "Genel Toplam" and y_ == "2000" else None)), **mk("kirmizi", "Tablo 14, s.20"))
bulgu("kirmizi", "Tablo 15, s.21", "İdari hesap (TÜİK/TEPGE 2020)", "Türkiye", "Kişi başı tüketim (kg; sığır / koyun): 2000 9,5/2,4; 2005 11,0/1,4; 2014 11,4/1,6; 2015 13,1/1,7; 2016 13,6/1,4; 2017 12,4/1,7; 2018 12,9/1,4; 2019 13,0/1,5. "
      "Metin: toplam kırmızı et 2000 7,24 kg, 2017 13,94 kg, 2019 14,45 kg; Tablo 27-28 ise 2019 için 13,87 kg veriyor (turist dahil nüfusla, farklı yöntem).", "kg/kişi/yıl", yil="2000-2019", ur="Kırmızı et",
      not_="DİKKAT: 2000-2019 değerleri, 2026 değil. Metindeki 2000 toplamı (7,24 kg) tablodaki sığır+koyun (11,9 kg) ile tutmuyor; yöntem açıklanmıyor.")
bulgu("kirmizi", "Tablo 16, s.22", "İdari kayıt (HAYGEM 2020)", "Besi sığırcılığı işletmeleri", "İşletme sayısı (2018 / 2019): 1-5 baş 103.961/99.973; 6-9 45.394/46.915; 10-19 42.759/43.971; 20-49 28.406/35.424; 50-99 9.552/11.309; 100-199 2.603/3.176; 200-499 978/1.043; 500+ 302/326; toplam 233.955/242.137. 2019'da işletmelerin %78,8'i 20 baş altı.",
      "adet", yil="2018-2019", ur="Sığır (besi)", not_="DİKKAT: 2018-2019 değerleri, 2026 değil.")
MEN = [("Sığır (besi, ithal)", "Etçi; Avrupa menşeli"), ("Sığır (besi, ithal)", "Etçi; Güney Amerika menşeli"), ("Sığır (besi, yerli)", "Etçi; Kars bölgesi"), ("Sığır (besi, yerli)", "Holstein; Ege-Marmara")]
T17 = [("1-50 baş", "44,6 40,4 44,3 41,5"), ("50-100 baş", "44,8 40,7 44,5 41,8"), ("100-250 baş", "44,9 40,8 44,6 41,9"), ("250-500 baş", "45,1 40,9 44,7 42"), ("500-1000 baş", "45,1 41 44,8 42"), ("1000 baş ve üzeri", "45,1 41 44,8 42,1")]
for olc, vs in T17:
    for (tur, irk), x in zip(MEN, vs.split()):
        add("Hayvancılık maliyet", TG, İlçe_veya_alt_bölge=TGI, Yıl=2020, Tür=tur, Irk=irk, Üretim_sistemi=f"Besi, işletme ölçeği {olc}", Toplam_maliyet=nd(x), Para_birimi="TL/kg karkas",
            Güvenilirlik=KG2("UKON 2020"), Doğrulama_durumu="PDF'te birebir okundu; kalem kırılımı yok",
            Not="DİKKAT: 2020 değeri, 2026 değil. 'Sene sonu karkas maliyeti'; yıl tabloda yazmıyor, kaynak UKON 2020. Kalem payları (metin): besi materyali %55-65, yem %25-30, diğer %5-20.", **mk("kirmizi", "Tablo 17, s.23"))
Y18 = ["2000", "2005", "2012", "2013", "2014", "2015", "2016", "2017", "2018", "2019"]
for k, v in KED["t18"].items():
    for y_, x in zip(Y18, v):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=f"Karma yem üretimi: {k}", Üretim=nd(x), Üretim_birimi="bin ton", Güvenilirlik=KG2("TÜRKİYEMBİR 2020"), Not=dk(y_), **mk("kirmizi", "Tablo 18, s.24"))
YP = ["2013", "2014", "2015", "2016", "2017", "2018", "2019"]
for key, ur_, sf in (("t19", "Dana eti (karkas)", "Tablo 19, s.24"), ("t20", "Koyun eti (karkas)", "Tablo 20, s.24")):
    tr = KED[key]["Türkiye"]
    for y_, x in zip(YP, tr):
        add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=ur_, Pazar="Ortalama karkas fiyatı (ESK)", Fiyat=nd(x), Para_birimi="EUR", Birim="kg", Güvenilirlik=KG2("ESK 2020"), Not=dk(y_), **mk("kirmizi", sf))
    for ul, v in KED[key].items():
        if ul == "Türkiye": continue
        for y_, x, t in zip(YP, v, tr):
            kiyas("kirmizi", sf, int(y_), ur_ + " fiyatı", nd(t), ul, nd(x), "EUR/kg", yfark="Aynı kaynak (ESK 2020)", not_=dk(y_))
Y21 = ["2000", "2011", "2012", "2013", "2014", "2015", "2016", "2017", "2018", "2019"]
t21 = KED["t21"]
for y_, et, ym, par in zip(Y21, t21["Karkas Et Fiyatı"], t21["Besi Yemi Fiyatı"], t21["Et/Besi Yemi"]):
    oran = nd(et) / nd(ym)
    uy = f" UYARI: tablodaki parite {par}, ama {et} ÷ {ym} = {oran:.1f}; 2016-2019'da tutmuyor (Veri çelişki: kirmizi_parite_2016_2019)." if abs(oran - nd(par)) > 0.15 else f" Parite {par} = et ÷ yem (tutuyor)."
    add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün="Sığır eti (karkas)", Pazar="Karkas et fiyatı (ESK ve TEPGE hesaplaması)", Fiyat=nd(et), Para_birimi="TL", Birim="kg", Güvenilirlik=KG2("ESK ve TEPGE 2020"),
        Not=dk(y_, "Et/besi yemi paritesi " + par + "." + uy), **mk("kirmizi", "Tablo 21, s.25"))
    add("Girdi fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Girdi="Besi yemi (karma)", Fiyat=nd(ym), Para_birimi="TL", Birim="kg", Güvenilirlik=KG2("ESK ve TEPGE 2020"),
        Not=dk(y_, "UYARI: 2000 değeri 0,09 TL/kg (2001 para reformu öncesi rakamın ölçeği belirsiz)." if y_ == "2000" else ("Parite tutmuyor; et ve yem fiyatlarından biri farklı seriden olabilir." if abs(oran - nd(par)) > 0.15 else None)), **mk("kirmizi", "Tablo 21, s.25"))
celiski("kirmizi", "Tablo 21, s.25", "2016-2019", "kirmizi_parite_2016_2019", "Et/besi yemi paritesi", "Tablo 21 parite satırı", "27,9 / 24,0 / 19,7 / 18,9", "Aynı tablodaki fiyatlardan hesap", "30,6 / 28,4 / 21,8 / 20,4", "kg yem / kg et",
        "Tablo içi tutarsızlık (2000 ve 2011-2015 tutuyor)", "Hangi satırın hatalı olduğu belgeden anlaşılamıyor; birincil ESK/TEPGE serisi gerekli.")
Y22 = ["2011", "2012", "2013", "2014", "2015", "2016", "2017", "2018", "2019"]
for ur_, v in KED["t22"].items():
    for y_, x in zip(Y22, v):
        add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=ur_, Pazar="Tüketici fiyatı (TÜİK)", Fiyat=nd(x), Para_birimi="TL", Birim="kg", Güvenilirlik=KG2("TÜİK 2020"), Not=dk(y_), **mk("kirmizi", "Tablo 22, s.26"))
for (ur_, uyg, yat, isl, lim, sf) in (("Damızlık süt sığırı", "TCZB/TKK, kredi ≤750.000 TL", 100, 50, "750.000", "Tablo 23"), ("Damızlık etçi ve kombine sığır", "TCZB/TKK, kredi 750.001-5.000.000 TL", 75, 50, "750.001-5.000.000", "Tablo 23"),
        ("Damızlık etçi ve kombine sığır", "TCZB/TKK, kredi 5.000.001-12.500.000 TL", 50, 25, "5.000.001-12.500.000", "Tablo 23"), ("Yaygın hayvansal üretim", "TCZB/TKK", 75, 50, "200.000", "Tablo 23"),
        ("Büyükbaş hayvan yetiştiriciliği", "TCZB/TKK", 50, 25, "3.000.000", "Tablo 23"), ("Küçükbaş hayvan yetiştiriciliği", "TCZB/TKK", 100, 75, "5.000.000", "Tablo 23"),
        ("Damızlık süt sığırı", "Tarımsal amaçlı kooperatif", 100, 50, "7.500.000", "Tablo 24"), ("Büyükbaş hayvan besiciliği", "Tarımsal amaçlı kooperatif", 75, 50, "5.000.000", "Tablo 24"),
        ("Küçükbaş hayvan besiciliği", "Tarımsal amaçlı kooperatif", 100, 50, "5.000.000", "Tablo 24")):
    for donem, v in (("yatırım dönemi", yat), ("işletme dönemi", isl)):
        add("Destek politika", TG, İlçe_veya_alt_bölge=TGI, Yıl=2018, Ürün=ur_, Program=f"Faiz indirimli kredi ({donem})", Uygunluk=f"{uyg}; kredi üst limiti {lim} TL", Tutar=v, Para_birimi=None, Birim="% faiz indirimi",
            Mevzuat="Cumhurbaşkanı Kararı 2018/11188", Güvenilirlik=KG2("Resmî Gazete 2018/11188"),
            Not="DİKKAT: 2018 kararı, 2026 değil; güncel karar kontrol edilmeli." + (" Tabloda üst limit '5.000.0001-12.500.000' yazıyor (yazım hatası)." if lim.startswith("5.000.001") else ""), **mk("kirmizi", sf + ", s.27-28"))
bulgu("kirmizi", "Tablo 25, s.30", "İdari kayıt (TRGM 2020)", "Türkiye 2020", "Üretici örgütleri (bağlı birim / üye): KöyKoop 13/146.332; HayKoop 36/193.251; OrKoop 28/211.376; Tarkoop 17/809.725; Damızlık Sığır Yetiştiricileri Birliği 81/240.314; Damızlık Koyun-Keçi 80/249.409; Damızlık Manda 30/8.898.",
      "adet, üye", yil=2020, ur="Hayvancılık", not_="DİKKAT: 2020 değeri, 2026 değil.")
celiski("kirmizi", "Tablo 26, s.43 ve Tablo 13, s.19", "2018-2019", "kirmizi_t26_ihracat_birim", "Kırmızı et ihracatı 2018-2019", "Tablo 26 'ihracat (ton)'", "1.166 / 994", "Tablo 13 koyun-keçi eti ihracat değeri (bin USD)", "1.166 / 994", "ton vs bin USD",
        "Sütun/birim karışıklığı (değerler birebir aynı)")
celiski("kirmizi", "Tablo 28, s.44", 2019, "kirmizi_t28_ihtiyac_2019", "Kırmızı et ihtiyacı (tüketim − üretim) 2019", "Tablo 28", "4.043", "Aynı satırdan hesap (1.250.513 − 1.201.470)", "49.043", "ton", "Yazım hatası (basamak düşmesi)")
bulgu("kirmizi", "Tablo 28, s.44", "Belge hesabı (TEPGE; turist dahil nüfus)", "Türkiye", "Kırmızı et tüketimi − üretimi (ihtiyaç): 2018 1.173.301 − 1.118.715 = 54.586 ton; 2019 1.250.513 − 1.201.470 = 49.043 ton (tabloda 4.043 basılmış, düzeltildi). Kişi başı tüketim 2018 13,76 kg, 2019 13,87 kg.",
      "ton, kg/kişi", yil="2018-2019", ur="Kırmızı et", not_="DİKKAT: 2018-2019 değerleri, 2026 değil. DÜZELTİLDİ: 2019 ihtiyacı (Veri çelişki: kirmizi_t28_ihtiyac_2019). 2020-2023 satırları tahmin, girilmedi.")
# Dünya tabloları (FAO 2020b)
YW = ["2000", "2005", "2010", "2011", "2012", "2013", "2014", "2015", "2016", "2017", "2018"]
for key, konu, sf in (("t3", "Sığır eti üretimi", "Tablo 3, s.9"), ("t4", "Koyun ve keçi eti üretimi", "Tablo 4, s.10"), ("t5", "Manda eti üretimi", "Tablo 5, s.11")):
    tr = KED[key]["Türkiye"]
    for ul, v in KED[key].items():
        if ul == "Türkiye": continue
        for y_, x, t in zip(YW, v, tr):
            nt = {"t3": "UYARI: bu tabloda ülkelerin toplamı 'Toplam' satırından yıllara göre 8-2.137 bin ton farklı; Arjantin ve Avustralya 2017 değerleri birebir aynı (2.049). Tablo 2'deki dünya sığır eti üretimiyle (ör. 2018 67.353.900 ton) toplam satırı tutuyor; ülke değerlerinde hata olabilir.",
                  "t4": "2014-2017'de ülke toplamı 'Toplam' satırından 21-124 bin ton farklı.", "t5": "Tabloda adı basılmamış bir ülke satırı var (46…67 bin ton); 'Diğer' ve 'Toplam' bu satır dahil tutuyor. Adsız satır girilmedi."}[key]
            kiyas("kirmizi", sf, int(y_), konu, nd(t), "Dünya toplamı" if ul == "Toplam" else ul, nd(x), "bin ton", yfark="Aynı kaynak (FAO 2020b)", not_=dk(y_, nt))
bulgu("kirmizi", "Tablo 1-2, s.7-8", "FAO 2020b", "Dünya", "Dünya kesilen hayvan (milyon baş; sığır/koyun/keçi/manda/toplam) 2000: " + "/".join(KED["t1"]["2000"]) + "; 2018: " + "/".join(KED["t1"]["2018"]) + ". Dünya kırmızı et üretimi (ton; sığır/koyun/keçi/manda/toplam) 2000: " + "/".join(KED["t2"]["2000"]) + "; 2018: " + "/".join(KED["t2"]["2018"]) + ". Satır toplamları tutuyor (denetlendi).",
      "milyon baş, ton", yil="2000-2018", ur="Kırmızı et", not_="DİKKAT: 2000-2018 değerleri, 2026 değil. Yıllık tam seri belgede (Tablo 1-2).")
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"
assert s.count(mark)==1 and "KIRMIZI ET SPB" not in s
s=s.replace(mark,code+"\n"+mark); open('xl_kod/ek2.py','w',encoding='utf-8').write(s); print('ok')
