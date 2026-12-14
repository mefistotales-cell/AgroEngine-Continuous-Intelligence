# Dünya hazinesi: makale ve belge tablolarından ülke değerleri (dunya_doldur.py içinden exec edilir).
# Değerler belgedeki gibi girilir; 2026 dışı her değere DİKKAT notu.
TRI = {"Hindistan": "IND", "Çin": "CHN", "ABD": "USA", "Brezilya": "BRA", "Pakistan": "PAK", "Türkiye": "TUR", "Özbekistan": "UZB", "Meksika": "MEX",
       "Yunanistan": "GRC", "Arjantin": "ARG", "Benin": "BEN", "Mali": "MLI", "Türkmenistan": "TKM", "Burkina Faso": "BFA", "Avustralya": "AUS",
       "Bangladeş": "BGD", "Endonezya": "IDN", "Vietnam": "VNM", "İspanya": "ESP", "Fildişi Sahili": "CIV", "Senegal": "SEN", "Kolombiya": "COL",
       "Çad": "TCD", "Arnavutluk": "ALB", "Avusturya": "AUT", "Belçika": "BEL", "Bosna Hersek": "BIH", "Bulgaristan": "BGR", "Hırvatistan": "HRV",
       "Kıbrıs": "CYP", "Çek Cumhuriyeti": "CZE", "Danimarka": "DNK", "Estonya": "EST", "Finlandiya": "FIN", "Fransa": "FRA", "Almanya": "DEU",
       "Macaristan": "HUN", "İzlanda": "ISL", "İrlanda": "IRL", "İtalya": "ITA", "Letonya": "LVA", "Lihtenştayn": "LIE", "Litvanya": "LTU",
       "Lüksemburg": "LUX", "Makedonya": "MKD", "Malta": "MLT", "Moldova": "MDA", "Karadağ": "MNE", "Hollanda": "NLD", "Norveç": "NOR",
       "Polonya": "POL", "Portekiz": "PRT", "Romanya": "ROU", "Rusya": "RUS", "Sırbistan": "SRB", "Slovakya": "SVK", "Slovenya": "SVN",
       "İsveç": "SWE", "İsviçre": "CHE", "İngiltere": "GBR", "Ukrayna": "UKR"}
EN = {"India": "IND", "Uzbekistan": "UZB", "Brazil": "BRA", "Australia": "AUS", "United States": "USA", "China": "CHN", "Türkiye": "TUR", "Pakistan": "PAK",
      "Greece": "GRC", "Spain": "ESP", "Côte d’Ivoire": "CIV", "Mali": "MLI", "Burkina Faso": "BFA", "Chad": "TCD", "Benin": "BEN"}


def _dk(y): return f"DİKKAT: {y} değeri, 2026 değil."


OZ = dict(Kaynak_URL="https://doi.org/10.7216/1300759920212812208", Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (dergi açık erişim; lisans ibaresi aranmadı)",
          Doğrulama_durumu="PDF metninden okundu")
OZG = "Hakemli derleme (Özüdoğru 2021, Tekstil ve Mühendis 28(122); birincil ICAC)"
KEN = dict(Kaynak_URL="https://doi.org/10.25308/aduziraat.1906803", Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (dergi açık erişim; lisans ibaresi aranmadı)",
           Doğrulama_durumu="PDF metninden okundu")
KENG = "Hakemli makale (Ken vd. 2026, ADÜ Ziraat Derg. 23(1); birincil ICAC)"
YOL = dict(Kaynak_URL="doğrulanmadı (editör yüklemesi; EÜFBED 1-2, 2008, Yolcu, Bayram ve Aksakal)", Erişim_tarihi="2026-12-12 (editör yüklemesi)",
           Kaynak_lisansı="Belirtilmemiş", Doğrulama_durumu="PDF metninden okundu")
YOLG = "Hakemli makale (ikincil; birincil FiBL/ZMP anketi, Richter 2008)"

# Özüdoğru Tablo 2: 2019/20 pamuk arz-kullanım (ICAC)
T2 = [("Hindistan", 13373, 464, 6205, 1878, 496, 4453, 696, 3430), ("Çin", 3300, 1758, 5800, 8885, 1554, 7250, 30, 8938), ("ABD", 4700, 923, 4336, 826, 1, 468, 3381, 1314),
      ("Brezilya", 1666, 1802, 3002, 2340, 1, 610, 1946, 2787), ("Pakistan", 2527, 522, 1320, 351, 555, 2204, 9, 12), ("Türkiye", 478, 1705, 815, 1115, 1017, 1477, 98, 1373),
      ("Özbekistan", 1340, 534, 716, 144, None, 614, 102, 144), ("Meksika", 223, 1650, 368, 226, 129, 440, 144, 138), ("Yunanistan", 291, 1219, 355, 146, 7, 16, 319, 173),
      ("Arjantin", 455, 736, 335, 320, 1, 134, 85, 437), ("Benin", 666, 467, 311, 147, None, 1, 224, 234), ("Mali", 738, 404, 299, 40, None, 2, 229, 107),
      ("Türkmenistan", 545, 519, 283, 105, None, 141, 149, 98), ("Burkina Faso", 579, 333, 193, 116, None, 3, 154, 152), ("Avustralya", 60, 2245, 134, 183, None, 2, 295, 20),
      ("Bangladeş", 46, 772, 35, 422, 1374, 1374, None, 458), ("Endonezya", 5, 621, 3, 59, 547, 560, None, 49), ("Vietnam", 1, 3000, 3, 200, 1459, 1446, None, 216)]
for ul, al, ve, ur, bs, it, tk, ih, ss in T2:
    iso = TRI[ul]; kv = dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl="2019/20", Güvenilirlik=OZG, Belge_sayfası="Tablo 2", **OZ)
    add("Üretim verim", iso, Ürün="Pamuk (lif) [ICAC, Özüdoğru 2021]", Alan=al, Alan_birimi="bin ha", Üretim=ur, Üretim_birimi="bin ton", Verim=ve, Verim_birimi="kg/ha",
        Not=_dk("2019/20") + f" Başlangıç stoku {bs}, tüketim {tk}, bitiş stoku {ss} bin ton.", **kv)
    for ak, v in (("İthalat", it), ("İhracat", ih)):
        if v is None: continue
        add("Ticaret", iso, Ürün="Pamuk (lif) [ICAC, Özüdoğru 2021]", Partner_ülke="Dünya", Akış=ak, Miktar=v, Birim="bin ton", Not=_dk("2019/20") + " Belgede boş hücreler girilmedi.", **kv)
# Tablo 3: çiftçi sayısı (2019)
for ul, n, a in (("Hindistan", 9801538, 1.2), ("Çin", 8586200, 0.4), ("ABD", 8103, 624.7), ("Brezilya", 1240, 1339), ("Pakistan", 1837000, 1.4), ("Türkiye", 245814, 2.2),
                 ("Özbekistan", 3341254, 0.3), ("Meksika", 5500, 45.5), ("Yunanistan", 47120, 5.3), ("Arjantin", 4400, 90.7), ("Benin", 214065, 2.7), ("Mali", 162755, 4.8),
                 ("Türkmenistan", 120662, 4.5), ("Burkina Faso", 325000, 2.3), ("Avustralya", 182, 450), ("Bangladeş", 80000, 0.5), ("Endonezya", 3000, 1.0), ("Vietnam", 4000, 1.3)):
    add("Bilimsel bulgu", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl=2019, DOI="10.7216/1300759920212812208", Ürün_veya_tür="Pamuk", Yöntem="Derleme (ICAC)", Örneklem="Ülke geneli",
        Sonuç=f"Pamuk üreten çiftçi sayısı {n:,}".replace(",", ".") + f"; çiftlik başına ortalama pamuk alanı {a:g} ha", Birim="çiftçi / ha", Sayfa_tablo="Tablo 3", Güvenilirlik=OZG, Not=_dk(2019), **OZ)
# Tablo 5-6: maliyet (2018/19, $/ha)
T5 = {"Hindistan": (790, 872, 1411, 1104, 621, 727, 0.41, 1.30), "Çin": (3158, 3510, 3638, 3689, 480, 451, 0.75, 2.09), "ABD": (1306, 1543, 1764, 1569, 458, 221, 0.56, 1.65),
      "Brezilya": (2115, 2264, 3149, 3033, 1034, 885, 0.50, 1.34), "Pakistan": (712, 855, 1287, 1141, 575, 529, 0.32, 1.22), "Türkiye": (2534, 2665, 2559, 2924, 25, 661, 0.59, 1.55),
      "Meksika": (2030, 2198, 2800, 2788, 770, 1045, 0.50, 1.35), "Yunanistan": (1743, 1826, 1743, 1802, 0, 261, 0.56, 1.71), "Arjantin": (570, 680, 880, 1040, 311, 641, 0.26, 1.05),
      "Mali": (614, 769, 616, 743, 2, 197, 0.54, 1.48), "Burkina Faso": (370, 395, 396, 587, 26, 294, 0.41, 1.10), "Avustralya": (1179, 1489, 2720, 2842, 1541, 2332, 0.29, 0.94),
      "Bangladeş": (1733, 1805, 2160, 2160, 427, 830, 0.58, 1.50)}
T6 = {"Hindistan": (42, 123, 55, 409, 160, 82, 0, 872), "Çin": (183, 855, 341, 1325, 454, 352, 0, 3510), "ABD": (166, 131, 153, 61, 277, 237, 518, 1543),
      "Brezilya": (203, 454, 788, 26, 643, 149, 0, 2264), "Pakistan": (27, 104, 104, 352, 125, 143, 0, 855), "Türkiye": (77, 400, 546, 1141, 371, 132, 0, 2665),
      "Meksika": (276, 360, 254, 635, 504, 168, 0, 2198), "Yunanistan": (100, 222, 411, 733, 278, 83, 0, 1826), "Arjantin": (71, 43, 109, 136, 211, 110, 0, 680),
      "Mali": (30, 175, 64, 345, 0, 62, 0, 676), "Burkina Faso": (6, 110, 39, 215, 0, 25, 0, 395), "Avustralya": (182, 122, 229, 67, 387, 309, 191, 1489),
      "Bangladeş": (4, 396, 197, 878, 258, 72, 0, 1805)}
BOL = {"Hindistan": " Bölge: Gujarat.", "Meksika": " Bölge: Chihuahua.", "Avustralya": " Sistem: orta kurak-sulanan."}
for ul, (ekk, ekl, pdk, pdl, ngk, ngl, umk, uml) in T5.items():
    to, gu, il_, isc, mak, cir, gen, top = T6[ul]
    add("Bitkisel maliyet", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli" if ul not in BOL else BOL[ul].split(": ")[1].rstrip("."), Yıl="2018/19", Ürün="Pamuk (lif bazında ekim maliyeti) [ICAC]",
        Tohum=to, Gübre=gu, Mücadele_gideri=il_, İşçilik=isc, Toplam_maliyet=top, Para_birimi="USD", Alan_birimi="ha", Güvenilirlik=OZG, Belge_sayfası="Tablo 5 ve Tablo 6",
        Not=_dk("2018/19") + f" Makine {mak}, çırçır {cir}, genel giderler {gen} $/ha (şablonda sütunu yok). Tablo 5: ekim maliyeti kütlü {ekk} / lif {ekl} $/ha; pazar değeri kütlü {pdk} / lif {pdl} $/ha; "
            f"net gelir kütlü {ngk} / lif {ngl} $/ha; üretim maliyeti kütlü {umk:g} / lif {uml:g} $/kg." + BOL.get(ul, "") +
            (" Tablo 6 toplamı (676) Tablo 5 lif ekim maliyetiyle (769) tutmuyor; belgedeki gibi." if ul == "Mali" else ""), **OZ)
# Tablo 7: devlet destekleri
T7 = {"Çin": (6040, 29, 3831, 5800, 37, 4711), "ABD": (3999, 13, 1182, 4336, 21, 2022), "Hindistan": (5610, 0, 46, 6069, 4, 590), "Türkiye": (977, 14, 310, 815, 13, 232),
      "Yunanistan": (277, 35, 213, 292, 32, 207), "İspanya": (65, 48, 69, 66, 46, 67), "Burkina Faso": (183, 10, 39, 193, 6, 24), "Mali": (276, 6, 35, 299, 12, 82),
      "Fildişi Sahili": (202, 3, 13, 211, 8, 38), "Senegal": (6, 7, 1, 6, 14, 2), "Kolombiya": (13, 0.7, 0.2, 17, 2, 0.9)}
for ul, (u1, s1, d1, u2, s2, d2) in T7.items():
    for sz, u, s, d, ek in (("2018/19", u1, s1, d1, ""), ("2019/20", u2, s2, d2, " Ön veri.")):
        add("Destek politika", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl=sz, Ürün="Pamuk (lif)", Program="Pamuk üretim desteği (ICAC hesabı; kredi ve diğer yardımlar hariç)", Tutar=d,
            Para_birimi="USD", Birim="milyon $", Güvenilirlik=OZG, Belge_sayfası="Tablo 7",
            Not=_dk(sz) + f" Üretim {u} bin ton; ortalama üretim desteği {s:g} sent/pound." + ek +
                (" ABD desteğinin 2018/19'da 371, 2019/20'da 1.130 milyon $'ı pamuğa tam bağlı değil." if ul == "ABD" else ""), **OZ)
# Ken vd. 2026 Table 3: maliyet kalemleri 2021/22 (US$/ha)
for ul, (sd, fe, ch, la, ma, gi, ot, tt) in {"Australia": (407.5, 777, 545.5, 1004, 219, 780, 0, 3733), "Brazil": (135.5, 406.6, 718.3, 232, 1243.4, 240, 8, 2983.8),
        "China": (210, 714, 485.1, 133.3, 576.7, 380, 0, 2499.1), "Türkiye": (20, 280, 304, 576, 716, 160, 0, 2056), "United States": (212, 180.4, 173.6, 116.3, 611.8, 259.6, 0, 1553.7),
        "Uzbekistan": (90, 374.3, 62.4, 291.5, 540, 75, 0, 1433.2), "India": (50.7, 110.3, 58, 447.8, 206.8, 89, 0, 962.6), "Pakistan": (43.3, 192.8, 116.9, 226.2, 133.7, 47.6, 0, 760.5)}.items():
    add("Bitkisel maliyet", EN[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl="2021/22", Ürün="Pamuk (lif bazında üretim maliyeti) [ICAC]", Tohum=sd, Gübre=fe, Mücadele_gideri=ch, İşçilik=la,
        Toplam_maliyet=tt, Para_birimi="USD", Alan_birimi="ha", Güvenilirlik=KENG, Belge_sayfası="Table 3",
        Not=_dk("2021/22") + f" Makine {ma:g}, çırçır {gi:g}, diğer {ot:g} US$/ha (şablonda sütunu yok). Table 2 sütun düzeni metinde belirsiz olduğu için alınmadı.", **KEN)
# Ken vd. Table 4: destekler
for ul, (u1, s1, d1, u2, s2, d2) in {"China": (5730, 3.7, 467, 5980, 18.3, 2413), "United States": (3815, 9.5, 801, 3150, 23.6, 1641.1), "India": (5220, 26.2, 3018, 5500, 24.5, 2972),
        "Türkiye": (833, 10.1, 186, 887, 14.6, 285.3), "Greece": (305, 30.4, 204.5, 305, 28.8, 193.6), "Spain": (52, 58.1, 66.4, 39, 72.8, 62.9),
        "Côte d’Ivoire": (216, 3.6, 17, 106, 43.1, 101), "Mali": (311, 4.4, 30.1, 176, 22.8, 88.3), "Burkina Faso": (208, 4.9, 22.5, 185, 30.2, 123.6),
        "Chad": (54, 0.9, 1.1, 46, 16.2, 16.4), "Benin": (None, None, None, 265, 13.8, 80.5)}.items():
    for sz, u, s, d in (("2021/22", u1, s1, d1), ("2022/23", u2, s2, d2)):
        if d is None: continue
        add("Destek politika", EN[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl=sz, Ürün="Pamuk (lif)", Program="Pamuk üretim desteği (ICAC; doğrudan ödeme, sınır koruması, taban fiyat, girdi, sigorta, taşıma)",
            Tutar=d, Para_birimi="USD", Birim="milyon $", Güvenilirlik="Hakemli makale (Ken vd. 2026; birincil ICAC 2023)", Belge_sayfası="Table 4",
            Not=_dk(sz) + f" Lif üretimi {u} bin ton; ortalama destek {s:g} US cent/lb." + (" ABD: ARC/PLC ödemeleri (6 ve 110 milyon $) pamuğa tam bağlı değil." if ul == "United States" else ""), **KEN)
# Yolcu, Bayram ve Aksakal 2008, Tablo 2-3: Avrupa organik tarım (2006)
YT2 = [("Arnavutluk", 1000, "0.1", 100), ("Avusturya", 361487, "13.0", 20162), ("Belçika", 29308, "2.1", 783), ("Bosna Hersek", 726, "0.0", 329), ("Bulgaristan", 4692, "0.2", 218),
       ("Hırvatistan", 6204, "0.2", 368), ("Kıbrıs", 1979, "1.3", 305), ("Çek Cumhuriyeti", 281535, "6.6", 963), ("Danimarka", 138079, "5.3", 2794), ("Estonya", 72886, "8.8", 1173),
       ("Finlandiya", 144558, "6.4", 3966), ("Fransa", 552824, "2.0", 11640), ("Almanya", 825539, "4.8", 17557), ("Yunanistan", 302256, "7.6", 23900), ("Macaristan", 122765, "2.9", 1553),
       ("İzlanda", 5512, "0.4", 27), ("İrlanda", 39947, "0.9", 1104), ("İtalya", 1148162, "9.0", 45115), ("Letonya", 118612, "7.0", 4095), ("Lihtenştayn", 1027, "29.1", 41),
       ("Litvanya", 96718, "3.5", 1811), ("Lüksemburg", 3630, "2.8", 72), ("Makedonya", 509, "0.0", 101), ("Malta", 20, "0.2", 10), ("Moldova", 11405, "0.5", 121),
       ("Karadağ", 25051, "4.8", 15), ("Hollanda", 48424, "2.5", 1448), ("Norveç", 44624, "4.3", 2583), ("Polonya", 228009, "1.5", 9187), ("Portekiz", 269374, "7.3", 1696),
       ("Romanya", 107582, "0.8", 3033), ("Rusya", 3192, "0.0", 8), ("Sırbistan", 906, "0.0", 35), ("Slovakya", 121461, "5.8", 279), ("Slovenya", 26831, "5.5", 1953),
       ("İspanya", 926390, "3.7", 17214), ("İsveç", 225385, "7.1", 2380), ("İsviçre", 125596, "11.8", 6563), ("Türkiye", 100275, "0.4", 14256), ("İngiltere", 604571, "3.8", 4485),
       ("Ukrayna", 260034, "0.6", 80)]
for ul, al, pay, cf in YT2:
    add("Üretim verim", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli" if ul != "Rusya" else "Avrupa kısmı", Yıl=2006, Ürün="Organik tarım alanı (toplam) [FiBL/ZMP, Richter 2008]", Alan=al, Alan_birimi="ha",
        Güvenilirlik=YOLG, Belge_sayfası="Tablo 2",
        Not=_dk(2006) + f" Toplam tarım alanındaki payı %{pay}; organik çiftlik sayısı {cf}. Yıl belgede '2006 sonu' olarak metinde geçiyor (Avrupa toplamı 7,4 milyon ha)." +
            (" Belgede 'Lihtenstain' yazılı." if ul == "Lihtenştayn" else "") + (" Belgede 'Luksemburg' yazılı." if ul == "Lüksemburg" else ""), **YOL)
for ul, h, p in (("İsviçre", 102, "4.5"), ("Lihtenştayn", 86, None), ("Danimarka", 80, "5.0"), ("Avusturya", 64, "5.4"), ("Almanya", 56, "2.7"), ("İngiltere", 47, "2.5"),
                 ("İsveç", 42, "2.3"), ("İtalya", 32, None), ("Hollanda", 28, "1.9"), ("Fransa", 27, "1.1"), ("Belçika", 23, "1.7")):
    add("Bilimsel bulgu", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl=2006, Ürün_veya_tür="Organik ürünler", Yöntem="Anket (Aberystwyth Üniv., Agromilagro, FiBL, ZMP; Padel)",
        Örneklem="Ülke geneli", Sonuç=f"Kişi başına yıllık organik ürün harcaması {h} €" + (f"; toplam gıda sektöründe organik payı %{p}" if p else ""), Birim="€ / %", Sayfa_tablo="Tablo 3",
        Güvenilirlik=YOLG, Not=_dk(2006) + " Yıl tabloda yazılı değil; metin 2006 verisini anlatıyor.", **YOL)
TRI.update({"Kenya": "KEN", "Sri Lanka": "LKA", "Tayland": "THA", "Japonya": "JPN", "Mısır": "EGY", "Hong Kong": "HKG"})
SPB = dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF metninden okundu")
TABD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tab_dunya.json"), encoding="utf-8"))
for t, d in TABD.items():
    for ul, vs in d["satirlar"]:
        if ul in ("Diğer", "Dünya"): continue
        for y, v in zip(d["yillar"], vs):
            add("Ticaret", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün=f"{d['urun']} [ITC; TOB Tıbbi-Aromatik SPB]", Partner_ülke="Dünya", Akış=d["akis"], Değer=v,
                Para_birimi=f"USD ({d['olcek']})", Güvenilirlik="Resmî kamu yayını (TOB SPB; birincil ITC 2020)", Belge_sayfası=f"Tablo {t}",
                Kaynak_URL="doğrulanmadı (editör yüklemesi; TOB Tıbbi ve Aromatik Bitkiler SPB 2020-2024)",
                Not=_dk(y) + f" Belgede {d['olcek']} ABD doları, bir ondalıkla yuvarlanmış (küçük değerler 0,0 görünebilir).", **SPB)
# Yem SPB Tablo 9: karma yem üretimi (2019) ve fabrika sayısı (2016)
for ul, u, f, tur in (("ABD", 214.4, 6241, "Besi, domuz, broyler"), ("Çin", 167.9, 6000, "Broyler, domuz, yumurta"), ("Brezilya", 70.4, 1572, "Broyler, domuz"),
                      ("Rusya", 40.5, 569, "Domuz, broyler"), ("Hindistan", 39.0, 1201, "Yumurta, broyler, süt"), ("Meksika", 36.2, 501, "Broyler, yumurta, domuz, süt"),
                      ("İspanya", 34.8, 845, "Domuz, besi, süt"), ("Japonya", 25.3, None, "Yumurta, domuz, besi"), ("Almanya", 25.0, None, "Domuz, besi")):
    add("Üretim verim", TRI[ul], İlçe_veya_alt_bölge="Ülke geneli", Yıl=2019, Ürün="Karma yem üretimi [ALLTECH; TOB Yem SPB]", Üretim=u, Üretim_birimi="milyon ton",
        Güvenilirlik="Resmî kamu yayını (TOB SPB; birincil ALLTECH 2018, 2020 sektör anketi)", Belge_sayfası="Tablo 9",
        Kaynak_URL="doğrulanmadı (editör yüklemesi; TOB Yem SPB 2020-2024)",
        Not=_dk(2019) + (f" Karma yem fabrika sayısı {f:,} (2016).".replace(",", ".") if f else " Fabrika sayısı belgede yok.") + f" En fazla üretilen yem türleri: {tur}.", **SPB)
# Akpan vd. (Research in Agricultural Sciences): Nijerya kredi politikası ve tarımsal üretim (ARDL)
add("Bilimsel bulgu", "NGA", İlçe_veya_alt_bölge="Ülke geneli", Yıl="1991-2021", DOI="10.17097/agricultureatauni.1430220", Ürün_veya_tür="Tarım (toplam)",
    Yöntem="ARDL sınır testi ve hata düzeltme modeli; bağımlı değişken tarımsal brüt üretim endeksi (2014-2016=100)", Örneklem="Nijerya, yıllık; CBN ve FAO verisi",
    Sonuç="Uzun dönem (metin): kredi faizi %1 artışı tarımsal üretimi %0,49 azaltıyor; özel sektöre iç kredi %1 artışı %1,23 azaltıyor; ACGSF kredileri %1 artışı %0,07 artırıyor. "
          "Kısa dönem (Tablo 6): D(LEN) -0,336351 (p 0,0000); D(DCPS) -0,155891 (p 0,0005); D(ACG) 0,030449 (p 0,0135); D(CAG) -0,012291 (p 0,6126, anlamsız); ECM(-1) -0,184222 (p 0,0001); R2 0,887455; sınır testi F 5,659 (%1 üst kritik değer 4,37).",
    Birim="esneklik / katsayı", Sayfa_tablo="Tablo 4-6 ve metin", Sınırlama="Nijerya'ya özgü; Türkiye için doğrudan aktarılamaz",
    Kaynak_URL="https://doi.org/10.17097/agricultureatauni.1430220", Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (dergi açık erişim; lisans ibaresi aranmadı)",
    Güvenilirlik="Hakemli makale", Doğrulama_durumu="PDF metninden okundu", Not="DİKKAT: 1991-2021 değeri, 2026 değil. Dönem metinden (1991-2021).")
