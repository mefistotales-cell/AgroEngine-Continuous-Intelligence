# Pilot 04 — Küçükbaş mera ekonomisi

**Soru:** Türkiye'de koyun ve keçi yetiştiriciliğinde mera kullanımı, yem maliyeti ve sıcak stresi işletme ekonomisini nasıl etkiliyor; mera ıslahı ve rotasyonlu otlatma kârlılığı artırır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-kucukbas-mera-20261213T181614Z-6d529cad` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 24 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 264 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 9 yayın, 2020 sonrası 8 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 3, düzey {'B2': 3} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 14 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 148 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 7.5 sn / 189.3 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de koyun ve keçi yetiştiriciliğinde mera kullanımı, yem maliyeti ve sıcak stresi işletme ekonomisini nasıl etkiliyor; mera ıslahı ve rotasyonlu otlatma kârlılığı artırır mı?

Görev: `pilot20-kucukbas-mera-20261213T181614Z-6d529cad` · iç analiz, yayın yok · 2026-12-13T18:16:14Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 4135 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 3294 ms |  |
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
| iklim | tamam | 952 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 14 |  |
| toprak | tamam | 14 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 90 ms | 7 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1226 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 422 ms | 98 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 14 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 305 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 7 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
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
| keci | fao_emisyon_co2eq | 2024 | tarihsel | 1133.218600 | kt | K4 |
| keci | fao_emisyon_yogunluk | 2024 | tarihsel | 2.349900 | kg CO2eq/kg | K4 |
| keci | fao_ihracat_deger | 2024 | tarihsel | 463.000000 | 1000 USD | K3 |
| keci | fao_ihracat_miktar | 2024 | tarihsel | 3297.000000 | An | K3 |
| keci | fao_ithalat_deger | 2024 | tarihsel | 0.000000 | 1000 USD | K3 |
| keci | fao_ithalat_miktar | 2024 | tarihsel | 0.000000 | t | K3 |
| keci | fao_sagilan | 2024 | tarihsel | 4882463.000000 | An | K2 |
| keci | fao_stok | 2024 | tarihsel | 10822084.000000 | An | K3 |
| keci | fao_uretici_fiyat_endeksi | 2025 | güncel | 1520.090000 | Producer Price Index (2014-2016 = 100) | K2 |
| keci | fao_uretici_fiyat_lcu | 2024 | tarihsel | 23450.000000 | LCU | K3 |
| keci | fao_uretici_fiyat_usd | 2024 | tarihsel | 714.800000 | USD | K3 |
| keci | fao_uretim | 2024 | tarihsel | 482247.210000 | t | K4 |
| keci | fao_verim | 2024 | tarihsel | 99.000000 | kg/An | K2 |
| koyun | fao_emisyon_co2eq | 2024 | tarihsel | 4088.235200 | kt | K4 |
| koyun | fao_emisyon_yogunluk | 2024 | tarihsel | 4.507700 | kg CO2eq/kg | K4 |
| koyun | fao_ihracat_deger | 2024 | tarihsel | 3563.000000 | 1000 USD | K3 |
| koyun | fao_ihracat_miktar | 2024 | tarihsel | 49664.000000 | An | K3 |
| koyun | fao_ithalat_deger | 2024 | tarihsel | 5551.000000 | 1000 USD | K3 |
| koyun | fao_ithalat_miktar | 2024 | tarihsel | 88925.000000 | An | K3 |
| koyun | fao_sagilan | 2024 | tarihsel | 19125682.000000 | An | K2 |
| koyun | fao_stok | 2024 | tarihsel | 44080584.000000 | An | K3 |
| koyun | fao_uretici_fiyat_endeksi | 2025 | güncel | 1797.340000 | Producer Price Index (2014-2016 = 100) | K2 |
| koyun | fao_uretici_fiyat_lcu | 2024 | tarihsel | 27118.300000 | LCU | K3 |
| koyun | fao_uretici_fiyat_usd | 2024 | tarihsel | 826.600000 | USD | K3 |
| koyun | fao_uretim | 2024 | tarihsel | 906944.870000 | t | K4 |
| koyun | fao_verim | 2024 | tarihsel | 47.000000 | kg/An | K2 |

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
| Türkiye/goat | Tür: Keçi (sağılan); Birim: kg/baş; Dönem: yıllık | 2019 | 106 (Süt_miktarı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/goat | Tür: Keçi / Kıl [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11320 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/goat | Tür: Keçi / Tiftik [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 258 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/goat | Tür: Toplam keçi [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 11578 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/goat | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/goat | Tür: Keçi [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 1.15779e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/goat | Tür: Keçi / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 5471 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/goat | Ürün: Keçi sütü [TOB Süt SPB Ek T12]; Üretim_birimi: bin ton | 2022 | 540 (Üretim) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/sheep | Tür: Koyun (sağılan); Birim: kg/baş; Dönem: yıllık | 2019 | 77 (Süt_miktarı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/sheep | Tür: Koyun / Yerli [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 40729 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/sheep | Tür: Koyun / Merinos [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 3959 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/sheep | Tür: Toplam koyun [TOB Süt SPB T25; TÜİK]; Birim: bin baş | 2022 | 44688 (Sayı) | sut SPB, Tablo 25, PDF s.34 |
| Türkiye/sheep | Tür: Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]; Birim: milyon baş | 2022 | 73 (Sayı) | sut SPB, Docling tablo 70, PDF s.91 |
| Türkiye/sheep | Tür: Koyun [TOB Süt SPB Ek T11]; Birim: baş | 2022 | 4.46879e+07 (Sayı) | sut SPB, Docling tablo 80, PDF s.96 |
| Türkiye/sheep | Tür: Koyun / Sağılan hayvan sayısı (bin baş) [TOB Süt SPB Ek T12]; Birim: bin baş | 2019 | 19837 (Sayı) | sut SPB, Docling tablo 81, PDF s.97 |
| Türkiye/sheep | Ürün: Koyun sütü [TOB Süt SPB Ek T12]; Üretim_birimi: bin ton | 2022 | 1067 (Üretim) | sut SPB, Docling tablo 81, PDF s.97 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| sheep | Raw milk from sheep | 2026-10 | 52.01 | 38.27–52.01 (2025-11–2026-10) | 37.35 | TL/kg |
| goat | Raw milk from goats | 2026-10 | 42.69 | 31.84–42.69 (2025-11–2026-10) | 31.74 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Eksik bilgiler (148)

- don / sheep / Konya: don–ekim karşılaştırması bu ürün için yok
- don / sheep / Adana: don–ekim karşılaştırması bu ürün için yok
- don / sheep / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / sheep / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / sheep / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / sheep / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / sheep / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- don / goat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / goat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / goat / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / goat / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / goat / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / goat / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / goat / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / İzmir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bursa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Samsun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Erzurum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / sheep / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / sheep / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / sheep / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / sheep / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / sheep / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / sheep / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / sheep / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sheep / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / goat / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / goat / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / sheep / Konya: işlem görmüş borsa fiyatı yok
- pazar / goat / Konya: işlem görmüş borsa fiyatı yok
- pazar / sheep / Adana: işlem görmüş borsa fiyatı yok
- pazar / goat / Adana: işlem görmüş borsa fiyatı yok
- pazar / sheep / İzmir: işlem görmüş borsa fiyatı yok
- pazar / goat / İzmir: işlem görmüş borsa fiyatı yok
- pazar / sheep / Bursa: işlem görmüş borsa fiyatı yok
- pazar / goat / Bursa: işlem görmüş borsa fiyatı yok
- pazar / sheep / Samsun: işlem görmüş borsa fiyatı yok
- pazar / goat / Samsun: işlem görmüş borsa fiyatı yok
- pazar / sheep / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / goat / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / sheep / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / goat / Şanlıurfa: işlem görmüş borsa fiyatı yok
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

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/sheep**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/goat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Konya | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | sheep | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | goat | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |

## Bilimsel kanıt

Eşleşen kayıt 3; düzey {'B2': 3}; bulgu metni okunmamış 3. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Konya/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/sheep: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/goat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- rotasyonlu otlatma: 0 kayıt; yapılmadı: okunmuş bulgu yok
- mera ıslahı: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **9** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Estimating the total cost of fasciolosis in sheep and goats in Türkiye with a stochastic simulation model** (2025, Journal of Advances in VetBio Science and Techniques; lisans: belirtilmemiş) — https://doi.org/10.31797/vetbio.1651857
  - “As a result, annual total cost of fasciolosis for sheep was estimated to be $95.2 million (95% CI, $86.7-$104.2) and for goats $5.7 million (95% CI, $3.6-$7.9).”
  - “The annual total cost of the disease in small ruminants was estimated to be $100.9 million (95% CI, $91.8-$110.2) and this amount is equally to 0.8% of total livestock production value in Türkiye.”

- **Koyun yetiştiriciliğinde maliyet ve kârlılık analizi: Yozgat ili örneği** (2025, Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.37908/mkutbd.1747319
  - “Bölgede işletmelerin koyun yetiştiriciliğinden elde ettikleri gayri safi üretim değeri 31 989.74 TL/BBHB, mutlak kar 15 086.52 TL/BBHB, brüt kar ise 19 363.24 TL/BBHB olarak hesaplanmıştır.”

- **Economic Sustainability and Future Prospects of Mohair (Angora) Goat Breeding: The Case of Nallıhan District of Ankara Province** (2025, Livestock Studies; lisans: belirtilmemiş) — https://doi.org/10.46897/livestockstudies.1845164
  - “The production cost was calculated as 29,229.48 TRY per AU, with 77.60% attributed to variable costs and 22.40% to fixed costs.”
  - “Profitability indicators showed an average gross profit of 11,066.36 TRY per AU, absolute profit of 4,519.88 TRY per AU, and a relative profit ratio of 1.15.”

- **“Köyümde Yaşamak İçin Bir Sürü Nedenim Var” Projesine Katılan Hayvancılık İşletmelerinin Genel Yapısı ve Proje Başarı Beklentisine Etkili Faktörler: Tokat Örneğ** (2024, Dicle Üniversitesi Veteriner Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.47027/duvetfd.1437107
  - “Araştırmada ortalama koyun sayısı 180 baş, tarımsal arazi büyüklüğü 38 da, borç miktar ve vadesi 136835TL ve 57 ay, ilk sıradaki maliyet ve gelir kalemleri sırasıyla yem ve kasaplık satışlar olarak bulunmuştur.”

- **Economic evaluation of livestock enterprises supported by the expert hands project in rural areas** (2023, Eurasian journal of veterinary sciences; lisans: cc-by-nc) — https://doi.org/10.15312/eurasianjvetsci.2023.396
  - “Büyükbaş işletmelerin ortalama 1.781 TL, küçükbaş işletmelerin ise ortalama 17.281 TL kar elde ettiği tespit edilmiştir.”

- **Reducing carbon emission in the goat farms by switching from conventional goat farming to green goat farm typology** (2023, Frontiers in Environmental Science; lisans: cc-by) — https://doi.org/10.3389/fenvs.2023.1289635
  - “Typical Turkish goat farms gained agricultural income by 2.47 USD per kg of GHG emission.”
  - “Based on the research results, typical Turkish goat farms faced with an income sacrifice of 2.85 USD per kg GHG emission reduction to reach the level of environmentally friendly goat farms having minimum GHG emission in a year.”

- **Determination of goat milk cost and assessment of factors affecting the profitability of Saanen goat enterprises in Çanakkale province, Turkey** (2022, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33988/auvfd.799114
  - “The cost of 1 L milk and absolute profit in enterprises was determined as 0.42/0.01 $/kg in small-scale, 0.41/0.02 $/kg in medium-scale and 0.38/0.05 $/kg in large-scale enterprises, respectively.”

- **Süt Keçisi Yetiştiren İşletmelerin Ekonomik Sürdürülebilirliği ve Aile Geçimi İçin Sürü Büyüklüğünün Tespiti** (2020, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v8i11.2491-2497.3981
  - “İşletmelerde 1 lt süt maliyeti 1,73 TL (0,36 Dolar), (2018 yılı 1 Dolar kuru ortalaması 4,81 TL) olarak hesaplanmıştır.”
  - “1 kg keçi sütü fiyatı olan 3 TL (0,62 Dolar), (Çanakkale, Türkiye, satış fiyatı, 2018) dikkate alındığında;”

- **İzmir, Çanakkale ve Balıkesir İllerinde Keçi Sütü Maliyetinin Saptanması Üzerine Bir Araştırma** (2018, Ege Üniversitesi Ziraat Fakültesi Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.20289/zfdergi.390743
  - “Üretici eline geçen ortalama süt fiyatı 1.31 TL/kg’dır.”
  - “İşletmelerde ortalama süt maliyeti 0.75 TL/kg olarak saptanmıştır.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 37, sayısal bulgu çıkan **14**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Mitigating transport stress in sheep: impacts of intramuscular quercetin and grape seed extract on metabolic, oxidative, and meat quality parameters** (2026, Journal of the Science of Food and Agriculture; lisans: cc-by-nc-nd) — https://doi.org/10.1002/jsfa.70473
  - girdiler: “RESULTS: Twenty-four 12-month-old Akkaraman sheep were randomly allocated to four groups (n = 6): control, GSE50 (50 mg kg-1 grape seed extract), GSE100 (100 mg kg-1 grape seed extract), and QUE100 (100 mg kg-1 quercetin).”
  - anlamlilik: “Transport led to significant body weight loss in all groups (P < 0.001), with the least reduction observed in the QUE100 group (P = 0.105 among groups).”
  - anlamlilik: “In contrast, carcass pH values showed minimal variation among groups, with differences not exceeding 0.22 units (P = 0.155), and fatty acid composition of longissimus thoracis (LT) muscle (P > 0.05 for all fatty acids) did not differ significantly among groups.”
  - uygulanabilirlik: “CONCLUSION: These findings suggest that natural bioactive compounds may be associated with improved physiological responses under transport-related stress conditions. © 2026 Society of Chemical Industry.”

- **Determination of Seroprevalence of Coxiella burnetii Infection in Sheep from Central Anatolia, Türkiye** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1752651
  - verim: “Of the 3,000 serum samples analyzed, 279 tested positive, yielding an overall individual seroprevalence rate of 9.3%.”

- **Some morphological and production traits of Ramlıç sheep raised in a private farm** (2026, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.33988/auvfd.1640755
  - verim: “Mean values for fertility traits were: 87.1% for single birth rate, 12.9% for twin birth rate, 1.1 lambs for litter size, and 104.2% for lamb production.”
  - anlamlilik: “The effect of age was significant (P<0.001) for all traits investigated.”

- **Genetic diversity and phylogenetic position of Manavli goat based on mitochondrial DNA (D-loop) region** (2026, Acta Veterinaria Brno; lisans: cc-by) — https://doi.org/10.2754/avb202695010031
  - anlamlilik: “Results of the analysis of molecular variance (AMOVA) indicated that approximately 10.18% of the total genetic variation was due to differences among populations (Fst = 0.1018, P < 0.01), while 89.82% of the variation occurred within populations.”

- **Validation of a Pregnancy‐Associated Glycoprotein–Based Lateral Flow Assay for Early Pregnancy Detection in Goats** (2026, Veterinary Medicine and Science; lisans: cc-by) — https://doi.org/10.1002/vms3.71022
  - anlamlilik: “Statistical agreement between AOFPT and the reference method was K = 0.55 (82.14%) on Day 21 and K = 0.87 (96.43%) on Day 28 (p <0.001).”
  - anlamlilik: “AOFPT-identified pregnant goats exhibited significantly higher P4 levels (p < 0.001) than non-pregnant goats on Day 21 (5.98 ± 3.21 vs.”

- **Nationwide seroprevalence of paratuberculosis in indigenous Turkish goat breeds reveals extensive herd-level circulation and breed-associated risk** (2026, Irish Veterinary Journal; lisans: cc-by) — https://doi.org/10.1186/s13620-026-00349-z
  - verim: “Overall apparent seroprevalence reached 14.07% (95% CI: 12.83-15.31%), with herd-level positivity of 93.5%-establishing endemic dissemination across geographically and climatically diverse production systems.”

- **Evaluation of the Welfare of Şavak Akkaraman Sheep Raised in Extensive Farming Systems Using AWIN Protocol** (2026, Journal of Applied Animal Welfare Science; lisans: belirtilmemiş) — https://doi.org/10.1080/10888705.2026.2718732
  - anlamlilik: “Significant differences between sexes were observed for thin body condition score, fleece cleanliness, mucosa colour, ocular discharge, fleece quality, and tail length (p < 0.05).”
  - anlamlilik: “Among age groups, significant differences were found for fleece cleanliness, panting, lesions, mucosa colour, and respiration quality (p < 0.05).”

- **Integrating experimental and python-based machine learning analyses to evaluate growth, morpho-physiological responses and nutrient dynamics of buxus species in** (2026, Scientific Reports; lisans: cc-by) — https://doi.org/10.1038/s41598-026-67947-3
  - girdiler: “Wool fertilizer was applied at four doses (0, 50, 100, and 200 g pot⁻¹), and growth, root architecture, chlorophyll content, and leaf and root nutrient concentrations were evaluated.”
  - girdiler: “Leaf potassium concentrations increased by 48.6% in B. sempervirens and 128.2% in B. balearica, while chlorophyll content increased by 29.8% in B. balearica at 100 g.”

- **Molecular and In Silico Characterization of the Endogenous Jaagsiekte Sheep Retrovirus gag Gene Region from a Sheep in Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i10.2834-2841.9015
  - uygulanabilirlik: “These findings suggest that the MW145538 sequence represents a conserved, potentially functional endogenous retroviral element, contributing to the growing understanding of enJSRV diversity and evolution in regional sheep populations.”

- **Genetic parameters of live weight and body measurements in Ramlıç sheep** (2026, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.33988/auvfd.1996392
  - anlamlilik: “Farm and sex significantly affected all traits, while age had a significant effect on live weight, chest width, and shank circumference (P < 0.01).”

- **The Effects of Different Nitrogen Doses on Hay Yield and Forage Quality in Some Oat Genotypes** (2026, Bilecik Şeyh Edebali Üniversitesi Fen Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.35193/bseufbd.1944624
  - girdiler: “This study was conducted to determine the effects of five different nitrogen doses (0, 50, 100, 150, and 200 kg ha⁻¹) on hay yield and certain forage quality characteristics of three oat genotypes (Kahraman, Faikbey, and Line 38).”
  - girdiler: “Based on the average of nitrogen treatments, the highest plant height (130.11 cm) was recorded in the Faikbey cultivar, whereas the lowest plant height (110.13 cm) was obtained from the Kahraman cultivar.”
  - girdiler: “Over the genotypes, the highest dry matter yields were obtained from the N200, N150, and N100 nitrogen applications, with values of 14.248, 13.821, and 13.214 kg ha⁻¹, respectively, and these treatments were included in the same statistical group.”
  - girdiler: “In terms of forage quality traits, the highest crude protein content (10.36%) was determined under the N200 nitrogen dose, while no significant differences were observed among genotypes for crude protein content.”

- **Morphological, reproductive and growth performance of the indigenous İspir goat under traditional transhumance systems in northeastern Türkiye** (2026, Ankara Üniversitesi Veteriner Fakültesi Dergisi; lisans: cc-by-nc) — https://doi.org/10.33988/auvfd.2006233
  - verim: “Mean regression-adjusted birth weight was 4.98 ± 0.14 kg, whereas the mean weaning weight at 120 days was 19.68 ± 0.47 kg (range 11.1–33.4 kg) with an average daily weight gain of 122.5 g/day.”
  - verim: “Path coefficient analysis (birth weight, dam live weight, kid sex, birth type and dam age) showed that dam age (0.39) and birth weight (0.32) had the largest adjusted associations with weaning weight (R² = 22.5%), whereas the adjusted associations of dam live weight, sex and birth type were small a…”
  - anlamlilik: “Most body measurements increased significantly with age (P < 0.01), with the largest values generally observed in the 5–6-year age group.”
  - anlamlilik: “Birth type significantly affected birth weight (P < 0.001), and dam age significantly affected weaning weight and daily gain (P < 0.001).”

- **Seasonal variation and environmental transfer of trace elements and heavy metals in a grazing sheep ecosystem** (2026, Revista Científica de la Facultad de Ciencias Veterinarias; lisans: cc-by-nc-sa) — https://doi.org/10.52973/rcfcv-e3711022
  - anlamlilik: “Samples were analyzed using Atomic Absorption Spectrophotometry, and seasonal differences were evaluated using the Mann–Whitney U test, while relationships among variables were assessed using Spearman’s correlation analysis (P < 0.05).”
  - anlamlilik: “Alongside a seasonal decrease in soil pH, copper, zinc, iron, manganese, cadmium, and lead levels in pasture forage increased in autumn (P < 0.001), whilst Mo levels decreased.”
  - anlamlilik: “In autumn, serum copper, ceruloplasmin, iron, and lead levels increased (P < 0.001), whilst manganese levels decreased; cadmium, zinc, and molybdenum levels remained constant.”

- **Assessment of the Efficiency of Combined Seeding Rates of Common Vetch and Ryegrass for Controlling Weed Development in Organic Forage Cultivation Systems** (2025, Life; lisans: cc-by) — https://doi.org/10.3390/life15050731
  - verim: “Results showed that ryegrass-dominant mixtures, particularly 10% vetch/90% ryegrass and 30% vetch/70% ryegrass, achieved the highest forage and dry matter yields while maintaining effective weed suppression.”
  - verim: “Pure ryegrass systems (100% ryegrass) exhibited the highest overall productivity, whereas pure vetch (100% vetch) treatments were less effective in weed control and biomass production.”
  - verim: “Ryegrass-dominated mixtures (30% V 70% RG, 60% V 40% RG) have been shown to provide high yields, effective weed suppression, and better nutritional benefits than vetch.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **264** yayın; 2010 sonrası 233, açık erişim 209. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Tetanus case in a herd of sheep in Muğla province | Ankara Üniversitesi Veteriner Fakültesi Dergisi | belirtilmemiş | https://doi.org/10.33988/auvfd.1703561 |
| 2026 | Mitigating transport stress in sheep: impacts of intramuscular quercetin and grape seed extract on metabolic, oxidative, and meat quality pa | Journal of the Science of Food and Agriculture | cc-by-nc-nd | https://doi.org/10.1002/jsfa.70473 |
| 2026 | Assessment of Human–Bear Conflict Through Time and Space: A Case Study from Ilgaz District, Türkiye | Conservation | cc-by | https://doi.org/10.3390/conservation6010013 |
| 2026 | Candidate genes related to growth and milk production in three Anatolian goats revealed by GWAS | Mammalian Genome | cc-by | https://doi.org/10.1007/s00335-026-10203-w |
| 2026 | Determination of Seroprevalence of Coxiella burnetii Infection in Sheep from Central Anatolia, Türkiye | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğ | belirtilmemiş | https://doi.org/10.18016/ksutarimdoga.vi.1752651 |
| 2026 | Some morphological and production traits of Ramlıç sheep raised in a private farm | Ankara Üniversitesi Veteriner Fakültesi Dergisi | cc-by-nc | https://doi.org/10.33988/auvfd.1640755 |
| 2026 | Assessment of genome-wide genetic variability and population divergence of four native Turkish sheep breeds | Mammalian Genome | cc-by | https://doi.org/10.1007/s00335-026-10213-8 |
| 2026 | Genetic diversity and phylogenetic position of Manavli goat based on mitochondrial DNA (D-loop) region | Acta Veterinaria Brno | cc-by | https://doi.org/10.2754/avb202695010031 |
| 2026 | Machine learning–driven discovery of host genetic factors for paratuberculosis in goats within the one health framework | BMC Veterinary Research | cc-by-nc-nd | https://doi.org/10.1186/s12917-026-05430-x |
| 2026 | Growth performance, survival rates, and reproductive traits of Awassi sheep raised under normal farm conditions in Türkiye | South African Journal of Animal Science | cc-by | https://doi.org/10.17159/sajas.v56i04.03 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-01535d838157e155`, P0, puan 60): **İlaç: kullanım miktarı kaynağı bulunamadı** — konu `ekonomi`, ürün `sheep`, kapsam İzmir.

Arama: 25 kaynak × dil, 1 erişilemedi; 82 ham sonuç, 19 ilgili yayın, 12 yayında aday cümle, 9 yayında ölçülmüş etki; Türkiye adresli 0. Süre 59.7 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Planning and Manufacturing of Circular Forcing Pen for Veterinary Operations and Sheep Washing and Comparing it with Traditional Method. (2026; Journal of applied animal welfare science : JAAWS; ülke bilgisi yok; dil en) — https://doi.org/10.1080/10888705.2026.2755787
   - *olculmus_etki:* For both vaccines, vaccination time and the number of injured ewes were significantly reduced using the CFP compared with the TM ( p   p  = 0.015 and  p  = 0.047, respectively).
   - *olculmus_etki:* In the washing experiment, the CFP significantly reduced washing time ( p   p = 0.063 ).
   - *olculmus_etki:* Using the CFP decreased plasma cortisol concentrations, heart rates, and respiratory rates during both vaccination and washing procedures compared with the TM ( p  < 0.001).
2. Efficiency of crossing ewes of the Pechora breed with rams of the Ostfriesian breed in the conditions of Far North (2020; Аграрная наука Евро-Северо-Востока; RU; dil ru) — https://doi.org/10.30766/2072-9081.2020.21.4.443-452
   - *olculmus_etki:* The wool fineness of crossbreeds has increased to 56-60 quality, and the fleece evenness to 100 %, while twice reducing the cost of shearing.
   - *olculmus_etki:* There is a tendency to increase the average daily gain in live weight of Pechora-Ostfriesian young sheep at the age of three to seven months by 17.4 g, or 18.1 %.
   - *olculmus_etki:* However, the production of live weight gain per ewe per year was higher in crossbreeds by 4.4 kg, which suggests the prospects of crossing.
3. The Effect of Non-Forage Fiber Sources in the Starter Diet of Holstein Heifer Calves on Performance, Rumen Fermentation and Blood Parameters (2026; پژوهشهای علوم دامی ایران; IR; dil fa) — https://doi.org/10.22067/ijasr.2026.96569.1280
   - *olculmus_etki:* This study may contribute to a better understanding of the role of non-forage fiber sources in improving calf health and performance and provide practical insights for optimizing nutritional strategies in dairy production systems.Materials and Methods: The experiment was conducted using 24 Holstein 
   - *olculmus_etki:* The concentrations of triglycerides and VLDL were significantly lower (P < 0.05) in calves fed the wheat bran diet compared with the other treatments.
   - *nitel_etki:* Rumination was visually assessed, and the onset of rumination was defined as the age at which each calf was observed ruminating for three consecutive days; this age was recorded at the end of the third day.Results and Discussion: The results indicated that calves fed wheat bran had higher average da
4. Análisis de la competitividad del sistema extensivo de producción ovina de pequeña escala en el sureste hidalguense. (2024; Agricultura Sociedad y Desarrollo; MX; dil es) — https://doi.org/10.22231/asyd.v21i3.1625
   - *olculmus_etki:* Los resultados revelaron que el pastoreo como base alimenticia (escenario real), en lugar de alimento comercial (escenario simulado), incrementa la rentabilidad del sistema ovino en 53%, lo que se traduce en una reducción de costo (32%) y un aumento en la utilidad de $10,830 (diez mil ochocientos tr
   - *olculmus_etki:* La alta dependencia del pastoreo y mano de obra familiar observada en el escenario simulado, indican que la producción ovina de pequeña escala en Singuilucan, podría ser vulnerable, si perdiera las ventajas microregionales que le aportan estos factores, lo cual, se traduciría en una reducción compet
5. Economic Evaluation of Research Projects Related to Sheep and Goat in Ardabil Province (2023; پژوهشهای تولیدات دامی; IR; dil fa) — http://rap.sanru.ac.ir/article-1-1348-en.pdf
   - *olculmus_etki:* The data used for economic evaluation in this project is the type of recorded (library) data related to research costs and transfer of research results to users, including All the direct costs of the implementation of the relevant research projects (the implementation cost included in the project ce
   - *nitel_etki:* The results of this research, considering the comprehensiveness of research incomes and costs and the use of different methods such as cost-benefit ratio analysis and internal rate of return to estimate the economic effects of research activities, provide documentary evidence to be presented to poli
   - *nitel_etki:* The cost-benefit analysis criteria and the internal rate of return are clear criteria for the economic evaluation of research results.
6. Vaccine approaches for the 'therapeutic management' of Mycobacterium avium subspecies paratuberculosis infection in domestic livestock (2019; Veterinary Quarterly; GB; dil en) — https://doi.org/10.1080/01652176.2019.1667042
   - *olculmus_etki:* Internationally, 146 vaccine trials/studies have been conducted in different countries for the control of JD and have shown remarkable reduction in its national prevalence.
   - *nitel_etki:* Good herd management, improved hygiene, ‘test and cull’ methodology, proper disposal of animal excreta and monitoring of MAP bio-load were also regarded as crucial in the 'therapeutic' management of JD.
7. Suggestions for reformation in sheep farms based on production cost (2009; Eureka! Institutional Repository (Eureka!); ülke bilgisi yok; dil en) — http://agris.fao.org/agris-search/search.do?recordID=US201301725603
   - *olculmus_etki:* As an application of the proposed methodology, we used economic data from 110 Greek sheep farms.
   - *nitel_etki:* It is concluded that all efforts to reduce production costs should aim at: a) a productive use and rational utilisation of the fixed capital, b) a reduction of production costs for animal food, c) a productive valorisation of family labour.
8. Implementation of Targeted Selective Treatment (TST) in a Commercial Smallholder Sheep Flock: Reduction in Anthelmintic Expenditure. (2026; Veterinary medicine and science; ülke bilgisi yok; dil en) — https://doi.org/10.1002/vms3.71286
   - *olculmus_etki:* A fecal egg count reduction test (FECRT) was conducted prior to implementation, and levamisole was the AH with the best efficacy, with 90% (95% CI: 79%-94%) of FEC reduction.
   - *nitel_etki:* To evaluate the reduction in AH expenditure after the implementation of the TST, a counterfactual simulated whole-flock treatment (WFT) group was constructed, representing a scenario where all sheep continued to receive monthly AH treatment according to the previously established regimen.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=koyun%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=koyun%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=koyun%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=koyun%20%C3%BCretim%20maliyeti%20azaltma)
