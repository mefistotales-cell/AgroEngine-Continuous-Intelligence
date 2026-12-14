# Eksiklerden araştırma görevleri (#421)

20 pilotun eksikleri `app.arastirma_kuyrugu uret` ile tekil, öncelikli görevlere çevrildi: **2227** görev (aynı eksik ikinci görev açmaz; her yeni bildirim talep sayısını artırır). Sunucuda aynı kuyruk (`$STATE/arastirma-kuyrugu.sqlite3`) derin araştırma adımıyla her gün güncellenir; 9 yeni pilot sorusu programa eklendi. Görevler önerilen kaynaklardan (bulunabileceği yerler) aranır; sonuç vermeyen kaynak deneyim belleğiyle tekrar denenmez. Bulunan değer doğrulama kuyruğuna gider; hazineye yalnız yetkili toplayıcı yazar.

## Konu × öncelik

| Konu | P0 | P1 | P2 | P3 |
|---|---|---|---|---|
| TÜRKPATENT tarım sınıfı sayıları | 0 | 0 | 1 | 0 |
| Türkiye patent ve proje sayıları | 0 | 0 | 1 | 0 |
| Türkiye saha görüntü veri seti | 0 | 0 | 1 | 0 |
| besi işletmesi gider kalemleri (veteriner, işçilik, amortisman) kaynaklı kayıt | 0 | 0 | 1 | 0 |
| besi süresi ve başlangıç ağırlığına göre işletme örnekleri | 0 | 0 | 1 | 0 |
| bilim | 0 | 10 | 0 | 0 |
| depolama kapasitesi ve maliyeti | 0 | 0 | 1 | 0 |
| don | 0 | 0 | 129 | 0 |
| dünya maliyet kaynaklarının (USDA, agri benchmark, FADN) aynı kalem tanımına eşlenmesi | 0 | 0 | 1 | 0 |
| ekonomi | 1559 | 0 | 0 | 0 |
| hayvan sağlığı ve besleme sonucu uzman doğrulaması (veteriner/zootekni) | 0 | 0 | 1 | 0 |
| hayvancilik | 0 | 92 | 0 | 0 |
| ihracat ve pazarlama kanalı | 0 | 0 | 1 | 0 |
| iklim | 0 | 0 | 12 | 0 |
| il düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor) | 0 | 0 | 1 | 0 |
| il düzeyi çiğ süt fiyatı (TÜİK serisi Türkiye geneli) | 0 | 0 | 1 | 0 |
| ilaç kullanımına etki ölçümü | 0 | 0 | 1 | 0 |
| kooperatif ortak kullanım örnekleri | 0 | 0 | 1 | 0 |
| kuru ve sulu koşul ayrımıyla ülke örnekleri | 0 | 0 | 1 | 0 |
| küçük işletmede işçilik süresi kaydı | 0 | 0 | 1 | 0 |
| patent veri tabanı erişimi (API ve lisans doğrulaması bekliyor) | 0 | 0 | 1 | 0 |
| pazar | 0 | 0 | 0 | 230 |
| politika | 0 | 0 | 0 | 9 |
| robotların Türkiye fiyatı ve servis ağı | 0 | 0 | 1 | 0 |
| su | 0 | 0 | 116 | 0 |
| teknoloji | 0 | 0 | 8 | 0 |
| teknoloji yatırımı için Türkiye teklif fiyatları | 0 | 0 | 1 | 0 |
| thi | 0 | 0 | 1 | 0 |
| toprak | 0 | 0 | 6 | 0 |
| uretim | 0 | 9 | 0 | 0 |
| veteriner ve hayvan sağlığı maliyeti | 0 | 0 | 1 | 0 |
| yem | 0 | 23 | 0 | 0 |
| yem mevzuatı uygunluğu | 0 | 0 | 1 | 0 |
| yerli küspe tedarik sürekliliği ve mevsimsel bulunabilirlik | 0 | 0 | 1 | 0 |
| yerli sanayi kapasitesi envanteri | 0 | 0 | 1 | 0 |
| çok yıllık kuruluş maliyeti | 0 | 0 | 1 | 0 |

## Görev aileleri ve bulunabileceği yerler (önerilen kaynaklar)

| Konu | Eksik | Görev | Talep | Öncelik | Örnek ürün/il | Önerilen kaynaklar | Başarı ölçütü |
|---|---|---|---|---|---|---|---|
| ekonomi | Sulama | 223 | 416 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | Mazot | 222 | 415 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | İşçilik | 222 | 414 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | Gübre | 221 | 413 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | İlaç | 221 | 413 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | Tohum | 221 | 413 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | Kira | 220 | 411 | P0 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| pazar | işlem görmüş borsa fiyatı yok | 216 | 393 | P3 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| don | don–ekim karşılaştırması bu ürün için yok | 129 | 286 | P2 | dairy/Adana, dairy/Bursa, dairy/Konya, dairy/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| su | ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye g | 81 | 240 | P2 | —/Adana, —/Bursa, —/Konya, —/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| hayvancilik | il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekle | 81 | 240 | P1 | —/Adana, —/Bursa, —/Konya, —/İzmir | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| su | TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok | 25 | 45 | P2 | wheat/Artvin, wheat/Bolu, wheat/Bursa, wheat/İstanbul | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar  | 7 | 34 | P1 | citrus/Türkiye, maize/Türkiye, sunflower/Türkiye, wheat/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | Dekar başına girdi kullanım miktarları (gübre saf besin ve ticari, toh | 1 | 21 | P0 | —/Türkiye | DergiPark işletme anketleri, YÖK Tez Merkezi, TAGEM enstitü raporları | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| ekonomi | İşçilik ücreti (saat/gün, kadın/erkek), arazi kirası, tarımsal sulama  | 1 | 21 | P0 | —/Türkiye | TÜİK tarım işçisi ücret istatistiği (SDMX labor_wage 844 seri hazinede), EPDK tarifeleri, ziraat odası kira rayiçleri | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | İl bazında hayvan sayıları (sığır kültür/melez/yerli, manda, koyun, ke | 1 | 21 | P1 | —/Türkiye | TÜİK MEDAS Hayvancılık İstatistikleri (İBBS 3. düzey), TÜİK MEDAS Kümes Hayvancılığı, TÜİK MEDAS Süt Ürünleri İstatistikleri | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| su | Sulama suyu fiyatları (DSİ ücret tarifeleri, sulama birlikleri, kooper | 1 | 21 | P2 | —/Türkiye | DSİ su kullanım hizmet bedelleri (Resmî Gazete), sulama birlikleri | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| iklim | Günlük THI (il); mevcut THI aylık ve öğle saatine yaklaşık (tek hücre) | 1 | 21 | P2 | —/Türkiye | AgERA5 günlük Tmax ve bağıl nem, ERA5-Land saatlik (#260) | Kanıt sınıfı 'model' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| pazar | Üretici, toptancı (hal) ve perakende fiyatları aynı ürün-tarih-il için | 1 | 21 | P3 | —/Türkiye | Hal Kayıt Sistemi, belediye hal bültenleri, TÜİK TÜFE madde fiyatları | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| thi | öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 n | 1 | 20 | P2 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| iklim | Ürünlere göre sıcaklık ve iklim risk eşikleri (23 ürün; çiçeklenme don | 1 | 18 | P2 | —/Türkiye | FAO ECOCROP, DergiPark, Europe PMC | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| pazar | TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok | 4 | 15 | P3 | cattle/Türkiye, pepper/Türkiye, sunflower/Türkiye, wheat/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| teknoloji | Türkiye'deki gerçek saha denemeleri (20/20) | 1 | 14 | P2 | —/Türkiye | TAGEM, TÜBİTAK, DergiPark | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| uretim | MEDAS'ta kayıt yok | 9 | 14 | P1 | citrus/Konya, citrus/Malatya, wheat/Rize, wheat/Trabzon | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| teknoloji | eşleşen pilot/proje tasarımı yok | 1 | 13 | P2 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | Mazot, gübre, ilaç ve tohum için güncel (2024–2026) kaynaklı Türkiye g | 1 | 11 | P0 | —/Türkiye | TZOB, TÜİK Tarım-GFE, TİGEM tohumluk fiyatları, EPDK | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| su | Ürünlerin gerçek (ölçülmüş) su tüketimi — mevcut ETc model/rehber | 1 | 11 | P2 | —/Türkiye | FAO WaPOR (uydu, model), TAGEM lizimetre çalışmaları, DergiPark | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Türkiye menşeli yem hammaddelerinin laboratuvar analizleri (kaynak | 1 | 7 | P1 | —/Türkiye | DergiPark, YÖK Tez, TAGEM, il kontrol laboratuvarları | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Mısır silajı, KM ortalaması | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | Mısır silajı, KM en düşük örnek | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | Mısır silajı, KM en yüksek örnek | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | Yonca kuru otu, kaynak 1 KM | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| yem | Buğday samanı, Özkan ve ark. 2020 KM | 1 | 6 | P1 | —/Türkiye | — (motor/kaynak yok: yeni kaynak keşfi gerekir) | Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz |
| ekonomi | 23 ürün için bölgesel (il/bölge) dekar başına üretim maliyeti; motorda | 1 | 1 | P0 | —/Türkiye | TEPGE ürün raporları, il tarım ve orman müdürlüğü maliyet çizelgeleri (bilgi edinme), ziraat odaları, ticaret borsaları, DergiPark | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| ekonomi | Makine amortismanı, bakım-onarım, makine kira (hizmet) bedelleri | 1 | 1 | P0 | —/Türkiye | TEPGE, ziraat odaları makine kira tarifeleri, üniversite işletme analizleri | Kanıt sınıfı 'karma' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| ekonomi | Hasat, nakliye ve depolama maliyetleri (TL/ton, TL/ton-km) | 1 | 1 | P0 | —/Türkiye | ticaret borsaları, TMO, lisanslı depo tarifeleri, DergiPark | Kanıt sınıfı 'karma' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| ekonomi | Üretici kâr marjı ve başabaş fiyatı (maliyet ile aynı dönem/il üretici | 1 | 1 | P0 | —/Türkiye | TÜİK üretici fiyatları (SDMX producer_price 2.746 seri), ticaret borsaları | Kanıt sınıfı 'karma' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| ekonomi | İşletme büyüklüğüne göre maliyet farkları (küçük/orta/büyük) | 1 | 1 | P0 | —/Türkiye | DergiPark, YÖK Tez, FADN benzeri Türkiye çiftlik muhasebe veri ağı (ÇMVA) | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| ekonomi | Tarımsal desteklerin dekar maliyetine etkisi (destek/maliyet oranı) | 1 | 1 | P0 | —/Türkiye | Resmî Gazete destek kararları, Tarım ve Orman Bakanlığı, OECD PSE | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Irk bazında süt ve et verimi (Holstein, Simental, Montofon, yerli ırkl | 1 | 1 | P1 | —/Türkiye | TİGEM, Damızlık Sığır Yetiştiricileri Merkez Birliği (soy kütüğü), ICAR, Interbull, DergiPark | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Canlı ağırlık artışı ve yem dönüşüm oranı (besi sığırı, kuzu, broyler) | 1 | 1 | P1 | —/Türkiye | DergiPark besi denemeleri, TAGEM, USDA | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Buzağı kayıpları, döl verimi, laktasyon süresi | 1 | 1 | P1 | —/Türkiye | TİGEM işletme raporları, DergiPark, ICAR | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Büyükbaş ve küçükbaş işletme ölçek dağılımı (il bazında) | 1 | 1 | P1 | —/Türkiye | TÜİK, TÜRKVET/HAYBİS istatistik sayfaları, 2001 GTS | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Bölgesel hayvan hastalıkları ve ekonomik yükü (şap, brusella, LSD, PPR | 1 | 1 | P1 | —/Türkiye | WOAH WAHIS, GKGM, DergiPark | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Isı stresinin süt verimi kaybı ve ekonomik etkisi (Türkiye ölçümü) | 1 | 1 | P1 | —/Türkiye | DergiPark, Europe PMC, THI arşivi | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Ahır enerji ve su tüketimi (kWh/baş, L/baş/gün) | 1 | 1 | P1 | —/Türkiye | DergiPark, TAGEM, üniversite tezleri | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Süt ve besi işletmesi yatırım maliyetleri (TL/baş kapasite) | 1 | 1 | P1 | —/Türkiye | TKDK/IPARD hibe proje bedelleri, kalkınma ajansı fizibiliteleri, DergiPark | Kanıt sınıfı 'karma' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Mera kapasitesi ve ot verimi (kg KM/da, il) | 1 | 1 | P1 | —/Türkiye | Mera Daire Başkanlığı, TAGEM çayır-mera enstitüleri, DergiPark | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| hayvancilik | Kanatlı (yumurta, broyler) ve arıcılık ekonomisi (maliyet, il bal veri | 1 | 1 | P1 | —/Türkiye | TÜİK, BESD-BİR, YUM-BİR, Türkiye Arı Yetiştiricileri Merkez Birliği | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Bölgesel kaba yem kalitesi (HP, NDF, ADF; il/bölge) | 1 | 1 | P1 | —/Türkiye | DergiPark, TAGEM tarla bitkileri enstitüleri | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Yerel yemlerin sindirilebilirliği (in vivo/in vitro) | 1 | 1 | P1 | —/Türkiye | DergiPark, Europe PMC | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Alternatif yem hammaddeleri (yan ürünler, böcek proteini, narenciye po | 1 | 1 | P1 | —/Türkiye | Feedipedia (künye), EFSA, DergiPark | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Yem işleme teknolojilerinin besin değerine etkisi (peletleme, flake, s | 1 | 1 | P1 | —/Türkiye | Europe PMC, DergiPark | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Mikotoksin (aflatoksin, DON, zearalenon) araştırmaları ve Türkiye örne | 1 | 1 | P1 | —/Türkiye | EFSA, DergiPark, RASFF | Kanıt sınıfı 'olcum' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Yem fiyatlarının tarihsel değişimi (karma yem, arpa, mısır, saman, yon | 1 | 1 | P1 | —/Türkiye | USK yem fiyat grafikleri, TÜRKİYEM-BİR, ticaret borsaları, TÜİK Tarım-GFE | Kanıt sınıfı 'resmi_istatistik' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Yem maliyeti ile süt/et verimi ilişkisi (süt-yem paritesi ötesi) | 1 | 1 | P1 | —/Türkiye | USK parite, DergiPark | Kanıt sınıfı 'karma' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| yem | Türkiye'de karşılaştırmalı besleme deneyleri | 1 | 1 | P1 | —/Türkiye | DergiPark, YÖK Tez, Europe PMC | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
| bilim | Araştırma tasarımı tespiti (%25) | 1 | 1 | P1 | —/Türkiye | mevcut 68 makale örneklemi | Kanıt sınıfı 'bilimsel_deney' olan kaynaklı kayıt ve eksik kapanışı (knowledge gap_closure) |
