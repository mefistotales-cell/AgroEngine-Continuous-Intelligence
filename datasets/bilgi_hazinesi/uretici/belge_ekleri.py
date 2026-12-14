"""12 Aralık 2026'da editörün yüklediği belgelerden birebir değerler (sayılar belgedeki gibi; yalnız TR sayı biçimi okunur)."""
HATAY = dict(url="https://doi.org/10.37908/mkutbd.1321727", lis="CC BY-NC 4.0 (makalede yazılı; ticari kullanım yasak)",
             kunye="Çelik AD, Sarıoğlu T. 2023. MKÜ Tarım Bil. Derg. 28(3):606-615", orn="Hatay 7 ilçe (Kırıkhan, Antakya, Altınözü, Yayladağı, Reyhanlı, Hassa, Kumlu), 104 işletme anketi")
# (girdi, değer, birim, N, sayfa)
HATAY_GIRDI = [
 ("Gübre 18-46", 22.89, "kg/da", 65, "Çizelge 8, s.612"), ("Gübre 20-20", 29.89, "kg/da", 19, "Çizelge 8, s.612"),
 ("Gübre 15-15-15", 27.33, "kg/da", 15, "Çizelge 8, s.612"), ("Şeker gübresi", 33.33, "kg/da", 3, "Çizelge 8, s.612"),
 ("Üre", 43.49, "kg/da", 98, "Çizelge 8, s.612"), ("26 Nitrat", 27.22, "kg/da", 18, "Çizelge 8, s.612"),
 ("Toplam gübre", 72.34, "kg/da", 104, "Çizelge 8, s.612"), ("Yaprak gübresi", 223.10, "cc/da", 50, "Çizelge 8, s.612"),
 ("Tohum", 28.97, "kg/da", 104, "Çizelge 8, s.612 (özet 28.87 yazıyor)"),
 ("Herbisit", 148.32, "cc/da", 100, "Çizelge 8, s.612"), ("İnsektisit", 63.38, "cc/da", 71, "Çizelge 8, s.612"),
 ("Fungusit", 171.19, "cc/da", 97, "Çizelge 8, s.612"), ("Toplam zirai ilaç", 345.55, "cc/da", 104, "Çizelge 8, s.612"),
 ("Sürüm sayısı", 4.30, "adet", 104, "Çizelge 9, s.612"), ("Makine gücü (biçerdöversiz)", 1.24, "sa/da", 104, "Çizelge 9, s.612"),
 ("Makine gücü (biçerdöverli)", 1.34, "sa/da", 104, "Çizelge 9, s.612"), ("Mazot (biçerdöversiz)", 12.82, "lt/da", 104, "Çizelge 9, s.612"),
 ("Mazot (biçerdöverli)", 14.94, "lt/da", 104, "Çizelge 9, s.612"), ("Sulama sayısı", 0.90, "adet", 97, "Çizelge 9, s.612"),
 ("Elektrik tüketimi (sulama)", 51.54, "KW/da (makaledeki birim)", 28, "Çizelge 9, s.612"), ("Mazot (sulama)", 3.21, "lt/da", 39, "Çizelge 9, s.612"),
 ("Yevmiyeli işçi sayısı", 2.45, "kişi/işletme", 102, "Çizelge 7, s.611"), ("Çalışılan gün sayısı", 7.90, "gün", 103, "Çizelge 7, s.611"),
 ("Kiralanan alan", 72.49, "da/işletme", 86, "Çizelge 7, s.611"),
]
HATAY_ILCE_2021 = [("Kırıkhan",155500,77991),("Antakya",85000,43500),("Reyhanlı",65535,33643),("Altınözü",93718,29362),("Kumlu",31673,16706),
 ("Hassa",32125,16288),("Arsuz",17600,8941),("Yayladağı",28565,8888),("Samandağ",8450,3369),("Belen",5750,2961),("İskenderun",7540,2565),
 ("Erzin",5250,1834),("Dörtyol",2700,1305),("Defne",1100,374),("Payas",482,233)]
CORUM = dict(url="doğrulanmadı (editör yüklemesi: çorum_yıllık_faaliyet_03_02_206.pdf; Çorum İl Tarım ve Orman Müdürlüğü 2025 faaliyet raporu)",
             lis="Belirtilmemiş (kamu kurumu raporu)")
GUM = dict(url="doğrulanmadı (editör yüklemesi: 2025_Yılı_Faaliyet_Raporu.pdf; Gümüşhane İl Tarım ve Orman Müdürlüğü, Ocak 2026)",
           lis="Belirtilmemiş (kamu kurumu raporu)")
# Çorum Tablo 3: ürün, alan2023 ha, alan2024 ha, üretim2023 t, üretim2024 t
CORUM_T3 = [("Buğday (Durum Buğdayı Hariç)",153916,154209,450895,339410),("Arpa",106615,106076,321962,250657),("Ayçiçeği (yağlık)",48789,46959,134222,97088),
 ("Nohut",23853,25096,32435,35319),("Tritikale",24098,20841,98844,62259),("Kuru soğan",7481,8887,306550,237639),("Şekerpancarı",7130,6986,443227,430883),
 ("Çeltik",6196,6708,51802,54720),("Mercimek (yeşil)",3149,4245,3797,4899),("Yulaf (yeşil ot)",3430,3253,46853,42822),("Mısır (silaj)",3170,3029,169890,149740),
 ("Fiğ (adi) (yeşil ot)",2494,2121,33191,28524),("Yonca (yeşil ot)",2032,2055,76748,72918)]
# Destekler: (yıl, program, uygunluk metni, tutar, sayfa/tablo, not)
CORUM_DESTEK = [
 (2024,"Mazot ve Gübre Desteği","43.891 işletme; 3.134.643,201 da",554263339.19,"Tablo 13, s.30",None),
 (2024,"Hububat Baklagil ve Dane Mısır Destekleri","29.161 işletme; 1.661.035,791 da",541775918.06,"Tablo 13, s.30",None),
 (2024,"İyi Tarım Uygulamaları Desteklemeleri","19 işletme; 1.063,329 da",116966.19,"Tablo 13, s.30",None),
 (2024,"Katı Organik Organomineral Gübre Desteği","1.189 işletme; 90.451,593 da",3618063.72,"Tablo 13, s.30",None),
 (2024,"Küçük Aile İşletmesi Desteği","29 işletme; 99,296 da",19859.20,"Tablo 13, s.30",None),
 (2024,"Sertifikalı Fidan Kullanım Desteklemeleri","6 işletme; 71,835 da",70635.00,"Tablo 13, s.30",None),
 (2024,"Sertifikalı Tohum Kullanım Desteği","5.919 işletme; 297.825,629 da",19431951.96,"Tablo 13, s.30",None),
 (2024,"Sertifikalı Tohum Üretim Desteği","6 işletme; 13.073.925 kg",2241974.50,"Tablo 13, s.30",None),
 (2024,"Yağlı Tohumlar Fark Ödemesi Desteği","6.786 işletme; 280.132,911 da",98231962.59,"Tablo 13, s.30",None),
 (2024,"Yem Bitkileri Desteklemeleri","951 işletme; 26.532,467 da",6220654.80,"Tablo 13, s.30",None),
 (2024,"Fındık Alan Bazlı Gelir Desteği","1 işletme; 2,968 da",504.56,"Tablo 13, s.30",None),
 (2024,"TOPLAM (bitkisel)","87.958 işletme; 5.491.859,020 da",1225991830.00,"Tablo 13, s.30",None),
 (2025,"Sertifikalı Fidan Kullanım Desteklemeleri","10 işletme; 74,343 da",90698.46,"Tablo 13, s.30",None),
 (2025,"Sertifikalı Tohum Kullanım Desteği","7682 işletme; 426.616,235 da",52006087.85,"Tablo 13, s.30",None),
 (2025,"Zirai Don Desteği","6534 işletme; 40.127,372 da",192422.94,"Tablo 13, s.30","DİKKAT: aynı raporun metni (s.52-53) zirai don için '6.400 üreticimize toplam 192 Milyon 552 Bin TL' diyor; tablo değeriyle çelişiyor."),
 (2025,"TOPLAM (bitkisel)","14.176 işletme; 466.817,95 da",52289209.254,"Tablo 13, s.30","Tablodaki toplam değer belgedeki gibi."),
 (None,"Buzağı-Malak Desteklemesi","55.176 hayvan",120954800,"Tablo 6, s.37","Yıl tabloda yazmıyor."),
 (None,"Kuzu-Oğlak Desteklemesi","70.831 hayvan",18574500,"Tablo 6, s.37","Yıl tabloda yazmıyor."),
 (None,"Besilik Erkek Sığır Desteklemesi","1.554 hayvan",1741850,"Tablo 6, s.37","Yıl tabloda yazmıyor."),
 (2024,"Çiğ Süt Desteklemesi (2024)","1.584 işletme",33844799,"Tablo 6, s.37",None),
 (2025,"Çiğ Süt Desteklemesi (2025-Eylül)","1.477 işletme",None,"Tablo 6, s.37","Tabloda '37.315,549' yazıyor; diğer satırlarla biçimi uyuşmuyor, tutar olarak alınmadı."),
 (None,"Su Ürünleri Desteklemesi","19.990 kg",35262.36,"Tablo 6, s.37","Yıl tabloda yazmıyor."),
 (None,"Arılı Kovan Desteklemesi","32.440 kovan",3601526,"Tablo 6, s.37","Yıl tabloda yazmıyor."),
 (None,"Hayvan Hastalıkları Tazminatları","1.097",96301567,"Tablo 6, s.37","Yıl tabloda yazmıyor."),
 (None,"TOPLAM (hayvancılık)",None,310281402,"Tablo 6, s.37",None),
 (2024,"Halk Elinde Manda Islahı","99 işletme; 1.068 baş",5693550,"s.37",None),
 (2025,"Halk Elinde Manda Islahı","107 işletme; 1.116 baş",8794500,"s.37",None),
]
GUM_DESTEK = [(2025,p,f"{n} işletme",t,"Tablo 11, s.24",None) for p,n,t in [
 ("Mazot – Gübre","5.120",45073394.00),("Fındık Alan Bazlı","1.013",1305936.00),("Küçük Aile İşletmesi","21",15301.00),("Zeytinyağı Fark Ödemesi","1",6649.00),
 ("Hububat Baklagil Fark Ödemesi","949",32873807.00),("Katı Organik-Organomineral Gübre","7",27187.84),("Yem Bitkileri Desteği","830",4014157.00),
 ("İyi Tarım Uygulamaları","13",34589.22),("Zirai Don Desteği","1004",14998772.00),("Organik Arıcılık","5",95750.00),("TOPLAM (bitkisel)","8.963",98445543.00)]] + \
 [(2024,p,f"{n} dosya",t,"Tablo 18, s.26",None) for p,n,t in [("Çiğ Süt","33",558986.86),("Buzağı","4.297",26178834.35),("Anaç-Manda","13",26000.00),
 ("Erkek Sığır","13",40000.00),("Hay. Hast. Taz.","52",3870978.01),("Anaç-Koyun","114",1729800.00),("Sürü Yöneticisi","4",120000.00),("Sürü Büyütme","89",936000.00),
 ("Su Ürünleri","19",1725273.32),("Arılı Kovan","596",4639610.00),("Düve Alım Desteği","6",1170000.00),("Atık Desteği","2",10000.00),("TOPLAM (hayvancılık)","5.238",41005482.54)]] + \
 [(2025,p,f"{n} dosya",t,"Tablo 18, s.26",("Metin (s.25) 2025 hayvancılık desteğini 58.424.368,23 ₺ diyor; tablo toplamıyla çelişiyor." if p.startswith("TOPLAM") else None)) for p,n,t in [
 ("Çiğ Süt","117",1188961.00),("Buzağı-Malak","5.316",44486300.00),("Su Ürünleri","18",1014015.00),("Erkek Sığır","7",22750.00),("Hay. Hast. Taz.","64",6350299.00),
 ("Kuzu-Oğlak Desteği","90",2286000.00),("Arılı Kovan","595",4639870.00),("Atık Desteği","1",10000.00),("TOPLAM (hayvancılık)","6.208",59998195.00)]]
# TARSİM Tablo 25 (2025): ilçe, poliçe, sig.ett.prim, destek prim, toplam prim, sigorta bedeli
GUM_TARSIM = [("Kelkit",1948,6210383,6240472,12450855,928988639),("Köse",1290,1667753,1686136,3353889,265076585),("Kürtün",332,2328548,2473267,4801815,273668149),
 ("Merkez",492,1884370,1901080,3785450,460859609),("Torul",558,2029208,1995375,4024583,454397612),("Şiran",1182,2234400,2243770,4478170,384895716),
 ("Toplam",5802,16354663,16540100,32894763,2767886310)]
# Hayvan varlığı: (il, yıl, tür, sayı metni, sayı, tablo, not)
HAYVAN = [("Çorum",2025,"Büyükbaş","212.159",212159,"Tablo 18, s.36","TÜİK 2025 1. dönem (tabloda yazılı)"),("Çorum",2025,"Koyun","200.099",200099,"Tablo 18, s.36","TÜİK 2025 1. dönem"),
 ("Çorum",2025,"Keçi","70.329",70329,"Tablo 18, s.36","TÜİK 2025 1. dönem"),("Çorum",2025,"Kanatlı","3.173,144",None,"Tablo 18, s.36","Tabloda '3.173,144' yazıyor; birim (adet/bin adet) belirsiz, sayı olarak alınmadı."),
 ("Çorum",2025,"Arılı kovan","32.440",32440,"Tablo 18, s.36","TÜİK 2025 1. dönem"),("Çorum",2025,"Deve","0",0,"Tablo 18, s.36","Tabloda 0"),
 ("Çorum",2025,"Tek tırnaklı","390",390,"Tablo 18, s.36","TÜİK 2025 1. dönem"),
 ("Gümüşhane",2025,"Sığır","63.673",63673,"Tablo 16, s.25","Metin büyükbaş varlığını 64.069 diyor (tablo sığır+manda 63.805)."),("Gümüşhane",2025,"Manda","132",132,"Tablo 16, s.25",None),
 ("Gümüşhane",2025,"Koyun","43.273",43273,"Tablo 16, s.25","Metin: '43.820 küçükbaş hayvanın 38.549'u koyun, 5.271'i keçidir' — tabloyla çelişiyor."),
 ("Gümüşhane",2025,"Keçi","5.329",5329,"Tablo 16, s.25","Metinde 5.271."),("Gümüşhane",2025,"Kanatlı","305.811",305811,"Tablo 16, s.25",None),
 ("Gümüşhane",2025,"Arılı kovan","43.739",43739,"Tablo 16, s.25","159 eski + 43.580 yeni kovan (metin)."),
 ("Gümüşhane",2025,"Yerli sığır","6.153",6153,"s.25 metin",None)]
URETIM_HAYVANSAL = [("Çorum",2025,"Çiğ süt (anaç sığır ve anaç koyun-keçi)",256372,"ton","s.37 metin",None),
 ("Gümüşhane",2025,"Bal",645557,"kg","s.25 metin","Aynı cümlede bal mumu '24.152 ton' yazıyor (birim kuşkulu, alınmadı)."),
 ("Gümüşhane",2025,"Organik bal (5 arıcı, 703 kovan)",None,None,"s.25 metin","Metin '11.705 ton organik bal' diyor; 703 kovan için birim kuşkulu, sayı alınmadı.")]
PIRASA = dict(url="doğrulanmadı (editör yüklemesi: İzmirde_Pırasa_Üretiminin_Ekonomik_Analizi…pdf; Ege Üniv. Ziraat Fak. Derg. 2007, 44(1):149-162)",
              kunye="Engindeniz S. 2007. İzmir'de pırasa üretiminin ekonomik analizi üzerine bir araştırma. Ege Üniv. Ziraat Fak. Derg. 44(1):149-162",
              orn="Ödemiş, Torbalı, Bayındır, Menemen; 27 üretici; 2005-2006 üretim dönemi, anket Nisan 2006", lis="Belirtilmemiş (makalede lisans ibaresi yok)")
PIRASA_MALIYET = dict(Tohum=47.07, Gübre=38.78, Mücadele_gideri=13.76, Sulama=47.23, Kira=107.37, Hasat=129.31, Toplam_maliyet=605.54, Verim=3690.74, Satış_fiyatı=0.35)
PIRASA_NOT = ("Çizelge 3 (s.156). Diğer kalemler (YTL/da): toprak işleme 28.04, fide yetiştirme 39.44, dikim 29.92, gübreleme 2.15, çapalama 10.78, "
              "sulama işgücü 5.74, ilaçlama 2.18, ot ayıklama 22.45, yıkama 6.52, taşıma 10.92, işgücü+çekigücü toplamı 287.45 (hasat 129.31 dahil); "
              "materyal diğer 6.45, materyal toplamı 153.29; değişken masraflar 440.74; faiz (%10) 44.07; yönetim karşılığı (%3) 13.22; arazi vergisi 0.14. "
              "Birim maliyet 0.16 YTL/kg; brüt üretim değeri 1281.51, brüt marj 840.77, net gelir 675.97 YTL/da (Çizelge 4). Sulama = 'Su (elektrik, mazot vb.)'. "
              "Verim kg/da, satış fiyatı YTL/kg (Çizelge 1).")
PIRASA_GIRDI = [("Tohum",0.81,"kg/da"),("Gübre (bitki besin maddesi toplamı)",36.33,"kg/da"),("N",26.91,"kg/da"),("P2O5",5.35,"kg/da"),("K2O",4.07,"kg/da"),
 ("İlaç (etkili madde)",58.40,"gr/da"),("İnsektisit",24.04,"gr/da"),("Fungisit",0.07,"gr/da"),("Herbisit",34.29,"gr/da"),
 ("İşgücü toplamı",53.62,"sa/da"),("İşgücü — fide yetiştirme",4.81,"sa/da"),("İşgücü — dikim",8.66,"sa/da"),("İşgücü — gübreleme",1.75,"sa/da"),
 ("İşgücü — ilaçlama",0.58,"sa/da"),("İşgücü — sulama",2.72,"sa/da"),("İşgücü — çapalama",5.91,"sa/da"),("İşgücü — ot ayıklama",9.24,"sa/da"),
 ("İşgücü — hasat",17.24,"sa/da"),("İşgücü — yıkama",2.71,"sa/da"),("Çekigücü",1.29,"sa/da"),
 ("Ticari gübre — 15-15-15",27.16,"kg/da"),("Ticari gübre — üre (%46)",39.11,"kg/da"),("Ticari gübre — amonyum nitrat (%33)",18.65,"kg/da"),
 ("Ticari gübre — DAP",2.50,"kg/da"),("Tavuk gübresi",65.85,"kg/da")]
