# Pilot 20 — Türkiye 2035 yol haritası

**Soru:** Türkiye'de hangi tarımsal teknolojiler yerli olarak geliştirilebilir; araştırma açığı, sanayi altyapısı ve üretici talebi nerede örtüşüyor?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-turkiye-teknoloji-20261213T182220Z-86de8306` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 24 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 233 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 11, düzey {'B2': 4, 'B3': 7} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 16 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 197 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 8.2 sn / 186.3 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de hangi tarımsal teknolojiler yerli olarak geliştirilebilir; araştırma açığı, sanayi altyapısı ve üretici talebi nerede örtüşüyor?

Görev: `v7-turkiye-teknoloji-20261213T182220Z-86de8306` · iç analiz, yayın yok · 2026-12-13T18:22:20Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 4859 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 3224 ms |  |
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
| iklim | tamam | 726 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 7 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 85 ms | 10 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1212 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 584 ms | 147 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 9 ms | 20 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 10 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 318 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 3 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 263 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| İzmir | 38.5, 27.3 | 2015-2025 | 15.5 | 736.6 | 706.0 | 8.3 | 17.6 | 5/2016-2025 |
| Bursa | 40.1, 29.0 | 2015-2025 | 12.3 | 872.0 | 692.4 | 0.0 | 44.3 | 4/2016-2025 |
| Samsun | 41.2, 36.0 | 2015-2025 | 11.1 | 871.4 | 744.9 | 0.0 | 62.2 | 2/2016-2025 |
| Erzurum | 40.1, 41.5 | 2015-2025 | 4.6 | 752.1 | 524.4 | 0.0 | 181.5 | 4/2016-2025 |
| Şanlıurfa | 37.2, 39.1 | 2015-2025 | 19.0 | 364.9 | 461.1 | 95.6 | 12.9 | 5/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Erzurum**: tek hücre yağışı 752.1 mm, tarım alanı normali 524.4 mm (%+43); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| İzmir | 2015-2025 | 17.2 | 713.5 | 31.0 | 16.1 | 0.9836 |
| Bursa | 2015-2025 | 14.4 | 728.1 | 2.5 | 28.5 | 0.998 |
| Samsun | 2015-2025 | 12.5 | 725.4 | 0.1 | 46.0 | 0.9767 |
| Erzurum | 2015-2025 | 7.2 | 642.1 | 0.0 | 162.1 | 1.0 |
| Şanlıurfa | 2015-2025 | 18.7 | 444.2 | 89.4 | 23.5 | 1.0 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Konya | maize | 2025 | 1.900.999 | Mısır: 1185 Kg/Dekar |
| Konya | tomato | 2025 | 765.150 |  |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Adana | tomato | 2025 | 119.036 |  |
| İzmir | wheat | 2025 | 91.077 | Buğday. Durum Buğdayı Hariç: 375 Kg/Dekar |
| İzmir | maize | 2025 | 76.882 | Mısır: 814 Kg/Dekar |
| İzmir | tomato | 2025 | 1.105.525 |  |
| Bursa | wheat | 2025 | 216.363 | Buğday. Durum Buğdayı Hariç: 404 Kg/Dekar |
| Bursa | maize | 2025 | 165.827 | Mısır: 914 Kg/Dekar |
| Bursa | tomato | 2025 | 1.335.416 |  |
| Samsun | wheat | 2025 | 304.535 | Buğday. Durum Buğdayı Hariç: 327 Kg/Dekar |
| Samsun | maize | 2025 | 28.664 | Mısır: 375 Kg/Dekar |
| Samsun | tomato | 2025 | 43.538 |  |
| Erzurum | wheat | 2025 | 212.488 | Buğday. Durum Buğdayı Hariç: 223 Kg/Dekar |
| Erzurum | maize | 2025 | 302 | Mısır: 188 Kg/Dekar |
| Erzurum | tomato | 2025 | 7.968 |  |
| Şanlıurfa | wheat | 2025 | 519.328 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |
| Şanlıurfa | maize | 2025 | 1.108.056 | Mısır: 816 Kg/Dekar |
| Şanlıurfa | tomato | 2025 | 404.493 |  |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Konya / maize: ekim 01-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Konya / tomato: ekim 11-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Adana / tomato: ekim 01-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- İzmir / maize: ekim 01-04, son don en geç 17/03 → hic_bir_yil_sonrasinda_don_yok
- İzmir / tomato: ekim 01-04, son don en geç 17/03 → hic_bir_yil_sonrasinda_don_yok
- Bursa / maize: ekim 01-05, son don en geç 25/04 → hic_bir_yil_sonrasinda_don_yok
- Bursa / tomato: ekim 21-04, son don en geç 25/04 → bazi_yillarda_sonrasinda_don
- Samsun / maize: ekim 11-05, son don en geç 11/04 → hic_bir_yil_sonrasinda_don_yok
- Samsun / tomato: ekim 11-05, son don en geç 11/04 → hic_bir_yil_sonrasinda_don_yok
- Erzurum / maize: ekim 11-05, son don en geç 22/06 → bazi_yillarda_sonrasinda_don
- Erzurum / tomato: ekim 11-05, son don en geç 22/06 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / maize: ekim 01-04, son don en geç 05/04 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / tomato: ekim 21-04, son don en geç 05/04 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410; domates (sofralık): 568; mısır (dane): 628; mısır (silajlık): 358 | 0.98 (2024) |
| Bursa | 1085.0 | 2015-2025 | — | 0.77 (2024) |
| Erzurum | 1000.0 | 2015-2025 | buğday: 447; domates (sofralık): 524; mısır (dane): 509; mısır (silajlık): 470 | 0.53 (2024) |
| İzmir | 1358.0 | 2015-2025 | buğday: 407; domates (sofralık): 811; mısır (dane): 714; mısır (silajlık): 599 | 0.76 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518; domates (sofralık): 689; mısır (dane): 692; mısır (silajlık): 597 | 0.56 (2024) |
| Samsun | 998.0 | 2015-2025 | buğday: 383; domates (sofralık): 483; mısır (dane): 475; mısır (silajlık): 431 | 0.66 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | buğday: 363; domates (salçalık): 763; domates (sofralık): 981; mısır (dane): 919; mısır (silajlık): 769 | 1.0091 (2024) |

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
- Bursa: clay_0-5cm_mean 26.4728 %; phh2o_0-5cm_mean 6.6052 pH; sand_0-5cm_mean 37.0629 %; soc_0-5cm_mean 58.7476 g/kg; ocd_0-5cm_250m 43.18 kg/m3; ocs_0-30cm_250m 50.2467 t/ha; cfvo_0-5cm_250m 15.9228 vol%; wv0033_0-5cm_250m 30.3721 vol%; wv1500_0-5cm_250m 17.3162 vol%
- Erzurum: clay_0-5cm_mean 27.9807 %; phh2o_0-5cm_mean 6.8834 pH; sand_0-5cm_mean 34.0050 %; soc_0-5cm_mean 57.8647 g/kg; ocd_0-5cm_250m 42.9051 kg/m3; ocs_0-30cm_250m 61.0659 t/ha; cfvo_0-5cm_250m 18.5129 vol%; wv0033_0-5cm_250m 29.964 vol%; wv1500_0-5cm_250m 17.1419 vol%
- Konya: clay_0-5cm_mean 30.3750 %; phh2o_0-5cm_mean 7.3679 pH; sand_0-5cm_mean 28.9746 %; soc_0-5cm_mean 31.5282 g/kg; ocd_0-5cm_250m 33.0637 kg/m3; ocs_0-30cm_250m 42.7469 t/ha; cfvo_0-5cm_250m 13.5161 vol%; wv0033_0-5cm_250m 30.4316 vol%; wv1500_0-5cm_250m 19.3488 vol%
- Samsun: clay_0-5cm_mean 32.5975 %; phh2o_0-5cm_mean 6.7896 pH; sand_0-5cm_mean 27.9404 %; soc_0-5cm_mean 60.3251 g/kg; ocd_0-5cm_250m 47.2748 kg/m3; ocs_0-30cm_250m 56.3171 t/ha; cfvo_0-5cm_250m 12.3541 vol%; wv0033_0-5cm_250m 33.1571 vol%; wv1500_0-5cm_250m 17.8946 vol%
- İzmir: clay_0-5cm_mean 27.9408 %; phh2o_0-5cm_mean 6.6411 pH; sand_0-5cm_mean 33.8723 %; soc_0-5cm_mean 45.0181 g/kg; ocd_0-5cm_250m 41.542 kg/m3; ocs_0-30cm_250m 48.599 t/ha; cfvo_0-5cm_250m 15.9069 vol%; wv0033_0-5cm_250m 30.7705 vol%; wv1500_0-5cm_250m 18.8838 vol%
- Şanlıurfa: clay_0-5cm_mean 44.4922 %; phh2o_0-5cm_mean 7.2960 pH; sand_0-5cm_mean 15.6886 %; soc_0-5cm_mean 24.5869 g/kg; ocd_0-5cm_250m 29.2254 kg/m3; ocs_0-30cm_250m 38.4611 t/ha; cfvo_0-5cm_250m 13.7412 vol%; wv0033_0-5cm_250m 29.4867 vol%; wv1500_0-5cm_250m 23.7835 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

7 ilde yılın en yüksek aylık öğle THI'si: en düşük 69.5, medyan 77.5, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Şanlıurfa | 82.9 | 7 |
| İzmir | 79.7 | 7 |
| Konya | 77.5 | 7 |
| Bursa | 75.1 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 4 ayrı hücre (10 yüksek hücreli nokta elendi): en düşük 77.96, medyan 80.58, en yüksek 83.39.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| INCIRLIK | Adana | 80.9 | 83.39 | 8 |
| IZMIR/GUZELYALI | İzmir | 127.14 | 80.58 | 7 |
| İzmir | İzmir | 249.06 | 80.34 | 7 |
| SAMSUN | Samsun | 157.87 | 77.96 | 8 |

## Hayvancılık (TAGEM/TOB SPB; her kaydın en son yılı, tarihsel değerler güncel değildir)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Türkiye/maize | Ürün: Mısır (dane) [TOB Kanatlı SPB T23; TÜİK]; Üretim_birimi: bin ton | 2022 | 8500 (Üretim) | kanatli SPB, Tablo 23, PDF s.31 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| maize | Maize | 2026-10 | 14.45 | 11.06–14.45 (2025-11–2026-10) | 11.04 | TL/kg |
| tomato | Tomatoes | 2026-10 | 19.85 | 15.73–64.33 (2025-11–2026-10) | 17.36 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / maize: işlem görmüş fiyat 2; hal bülteninde yok; Mısır (1.Sınıf Serbest Piyasa Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09); Mısır (1.Sınıf TÜRİB Ort. Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Bursa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bursa / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Bursa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (197)

- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / İzmir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bursa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / maize / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / tomato / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Samsun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Erzurum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / wheat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Kira: fiyat başka bir ile ait
- ekonomi / maize / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- ekonomi / maize / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Kira: fiyat başka bir ile ait
- ekonomi / maize / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Kira: fiyat başka bir ile ait
- ekonomi / maize / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Kira: fiyat başka bir ile ait
- ekonomi / maize / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Kira: fiyat başka bir ile ait
- ekonomi / maize / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / maize / Konya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Konya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Adana: işlem görmüş borsa fiyatı yok
- pazar / wheat / İzmir: işlem görmüş borsa fiyatı yok
- pazar / maize / İzmir: işlem görmüş borsa fiyatı yok
- pazar / tomato / İzmir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bursa: işlem görmüş borsa fiyatı yok
- pazar / maize / Bursa: işlem görmüş borsa fiyatı yok
- pazar / tomato / Bursa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Samsun: işlem görmüş borsa fiyatı yok
- pazar / maize / Samsun: işlem görmüş borsa fiyatı yok
- pazar / tomato / Samsun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / maize / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / tomato / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / maize / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / tomato / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / İzmir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bursa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Samsun: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Erzurum: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Şanlıurfa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / tomato / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- yerli sanayi kapasitesi envanteri: bu konu için uzman motor ya da veri yok
- Türkiye patent ve proje sayıları: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13106.1–17123.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Konya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9002.84–11762.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **İzmir/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10108.84–13207.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bursa/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4147.5–5418.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Samsun/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2079.28–2716.6 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Erzurum/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9024.96–11791.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Konya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Konya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Konya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Konya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Konya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Konya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Adana | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| İzmir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İzmir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İzmir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İzmir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| İzmir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| İzmir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| İzmir | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| İzmir | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| İzmir | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Bursa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bursa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bursa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bursa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bursa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bursa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bursa | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Bursa | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Bursa | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Samsun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Samsun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Samsun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Samsun | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Samsun | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Samsun | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Samsun | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Samsun | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Samsun | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Erzurum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzurum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzurum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzurum | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Erzurum | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Erzurum | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Erzurum | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Erzurum | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Erzurum | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Şanlıurfa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şanlıurfa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şanlıurfa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şanlıurfa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Şanlıurfa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Şanlıurfa | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Şanlıurfa | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Şanlıurfa | tomato (Diğer ürünler) | 2027 | 442.0 | — |

## Bilimsel kanıt

Eşleşen kayıt 11; düzey {'B2': 4, 'B3': 7}; bulgu metni okunmamış 11. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz.
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- hassas tarım bileşenleri: 0 kayıt; yapılmadı: okunmuş bulgu yok
- sera otomasyonu: 0 kayıt; yapılmadı: okunmuş bulgu yok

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
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 36, sayısal bulgu çıkan **16**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye** (2026, Irrigation and Drainage; lisans: cc-by) — https://doi.org/10.1002/ird.70110
  - verim: “The yields varied substantially, ranging between 14.1–27.6 t/ha in 2014 and 6.1–40.4 t/ha in 2015.”
  - ekonomik: “RW1 achieved the highest crop water productivity (24.0 and 23.0 kg/m 3, respectively), while RW1 and RW2 provided the greatest economic returns.”
  - ekonomik: “For sustainable and profitable rainfed farming, a plastic‐covered ridge‐furrow system with 1.2‐ 1.7‐m ridges and 0.3 m furrows is recommended as the most suitable method for the region.”
  - uygulanabilirlik: “For sustainable and profitable rainfed farming, a plastic‐covered ridge‐furrow system with 1.2‐ 1.7‐m ridges and 0.3 m furrows is recommended as the most suitable method for the region.”

- **Effectiveness of adult beekeeping training program: A case study in Türkiye** (2026, Heliyon; lisans: cc-by) — https://doi.org/10.1016/j.heliyon.2026.e44640
  - anlamlilik: “The findings indicate that the average knowledge score of adult beekeepers prior to the training was approximately 68.87, which increased by 18.6% to around 87.45 following the training (p < 0.05).”

- **Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Lands: A Case Study of t** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805
  - ekonomik: “The irrigated area expanded from 688 to 967 ha, and the Cost Recovery Ratio (CRR) increased from 113% to 298%.”
  - ekonomik: “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”
  - girdiler: “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”

- **Artificial intelligence in soil salinity monitoring and management: Current practices and future directions** (2026, Agronomy Journal; lisans: belirtilmemiş) — https://doi.org/10.1002/agj2.70441
  - verim: “Furthermore, AI‐integrated irrigation systems can reduce water use by up to 30% while increasing crop yields.”

- **Effects of Microchip Technology and Different Sperm Preparation Methods on In vitro Fertilization and Blastocyst Rates in Bovine Embryo Production** (2026, Livestock Studies; lisans: cc-by-nc-sa) — https://doi.org/10.46897/livestockstudies.1916562
  - anlamlilik: “The results showed that cleavage rates at 24-48 hours for the Microchip, Brackett & Oliphant, Percoll Gradient, and Swim-Up methods were 57.7%, 35.5%, 23.4%, and 17.1%, respectively, with statistically significant differences among groups (p < 0.05).”
  - anlamlilik: “On day 7 of culture, blastocyst development rates were determined to be 41.02% for the Microchip method, 22.6% for BO washing, 14.3% for the Percoll Gradient, and 15.9% for the Swim-Up method, with statistically significant differences among the groups (p < 0.05).”

- **Land Consolidation Effects on Irrigation Water Use Efficiency, Management and Economic Performance in a Collective Irrigation Agency: A Case Study From Türkiye** (2026, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70160
  - ekonomik: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”
  - girdiler: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”

- **Factors influencing producers' decisions to increase medicinal and aromatic plant production areas: The case of Denizli province** (2026, Tarım Ekonomisi Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.24181/tarekoder.1863221
  - ekonomik: “In case of any decrease in input costs, producers aged 70 years and over are less likely to increase their production areas than producers aged 20-40 years, and producers with non-agricultural income are less likely to increase their production areas than those without.”
  - ekonomik: “Increase in medical and aromatic plants sales prices Producers aged 70 and over are less likely to increase their production areas than producers aged 20-40, and producers with non-agricultural income are less likely to increase their production areas than those without.”

- **Patates Üretiminde Sertifikalı Tohum Kullanımını Etkileyen Faktörler ve Politika Tercihlerinin Analizi** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1947964
  - girdiler: “Bulgulara göre, sertifikalı tohum kullanan üreticilerin %76.74’ünün her yıl, %11.63’ünün ise iki yılda bir sertifikalı tohum kullanmayı tercih ettiği belirlenmiştir.”
  - girdiler: “Sertifikalı tohum kullanmayan üreticilerin %37.88’inin bu tohumu kullanmayı hiç tercih etmediği, hem sertifikalı hem de sertifikasız tohum kullanan üreticilerin yaklaşık yarısının 2–3 yılda bir sertifikalı tohum kullanımını tercih ettiği görülmüştür.”

- **Important Post‐Harvest Characteristics of Some Kiwifruits Dried Using Innovative Technology** (2026, Food Science & Nutrition; lisans: cc-by) — https://doi.org/10.1002/fsn3.72128
  - ekonomik: “In addition, not only small fruits (under 80-90 g) but also normal-sized fruits can be sold at higher prices and provide more profit to their growers if they are dried in addition to fresh consumption.”

- **Long-Term Evaluation of Irrigation Water Use and Agricultural Water Productivity in a Municipality-Operated Open-Canal Scheme: Evidence from Kütahya, Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i11.3195-3207.9094
  - ekonomik: “Scheme-level water economic productivity ranged from 0.30 to 1.45 US$ m⁻³.”
  - girdiler: “Official institutional records for the 2012–2025 period were used to analyse irrigated crop pattern, irrigation water diverted from the source into the irrigation network, crop-based irrigation water productivity, and water economic productivity.”

- **Professional Roles of Agrochemical Dealers in Pest Management: Implications for IPM Adoption in Southeastern Anatolia, Türkiye** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1880978
  - girdiler: “While making pesticide recommendations, 85% of dealers prioritize registered products specific to pests, and 86% follow label dosages.”

- **Replication package for "Smart but not yet wise? A three-pillar regional assessment of farm digitalisation in Europe"** (2026, Zenodo (CERN European Organization for Nuclear Research); lisans: cc-by) — https://doi.org/10.5281/zenodo.24108054
  - ekonomik: “It also corrects how suppressed Eurostat cells are handled (treated as missing instead of zero) and how the regional economic accounts of Mazowieckie are used (Eurostat reports them under PL92, with zeros for PL91), which changes some results of version 1.0.0, and adds the script that draws the gra…”

- **Tipleri ve Teknolojik Düzeyleri Farklı Seraların Karşılaştırmalı Yatırım Analizi** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i5.1099-1108.7486
  - ekonomik: “Anket yoluyla elde edilen verilerde; net kar domates üretilen plastik sera işletmelerinde 9.814,15 TL/da, topraksız sera işletmelerinde 109.532,91 TL/da, biber üretilen plastik sera işletmelerinde 5.522,14 TL/da, hıyar üretilen cam sera işletmelerinde 10.460,53 TL/ da belirlenmiştir.”
  - ekonomik: “Benzer şekilde fayda masraf oranı topraksız domates seralarında 2,05 ve plastik domates seralarında 1,13 hesaplanmıştır.”

- **Amino Acid and Fatty Acid Profiles of Microalgae Cultivated in Aquaponics Remineralized Sludge Water** (2025, Aquaculture Studies; lisans: belirtilmemiş) — https://doi.org/10.4194/aquast2087
  - anlamlilik: “Among the 171 amino acid comparisons across different culture media, only five (aspartic acid, alanine, cysteine, phenylalanine, and isoleucine in Botryococcus braunii) exhibited statistically significant differences (P<0.05), suggesting that the overall amino acid composition remained relatively s…”

- **Evaluation of Irrigation Efficiency and Economic Performance: A Case Study of the Eskişehir Water User Association** (2025, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70008
  - ekonomik: “In terms of economic assessments, the return on investment ranged from 146% to 39%, the ratio of maintenance costs to revenue varied between 54% and 21%, and the water fee collection performance was recorded between 96% and 46%.”
  - ekonomik: “The annual total agricultural production value was calculated to be between 86,188 × 10 3 US$ and 46,187 × 10 3 US$.”
  - girdiler: “The findings indicate that the total volume of distributed irrigation water varied between 103 × 10 6 m 3 and 28 × 10 6 m 3 over the years.”
  - girdiler: “The amount of irrigation water per unit area ranged from 6207 to 1670 m 3 ha −1, whereas the annual water supply ratio fluctuated between 1.13 and 0.24.”

- **A Research on Satisfaction and Expectations of Sunflower Producers in Edirne Province Regarding Agricultural Extension and Advisory Services** (2025, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1649706
  - girdiler: “The findings reveal that only 35.8% of the producers benefit from professional agricultural advisory services, while the majority of them obtain free information from seed and pesticide dealers.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **233** yayın; 2010 sonrası 223, açık erişim 189. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Factors influencing the adoption of information and communication technologies by farmers: the case of Yozgat province in Türkiye | Quality & Quantity | cc-by | https://doi.org/10.1007/s11135-026-02960-2 |
| 2026 | The relationship of digitalization, industrialization, financial freedom and institutional quality with economic complexity: A panel data an | Central Bank Review | cc-by-nc-nd | https://doi.org/10.1016/j.cbrev.2026.100241 |
| 2026 | Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye | Irrigation and Drainage | cc-by | https://doi.org/10.1002/ird.70110 |
| 2026 | Advances in Ozone Oxidation Technology: Mechanisms, Applications, and Challenges in Postharvest Fruit Preservation | Comprehensive Reviews in Food Science and Food Saf | belirtilmemiş | https://doi.org/10.1111/1541-4337.70437 |
| 2026 | Effectiveness of adult beekeeping training program: A case study in Türkiye | Heliyon | cc-by | https://doi.org/10.1016/j.heliyon.2026.e44640 |
| 2026 | Türkiye’de orman mühendisliği bölümlerindeki hukuk dersleri: durum analizi, kapsam ve boşluklar | Ormancılık Araştırma Dergisi | cc-by-nd | https://doi.org/10.17568/ogmoad.1762134 |
| 2026 | Performance assessment of the Devegeçidi irrigation scheme based on irrigation performance indicators under climatic variability (2019–2024) | International Journal of Agriculture Environment a | cc-by | https://doi.org/10.31015/jaefs.2026.1.22 |
| 2026 | Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Land | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805 |
| 2026 | Field Calibration of Flow over Tilting Weirs in Canals | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10615 |
| 2026 | Artificial intelligence in soil salinity monitoring and management: Current practices and future directions | Agronomy Journal | belirtilmemiş | https://doi.org/10.1002/agj2.70441 |

## Yol haritası için kanıt envanteri (öteki 19 pilot)

Bu bölüm yol haritası önerisi değildir; 19 pilotun kanıt ve eksik durumunu sayar. Hedef, takvim ya da yatırım tutarı kaynaksız yazılmaz.

| # | Pilot | Durum | Özetten bulgulu yayın | Maliyet yayını (2020+) | Eksik |
|---|---|---|---|---|---|
| 1 | Süt maliyeti | tamamlandı | 11 | 12 (10) | 89 |
| 2 | Besi yem dönüşümü | tamamlandı | 18 | 7 (1) | 89 |
| 3 | Yerli soya alternatifleri | tamamlandı | 24 | 3 (3) | 153 |
| 4 | Küçükbaş mera ekonomisi | tamamlandı | 14 | 9 (8) | 148 |
| 5 | Buğday maliyeti | tamamlandı | 14 | 6 (3) | 27 |
| 6 | Çukurova mısır | tamamlandı | 11 | 11 (8) | 22 |
| 7 | Narenciye kârlılığı | tamamlandı | 10 | 2 (1) | 25 |
| 8 | Ayçiçeği | tamamlandı | 21 | 8 (6) | 47 |
| 9 | Akıllı sulama | tamamlandı | 16 | 14 (11) | 34 |
| 10 | 81 il kuraklık | tamamlandı | 9 | 0 (0) | 895 |
| 11 | Zirai don | tamamlandı | 7 | 0 (0) | 186 |
| 12 | Toprak organik madde | tamamlandı | 12 | 0 (0) | 1543 |
| 13 | AI hastalık teşhisi | tamamlandı | 7 | 0 (0) | 89 |
| 14 | Tarım robotları | tamamlandı | 3 | 2 (2) | 45 |
| 15 | Uydu/dron hassas tarım | tamamlandı | 9 | 3 (3) | 20 |
| 16 | Patent fırsatları | tamamlandı | 14 | 0 (0) | 153 |
| 17 | TAGEM araştırmaları | tamamlandı | 7 | 0 (0) | 339 |
| 18 | AB/Türkiye destekleri | tamamlandı | 7 | 1 (1) | 73 |
| 19 | Hasat sonrası kayıp | tamamlandı | 16 | 23 (18) | 86 |

Ortak eksik konuları:

| Konu | Eksik |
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

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-35f8c75a15ff0f7f`, P2, puan 30): **bu konu için uzman motor ya da veri yok** — konu `yerli sanayi kapasitesi envanteri`, ürün `—`, kapsam Türkiye.

Arama: 4 kaynak × dil, 0 erişilemedi; 10 ham sonuç, 9 ilgili yayın, 6 yayında aday cümle, 2 yayında ölçülmüş etki; Türkiye adresli 2. Süre 12.9 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Türkiye’de Kâğıt Sanayi (2024; Coğrafi Bilimler Dergisi; TR; dil tr) — https://doi.org/10.33688/aucbd.1503847
   - *oneri:* Bu bağlamda coğrafi bakış açısıyla değerlendirilen bazı öneriler sunulmuştur.
2. TARSUS’TA DOKUMA SANAYİNİN TARİHİ GELİŞİMİ VE ÇUKUROVA SANAYİ İŞLETMELERİ (2021; Türkiye Bilimler Akademisi Kültür Envanteri Dergisi; TR; dil tr) — https://doi.org/10.22520/tubaked.2021.23.009
   - *oneri:* Today, most of the buildings belonging to the weaving industry in Tarsus and should be evaluated within the concept of industrial heritage, are not taken under protection and some of them have been demolished and new structures have been built instead.
3. Bir Organize Sanayi Bölgesinde Sera Gazı Envanteri Hazırlanması ve Emisyon Azaltım Projelerinin Belirlenmesi (2024; Doğal Afetler ve Çevre Dergisi; ülke bilgisi yok; dil —) — https://doi.org/10.21324/dacd.1410541
   - *olculmus_etki:* Bu çalışmada Kütahya 30 Ağustos Organize Sanayi Bölgesinin sınırları içinde tüketilen doğalgaz, elektrik ve motorin nedeniyle oluşan sera gazı emisyonu hesaplanmış ve azaltım faaliyetlerine yönelik çalışmalar yapılmıştır.
   - *olculmus_etki:* Doğalgaz kaynaklı doğrudan emisyon 2019 yılında 105394,84 tCO2e olarak hesaplanmışken 2020’de bu emisyon azalmış, 2021’de tekrar 2019’u yakalamıştır.
   - *olculmus_etki:* İthal elektrik kaynaklı dolaylı emisyon ise 2019 yılında 64269,12 tCO2e olurken, 2020 ve 2021’de elektrik kaynaklı emisyon miktarı artmıştır.
4. İŞLETME YÖNETİMİNDE SANAYİ 4.0 KAVRAMI İLE FARKINDALIK OLUŞTURARAK ETKİN BİR ŞEKİLDE DEĞİŞİMİ SAĞLAMAK (2017; the Journal of Academic Social Sciences; ülke bilgisi yok; dil tr) — https://doi.org/10.16992/asos.12648
   - *olculmus_etki:* İşletme yönetiminde geleceğin vizyonu olan Sanayi 4.0; ürün geliştirimi, üretim süreci, üretim sonrası hizmet süreçlerinin iyileştirilmesi ve birbirleriyle iletişimi, makineler ile ürünler arasında bilgi alışverişi, otonom kontrol ve optimizasyon, modüler yapılı fabrikalardaki fiziksel işlemleri içe
5. İşletmelerde Özümseme Kapasitesi - İşletme Performansı İlişkisi (2022; —; ülke bilgisi yok; dil —) — https://doi.org/10.37609/akya.1417
   - *oneri:* Araştırma sonuçlarına dayanarak, işletmelerin özümseme kapasitelerini artırmak için öneriler sunulmaktadır.
   - *oneri:* Based on the research findings, recommendations are provided for increasing businesses' absorptive capacities.
6. TEKNOLOJİK ÇÖZÜMLERİN YERLİ VE MİLLİ SÖYLEMİ ÜZERİNDEN DEĞERLENDİRİLMESİ (2024; ESAM Ekonomik ve Sosyal Araştırmalar Dergisi; CH; dil tr) — https://doi.org/10.53662/esamdergisi.1296384
   - *oneri:* Bu çalışmada, “yerli ve millî” yaklaşımın riskleri ve avantajları detaylı olarak analiz edilmiş, bu analizler ışığında Türkiye'de uygulanabilecek etkili stratejiler ve politika önerileri sunulmuştur.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=yerli%20sanayi%20kapasitesi%20envanteri), [DergiPark](https://dergipark.org.tr/tr/search?q=yerli%20sanayi%20kapasitesi%20envanteri), [HAL](https://hal.science/search/index/?q=yerli%20sanayi%20kapasitesi%20envanteri), [AGRIS](https://agris.fao.org/search/en?query=yerli%20sanayi%20kapasitesi%20envanteri)
