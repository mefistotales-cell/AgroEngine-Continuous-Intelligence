import json,sys
G=json.load(open('xl_kod/mekan_govde.json'));M=json.load(open('xl_kod/mekan.json'));E1=json.load(open('xl_kod/mekan_ek1xy.json'))
E1={(k.replace(' Ek Tablo 1. devamı...','')):v for k,v in E1.items()}
G['T1']={'2010':'79','2011':'90','2012':'99','2013':'103','2014':'101','2015':'91'}
MKD=dict(G=G,ek1=E1,ek2=M['ek2'],ek3=M['ek3'],ek4=M['ek4'])
code = "\n# ===== MEKANİZASYON SPB 2018-2022 (editör yüklemesi 2026-12-12) =====\nMKD = " + repr(MKD) + "\n" + r'''
M["mekan"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB Tarımsal Mekanizasyon Sektör Politika Belgesi 2018-2022)",
    baslik="Tarımsal Mekanizasyon Sektör Politika Belgesi 2018-2022", yazar="T.C. Tarım ve Orman Bakanlığı, TAGEM", yil=2018,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
m = M["mekan"]
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2018, Başlık=m["baslik"], Yazar=m["yazar"], Yayın_yılı=2018, Dil="Türkçe", Tam_metin_URL=m["url"], Lisans=m["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik="Resmî kamu yayını (TOB TAGEM)",
    Not="Hakemli makale değil; resmî sektör politika belgesi. Tablo 25 (sorun alanları/eylem planı) sayısal veri değil, girilmedi.", **mk("mekan", "Künye"))
MG = lambda b: f"Resmî kamu yayını (ikincil; birincil {b})"
def dik(y_, ek=None): return f"DİKKAT: {y_} değeri, 2026 değil." + (" " + ek if ek else "")
def mv(y_, tur, x, sf, b, yas=None, guc=None, not_=None):
    if x in ("-", None): return
    add("Makine varlığı", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Makine_türü=tur, Adet=nd(x), Yaş_grubu=yas, Güç_sınıfı=guc, Güvenilirlik=MG(b), Not=dik(y_, not_), **mk("mekan", sf))
# Ek Tablo 1: traktör ve biçerdöver sınıfları Ek Tablo 2-3 ile birebir aynı (denetlendi) -> mükerrer satır üretilmez
for tur, v in MKD["ek1"].items():
    if tur.startswith("Traktör - ") or tur.startswith("Biçerdöver"): continue
    for y_, x in sorted(v.items()):
        if "#" in x:
            add("Makine varlığı", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Makine_türü=tur, Adet=None, Güvenilirlik=MG("TOB 2017"),
                Not=dik(y_, "Değer bilinmiyor: belgede hücre '######' (sütun taşması) olarak basılmış; tahmin edilmedi."), **mk("mekan", "Ek Tablo 1, s.58-63"))
            continue
        ek = "1991-2001 serisi; TÜİK 2002'de sınıflamayı değiştirdiği için bu türün 2002 sonrası değeri belgede yok." if len(v) == 11 else None
        mv(y_, tur, x, "Ek Tablo 1, s.58-63", "TOB 2017", not_=ek)
EK2C = [("Toplam (tarımda kullanılan)", None), ("Traktör, tek akslı (el traktörü)", "1-5 BG"), ("Traktör, tek akslı (el traktörü)", "5 BG'den fazla"),
        ("Traktör, iki akslı (dört teker)", "1-10 BG"), ("Traktör, iki akslı (dört teker)", "11-24 BG"), ("Traktör, iki akslı (dört teker)", "25-34 BG"),
        ("Traktör, iki akslı (dört teker)", "35-50 BG"), ("Traktör, iki akslı (dört teker)", "50 BG'den fazla"), ("Traktör, iki akslı (dört teker)", "51-70 BG"),
        ("Traktör, iki akslı (dört teker)", "70 BG'den fazla"), ("Traktör, paletli (tırtıllı)", "Tüm güçler")]
for y_, v in sorted(MKD["ek2"].items()):
    for (tur, guc), x in zip(EK2C, v):
        nt = "Belge 2002'den itibaren sınıfları yeniden düzenledi (50+ BG yerine 51-70 ve 70+ BG)." if int(y_) >= 2002 and guc in ("51-70 BG", "70 BG'den fazla") else None
        if tur.startswith("Toplam"):
            tur, nt = "Traktör (toplam, tarımda kullanılan)", "Bileşenlerin toplamı her yıl bu değere eşit (denetlendi)." + (" Tablo 17'de 2000 için 942.441 (Veri çelişki: mekan_traktor_tarimda_2000)." if y_ == "2000" else "")
        if tur.startswith("Traktör, paletli"): nt = "Ek Tablo 1'deki 'Tırtıllı' dört güç sınıfının 1991-2001 toplamına eşit (denetlendi). Belge başlığında iki akslı sütun grubu 'İKİ AKSLI (TIRTILLI)' yazıyor; Ek Tablo 1 bunları 'Dört Teker' olarak adlandırıyor."
        if y_ == "2002" and guc == "5 BG'den fazla": nt = "UYARI: 2002 değeri (15.689) 2001 (8.727) ve 2003 (10.896) arasında sıçrama yapıyor; belgede açıklama yok, belgedeki gibi girildi."
        mv(y_, tur, x, "Ek Tablo 2, s.63", "TOB 2017", guc=guc, not_=nt)
for y_ in ("2017",):
    mv(y_, "Traktör (toplam, tarımda kullanılan)", MKD["G"]["T17"][y_][0], "Tablo 17, s.29", "TÜİK 2018", not_="2016'ya kadar değerler Ek Tablo 2 ile aynı; 2017 yalnız Tablo 17'de.")
for y_, v in sorted(MKD["G"]["T17"].items()):
    mv(y_, "Traktör (toplam, tarım dışı kullanım dahil)", v[1], "Tablo 17, s.29", "TÜİK 2018", not_="Trafik kayıtlı tüm traktörler; tarım dışı ve çalışmayan traktörler dahil (belge metni).")
EK3C = [None, "0-5", "6-10", "11-20", "20+"]
for y_, v in sorted(MKD["ek3"].items()):
    for yas, x in zip(EK3C, v):
        mv(y_, "Biçerdöver (kendi yürür)", x, "Ek Tablo 3, s.64", "TOB 2017", yas=yas or "Toplam",
           not_=("Yaş grupları toplamı her yıl bu değere eşit (denetlendi); Ek Tablo 1 biçerdöver serisi (1991-2001) ile 2000-2001 aynı." if yas is None else "Yaş grubu verisi 2002'den itibaren derleniyor (dipnot)."))
for yas, x in (("1-24", "941.756"), ("25+", "816.547"), ("Toplam", "1.758.303")):
    mv(2016, "Traktör", x, "Tablo 18, s.30", "TARMAKBİR 2017", yas=yas, not_="TARMAKBİR toplamı (1.758.303) Tablo 17'deki TÜİK 2016 toplamından (1.765.764) farklı (Veri çelişki: mekan_traktor_toplam_2016).")
for yas, x in (("40+", "416.122"), ("35-39", "120.588"), ("30-34", "159.586"), ("25-29", "120.251")):
    mv(2016, "Traktör", x, "Tablo 19, s.30", "TARMAKBİR 2017", yas=yas, not_="25+ yaş grubunun kırılımı; toplam 816.547 (Tablo 18 ile aynı).")
# --- Ticaret (Tablo 8-15) ---
def mt(y_, ur_, ulke, akis, deg=None, adet=None, sf="", not_=None):
    if (deg in ("-", None)) and adet is None: return
    add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=int(y_), Ürün=ur_, HS_kodu="belgede belirtilmemiş", Partner_ülke=ulke, Akış=akis, Miktar=nd(adet) if adet else None, Birim="adet" if adet else None,
        Değer=nd(deg) if deg not in ("-", None) else None, Para_birimi="USD (bin)" if deg not in ("-", None) else None, Güvenilirlik=MG("TÜİK 2018"), Not=dik(y_, not_), **mk("mekan", sf))
for y_, (a, d) in MKD["G"]["T8"].items(): mt(y_, "Traktör", "Dünya", "İhracat", d, a, "Tablo 8, s.24")
for y_, (a, d) in MKD["G"]["T10"].items(): mt(y_, "Traktör", "Dünya", "İthalat", d, a, "Tablo 10, s.25")
for y_, (d,) in MKD["G"]["T12"].items(): mt(y_, "Tarım alet-ekipmanı (traktör hariç)", "Dünya", "İhracat", d, sf="Tablo 12, s.26")
for y_, (d,) in MKD["G"]["T14"].items(): mt(y_, "Tarım alet-ekipmanı (traktör hariç)", "Dünya", "İthalat", d, sf="Tablo 14, s.27")
def nsum(v): return sum(nd(x) or 0 for x in v if x != "-")
for key, tot, tk, ur_, akis, sf, ul in (("T9", "T8", 1, "Traktör", "İhracat", "Tablo 9, s.24", ["ABD", "İtalya", "Ukrayna", "Güney Afrika", "Irak", "Diğer"]),
        ("T11", "T10", 1, "Traktör", "İthalat", "Tablo 11, s.25", ["İtalya", "Hindistan", "Fransa", "Japonya", "ABD", "Diğer"]),
        ("T13", "T12", 0, "Tarım alet-ekipmanı (traktör hariç)", "İhracat", "Tablo 13, s.26", ["Azerbaycan", "Irak", "İran", "Cezayir", "İtalya", "Diğer"]),
        ("T15", "T14", 0, "Tarım alet-ekipmanı (traktör hariç)", "İthalat", "Tablo 15, s.27", ["Polonya", "Almanya", "İtalya", "Çin", "Hollanda", "Diğer"])):
    for y_, v in MKD["G"][key].items():
        fark = nd(MKD["G"][tot][y_][tk]) - nsum(v)
        nt = None
        if key == "T13": nt = "Tablo başlığı bozuk basılmış ('İran Cezayir Cezayir'); 6 değer sütunu Azerbaycan, Irak, İran, Cezayir, İtalya, Diğer olarak okundu — her yıl satır toplamı Tablo 12 toplamıyla ±1 tutuyor (kanıt)."
        if abs(fark) > 1: nt = (nt + " " if nt else "") + f"UYARI: Bu yılın ülke toplamı ({nsum(v):,}) {tot.replace('T','Tablo ')} toplamından {fark:,} bin USD az; belgede açıklanmıyor (Veri çelişki: mekan_{key.lower()}_{y_})."
        elif fark: nt = (nt + " " if nt else "") + "Ülke toplamı ile genel toplam arasında 1 bin USD yuvarlama farkı var."
        for u, x in zip(ul, v):
            mt(y_, ur_, u, akis, x, sf=sf, not_=nt)
        if abs(fark) > 1:
            celiski("mekan", f"{sf} ve {tot.replace('T','Tablo ')}", int(y_), f"mekan_{key.lower()}_{y_}", f"{ur_} {akis.lower()} {y_}: ülkeler toplamı ve genel toplam", sf.split(',')[0] + " (ülkeler toplamı)", nsum(v),
                    tot.replace('T', 'Tablo '), nd(MKD["G"][tot][y_][tk]), "USD (bin)", "Aynı belgede tablo içi tutarsızlık (TÜİK 2018 kaynaklı iki tablo)",
                    "Genel toplam için Tablo " + tot[1:] + " değerini kullanın; ülke paylarını bu yıl için yorumlarken dikkat." + (" 2000'de Tablo 11 yalnız 'Diğer' (453) veriyor; diğer ülke hücreleri '-'." if key == "T11" else ""))
# --- Dünya kıyas (Tablo 1-5, UNCOMTRADE 2017 / VDMA 2017) ---
for key, konu, ul, sf in (("T2", "Traktör ihracatı", ["Almanya", "ABD", "İtalya", "Japonya", "Fransa"], "Tablo 2, s.20"), ("T3", "Traktör ithalatı", ["ABD", "Fransa", "Almanya", "Kanada", "İngiltere"], "Tablo 3, s.20"),
                          ("T4", "Tarım ekipmanı ihracatı", ["Almanya", "ABD", "Çin", "İtalya", "Hollanda"], "Tablo 4, s.21"), ("T5", "Tarım ekipmanı ithalatı", ["ABD", "Almanya", "Fransa", "Kanada", "İngiltere"], "Tablo 5, s.22")):
    for y_, v in MKD["G"][key].items():
        tr = nd(v[5])
        for u, x in list(zip(ul, v[:5])) + [("Diğer ülkeler", v[6]), ("Dünya toplamı", v[7])]:
            kiyas("mekan", sf, int(y_), konu, tr, u, nd(x), "milyon USD", yfark="Aynı kaynak (UNCOMTRADE 2017), aynı tanım", not_=dik(y_, "Satır toplamı tablo toplamıyla tutuyor (denetlendi)."))
bulgu("mekan", "Tablo 1, s.19", "Sektör istatistiği (VDMA 2017)", "Dünya", "Dünya tarım makineleri imalatı (milyar Euro): " + ", ".join(f"{y} {v}" for y, v in MKD["G"]["T1"].items()) + ".", "milyar EUR", yil="2010-2015", ur="Tarım makineleri",
      not_="DİKKAT: 2010-2015 değerleri, 2026 değil.")
bulgu("mekan", "Tablo 6, s.23", "İdari kayıt (TOB 2018)", "Türkiye", "Traktör / alet-ekipman imalatı (adet): " + "; ".join(f"{y} {a} / {b}" for y, (a, b) in MKD["G"]["T6"].items())
      + ". Metin: 2000-2017 traktör imalatı %111,4, ekipman %103 arttı.", "adet", yil="2000-2017", ur="Tarım makineleri", not_="DİKKAT: 2000-2017 değerleri, 2026 değil.")
bulgu("mekan", "Tablo 7, s.23", "Dış ticaret grup payı (TARMAKBİR 2017)", "Türkiye 2016", "İhracat payı % (traktör hariç %): traktör 55; sulama 1,9 (4,2); ilaçlama 2,4 (5,3); sulama-ilaçlama aksam 1,3 (2,9); yükleyici 0 (0,1); toprak işleme-ekim-gübre-bakım 13,2 (29,3); hasat-harman-biçme-balya 9,8 (21,7); süt sağma 2,8 (6,2); diğer 12,3 (27,4); römork 1,1 (2,5); el traktörü 0,2 (0,5). "
      "İthalat payı %: traktör 56,5; sulama 2,8 (6,5); ilaçlama 1,2 (2,7); aksam 4,2 (9,6); yükleyici 0,6 (1,5); toprak işleme vb. 2,7 (6,3); hasat vb. 25,6 (58,8); süt sağma 1,9 (4,3); diğer 4,1 (9,4); römork 0 (0,1); el traktörü 0,4 (0,9).", "%", yil=2016, ur="Tarım makineleri",
      not_="DİKKAT: 2016 değeri, 2026 değil.")
bulgu("mekan", "Tablo 16, s.28 ve Ek Tablo 4, s.64", "Pazar satış kaydı (TARMAKBİR 2017)", "Türkiye", "Traktör pazarı (yıllık satış, adet): " + ", ".join(f"{y} {MKD['ek4'][y]}" for y in sorted(MKD["ek4"])) + ". Tablo 16 (2000-2016) Ek Tablo 4 ile birebir aynı (denetlendi).",
      "adet", yil="1960-2016", ur="Traktör", sin="Satış (pazar), stok değil",
      not_="DİKKAT: 1960-2016 değerleri, 2026 değil. UYARI: 2007 değeri 34.996, 2005 ile birebir aynı; 1996 değeri 4.997 (1995: 43.706, 1997: 54.731) olağandışı düşük. İkisi de belgedeki gibi bırakıldı; olası yazım hatası, birincil TARMAKBİR serisiyle doğrulanmalı (Veri çelişki: mekan_ek4_1996, mekan_ek4_2007).")
for y_, deg, neden in (("1996", "4.997", "Komşu yıllar 43.706 (1995) ve 54.731 (1997); bir basamak düşmüş olabilir"), ("2007", "34.996", "2005 değeriyle birebir aynı; kopyalama hatası olabilir")):
    celiski("mekan", "Ek Tablo 4, s.64", int(y_), f"mekan_ek4_{y_}", f"Traktör pazarı {y_}", "Ek Tablo 4", deg, "Seri içi tutarlılık", "olağandışı", "adet", "Olası yazım hatası (tek kaynak)", neden + ". Düzeltme için birincil TARMAKBİR kaydı gerekli; değer değiştirilmedi.")
FT = [("Türk Traktör", "50.000", "46.031", "92", "88"), ("Tümosan", "45.000", "7.617", "17", "72"), ("Başak", "10.000", "4.405", "44", "-"), ("Yağmur", "250", "66", "26", "-"), ("Hattat", "20.000", "4.715", "24", "76"),
      ("Erkunt", "6.000", "4.877", "81", "67"), ("Same Deutz", "5.000", "3.837", "77", "30"), ("Basmacıoğlu", "450", "37", "8", "-"), ("Taral", "500", "27", "5", "-")]
bulgu("mekan", "Tablo 20, s.31", "Firma beyanı (TOB 2017); yerlilik STB 2018", "9 traktör imalatçısı, 2016", "Kapasite / üretim (adet) / kapasite kullanımı % / yerlilik %: " + "; ".join(f"{a}: {b} / {c} / {d} / {e}" for a, b, c, d, e in FT)
      + ". Kapasite kullanım oranları üretim÷kapasite ile tutuyor (denetlendi). 9 firmanın üretim toplamı 71.612 adet.", "adet, %", yil=2016, ur="Traktör",
      not_="DİKKAT: 2016 değeri, 2026 değil. Metin '9 firma toplam imalatın yaklaşık %94'ü' diyor; 71.612 ÷ 2016 imalatı 72.157 (Tablo 6) = %99,2; %94 ancak 2017 imalatına (76.324) bölünürse çıkıyor (Veri çelişki: mekan_t20_pay). Türk Traktör payı %63,8 = 46.031 ÷ 72.157 (tutuyor).")
celiski("mekan", "Tablo 20 ve metin s.31; Tablo 6", 2016, "mekan_t20_pay", "9 traktör firmasının imalattaki payı", "Belge metni", "%94", "Hesap: Tablo 20 üretim toplamı ÷ Tablo 6 2016 imalatı", "%99,2", "%",
        "Metin farklı yılın paydasını kullanmış görünüyor", "71.612 ÷ 76.324 (2017) = %93,8 ≈ %94.")
bulgu("mekan", "Tablo 21, s.32", "İdari kayıt (TOB 2018)", "6 traktör firması, 2017", "Personel (idari / teknik / usta / işçi / toplam): Türk Traktör 788 / - / - / 2.245 / 3.033; Erkunt 169 / - / - / 185 / 354; Same Deutz 55 / - / - / 77 / 132; Yağmur 14 / 9 / 6 / 87 / 116; Hattat 40 / - / - / 54 / 94; Hars 6 / 8 / 6 / 38 / 58; toplam 1.072 / 17 / 12 / 2.686 / 3.787.",
      "kişi", yil=2017, ur="Traktör", not_="DİKKAT: 2017 değeri, 2026 değil. Satır ve sütun toplamları tutuyor (denetlendi); boş hücreler kaynakta boş.")
bulgu("mekan", "Tablo 22, s.33", "İdari kayıt (TOB 2018)", "Tarım alet-makine imalatçıları", "Personel (idari / teknik / usta / işçi / çırak / toplam): " + "; ".join(f"{y}: " + " / ".join(v) for y, v in MKD["G"]["T22"].items()) + ".",
      "kişi", yil="2000-2017", ur="Tarım makineleri", not_="DİKKAT: 2000-2017 değerleri, 2026 değil. Satır toplamları tutuyor (denetlendi).")
for key, sf, kim in (("T23", "Tablo 23, s.35", "Kamu Ar-Ge harcaması, sosyo-ekonomik amaç: Tarım"), ("T24", "Tablo 24, s.36", "Yükseköğretim Ar-Ge harcaması, bilim dalı: Tarım")):
    bulgu("mekan", sf, "Ar-Ge faaliyetleri araştırması (TÜİK 2017)", "Türkiye", kim + " (bin TL; cari toplam / personel / diğer / yatırım toplam / makine-teçhizat / sabit tesis): " + "; ".join(f"{y}: " + " / ".join(v) for y, v in MKD["G"][key].items()) + ".",
          "bin TL (cari)", yil="2000-2015", ur="Tarım (Ar-Ge)",
          not_="DİKKAT: 2000-2015 değerleri, 2026 değil. Alt kalemler bazı yıllarda toplamdan ±1 bin TL farklı (yuvarlama)." + (" 2010 sabit tesis belgede '6 986' (boşluklu) basılmış; 24.025 - 17.039 = 6.986 ile doğrulandı." if key == "T24" else ""))
bulgu("mekan", "s.30-31 metin", "Belge hesabı (TARMAKBİR 2017; Evcim ve Ertuğrul 2017)", "Türkiye", "Traktör kendine yeterlilik oranı 2016: %103. 2017 traktör dış ticaret açığı 12.417 adet, yaklaşık 26 milyon USD; ekipmanda 2017'de yaklaşık 49 milyon USD fazla. "
      "Hasat makineleri ekipman ithalatının %50-70'i. Traktör güç dağılımı (örneklem): 50-55 HP %53,7; 60-65 HP %29; 75-85 HP %14,9; 95+ HP %2,4; yıllık kullanım 405,3 / 425,6 / 537,06 / 538,5 saat; ortalama 443,4 saat. Sektörde 1.115 firma (TOB 2016), traktörde 30 firma, yaklaşık 150 yalnız ithalatçı.",
      "%, saat, adet", yil="2016-2017", ur="Tarım makineleri", not_="DİKKAT: 2016-2017 değerleri, 2026 değil.")
celiski("mekan", "Ek Tablo 2, s.63 ve Tablo 17, s.29", 2000, "mekan_traktor_tarimda_2000", "Tarımda kullanılan traktör sayısı 2000", "Ek Tablo 2 (TOB 2017)", 941835, "Tablo 17 (TÜİK 2018)", 942441, "adet",
        "Kaynak/revizyon farkı (2001-2016 iki tablo birebir aynı)", "Makine varlığı'nda Ek Tablo 2 değeri tutuldu.")
celiski("mekan", "Tablo 17 ve Tablo 18, s.29-30", 2016, "mekan_traktor_toplam_2016", "Toplam traktör sayısı 2016", "Tablo 17 (TÜİK 2018)", 1765764, "Tablo 18 (TARMAKBİR 2017)", 1758303, "adet",
        "Kaynak farkı (TÜİK kayıt vs TARMAKBİR yaş dağılımı)")
'''
s=open('xl_kod/ek2.py',encoding='utf-8').read()
mark="# ===== TUTARLILIK SONİŞLEMİ"
assert s.count(mark)==1 and "MEKANİZASYON SPB" not in s
s=s.replace(mark, code+"\n"+mark)
open('xl_kod/ek2.py','w',encoding='utf-8').write(s)
print('ok')
