# 20 gerçek araştırma pilotu (#421) — özet

Çalıştırma başlangıcı: 2026-12-13T18:15:49+00:00 (UTC). Yürütücü: `app.arastirma_yurutucu` (13 adım, mevcut motorlar); ortak hazine: data dalındaki `archive/research.duckdb` (salt okunur). Ek okuma: Bakanlık/TAGEM OpenAlex künyeleri (`datasets/bilim/tob_kunyeler.jsonl.gz`), konu başına en yeni 40 yayının OpenAlex özeti ve Türkiye adresli maliyet yayınları (`maliyet_kaynaklari.json`). Özet metinleri saklanmadı; yalnız en çok 300 karakterlik alıntı. Yayın yok, hazineye yazılmadı (tek yazar kuralı), publish_enabled false.

**Durum:** tamamlandı 20 · kısmi 0 · tamamlanmadı 0. Toplam yürütücü süresi 206.1 sn; en yüksek bellek 281.9 MB (sunucu sınırı 2 GB; pilotlar sırayla çalıştı, sunucu kapasitesine sığar).

**Başarı ölçütü:** 13 adımın hepsi çalıştı; sorusu maliyet/kârlılık olan pilotta ekonomik hesap ya da 2020 sonrası kaynaklı yayın değeri var; en az bir yayından okunmuş sayısal bilimsel bulgu var. Biri eksikse “kısmi”, gerekçesi pilot kartında yazılıdır.

| # | Pilot | Durum | Süre sn | RAM MB | Motor kaynağı | DOI (rapor) | Özetten bulgulu yayın | Maliyet yayını (2020+) | Eksik | Rapor |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Süt maliyeti | tamamlandı | 6.4 | 173.7 | 24 | 36 | 11 | 12 (10) | 89 | [rapor](01-sut-maliyeti/rapor.md) |
| 2 | Besi yem dönüşümü | tamamlandı | 6.8 | 182.6 | 24 | 30 | 18 | 7 (1) | 89 | [rapor](02-besi-yem-donusumu/rapor.md) |
| 3 | Yerli soya alternatifleri | tamamlandı | 7.9 | 186.5 | 24 | 36 | 24 | 3 (3) | 153 | [rapor](03-yerli-soya-alternatifleri/rapor.md) |
| 4 | Küçükbaş mera ekonomisi | tamamlandı | 7.5 | 189.3 | 24 | 33 | 14 | 9 (8) | 148 | [rapor](04-kucukbas-mera-ekonomisi/rapor.md) |
| 5 | Buğday maliyeti | tamamlandı | 4.5 | 177.8 | 23 | 31 | 14 | 6 (3) | 27 | [rapor](05-bugday-maliyeti/rapor.md) |
| 6 | Çukurova mısır | tamamlandı | 4.5 | 175.8 | 24 | 36 | 11 | 11 (8) | 22 | [rapor](06-cukurova-misir/rapor.md) |
| 7 | Narenciye kârlılığı | tamamlandı | 7.9 | 189.2 | 35 | 30 | 10 | 2 (1) | 25 | [rapor](07-narenciye-karliligi/rapor.md) |
| 8 | Ayçiçeği | tamamlandı | 5.3 | 168.6 | 23 | 42 | 21 | 8 (6) | 47 | [rapor](08-aycicegi/rapor.md) |
| 9 | Akıllı sulama | tamamlandı | 5.5 | 175.2 | 34 | 37 | 16 | 14 (11) | 34 | [rapor](09-akilli-sulama/rapor.md) |
| 10 | 81 il kuraklık | tamamlandı | 34.7 | 267.6 | 39 | 28 | 9 | 0 (0) | 895 | [rapor](10-81-il-kuraklik/rapor.md) |
| 11 | Zirai don | tamamlandı | 11.9 | 186.7 | 36 | 24 | 7 | 0 (0) | 186 | [rapor](11-zirai-don/rapor.md) |
| 12 | Toprak organik madde | tamamlandı | 37.1 | 281.9 | 43 | 29 | 12 | 0 (0) | 1543 | [rapor](12-toprak-organik-madde/rapor.md) |
| 13 | AI hastalık teşhisi | tamamlandı | 10.1 | 189.8 | 36 | 22 | 7 | 0 (0) | 89 | [rapor](13-ai-hastalik-teshisi/rapor.md) |
| 14 | Tarım robotları | tamamlandı | 5.3 | 177.8 | 22 | 11 | 3 | 2 (2) | 45 | [rapor](14-tarim-robotlari/rapor.md) |
| 15 | Uydu/dron hassas tarım | tamamlandı | 4.5 | 179.8 | 33 | 25 | 9 | 3 (3) | 20 | [rapor](15-uydu-dron-hassas-tarim/rapor.md) |
| 16 | Patent fırsatları | tamamlandı | 7.5 | 190.3 | 25 | 29 | 14 | 0 (0) | 153 | [rapor](16-patent-firsatlari/rapor.md) |
| 17 | TAGEM araştırmaları | tamamlandı | 13.4 | 209.9 | 47 | 26 | 7 | 0 (0) | 339 | [rapor](17-tagem-arastirmalari/rapor.md) |
| 18 | AB/Türkiye destekleri | tamamlandı | 7.1 | 187.8 | 35 | 25 | 7 | 1 (1) | 73 | [rapor](18-ab-turkiye-destekleri/rapor.md) |
| 19 | Hasat sonrası kayıp | tamamlandı | 10.0 | 176.4 | 36 | 39 | 16 | 23 (18) | 86 | [rapor](19-hasat-sonrasi-kayip/rapor.md) |
| 20 | Türkiye 2035 yol haritası | tamamlandı | 8.2 | 186.3 | 24 | 30 | 16 | 0 (0) | 197 | [rapor](20-turkiye-2035-yol-haritasi/rapor.md) |

## Ortak eksikler (19 pilot, konu × neden)

| Konu | Eksik sayısı |
|---|---|
| ekonomi | 2748 |
| pazar | 388 |
| don | 279 |
| su | 275 |
| hayvancilik | 233 |
| yem | 73 |
| thi | 19 |
| uretim | 14 |
| teknoloji | 13 |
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
| ekonomi | Mazot: kullanım miktarı kaynağı bulunamadı | 387 |
| ekonomi | Tohum: kullanım miktarı kaynağı bulunamadı | 387 |
| ekonomi | Sulama: kullanım miktarı kaynağı bulunamadı | 385 |
| ekonomi | İşçilik: kullanım miktarı kaynağı bulunamadı | 383 |
| ekonomi | İlaç: kullanım miktarı kaynağı bulunamadı | 380 |
| ekonomi | Gübre: kullanım miktarı kaynağı bulunamadı | 379 |
| pazar | işlem görmüş borsa fiyatı yok | 374 |
| don | don–ekim karşılaştırması bu ürün için yok | 279 |
| su | ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulam | 233 |
| hayvancilik | il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor) | 233 |
| ekonomi | Kira: fiyat başka bir ile ait | 200 |
| ekonomi | Kira: kaynaklı fiyat bulunamadı | 190 |
| su | TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok | 42 |
| yem | bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa | 31 |
| thi | öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok) | 19 |

## Açık kaynak keşfi: hazinede bulunamayanı araştırma (`scripts/pilot20_kesif.py`)

Her pilotun görev kuyruğundaki konusuna uygun en öncelikli eksiği, `app.cozum_kesfi` ile 6 dilde açık kaynaklarda (OpenAlex, Europe PMC, Crossref, DOAJ, Semantic Scholar; robots kapısı) arandı. Adaylar doğrulanacak bilgi adayıdır; hazineye yazılmadı. Konu ilgisi otomatik ölçüldü, bazı adaylar konu dışı olabilir. Eksik metni "uzman motor ya da veri yok" olan görevlerde konu metni aranır; sözlükte karşılığı olmayan konular yalnız Türkçe aranır (çeviri eklenmez), bu yüzden sonuç azdır. Konusunda kuyruk görevi olmayan pilotta (4, 12, 17) pilot başlığı arandı.

| # | Aranan eksik | Konu / ürün | İlgili yayın | Aday cümleli | Ölçülmüş etki | Türkiye adresli | Süre (sn) |
|---|---|---|---|---|---|---|---|
| 1 | Sulama: kullanım miktarı kaynağı bulunamadı | ekonomi / dairy | 27 | 20 | 15 | 1 | 79.9 |
| 2 | il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekle | hayvancilik / — | 74 | 34 | 12 | 5 | 169.6 |
| 3 | Mısır silajı, KM en yüksek örnek: enerji: enerji değeri kaydı yok; pro | yem / — | 46 | 24 | 10 | 4 | 187.3 |
| 4 | Küçükbaş mera ekonomisi | Küçükbaş mera ekonomisi / — | 9 | 3 | 1 | 4 | 30.9 |
| 5 | İlaç: kullanım miktarı kaynağı bulunamadı | ekonomi / wheat | 24 | 13 | 7 | 0 | 63.7 |
| 6 | Mazot: kullanım miktarı kaynağı bulunamadı | ekonomi / maize | 38 | 29 | 20 | 3 | 123.3 |
| 7 | Kira: kaynaklı fiyat bulunamadı | ekonomi / citrus | 20 | 14 | 8 | 0 | 96.6 |
| 8 | İşçilik: kullanım miktarı kaynağı bulunamadı | ekonomi / sunflower | 24 | 22 | 18 | 3 | 102.7 |
| 9 | ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye g | su / — | 71 | 39 | 29 | 5 | 81.3 |
| 10 | TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok | su / wheat | 19 | 13 | 11 | 0 | 104.6 |
| 11 | don–ekim karşılaştırması bu ürün için yok | don / wheat | 9 | 4 | 3 | 0 | 75.6 |
| 12 | Toprak organik madde | toprak / — | 78 | 40 | 16 | 1 | 176.0 |
| 13 | bu konu için uzman motor ya da veri yok | Türkiye saha görüntü veri seti / — | 10 | 3 | 1 | 4 | 34.8 |
| 14 | bu konu için uzman motor ya da veri yok | robotların Türkiye fiyatı ve servis ağı / — | 8 | 4 | 2 | 6 | 40.7 |
| 15 | bu konu için uzman motor ya da veri yok | teknoloji yatırımı için Türkiye teklif fiyatları / — | 10 | 5 | 0 | 2 | 38.5 |
| 16 | eşleşen pilot/proje tasarımı yok | teknoloji / — | 54 | 23 | 10 | 4 | 46.0 |
| 17 | TAGEM araştırmaları | bilim / — | 51 | 31 | 11 | 1 | 180.7 |
| 18 | İşçilik: miktarın dönemi belgede yok | ekonomi / cotton | 27 | 16 | 6 | 0 | 140.6 |
| 19 | işlem görmüş borsa fiyatı yok | pazar / wheat | 21 | 11 | 3 | 2 | 158.9 |
| 20 | bu konu için uzman motor ya da veri yok | yerli sanayi kapasitesi envanteri / — | 9 | 6 | 2 | 2 | 12.9 |

## Kapatmak için gerekenler (uydurma yok; editör kararı)

- **Maliyet:** AgroEngine maliyet kataloğunda ürün × il kullanım miktarı (gübre, mazot, ilaç, tohum, işçilik, sulama) kaynakla girilmedikçe güncel TL/da hesabı yapılmaz. Bu raporlardaki yayın değerleri aday kaynaktır; editör doğruladıktan sonra yetkili toplayıcı kataloğa yazar.
- **Bilimsel bulgu:** özetlerden çıkan alıntılar doğrulama adayıdır; tam metin (PDF) sunucuda `tob_belge` kuyruğunda işlenir (CC önce, döngü başına 4 belge).
- **Türkiye uyarlaması:** işletme ölçeği, altyapı, mevzuat ve hayvan refahı/bitki sağlığı etkenleri için saha ya da resmî kayıt gerekir; bu çalışmada veri yok.
- **İşlenen PDF:** bu yerel çalıştırma PDF indirmedi (0); sunucudaki ilk `tob_belge` sonucu döngü bitince eklenecek.

