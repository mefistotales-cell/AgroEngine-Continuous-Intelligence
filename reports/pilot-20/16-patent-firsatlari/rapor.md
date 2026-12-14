# Pilot 16 — Patent fırsatları

**Soru:** Dünya tarım patentleri ve Ar-Ge projelerinden Türkiye için hangi yeni araştırma konuları çıkarılabilir (patent hakkı ihlali önerisi olmadan)?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-patent-arge-konulari-20261213T182140Z-f589888a` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 25 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 179 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 8, düzey {'B2': 5, 'B3': 3} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 14 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 153 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 7.5 sn / 190.3 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Dünya tarım patentleri ve Ar-Ge projelerinden Türkiye için hangi yeni araştırma konuları çıkarılabilir (patent hakkı ihlali önerisi olmadan)?

Görev: `v7-patent-arge-konulari-20261213T182140Z-f589888a` · iç analiz, yayın yok · 2026-12-13T18:21:40Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 4150 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 3200 ms |  |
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
| iklim | tamam | 725 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 14 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 99 ms | 8 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1352 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 427 ms | 98 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 14 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 10 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 301 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 8 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
| thi | tamam | 258 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| İzmir | wheat | 2025 | 91.077 | Buğday. Durum Buğdayı Hariç: 375 Kg/Dekar |
| Bursa | wheat | 2025 | 216.363 | Buğday. Durum Buğdayı Hariç: 404 Kg/Dekar |
| Samsun | wheat | 2025 | 304.535 | Buğday. Durum Buğdayı Hariç: 327 Kg/Dekar |
| Erzurum | wheat | 2025 | 212.488 | Buğday. Durum Buğdayı Hariç: 223 Kg/Dekar |
| Şanlıurfa | wheat | 2025 | 519.328 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410 | 0.98 (2024) |
| Bursa | 1085.0 | 2015-2025 | — | 0.77 (2024) |
| Erzurum | 1000.0 | 2015-2025 | buğday: 447 | 0.53 (2024) |
| İzmir | 1358.0 | 2015-2025 | buğday: 407 | 0.76 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518 | 0.56 (2024) |
| Samsun | 998.0 | 2015-2025 | buğday: 383 | 0.66 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | buğday: 363 | 1.0091 (2024) |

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

## Hayvancılık (Türkiye düzeyi; her göstergenin en son kaydı)

*Tarihsel*: dönemi 2025 yılından eski. Tarihsel fiyat ve maliyetler güncel değer olarak kullanılmaz.

| Tür | Gösterge | Dönem | Güncellik | Değer | Birim | Kanıt |
|---|---|---|---|---|---|---|
| sigir | cig_sut_tavsiye_fiyati | 2026: 22 Ocak - 30 Nisan | güncel | 22.22 | TL/L | K2 |
| sigir | diger_gider_tl_gun | kasim2020-maliyet | tarihsel | 18.86 | TL/gün | K2 |
| sigir | fao_emisyon_co2eq | 2024 | tarihsel | 12415.812000 | kt | K4 |
| sigir | fao_emisyon_yogunluk | 2024 | tarihsel | 0.590100 | kg CO2eq/kg | K4 |
| sigir | fao_ihracat_deger | 2024 | tarihsel | 5824.000000 | 1000 USD | K3 |
| sigir | fao_ihracat_miktar | 2024 | tarihsel | 7149.480000 | t | K3 |
| sigir | fao_ithalat_deger | 2024 | tarihsel | 2.000000 | 1000 USD | K3 |
| sigir | fao_ithalat_miktar | 2024 | tarihsel | 2.000000 | t | K3 |
| sigir | fao_sagilan | 2024 | tarihsel | 6225000.000000 | An | K2 |
| sigir | fao_stok | 2024 | tarihsel | 16824208.000000 | An | K3 |
| sigir | fao_uretici_fiyat_endeksi | 2025 | güncel | 1626.620000 | Producer Price Index (2014-2016 = 100) | K2 |
| sigir | fao_uretici_fiyat_lcu | 2024 | tarihsel | 14707.400000 | LCU | K3 |
| sigir | fao_uretici_fiyat_usd | 2024 | tarihsel | 448.300000 | USD | K3 |
| sigir | fao_uretim | 2024 | tarihsel | 21040442.210000 | t | K4 |
| sigir | fao_verim | 2024 | tarihsel | 3380.000000 | kg/An | K2 |
| sigir | gelir_tl_gun | kasim2020-maliyet | tarihsel | 4.80 | TL/gün | K2 |
| sigir | litre_maliyeti | kasim2020-maliyet | tarihsel | 2.53 | TL/L | K2 |
| sigir | sut_verimi_lt_gun | kasim2020-maliyet | tarihsel | 20 | L/gün | K2 |
| sigir | sut_yem_paritesi | Şubat-Mart 2014 | tarihsel | 1.18 | kg/L | K2 |
| sigir | sut_yemi_fiyati | 2026-09 | güncel | 20.07 | TL/kg | K2 |
| sigir | yem_fiyati | 2026-09 | güncel | 4.38 | TL/kg | K2 |
| sigir | yem_gideri_tl_gun | ekimaralik2017maliyet | tarihsel | 17.866 | TL/gün | K2 |

## Yem: besin başına maliyet

| Senaryo | TL/kg KM | TL/MJ ME | TL/kg HP | Boş bırakılma nedeni |
|---|---|---|---|---|
| Mısır silajı, KM ortalaması | 16.16 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Mısır silajı, KM en düşük örnek | 21.18 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Mısır silajı, KM en yüksek örnek | 11.78 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Yonca kuru otu, kaynak 1 KM | 14.37 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Yonca kuru otu, kaynak 2 (KM, HP %KM, ME TSE 1991) | 14.18 | 1.51 | 75.62 |  |
| Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM | 22.91 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM | 22.84 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |
| Buğday samanı, Özkan ve ark. 2020 KM | 4.71 | kanit_gerekli | kanit_gerekli | enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok |

## Hayvancılık (TAGEM/TOB SPB; her kaydın en son yılı, tarihsel değerler güncel değildir)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 46895 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 37972 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 10037 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 94904 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 170087 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 98993 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 12697 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 281777 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 62809 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 19058 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 2531 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 84398 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 243449 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 51971 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 3055 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 298475 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 51978 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 250254 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 12662 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 314894 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 193047 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 728238 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 16562 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 937847 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 262047 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 83189 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 7262 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 352498 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.04635e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 230933 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 9600 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.28689e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 37898 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 71672 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 24403 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 133973 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 144733 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 196380 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 29722 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 370835 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/dairy | Tür: Süt ineği [TOB Süt SPB T2; FAO]; Birim: bin baş | 2022 | 7136 (Sayı) | sut SPB, Tablo 2, PDF s.14 |
| Türkiye/dairy | Tür: Sığır / Kültür [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 8296 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Sığır / Kültür melezi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 7325 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Sığır / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 1231 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Toplam Sığır [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 16852 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Manda [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 172 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Koyun / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 40729 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Koyun / Merinos [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 3959 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Toplam koyun [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 44688 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Keçi / Kıl [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11320 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Keçi / Tiftik [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 258 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Toplam keçi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11578 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/dairy | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/dairy | Tür: Toplam Sığır [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.6852e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Manda [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 171835 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Koyun [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 4.46879e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Keçi [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.15779e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Toplam hayvan sayısı [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 7.32895e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/dairy | Tür: Koyun / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 19837 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | Tür: Keçi / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 5471 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | Tür: Sığır / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 6581 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | Tür: Manda / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 79 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 3.249e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 2.74524e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 586508 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 6.58075e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ocak; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.36 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Şubat; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.48 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mart; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.66 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Nisan; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.88 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mayıs; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 6.46 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Haziran; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.41 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Temmuz; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.21 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ağustos; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.1 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Eylül; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.16 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ekim; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.35 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Kasım; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.09 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Aralık; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.74 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/dairy | Ürün: Süt (toplam) [TOB Süt SPB T6; FAO]; Üretim_birimi: bin ton | 2022 | 21563 (Üretim) | sut SPB, Tablo 6, PDF s.16 |
| Türkiye/dairy | Ürün: İnek sütü [TOB Süt SPB T7; FAO]; Üretim_birimi: bin ton | 2022 | 19912 (Üretim) | sut SPB, Tablo 7, PDF s.17 |
| Türkiye/dairy | … ve 51 kayıt daha (kayit.json) | | | |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 265882 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 31866 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 9528 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 307276 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.0497e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 89672 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 11462 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.15084e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 15489 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 68064 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 37440 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 120993 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 56846 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 182004 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 46612 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 285463 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| dairy | Raw milk from dairy cattle (exclude buffalo) | 2026-10 | 25.83 | 18.58–25.83 (2025-11–2026-10) | 17.77 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Bursa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (153)

- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Konya: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Adana: don–ekim karşılaştırması bu ürün için yok
- don / dairy / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / İzmir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bursa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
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
- ekonomi / dairy / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- ekonomi / dairy / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Kira: fiyat başka bir ile ait
- ekonomi / dairy / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Kira: fiyat başka bir ile ait
- ekonomi / dairy / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Kira: fiyat başka bir ile ait
- ekonomi / dairy / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Kira: fiyat başka bir ile ait
- ekonomi / dairy / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Kira: fiyat başka bir ile ait
- ekonomi / dairy / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / dairy / Konya: işlem görmüş borsa fiyatı yok
- pazar / dairy / Adana: işlem görmüş borsa fiyatı yok
- pazar / wheat / İzmir: işlem görmüş borsa fiyatı yok
- pazar / dairy / İzmir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bursa: işlem görmüş borsa fiyatı yok
- pazar / dairy / Bursa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Samsun: işlem görmüş borsa fiyatı yok
- pazar / dairy / Samsun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / dairy / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / dairy / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / İzmir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bursa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Samsun: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Erzurum: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Şanlıurfa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / Türkiye: Mısır silajı, KM ortalaması: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en düşük örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Mısır silajı, KM en yüksek örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Yonca kuru otu, kaynak 1 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Marmara fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Süt yemi, Çelik ve ark. 2003, Trakya fabrikaları KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / Türkiye: Buğday samanı, Özkan ve ark. 2020 KM: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- patent veri tabanı erişimi (API ve lisans doğrulaması bekliyor): bu konu için uzman motor ya da veri yok
- TÜRKPATENT tarım sınıfı sayıları: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Konya | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İzmir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İzmir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İzmir | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bursa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bursa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bursa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Samsun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Samsun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Samsun | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzurum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzurum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzurum | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şanlıurfa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şanlıurfa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şanlıurfa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |

## Bilimsel kanıt

Eşleşen kayıt 8; düzey {'B2': 5, 'B3': 3}; bulgu metni okunmamış 8. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.
- AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).
- AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.
- Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister.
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
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- patent ailesi analizi: 0 kayıt; yapılmadı: okunmuş bulgu yok
- AB proje sonuçları: 0 kayıt; yapılmadı: okunmuş bulgu yok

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
- Yem besin başına maliyet (turetilmis) — datasets/hayvancilik/yem_besin_basina_maliyet.csv · sha256 eaa0453071eb · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 36, sayısal bulgu çıkan **14**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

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

- **Land Consolidation Effects on Irrigation Water Use Efficiency, Management and Economic Performance in a Collective Irrigation Agency: A Case Study From Türkiye** (2026, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70160
  - ekonomik: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”
  - girdiler: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”

- **Factors influencing producers' decisions to increase medicinal and aromatic plant production areas: The case of Denizli province** (2026, Tarım Ekonomisi Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.24181/tarekoder.1863221
  - ekonomik: “In case of any decrease in input costs, producers aged 70 years and over are less likely to increase their production areas than producers aged 20-40 years, and producers with non-agricultural income are less likely to increase their production areas than those without.”
  - ekonomik: “Increase in medical and aromatic plants sales prices Producers aged 70 and over are less likely to increase their production areas than producers aged 20-40, and producers with non-agricultural income are less likely to increase their production areas than those without.”

- **Patates Üretiminde Sertifikalı Tohum Kullanımını Etkileyen Faktörler ve Politika Tercihlerinin Analizi** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1947964
  - girdiler: “Bulgulara göre, sertifikalı tohum kullanan üreticilerin %76.74’ünün her yıl, %11.63’ünün ise iki yılda bir sertifikalı tohum kullanmayı tercih ettiği belirlenmiştir.”
  - girdiler: “Sertifikalı tohum kullanmayan üreticilerin %37.88’inin bu tohumu kullanmayı hiç tercih etmediği, hem sertifikalı hem de sertifikasız tohum kullanan üreticilerin yaklaşık yarısının 2–3 yılda bir sertifikalı tohum kullanımını tercih ettiği görülmüştür.”

- **Long-Term Evaluation of Irrigation Water Use and Agricultural Water Productivity in a Municipality-Operated Open-Canal Scheme: Evidence from Kütahya, Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i11.3195-3207.9094
  - ekonomik: “Scheme-level water economic productivity ranged from 0.30 to 1.45 US$ m⁻³.”
  - girdiler: “Official institutional records for the 2012–2025 period were used to analyse irrigated crop pattern, irrigation water diverted from the source into the irrigation network, crop-based irrigation water productivity, and water economic productivity.”

- **Professional Roles of Agrochemical Dealers in Pest Management: Implications for IPM Adoption in Southeastern Anatolia, Türkiye** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1880978
  - girdiler: “While making pesticide recommendations, 85% of dealers prioritize registered products specific to pests, and 86% follow label dosages.”

- **Amino Acid and Fatty Acid Profiles of Microalgae Cultivated in Aquaponics Remineralized Sludge Water** (2025, Aquaculture Studies; lisans: belirtilmemiş) — https://doi.org/10.4194/aquast2087
  - anlamlilik: “Among the 171 amino acid comparisons across different culture media, only five (aspartic acid, alanine, cysteine, phenylalanine, and isoleucine in Botryococcus braunii) exhibited statistically significant differences (P<0.05), suggesting that the overall amino acid composition remained relatively s…”

- **Evaluation of Irrigation Efficiency and Economic Performance: A Case Study of the Eskişehir Water User Association** (2025, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70008
  - ekonomik: “In terms of economic assessments, the return on investment ranged from 146% to 39%, the ratio of maintenance costs to revenue varied between 54% and 21%, and the water fee collection performance was recorded between 96% and 46%.”
  - ekonomik: “The annual total agricultural production value was calculated to be between 86,188 × 10 3 US$ and 46,187 × 10 3 US$.”
  - girdiler: “The findings indicate that the total volume of distributed irrigation water varied between 103 × 10 6 m 3 and 28 × 10 6 m 3 over the years.”
  - girdiler: “The amount of irrigation water per unit area ranged from 6207 to 1670 m 3 ha −1, whereas the annual water supply ratio fluctuated between 1.13 and 0.24.”

- **A Research on Satisfaction and Expectations of Sunflower Producers in Edirne Province Regarding Agricultural Extension and Advisory Services** (2025, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1649706
  - girdiler: “The findings reveal that only 35.8% of the producers benefit from professional agricultural advisory services, while the majority of them obtain free information from seed and pesticide dealers.”

- **A Survey on Irrigation Practices of Olive Growing Farmers in Akhisar and Saruhanli Districts of Manisa Province** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i12.4242-4251.8414
  - verim: “It has been determined that irrigation conditions have a positive effect on vegetative and generative development (about 90%) of olive trees, fruit set and size increase, awareness of farmers about the importance of irrigation has been raised (around 85%), and irrigation practices have increased th…”
  - ekonomik: “It has been determined that irrigation conditions have a positive effect on vegetative and generative development (about 90%) of olive trees, fruit set and size increase, awareness of farmers about the importance of irrigation has been raised (around 85%), and irrigation practices have increased th…”

- **The Effect of Sodic Water Type on the Chemical Properties of Calcareous Soil in Semi-Arid Irrigated Land** (2024, Soil Systems; lisans: cc-by) — https://doi.org/10.3390/soilsystems8010010
  - girdiler: “Irrigation water with two high sodium adsorption ratios (SAR = 20 and 40) and electrical conductivity (EC < 3 dS m−1) was prepared using NaCl and NaHCO3 salts.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **179** yayın; 2010 sonrası 169, açık erişim 147. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Factors influencing the adoption of information and communication technologies by farmers: the case of Yozgat province in Türkiye | Quality & Quantity | cc-by | https://doi.org/10.1007/s11135-026-02960-2 |
| 2026 | The relationship of digitalization, industrialization, financial freedom and institutional quality with economic complexity: A panel data an | Central Bank Review | cc-by-nc-nd | https://doi.org/10.1016/j.cbrev.2026.100241 |
| 2026 | Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye | Irrigation and Drainage | cc-by | https://doi.org/10.1002/ird.70110 |
| 2026 | Effectiveness of adult beekeeping training program: A case study in Türkiye | Heliyon | cc-by | https://doi.org/10.1016/j.heliyon.2026.e44640 |
| 2026 | Türkiye’de orman mühendisliği bölümlerindeki hukuk dersleri: durum analizi, kapsam ve boşluklar | Ormancılık Araştırma Dergisi | cc-by-nd | https://doi.org/10.17568/ogmoad.1762134 |
| 2026 | Performance assessment of the Devegeçidi irrigation scheme based on irrigation performance indicators under climatic variability (2019–2024) | International Journal of Agriculture Environment a | cc-by | https://doi.org/10.31015/jaefs.2026.1.22 |
| 2026 | Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Land | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805 |
| 2026 | Field Calibration of Flow over Tilting Weirs in Canals | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10615 |
| 2026 | Artificial intelligence in soil salinity monitoring and management: Current practices and future directions | Agronomy Journal | belirtilmemiş | https://doi.org/10.1002/agj2.70441 |
| 2026 | Assessment of spatiotemporal trends in groundwater depth and salinity through GIS‐based geostatistical analysis: The case of Aksu Irrigation | River | cc-by | https://doi.org/10.1002/rvr2.70052 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-d76f52eab7aaf0ab`, P2, puan 50): **eşleşen pilot/proje tasarımı yok** — konu `teknoloji`, ürün `—`, kapsam Türkiye.

Arama: 25 kaynak × dil, 0 erişilemedi; 87 ham sonuç, 54 ilgili yayın, 23 yayında aday cümle, 10 yayında ölçülmüş etki; Türkiye adresli 4. Süre 46.0 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. TARIM 4.0 ÖLÇEĞİNDE BİR DİJİTAL TARIM UYGULAMASI: ÇİFTLİK İZLEME VE YÖNETİM SİSTEMİ (2023; Uluslararası Sürdürülebilir Mühendislik ve Teknoloji Dergisi; TR; dil tr) — https://dergipark.org.tr/tr/pub/usmtd/issue/80956/1354920
   - *olculmus_etki:* As the need for Agriculture 4.0 technologies becomes increasingly evident, investments in this field are rapidly increasing both globally and in our country.
   - *olculmus_etki:* Within livestock farming, Agriculture 4.0 technologies offer advantages such as increasing farm efficiency, maintaining animal health and welfare, optimizing production processes, and efficient resource utilization.
2. Görüntü işleme tabanlı hassas ilaçlama robotu (2014; Tarım Bilimleri Dergisi; TR; dil tr) — https://doi.org/10.1501/tarimbil_0000001299
   - *olculmus_etki:* When the nozzle height of precision spraying robot is 30 cm and the speed of it is 8.928 cm s, a value of 55.22% saving of drugs was achieved when compared to conventional pesticide applications in a pesticide application on an area of 1.6 m.
   - *nitel_etki:* It was found that increasing the speed of the spraying robot causes a decrease in the amount of spraying liquid applied on weeds.
3. Economic and environmental trade-offs of precision agriculture adoption among Small and Mid-Scale U.S. farmers (2026; Engineering Science &amp; Technology Journal; ülke bilgisi yok; dil —) — https://doi.org/10.51594/estj.v7i7.2331
   - *olculmus_etki:* This article presents a systematic literature review of 76 peer-reviewed studies published between 2015 and 2025 to examine the economic returns, environmental outcomes, and structural trade-offs of precision agriculture adoption among U.S.
   - *olculmus_etki:* Drawing on evidence from agricultural economics, environmental science, rural sociology, and agronomy, the review finds that precision agriculture delivers substantial environmental benefits, including reductions in nitrous oxide emissions of 15 to 30 percent, nitrogen runoff of 10 to 40 percent, an
   - *olculmus_etki:* However, the economic returns to individual technology investments are strongly scale-dependent, with full-system returns frequently negative or marginal for farms under 400 acres due to the fixed-cost structure of precision agriculture capital investments.
4. Spray deposition and coverage on nursery trees from precision applications of a laser-guided variable-rate spray system (2025; Smart Agricultural Technology; NL; dil en) — https://doi.org/10.1016/j.atech.2025.101589
   - *olculmus_etki:* VRM resulted 40.8–52.4 % of spray volume reduction relative to CRM while achieving comparable canopy deposition (0.92 ± 0.57 vs.
   - *olculmus_etki:* Ground deposition was notably lower with VRM (0.17 ± 0.10 µL cm⁻², 4 ± 3 % coverage) than CRM (0.38 ± 0.18 µL cm⁻², 9 ± 6 % coverage), indicating reduced spray loss.
   - *olculmus_etki:* Thus, the conventional sprayer retrofitted with the laser-guided VRM system could potentially reduce chemical usage by 50 %, reduce ground spray loss by 55 %, while maintaining comparable level of spray deposition and coverage inside canopies.
5. Precision Agriculture Techniques in the Rift Valley Irrigation System of Northern Kenya: Farmer Adoption and Economic Benefits (2012; Zenodo (CERN European Organization for Nuclear Research); KE; dil en) — https://doi.org/10.5281/zenodo.18943417
   - *olculmus_etki:* However, a notable proportion (35%) of respondents reported seeing economic benefits from adopting these technologies.
   - *oneri:* Findings suggest that while precision agriculture techniques show promise, significant barriers exist related to initial investment costs and perceived lack of technical knowledge among farmers.
   - *oneri:* Recommendations include the development and implementation of targeted training programmes to address knowledge gaps among farmers.
6. The Farm-Level Economic and Environmental Benefits of Precision Agriculture Technology Adoption: A Meta-Analysis of Global Evidence (2025; Sustainability; CN; dil en) — https://doi.org/10.3390/su172411223
   - *olculmus_etki:* The results indicate that: (1) Overall, the adoption of precision agriculture technologies generates significant economic benefits, increasing the average return on investment by 22.3% and net profit by 18.5%; (2) Environmentally, technology adoption significantly improves nitrogen use efficiency (a
   - *nitel_etki:* However, empirical research on their farm-level economic benefits and environmental gains has yielded inconclusive and hotly debated results.
7. Who Benefits from Agricultural Digitalisation? Evidence on Farm Size and Technology Adoption Across Europe (2026; —; ülke bilgisi yok; dil —) — https://doi.org/10.21203/rs.3.rs-11482372/v1
   - *olculmus_etki:* The analysis employs 2023 Eurostat data, and covers 814 economic-size units in 164 regions across 20 Member States for the farm economic size analysis.
   - *oneri:* These results imply that in the presence of favourable digital environments, equitable adoption is unlikely.Recommended policies would be to integrate connectivity and financial subsidies, advisory services, ICT skills training and equipment, while assessing their impact using distribution-based ind
8. Tecnologías Innovadoras en la Agricultura de Precisión (2025; Ciencia Latina Revista Científica Multidisciplinar; MX; dil es) — https://doi.org/10.37811/cl_rcm.v9i2.17319
   - *olculmus_etki:* Estas herramientas han demostrado aumentar los rendimientos agrícolas en un 20% y reducir costos operativos entre un 15% y 30%, además de contribuir a la sostenibilidad ambiental mediante la disminución de insumos químicos en un 25%.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=hassas%20tar%C4%B1m%20benimsenmesi%20fayda), [DergiPark](https://dergipark.org.tr/tr/search?q=hassas%20tar%C4%B1m%20benimsenmesi%20fayda), [HAL](https://hal.science/search/index/?q=hassas%20tar%C4%B1m%20benimsenmesi%20fayda), [AGRIS](https://agris.fao.org/search/en?query=hassas%20tar%C4%B1m%20benimsenmesi%20fayda)
