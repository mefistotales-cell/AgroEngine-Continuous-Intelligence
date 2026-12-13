# 20 gerçek araştırma pilotu (#421) — özet

Çalıştırma başlangıcı: 2026-12-13T18:05:47+00:00 (UTC). Yürütücü: `app.arastirma_yurutucu` (13 adım, mevcut motorlar); ortak hazine: data dalındaki `archive/research.duckdb` (salt okunur). Ek okuma: Bakanlık/TAGEM OpenAlex künyeleri (`datasets/bilim/tob_kunyeler.jsonl.gz`), konu başına en yeni 40 yayının OpenAlex özeti ve Türkiye adresli maliyet yayınları (`maliyet_kaynaklari.json`). Özet metinleri saklanmadı; yalnız en çok 300 karakterlik alıntı. Yayın yok, hazineye yazılmadı (tek yazar kuralı), publish_enabled false.

**Durum:** tamamlandı 20 · kısmi 0 · tamamlanmadı 0. Toplam yürütücü süresi 157.1 sn; en yüksek bellek 282.6 MB (sunucu sınırı 2 GB; pilotlar sırayla çalıştı, sunucu kapasitesine sığar).

**Başarı ölçütü:** 13 adımın hepsi çalıştı; sorusu maliyet/kârlılık olan pilotta ekonomik hesap ya da 2020 sonrası kaynaklı yayın değeri var; en az bir yayından okunmuş sayısal bilimsel bulgu var. Biri eksikse “kısmi”, gerekçesi pilot kartında yazılıdır.

| # | Pilot | Durum | Süre sn | RAM MB | Motor kaynağı | DOI (rapor) | Özetten bulgulu yayın | Maliyet yayını (2020+) | Eksik | Rapor |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Süt maliyeti | tamamlandı | 2.0 | 170.0 | 10 | 27 | 11 | 12 (10) | 12 | [rapor](01-sut-maliyeti/rapor.md) |
| 2 | Besi yem dönüşümü | tamamlandı | 2.6 | 173.4 | 10 | 22 | 18 | 7 (1) | 12 | [rapor](02-besi-yem-donusumu/rapor.md) |
| 3 | Yerli soya alternatifleri | tamamlandı | 2.8 | 176.7 | 6 | 25 | 24 | 1 (1) | 11 | [rapor](03-yerli-soya-alternatifleri/rapor.md) |
| 4 | Küçükbaş mera ekonomisi | tamamlandı | 2.7 | 167.0 | 10 | 29 | 14 | 9 (8) | 8 | [rapor](04-kucukbas-mera-ekonomisi/rapor.md) |
| 5 | Buğday maliyeti | tamamlandı | 3.6 | 172.5 | 8 | 24 | 14 | 6 (3) | 19 | [rapor](05-bugday-maliyeti/rapor.md) |
| 6 | Çukurova mısır | tamamlandı | 4.1 | 174.5 | 20 | 30 | 11 | 10 (8) | 18 | [rapor](06-cukurova-misir/rapor.md) |
| 7 | Narenciye kârlılığı | tamamlandı | 7.9 | 183.9 | 32 | 24 | 10 | 2 (1) | 21 | [rapor](07-narenciye-karliligi/rapor.md) |
| 8 | Ayçiçeği | tamamlandı | 4.9 | 180.8 | 20 | 34 | 21 | 7 (5) | 41 | [rapor](08-aycicegi/rapor.md) |
| 9 | Akıllı sulama | tamamlandı | 4.9 | 177.3 | 26 | 31 | 16 | 10 (9) | 27 | [rapor](09-akilli-sulama/rapor.md) |
| 10 | 81 il kuraklık | tamamlandı | 33.1 | 282.6 | 10 | 19 | 9 | 0 (0) | 93 | [rapor](10-81-il-kuraklik/rapor.md) |
| 11 | Zirai don | tamamlandı | 11.6 | 193.8 | 10 | 19 | 7 | 0 (0) | 12 | [rapor](11-zirai-don/rapor.md) |
| 12 | Toprak organik madde | tamamlandı | 34.5 | 218.5 | 9 | 19 | 12 | 0 (0) | 1 | [rapor](12-toprak-organik-madde/rapor.md) |
| 13 | AI hastalık teşhisi | tamamlandı | 8.5 | 201.3 | 5 | 16 | 7 | 0 (0) | 3 | [rapor](13-ai-hastalik-teshisi/rapor.md) |
| 14 | Tarım robotları | tamamlandı | 3.3 | 179.1 | 4 | 5 | 3 | 2 (2) | 30 | [rapor](14-tarim-robotlari/rapor.md) |
| 15 | Uydu/dron hassas tarım | tamamlandı | 3.7 | 178.1 | 20 | 18 | 9 | 3 (3) | 15 | [rapor](15-uydu-dron-hassas-tarim/rapor.md) |
| 16 | Patent fırsatları | tamamlandı | 1.9 | 176.1 | 3 | 20 | 14 | 0 (0) | 3 | [rapor](16-patent-firsatlari/rapor.md) |
| 17 | TAGEM araştırmaları | tamamlandı | 7.4 | 191.6 | 3 | 16 | 7 | 0 (0) | 1 | [rapor](17-tagem-arastirmalari/rapor.md) |
| 18 | AB/Türkiye destekleri | tamamlandı | 6.1 | 182.5 | 19 | 16 | 7 | 1 (1) | 58 | [rapor](18-ab-turkiye-destekleri/rapor.md) |
| 19 | Hasat sonrası kayıp | tamamlandı | 8.8 | 193.0 | 8 | 32 | 16 | 23 (18) | 9 | [rapor](19-hasat-sonrasi-kayip/rapor.md) |
| 20 | Türkiye 2035 yol haritası | tamamlandı | 2.7 | 172.2 | 3 | 22 | 16 | 0 (0) | 2 | [rapor](20-turkiye-2035-yol-haritasi/rapor.md) |

## Ortak eksikler (19 pilot, konu × neden)

| Konu | Eksik sayısı |
|---|---|
| ekonomi | 179 |
| su | 103 |
| yem | 28 |
| pazar | 27 |
| don | 16 |
| teknoloji | 11 |
| uretim | 6 |
| thi | 3 |
| il düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor) | 1 |
| veteriner ve hayvan sağlığı maliyeti | 1 |
| il düzeyi çiğ süt fiyatı (TÜİK serisi Türkiye geneli) | 1 |
| besi işletmesi gider kalemleri (veteriner, işçilik, amortisman) kaynaklı kayıt | 1 |
| besi süresi ve başlangıç ağırlığına göre işletme örnekleri | 1 |
| hayvan sağlığı ve besleme sonucu uzman doğrulaması (veteriner/zootekni) | 1 |
| yerli küspe tedarik sürekliliği ve mevsimsel bulunabilirlik | 1 |
| yem mevzuatı uygunluğu | 1 |
| dünya maliyet kaynaklarının (USDA, agri benchmark, FADN) aynı kalem tanımına eşlenmesi | 1 |
| kuru ve sulu koşul ayrımıyla ülke örnekleri | 1 |
| depolama kapasitesi ve maliyeti | 1 |
| ihracat ve pazarlama kanalı | 1 |
| çok yıllık kuruluş maliyeti | 1 |
| Türkiye saha görüntü veri seti | 1 |
| ilaç kullanımına etki ölçümü | 1 |
| robotların Türkiye fiyatı ve servis ağı | 1 |
| küçük işletmede işçilik süresi kaydı | 1 |
| teknoloji yatırımı için Türkiye teklif fiyatları | 1 |
| kooperatif ortak kullanım örnekleri | 1 |
| patent veri tabanı erişimi (API ve lisans doğrulaması bekliyor) | 1 |
| TÜRKPATENT tarım sınıfı sayıları | 1 |

En sık nedenler:

| Konu | Neden | Sayı |
|---|---|---|
| su | ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulam | 93 |
| ekonomi | Mazot: kullanım miktarı kaynağı bulunamadı | 26 |
| ekonomi | Tohum: kullanım miktarı kaynağı bulunamadı | 25 |
| ekonomi | Gübre: kullanım miktarı kaynağı bulunamadı | 23 |
| ekonomi | İlaç: kullanım miktarı kaynağı bulunamadı | 23 |
| ekonomi | İşçilik: kullanım miktarı kaynağı bulunamadı | 23 |
| ekonomi | Sulama: kullanım miktarı kaynağı bulunamadı | 23 |
| pazar | işlem görmüş borsa fiyatı yok | 20 |
| don | don–ekim karşılaştırması bu ürün için yok | 16 |
| ekonomi | Kira: kaynaklı fiyat bulunamadı | 12 |
| teknoloji | eşleşen pilot/proje tasarımı yok | 11 |
| ekonomi | Kira: fiyat başka bir ile ait | 11 |
| su | TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok | 10 |
| pazar | TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok | 7 |
| uretim | MEDAS'ta kayıt yok | 6 |

## Kapatmak için gerekenler (uydurma yok; editör kararı)

- **Maliyet:** AgroEngine maliyet kataloğunda ürün × il kullanım miktarı (gübre, mazot, ilaç, tohum, işçilik, sulama) kaynakla girilmedikçe güncel TL/da hesabı yapılmaz. Bu raporlardaki yayın değerleri aday kaynaktır; editör doğruladıktan sonra yetkili toplayıcı kataloğa yazar.
- **Bilimsel bulgu:** özetlerden çıkan alıntılar doğrulama adayıdır; tam metin (PDF) sunucuda `tob_belge` kuyruğunda işlenir (CC önce, döngü başına 4 belge).
- **Türkiye uyarlaması:** işletme ölçeği, altyapı, mevzuat ve hayvan refahı/bitki sağlığı etkenleri için saha ya da resmî kayıt gerekir; bu çalışmada veri yok.
- **İşlenen PDF:** bu yerel çalıştırma PDF indirmedi (0); sunucudaki ilk `tob_belge` sonucu döngü bitince eklenecek.

