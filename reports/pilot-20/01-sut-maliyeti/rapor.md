# Pilot 01 — Süt maliyeti

**Soru:** Türkiye koşullarında hayvan sağlığı ve süt verimi korunarak süt üretim maliyeti nasıl azaltılabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `prototip-b-sut-ekonomisi-20261213T181549Z-b4786a16` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 24 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 170 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 12 yayın, 2020 sonrası 10 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 17, düzey {'B3': 8, 'B2': 8, 'B1': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 11 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 89 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 6.4 sn / 173.7 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye koşullarında hayvan sağlığı ve süt verimi korunarak süt üretim maliyeti nasıl azaltılabilir?

Görev: `prototip-b-sut-ekonomisi-20261213T181549Z-b4786a16` · iç analiz, yayın yok · 2026-12-13T18:15:49Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 3394 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2890 ms |  |
| 6 | Kaynak doğrulama | tamam | 0 ms |  |
| 7 | Bilimsel kanıt | tamam | 0 ms |  |
| 8 | Türkiye uyarlaması | tamam | 1 ms |  |
| 9 | Ekonomik hesap | tamam | 0 ms |  |
| 10 | Alternatif çözümler | tamam | 0 ms |  |
| 11 | Rapor ve grafik | bu belge | — |  |
| 12 | Belirsizlik ve saha ihtiyacı | tamam | 0 ms |  |
| 13 | Kalıcı hafıza adayları | tamam | 0 ms |  |

## Motorlar

| Motor | Durum | Süre | Eksik | Uyarı |
|---|---|---|---|---|
| iklim | tamam | 709 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 7 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 86 ms | 7 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1222 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 280 ms | 49 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 8 ms | 7 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 4 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 302 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 7 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
| thi | tamam | 256 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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

## Üretim, alan ve ağaç varlığı (TAGEM/TOB SPB; her kaydın en son yılı)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 170087 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 98993 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 12697 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 281777 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 243449 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 51971 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 3055 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 298475 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 193047 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 728238 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 16562 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 937847 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.04635e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 230933 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 9600 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.28689e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 144733 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 196380 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 29722 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 370835 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.0497e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 89672 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 11462 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.15084e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 56846 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 182004 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 46612 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 285463 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | — | 0.98 (2024) |
| Bursa | 1085.0 | 2015-2025 | — | 0.77 (2024) |
| Erzurum | 1000.0 | 2015-2025 | — | 0.53 (2024) |
| İzmir | 1358.0 | 2015-2025 | — | 0.76 (2024) |
| Konya | 1291.0 | 2015-2025 | — | 0.56 (2024) |
| Samsun | 998.0 | 2015-2025 | — | 0.66 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | — | 1.0091 (2024) |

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

## Maliyet, fiyat ve destek (TAGEM/TOB SPB; belgedeki yıl ve birimle, AgroEngine hesabına konmadı)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2023 / 1 Ocak - 31 Temmuz; Para_birimi: TL; Birim: TL/litre | 2023 | 8.5 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2023 / 1 Ağustos -; Para_birimi: TL; Birim: TL/litre | 2023 | 11.5 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2022 / 1 Ocak - 31 Mart; Para_birimi: TL; Birim: TL/litre | 2022 | 4.7 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2022 / 1 Nisan - 14 Mayıs; Para_birimi: TL; Birim: TL/litre | 2022 | 5.7 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2022 / 15 Mayıs - 14 Ekim; Para_birimi: TL; Birim: TL/litre | 2022 | 7.5 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2022 / 15 Ekim - 31 Aralık; Para_birimi: TL; Birim: TL/litre | 2022 | 8.5 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2021* / 1 Ocak - 30 Nisan; Para_birimi: TL; Birim: TL/litre | 2021 | 2.8 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2021* / 1 Temmuz – 30 Eylül; Para_birimi: TL; Birim: TL/litre | 2021 | 3.2 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2021* / 1 Ekim – 7 Aralık; Para_birimi: TL; Birim: TL/litre | 2021 | 3.2 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2021* / 8 Aralık - 31 Aralık; Para_birimi: TL; Birim: TL/litre | 2021 | 4.7 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2020* / 1 Ocak - 31 Aralık; Para_birimi: TL; Birim: TL/litre | 2020 | 2.3 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2019 / 1 Ocak-30 Nisan; Para_birimi: TL; Birim: TL/litre | 2019 | 1.7 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2019 / 1 Mayıs-14 Kasım; Para_birimi: TL; Birim: TL/litre | 2019 | 2 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2019 / 15 Kasım-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2019 | 2.3 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2018 / 1-31 Ocak; Para_birimi: TL; Birim: TL/litre | 2018 | 1.4 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2018 / 1 Şubat-31 Temmuz; Para_birimi: TL; Birim: TL/litre | 2018 | 1.53 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2018 / 1 Ağustos-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2018 | 1.7 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2017 / 1 Ocak-31 Temmuz; Para_birimi: TL; Birim: TL/litre | 2017 | 1.21 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2017 / 1 Ağustos-30 Eylül; Para_birimi: TL; Birim: TL/litre | 2017 | 1.3 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2017 / 1 Ekim-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2017 | 1.4 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2016 / 1 Ocak-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2016 | 1.15 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2015 / 1 Ocak -31 Aralık; Para_birimi: TL; Birim: TL/litre | 2015 | 1.15 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2014 / 1-31 Ocak; Para_birimi: TL; Birim: TL/litre | 2014 | 1 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2014 / 1 Şubat-30 Haziran; Para_birimi: TL; Birim: TL/litre | 2014 | 1.05 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2014 / 1 Temmuz-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2014 | 1.15 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2013 / 1 Ocak-30 Haziran; Para_birimi: TL; Birim: TL/litre | 2013 | 0.9 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2013 / 1 Temmuz-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2013 | 1 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2012 / 1 Ocak-31 Mart; Para_birimi: TL; Birim: TL/litre | 2012 | 0.8 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2012 / 1 Nisan-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2012 | 0.9 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2011 / 1 Ocak – 31 Mart; Para_birimi: TL; Birim: TL/litre | 2011 | 0.735 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2011 / 1 Nisan-31 Ağustos; Para_birimi: TL; Birim: TL/litre | 2011 | 0.64 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2011 / 1 Eylül-14 Ekim; Para_birimi: TL; Birim: TL/litre | 2011 | 0.74 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |
| Türkiye/dairy | Ürün: Çiğ süt; Kalite: %3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı); Pazar: Tavsiye fiyatı (USK), dönem: 2011 / 15 Ekim-31 Aralık; Para_birimi: TL; Birim: TL/litre | 2011 | 0.9 (Fiyat) | sut SPB, Tablo 27, PDF s.37 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| dairy | Raw milk from dairy cattle (exclude buffalo) | 2026-10 | 25.83 | 18.58–25.83 (2025-11–2026-10) | 17.77 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Eksik bilgiler (89)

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
- su / Samsun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Erzurum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / dairy / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / dairy / Konya: işlem görmüş borsa fiyatı yok
- pazar / dairy / Adana: işlem görmüş borsa fiyatı yok
- pazar / dairy / İzmir: işlem görmüş borsa fiyatı yok
- pazar / dairy / Bursa: işlem görmüş borsa fiyatı yok
- pazar / dairy / Samsun: işlem görmüş borsa fiyatı yok
- pazar / dairy / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / dairy / Şanlıurfa: işlem görmüş borsa fiyatı yok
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
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- il düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor): bu konu için uzman motor ya da veri yok
- veteriner ve hayvan sağlığı maliyeti: bu konu için uzman motor ya da veri yok
- il düzeyi çiğ süt fiyatı (TÜİK serisi Türkiye geneli): bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |

## Bilimsel kanıt

Eşleşen kayıt 17; düzey {'B3': 8, 'B2': 8, 'B1': 1}; bulgu metni okunmamış 17. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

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
- SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir).
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- silaj ağırlıklı rasyon: 6 kayıt; yapılmadı: okunmuş bulgu yok
- sıcak stresi azaltma: 2 kayıt; yapılmadı: okunmuş bulgu yok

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
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2) (resmi_istatistik, 2024-01–2026-10) — https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019 · sha256 9a06048d5795 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir
- Hayvancılık kayıtları (FAOSTAT, ulusal) (resmi_istatistik) — datasets/hayvancilik/kayitlar.jsonl · sha256 cd28c471aa40 · izlenebilir
- Yem besin başına maliyet (turetilmis) — datasets/hayvancilik/yem_besin_basina_maliyet.csv · sha256 eaa0453071eb · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **12** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Çukurova Koşullarında Süt Sığırcılığı İşletmesi İçin Çatı Tipi GES Uygulamasının Tekno-Ekonomik Değerlendirmesi** (2026, Çukurova Üniversitesi Ziraat Fakültesi dergisi/Çukurova tarım ve gıda bilimleri dergisi :/Çukurova tarım ve gıda bilimleri dergisi; lisans: belirtilmemiş) — https://doi.org/10.36846/cjafs.2026.223
  - “GES için öngörülen toplam maliyet KDV dahil toplam 827864.91 $ değerindedir.”

- **Ration Optimization and Sensitivity Analysis via Linear Programming in Dairy Farms: A Case Study of Niğde Province** (2026, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1928989
  - “The results indicated that the optimized rations provided an average daily cost saving of 61.39 TL per animal (14.98%).”

- **Entansif Koşullarda Üretim Yapan Bir Siyah Alaca Süt Sığırı İşletmesinde Süt Üretim Maliyeti ve Karlılık Durumu İçin Ekonomik Analiz** (2024, Akademik Ziraat Dergisi; lisans: belirtilmemiş) — https://doi.org/10.29278/azd.1433917
  - “Mevcut işletmede (Toplam gelir)⁄(Toplam gider) oranı ortalama 1.259 TL olarak belirlenmiş ve işletmenin yıllık karı ortalama %84.72 oranında artmıştır.”
  - “İşletmede ortalama 1 L sütün toplam maliyeti, yemleme maliyeti, satış fiyatı ve kar-zarar durumu sırasıyla 2.72 TL, 1.85 TL, 2.50 TL ve -0.22 TL olarak belirlenmiştir.”

- **Entansif Süt Sığırcılığında Buzağı Hastalıkları ve Ölümlerine Bağlı Ekonomik Kayıpların Belirlenmesi** (2023, Erciyes Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.32707/ercivet.1332151
  - “Çalışmada sütten kesime kadar sağlıklı, hastalanıp iyileşen ve ölen buzağıların ortalama büyütme maliyetleri sırasıyla 6295.3TL ($340.2), 6508.6TL ($351.8) ve 2547.3TL ($137.7) olarak hesaplanmıştır.”
  - “Buzağı hastalıklarının işletmeye toplam maliyeti 122650.8TL/yıl (6629.8 $/yıl) olurken, ölümlerin toplam ekonomik kaybı 1462618.8TL/yıl (79060.5 $/yıl) olmuştur.”

- **The Technical and Economic Assessment of a Solar Rooftop Grid-Connected Photovoltaic System for a Dairy Farm** (2023, Energies; lisans: cc-by) — https://doi.org/10.3390/en16207043
  - “The net present value (NPV) of the system was calculated as $36,463.39, and the levelized cost of electricity (LCOE) was calculated as 0.065 $/kWh.”

- **Determination of Buffalo Milk Production Cost: The Case of Iğdır Province** (2022, Hayvansal Üretim; lisans: cc-by-nc-nd) — https://doi.org/10.29185/hayuretim.1060043
  - “It was calculated that the selling price of per kilogram of buffalo milk is 1.67 ,thecostis0.59,thecostis0.59and the net profit is 1.08 $.”

- **Innovation Adoption and Its Effect on the Profitability of Dairy Farms in Sahiwal District, Punjab, Pakistan** (2022, ISPEC Journal of Agricultural Sciences; lisans: cc-by-nc) — https://doi.org/10.46291/ispecjasvol6iss2id307
  - “The mean value of quarterly profit across dairy farms was 30772.71 TL with NPV and BCR values of 222.44 and 1.68 respectively.”

- **Süt Sığırcılığı İşletmelerinde Yem Tüketimi ve Yem Dönüşüm Oranının Belirlenmesi: Hatay İli Örneği** (2022, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v10i7.1214-1223.5093
  - “The average cattle stock was 11.02 heads, the number of dairy cattle was 4.87 heads, the milk yield per dairy cattle was 5.619 lt/head, and the milk income was calculated as 2.811 US$/head.”
  - “Considering the average of the enterprises; for 100 US$ of feed consumption, the gross production value of dairy cattle was calculated as 236.02 US$, and the milk income was calculated as 195.72 US$.”

- **İnek Sütü Üretiminde Maliyet Analizi: İzmir’in Foça İlçesi Örneği** (2020, Hayvansal Üretim; lisans: cc-by-nc-nd) — https://doi.org/10.29185/hayuretim.697322
  - “Üretici eline geçen ortalama süt fiyatı 1.24 TL/kg olarak hesaplanmıştır.”
  - “Ortalama birim süt maliyeti 1.19 TL/kg olarak saptanmıştır.”

- **İzmir İlinde Süt Sığırcılığı İşletmelerinin Ekonomik Analizi** (2020, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v8i10.2236-2242.3730
  - “Brüt üretim değeri 67.211$ olarak hesaplanmıştır.”
  - “İşletme başına ortalama brüt kar 22.612$, net kar 7.007$ ve oransal kar %12 olarak tahmin edilmiştir.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **11**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Investigation of Metabolites and Mineral Content in Blood Serum of Dairy Cows of the Simmental Breed in Samsun Province During the Transition Period** (2026, Biological Trace Element Research; lisans: cc-by) — https://doi.org/10.1007/s12011-026-04984-z
  - girdiler: “Cows fed optimum energy diets had significantly higher prepartum serum glucose concentrations (P < 0.008).”
  - girdiler: “LDL levels were higher in cows on low-energy diets (P < 0.001), but without adverse hepatic effects.”
  - anlamlilik: “Farm size and altitude had no significant effect on serum glucose and NEFA levels; however, dietary energy levels had a significant impact (P = 0.004).”
  - anlamlilik: “Cows fed optimum energy diets had significantly higher prepartum serum glucose concentrations (P < 0.008).”

- **Pepsin extracted from the proventriculi of geese raised under different fattening techniques and its effect on microbiological quality and cheese production** (2026, Ciência e Agrotecnologia; lisans: cc-by) — https://doi.org/10.1590/1413-7054202650019025
  - anlamlilik: “During storage, a significant decrease was observed in other bacterial counts, while an increase was noted in the counts of psychrotrophic, lipolytic, and proteolytic microorganisms (P<0.05).”
  - anlamlilik: “Differences in microbiological counts between enzyme groups and storage days were statistically significant (P<0.05).”
  - anlamlilik: “Notably, the groups containing 100% goose pepsin exhibited superior microbiological quality parameters (P<0.05).”
  - anlamlilik: “In terms of chemical parameters, apparent pH decreased during storage, while percentage of lactic acid (% l.a.) and salt content increased (P<0.05).”

- **Factors affecting university student’s milk and dairy products consumption in the Mediterranean region of Türkiye** (2026, Ciência Rural; lisans: cc-by) — https://doi.org/10.1590/0103-8478cr20250300
  - girdiler: “Milk is an important source of many nutrients, including protein, calcium, phosphorus, and vitamins B2 and B12; and needs to be consumed at all ages.”

- **Essential oil in milk and calf starter feed for Simmental calves: Growth performance, hematological, and biochemical parameters** (2026, Journal of the Hellenic Veterinary Medical Society; lisans: cc-by-nc) — https://doi.org/10.12681/jhvms.41241
  - girdiler: “Growth performance, feed intake, and health parameters were monitored over 56 days.”

- **Effect of Feeding Anionic Ration during the Late Prepartum Period on Performance and Metabolic Profile in the Early Postpartum Period in Holstein and Simmental ** (2026, International Journal of Veterinary Science; lisans: belirtilmemiş) — https://doi.org/10.47278/journal.ijvs/2026.095
  - girdiler: “Post-calving, all cows transitioned to a standard early lactation diet until 28 days postpartum.DMI, milk yield, urine pH, and serum metabolic indices were measured.”
  - anlamlilik: “11.78kg/d,P<0.0001) but tended to increase postpartum DMI (25.78 vs.”
  - anlamlilik: “25.64kg/d;P = 0.0530).”
  - anlamlilik: “8.01; P<0.0001), with a more pronounced effect observed in Simmental cows.”

- **The Relationship Among the Hygiene Score, Bedding Type and the California Mastitis Test Score in Family-Type Dairy Farming** (2025, Harran Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.31196/huvfd.1578527
  - anlamlilik: “When the bedding materials in the barn were compared with the hygiene score (HS); a significant relationship was found between the bedding material of the legs (P=0,037) and belly (P=0,025), respectively.”

- **Şavak Akkaraman Koyunlarının Yem ve Süt İçeriklerinin Besin Madde Profilinin ve Ağır Metal Risklerinin Değerlendirilmesi** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i7.1776-1783.7561
  - girdiler: “Süt örneklerinde kuru madde (%17,63), ham kül (%1,03), ham protein (%5,69), ham yağ (%5,62), yağsız kuru madde (%12,01), asitlik (%0,34 L.A.) ve pH (6,62) değerlerinin ortalamaları belirlenirken, yem örneklerinde ise kuru madde (%92,08), ham kül (%7,63), ham protein (%7,56), ham yağ (%2,00), ham se…”
  - girdiler: “Yem örneklerinde ise Pb, Cd, Cu ve As düzeyleri sırasıyla 0,057, 0,021, 1,916 ve 0,040 ppm olarak belirlenmiş olup, Hg varlığı tespit edilmemiştir.”
  - girdiler: “Ayrıca yem Pb ile yem As arasında (r = 0,938) ve süt ham yağ ile NDF arasında (r = 0,927) güçlü pozitif korelasyonlar tespit edilmiştir.”
  - anlamlilik: “Korelasyon analizi sonuçlarına göre, kuru madde ile ham kül (r=0,684), kuru madde ile yağsız kuru madde (r=0,989) ve ham kül ile yağsız kuru madde (r=0,664) arasında pozitif ve istatistiksel olarak anlamlı ilişkiler tespit edilmiştir.”

- **Determination of antibiotic resistance profiles of Bacillus cereus from subclinical mastitis of cattle in İzmir province** (2025, Journal of Advances in VetBio Science and Techniques; lisans: belirtilmemiş) — https://doi.org/10.31797/vetbio.1620730
  - ekonomik: “In Türkiye, an estimated annual economic loss of 41.5 million TL is attributed to mastitis.”

- **Milk yield, quality, udder traits and lamb growth in Lalahan sheep, a new crossbred genotype** (2025, Journal of the Hellenic Veterinary Medical Society; lisans: cc-by-nc) — https://doi.org/10.12681/jhvms.39419
  - anlamlilik: “The daily milk yield for ewes with LN 1, 2 and 3 was 0.406±0.02, 0.560±0.05 and 0.446±0.02 kg, respectively (P<0.001).”
  - anlamlilik: “Similarly, the lactation milk yield for the same groups was 61.19±3.14, 83.49±7.47 and 65.39±3.73 kg, respectively (P<0.001).”
  - anlamlilik: “The udder characteristics showed significant differences (P<0.01, P<0.001) with LM.”
  - anlamlilik: “Milk's chemical composition, including fat, protein, lactose, and dry matter, changed significantly (P<0.05, P<0.01, P<0.001) due to LN and LM.”

- **Şavak Akkaraman Koyunlarının Yemlerinde ve Sütlerinde Aflatoksin Düzeylerinin Belirlenmesi: Halk Sağlığı Açısından Bir Değerlendirme** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i12.4034-4040.7856
  - girdiler: “2, 6 ve 7. işletmelerden alınan yem örneklerinde AFB1 seviyeleri sırasıyla 0,0008, 0,0009 ve 0,001 ppm olarak belirlenmiştir.”
  - girdiler: “Yem örneklerinde aflatoksin B2 (AFB2), aflatoksin G1 (AFG1) ve aflatoksin G2 (AFG2) tespit edilmemiştir.”

- **Association between metabolic parameters and embryo production in superovulated dairy cattle** (2024, Reproduction in Domestic Animals; lisans: cc-by-nc-nd) — https://doi.org/10.1111/rda.14629
  - girdiler: “Plasma insulin-like growth factor (IGF1), glucose (GLU), beta-hydroxybutyric acid (BHB), non-esterified fatty acid (NEFA), blood urea nitrogen (BUN) and total protein (TP) levels were determined by using an autoanalyzer.”
  - anlamlilik: “As a result, plasma IGF1, BHB and BUN had significant interactions with both groups and days (p < .05).”
  - anlamlilik: “Additionally, plasma TP-days interactions were significant (p < .05).”
  - anlamlilik: “Furthermore, there was a negative correlation between the number of embryos and plasma BHB levels (p < .05).”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **170** yayın; 2010 sonrası 162, açık erişim 132. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | The effect of dry-period heat stress on inflammatory, oxidative and metabolic alterations, and acquired immunity in dairy cows and offspring | The Veterinary Journal | belirtilmemiş | https://doi.org/10.1016/j.tvjl.2026.106550 |
| 2026 | Candidate genes related to growth and milk production in three Anatolian goats revealed by GWAS | Mammalian Genome | cc-by | https://doi.org/10.1007/s00335-026-10203-w |
| 2026 | Investigation of Metabolites and Mineral Content in Blood Serum of Dairy Cows of the Simmental Breed in Samsun Province During the Transitio | Biological Trace Element Research | cc-by | https://doi.org/10.1007/s12011-026-04984-z |
| 2026 | Stabilization of Milk and Dairy Products by Microfluidization | Springer eBooks | cc-by-nc-nd | https://doi.org/10.1007/978-3-032-12323-7_10 |
| 2026 | Investigation of Toxoplasma gondii seroprevalence and associated risk factors in dairy cattle in the Eastern Anatolia region of Türkiye | Veterinary Parasitology Regional Studies and Repor | belirtilmemiş | https://doi.org/10.1016/j.vprsr.2026.101453 |
| 2026 | Investigation of tick-borne encephalitis virus in raw ruminant milk in Turkiye using real-time PCR | Archives of Virology | belirtilmemiş | https://doi.org/10.1007/s00705-026-06585-6 |
| 2026 | Molecular Identification, Biofilm Formation Ability and Antimicrobial Resistance of Staphylococcus warneri Isolates Obtained from Mastitic C | Van veterinary journal | cc-by | https://doi.org/10.36483/vanvetj.1849676 |
| 2026 | Pepsin extracted from the proventriculi of geese raised under different fattening techniques and its effect on microbiological quality and c | Ciência e Agrotecnologia | cc-by | https://doi.org/10.1590/1413-7054202650019025 |
| 2026 | Factors affecting university student’s milk and dairy products consumption in the Mediterranean region of Türkiye | Ciência Rural | cc-by | https://doi.org/10.1590/0103-8478cr20250300 |
| 2026 | Essential oil in milk and calf starter feed for Simmental calves: Growth performance, hematological, and biochemical parameters | Journal of the Hellenic Veterinary Medical Society | cc-by-nc | https://doi.org/10.12681/jhvms.41241 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-0eb2013b6b8c5c56`, P0, puan 75): **Sulama: kullanım miktarı kaynağı bulunamadı** — konu `ekonomi`, ürün `dairy`, kapsam Adana.

Arama: 25 kaynak × dil, 1 erişilemedi; 75 ham sonuç, 27 ilgili yayın, 20 yayında aday cümle, 15 yayında ölçülmüş etki; Türkiye adresli 1. Süre 79.9 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. FOTOVOLTAİK VE BİYOGAZ ENERJİ SİSTEMLERİNİN ENERJİ VE ÇEVRESEL POTANSİYELLERİNİN İNCELENMESİ: SÜT SIĞIRI ÇİFTLİĞİ ÖRNEĞİ (2024; Uludağ University Journal of The Faculty of Engineering; TR; dil tr) — https://doi.org/10.17482/uumfd.1434976
   - *olculmus_etki:* Güneş enerji sistemi için RETScreen programı kullanılarak süt sığırı çiftliğinin toplamda 1.026.597 kWh/yıl’lık elektrik üreteceği ve sistemin toplamda 345 tCO2/yıl sera gazı emisyonu azaltılabileceği tespit edilmiştir.
2. Covering and Flaring Manure Storage Units as a Methane Mitigation Strategy for Small- to Midsize Dairy Operations in the United States. (2026; Environmental science & technology; ülke bilgisi yok; dil en) — https://doi.org/10.1021/acs.est.6c08139
   - *olculmus_etki:* While AD systems are more economically feasible for large operations, the dairy segment with fewer than 1,000 cows still produces approximately 34% of U.S.
   - *olculmus_etki:* We estimated technical CH4 mitigation potential under full cap-and-flare adoption using the IPCC Tier 2 model for 8,675 dairy farms across 38 US states.
   - *olculmus_etki:* Under 100% adoption, liquid storage CH4 mitigation potential (GWP100 = 27) ranged from 5.53 MMT CO2e yr-1 (central 90% interval: 3.70-6.63) to 10.36 (central 90% interval: 6.93-12.42) depending on the Arrhenius activation energy and reference temperature constants applied, representing 16-30% of the
3. Feeding lower-protein diets based on red clover and grass or alfalfa and corn silage does not affect milk production but improves nitrogen use efficiency in dairy cows (2023; Journal of Dairy Science; US; dil en) — https://doi.org/10.3168/jds.2022-22607
   - *olculmus_etki:* The NUE was 5.7 percentage units higher in cows fed L than H.
   - *olculmus_etki:* Feeding L also decreased milk and plasma urea concentrations by 4.4 mg/dL and 0.78 mmol/L, respectively.
   - *olculmus_etki:* In study 2, DM intake was 2 kg/d lower in cows receiving L50 than H50.
4. Perdas econômicas ocasionadas pelas enfermidades podais em vacas leiteiras confinadas em sistema free stall Economic losses caused by sequels of lameness in free-stall-housed dairy cows (2006; Arquivo Brasileiro de Medicina Veterinária e Zootecnia; BR; dil en) — https://doi.org/10.1590/s0102-09352006000600002
   - *olculmus_etki:* O custo com tratamento e redução na produção de leite foi de US$95.80/vaca, o que representou US$52.69 por vaca alojada/ano.
   - *olculmus_etki:* The total individual cost including treatment and reduction of milk production was US$95.80/cow or US$52.69 per housed cow/year.
5. EFEITO DO MANEJO SANITÁRIO SOBRE A PRODUTIVIDADE DE VACAS LEITEIRAS (2026; Aurum Editora eBooks; ülke bilgisi yok; dil pt) — https://doi.org/10.63330/livroautoral1032026-029
   - *olculmus_etki:* A higiene das instalações, o monitoramento sanitário e a desinfecção dos tetos reduziram a contaminação bacteriana, a mastite clínica e subclínica e a contagem de células somáticas, o que pode elevar a produção leiteira em 7% a 10%.
   - *olculmus_etki:* Na reprodução, as doenças infecciosas foram responsáveis por 37% a 50% das perdas gestacionais, e a vacinação contra BVD, BoHV-1 e leptospirose favoreceu o aumento das taxas de prenhez.
6. Evaluación del Residuo del Cultivo de Agaricus bisporus como Alimento de Vacas Lecheras en Lactancia Media (2014; Revista Facultad Nacional de Agronomía Medellín; CO; dil es) — https://doi.org/10.15446/rfnam.v67n2.44175
   - *olculmus_etki:* El tratamiento experimental redujo los nutrientes digeribles totales de la dieta total en 2%.
   - *olculmus_etki:* bisporus (Champiñosa) se obtenía una reducción en los costos de alimentación de $403 pesos colombianos/vaca/día.
7. Entansif Koşullarda Üretim Yapan Bir Siyah Alaca Süt Sığırı İşletmesinde Süt Üretim Maliyeti ve Karlılık Durumu İçin Ekonomik Analiz (2024; Akademik Ziraat Dergisi; ülke bilgisi yok; dil —) — https://doi.org/10.29278/azd.1433917
   - *olculmus_etki:* Mevcut işletmede (Toplam gelir)⁄(Toplam gider) oranı ortalama 1.259 TL olarak belirlenmiş ve işletmenin yıllık karı ortalama %84.72 oranında artmıştır.
   - *olculmus_etki:* Yem maliyetinin azaltılması ya da süt veriminin artırılması ile 1 L sütten elde edilen gelir artırılabilir.
8. Impacto da pandemia SARS-CoV-2 sobre o custo dos principais insumos de alimentação de vacas leiteiras (2023; Anais do Encontro Nacional de Engenharia de Produção; BR; dil pt) — https://doi.org/10.14488/enegep2023_tn_wg_405_1994_45421
   - *olculmus_etki:* A pandemia SARS-CoV-2, popularmente conhecida como COVID-19, causou um colapso no sistema de sade dos pases, mudando toda a estrutura de aquisio de produtos, alimentao e matria-prima, acarretando no aumento excessivo da inflao e dificultando a importao e exportao destes produtos.
   - *olculmus_etki:* Foi possvel identificar um aumento considervel na cadeia de todos os gros analisados, com a soja apresentando um aumento de 33,97%, o milho 42,24% e o sorgo granfero 52,38%, valores adequados composio da rao bovina.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=s%C3%BCt%20s%C4%B1%C4%9F%C4%B1r%C4%B1%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=s%C3%BCt%20s%C4%B1%C4%9F%C4%B1r%C4%B1%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=s%C3%BCt%20s%C4%B1%C4%9F%C4%B1r%C4%B1%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=s%C3%BCt%20s%C4%B1%C4%9F%C4%B1r%C4%B1%20%C3%BCretim%20maliyeti%20azaltma)
