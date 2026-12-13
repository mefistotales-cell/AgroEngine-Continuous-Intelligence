# Pilot 02 — Besi yem dönüşümü

**Soru:** Türkiye'de besi sığırcılığında kilogram canlı ağırlık artışı maliyeti, yem dönüşümü ve et-yem paritesi işletme kârlılığını nasıl belirliyor?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-besi-ekonomisi-20261213T181556Z-264d3f3f` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 24 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 30 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 7 yayın, 2020 sonrası 1 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 6, düzey {'B3': 3, 'B2': 3} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 18 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 89 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 6.8 sn / 182.6 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de besi sığırcılığında kilogram canlı ağırlık artışı maliyeti, yem dönüşümü ve et-yem paritesi işletme kârlılığını nasıl belirliyor?

Görev: `v7-besi-ekonomisi-20261213T181556Z-264d3f3f` · iç analiz, yayın yok · 2026-12-13T18:15:56Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 3715 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2909 ms |  |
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
| iklim | tamam | 729 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 7 |  |
| toprak | tamam | 14 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 85 ms | 7 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1198 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 273 ms | 49 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 9 ms | 8 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 10 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 312 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 7 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
| thi | tamam | 274 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 170087 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 98993 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 12697 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 281777 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 243449 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 51971 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 3055 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 298475 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 193047 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 728238 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 16562 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 937847 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.04635e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 230933 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 9600 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.28689e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 144733 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 196380 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 29722 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 370835 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.0497e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 89672 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 11462 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.15084e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 56846 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 182004 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 46612 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 285463 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |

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
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 46895 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 37972 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 10037 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 94904 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 170087 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 98993 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 12697 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 281777 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 62809 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 19058 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 2531 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 84398 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 243449 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 51971 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 3055 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 298475 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 51978 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 250254 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 12662 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 314894 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 193047 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 728238 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 16562 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 937847 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 262047 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 83189 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 7262 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 352498 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.04635e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 230933 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 9600 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.28689e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 37898 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 71672 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 24403 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 133973 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 144733 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 196380 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 29722 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 370835 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | Tür: Sığır (sağılan); Birim: kg/baş; Dönem: yıllık | 2019 | 3158 (Süt_miktarı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/cattle | Tür: Sığır / Kültür [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 8296 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Sığır / Kültür melezi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 7325 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Sığır / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 1231 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Toplam Sığır [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 16852 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/cattle | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/cattle | Tür: Toplam Sığır [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.6852e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/cattle | Tür: Sığır / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 6581 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 3.249e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 2.74524e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 586508 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 6.58075e+06 (Sayı) | sut SPB, Docling tablo 83, PDF s.98 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ocak; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.36 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Şubat; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 4.48 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mart; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.66 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Nisan; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 5.88 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Mayıs; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 6.46 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Haziran; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.41 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Temmuz; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.21 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ağustos; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.1 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Eylül; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.16 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Ekim; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 7.35 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Kasım; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.09 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Tür: Sığır (süt); Üretim_sistemi: 1 litre çiğ süt maliyeti (USK hesaplaması), ay: Aralık; Para_birimi: TL (1 litre çiğ süt başına) | 2022 | 8.74 (Toplam_maliyet) | sut SPB, Tablo 24, PDF s.34 |
| Türkiye/cattle | Ürün: Sığır sütü [TOB Süt SPB Ek T12]; Üretim_birimi: bin ton | 2022 | 19912 (Üretim) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.25445e+07 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 7.47384e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 764031 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Türkiye/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 2.07824e+07 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 265882 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 31866 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 9528 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 307276 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.0497e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 89672 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 11462 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.15084e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Saf Kültür) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 15489 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Kültür Melezi) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 68064 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Süt Sığırları (Yerli) [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 37440 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Tür: Sağılan inek: Toplam Sığır [TOB Süt SPB Ek T13]; Birim: baş | 2019 | 120993 (Sayı) | sut SPB, Docling tablo 83, PDF s.97 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 56846 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 182004 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 46612 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 285463 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |

## Eksik bilgiler (89)

- don / cattle / Konya: don–ekim karşılaştırması bu ürün için yok
- don / cattle / Adana: don–ekim karşılaştırması bu ürün için yok
- don / cattle / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / cattle / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / cattle / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / cattle / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / cattle / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / İzmir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bursa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Samsun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Erzurum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / cattle / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / cattle / Konya: işlem görmüş borsa fiyatı yok
- pazar / cattle / Adana: işlem görmüş borsa fiyatı yok
- pazar / cattle / İzmir: işlem görmüş borsa fiyatı yok
- pazar / cattle / Bursa: işlem görmüş borsa fiyatı yok
- pazar / cattle / Samsun: işlem görmüş borsa fiyatı yok
- pazar / cattle / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / cattle / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / cattle: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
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
- besi işletmesi gider kalemleri (veteriner, işçilik, amortisman) kaynaklı kayıt: bu konu için uzman motor ya da veri yok
- besi süresi ve başlangıç ağırlığına göre işletme örnekleri: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |

## Bilimsel kanıt

Eşleşen kayıt 6; düzey {'B3': 3, 'B2': 3}; bulgu metni okunmamış 6. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- hassas yemleme: 0 kayıt; yapılmadı: okunmuş bulgu yok
- sıcak stresi azaltma: 3 kayıt; yapılmadı: okunmuş bulgu yok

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

Konuya uyan **7** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Kırmızı Et Arzını Etkileyen Faktörlerin Belirlenmesinde Üretici Kararlarının Değerlendirilmesi: TR83 Bölgesi Örneği** (2023, Gaziosmanpaşa Bilimsel Araştırma Dergisi; lisans: belirtilmemiş) — https://openalex.org/W4382342855
  - “İncelenen besi sığırcılığı işletmelerinde besi sığırı başına brüt marj 9 819.78 TL olarak belirlenmiştir.”

- **Economic Analysis of Beef Cattle Operations of Amasya Province in Turkey** (2019, journal of new results in science; lisans: cc-by-nc) — https://openalex.org/W3098373326
  - “Again, as the average of operations, total production cost was calculated as 1 655.34 TL for local races, 1 747.71 TL for hybrid races and 1 630.92 TL for culture races.”

- **Effect of yearling steer sequence grazing of perennial and annual forages in an integrated crop and livestock system on grazing performance, delayed feedlot ent** (2018, Journal of Animal Science; lisans: belirtilmemiş) — https://doi.org/10.1093/jas/sky150
  - “Ten-year (2003 to 2012) hedging and net return sensitivity analysis revealed that the FLT treatment underperformed 7 of 10 yr and futures hedging protection against catastrophic losses were profitable 40, 30, and 20% of the time period for ANN, PST, and FLT, respectively.”

- **Limuzin ırkı sığırlarda besi başlangıcındaki canlı ağırlığın ekonomik açıdan besi performansına etkisi** (2018, Eurasian journal of veterinary sciences; lisans: belirtilmemiş) — https://doi.org/10.15312/eurasianjvetsci.2018.204
  - “Grup'ta bulunmakla birlikte gruplar genelinde hayvan başına ortalama canlı ağırlık maliyeti 12,27 TL/ kg (3,40 US$/kg) ve canlı ağırlık artış maliyeti 8,58 TL/kg (2,38 US$/kg) olarak hesaplanmıştır.”

- **Siyah–Alaca, Esmer ve Simmental Tosunların Besi Performansı, Karkas ve Et Kalite Özellikleri** (2017, Adnan Menderes Üniversitesi Ziraat Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.25308/aduziraat.296928
  - “The values of HF and BS bulls in the first group were determined 549.20±16.87 and 512.62±16.86 kg for final weight (FW), 1.34±0.05 and 1.35±0.06 kg for average daily gain (ADG), 52.51±0.59 and 54.40±0.66% for dressing percentage (DP), 279.44±3.28 and 289.40±3.69 kg for hot carcass weight (HCW), 66.8”

- **Kırşehir İli Merkez İlçede Sığır Besiciliği Yapan İşletmelerin Ekonomik Analizi** (2017, Harran Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.31196/huvfd.325720
  - “Canlı ağırlık artış maliyeti küçük, orta ve büyük ölçekli işletmelerde sırasıyla 9.7 TL, 8.8 TL ve 7.8 TL olarak hesaplanmış ve aradaki fark önemli bulunmuştur (P<0.001).”
  - “Sonuç olarak, büyük ve orta ölçekli işletmeler sırasıyla 606 TL/baş ve 132 TL/baş kâr elde ederken, küçük ölçekli işletmeler 492 TL/baş zarar etmişlerdir.”

- **Tokat İli Turhal İlçesinde Sığır Besiciliğinde Üretim Maliyeti ve Canlı Ağırlık Artışına Etki Eden Faktörler** (2015, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.1501/tarimbil_0000001331
  - “1 baş hayvanın besi sonu maliyeti; yerli ırklarda 1779.72 TL, melez ırklarda 1877.06 TL ve kültür ırklarında 2384.59 TL’dir.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 30 yayın seçildi; özeti olan 26, sayısal bulgu çıkan **18**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Pepsin extracted from the proventriculi of geese raised under different fattening techniques and its effect on microbiological quality and cheese production** (2026, Ciência e Agrotecnologia; lisans: cc-by) — https://doi.org/10.1590/1413-7054202650019025
  - anlamlilik: “During storage, a significant decrease was observed in other bacterial counts, while an increase was noted in the counts of psychrotrophic, lipolytic, and proteolytic microorganisms (P<0.05).”
  - anlamlilik: “Differences in microbiological counts between enzyme groups and storage days were statistically significant (P<0.05).”
  - anlamlilik: “Notably, the groups containing 100% goose pepsin exhibited superior microbiological quality parameters (P<0.05).”
  - anlamlilik: “In terms of chemical parameters, apparent pH decreased during storage, while percentage of lactic acid (% l.a.) and salt content increased (P<0.05).”

- **Protective Effect of Eucalyptus radiata Essential Oil-Based Nanoemulsion Against Pathogenic Bacteria and Spoilage Microorganisms on Fresh Beef Chunks** (2026, Foods; lisans: cc-by) — https://doi.org/10.3390/foods15132264
  - anlamlilik: “Similarly, in in situ examinations, when the meat samples were spiked with S. aureus (0.1 × 108 CFU/mL), the EON-treated meat samples had significantly (p ≤ 0.05) lower microbial counts than the untreated meat samples throughout the storage period; the difference between the treatments ranged betwe…”

- **Effects of Saffron (Crocus sativus L.) Addition on Physicochemical, Microbiological, and Mineral Characteristics of Vacuum-Packaged Beef Meatballs During Refrig** (2026, Journal of Agricultural Production; lisans: cc-by) — https://doi.org/10.56430/japro.1994674
  - verim: “Meatball samples were prepared in four different formulations: control (0%), 0.25%, 0.50%, and 1% saffron addition, vacuum-packaged, and stored at 4°C for 28 days. pH, moisture, color parameters (L*, a*, and b*), thiobarbituric acid reactive substances (TBARS), and microbiological analyses were per…”
  - anlamlilik: “Saffron level significantly affected pH, moisture, color parameters, TBARS, mineral content, Enterobacteriaceae, and yeast and mold counts (P<0.01), but had no significant effect on total aerobic mesophilic bacteria counts (P>0.05).”
  - anlamlilik: “Storage time significantly affected all physicochemical and microbiological parameters evaluated during storage (P<0.01).”

- **Effects of using pomegranate peel, beet leaf, and broccoli flower extracts on oxidative stability and physicochemical properties of cooked ground beef during re** (2024, Food Science & Nutrition; lisans: cc-by) — https://doi.org/10.1002/fsn3.4419
  - anlamlilik: “Results revealed that CL increased (p < .05) with 0.5 and 1% PE or 1% BF extracts, whereas no CL change was observed in other extract applications.”
  - anlamlilik: “Although using 0.5% and 1% of ethanolic or methanolic PP extracts caused lower pH than control (p < .05), no pH difference was found among other treatments.”
  - anlamlilik: “L* values were not affected by extract applications, whereas a* decreased and increased with PP and BL extract addition, respectively (p < .05).”
  - anlamlilik: “Meantime, a* values decreased and b* values increased by elevation in extract ratio (p < .05).”

- **Optimal Beef Cow Culling Strategies in the U.S.: A Dynamic Linear Programing Framework** (2024, Journal of Agricultural and Applied Economics; lisans: cc-by) — https://doi.org/10.1017/aae.2024.20
  - uygulanabilirlik: “The results suggest that producers should cull all cows that are older than age 10 and cows that fail to calve once they reach the age of 7.”

- **Determination of Resistance to Tomato Yellow Leaf Curl Virus by Molecular Methods in Pink Beef Tomatoes** (2023, Ekin Journal of Crop Breeding and Genetics; lisans: belirtilmemiş) — https://openalex.org/W4391424038
  - uygulanabilirlik: “These findings suggested that P6-25 (SCAR)primers could be used successfully in breeding studies to identify disease resistance.”

- **The Effects of Breeder Age and Hatching Period on Fattening Performance and Carcass Characteristics in Geese** (2022, Emirates Journal of Food and Agriculture; lisans: cc-by-nc) — https://doi.org/10.9755/ejfa.2021.v33.i12.2795
  - girdiler: “For this purpose, were fattened 270 geese obtained from three different ages of geese breeder (one, two, three years old), and 54 of them were slaughtered at the age of 16 weeks to evaluate their carcass characteristics The values of 81.06, 94.15, and 93.37 g for hatching weights, 5275.27, 5590.25,…”
  - girdiler: “The results of the present study suggested that breeder age had statistically significant effects on hatching weight (P<0.001), body weight (P<0.05), total feed consumption (P<0.01), warm and cold carcass weights (P<0.01).”
  - girdiler: “The hatching weights of 92.81 and 86.24 g, total feed consumption values of 24.91 and 25.66 kg, feed conversion ratios of 4.57 and 4.80 were calculated in the first and second periods.”
  - girdiler: “The difference in the hatching period was detected to have statistically significant effects on hatching weights (P<0.001), feed consumption (P<0.05), feed conversion ratio (P<0.01), and abdominal fat weights (P<0.001).”

- **Diagnostic accuracy of refractometry methods for estimating passive immunity status in neonatal beef calves** (2022, Veterinary Clinical Pathology; lisans: belirtilmemiş) — https://doi.org/10.1111/vcp.13171
  - ekonomik: “Data were analyzed using diagnostic test accuracy, areas under the receiver operating characteristics curve, Cohen's kappa coefficient, and misclassification costs analysis to estimate IgG concentrations <10, <16, and <24 mg/mL.”

- **Effect of garlic oil on lamb fattening performance, rumen fermentation and blood parameters** (2021, Progress in nutrition; lisans: belirtilmemiş) — https://doi.org/10.23751/pn.v23i1.9019
  - girdiler: “Diets were supplemented with GEO at the 0.0, 0.4, 0.8 and 1.2 g/kg DM.”
  - uygulanabilirlik: “As conclusion, GEO supplementation up to 0.8 g/kg DM can be recommended for growing lambs to manipulate rumen and blood parameters without compromising important growth parameters.”

- **Effect of activated clinoptilolite and inactive brewer’s yeast mixture on loin eye muscle and body indexes in fattening period** (2020, Medycyna Weterynaryjna; lisans: belirtilmemiş) — https://doi.org/10.21521/mw.6439
  - girdiler: “0, 1, 3, and 5 g/kg of CBY were added to the diets, respectively, as fed basis.”
  - girdiler: “The trial lasted for 63 days, of which 7 days were spent for adaptation to the diets and 56 days for the data collection.”
  - girdiler: “All the animals received 150 g of chopped alfalfa hay and their specifically formulated experimental diets ad libitum.”
  - girdiler: “The addition of 3 and 5 g/kg CBY to the lamb diets increased the MLD depth (+1.87% in CBY-ΙΙ and +4.67% in CBY-ΙΙΙ) and decreased the FT (–13.29% in CBY-ΙΙ).”

- **Broyler Karma Yemlerine İlave Edilen Kekik Yağı (Orıganum vulgare) ve Keçiboynuzu (Ceratonia siliqua l.) Karışımının Besi Performansı, Karkas Parametreleri ve B** (2020, Hayvansal Üretim; lisans: cc-by-nc-nd) — https://doi.org/10.29185/hayuretim.685497
  - girdiler: “Kontrol grubuna bazal rasyon verilirken, diğer üç deneme gruplarına sırasıyla kekik yağı ve keçiboynuzu tozu karışımı içeren rasyonlar verilmiştir (0.5, 1 ve 2 g/kg).”
  - girdiler: “Bulgular: Deneme sonunda, kontrol grubuna oranla deneme gruplarında canlı ağırlık (CA), canlı ağırlık artışı (CAA), yem tüketimi (YT), yemden yararlanma oranı (YYO), karkas ve iç organ ağırlıkları bakımından istatistiksel olarak farklılık bulunmamıştır (P >0.05).”

- **Implementation of Growth Curves and Interpolation Methods for Fattening Continuation Decision** (2019, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://openalex.org/W2908792291
  - ekonomik: “Profitability in this direction was determined by taking the difference between the estimated product price at the end of one month fattening and the fattening cost calculated over 3% dry matter consumption According to the research findings, it is determined that the mean of the deviations of the…”
  - uygulanabilirlik: “Taking into consideration the evaluations made using birth weight and the first 3 months of live weight, it is considered that the SPPCI method can be used to estimate the next measurement point and the Gompertz growth curve method can provide more reliable estimates for the estimation of more dist…”

- **Diyetsel Zeolitin, Japon Bıldırcınlarında Besi Performansı ve Bazı Biyokimyasal Parametreler Üzerine Etkisi** (2017, Harran Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://openalex.org/W2923875022
  - verim: “Bu araştırma rasyona %2.5 ve %5oranında zeolit ilavesinin Japonbıldırcınlarında canlı ağırlık artışı, yem tüketimi ve yemden yararlanma oranıile bazı kan biyokimya parametreleri ve element konsantrasyonları üzerineetkilerinin belirlenmesi amacıyla yapıldı.”
  - girdiler: “Bu araştırma rasyona %2.5 ve %5oranında zeolit ilavesinin Japonbıldırcınlarında canlı ağırlık artışı, yem tüketimi ve yemden yararlanma oranıile bazı kan biyokimya parametreleri ve element konsantrasyonları üzerineetkilerinin belirlenmesi amacıyla yapıldı.”
  - anlamlilik: “Sonuçlar, %2.5 ve %5 zeolit gruplarında kanCa ve Mg (P<0.001) düzeylerinin, %5 zeolit grubunda alanin aminotransferaz (P<0.01)ve P (P<0.05) düzeylerinin, %2.5 zeolit grubunda ise albümin (P<0.001)düzeylerinin kontrol grubuna göre önemli derecede arttığını gösterdi.”
  - anlamlilik: “Ancak %5zeolit içeren diyetle beslenenlerde glukoz (P<0.01), total protein (P<0.05)ve aspartat aminotransferaz (P<0.05) düzeyleri kontrol grubu ilekıyaslandığında önemli derecede azaldı.”

- **The Comparative Effect of Carrot and Lemon Fiber as a Fat Replacer on Physico-chemical, Textural, and Organoleptic Quality of Low-fat Beef Hamburger** (2015, Korean Journal for Food Science of Animal Resources; lisans: cc-by-nc) — https://doi.org/10.5851/kosfa.2015.35.3.370
  - anlamlilik: “LF increased moisture content and cooking yield due to its better water binding properties, while CF caused higher fat and cholesterol contents owing to its higher fat absorption capacity (p<0.05).”
  - anlamlilik: “LF resulted in a lighter, redder, and more yellow color (p<0.05).”
  - anlamlilik: “Hardness, gumminess, springiness, and chewiness parameters decreased when the usage level of both fibers increased (p<0.05).”
  - anlamlilik: “However, more tender, gummy, springy, and smoother hamburgers were produced by the addition of CF in comparison with LF (p<0.05).”

- **Effects of different fattening systems on technological properties and fatty acid composition of goose meat** (2015, Archiv für Geflügelkunde; lisans: cc-by-nc-nd) — https://doi.org/10.1399/eps.2015.79
  - girdiler: “The geese were divided into four groups, with six geese in each group: 1) pasture grass, 2) pasture grass + barley, 3) pasture grass + commercial grower feed, and 4) commercial grower feed.”
  - girdiler: “During the first 4 weeks of the study, the goslings were fed with a concentrate diet.”
  - anlamlilik: “The different fattening systems had a significant ( P≤ 0.05) effect on the pH 15 and drip loss of leg muscles, and on the cooking loss of breast muscles.”
  - anlamlilik: “However, the Σ − polyunsaturated fatty acid (ΣPUFA) content, Σ − monounsaturated fatty acid (ΣMUFA) content, and nutritive value index (NVI) were higher in the breast muscles than in the leg muscles in the pasture grass group ( P≤ 0.05).”

- **Antioxidant Active Packaging with Soy Edible Films and Oregano or Thyme Essential Oils for Oxidative Stability of Ground Beef Patties** (2014, Journal of Food Quality; lisans: belirtilmemiş) — https://doi.org/10.1111/jfq.12089
  - anlamlilik: “Lower peroxide and free fatty acidity (P < 0.05) values were determined with OR‐EF or TH‐EF, particularly at later stages of storage.”
  - anlamlilik: “Incorporation of EO from OR or TH into the EFs resulted in reduced, but acceptable, redness (a *) values (P < 0.05) in ground beef.”

- **Carcass and meat quality of Friesian, Piemontese x Friesian and Limousin x Friesian young bulls under intensive beef production system in Turkey** (2003, Journal of Animal and Feed Sciences; lisans: cc-by) — https://doi.org/10.22358/jafs/67701/2003
  - verim: “Mean warm carcass yield, conformation and fatness scores for F, PixF, LixF were 57.21, 61.05, 60.09 % (P<0.001); Ro, U-, U- and 3+, 2o, 2- (P<0.05), respectively.”
  - anlamlilik: “Mean warm carcass yield, conformation and fatness scores for F, PixF, LixF were 57.21, 61.05, 60.09 % (P<0.001); Ro, U-, U- and 3+, 2o, 2- (P<0.05), respectively.”
  - anlamlilik: “For F, PixF, LixF, mean M. longissimus dorsi area was 76.10, 101.15, 91.88 cm 2 , respectively (P<0.01).”
  - anlamlilik: “Meat colour tone at 24 h in LixF (53.79) was significantly higher than in F (49.76) and PixF (49.52) (P<0.05).”

- **Effects of Different Protein Sources on Fattening Performance and Carcass Characteristics of Merino Male Lambs Conducted to Intensive Fattening** (1993, Livestock Studies; lisans: belirtilmemiş) — https://openalex.org/W4297684385
  - ekonomik: “Average initail weight, final weight, total liveweight gain, average daily liveweight gain, average daily feed consumption, feed consumption for one kg of liveweight gain, feed cost of 1 kg of liveweight gain of the group were 16.52, 16.65, 16.62, 16.60, 16.48, 16.63 kg.; 42.88, 40.65, 39.38, 39.41…”
  - girdiler: “Feed consumption and liveweight gain of the lambs were detennined for every 14 days periods.”
  - girdiler: “Average initail weight, final weight, total liveweight gain, average daily liveweight gain, average daily feed consumption, feed consumption for one kg of liveweight gain, feed cost of 1 kg of liveweight gain of the group were 16.52, 16.65, 16.62, 16.60, 16.48, 16.63 kg.; 42.88, 40.65, 39.38, 39.41…”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **30** yayın; 2010 sonrası 25, açık erişim 23. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Pepsin extracted from the proventriculi of geese raised under different fattening techniques and its effect on microbiological quality and c | Ciência e Agrotecnologia | cc-by | https://doi.org/10.1590/1413-7054202650019025 |
| 2026 | Investigation of the Effects of Using Natural Fermented Lactic Acid Bacteria as Probiotics on Fattening Performance, Blood Parameters, and I | Veterinary Sciences | cc-by | https://doi.org/10.3390/vetsci13050488 |
| 2026 | Protective Effect of Eucalyptus radiata Essential Oil-Based Nanoemulsion Against Pathogenic Bacteria and Spoilage Microorganisms on Fresh Be | Foods | cc-by | https://doi.org/10.3390/foods15132264 |
| 2026 | Effects of Saffron (Crocus sativus L.) Addition on Physicochemical, Microbiological, and Mineral Characteristics of Vacuum-Packaged Beef Mea | Journal of Agricultural Production | cc-by | https://doi.org/10.56430/japro.1994674 |
| 2025 | The assessment of serum biochemical indicators in neonatal beef calves with different passive immunity statuses | Acta Veterinaria Brno | cc-by | https://doi.org/10.2754/avb202594040261 |
| 2024 | Rapid determination of chicken meat ratios in Beef Mixtures and Beef Sausages by Near Infrared Reflectance (NIR) spectroscopy | Ankara Üniversitesi Veteriner Fakültesi Dergisi | cc-by-nc | https://doi.org/10.33988/auvfd.1200920 |
| 2024 | Effects of using pomegranate peel, beet leaf, and broccoli flower extracts on oxidative stability and physicochemical properties of cooked g | Food Science & Nutrition | cc-by | https://doi.org/10.1002/fsn3.4419 |
| 2024 | Optimal Beef Cow Culling Strategies in the U.S.: A Dynamic Linear Programing Framework | Journal of Agricultural and Applied Economics | cc-by | https://doi.org/10.1017/aae.2024.20 |
| 2023 | Determination of Resistance to Tomato Yellow Leaf Curl Virus by Molecular Methods in Pink Beef Tomatoes | Ekin Journal of Crop Breeding and Genetics | belirtilmemiş | https://openalex.org/W4391424038 |
| 2022 | The Effects of Breeder Age and Hatching Period on Fattening Performance and Carcass Characteristics in Geese | Emirates Journal of Food and Agriculture | cc-by-nc | https://doi.org/10.9755/ejfa.2021.v33.i12.2795 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-0a0af2c265902d80`, P1, puan 60): **il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)** — konu `hayvancilik`, ürün `—`, kapsam Konya.

Arama: 25 kaynak × dil, 5 erişilemedi; 94 ham sonuç, 74 ilgili yayın, 34 yayında aday cümle, 12 yayında ölçülmüş etki; Türkiye adresli 5. Süre 169.6 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Tarla Bitkilerinde Kullanılan Akıllı Tarım Teknolojileri (2025; Türkiye Tarımsal Araştırmalar Dergisi; TR; dil en) — https://doi.org/10.19159/tutad.1730333
   - *nitel_etki:* Mevcut bulgular, akıllı tarım teknolojilerinin verimliliği artırdığını, üretim maliyetlerini optimize ettiğini, çevresel etkileri ve iş gücüne olan bağımlılığı azalttığını göstermektedir.
   - *nitel_etki:* Elde edilen sonuçlar, tarla bitkileri yetiştiriciliğinde dijital dönüşümün gerekliliğini ortaya koymakta ve bu teknolojilerin yaygınlaşmasının tarımsal rekabet gücünü artırma potansiyeline sahip olduğunu göstermektedir.
2. Fotovoltaik - Termal (PV / T) Sistemin Sayısal (CFD) ve Deneysel Analizi (2018; Fırat Üniversitesi Mühendislik Bilimleri Dergisi; TR; dil tr) — https://dergipark.org.tr/en/pub/fumbd/article/400424
   - *nitel_etki:* Sonuç olarak fotovoltaik panelin elektriksel ve termal veriminin aktif soğutma yapılarak nasıl iyileştirildiği ortaya konulmuştur.
3. Impacto de la capacitación en la mejora de la productividad en una planta de lubricantes (2017; In Crescendo; ülke bilgisi yok; dil —) — https://doi.org/10.21895/incres.2017.v8n1.09
   - *olculmus_etki:* Existe relación directa entre la aplicación de la capacitación y la mejora de la productividad, reflejada en el incremento de percepción de productividad, según la escala de Likert de 2.74 en pre-test a 3.43 en post-test, lo que representa un impacto favorable de 25% en la productividad.
   - *olculmus_etki:* Las competencias obtenidas a través de la capacitación mejoran la eficiencia del capital humano en su puesto de trabajo, ello reflejado en el incremento de percepción de eficiencia, según la escala de Likert de 2.69 en pre-test a 3.32 en post-test (24% más).
   - *olculmus_etki:* Las competencias obtenidas a través de la capacitación mejoran la eficacia del capital humano en los procesos, ello reflejado en el incremento de percepción de eficacia, según la escala de Likert de 2.79 en pre-test a 3.55 en post-test (27% más).
4. Évolution des populations locales aux variétés améliorées de blé dur au Maroc en termes d’accroissement de productivité au détriment de la qualité du grain (2016; Revue Marocaine des Sciences Agronomiques et Vétérinaires; MA; dil en) — https://agrimaroc.org/index.php/Actes_IAVH2/article/view/484
   - *olculmus_etki:* Au cours des dernières décennies du 20ème et du début du 21ème siècle, l’amélioration génétique a conduit à la création de nouveaux cultivars de blé dur hautement homogènes et plus productifs.
   - *olculmus_etki:* Le gain génétique a été clairement associé à une réduction du cycle végétatif et de la hauteur de la plante, permettant une réduction du rendement en paille et par conséquent, une augmentation du rendement en grains estimé à 15,4 Kg/ha/an.
   - *olculmus_etki:* Cependant, les résultats ont révélé une réduction des valeurs de presque tous les caractères de qualité; -0,12 % par an pour la teneur en protéines, -0,30 % par an pour la teneur en gluten, -0,31 % par an pour la teneur en pigments jaunes et -0,19 % par an pour le taux de vitrosité.
5. Evaluation of the Residues of Rice (Oryza sativa L.), Black-Eyed Pea (Vigna unguiculata L.), Dill (Anethum graveolens L.), and Aubergine (Solanum melongena L.) on Characteristics of Soil, in Cultivation without Chemical Inputs Corn (Zea mays L.) (2025; بوم شناسی کشاورزی; IR; dil fa) — https://doi.org/10.22067/agry.2023.84230.1165
   - *olculmus_etki:* Soil stability increased in both farms in the second year, with the difference that the soil stability increased by 64% in WET Planting and 50% in dry Planting.
   - *olculmus_etki:* In the first and second years, respectively, there was a 35 and 29% increase in soil moisture compared to the control.
   - *olculmus_etki:* The rice residues increased the soil organic matter by 51 and 47% in wet Planting and dry Planting.
6. Hermetic effect of Moringa oleifera leaf extract mitigates salinity stress in maize by modulating photosynthetic efficiency, and antioxidant activities (2024; Notulae Botanicae Horti Agrobotanici Cluj-Napoca; RO; dil en) — https://doi.org/10.15835/nbha52313862
   - *olculmus_etki:* Additionally, salinity reduced the synthesis of photosynthetic pigments (20-50%), photosynthesis, transpiration, internal carbon, and stomatal conductance.
   - *olculmus_etki:* Further, MLE also improved the antioxidant activities (catalase: CAT and peroxidase: POD) by 22-56% which reduced the hydrogen peroxide production.
   - *olculmus_etki:* The application of moringa leaf extract (3%) resulted in a more notable hermetic effect in elevating salinity stress thereby enhancing germination, growth, photosynthesis and antioxidant activities.
7. Optimización de la eficiencia operativa mediante herramientas de Lean Manufacturing en una empresa manufacturera (2025; —; ülke bilgisi yok; dil —) — https://doi.org/10.1590/scielopreprints.13691
   - *olculmus_etki:* Inicialmente, la eficiencia era del 67.46%; luego de aplicar las mejoras enfocadas en la organización, la prevención de errores y la sincronización de la producción, se eliminaron el 84.6% de materiales innecesarios y los desperdicios se redujeron en un 62.7%.
   - *olculmus_etki:* Como resultado, la eficiencia aumentó a 79.37%, reflejando una mejora del 17.65%, mientras que la rentabilidad se incrementó en 13.42%, pasando de 39.5% a 44.8%.
   - *nitel_etki:* En síntesis, la aplicación de las herramientas Lean fortaleció la organización, la productividad y el aprovechamiento de los recursos, demostrando su efectividad para fomentar la mejora continua y la eficiencia operativa en pequeñas empresas panificadoras.
8. Impacto de la implementación de las 5s en la mejora de la productividad y competitividad de las microempresas del cantón Alausí provincia de Chimborazo (2024; Revista Científica Multidisciplinar G-nerando; ülke bilgisi yok; dil —) — https://doi.org/10.60100/rcmg.v5i2.295
   - *olculmus_etki:* La metodología 5S ha sido bien recibida en términos de seguridad y organización, con una media alta en la percepción de mejora en seguridad (3.62).
   - *olculmus_etki:* Sin embargo, la percepción sobre el aumento de productividad es más baja (3.27), sugiriendo que los beneficios en productividad no son plenamente evidentes.
   - *oneri:* Se recomienda proporcionar apoyo integral a las microempresas, incluyendo capacitación específica y asesoramiento técnico, para maximizar los beneficios de la implementación de 5S y asegurar su efectividad a largo plazo.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=verim%20art%C4%B1rma), [DergiPark](https://dergipark.org.tr/tr/search?q=verim%20art%C4%B1rma), [HAL](https://hal.science/search/index/?q=verim%20art%C4%B1rma), [AGRIS](https://agris.fao.org/search/en?query=verim%20art%C4%B1rma)
