
# --- TOB Baklagil Sektör Politika Belgesi 2019-2023 (editör yüklemesi) ---
M["baklagil"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB TAGEM Baklagil Sektör Politika Belgesi 2019-2023)",
    baslik="Baklagil Sektör Politika Belgesi 2019-2023", yazar="T.C. Tarım ve Orman Bakanlığı, TAGEM", yil=2019,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
BG2 = "Resmî kamu yayını (TOB TAGEM; il maliyetleri Tarım İl Müdürlüğü kayıtları)"
m = M["baklagil"]
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2019, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2019, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik=BG2, Not="Hakemli makale değil; resmî sektör politika belgesi (116 sayfa).", **mk("baklagil", "Künye"))
add("Bitkisel maliyet", "Kırşehir", İlçe_veya_alt_bölge="İl geneli", Yıl=2017, Ürün="Nohut", Kira=45.00, Tohum=178.75, Gübre=12.00, Mücadele_gideri=15.00, Hasat=18.00, Toplam_maliyet=364.03,
    Verim=115.00, Para_birimi="TL", Alan_birimi="da (TL/da; verim kg/da)", Güvenilirlik=BG2,
    Not="DİKKAT: 2017 değeri, 2026 değil (metin '2017 yılı'; tablo kaynağı Kırşehir Tarım İl Müdürlüğü Kayıtları, 2018). Tohum: 13 kg x 13,75 TL. Gübre: 8 kg DAP bedeli; gübreleme işçiliği 8,00 ayrı. "
        "Mücadele: ilaç bedeli; işçiliği 8,00 ayrı. Diğer: ilk sürüm 20,00, ekim 10,00, nakliye 15,00, bekçi 1,25, arazi vergisi 1,25; ürün masrafları toplamı 332,25; faiz (%6,565) 21,81; genel idari (%3) 9,97. "
        "Toplam maliyet = masraflar genel toplamı 364,03 TL/da. Saman 20 kg/da; tali gelirler toplamı 74,92 TL; 1 da dane masrafı 289,11 TL; 1 kg dane nohut maliyeti 2,51 TL. İşçilik kalemleri ayrı ayrı olduğundan İşçilik sütunu boş.",
    **mk("baklagil", "Tablo 33, s.38"))
for y_, su, ver, fiy, yan, deg, top, net, netx, mal in [(2017, "Kuru", 215.00, 2.19, 64.41, 533.95, 263.51, 270.44, 376.91, 0.93), (2017, "Sulu", 240.00, 2.71, 108.25, 759.25, 436.68, 322.57, 430.07, 1.37),
                                                    (2018, "Kuru", 180.00, 2.22, 84.56, 484.69, 315.46, 169.23, 298.53, 1.28), (2018, "Sulu", 226.00, 3.34, 126.12, 880.82, 458.70, 422.12, 548.24, 1.47)]:
    add("Bitkisel maliyet", "Diyarbakır", İlçe_veya_alt_bölge="İl geneli", Yıl=y_, Ürün="Kırmızı mercimek", Sulu_kuru=su, Toplam_maliyet=top, Verim=ver, Satış_fiyatı=fiy, Para_birimi="TL",
        Alan_birimi="da (TL/da; verim kg/da; fiyat TL/kg)", Güvenilirlik=BG2,
        Not=f"DİKKAT: {y_} değeri, 2026 değil. Kaynak Diyarbakır Tarım İl Müdürlüğü Kayıtları, 2018. Yan ürün geliri {yan} TL/da; toplam üretim değeri {deg} TL/da; net gelir {net} TL/da; net gelir (arazi sermaye faizi hariç) {netx} TL/da; ürün maliyeti {mal} TL/kg. Kalem kırılımı tabloda yok.",
        **mk("baklagil", "Tablo 34, s.39"))
for y_, sur, ekim, ila, has, taş, dig, ver, fiy, uret, dsf, dm, gig, kira, sab, top, mal in [(2017, 37, 86, 9, 15, 10, 3, 100, 4, 400, 8.00, 160, 3.20, 35, 38, 198, 1.98), (2018, 48, 68, 9, 20, 10, 3, 120, 3, 360, 7.30, 147, 2.90, 40, 43, 190, 1.58)]:
    add("Bitkisel maliyet", "Yozgat", İlçe_veya_alt_bölge="İl geneli", Yıl=y_, Ürün="Yeşil mercimek", Mücadele_gideri=ila, Kira=kira, Hasat=has, Toplam_maliyet=top, Verim=ver, Satış_fiyatı=fiy,
        Para_birimi="TL", Alan_birimi="tabloda birim yazmıyor (metin maliyeti TL/kg veriyor; değerler TL/da ve kg/da ile uyumlu görünüyor, varsayılmadı)", Güvenilirlik=BG2,
        Not=f"DİKKAT: {y_} değeri, 2026 değil. Kaynak Yozgat Tarım İl Müdürlüğü Kayıtları, 2018. Mücadele = 'İlaçlama'. Sürüm {sur}, ekim {ekim}, pazara taşıma {taş}, diğer {dig}, döner sermaye faizi {dsf}, "
            f"değişen masraflar {dm}, genel idare {gig}, sabit masraflar {sab}, üretim değeri {uret}, yan ürün geliri 0; üretim maliyeti {mal} TL/kg.", **mk("baklagil", "Tablo 35, s.40"))
for y_, akar, kira, dm, dmal, elek, fiy, gub, ila, isg, mak, sab, tes, su, omr, stt, toh, deg, ver, yan, mal in [
        (2017, 125.55, 110.40, 601.01, 0.16, 48.89, 3.55, 68.08, 15.74, 167.81, 14.59, 182.71, 45.04, 62.12, 8.54, 369.70, 69.44, 1193.30, 324.91, 39.90, 1.95),
        (2018, 129.55, 132.88, 665.40, 0.07, 64.01, 4.46, 80.02, 31.00, 178.68, 15.34, 204.08, 42.00, 62.72, 8.11, 369.72, 72.32, 1562.00, 345.27, 22.86, 2.07)]:
    add("Bitkisel maliyet", "Konya", İlçe_veya_alt_bölge="İl geneli", Yıl=y_, Ürün="Kuru fasulye", Sulu_kuru="Sulu (tabloda sulama tesisi ve su ücreti var)", Tohum=toh, Gübre=gub, Mücadele_gideri=ila,
        Mazot=akar, İşçilik=isg, Sulama=su, Verim=ver, Satış_fiyatı=fiy, Para_birimi="TL", Alan_birimi="da (TL/da; verim kg/da; fiyat TL/kg)", Güvenilirlik=BG2,
        Not=f"DİKKAT: {y_} değeri, 2026 değil. Kaynak Konya Tarım İl Müdürlüğü Kayıtları, 2018. Mazot = 'Akaryakıt'; Mücadele = 'İlaç'; Sulama = 'Su ücreti'. Değişen masraflar {dm}, sabit masraflar {sab} TL/da "
            f"(toplam tabloda yok, Toplam maliyet boş). Arazi kira/sermaye faizi {kira} (birlikte verildiği için Kira sütununa yazılmadı), elektrik {elek}, makine amortisman-tamir-bakım {mak}, sabit tesis amortismanı {tes}, "
            f"diğer malzemeler {dmal}, sulama tesis tutarı {stt} TL/da (ekonomik ömür {omr} yıl), toplam üretim değeri {deg}, yan ürün geliri {yan} TL/da; ürün maliyeti (arazi s. faizi hariç) {mal} TL/kg.",
        **mk("baklagil", "Tablo 36, s.41"))
YB = (2000, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018)
T18B = {"Nohut": ["6.360 548 86", "5.578 600 108", "4.557 530 116", "4.464 487 109", "4.162 518 124", "4.236 506 119", "3.885 450 116", "3.593 460 128", "3.595 455 127", "3.953 470 119", "5.144 630 123"],
        "Kuru fasulye": ["1.760 230 131", "1.412 210 149", "1.033 212 206", "946 200 212", "931 200 215", "847 195 230", "911 215 236", "935 235 251", "898 235 262", "897 239 266", "848 220 259"],
        "Kırmızı mercimek": ["3.900 280 72", "3.867 520 134", "2.116 422 199", "1.923 380 198", "2.147 410 191", "2.605 395 152", "2.324 325 140", "2.074 340 164", "2.354 345 147", "2.693 400 149", "2.430 310 138"],
        "Yeşil mercimek": ["820 73 89", "532 50 94", "229 25 111", "225 26 115", "227 28 123", "207 22 106", "170 20 117", "164 20 122", "167 20 119", "232 30 129", "341 43 126"]}
for ur_, rows in T18B.items():
    for y_, r in zip(YB, rows):
        a, u, v = r.split()
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Alan=nd(a), Alan_birimi="bin da (ekilen)", Üretim=nd(u), Üretim_birimi="bin ton", Verim=nd(v), Verim_birimi="kg/da",
            Güvenilirlik="Resmî kamu yayını (ikincil; birincil TÜİK 2019)", Not=f"DİKKAT: {y_} değeri, 2026 değil.", **mk("baklagil", "Tablo 18, s.22"))
T37 = {"Nohut": "0,42 1,08 1,60 2,11 2,68 2,46 2,33 2,61 3,68 5,46 4,80", "Kırmızı mercimek": "0,35 0,82 1,49 1,38 1,28 1,27 1,58 1,96 2,49 2,33 1,94",
       "Yeşil mercimek": "0,41 1,28 2,11 2,07 2,14 2,11 2,17 2,64 3,02 3,26 2,96", "Kuru fasulye": "0,58 1,90 2,40 2,51 2,91 3,28 3,69 3,39 3,44 3,98 4,80"}
for ur_, s_ in T37.items():
    for y_, x in zip(YB, s_.split()):
        add("Ürün fiyat", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, Pazar="Ortalama fiyat (TÜİK; tabloda tür belirtilmemiş)", Fiyat=num_(x), Para_birimi="TL", Birim="TL/kg (tablo başlığı 'Kg/TL')",
            Güvenilirlik="Resmî kamu yayını (ikincil; birincil TÜİK 2019)", Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" Tabloda 2000 değeri yıldızlı (açıklama verilmemiş); eski TL/YTL dönüşümü belirtilmemiş." if y_ == 2000 else ""),
            **mk("baklagil", "Tablo 37, s.45"))
IHB = [(2000, "1.200", "163.324", "778", "100.885"), (2005, "1.332", "245.638", "1.585", "158.168"), (2010, "1.146", "254.031", "1.340", "275.682"), (2011, "1.065", "266.629", "1.283", "254.241"),
       (2012, "1.088", "248.502", "1.415", "209.380"), (2013, "1.198", "233.003", "1.758", "211.650"), (2014, "2.533", "238.108", "2.223", "242.644"), (2015, "1.599", "310.761", "1.341", "318.803"),
       (2016, "2.029", "317.986", "1.456", "339.367"), (2017, "2.586", "336.815", "1.610", "298.818"), (2018, "2.437", "489.207", "1.573", "343.789")]
ITB = [(2000, "1.031", "175.472", "106", "78.156"), (2005, "0", "114.205", "0", "58.853"), (2010, "0", "271.511", "0", "257.844"), (2011, "2", "401.246", "0,88", "282.654"),
       (2012, "0", "272.186", "0", "215.283"), (2013, "0", "335.897", "0", "260.920"), (2014, "0", "450.149", "0", "384.320"), (2015, "0", "479.364", "0", "370.825"),
       (2016, "0", "467.124", "0", "380.383"), (2017, "75", "570.621", "32", "439.338"), (2018, "0", "557.211", "0", "338.284")]
for rows, akis, sf in ((IHB, "İhracat", "Tablo 19, s.23"), (ITB, "İthalat", "Tablo 22, s.26")):
    for y_, m1, m2, d1, d2 in rows:
        for hs, ur_, mq, dg in (("0708", "Baklagiller (taze, soğutulmuş)", m1, d1), ("0713", "Kuru baklagiller (kabuksuz, taneleri ikiye ayrılmış)", m2, d2)):
            add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=ur_, HS_kodu=hs, Partner_ülke="Dünya", Akış=akis, Miktar=nd(mq), Birim="ton", Değer=nd(dg), Para_birimi="USD (bin)",
                Güvenilirlik="Resmî kamu yayını (ikincil; birincil TÜİK 2019)",
                Not=f"DİKKAT: {y_} değeri, 2026 değil." + (" Metin 2018 taze baklagil ihracatı için '2017 yılında 2.437 ton' diyor; tabloda 2.437 2018 satırında." if akis == "İhracat" and y_ == 2018 and hs == "0708" else ""),
                **mk("baklagil", sf))
bulgu("baklagil", "Tablo 31-32 ve s.21-45 metin", "Resmî sektör politika belgesi (TÜİK 2019; Tarım İl Müdürlükleri)", "Türkiye geneli",
      "Kişi başı tüketim (Tablo 31, kg/kişi; nohut / k. mercimek / y. mercimek / k. fasulye / toplam): 2000 5,7/3,6/1,1/3,2/13,60; 2010 5,5/5,7/0,5/3,3/15,00; 2017 5,8/5,0/0,6/3,3/14,70 (2005 verisi yok). "
      "Kendine yeterlilik (Tablo 32, %; nohut / k. mercimek / y. mercimek / k. fasulye): 2000 115,7/97,1/89,8/95,5; 2005 122,6/132,0/77,5/82,7; 2010 110,5/91,3/58,5/81,9; 2013 96,6/90,3/41,7/78,5; "
      "2014 96,5/74,7/39,0/86,2; 2016 92,1/76,7/46,1/81,8; 2017 87,5/89,6/56,5/82,7. 2018 kuru baklagil üretim değeri 5,02 milyar TL (nohut %60,3, k. fasulye %23,2, k. mercimek %13,9, y. mercimek %2,6); "
      "toplam bitkisel üretim değeri 158 milyar TL. Nohut, k. mercimek, k. fasulye ve y. mercimek toplam baklagil üretiminin %97'si; 2018 baklagil üretimi 2005'e göre %13 az. "
      "Nohut maliyetinde tohumluk %49,10 (178,75 TL/da). Metinde kişi başı toplam 2018 için 14,70 kg deniyor; tabloda 14,70 2017 satırında.",
      "kg/kişi, %, TL", sin="İhtiyaç analizi tabloları (Tablo 38-41) projeksiyon olduğundan girilmedi; dünya tabloları bu turda girilmedi", yil="2000-2018", ur="Baklagiller (nohut, mercimek, kuru fasulye)",
      not_="DİKKAT: 2000-2018 dönemi, 2026 değil. Kendine yeterlilik 2011, 2012, 2015 satırları da tabloda var (101,7/102,0/61,7/83,4; 99,5/122,4/54,2/83,2; 98,1/81,6/43,1/82,6).")
