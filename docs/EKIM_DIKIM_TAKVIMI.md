# Ekim ve dikim takvimi

`config/ekim_dikim_takvimi.json`, `app/ekim_dikim.py`. Erişim 9 Aralık 2026. `publish_enabled` false.

ETc hesabı bu dosyadan ekim günü ister. Sıra akademik, JRC, TKK. Aralık veya birden fazla gün varsa tek gün seçilmez, sonuç "kanıt gerekli" kalır. Seçilen katmanın kanıt düzeyi hesap çıktısında durur. Alt katman silinmez. Eski `config/ekim_takvimi.json` Akhisar satırlarını tutmaya devam eder. O dosya bu seçime girmez.

## TKK ÇSYÇ, Şubat 2025

Kaynak: Türkiye Tarım Kredi Kooperatifleri Çevresel ve Sosyal Yönetim Çerçevesi, Tablo 1. PDF 9 Aralık 2026'da açıldı (47 sayfa). Tablo, görüntüleyicide 11 ve 12. sayfada, basılı numarada 7 ve 8. sayfada. 32 satır kullanıcı dökümüyle aynı bırakıldı, ay metni değiştirilmedi.

https://documents1.worldbank.org/curated/en/099022825063032993/pdf/P50837510de3280491b5221a3c3a44250da.pdf

Kapakta "Public Disclosure Authorized" damgası var. Metinde Creative Commons veya telif devri cümlesi yok. Lisans doğrulanmadı.

Tek yıllık satırlar `ikincil/zayıf kanıt`, durum `inceleme_gerekli`. Çok yıllık dikim satırları (narenciye, turuncu, mandarin, zeytin, üzüm, kiraz, muz) ekim tarihi değildir. Gerekçe: dikim, ekim ile eş anlamlı kabul edilmemeli. Bu satırlar dışarıda. Zeytin ile soğanı aynı satırda yazan kayıt da bu gerekçeyle dışarıda, ayrıca karışık ürün diye işaretli.

İşaretlenen, düzeltilmeyen satırlar:

- Ödemiş kiraz, hasat ayı 12
- Adana Çukurova salatalık, ekim ve hasat 3-4
- Mezitli, ürün adı Turuncu
- Karacabey ve Orhangazi, Zeytin - Soğan
- Torbalı hasat 9-1 (yıl aşıyor)
- Birden fazla ürün yazan öteki satırlar (Domates - Biber, Biber - Domates, Torbalı listesi, narenciye parantezi)

Dışarıda kalan 10 satır: Mandarin, Kiraz, Üzüm, Üzümler, Narenciye, Turuncu, Muz, Gölbaşı zeytin, iki Zeytin - Soğan.

## JRC ASAP

İstenen dosyalar:

- https://agricultural-production-hotspots.ec.europa.eu/files/crop_calendar_gaul0.zip
- https://agricultural-production-hotspots.ec.europa.eu/files/crop_calendar_gaul1.zip
- Aynı adlar `mars.jrc.ec.europa.eu` altında

9 Aralık 2026'da hepsi HTTP 403 ve bakım sayfası verdi. DOI 10.2905/JRC.PXQH3Q0 katalog kaydı da bu adreslere gidiyor. GKHub kaydı https://gkhub.earthobservations.org/records/9qpxr-52p90 metadata-only. Dosya orada yok. `jeodpp` FTP zaman aşımına uğradı.

Lisans, dosya inmeden katalogdan okundu. data.europa.eu dağıtımı European Commission reuse notice diyor (Karar 2011/833/EU). GKHub sayfası ayrıca CC BY 4.0 yazıyor. İki ifade aynı dosyanın lisansı diye birleştirilmedi.

GAUL1 il eşlemesi yapılmadı. Takvim satırı yazılmadı. JRC112670, derlemenin 80 ülke için olduğunu ve kapsamın Afrika, Orta Amerika, Karayipler, Orta ve Güneydoğu Asya olduğunu söylüyor. Türkiye bu metinde örnek değil. Dosya açılmadığı için satır var ya da yok denmedi.

## FAO Crop Calendar

API: https://api-cropcalendar.apps.fao.org/api/v1 (swagger.json). 58 ülke döndü. Türkiye yok.

Repodaki kıyas ülkeleri İspanya, İtalya, Yunanistan, Fransa, ABD ve Mısır. Bunlardan API'de yalnız Mısır var. Çukurova ile kıyas için Akdeniz ve yakın iklimden Cezayir, Fas, Tunus ve Ürdün alındı. Öteki 53 ülke saklanmadı.

Ürünler, repodaki verim listesi ve Çukurova çapraz kontrolüyle sınırlı: buğday, arpa, mısır (API adı Corn), pamuk, domates, biber, karpuz, yer fıstığı, soya, ayçiçeği, şeker pancarı, salatalık, soğan, lahana, bamya. Zeytin ve üzüm çok yıllık diye işaretli duruyor, Türkiye ekimine yazılmıyor. Corn, sweet ve kırmızı pancar alınmadı. Pamuk bu beş ülkede yok. Tatlı mısır diye geçen satır mısır yerine konmadı.

Her satırda ülke, ürün, agroekolojik bölge, ekim ve hasat penceresi, API adresi, erişim günü ve lisans var. Lisans, katalog kaydından: CC BY 4.0, https://data.apps.fao.org/catalog/dataset/crop-calendar-by-country-crop-and-activity . Swagger'da lisans cümlesi yok. Ürdün soğanında (Middle Jordan Valley) erken ekim günü 15, ay boş. Ay uydurulmadı.

467 satır. Ülke: Mısır 188, Ürdün 127, Cezayir 60, Fas 53, Tunus 39. Ürün adı 20.

## Çukurova, okunan makaleler

DergiPark robots.txt, genel kullanıcı aracısına `/tr/search` yolunu kapatıyor. Arama API'si çağrılmadı. Aşağıdaki metinler tek tek okundu. PDF'ler depoya konmadı. Lisans cümlesi görülmeyen yerde lisans `bilinmiyor`.

| Ürün | Ne okundu | Ay |
|---|---|---|
| Pamuk | Dinç ve Akınerdem, 2018, DOI 10.15316/SJAFS.2018.72, Adana | Deneme ekimi 5 Mayıs ve 5 Haziran 2015. Hasat ayı yok. |
| Mısır, ana | Uçak, Ertek, Güllü, Aykanat ve Akyol, Çukurova | Metin: mart sonu ve nisan. İl ayrımı yok. |
| Mısır, ana | Akgün ve Dokuyucu, 2020, IJEMAR 3(1), Yüreğir | 3 Nisan 2014 ekim, 6 Eylül 2014 hasat. |
| Mısır, ana | KSÜ Doğa Bilimleri Dergisi, 2017, DOI 10.18016/ksudobil.349269, Adana | 25 Nisan 2015, 24 Mart 2016, 25 Mart 2017. Hasat günü yok. |
| Mısır, ikinci | Uçak ve arkadaşları, aynı makale | Haziranın ilk yarısından ay sonuna. |
| Mısır, ikinci | Akgün, Dokuyucu ve Sevilmiş, Yüreğir | 28 Haziran 2014 ekim, 28 Ekim 2014 hasat. |
| Buğday | Karaağaç, Aykanat, Çakır ve Korkmaz, 2012, Tarım Makinaları Bilimi Dergisi 8(4), Hacıali | Kasım ayı içinde. Gün yok. |
| Buğday hasadı | Karaağaç ve arkadaşları, 2016, aynı dergi 12(2) | Haziran. Ekim günü yok, ekim girdisi değil. |
| Soya | Bilgili, Çanakcı ve Çubukçu, 2015, aynı dergi 11(1) | Anket: ana ürün nisan-mayıs, ikinci ürün haziran. Adana, Mersin, Osmaniye birlikte. |
| Soya | Bakal, Gulluoglu, Onat ve Arioglu, 2017, DOI 10.17557/tjfc.356213, Adana | Ana ürün 5 Mayıs / 15 Eylül, ikinci ürün 15 Haziran / 15 Ekim. Yıl tek değil. |
| Soya, ikinci | Bakal ve arkadaşları, 2016, DOI 10.21566/tarbitderg.281876 | 14 Haziran 2013, 16 Haziran 2014. Hasat Ekim'in ikinci yarısı. |
| Yer fıstığı | Baran ve arkadaşları, 2019, DOI 10.31590/ejosat.501576, Adana | Nisan ortasından itibaren. Metinde Copyright 2019 EJOSAT. Hasat ayı yok. |
| Yer fıstığı | Boydak ve Kara, 2019, MKÜ Tarım Bilimleri Dergisi 24 özel sayı, Tarsus | Ana ürün nisanın son haftası, ikinci ürün haziranın ilk haftası. |
| Yer fıstığı | Ziraat Mühendisliği 376, DOI 10.33724/zm.1095281, Adana | Nisanın ikinci haftası. Hasat 16-17 Eylül. |
| Karpuz | Özmen, Kanber, Sarı ve Ünlü, 2014, Düzce Üniversitesi Bilim ve Teknoloji Dergisi 2 | Fide dikimi 4 Nisan 2006, 22 Mart 2007, 1 Mart 2008. |
| Karpuz | Bağ, Sarı, Solmaz, Göçmen ve Şimşek, 2017, Akademik Ziraat Dergisi 6 özel sayı | Sera tohumu 24 Ocak 2016. Alçak tünel dikimi 30 Mart 2016. |
| Biber | Can ve Ulusoy, 2022, DOI 10.36846/CJAFS.2022.76, Adana açık alan | İlkbahar mart-mayıs, sonbahar eylül-kasım. Fide şaşırtma sezonu. |
| Domates | Çolak ve Biçici, DOI 10.1501/Tarimbil_0000001233, Adana sera | Dikim 24 Eylül 2008 ve 19 Ağustos 2009. |
| Domates | Tarı ve Sapmaz, DOI 10.21657/topraksu.339821, Silifke sera | Dikim 6 Kasım 2012. Hasat cümlesinde yıl yok. |

Açık alan domates ve salatalık için ay yazan metin bu turda okunmadı.

TKK ile aynı olmayan pencereler silinmedi.

- Adana pamuk: TKK Seyhan 4-5. Deneme 5 Mayıs ve 5 Haziran.
- Adana buğday: TKK Yüreğir 10. Hacıali kaydı kasım.
- Adana biber: TKK Yüreğir 3-4. Akademik ilkbahar 3-5 ve sonbahar 9-11.
- Adana ve Mersin domates: TKK Çukurova ilçesi 3-5 / 6-7. Okunan dikimler sera. Aynı sistem sayılmadı, ikisi de duruyor.

Mısır, soya, yer fıstığı ve karpuz için TKK'de Adana veya Mersin satırı yok. Çelişki notu düşülmedi.
