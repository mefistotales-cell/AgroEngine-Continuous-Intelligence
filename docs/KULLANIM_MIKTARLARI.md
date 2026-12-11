# Kaynaklı kullanım miktarları ve gerçek veri sınaması (10 Aralık 2026)

Maliyet motoru (`app/agroengine_hesap.py`) değiştirilmedi. Yeni bir motor ya da veri tabanı kurulmadı. Miktarlar mevcut `config/agroengine_hesap.json` dosyasına (`sources`, `quantities`) eklendi.

## Ne eklendi

- 12 açık erişim çalışmadan 77 kaynaklı miktar. Künyeler Crossref'ten doğrulandı.
- Her miktar şunları taşır:
  - kaynak kimliği;
  - makale metninden otomatik alınmış alıntı satırı (değer yazılışı alıntıda geçmek zorunda);
  - birim ve dönem;
  - örneklem notu: anket, deneme alanı ya da çalışmanın kabulü.
- Lisans: yalnız sayılar ve kısa alıntı saklanır. Tam metin depoya konmadı.
- Aynı ürün ve ilde yalnız bir çalışma tutulur. Motor aynı ürün ve ildeki miktarları topladığı için ikinci çalışma çift sayım olurdu. Bunu `tests/test_kullanim_miktarlari.py` denetler.
  - Mersin portakal: İTU uygulamayan işletmelerin sütunu alındı.
  - Mersin mandarin ve limon: eklenmedi.
- Sulama: çalışmada hem sulama suyu (m³) hem elektrik (kWh) yazılıysa yalnız elektrik alındı. Diğeri notta yazılı.

## Bilinçli olarak eşleştirilmeyenler

- **Saf besin olduğu yazmayan azot, fosfor ve potasyum.** Anahtar `gübre:*_belirsiz`. Saf besin fiyatıyla çarpılmaz.
  - Enerji çalışmalarında 60,60 MJ/kg N katsayısı saf besin anlamına gelebilir. Ancak bu bir çıkarımdır; editör doğrulaması gerekir.
- **"Yakıt" ya da "yakıt + yağ".** Anahtar `mazot:yakit_lt` ya da `mazot:yakit_yag_lt`. Mazot fiyatıyla eşleştirilmez.
- **Patates ilacı.** Etkili madde gramı (`ilaç:g_etkili_madde`) olarak kayıtlı. Ticari ilaç miktarı değildir.
- **Çeltik elektriği.** Makalede "KW/da" yazıyor. Mevcut Hatay pamuk kaydındaki gibi `sulama:elektrik_kw` anahtarıyla kayıtlı; kWh olup olmadığı belirsiz.

## Gerçek veri sonucu

Hiçbir ürün-il çiftinde tam maliyet çıkmıyor. Motor eksik bileşende toplam yazmıyor ve her eksiğin gerekçesini veriyor. Bu beklenen davranıştır.

| İl | Ürün | Eşleşen | Eksik (neden) | Kısmi TL/da |
|---|---|---|---|---|
| Adana | cotton | gübre, ilaç, kira, tohum | mazot(miktar yok), işçilik(belirsiz/bölge), sulama(fiyat yok) | 1622–2002 |
| Hatay | cotton | kira | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(fiyat yok), işçilik(fiyat yok), sulama(fiyat yok) | 300–300 |
| Diyarbakır | cotton | - | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(fiyat yok), işçilik(bölge), sulama(dönem), kira(bölge) | - |
| Adana | peanut | - | gübre(dönem), mazot(fiyat yok), ilaç(fiyat yok), tohum(fiyat yok), işçilik(bölge/dönem), sulama(fiyat yok), kira(bölge) | - |
| Adana | pepper | işçilik | gübre(dönem/fiyat yok), mazot(fiyat yok), ilaç(fiyat yok), tohum(fiyat yok), sulama(fiyat yok), kira(bölge) | 1794–2083 |
| Adana | soy | - | gübre(fiyat yok), mazot(miktar yok), ilaç(miktar yok), tohum(fiyat yok), işçilik(bölge/dönem), sulama(fiyat yok), kira(bölge) | - |
| Adana | citrus | işçilik, mazot, sulama | gübre(fiyat yok), ilaç(fiyat yok), tohum(miktar yok), kira(bölge) | 227–283 |
| Mersin | citrus | - | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(miktar yok), işçilik(bölge/dönem), sulama(dönem), kira(bölge) | - |
| Karaman | maize | - | gübre(dönem), mazot(dönem), ilaç(miktar yok), tohum(fiyat yok), işçilik(bölge), sulama(fiyat yok), kira(bölge) | - |
| Aydın | olive | sulama | gübre(fiyat yok), mazot(miktar yok), ilaç(miktar yok), tohum(miktar yok), işçilik(bölge), kira(bölge) | 5–5 |
| İzmir | potato | - | gübre(fiyat yok), mazot(miktar yok), ilaç(fiyat yok), tohum(fiyat yok), işçilik(bölge), sulama(fiyat yok), kira(bölge) | - |
| Çanakkale | rice | - | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(fiyat yok), işçilik(miktar yok), sulama(fiyat yok), kira(bölge) | - |
| Kahramanmaraş | wheat | - | gübre(fiyat yok), mazot(fiyat yok), ilaç(fiyat yok), tohum(belirsiz), işçilik(bölge), sulama(miktar yok), kira(bölge) | - |
| Kırklareli | çerezlik kabak | - | gübre(fiyat yok), mazot(belirsiz), ilaç(miktar yok), tohum(fiyat yok), işçilik(bölge), sulama(miktar yok), kira(bölge) | - |

### Engeller (sıklık sırasıyla)

1. **Kaynaklı fiyat yok.** Ürüne özgü tohum fiyatı ve ilaç kg/lt fiyatı yok. Sulama suyu m³ ya da defa fiyatı yok. Saf besin dışında ticari gübre fiyatı yalnız DAP ve üre için var.
2. **Bölge.** İşçilik ve kira fiyatları yalnız Adana, Hatay ve Mersin için var. Diğer illerde eşleşmez; Türkiye geneli işçilik fiyatı yok.
3. **Dönem.** Fiyatlar 2020–2021 yıllarına ait; miktarların çoğu 2013–2019. Endeksleme varsayılan olarak kapalı (editör kararı 2026-12-09).
4. **Miktar yok.** Bazı çalışmalar bazı kalemleri yazmıyor (soyada ilaç ve mazot, zeytinde mazot ve ilaç, buğdayda sulama). Çok yıllık bitkilerde tohum kalemi yok.

## Kaynak bulunamayan ürünler

| Ürün | Durum |
|---|---|
| Avokado, muz, arpa, patlıcan | Türkiye adresli açık erişim girdi kullanımı çalışması bulunmadı. |
| Karpuz | Açık erişim çalışma var, ancak ijabe.org ortamın ağ izninde değil. |
| Üzüm | Bulunan çalışma (Denizli) yalnız TL maliyet veriyor. |
| Nar | Çalışmalar Springer'da ve ücretli; erişim engeli aşılmadı. |
| Kabak | Yalnız çerezlik kabak çalışması bulundu (Kırklareli). Ürün AgroEngine kataloğunda yok; `crop_key` "cerezlik_kabak". Kataloğa girmesi editör kararıdır. |
| Hayvancılık ürünleri (6) | Yedi bileşen bu ürünlere uygulanmaz. |

## Ağ ve erişim

| Kaynak | Durum |
|---|---|
| TEPGE ürün maliyet raporları (arastirma.tarimorman.gov.tr) | Sunucu bağlantıyı TLS el sıkışmasında kesiyor. |
| avesis.cu.edu.tr | Dosya abis-files.cu.edu.tr hostuna yönleniyor; o host izinli değil. |
| MDPI | PDF'ler mdpi-res.com hostunda; o host izinli değil. |

Bu hostlar için bir erişim yolu aranmadı.

## Fiyat turu: kaynaklı dekar bedelleri (10 Aralık 2026)

Fiyat dönemi ve bölge uyuşmazlığını aşmak için maliyet tablolarındaki **dekar bedelleri** (TL/da) toplandı. Bu bedellerin il, yıl ve ürünü kaynak tabloyla aynıdır.
- Kayıtlar `config/agroengine_girdi_fiyatlari.json` dosyasında: 5 makaleden 21 bedel.
- Motor bu bedelleri kullanım miktarıyla çarpmaz; doğrudan bileşen maliyeti alır. Her kayıtta `crop` alanı var, yalnız o ürüne uygulanır.
- Bu yol için `config/agroengine_donusumler.json` içindeki `direct_dekar_bedeli` listesine tohum, gübre, mazot, işçilik ve sulama bedel anahtarları eklendi. Motor kodu değişmedi.

| İl | Ürün | Yıl | Bedeli olan kalemler | Kısmi TL/da | Eksik |
|---|---|---|---|---|---|
| Çanakkale | çeltik | 2018 | tohum, gübre, ilaç, mazot, sulama elektriği | 582,79 | işçilik (yalnız sulama işçiliği yazılı), kira |
| Edirne | buğday | 2020 | tohum, gübre, ilaç, işçilik, kira | 260,35–271,43 | mazot (ekipman kira bedelinin içinde), sulama |
| Yozgat | buğday | 2017 | tohum, gübre, ilaç, kira | 91,06 | mazot, işçilik, sulama |
| Adana | soya | 2014 | işçilik, kira | 243,39 | gübre, ilaç, tohum, mazot ve sulama (tabloda yalnız "materyal masrafı" toplamı var) |
| Konya | ayçiçeği | 2019 | kira | 213,70 | diğerleri (tablo işlem bazlı; materyal bedeli ayrılmıyor) |

Notlar:
- Edirne aralığı, toprak analizi yaptıran ve yaptırmayan işletme gruplarından geliyor.
- Kuru tarımda (Edirne ve Yozgat buğdayı) sulama kalemi yoktur. Ancak motor yedi bileşenin hepsini istiyor. "Uygulanmaz" durumunun nasıl gösterileceği editör kararıdır; sıfır yazılmadı.
- Okunup alınmayanlar:
  - Denizli üzüm tablosu: dekar değil, işletme başına TL.
  - Kırklareli ve Trakya ayçiçeği tabloları: USD/ha. Kur dönüşümü yapılmadı.

## Mazot turu: EPDK yıllık raporları (11 Aralık 2026)

EPDK'nın 2015–2021 Petrol Piyasası Sektör Raporlarından her yıl için iki motorin fiyatı kaydedildi; toplam 14 kayıt.

| Yıl | Türkiye geneli, vergisiz bayi ortalaması (TL/lt) | İstanbul Avrupa Yakası, vergili nihai fiyat (TL/lt) |
|---|---|---|
| 2015 | 1,63 | 3,80 |
| 2016 | 1,56 | 3,80 |
| 2017 | 2,12 | 4,62 |
| 2018 | 3,25 | 5,701 |
| 2019 | 3,59 | 6,293 |
| 2020 | 3,02 | 5,935 |
| 2021 | 5,37 | 7,399 |

- Çiftçinin ödediği fiyat vergilidir. Raporlarda vergili fiyat yalnız İstanbul Avrupa Yakası için var. Bu kayıt başka ilde bölge uyumsuz sayılır; Türkiye geneli yerine kullanılmaz.
- Türkiye geneli değer vergisizdir. Ayrı anahtarla (`mazot:lt_vergisiz`) kayıtlı, mazot miktarlarıyla çarpılmaz.
- Vergisiz fiyat tek başına çarpılmaz. Editör kararıyla ikinci yol seçildi: vergisiz fiyata ÖTV ve KDV eklenir (aşağıdaki "Vergi turu").
- Yayın tarihi indirme sayfasında yazmıyor. Kayıtlarda dosya üst verisindeki tarih kullanıldı.
- 2017 raporunun tablosunda yıl hücresi "2016" yazılı. Bu bir dizgi hatası; raporun metni 2017 diyor.
- 2013–2014 raporları sayfada yok.
- TZOB (www.tzob.org.tr) ve TEPGE sunucuları TLS el sıkışmasında yanıt vermiyor. Erişim engeli aşılmadı.
- Türkiye geneli yıllık gübre ve işçilik fiyatları için kaynak bulunamadı. TÜİK hostları izinli değil, TZOB'a erişilemiyor.

## Vergi turu: vergisiz motorine ÖTV ve KDV (11 Aralık 2026)

Editör kararı: "Vergisiz fiyata ÖTV ve KDV ekle."

- Formül: `(vergisiz bayi ortalaması + ÖTV) × (1 + KDV/100)`.
- Vergi tutarları aynı EPDK raporlarından alındı. Her raporun fiyat bölümünde "Motorin Türleri için ÖTV … TL/LT KDV oranı %18" satırı var. Alıntı ve değerler `config/agroengine_donusumler.json` içindeki `fuel_taxes` listesinde; şema `fuel_taxes` alanını denetliyor.
- `conversion_problems` iki şeyi denetler: kaynağın künyesi olmalı, ÖTV ve KDV metni alıntının içinde geçmeli.
- Türetilen fiyat `mazot:lt` anahtarıyla oluşur. Etiketi "türetilmiş / tahmin". Bölgesi "Türkiye geneli (türetilmiş: …)". Notunda formül ve denetim sapması yazar. Kaynak fiyat kayıtları değişmedi; türetme her hesapta yeniden yapılır, dosyaya yazılmaz.
- **Denetim.** Raporlar ÖTV tutarının hangi tarihte geçerli olduğunu yazmıyor; yıl içinde ÖTV birkaç kez değişti. Bu yüzden her yıl türetilen fiyat aynı raporun İstanbul Avrupa Yakası nihai fiyatıyla karşılaştırılır. Sapma %2'yi aşarsa o yıl türetilmez ve sorun listesine gerekçe yazılır.

| Yıl | Vergisiz | ÖTV (TL/lt) | KDV | Türetilen (TL/lt) | İstanbul nihai | Sapma | Durum |
|---|---|---|---|---|---|---|---|
| 2015 | 1,63 | 1,5945 | %18 | 3,805 | 3,80 | %0,1 | türetildi |
| 2016 | 1,56 | 1,7945 | %18 | 3,958 | 3,80 | %4,2 | **türetilmedi** |
| 2017 | 2,12 | 1,7945 | %18 | 4,619 | 4,62 | %0,0 | türetildi |
| 2018 | 3,25 | 1,5767 | %18 | 5,696 | 5,701 | %0,1 | türetildi |
| 2019 | 3,59 | 1,7418 | %18 | 6,292 | 6,293 | %0,0 | türetildi |
| 2020 | 3,02 | 2,0022 | %18 | 5,926 | 5,935 | %0,1 | türetildi |
| 2021 | 5,37 | 0,8942 | %18 | 7,392 | 7,399 | %0,1 | türetildi |

Sonuç (yeni eşleşmeler):

| İl | Ürün | Mazot (TL/da) | Fiyat yılı |
|---|---|---|---|
| Diyarbakır | pamuk | 145,29–160,50 | 2018 ve 2019 (miktar dönemi 2018-2019) |
| Karaman | mısır | 35,24 | 2020 |
| Adana | turunçgil | 40,45–70,01 (değişmedi) | 2021 türetilmiş fiyat TZOB aralığının içinde kaldı |

- Hiçbir ürün-il çiftinde 7 kalemin tamamı hâlâ yok.
- Türetilmiş fiyat Türkiye ortalamasıdır, il fiyatı değildir. İstasyon farkı ve tarımsal ÖTV iadesi hesaba katılmadı. Mazot desteği (alan bazlı) ayrı bir kalemdir ve düşülmedi.
- Motor koduna `_derive_taxed` eklendi. Saf besin türetmesiyle aynı yoldan çalışır; başka bileşene dokunmaz.
