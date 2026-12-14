# Pilot 05 — Buğday maliyeti

**Soru:** Türkiye'de buğday üretim maliyeti ve kârlılığı, karşılaştırılabilir üretim koşullarındaki ülkelerle (ABD, Fransa, Almanya, Polonya, Avustralya, Kanada) nasıl kıyaslanır?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-bugday-dunya-maliyet-20261213T181623Z-d5ede1ae` |
| İller | Konya, Adana |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 23 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 285 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 6 yayın, 2020 sonrası 3 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 3, düzey {'B2': 2, 'B3': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 14 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 27 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 4.5 sn / 177.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de buğday üretim maliyeti ve kârlılığı, karşılaştırılabilir üretim koşullarındaki ülkelerle (ABD, Fransa, Almanya, Polonya, Avustralya, Kanada) nasıl kıyaslanır?

Görev: `v7-bugday-dunya-maliyet-20261213T181623Z-d5ede1ae` · iç analiz, yayın yok · 2026-12-13T18:16:23Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 1867 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2535 ms |  |
| 6 | Kaynak doğrulama | tamam | 0 ms |  |
| 7 | Bilimsel kanıt | tamam | 0 ms |  |
| 8 | Türkiye uyarlaması | tamam | 0 ms |  |
| 9 | Ekonomik hesap | tamam | 0 ms |  |
| 10 | Alternatif çözümler | tamam | 0 ms |  |
| 11 | Rapor ve grafik | bu belge | — |  |
| 12 | Belirsizlik ve saha ihtiyacı | tamam | 0 ms |  |
| 13 | Kalıcı hafıza adayları | tamam | 0 ms |  |

## Motorlar

| Motor | Durum | Süre | Eksik | Uyarı |
|---|---|---|---|---|
| iklim | tamam | 484 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 2 |  |
| toprak | tamam | 14 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 86 ms | 2 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1193 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 166 ms | 14 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 2 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 4 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 310 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir. |
| yem | tamam | 0 ms | 1 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 261 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410 | 0.98 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518 | 0.56 (2024) |

DSİ sulama ücreti 2026 (Türkiye geneli, ürün ayrımı yok, ikincil derleme): alan 149–3428 TL/da, hacim 200–1104 TL/1000 m³. Maliyete konmadı.

## Su: Türkiye düzeyi (FAO AQUASTAT)

| Gösterge | Son resmî (A) | Son kayıt | Not |
|---|---|---|---|
| % of the cultivated area equipped for irrigation [4331] | — | 8.168 % (2023, tahmin) |  |
| Agricultural water withdrawal [4250] | 56.127 10^9 m3/year (2022) | 56.127 10^9 m3/year (2023, imputasyon) |  |
| Agricultural water withdrawal as % of total water withdrawal [4254] | — | 86.927 % (2023, imputasyon) |  |
| Area equipped for full control irrigation: actually irrigated [4461] | 1945 1000 ha (2022) | 1945 1000 ha (2023, imputasyon) |  |
| Area equipped for irrigation: total [4313] | 3564 1000 ha (2022) | 1958 1000 ha (2023, tahmin) | seri kırılması: 2023 tahmin değeri 1958, son resmî (2022) 3564; resmî değer esas alınır, fark kaynakla doğrulanmadan yorumlanmaz |
| Ratio between rainfed and irrigated yields [4557] | — | 1.607 birimsiz (2023, imputasyon) |  |
| SDG 6.4.2. Water Stress [4550] | — | 47.887 % (2023, tahmin) |  |
| Total renewable water resources [4188] | — | 211.6 10^9 m3/year (2023, imputasyon) |  |
| Total water withdrawal [4253] | 64.568 10^9 m3/year (2022) | 64.568 10^9 m3/year (2023, imputasyon) |  |

## Toprak (ISRIC SoilGrids 2.0, model tahmini; tarla analizi değil)

- Adana: clay_0-5cm_mean 31.0687 %; phh2o_0-5cm_mean 6.8930 pH; sand_0-5cm_mean 31.2191 %; soc_0-5cm_mean 45.1802 g/kg; ocd_0-5cm_250m 39.6479 kg/m3; ocs_0-30cm_250m 47.6709 t/ha; cfvo_0-5cm_250m 16.6275 vol%; wv0033_0-5cm_250m 30.7326 vol%; wv1500_0-5cm_250m 20.547 vol%
- Konya: clay_0-5cm_mean 30.3750 %; phh2o_0-5cm_mean 7.3679 pH; sand_0-5cm_mean 28.9746 %; soc_0-5cm_mean 31.5282 g/kg; ocd_0-5cm_250m 33.0637 kg/m3; ocs_0-30cm_250m 42.7469 t/ha; cfvo_0-5cm_250m 13.5161 vol%; wv0033_0-5cm_250m 30.4316 vol%; wv1500_0-5cm_250m 19.3488 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

2 ilde yılın en yüksek aylık öğle THI'si: en düşük 77.5, medyan 85.4, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Konya | 77.5 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 1 ayrı hücre (3 yüksek hücreli nokta elendi): en düşük 83.39, medyan 83.39, en yüksek 83.39.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| INCIRLIK | Adana | 80.9 | 83.39 | 8 |

## Pazar (borsa bültenleri)

- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (27)

- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / wheat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- dünya maliyet kaynaklarının (USDA, agri benchmark, FADN) aynı kalem tanımına eşlenmesi: bu konu için uzman motor ya da veri yok
- kuru ve sulu koşul ayrımıyla ülke örnekleri: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |

## Bilimsel kanıt

Eşleşen kayıt 3; düzey {'B2': 2, 'B3': 1}; bulgu metni okunmamış 3. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.
- AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).
- AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı.
- Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.
- ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil).
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- azaltılmış toprak işleme: 0 kayıt; yapılmadı: okunmuş bulgu yok
- değişken oranlı gübreleme: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- Copernicus AgERA5 il yıllık özeti (tek hücre) (model_yeniden_analiz_turevi, 2015-2025) — https://doi.org/10.24381/cds.6c68c9bb · sha256 5fdab0397584 · izlenebilir
- Copernicus ERA5-Land il yıllık özeti (tarım alanı ağırlıklı) (model_yeniden_analiz_turevi, 2015-2025) — https://doi.org/10.24381/cds.e2161bac · sha256 c878c60d49e3 · izlenebilir
- CHIRPS il yağış normali 1991-2020 (tarım alanı ağırlıklı) (uydu_istasyon_birlesik, 1991-2020) — datasets/iklim/chirps_il_normal_1991_2020.csv.gz · sha256 e58f18bc054c · izlenebilir
- SPI/SPEI il aylık (CHIRPS + AgERA5 ET₀, il alanı ortalaması) (model_yeniden_analiz_turevi) — datasets/iklim/kuraklik_spi_spei_il_aylik.csv.gz · sha256 36d2f57e1180 · izlenebilir
- Karaoğlu 2014 don takvimi × TAGEM-DSİ 2017 ekim rehberi (yayin_tablosu, 1978-2012) — datasets/iklim/don_rehber_ekim_karsilastirma.csv · sha256 8a0646f9ab9d · izlenebilir
- ISRIC SoilGrids 2.0 il ortalaması (model_tahmini) — datasets/su_toprak/soilgrids_il.csv.gz · sha256 cce16bc49353 · izlenebilir
- ISRIC SoilGrids 2.0, 250 m il özeti (Google Earth Engine, ek dosya) (model_tahmini) — datasets/su_toprak/ek/soilgrids_gee_250m_il_ozet.csv.gz · sha256 bbb427090f5d · izlenebilir
- AgERA5 FAO-56 ET₀ (tarım ağırlıklı) (model_yeniden_analiz_turevi) — datasets/iklim/agera5_et0_il_yillik.csv.gz · sha256 3a7c2e7cbf81 · izlenebilir
- FAO AQUASTAT Türkiye (kurumsal_derleme) — https://data.apps.fao.org/aquastat/ · sha256 032cf169db75 · izlenebilir
- TAGEM-DSİ 2017 bitki su tüketimi rehberi × MEDAS (resmi_yayin, 2017) — datasets/ekim/il_urun_rehber_medas.csv · sha256 c0b86de2716e · izlenebilir
- DSİ 2024 istatistikleri, sulama oranı (resmi_istatistik) — datasets/su_toprak/dsi_su_kaynaklari_2024.csv.gz · sha256 8d6bfe09d74b · izlenebilir
- DSİ sulama ücret tarifeleri 2017–2026 (ikincil derleme) (ikincil_derleme, 2026) — config/tepge_raporlari.json · sha256 73ffd8292177 · izlenebilir
- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- Adana Ticaret Borsası (borsa_bulteni, 2026-12-09) — https://adanatb.org.tr/wp-content/uploads/2026/12/09122026.pdf · sha256 d820a61c4bb8 · izlenebilir
- TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2) (resmi_istatistik, 2024-01–2026-10) — https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019 · sha256 9a06048d5795 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir
- Hayvancılık kayıtları (FAOSTAT, ulusal) (resmi_istatistik) — datasets/hayvancilik/kayitlar.jsonl · sha256 cd28c471aa40 · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **6** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **İklim Değişikliği Boyutunda Tarımsal Üreticilerin Net Karı Yüksek Ürünlere Yönlendirilmesi; Şakayık (Paeonia) Bitkisi Örneği** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1797137
  - “İncelenen işletmelerde arpanın dekara net getirisi 828 TL, çerezlik ayçiçeğinin dekara net getirisi 2.364 TL, dane mısırın dekara net getirisi 5.498 TL, ekmeklik buğdayın dekara net getirisi 1.583 TL, fasulyenin (kuru) dekara net getirisi 8.203TL, şeker pancarının dekara net getirisi 9.465 TL olduğu”
  - “2 yaşında bir şakayık bahçesinin dekara net getirisinin 466.104 TL, 5 yıllık bir şakayık bahçesinin dekara net getirisinin 1.641.080 TL, 7 yıllık bir şakayık bahçesinin dekara net getirisinin 1.976.474 TL, 10 yıllık şakayık bahçesinin dekara net getirisinin 2.323.078 TL olduğu tespit edilmiştir.”

- **Evaluation of the Profitability and Competitiveness of Strategic Products with the Policy Analysis Matrix: The Case of Tekirdağ, Türkiye** (2025, Sustainability; lisans: cc-by) — https://doi.org/10.3390/su17115112
  - “The findings reveal positive private profitability for wheat (354.86 USD/ha) and sunflower (240.82 USD/ha), with higher social profitability (431.78 USD/ha for wheat, 641.39 USD/ha for sunflower) indicating inherent efficiency.”

- **Calculation of wheat production costs in Lalapaşa district, Edirne province** (2023, Probe - Fishery Science & Aquaculture; lisans: cc-by-nc) — https://doi.org/10.18686/fsa.v5i1.1807
  - “According to the results obtained from the research, the average production costs of wheat yield groups were calculated as 1018.92 TL, 1441.42 TL, and 2276.42 TL, respectively.”

- **Çanakkale‘de Tarımsal Faaliyet Gösteren İşletmelerin Üretim Tercihlerinin Ürün Maliyetleriyle Değerlendirilmesi** (2019, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v7i11.1990-2000.2985
  - “Ürün maliyetlerine bakıldığında ise domates 0,52 TL/ kg, çeltik 1,56 TL/kg, tane mısır 1,16 TL/kg, silajlık mısır 0,14 TL/kg, buğday 0,69 TL/kg ve ayçiçeği 1,44 TL/kg bulunmuştur.”

- **The effect of changes in opportunity costs and prices of some agricultural products such as sugar beet, corn,wheat etc. used for bioethanol production on the co** (2017, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.289048
  - “Research findings showed that production cost per litre bioethanol produced from sugar beet molasses, corn, wheat and corn-wheat mixture were 2.50 TL, 2.84 TL, 2.95 and 2.84 TL, respectively.”

- **The ProducTion FuncTions oF WheaT ProducTion in Turkey** (2012, Bulgarian Portal for Open Science; lisans: cc-by-nc-sa) — https://openalex.org/W2187500977
  - “For the average research provinces, it has been proved that gross production value of the wheat varies between 533.83€ - 1192.45€ ha-1 and gross profit varies between 205.43€-826.95€ ha-1.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 34, sayısal bulgu çıkan **14**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Field scale evaluation of agronomic and malting quality traits in hybrid barley** (2026, BMC Plant Biology; lisans: cc-by-nc-nd) — https://doi.org/10.1186/s12870-026-08703-7
  - verim: “As average, they had improvements of 7.5 and 4.5% for grain yield and 3.2 and 0.8% for malt extract percentage.”
  - girdiler: “Seeds of ten F1 hybrids were produced by hand-pollination of malting barley cultivars Zeynelağa, Aydanhanım, Efes-3, Tokak 157/37 and Harrington.”

- **Genetic basis and multi-environment GGE-biplot evaluation of common bunt resistance in Turkish bread wheat landraces** (2026, Cereal Research Communications; lisans: cc-by) — https://doi.org/10.1007/s42976-026-00783-3
  - uygulanabilirlik: “Marker-assisted selection, particularly pyramiding Bt8 and Bt1 0, is recommended to accelerate the development of durable resistance.”

- **Kahramanmaraş Ekolojisinde İleri Kademe Buğday Genotiplerinin Verim ve Verim Unsurlarının Çok Değişkenli İstatistiksel Yöntemlerle (PCA) İncelenmesi** (2026, Euroasia Journal of Mathematics Engineering Natural and Medical Sciences; lisans: cc-by-nc) — https://doi.org/10.5281/zenodo.20666835
  - verim: “Çalışma sonucunda incelenen genotiplerin bitki boyu 83.00-107.66 cm, başak uzunluğu 8.12-12.66 cm, başakçık sayısı 16.20-22.40 adet, başakta tane sayısı 26.80-66.40 adet, başakta tane ağırlığı 1.07-2.78 g ve ortalama tane verimi 395.36-598.90 kg/da arasında değişim göstermiştir.”

- **Türkiye, İran ve Afganistan Kökenli Yerel Buğday Genotiplerinin Farklı Agroekolojik Koşullardaki Tane Verimleri ve Kışa Dayanıklılık Dercelerinin Belirlenmesi** (2026, DergiPark; lisans: belirtilmemiş) — https://openalex.org/W7168067748
  - verim: “It was determined that 40% of the Afghan landraces were in "Group 1" (High Yield / Broad Adaptation), exhibiting high phenotypic plasticity, while the Iranian materials showed more specific adaptation to the Erzurum location.”

- **Prevalence of Septoria Leaf Blotch (Zymoseptoria tritici (Desm.) Quaedvlieg & Crous) in Some Provinces of the Marmara Region of Türkiye and Evaluation of Commer** (2026, Akademik Ziraat Dergisi; lisans: belirtilmemiş) — https://doi.org/10.29278/azd.1875994
  - girdiler: “Resistance assays were performed under both controlled greenhouse conditions at the seedling stage in 2017 and artificially inoculated field conditions at the adult plant stage in 2018.”
  - girdiler: “In greenhouse assays, the positive controls and the vast majority of commercial cultivars (14 out of 18) were highly susceptible, with only a single genotype, 'Tahirova-2000', exhibiting a distinct resistant reaction at the seedling stage.”
  - girdiler: “The disparity between seedling and adult plant reactions, particularly in 'Tahirova-2000', suggests stage-specific resistance or pathogen adaptation.”

- **Agronomic Characteristics and Cold Tolerance of Some Wheat Genotypes Under Different Ecological Locations** (2026, Ekin Journal of Crop Breeding and Genetics; lisans: belirtilmemiş) — https://openalex.org/W7172367341
  - anlamlilik: “The results revealed significant (P< 0.01) genotypic differences for all parameters.”

- **The use of principal component analysis (PCA) in the selection of bread wheat (Triticum aestivum L.) genotypes under kahramanmaraş conditions** (2026, International Journal of Agriculture and Food Science; lisans: belirtilmemiş) — https://doi.org/10.33545/2664844x.2026.v8.i8e.1791
  - verim: “The First Principal Component (F1), explaining 46.97% of the variance, was defined as the "Spike Yield Components", whereas the Second Principal Component (F2), explaining 24.38%, was designated as the "Total Yield and Vegetative Growth" axis.”

- **Optimization of Vermicompost Rates based on the Nitrogen and Phosphorus Requirements of Bread Wheat (Triticum aestivum L.) in Northwestern Amhara, Ethiopia** (2026, Journal of Sustainable Technology in Agriculture; lisans: cc-by-nc-nd) — https://doi.org/10.65287/josta.202607.2e88
  - verim: “The highest biomass (6,859.6 kg ha-1) and grain yield (4,125.5 kg ha-1) were obtained with 9 t ha-1 VC plus 50% NP.”
  - uygulanabilirlik: “The experiment used a randomized complete block design with five VC rates (0, 3, 6, 9, and 12 t ha-1) and three NP levels (0, 50%, and 100% of the recommended rate).”

- **Multi-year and multi-environment performance and yield stability of advanced bread wheat lines in the Black Sea Region of Türkiye** (2026, Research Square; lisans: cc-by) — https://doi.org/10.21203/rs.3.rs-11245661/v1
  - anlamlilik: “Excluding the two unreplicated preliminary environments produced significant concordance between seven-site-year and five-replicated-site-year genotype rankings (Spearman ρ = 0.705, p < 0.001), with Line-4 remaining first.”

- **The Effect of Marker-Assisted Selection and Speed Breeding Unit Integration on Shortening the Transfer Time of The Lr24 Gene to Wheat** (2026, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.2034225
  - girdiler: “No significant difference was found between combinations in seed-setting success (P = 0.66).”
  - anlamlilik: “No significant difference was found between combinations in seed-setting success (P = 0.66).”

- **Altındane × Sunco ve Pandas × Sunco Yazlık Ekmeklik Buğday Melezlerinde Anter Kültürü Yanıtı ve Doubled Haploid Hat Geliştirme Potansiyeli** (2026, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.2025345
  - girdiler: “Kolşisin uygulanan haploid bitkilerden altısı fertilite kazanarak gelişimini tamamlamış ve toplam 56 tohum oluşturmuştur.”

- **Evaluation of Grain Yield and Some Quality Traits of Advanced Barley Lines Under Rainfed Conditions in Kahramanmaraş** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1912930
  - verim: “According to the research results, significant differences were observed between years in terms of grain yield, with an average grain yield of 5720 kg ha-1 in the 2022-23 crop year and 4280 kg ha-1 in the 2023-24 crop year.”
  - verim: “Among the genotypes, the highest grain yield was determined in the FNL-M7-6 (6020 kg ha-1), FNL-M7-2 (5860 kg ha-1), and FNL-M7-7 (5770 kg ha-1) genotypes, while the lowest yield was obtained in the Akhisar-98 (3480 kg ha-1) variety.”

- **Sulamalı Buğday Üretiminde Sulama Yönetimi Yoluyla Enerji Verimliliğinin İyileştirilmesi ve Çevresel Etkinin Azaltılması** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i1.194-203.7231
  - verim: “Çalışmadan elde edilen sonuçlara göre, en yüksek dane verimi (7918 kg ha- 1) ve enerji çıktısı (285857 MJ ha-1) TTS uygulamasında elde edilirken, en iyi enerji üretkenliği (0,935 kg MJ-1) ile enerji verimliliği oranı (12,46) ve en düşük çevre kirliliği (2272 kgCO2 eşd ha-1) KTS-3 rejimi altında ger…”

- **Evaluating the role of post-harvest glyphosate application in enhancing weed control in winter wheat** (2025, PeerJ; lisans: cc-by) — https://doi.org/10.7717/peerj.19177
  - girdiler: “The herbicide regime included post-harvest glyphosate potassium salt (PHG) applied at 2.646 kg ai ha-1 and No PHG.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **285** yayın; 2010 sonrası 270, açık erişim 218. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Fusarium culmorum ve Fusarium graminearum başak yanıklığı hastalıklarına karşı Türkiye’de tescil edilmiş bazı arpa (Hordeum vulgare L.) çeşi | Bitki Koruma Bülteni | belirtilmemiş | https://doi.org/10.16955/bitkorb.1619789 |
| 2026 | Drift and Carry-Over Effects of ALS/AHAS-Inhibiting Wheat Herbicides On Cumin (Cuminum cyminum L.) Under Field Conditions in Türkiye | Journal of Plant Diseases and Protection | belirtilmemiş | https://doi.org/10.1007/s10343-025-01281-y |
| 2026 | Speculative Bubbles in Regional Wheat Markets: Evidence from Türkiye | Tarım Bilimleri Dergisi | cc-by | https://doi.org/10.15832/ankutbd.1774473 |
| 2026 | Escalating Threat of Wheat Stripe Rust Under Climate Change: Pathogen Evolution, Resistance Durability, and Future Management | Plants | cc-by | https://doi.org/10.3390/plants15071073 |
| 2026 | Field scale evaluation of agronomic and malting quality traits in hybrid barley | BMC Plant Biology | cc-by-nc-nd | https://doi.org/10.1186/s12870-026-08703-7 |
| 2026 | Genetic basis and multi-environment GGE-biplot evaluation of common bunt resistance in Turkish bread wheat landraces | Cereal Research Communications | cc-by | https://doi.org/10.1007/s42976-026-00783-3 |
| 2026 | Conservation Tillage under Variable Rainfall: Effects on Wheat Yield and Quality | Research in Agricultural Sciences | cc-by-nc | https://doi.org/10.17097/agricultureatauni.1858322 |
| 2026 | Phenotypic and SSR-Based Dissection of Stem Rust Resistance In Bread and Durum Wheat Varieties | Research Square | cc-by | https://doi.org/10.21203/rs.3.rs-9608194/v1 |
| 2026 | Preliminary Trial Studies Using Chlorophyll Meter (SPAD) For Monitoring Stripe Rust Disease in Winter Wheat Under Greenhouse Conditions | Erciyes Üniversitesi Fen Bilimleri Enstitüsü Fen B | belirtilmemiş | https://doi.org/10.65520/erciyesfen.1898035 |
| 2026 | Kahramanmaraş Ekolojisinde İleri Kademe Buğday Genotiplerinin Verim ve Verim Unsurlarının Çok Değişkenli İstatistiksel Yöntemlerle (PCA) İnc | Euroasia Journal of Mathematics Engineering Natura | cc-by-nc | https://doi.org/10.5281/zenodo.20666835 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-0c2ce357fc4ccfa4`, P0, puan 80): **İlaç: kullanım miktarı kaynağı bulunamadı** — konu `ekonomi`, ürün `wheat`, kapsam Konya.

Arama: 25 kaynak × dil, 1 erişilemedi; 90 ham sonuç, 24 ilgili yayın, 13 yayında aday cümle, 7 yayında ölçülmüş etki; Türkiye adresli 0. Süre 63.7 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. The Effect of Plant Growth-Promoting Rhizobacteria on Soil Properties and the Physiological and Anatomical Characteristics of Wheat under Water-Deficit Stress Conditions (2023; Agriculture; CH; dil en) — https://doi.org/10.3390/agriculture13112042
   - *olculmus_etki:* Results showed that water stress significantly decreased physiological characters such as chlorophyll content (6.7 and 9.8%) and relative water content (13.7 and 11.2%) in both seasons, respectively.
   - *olculmus_etki:* Nevertheless, proline and malondialdehyde (MDA) were increased significantly (26.9, 12.3% and 90.2, 96.4%) in both seasons, respectively, as signals for water stress.
   - *olculmus_etki:* Moreover, the combination of integrated PGPR and 140 kg N ha<sup>−1</sup> significantly improved grain yield and its components as well as grain N uptake in comparison to control treatments.
2. Bridging industrial pretreatment and downstream bioconversion through low-enzyme high-solids ethanol production from unwashed wheat straw (2026; Industrial Crops and Products; NL; dil en) — https://doi.org/10.1016/j.indcrop.2026.124311
   - *olculmus_etki:* Combining sodium hydroxide neutralization, PVA-assisted enzyme protection, and fed-batch feeding improved hydrolysis yield by 18.4%.
   - *olculmus_etki:* The optimized unwashed fed-batch process produced 35.4 g/L ethanol at 25% solids and 2.7 FPU/g dry substrate, with improved ethanol productivity per unit enzyme and a hydrolysis-stage consumables cost of 2988.8 CNY per metric tonne of ethanol under the tested conditions, excluding costs outside the 
   - *nitel_etki:* Baseline hydrolysis showed that enzyme dosage was the main limitation under low-enzyme conditions, while increasing solids loading intensified mass-transfer resistance.
3. USO DE SENSORES ÓPTICOS PARA LA FERTILIZACIÓN DE TRIGO (Triticum aestivum L.) (2013; Terra Latinoamericana; MX, US; dil es) — https://www.redalyc.org/pdf/573/57328308002.pdf
   - *olculmus_etki:* No se detectó reducción en los rendimientos al comparar la práctica convencional de los productores y el uso de sensores (P = 0.2713), la fertilización media aplicada, de acuerdo con la tecnología del uso de sensores, fue inferior en 68 kg de N ha-1 en comparación con la aplicada por los productores
   - *olculmus_etki:* Estos ahorros representaron $1339 ha-1.
   - *oneri:* Se obtuvo una ecuación de predicción del rendimiento, que demostró ser útil en la recomendación de dosis óptimas de fertilizante nitrogenado.
4. Wheat yield sensitivity to compound hot-dry-windy events is increasing in China. (2026; Nature food; ülke bilgisi yok; dil en) — https://doi.org/10.1038/s43016-026-01452-8
   - *olculmus_etki:* High-temperature, low-humidity events increased by 0.7 hours per decade and were associated with the largest yield losses, reducing county-level yield by up to 7.6% at approximately 10 hours of exposure.
   - *olculmus_etki:* County-level yield sensitivity also became increasingly negative during 1981-2018, with estimated changes of -31.5 kg ha -  1  h -1  to -15.6 kg ha -1  h -1 , particularly during the middle and late reproductive stages.
5. Análisis econométrico de la rentabilidad de los inversionistas en la industria panificadora y de pastas colombiana, 2000-2013 (2016; Cuadernos de Administración; CO; dil en) — https://doi.org/10.25100/cdea.v32i55.4255
   - *olculmus_etki:* La rentabilidad del patrimonio (ROE) evidencia una reducción progresiva al pasar de 14,1% en 2000 a 4,4% en 2013; asimismo, el modelo de regresión lineal confirma este comportamiento, explicado en gran medida por los cambios en el margen bruto y la rentabilidad de sus activos.
   - *olculmus_etki:* De otro lado, un aumento en los precios de venta ajustados a la inflación y una reducción sustancial en el consumo per cápita de pan en los 13 últimos años, al pasar de 32 a 24 kilos-habitante-año, indican un pobre desempeño de los ingresos y el uso de sus activos fijos.
6. Dinâmica da produção de grãos no estado de Santa Catarina no período de 2014 a 2024 (2025; Agropecuária Catarinense; BR; dil en) — https://publicacoes.epagri.sc.gov.br/rac/article/view/2054
   - *olculmus_etki:* Como resultado, a área total cultivada com grãos em Santa Catarina aumentou 289 mil hectares no período avaliado, refletindo mudanças no uso do solo e na estratégia produtiva dos agricultores.
   - *nitel_etki:* O milho resultando no aumento da dependência de grãos de outros estados e países.
7. Agricultura en el Cono Sur ¿Qué se conoce, qué falta por conocer? (2018; Siembra; EC; dil en) — https://doi.org/10.29166/siembra.v2i1.1443
   - *olculmus_etki:* El aumento de la producción de granos de los últimos 20 años se ha basado principalmente en una fuerte expansión del área sembrada, en especial la de soya, a partir de la incorporación de nuevas áreas y del cambio de uso de la tierra con una drástica reducción de las áreas bajo pasturas y, en menor 
   - *oneri:* En este artículo se discuten aspectos relacionados al manejo de suelos y cultivos y de los sistemas de producción en cuatro países del Cono Sur en lo que se refiere a: 1) su compleja actualidad (que se conoce), y 2) conceptos y líneas de trabajo que podrían contribuir a una agricultura sostenible (¿
8. Abschätzung der Chancen aus der Förderung von Biokraftstoffen für die ländlichen Regionen in Nordrhein-Westfalen (2006; bonndoc (University of Bonn); ülke bilgisi yok; dil de) — http://hdl.handle.net/20.500.11811/1231
   - *oneri:* Damit eine Steigerung der Wertschöpfung im Ländlichen Raum in NRW durch die Biokraftstoffe/ Bioenergie realisiert werden kann, sollten die Landwirte zu Energiewirten werden.
   - *oneri:* Hier wäre der Aufbau eines Kompetenzzentrums mit regionalen Agenturen in den verschiedenen Agrarlandschaften (Regionalmanagement Nachwachsende Rohstoffe) als optimaler Förderansatz zu empfehlen.
   - *oneri:* Es zeigt sich, dass die nachhaltige Nutzung der Nachwachsenden Rohstoffe ein Querschnittsthema darstellt, und entsprechend sollte die weitere Forschung integrativ und entlang der Produktionskette ausgerichtet sein.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma)
