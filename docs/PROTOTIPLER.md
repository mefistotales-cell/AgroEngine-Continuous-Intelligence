# Üç prototip (V2 §16), 11 Aralık 2026

Üç araştırma sorusu `config/arastirma_sorulari.json`'da tanımlı. Her biri `app/arastirma_yurutucu` ile çalıştı. Çıktılar `datasets/arastirma/<id>/` klasöründe:
- `rapor.md`;
- `kayit.json` (görev kimliği, adım ve motor günlüğü);
- `hafiza_adaylari.json`;
- grafik (`yagis.svg`).

Hazine taraması `data` dalı `ad448a7` kopyasındaki `research` ve `tuik` arşivleriyle yapıldı. Hazineye hiçbir şey yazılmadı.

Bunlar araştırma prototipidir. Saha denemesi, öneri ya da yayın değildir. Veri eksik olan yerde sonuç **koşulludur**: hesap üretilmedi ve neyin eksik olduğu yazıldı.

## Özet (ölçülen)

| | A — Çukurova mısır | B — Süt ekonomisi | C — Çukurova narenciye |
|---|---|---|---|
| Kapsam | Adana, Mersin | Türkiye düzeyi | Adana, Mersin |
| Motorlar | iklim, don, toprak, su, üretim, ekonomi, pazar, bilim, teknoloji | yem, hayvancılık, THI, bilim, teknoloji | iklim, don, toprak, su, üretim, ekonomi, pazar, bilim, teknoloji |
| Adımlar | 13/13 | 13/13 | 13/13 |
| Süre | 2,9 sn | 1,1 sn | 2,9 sn |
| İzlenebilir kaynak (adres + SHA-256) | 14/14 | 5/5 | 13/23 (10 maliyet kaynağının özeti yok) |
| Eksik | 20 | 12 | 21 |
| Ekonomi | Hesaplanmadı: 7 kalemden 7'si eksik | Çalıştırılmadı: maliyet motoru il ister; süt maliyet kalemi kataloğu yok | Adana kısmi (4 kalem eksik, kısmi toplam 227–283 TL/da); Mersin 7/7 eksik |
| Bilimsel kayıt | 5 (bulgu okunmamış) | 17 (bulgu okunmamış) | 1 (bulgu okunmamış) |
| Alternatif karşılaştırması | Yapılmadı (okunmuş bulgu yok) | Yapılmadı | Yapılmadı |

**Ortak sonuç.** Üç soruda da brüt marj, başabaş ve maliyet azaltma önerisi **üretilmedi**. Üç şey eksik:
- kaynaklı girdi kullanım miktarları;
- kg/da birimi doğrulanmış yerel işlem fiyatı;
- tam metni okunmuş bilimsel bulgu.

Yürütücü bu eksikleri ve gereken saha kanıtını raporda sıralıyor.

## Prototip A — Çukurova mısır
- **Üretim (TÜİK MEDAS 2025, son yıl geçici olabilir).**
  - Adana 1.031.473 ton, 1.155 kg/da; son 10 yıl 717.802–1.086.606 ton.
  - Mersin 144.216 ton, 1.231 kg/da.
- **İklim.**
  - Adana: il ağırlık merkezi hücresinin yağışı (1.120 mm) tarım alanı normalinden (751 mm) %49 fazla.
  - Mersin: hücre Toroslarda (10,4 °C, 113 don günü).
  - Bu yüzden tarım alanı için yalnız CHIRPS tarım ağırlıklı yağış ve AgERA5 tarım ağırlıklı ET₀ kullanılabilir. Tarım ağırlıklı sıcaklık/don serisi eksik; bu §9'un girdisidir.
- **Don.** Rehber ekim günü, 1978–2012'de bazı yıllarda son dondan önce kalıyor.
- **Ekonomi.** Adana ve Mersin mısırında 7 maliyet kaleminin hiçbirinde kaynaklı kullanım miktarı yok.
  - Borsa fiyatı var (Adana Ticaret Borsası, 9 Aralık 2026), ama birimi bültende "kanit_gerekli". Bu yüzden kg fiyatı varsayılmadı.

## Prototip B — Süt ekonomisi
- **THI (aylık öğle yaklaşımı, 2025, 81 il).**
  - Yılın en yüksek aylık değeri: en düşük 63,5, medyan 77,1, en yüksek 85,4 (Adana, Ağustos).
  - Eşik ve stres sınıfı verilmedi: türe ve ırka göre değişir ve kaynaksız eşik yazılmaz.
- **Hayvancılık (Türkiye).**
  - Çiğ süt tavsiye fiyatı 22,22 TL/L (2026, güncel). FAO 2024 sağılan inek 6.225.000, verim 3.380 kg/baş.
  - 2014, 2017 ve 2020 tarihli maliyet kalemleri rapordaki tabloda "tarihsel" etiketli; güncel değer olarak kullanılmadı.
- **Yem.** Kuru madde başına maliyet 8 senaryoda var. Enerji ve protein başına maliyet yalnız 1 senaryoda (yonca kuru otu) hesaplanabildi; 7'sinde besin değeri kaydı yok.
- **Uyarı.** Besin değeri tek başına güvenli rasyon için yeterli değildir. Hayvan sağlığı önerisi uzman doğrulaması ister.
- **Motoru olmayan konular.**
  - İl düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor);
  - veteriner/sağlık maliyeti;
  - çiğ süt fiyat serisi.

## Prototip C — Çukurova narenciye
- **Üretim (MEDAS 2025).**
  - Adana 1.931.403 ton, Mersin 1.023.122 ton (portakal, mandalina, limon, greyfurt toplamı).
  - Adana'da 2023'te 3,11 milyon ton (limon 921 bin, mandalina 1,32 milyon). Yaprak kodlar denetlendi; çift sayım yok.
  - Verim kg/ağaç olarak yayımlanıyor. kg/da'ya çevrilmedi: dağınık ağaçlar alan dışında kalır.
- **Su.** Rehber ETc: Adana 741 mm, Mersin 897 mm. DSİ sulama oranı 2024: Adana 0,98, Mersin 0,76.
- **Ekonomi.** Narenciye çok yıllıktır.
  - Kuruluş ve yıllık işletme maliyeti ayrılmadı; "tohum" kalemi kuruluşa aittir.
  - Bu ayrım editör kararı bekliyor. Maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.
- **Pazar.** Borsa bültenlerinde Adana ve Mersin için işlem görmüş narenciye fiyatı yok. Hal bülteni kapsamında da yok.
- **Motoru olmayan konular.** Depolama kapasitesi ve maliyeti, ihracat ve pazarlama kanalı, çok yıllık kuruluş maliyeti.

## Prototipleri koşulsuz sonuca götürecek veriler
1. Girdi kullanım miktarları: üretici anketi ya da kaynaklı maliyet çizelgesi. Mısır ve narenciye, Adana ve Mersin.
2. Kg birimli yerel işlem fiyatı: borsa bülteninde birimi açık olan fiyat; narenciye için hal fiyatı.
3. Bilimsel kayıtların tam metin incelemesi ve uzman etiketi (§7).
4. Tarım alanı ağırlıklı günlük sıcaklık ve nem: don günü, sıcak gün, günlük THI (§9).
5. İl düzeyi hayvan sayısı ve süt üretimi (TÜİK; kullanıcı indiriyor).
6. Editör kararları: çok yıllık kuruluş/işletme ayrımı; kuru tarımda sulama "uygulanmaz".

## Güncelleme: TÜİK üretici fiyatı ve NASA POWER (11 Aralık 2026, öğleden önce)

Yeni veriyle üç prototip aynı hazine kopyasıyla (`ad448a7`) yeniden çalıştırıldı. Hepsi 13/13 adım tamam. Veriler #306 (TÜİK aylık üretici fiyatı) ve #307'den (NASA POWER nokta × ay özeti) geliyor. Değerler ölçülmüştür.

**A — mısır.** TÜİK Türkiye geneli üretici fiyatı:
- 2026-10'da 14,45 TL/kg; son 12 kayıt 11,06–14,45; bir yıl önce 11,04.
- MEDAS kg/da verimiyle brüt gelir (maliyet düşülmemiş, marj değil):
  - Adana 12.774–16.690 TL/da;
  - Mersin 13.615–17.788 TL/da.
- Marj ve başabaş hâlâ hesaplanmadı: 7 maliyet kaleminin 7'si eksik.
- Bu fiyat il ya da borsa fiyatı değildir.

**B — süt.**
- Çiğ inek sütü üretici fiyatı 2026-10'da 25,83 TL/kg; son 12 kayıt 18,58–25,83; bir yıl önce 17,77. Rapordaki tavsiye fiyatı 22,22 TL/L ayrı bir göstergedir; ikisi birleştirilmedi.
- Süt/yem paritesi hesaplanmadı: yem fiyatları kuru madde başına, süt fiyatı kg başına; aynı tabana çevrilmedi.
- NASA POWER günlük ortalama THI (öğle THI'si değil), 2025, rakımı ≤ 300 m olan 17 ayrı hücre:
  - en düşük 75,5, medyan 79,6, en yüksek 83,4 (İncirlik, Adana, Ağustos);
  - 119 yüksek hücreli nokta elendi.
- "Çiğ süt fiyat serisi" eksiği kapandı. Yerine "il düzeyi çiğ süt fiyatı" eksiği yazıldı.

**C — narenciye.** TÜİK fiyatları (2026-10, TL/kg):
- mandalina 8,05 (son 12 kayıt 6,51–19,53);
- limon 9,57 (8,43–51,91);
- greyfurt 10,18;
- portakal 17,94 (2026-04; sezon dışı aylar boş).

Sezonluk ürünlerde son 12 kayıt iki sezona yayılıyor. Brüt gelir hesaplanmadı: verim kg/ağaç, dekardaki ağaç sayısının kaynağı yok.

**NASA POWER ve don.** Mersin kıyı istasyonunun hücresi 1.332 m rakımlı. Bu yüzden NASA POWER donu narenciye için kullanılmadı (#307). Tarım alanı ağırlıklı sıcaklık ve don eksiği sürüyor.

## Güncelleme: yeni veriler motorlara bağlandı (11 Aralık 2026, gece)

Üç prototip #344'ten sonra yeniden çalıştırıldı. Kod ana dal `15825ad`, hazine data dalı `c29ae13` kopyası. Hepsi 13/13 adım tamam. Süreler: A 3,2 sn, B 1,9 sn, C 3,5 sn. Eksik sayıları değişmedi: A 20, B 12, C 21. Tarım ağırlıklı iklim eksiği kapandı; yerine ürün bazında DSİ sulama ücreti eksiği yazıldı.

- **İklim (A, C).** ERA5-Land tarım alanı ağırlıklı seri (2015–2025 ortalaması, gün UTC):
  - Adana: 18,2 °C, 885,8 mm, don günü 8,5, Tmax≥35 günü 19,7.
  - Mersin: 16,2 °C, 621,3 mm, don günü 15,7, Tmax≥35 günü 1,6.
  - AgERA5 tek hücre değerleri Mersin'de 10,4 °C ve 113,5 don günüydü. Fark temsil farkıdır; iki seri de yeniden analizdir, ölçüm değildir.
- **Toprak (A, C).** SoilGrids 250 m il ortalamaları eklendi. Örnek Adana: 0–30 cm karbon stoku 47,7 t/ha, tarla kapasitesinde su 30,7 %hac, solma noktasında su 20,5 %hac, kaba parça 16,6 %hac. Model tahminidir, tarla analizi değildir.
- **Destek (A, C).** Ayrı gelir kalemi; maliyetten düşülmez. Temel destek, TL/da:
  - Mısır: 244 / 477,1 / 574,6 (2025 / 2026 / 2027). Koşullu: planlı üretim ve yerli sertifikalı tohum (toplanmaz).
  - Narenciye ("Diğer ürünler"): 244 / 367 / 442. Koşullu destek yok.
- **Su (A, C).** DSİ sulama ücreti 2026 yalnız Türkiye geneli aralık olarak verildi: alan 149–3.428 TL/da (ikincil derleme). Maliyete konmadı.
- **Teknoloji.** CORDIS başlık eşleşmesi:
  - mısır 9 proje (Türkiye ortaklı 0);
  - süt 44 (1: NMR-IMPROV);
  - narenciye 9 (1: IPM-4-Citrus).
  - Proje kaydıdır, kanıt değildir.

Ortak sonuç değişmedi: marj, başabaş ve maliyet azaltma önerisi **üretilmedi**. Ana eksik hâlâ kaynaklı girdi kullanım miktarlarıdır.
