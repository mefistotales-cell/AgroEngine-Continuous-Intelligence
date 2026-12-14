# TAGEM birim faaliyet raporları 2022–2025: çıkarım ve değerlendirme

TAGEM'in sitesi bu sistemden okunamıyor. Bakanlık alan adında robots.txt yasağı var, TAGEM sayfası da 404 döndürüyor (bkz. `docs/TOB_TAGEM_ERISIM.md`). Bu yüzden editör, dört faaliyet raporunu ve üç makaleyi elle verdi.

`scripts/tagem_faaliyet.py` bu belgelerden aşağıdaki bilgileri çıkardı:
- performans göstergeleri
- bütçe ve personel toplamları
- yıllar arası metin tekrarı
- 20 araştırma göreviyle eşleşen faaliyet cümleleri

Ham çıktı `TAGEM_CIKARIM.json` dosyasındadır. Her kayıtta sayfa (PDF) ya da paragraf (DOCX) referansı ve en çok 300 karakterlik alıntı bulunur.

**Bu kayıtlar doğrulama adayıdır; bilgi hazinesine yazılmadı. Belgeler depoya kopyalanmadı; yalnız SHA-256 özetleri saklandı.**

## Belgeler

| Yıl | Biçim | Referans | SHA-256 (ilk 16) |
|---|---|---|---|
| 2022 | DOCX | paragraf | `cf1e1cd306b6c267` |
| 2023 | DOCX | paragraf | `8ab1cc544aa89212` |
| 2024 | PDF, 74 s. | sayfa | `57df242a39bb6938` |
| 2025 | PDF, 90 s. | sayfa | `45fd4e24e66a985e` |

2025 raporu iki kez yüklendi; iki dosya birebir aynı (aynı SHA-256), tek belge sayıldı.

## 1. Veri kalitesi bulguları

### 1.1 2023 raporundaki performans gösterge tablosu 2022'nin kopyası

Bu en önemli bulgudur. Resmî 2023 raporundaki 17 performans göstergesinin hepsinde kod, başlangıç (A), hedef (B) ve gerçekleşme (C) değerleri 2022 raporuyla birebir aynı. Örnek: PG 1.1.4 "Bitkisel üretim için geliştirilecek çeşit sayısı" iki yılda da 68 / 394 / 408 (2023: p. 3434; 2022: p. 3771). 2023 raporunun değerlendirme metni de "Stratejik planda **2022** yılına ait hedeflenen performans gerçekleştirilmiş..." diye başlıyor.

Ayrıca 2023 raporundaki 40 karakterden uzun satırların %42,5'i 2022 raporunda aynen geçiyor. Bu oran 2024→2025 için %23,2. Misyon ve görev tanımlarının tekrarlanması olağandır; asıl sorun yıl değiştiği hâlde gösterge değerlerinin değişmemesi.

**Sonuç:** 2023 yılının performans değerleri güvenilir değil. Kayıtlar silinmedi, `kopya_suphesi` olarak işaretlendi. Doğru 2023 değerleri için Bakanlık Strateji Geliştirme Başkanlığı'nın 2023 idare faaliyet raporu ya da 2024 raporundaki plan başlangıç değerleri ile karşılaştırma gerekir.

2024→2025 arasında aynı değerli tek gösterge PG 4.4.2 (kanatlı aşı sayısı: 0 / 1 / 1). Bu kümülatif bir göstergedir ve değişmemesi makuldür.

### 1.2 Stratejik plan değişti; göstergeler doğrudan karşılaştırılamaz

2022 ve 2023 raporları 2019–2023 Stratejik Planı'na göre hazırlandı (17 gösterge). 2024 ve 2025 raporları 2024–2028 planına göre hazırlandı (32 gösterge). Gösterge kodları ve tanımları farklı: örneğin PG 1.2.4 2022'de "biyolojik ürün, teşhis metodu", 2025'te "bitkisel üretimde sonuçlanan araştırma projesi" anlamına geliyor. Bu nedenle 2023→2024 arasında gösterge kıyası yapılmadı.

### 1.3 Bütçe tablosu yalnızca Genel Müdürlük bütçesini gösteriyor

| Yıl | Başlangıç (TL) | Revize (TL) | Harcama (TL) | Personel (kişi) |
|---|---|---|---|---|
| 2022 | 197.231.000 | 214.523.530 | 213.528.590 | 6.615 |
| 2023 | 410.419.000 | 523.441.896 | 521.530.359 | 6.482 |
| 2024 | 932.523.000 | 958.930.270 | 957.089.677 | 6.843 |
| 2025 | 1.835.525.000 | 2.619.204.600 | 2.611.746.021 | 6.865 |

Kaynaklar: 2022 p. 1632 ve p. 189; 2023 p. 1612 ve p. 193; 2024 s. 21 ve s. 17; 2025 s. 22 ve s. 17.

Bu tabloyu okurken dikkat edilmesi gerekenler:
- **Personel ve bütçe kapsamı farklı.** Personel sayısı TAGEM ile bütün araştırma enstitülerini kapsıyor. Bütçe tablosu ise yalnızca Genel Müdürlük ödeneğini gösteriyor: 2022'de personel gideri 29 milyon TL, ama 6.615 kişinin maaşı bu tutarla ödenemez. Bu yüzden "araştırmacı başına bütçe" hesaplanmamalı.
- **2025 artışının çoğu tek bir kalemden geliyor.** "Hane halkına yapılan transferler" kalemi 2.240.089.000 TL (s. 22). Raporda bu kalemin içeriği (ör. Ar-Ge destek ödemeleri) açıklanmıyor; doğrulanmadı.
- **Tutarlar nominaldir;** enflasyondan arındırılmadı.
- **2022 tablosundaki tarih:** Başlıkta "24.01.2022 tarihinde hazırlanmıştır" yazıyor. Bir yıl sonraki rapor için bu muhtemelen yazım hatasıdır (2023 olmalı); doğrulanmadı.

### 1.4 2025'te hedefin altında kalan göstergeler (rapordaki açıklamalarıyla)

| Gösterge | A / B / C | Raporun açıklaması |
|---|---|---|
| PG 1.4.6 Tescil edilen hat/ırk | 77 / 78 / 77 | Tek başvuru, tescile yetersiz bulundu; komite toplanmadı (s. 82) |
| PG 4.3.3 Halk elinde hayvan ıslahı projesi | 242 / 248 / 226 | Hedefin altında, gerçekleşme başlangıç değerinin de altında (s. 83) |
| PG 4.2.4 Politika raporu | 25 / 35 / 29 | Hedefe ulaşılamadı (s. 83) |
| PG 6.2.3 Tarımda yenilenebilir enerji projesi | 5 / 10 / 7 | %40 (s. 85) |
| PG 6.3.2 Tarımda etkin su yönetimi projesi | 107 / 129 / 119 | %54,5 (s. 85) |
| PG 7.3.5 Fırsat eşitliği atölyesi | 0 / 8 / 0 | %0 (s. 86) |

"Koruma altına alınan hayvansal gen kaynağı" da hedefin altında kaldı (44.351 / 50.000, s. 80). Rapora göre nedeni, Yığılca arısı alt projesine yetiştirici başvurusunun beklenenden az olması.

## 2. 20 araştırma göreviyle eşleşen TAGEM faaliyetleri

Aşağıdaki eşleşme, pilot-global-solutions-20 raporlarının "Türkiye'de benzer araştırma" bölümündeki boşluğu doldurmak içindir. TAGEM çalışmalarını DergiPark ve TAGEM sitesi kapalı olduğu için tarama bulamamıştı. Eşleşme anahtar sözcükle yapıldı; her biri doğrulama adayıdır.

| Görev | Eşleşme (2022/23/24/25) | TAGEM'de bulunanlar (2024–2025) |
|---|---|---|
| 01 Su kıtlığı | 21/20/9/12 | Kısıtlı suda sulama programları ve su tasarrufu sağlayan yöntemler (2025 s. 63); Konya ve Sakarya'da mısır ve buğday üreticilerinin sulama davranışı ve maliyet karşılaştırması (2025 s. 47); uydu ve İHA ile su kullanım etkinliği projesi (2024 s. 56) |
| 06 Zirai don | 0/1/0/2 | 2025 don olayı sonrasında 12 enstitü, 53 ilde İl Müdürlükleriyle don öncesi ve sonrası önlemler eğitimi verdi (s. 25). Bu bir yayım faaliyetidir; araştırma projesi bulunmadı. **Boşluk teyit edildi.** |
| 11 Mera / 10 Yem bitkileri | 16/16/13/15 | Çayır-mera ve yem bitkileri grubunda 2024'te 42, 2025'te 45 proje (s. 48; s. 56). 2025'te Türkiye'nin ilk tescilli C4 yem bitkisi, kuraklığa toleranslı Rodos otu "Gündel" çeşidi tescil edildi (s. 60). |
| 12 Arıtılmış su | 2/3/2/3 | MARSUDE projesi: evsel arıtılmış atık su sulaması 5 bölgede yürütülüyor (2024 s. 54; 2025 s. 66). Yeşil Mutabakat eylem planında arıtılmış su hedefi var (s. 64). |
| 13 Agrivoltaik | 4/3/2/3 | Fotovoltaik-termal hibrit kurutucu ve güneş-biyokütle kurutucu projeleri var (s. 74–75). Agrivoltaik yalnızca Oregon State ziyaretinde konu edildi (s. 65). **Tarla agrivoltaiği için TAGEM projesi bulunamadı.** |
| 14 Yağmur suyu hasadı | 7/4/1/2 | Zeytin, buğday ve incirde mikro havza su hasadı ve karbon bütçesi çalışmaları (2025 s. 68); incirde farklı eğimlerde mikro havza tekniği (2024 s. 58). Bu, pilot raporundaki "Türkiye'de tarla denemesi eksik" tespitini düzeltiyor: TAGEM'de tarla çalışması var, ancak sonuç verisi raporda yok. |
| 16 Raf ömrü | 1/2/0/1 | Trabzon Su Ürünleri Merkez Araştırma Enstitüsü'nün "Nanolif tabanlı aktif gıda ambalaj materyali" buluşu TÜRKPATENT incelemesinde patentlenebilir bulundu (2020/14383; 2025 s. 46). |
| 17 Mikroplastik | 0/1/1/2 | 2024'te tarım alanlarında mikroplastik birikimi projesi programa alındı (s. 62). 2025'te Menemen ve Aliağa'da tarımsal alanlarda mikroplastik çalışması (s. 77) ve su ürünlerinde genetik etkiler projesi tamamlandı (s. 44). |
| 05 Robotik yabancı ot | 13/16/5/15 | Yabancı ot proje değerlendirme toplantıları ve lavanta gibi tıbbi bitkilerde yabancı ot mücadelesi ve hasat için prototip (2024 s. 60). Robotik yabancı ot projesi bulunamadı. |
| 08 Buzağı | 2/2/1/1 | Anadolu Alacası projesinde 2024'e kadar 695 sığır embriyosu üretildi, 567 embriyo transfer buzağısı doğdu (2024 s. 32). 2025'te toplam 582 baş; 12'si 2025'te doğdu (s. 36). Buzağı sağlığı ve ölüm oranı araştırması bulunamadı. |
| 07, 09, 15, 19 | 0–1 | Süt sığırında sıcak stres, süt kalitesi sensörü, topraksız tarım ve erken uyarı platformu için TAGEM faaliyet raporlarında **eşleşme yok ya da yalnızca ad olarak geçiyor.** Bu dört konu Türkiye için gerçek araştırma boşluğu adayıdır. |
| 20 Buluş | 14/12/6/17 | 2025'te hayvan sağlığında 3 patent başvurusu (s. 31) ve TÜRKPATENT'in patentlenebilir bulduğu aktif ambalaj buluşu (s. 46). Bunlar PATENT_VE_PROJE_FIRSATLARI listesinin özgünlük denetiminde dikkate alınmalı. |

Eşleşme sayısı faaliyet yoğunluğu değildir. Örneğin "buğday" ve "mısır" sözcükleri çeşit tescil listelerinde de geçtiği için sayıları yüksek çıkıyor.

## 3. Editörün verdiği makale: İnegöl Ovası yeraltı suyu (Soil Studies)

Özşahin, Tuncel ve Kayalı (2026), *Soil Studies* 15(1): 1–14, doi:10.21657/soilst.1996076. Dergiyi TAGEM'e bağlı Toprak Gübre ve Su Kaynakları Merkez Araştırma Enstitüsü (Ankara) yayımlıyor. Makalenin lisansı belgede belirtilmediği için yalnızca bilgi olarak kullanıldı: kısa alıntı ve künye. Yazarların iletişim bilgileri kaydedilmedi.

- **Koşul:** İnegöl Ovası'ndaki 107 kuyudan alınmış su örneklerinin analiz sonuçları kullanıldı; 10 parametre, CBS ile mekânsal haritalama.
  - Makale, veri setinin eski olduğunu kendisi belirtiyor. Örnekleme yılı belgede açık değil.
- **Bulgular:**
  - İçme suyu kalite indeksine (DWQI) göre örneklerin %74,8'i "iyi" sınıfta.
  - Sulama suyu kalite indeksine (IWQI) göre alanın %87,8'i "uygun".
  - EK 272,1–1313,0 μS/cm aralığında (ortalama 710,3; CV %30,07).
  - Na⁺ ortalaması 54,7 mg/L.
- **Sorunlu alan:** Bursa–İnegöl karayolu ve güneydoğudaki sanayi bölgesinde su kalitesi zayıf ile uygun değil arasında. Makaleye göre sorumlular mobilya ve tekstil atıkları, yoğun gübre kullanımı ve evsel atıklar.
- **İlgili görevler:**
  - 01 Su kıtlığı: sulama suyu kalitesi
  - 12 Arıtılmış su: atık su deşarjının etkisi
  - 17 Mikroplastik: makale yeraltı suyunda mikroplastiğin araştırılmasını önerir; bu çalışmada analiz edilmedi.
- **Uyarı:** Bu bir izleme ve haritalama çalışmasıdır. Bir çözümün etkisini ölçen saha denemesi değildir; "bulgu" sınıfında durum bilgisi olarak tutulur.

## 4. Editörün verdiği iki makale daha (TÜİK serileriyle eğilim çalışmaları)

İki makale de saha denemesi değil; TÜİK verisiyle durum ve eğilim analizi yapıyor. "Bulgu" sınıfında durum bilgisi olarak tutulur, çözüm etkisi olarak kullanılmaz. Yazarların e-posta ve ORCID bilgileri kaydedilmedi. Lisans iki belgede de yazmıyor; yalnız kısa alıntı ve künye kullanıldı.

| Belge | SHA-256 (ilk 16) |
|---|---|
| Berker ve Gürcan 2026, *Bahri Dağdaş Hayvancılık Araştırma Dergisi* 15(1): 13–23 | `b8342de1779689db` |
| Yılmaz, Sağlam, Parlakay, Barut ve Aykanat 2025, *Int. J. Eastern Mediterranean Agric. Res.* 8(1): 34–50 | `b8ed762b7d2933c6` |

### 4.1 Hayvan sayıları ve et üretimi, 2001–2023 (Berker ve Gürcan 2026)

Yazarlar Tekirdağ Namık Kemal Üniversitesi'nden; derginin yayıncısı belgede yazmıyor.

- **Yöntem:** 23 yıllık TÜİK serisi, ARDL sınır testi, Granger nedensellik ve Engle-Granger eşbütünleşme (s. 8–9). Granger testlerinde 20 gözlem var.
- **Bulgular (s. 9–10):**
  - Yerli sığır sayısı, üretilen et miktarının Granger nedeni (F 9,54; p 0,00).
  - Üretilen et miktarı, tiftik keçisi sayısının Granger nedeni (F 4,25; p 0,03).
  - Seriler eşbütünleşik (ADF −4,57; %1 kritik değer −3,83).
  - Modele göre tiftik keçisi sayısında %1 artış et üretiminde %1,06, melez kültür sığırında %1 artış %0,07 artışla ilişkili. Yerli sığırın katsayısı negatif (−0,23; s. 8).
- **Bağlam (s. 2):** 2008'de çiğ süt fiyatındaki düşüş yaklaşık 1.000.000 süt ineğinin kesimine yol açtı ve dişi hayvan varlığını azalttı. 2007 kuraklığı yem fiyatlarını %100'e yakın artırdı.

**Dikkat edilecekler (silinmedi, işaretlendi):**
- **Granger nedensellik gerçek neden-sonuç değildir;** yalnız zaman içinde önce gelme ilişkisini gösterir. 20 gözlemle güç düşüktür.
- **Tiftik keçisinin esnekliği akla yatkın değil.** Tiftik keçisi et üretiminde küçük bir paya sahipken %1,06'lık esneklik, sahte regresyon şüphesi doğuruyor. Makale bunu tartışmıyor.
- **Özetteki istatistik ifadesi hatalı.** Özette tanı testleri için "p>0,05 olduğu için istatistiksel olarak anlamlı bulunmuş" deniyor (s. 1). p>0,05 varsayımın reddedilmediğini gösterir, anlamlılık değil.
- **Sonuçla bulgu çelişiyor.** Sonuç bölümü "et miktarında azalışın önüne geçmek" için önlem öneriyor. Aynı bölüm ise kişi başı büyükbaş et üretiminin 2001–2023 arasında arttığını söylüyor (s. 9). Çelişki iki ifade yan yana bırakılarak kaydedildi.
- **İlgili görevler:**
  - 08 Buzağı sağlığı: yerli sığır varlığı
  - 10 Alternatif yem: kuraklık ve yem fiyatı. Bu bağlam bilgisidir, çözüm kanıtı değildir.

### 4.2 Mısır, soya, yerfıstığı ve ayçiçeği: 2006–2024 ve 2030 tahmini (Yılmaz ve ark. 2025)

Yazarların çoğu TAGEM'e bağlı Doğu Akdeniz Tarımsal Araştırma Enstitüsü'nden, biri Hatay Mustafa Kemal Üniversitesi'nden.

- **Yöntem:** TÜİK serisi üzerinde doğrusal trend analizi. Mısır alanında R² 0,67, mısır üretiminde 0,86 (s. 6). Tahminlerin güven aralığı verilmiyor.
- **2030 ekim alanı tahminleri (s. 1–2):**

| Ürün | 2006 alanı (da) | 2030 tahmini (da) |
|---|---|---|
| Mısır | 5.360.000 | 9.215.680 |
| Soya | 119.186 | 550.576 |
| Yerfıstığı | 226.900 | 663.464 |
| Ayçiçeği | 5.100.000 | 9.580.006 |

- **Mısır üretimi:** 2030 tahmini 9.709.553 ton (s. 5, Çizelge 1).
- **Yerfıstığı dış ticareti:** dönemdeki en yüksek ihracat 205 ton, ithalat ise 23.859 tona kadar çıktı (s. 15).

**Dikkat edilecekler (silinmedi, işaretlendi):**
- **Mısır alanı:** Metin 2030 alanının 2006'nın "2 katına yaklaşacağını" söylüyor (s. 5). Hesaplanan oran 9.215.680 / 5.360.000 = 1,72.
- **Mısır üretimi:** Sonuç bölümü üretimin 2030'da 2006'nın "3 katını geçeceğini" söylüyor (s. 15). Çizelgeye göre oran 9.709.553 / 3.811.000 = 2,55.
- **Ayrı trendler birbiriyle uyumsuz.** Alan, üretim ve verim için ayrı trendler kurulmuş. 2030 alanı ile verimi (9.215.680 da × 1.120 kg/da ≈ 10,3 milyon ton), üretim tahminiyle (9,7 milyon ton) tutmuyor.
- **Yerfıstığı yeterliliği hakkında iki çelişkili ifade var.** Sonuç bölümünde biri "yerfıstığı üretimi iç tüketimi karşılayacak kadar", diğeri "iç tüketimini dahi karşılayamadığını gösteriyor" diyor (s. 15). İkisi de kaydedildi.
- **Doğrusal trend kırılmaları görmez.** 2023'te 9,58 milyon da olan mısır alanı, 2024'te 7,89 milyon da'a düştü (s. 5); bu yüzden 2030 tahmini kaba bir göstergedir.
- **İlgili görevler:**
  - 04 Mısır sıcaklık stresi: alan ve verim eğilimi
  - 10 Alternatif yem: soya ve mısırda dışa bağımlılık bağlamı

## Sınırlar

- DOCX raporlarında sayfa numarası yok; referans paragraf sırasıdır.
- 2025 personel tablosu PDF'te ters yazılmış sütun başlıkları içeriyor. Toplam satırı okundu, ama sütun ayrımı (mühendis, tekniker vb.) güvenilir değil.
- Görev eşleşmesi anahtar sözcüğe dayanıyor; yanlış pozitif içerebilir (ör. "mısır" çeşit listeleri). Örnek alıntılar elle okundu, tamamı okunmadı.
- 2023 performans değerleri kopya şüphesi taşıyor (bkz. 1.1); bu değerlerle eğilim hesaplanmamalı.
