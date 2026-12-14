M["tohum"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB TAGEM Tohumculuk Sektör Politika Belgesi 2018-2022)",
    baslik="Tohumculuk Sektör Politika Belgesi 2018-2022", yazar="T.C. Tarım ve Orman Bakanlığı, TAGEM", yil=2018,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
TOG = "Resmî kamu yayını (ikincil; birincil TOB 2017)"
m = M["tohum"]
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2018, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2018, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik="Resmî kamu yayını (TOB TAGEM)",
    Not="Hakemli makale değil; resmî sektör politika belgesi. Tablo 16-21 (2018-2022 tohum arz/ihtiyaç tahminleri) projeksiyon olduğundan girilmedi; dünya tabloları (Tablo 1-2) bu turda girilmedi.", **mk("tohum", "Künye"))
def tud(y_, ur_, x, birim, sf, not_=None, gv=TOG, alan=None):
    if x == "-": return
    add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Üretim=nd(x) if not alan else None, Üretim_birimi=birim if not alan else None, Alan=nd(x) if alan else None, Alan_birimi=birim if alan else None,
        Güvenilirlik=gv, Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" " + not_ if not_ else ""), **mk("tohum", sf))
for k, v in TOD["t3"].items():
    for y_, x in zip((2002, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016), v):
        tud(y_, f"Süs bitkileri üretim alanı: {k}", x, "da", "Tablo 3, s.21", ("Kaynak TOB." if y_ <= 2012 else "Kaynak TÜİK 2016.") + (" Tabloda '552,70' yazıyor (ondalık)." if x == "552,70" else ""),
            gv="Resmî kamu yayını (ikincil; birincil TOB / TÜİK 2016)", alan=True)
for k, x in (("Kesme çiçekler", "1.037.996"), ("İç mekân süs bitkileri", "38.151"), ("Dış mekân süs bitkileri", "412.228"), ("Çiçek soğanları", "25.337"), ("Toplam", "1.513.713")):
    tud(2016, f"Süs bitkileri üretimi: {k}", x, "bin adet", "Tablo 4, s.21", "İçindekiler başlığı 'adet', tablo başlığı 'Bin adet'. 2016 süs bitkileri üretim değeri yaklaşık 4 milyar TL.", gv="Resmî kamu yayını (ikincil; birincil TÜİK 2016)")
for k, v in TOD["t5"].items():
    for y_, x in zip(range(2012, 2018), v):
        tud(y_, f"Sebze fidesi üretimi: {k}", x, "bin adet", "Tablo 5, s.22", "Kaynak Fide-Bir, TOB İl Müdürlükleri 2017." + (" Tabloda '11,75' yazıyor (diğer yıllar binlik ayraçlı; yazım hatası olabilir, belgedeki gibi)." if x == "11,75" else ""),
            gv="Resmî kamu yayını (ikincil; birincil Fide-Bir ve TOB İl Müdürlükleri)")
Y6 = (2000, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)
for k, v in TOD["t6"].items():
    for y_, x in zip(Y6, v):
        tud(y_, f"Sertifikalı tohum üretimi: {k}", x, "ton", "Tablo 6, s.23", "Buğday 2015 tabloda '484.24' yazıyor (Tablo 11'de 484.204)." if x == "484.24" else None)
for k, v in (("Çilek fidesi", "32.257 30.477 32.221 51.123 95.202 68.237 68.804 132.867"), ("Meyve fidanı", "27.954 30.895 45.394 56.028 58.385 58.861 65.047 101.677"),
             ("Asma fidanı", "3.408 3.500 3.394 7.130 5.465 4.981 4.350 3.826"), ("Toplam", "63.619 64.872 81.009 114.280 159.052 132.079 138.201 238.370")):
    for y_, x in zip(range(2010, 2018), v.split()):
        tud(y_, f"Sertifikalı fide/fidan üretimi: {k}", x, "bin adet", "Tablo 7, s.24")
Y8 = (2002, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)
for key, akis, sf in (("t8", "İhracat", "Tablo 8, s.25"), ("t9", "İthalat", "Tablo 9, s.26")):
    for k, v in TOD[key].items():
        for y_, x in zip(Y8, v):
            if x == "-": continue
            add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=f"Tohumluk: {k}", HS_kodu="belirtilmemiş", Partner_ülke="Dünya", Akış=akis, Miktar=nd(x), Birim="ton", Güvenilirlik=TOG,
                Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" 2017 verileri kesin değil (tablo dipnotu)." if y_ == 2017 else "") + (" Tabloda '2131' binlik ayraçsız." if x == "2131" else ""), **mk("tohum", sf))
for k, v in TOD["t10"].items():
    tud(2016, f"Sertifikalı tohum üretimi: {k}", None if False else v[2], "ton", "Tablo 10, s.27",
        f"Tablo 10: yetiştiricilik yapılan ekim alanı {v[0]} da; yenileme süresine göre tahmini tohumluk ihtiyacı {v[1]} ton; üretimin ihtiyacı karşılama oranı %{v[3]}." + (" Tablo 6'da pamuk 2016 = 14.379." if k == "Pamuk" else ""))
for ur_, a, b in (("Buğday 2015", 484.24, 484204), ("Pamuk 2016", 14379, 14279)):
    celiski("tohum", "Tablo 6, Tablo 10-11", int(ur_[-4:]), f"tohum_sertifikali_{ur_.split()[0].lower()}_{ur_[-4:]}", f"Sertifikalı tohum üretimi {ur_}", "Tablo 6", a, "Tablo 10/11", b, "ton",
            "Aynı belgede iki tablo farklı değer veriyor (TOB 2017); büyük olasılıkla yazım hatası. İkisi de girildi.")
bulgu("tohum", "Tablo 11-14, s.29-31 ve metin", "İdari kayıt (TOB 2017, TSÜAB 2017)", "Türkiye tohumculuk sektörü", "Sertifikalı tohumda özel sektör payı (%; 2002 / 2012 / 2016): buğday 10/58/69; arpa 14/73/89; soya 94/97/99; mısır 99/100/99; ayçiçeği 100/100/100; patates 100/100/100; pamuk 23/99/100; sebze 100/94/100; yem bitkileri 32/56/75. "
      "TSÜAB üyeleri tür grubuna göre: hububat 425, endüstri 146, çayır-mera ve yem 121, sebze 221, yemeklik baklagil 77, çim ve çiçek 38, patates 159. Kuruluş şekli (832 üye): Ltd 517 (%61), AŞ 141 (%17), şahıs 126 (%15), pancar koop. 23, TKK bölge birliği 11, üniversite 4, iktisadi işletme 3, ziraat odası 3, TOB kuruluşu 2, diğer koop. 2. "
      "Sermaye: yerli 779 (%93), yabancı 31 (%4), yerli-yabancı 22 (%3). 1963'ten beri tarla bitkilerinde 58 türde 3051 çeşit tescil; ortalama tesis yatırım maliyeti 1-10 milyon TL; işleme kapasitesi saatte 200-1.000 ton; öz kaynağı güçlü 53 şirket.",
      "%, adet", yil="2002-2017", ur="Tohumluk", not_="DİKKAT: 2002-2017 değerleri, 2026 değil. Kamu/özel miktarları (ton) tabloda yıl yıl var (2002, 2012-2016); burada yalnız paylar özetlendi.")
