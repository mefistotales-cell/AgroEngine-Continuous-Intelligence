# Pilot 03 — Yerli soya alternatifleri

**Soru:** Türkiye'de süt ve besi sığırcılığında ithal soya küspesinin yerine hangi yerli yem kaynakları (ayçiçeği, kanola, pamuk tohumu küspesi, bakla, bezelye, fiğ, yonca, yan ürünler) besin değeri, güvenlik ve maliyet bakımından kullanılabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-yerli-yem-20261213T181605Z-ef3df458` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 24 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 51 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 3 yayın, 2020 sonrası 3 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 6, düzey {'B3': 2, 'B2': 4} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 24 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 153 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 7.9 sn / 186.5 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de süt ve besi sığırcılığında ithal soya küspesinin yerine hangi yerli yem kaynakları (ayçiçeği, kanola, pamuk tohumu küspesi, bakla, bezelye, fiğ, yonca, yan ürünler) besin değeri, güvenlik ve maliyet bakımından kullanılabilir?

Görev: `v7-yerli-yem-20261213T181605Z-ef3df458` · iç analiz, yayın yok · 2026-12-13T18:16:05Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 4643 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 3117 ms |  |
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
| iklim | tamam | 724 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 14 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 84 ms | 7 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1234 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 432 ms | 98 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 9 ms | 15 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 332 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 7 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
| thi | tamam | 272 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 170087 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 98993 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 12697 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Adana/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 281777 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 243449 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 51971 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 3055 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 298475 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 243449 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 51971 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 3055 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Bursa/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 298475 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 193047 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 728238 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 16562 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 937847 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 193047 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 728238 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 16562 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Erzurum/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 937847 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.04635e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 230933 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 9600 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.28689e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.04635e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 230933 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 9600 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Konya/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.28689e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 144733 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 196380 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 29722 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 370835 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 144733 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 196380 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 29722 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Samsun/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 370835 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.0497e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 89672 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 11462 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.15084e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 1.0497e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 89672 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 11462 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| İzmir/dairy | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 1.15084e+06 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür) [TOB Süt SPB Ek T14] | 2019 | 56846 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Kültür Melezi) [TOB Süt SPB Ek T14] | 2019 | 182004 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Sığır Sütü (Yerli) [TOB Süt SPB Ek T14] | 2019 | 46612 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
| Şanlıurfa/cattle | İlçe_veya_alt_bölge: İl geneli; Ürün: Toplam Sığır Sütü [TOB Süt SPB Ek T14] | 2019 | 285463 (Üretim) | sut SPB, Docling tablo 85, PDF s.98 |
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

## Eksik bilgiler (153)

- don / dairy / Konya: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Adana: don–ekim karşılaştırması bu ürün için yok
- don / dairy / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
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
- ekonomi / dairy / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cattle / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cattle / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / dairy / Konya: işlem görmüş borsa fiyatı yok
- pazar / cattle / Konya: işlem görmüş borsa fiyatı yok
- pazar / dairy / Adana: işlem görmüş borsa fiyatı yok
- pazar / cattle / Adana: işlem görmüş borsa fiyatı yok
- pazar / dairy / İzmir: işlem görmüş borsa fiyatı yok
- pazar / cattle / İzmir: işlem görmüş borsa fiyatı yok
- pazar / dairy / Bursa: işlem görmüş borsa fiyatı yok
- pazar / cattle / Bursa: işlem görmüş borsa fiyatı yok
- pazar / dairy / Samsun: işlem görmüş borsa fiyatı yok
- pazar / cattle / Samsun: işlem görmüş borsa fiyatı yok
- pazar / dairy / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / cattle / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / dairy / Şanlıurfa: işlem görmüş borsa fiyatı yok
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
- hayvan sağlığı ve besleme sonucu uzman doğrulaması (veteriner/zootekni): bu konu için uzman motor ya da veri yok
- yerli küspe tedarik sürekliliği ve mevsimsel bulunabilirlik: bu konu için uzman motor ya da veri yok
- yem mevzuatı uygunluğu: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/cattle**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Konya | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | cattle | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |

## Bilimsel kanıt

Eşleşen kayıt 6; düzey {'B3': 2, 'B2': 4}; bulgu metni okunmamış 6. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Konya/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/cattle: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- ayçiçeği küspesi: 0 kayıt; yapılmadı: okunmuş bulgu yok
- baklagil daneleri: 0 kayıt; yapılmadı: okunmuş bulgu yok
- gıda sanayi yan ürünleri: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

Konuya uyan **3** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Determination of in vitro methane production of pomegranate peel and oregano pulp supplementation in ruminant diet** (2025, Revista Brasileira de Zootecnia; lisans: cc-by) — https://doi.org/10.37496/rbz5420240002
  - “Besides, it is thought that the additives used in the study can be used up to 2% in the rations of ruminant animals in regions where they may create waste to reduce feed costs.”

- **Effects of Dietary Black Cumin Seed Meal on Growth Performance, Meat Quality, Rumen and Blood Parameters in Lambs** (2025, Sains Malaysiana; lisans: belirtilmemiş) — https://doi.org/10.17576/jsm-2025-5404-11
  - “Although dietary BCSM did not affect growth performance, blood parameters, carcass, and meat traits, BCSM increased meat cooking loss (at 5% level) and meat thawing loss (at 10 % level) compared to control and other treatments (P<0.05).”

- **Pollutant Gases to Algal Animal Feed: Impacts of Poultry House Exhaust Air on Amino Acid Profile of Algae** (2024, Animals; lisans: cc-by) — https://doi.org/10.3390/ani14050754
  - “The overall operating costs for producing 1.0 g L-1 d-1 of dry algal biomass with the existing PBR system were $0.12-0.35 L-1 d-1, $0.10-0.26 L-1 d-1, and $0.11-0.24 L-1 d-1 for Scenedesmus sp., Ankistrodesmus sp., and Synechococcaceae, respectively.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 35, sayısal bulgu çıkan **24**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Peas, natural resources for a sustainable future: a multifaceted review of nutritional, health, environmental, and market perspectives** (2026, Frontiers in Nutrition; lisans: cc-by) — https://doi.org/10.3389/fnut.2025.1703760
  - girdiler: “Pea seeds typically contain 20%-40% protein, 45%-55% starch, and 10%-15% dietary fiber, alongside essential micronutrients such as vitamin C (40-60 mg/100 g), folate (60-70 μg/100 g), vitamin K (30-45 μg/100 g), iron (1.5-2.0 mg/100 g), and manganese (0.4-0.6 mg/100 g).”
  - girdiler: “Agronomically, pea cultivation enhances soil fertility through biological nitrogen fixation (up to 150 kg N/ha), supporting reduced fertilizer inputs and improved crop rotation performance, aligning with circular economy and climate-resilience strategies.”

- **Path and Correlation Analysis of Yield Its Components in Dry Pea (Pisum sativum L.) Lines Eastern Mediterranean, Türkiye** (2026, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1763403
  - girdiler: “According to the results of the path analysis in the study, the highest negative and direct effect on yield was found to be through 100-seed weight (-0.217), while the highest positive and direct effect was through plant height (+0.063).”
  - anlamlilik: “The interaction effect between year and genotype (Variety*Year) was found to be statistically non-significant (P=0.9993), indicating that genotype responses were consistent across years.”

- **Evaluating some local grass pea (Lathyrus sativus L.) varieties under warm humid continental climate conditions for agricultural sustainability with a special r** (2026, Frontiers in Plant Science; lisans: cc-by) — https://doi.org/10.3389/fpls.2026.1750659
  - verim: “The grass pea varieties evaluated in this study exhibited substantial morphological and chemical diversity and showed acceptable average seed yield (3.11 t ha-¹), protein content (28.52%), and phenotypic performance.”
  - girdiler: “The grass pea varieties evaluated in this study exhibited substantial morphological and chemical diversity and showed acceptable average seed yield (3.11 t ha-¹), protein content (28.52%), and phenotypic performance.”

- **Sugar beet residue outperforms foliar nano-MoO₃ and proline under deficit irrigation in a soybean–faba bean rotation on calcareous soil** (2026, Plant and Soil; lisans: cc-by) — https://doi.org/10.1007/s11104-026-08974-x
  - verim: “SB₂₄ at 100% ETc produced the highest seed yield and soybean oil content (21.45%), whereas SB₂₄ at 75% ETc achieved the highest water productivity (0.56 and 0.32 kg m⁻ 3).”
  - ekonomik: “Conclusions SB₂₄ at 100% ETc was the most profitable option (BCR = 3.53 in faba bean; 2.32 in soybean), while SB₂₄ at 75% ETc is recommended as the most water-efficient strategy for newly reclaimed calcareous soils.”
  - girdiler: “Results SB₂₄ delivered the highest leaf and seed N, P, and K in both crops, while N-Mo₄₀₀ maximized leaf and seed Mo, raising soybean leaf Mo by ~ 89% above the deficit control.”
  - girdiler: “SB₂₄ at 100% ETc produced the highest seed yield and soybean oil content (21.45%), whereas SB₂₄ at 75% ETc achieved the highest water productivity (0.56 and 0.32 kg m⁻ 3).”

- **Assessment of Seed Viability Before and After Storage in Forage Pea (Pisum sativum L. var. arvense) Using Field and Laboratory Methods** (2025, Plants; lisans: cc-by) — https://doi.org/10.3390/plants14182872
  - girdiler: “Seeds were evaluated before and after a three-month storage period under two conditions: room temperature and cold storage (5 °C, 60% RH).”

- **Nitrogen Application and Seed Inoculation with Bradyrhizobium japonicum Bacteria Improved Yield and Quality Traits of Soybean [Glycine max (L.) Merrill] Grown a** (2024, Polish Journal of Environmental Studies; lisans: cc-by-nc) — https://doi.org/10.15244/pjoes/192372
  - verim: “The highest (3645 kg ha-1) and the lowest (3072 kg ha-1) grain yield was recorded for bacteria-inoculated and non-inoculated seeds, respectively.”
  - verim: “Similarly, N7 (3628 kg ha-1) and N0 (2791 kg ha-1) produced the highest and the lowest grain yield, respectively.”
  - verim: “Regression analysis revealed that 144 kg ha-1 pure N should be applied for the cultivation of the second crop soybean under the climatic conditions of Şanlıurfa, Türkiye, and seeds should be inoculated with B. japonicum for better yield and economic returns.”
  - ekonomik: “Regression analysis revealed that 144 kg ha-1 pure N should be applied for the cultivation of the second crop soybean under the climatic conditions of Şanlıurfa, Türkiye, and seeds should be inoculated with B. japonicum for better yield and economic returns.”

- **Yavru gökkuşağı alabalıkların beslenmesinde fındık küspesi ve zeolit kullanımının büyüme performansı, sindirim oranı ve besin kalitesi üzerine etkilerinin araşt** (2023, Balıkesir Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.25092/baunfbed.1192048
  - girdiler: “Sonuçlara göre, fındık küspesinin % 25 ve zeolitin % 6 oranında kullanıldığı rasyon ile beslenen yavru balıkların kontrol grubuna göre daha iyi büyüme gösterdikleri belirlenmiştir Yavru Gökkuşağı alabalıklarının diyetlerinde balık unu yerine fındık küspesi ve zeolit kullanımının büyüme, yem değerle…”

- **Stabilities of Some Local Pea Lines** (2022, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.15832/ankutbd.780664
  - girdiler: “The seeds of pea lines were sowed in 4 different locations in 2 sowing times.”
  - girdiler: “The average of varieties’ fresh seed yield was 693.8 kg da-1, Klein variety showed medium adaptation for all regions.”
  - girdiler: “The average of dry seed yield was 267.1 kg da-1 in the experiment, and Klein, Further, Green Pearl, and Lancet varieties were identified as stable varieties in the conclusion of stability analysis.”

- **Response and yield stability of canola (Brassica napus L.) genotypes to multi-environments using GGE biplot analysis** (2021, Bioagro; lisans: cc-by-nc-sa) — https://doi.org/10.51372/bioagro332.4
  - verim: “The variance analysis exhibited that genotypes, environments, and GEI explained 21.6, 21.7, and 25.7 % of the total sum of squares for seed yield, respectively.”
  - girdiler: “The variance analysis exhibited that genotypes, environments, and GEI explained 21.6, 21.7, and 25.7 % of the total sum of squares for seed yield, respectively.”

- **Determining the Yield and the Quality Paramaters for Some Local Pea (Pisum sativum L.) Varieties in Eastern Mediterranean Region** (2021, International journal of food science and agriculture; lisans: belirtilmemiş) — https://doi.org/10.26855/ijfsa.2021.09.002
  - verim: “According to the results of the analyses from this study, the highest and the lowest values are following, 273.6-142.2 kg/da for the yield, 57-38 days for the flowering time, 121.0-62.7 cm for the plant height, 28.4-15.1 gr for the 100-grain weight in the winter sowing conditions.”
  - girdiler: “This research was carried out to determine the seed yield and quality components of some pea genotypes under eastern mediterranean ecological conditions during 2015 and 2016 at East Mediterranean Agricultural Research Institute, Adana location.”

- **Determination of Pneumatic Conveying Characteristics of Canola** (2021, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.15832/ankutbd.794097
  - girdiler: “The lowest power consumption was achieved with the conveying of the canola at 6.36% moisture, 7.49 t/h material feed flow rate and 1150 rpm compressor speed.”

- **Effects of Applying Nitrogen on Yield of Silage Maize Grown after Forage Legumes** (2020, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.646221
  - verim: “However, narbon vetch affected all other yield components of silage maize except dry matter ratio more positively than the other legumes and increased the green yield by 30.3% compared yields achieved in control plots.”
  - girdiler: “In a 2-year study, it was determined how winter planting various forage legumes (Hungarian vetch, narbon vetch and forage pea) before applying nitrogen (0, 5, 10, 15 and 20 kg N da-1) affected the yield components of silage maize grown afterward.”
  - girdiler: “Later, applying nitrogen positively affected the green yields of silage maize by up to 15 kg N da-1.”

- **Effects of sunflower meal supplementation in the diet on productive performance, egg quality and gastrointestinal tract traits of laying hens** (2020, British Poultry Science; lisans: belirtilmemiş) — https://doi.org/10.1080/00071668.2020.1814202
  - girdiler: “The hens were fed either the control diet based on corn and SBM, which contained 30 g/kg crude fibre (CF) without SFM, or test diets containing 40 g more CF/kg from adding 47 g/kg SFM or 50 g more CF/kg from adding 97 g SFM/kg.”
  - girdiler: “Body weight (P < 0.05), egg production rate (P < 0.05), egg weight (P < 0.01) and egg mass (P < 0.01) linearly increased but feed conversion ratio linearly decreased (P < 0.01) with increasing SFM supplementation.”
  - girdiler: “Productive performance of laying hens improved with 40 or 50 g/kg more CF in feed, mostly from SFM supplementation.”
  - anlamlilik: “Body weight (P < 0.05), egg production rate (P < 0.05), egg weight (P < 0.01) and egg mass (P < 0.01) linearly increased but feed conversion ratio linearly decreased (P < 0.01) with increasing SFM supplementation.”

- **Influence of sunflower meal utilisation on growth performance and digestive tract traits of white strain pullets fed from 29 to 112 d of age** (2020, British Poultry Science; lisans: belirtilmemiş) — https://doi.org/10.1080/00071668.2020.1851353
  - girdiler: “The birds were fed a practical diet with a low level of crude fibre (CF; LF) or test diets containing a medium or high level of CF (MF and HF) by partial (50% to 75%) replacement of SBM with SFM.”
  - girdiler: “Accordingly, the grower diets contained 29, 40 and 51 g CF/kg, which corresponded to 31, 45 and 59 g CF/kg in developer diets.”
  - girdiler: “From 29 to 112 d of age, daily feed and energy intake linearly increased (P < 0.01) with SFM supplementation, but body weight gain and feed conversion ratios were comparable amongst the groups.4.”
  - girdiler: “Digestive organ size was not affected by the dietary treatments, but gizzard weight increased in pullets fed MF and HF diets (P < 0.01).”

- **The Preliminary Study on Effects of Pollinating Insects in Canola (Brassica napus L.) Production** (2020, Anadolu Ege Tarımsal Araştırma Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18615/anadolu.834983
  - verim: “It was determined that flowering period significantly shortened (5.8 days) in plots with bee compared with caged without bee, while seed number per pod (4.6), thousand seed weight (0.25 g), seed yield (1398 kg ha-1), oil yield (776 kg ha-1) and oil rate (1.24%) increased.”
  - girdiler: “It was determined that flowering period significantly shortened (5.8 days) in plots with bee compared with caged without bee, while seed number per pod (4.6), thousand seed weight (0.25 g), seed yield (1398 kg ha-1), oil yield (776 kg ha-1) and oil rate (1.24%) increased.”

- **THE EFFECT OF RHIZOBIUM INOCULATION AND NITROGEN APPLICATION ON VARIOUS AGRONOMICAL AND QUALITY CHARACTERISTICS OF PEANUT GROWN AS A MAIN CROP** (2020, Turkish Journal of Field Crops; lisans: belirtilmemiş) — https://doi.org/10.17557/tjfc.500031
  - verim: “As a result of study, the pod yield varied between 4702-6009 kg ha-1.”
  - verim: “The highest pod yield was obtained from 200 kg ha-1 (6009 kg ha-1) nitrogen and 200 kg ha-1 nitrogen + bacteria (6001 kg ha-1) applied plots.”
  - verim: “The lowest pod yield (4702 kg ha-1) was obtained from control plots (without N and B).”
  - verim: “Pod number per plant, pod weight per plant, 100 pod weight, protein, oil ratio and pod yield per ha were affected by the160 and 200 kg ha-1 nitrogen applications.”

- **Effects of the Feeds Containing Different Amounts of Hazelnut Meal, Soybean Meal, Fish Meal and Phytase on the Growth of Rainbow Trout (Oncorhynchus mykiss) Juv** (2019, Acta Aquatica Turcica; lisans: belirtilmemiş) — https://doi.org/10.22392/actaquatr.514764
  - verim: “Live weight gain, feed consumption, feed conversion ratio, specific growth ratio and the protein efficiency ratio of the trial groups were calculated as 52.8-64.3g, 64.1-72.1g/fish, 1.12-1.22, 1.42-1.6% and 1.79-2.0, respectively (P<0.05).”
  - girdiler: “This study aimed to examine the effects of six trial diets (containing different amounts of fish meal, hazelnut, and soybean meal protein, also without the enzyme phytase “0 FTU” and with “1000 FTU”) on the rainbow trout (Oncorhynchus mykiss) juveniles.”
  - girdiler: “Live weight gain, feed consumption, feed conversion ratio, specific growth ratio and the protein efficiency ratio of the trial groups were calculated as 52.8-64.3g, 64.1-72.1g/fish, 1.12-1.22, 1.42-1.6% and 1.79-2.0, respectively (P<0.05).”
  - girdiler: “The dietary factors did not produce a significant effect on the organ indexes, body chemical composition, digestibility ratios of diets in the fish (P>0.05).”

- **Japon Bıldırcınlarında (Coturnix coturnix japonica) Rasyona Fındık Küspesi İlavesinin Büyüme Performansı ve Karkas Özelliklerine Etkisi** (2019, DergiPark; lisans: belirtilmemiş) — https://openalex.org/W3012020230
  - girdiler: “A diet based on corn-soybean meal was prepared for the control group (0FK).”
  - girdiler: “Other groups consisted of diets (20FK, 40FK, 60FK and 80FK) substituted with hazelnut meal in amounts sufficient to provide 20, 40, 60 and 80% of the protein obtained from soybean meal.”
  - girdiler: “All diets were formulated as isonitrogenic (24% crude protein) and isocaloric (2900 kcal / kg metabolic energy) according to the nutrient requirements recommended for the growth period of Japanese quails.”
  - girdiler: “According to the study that, there was no statistically significant difference between the treatment groups in terms of mean body weight, average body weight gain, feed conversion ratio, carcass weight, carcass yield, thigh and breast weight and, crude protein level in excreta (P>0.05).”

- **Assessment of Micro and Macro Nutrients Contents in the Turkish Faba Bean Germplasm** (2018, “Agriculture for Life Life for Agriculture” Conference Proceedings; lisans: cc-by-nc-nd) — https://doi.org/10.2478/alife-2018-0011
  - girdiler: “Result of this study reflected higher level of diversity for studies nutrients; (N) (5.21-8.15 %), phosphorus (P) (0.1-0.98 %), potassium (K) (0.94-5.6 %), magnesium (mg) (0.32-0.42), calcium (Ca) (0.50-1.50), copper (Cu) (8.13-34.23 mg kg-1), zinc (Zn) (28.42-64.33 mg kg-1), iron (Fe) (44.86-128.5…”

- **Growth Performance, Body Composition, Haematological and Serum Parameters to Fish Meal Replacement by Soybean Meal and Cottonseed Meal in Russian Sturgeon (Acip** (2018, Journal of Limnology and Freshwater Fisheries Research; lisans: belirtilmemiş) — https://doi.org/10.17216/limnofish.460773
  - girdiler: “Five experimental diets were formulated to be isonitrogenous (49 % protein) and isolipidic (20 % lipid).”
  - girdiler: “Diets were prepared with graded levels (20 % and 40 %) of soybean (SM) and cottonseed (CM) meals as SM20, SM40, CM20, CM40 and a control diet (FM, only fish meal with no SM and CM inclusion).”
  - girdiler: “Sturgeon fed CM20 and CM40 diets displayed higher specific growth rate (SGR) and lower feed conversion ratio (FCR) when compared with fish fed SM40 and FM (P<0.05).”
  - anlamlilik: “Sturgeon fed CM20 and CM40 diets displayed higher specific growth rate (SGR) and lower feed conversion ratio (FCR) when compared with fish fed SM40 and FM (P<0.05).”

- **Samsun İlinde Değişik Nodozite Bakteri Kültürü İle Aşılamanın Sera ve Tarla Koşullarında Soya Fasulyesi (Glycine max L.) Verimine ve Azot Kapsamına Etkisi ve Yö** (2017, Türkiye Tarımsal Araştırmalar Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.19159/tutad.289147
  - girdiler: “According t o field experiments, all strains were found to be effective in terms of grain yield, grain nitrogen content and nitrogen values removed with the grain, while the most effective strains were determined to be TGAE.Sam.60 -c and TGAE.S.1809.”
  - uygulanabilirlik: “The use of TGAE.Sam.60-c and TGAE.S.1809 strains has been recommended for the areas of Samsun province where soybean farming is conducted.”

- **Bakla (Vicia faba L.)’da Farklı Ekim Sıklıklarının Yaprak Alanı ve Verim Unsurlarına Etkisi** (2016, Tarla Bitkileri Merkez Araştırma Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.21566/tarbitderg.280389
  - girdiler: “When there was no relationship between leaf area and other features at 25 cm row spacing, a positive correlation was determined between leaf area and stem diameter at 50 cm row spacing and also for 75 cm row spacing leaf area had a positive correlation with leaflet number and a negative correlation…”

- **THE CHANGE OF SOME PHYSICOCHEMICAL PROPERTIES DEPENDING ON THE SOWING TIMES IN LOCAL PEA GENOTYPES** (2015, Bulgarian Journal of Agricultural Science; lisans: cc-by-nc-sa) — https://openalex.org/W2551527279
  - girdiler: “Because dark-coloured genotypes darken the cooking water and their hard seed ratio (24.84%) and starch ratio (33.39%) are high, it was determined that they can be utilized as feed.”
  - girdiler: “It was determined that dark-coloured genotypes can evaluated as fodder, because they darken their cooking water, their high number of seed that not absorb water (24.84) and their high starch ratio (33.39%).”

- **Analysis of Effective Factors on Legumes Production in Terms of Sustainability in Turkey** (2015, Uluslararası Avrasya ekonomileri konferansı; lisans: belirtilmemiş) — https://doi.org/10.36880/c06.01405
  - verim: “On the other hand, while cereal production has increased by 6.1%, oil seed production has increased by 100.2%, legumes production has decreased by 28.8% in Turkey.”
  - girdiler: “On the other hand, while cereal production has increased by 6.1%, oil seed production has increased by 100.2%, legumes production has decreased by 28.8% in Turkey.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **51** yayın; 2010 sonrası 44, açık erişim 42. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Peas, natural resources for a sustainable future: a multifaceted review of nutritional, health, environmental, and market perspectives | Frontiers in Nutrition | cc-by | https://doi.org/10.3389/fnut.2025.1703760 |
| 2026 | Path and Correlation Analysis of Yield Its Components in Dry Pea (Pisum sativum L.) Lines Eastern Mediterranean, Türkiye | Black Sea Journal of Agriculture | belirtilmemiş | https://doi.org/10.47115/bsagriculture.1763403 |
| 2026 | First Comprehensive Study of Fusarium Oxysporum F. Sp. Pisi Races in Türkiye and Reactions of Some Pea Genotypes to the Most Prevalent Race | Journal of Plant Diseases and Protection | belirtilmemiş | https://doi.org/10.1007/s10343-026-01303-3 |
| 2026 | Evaluating some local grass pea (Lathyrus sativus L.) varieties under warm humid continental climate conditions for agricultural sustainabil | Frontiers in Plant Science | cc-by | https://doi.org/10.3389/fpls.2026.1750659 |
| 2026 | A multifaceted review of peas as natural resources for a sustainable future | UWL Repository (University of West London) | belirtilmemiş | https://openalex.org/W7161455775 |
| 2026 | Sugar beet residue outperforms foliar nano-MoO₃ and proline under deficit irrigation in a soybean–faba bean rotation on calcareous soil | Plant and Soil | cc-by | https://doi.org/10.1007/s11104-026-08974-x |
| 2026 | Carbon quantum dots and Bacillus subtilis effects on salt-stressed forage pea (Pisum sativum var. arvense) | Pedosphere | belirtilmemiş | https://doi.org/10.1016/j.pedsph.2026.12.001 |
| 2025 | Assessment of Seed Viability Before and After Storage in Forage Pea (Pisum sativum L. var. arvense) Using Field and Laboratory Methods | Plants | cc-by | https://doi.org/10.3390/plants14182872 |
| 2024 | Nitrogen Application and Seed Inoculation with Bradyrhizobium japonicum Bacteria Improved Yield and Quality Traits of Soybean [Glycine max ( | Polish Journal of Environmental Studies | cc-by-nc | https://doi.org/10.15244/pjoes/192372 |
| 2023 | Yavru gökkuşağı alabalıkların beslenmesinde fındık küspesi ve zeolit kullanımının büyüme performansı, sindirim oranı ve besin kalitesi üzeri | Balıkesir Üniversitesi Fen Bilimleri Enstitüsü Der | belirtilmemiş | https://doi.org/10.25092/baunfbed.1192048 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-1ce8374677e47dc1`, P1, puan 60): **Mısır silajı, KM en yüksek örnek: enerji: enerji değeri kaydı yok; protein: protein oranı kaydı yok** — konu `yem`, ürün `—`, kapsam Türkiye.

Arama: 25 kaynak × dil, 4 erişilemedi; 88 ham sonuç, 46 ilgili yayın, 24 yayında aday cümle, 10 yayında ölçülmüş etki; Türkiye adresli 4. Süre 187.3 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Kaba Yem Kaynağı Olarak Şerbetçi Otu (Humulus lupulus L.) (2021; Bilecik Şeyh Edebali Üniversitesi Fen Bilimleri Dergisi; TR; dil tr) — https://dergipark.org.tr/tr/pub/bseufbd/issue/70447/1027051
   - *oneri:* For this reason, alternative roughage sources should be included in the rations.
2. Optimal dairy feed input selection under alternative feeds availability and relative prices (2019; Information Processing in Agriculture; NL, OM, US; dil en) — https://doi.org/10.1016/j.inpa.2019.03.004
   - *olculmus_etki:* Furthermore, and on average, multiple meal feed scenarios provided 10% higher dietary crude protein contents compared to grain based feed scenarios (i.e.
   - *olculmus_etki:* Meanwhile, multiple meal feeding cost was 11% lower than that in the grain based feeding scenarios.
   - *olculmus_etki:* Additionally, the use of multiple meals reduces alfalfa dietary inclusion by 7% on dry matter basis.
3. Welding productivity improvement by novel high deposition dual wire gas metal arc welding technology (2026; Journal of Materials Research and Technology; NL; dil en) — https://doi.org/10.1016/j.jmrt.2026.11.223
   - *olculmus_etki:* Results demonstrate that a preheated secondary wire feeding ratio of 67% (2/3 of the primary wire speed during filling passes) ensures smooth wire entry and prevents solid-to-solid contact.
   - *olculmus_etki:* This optimized configuration yielded a 30% reduction in total welding time and a 30% decrease in total cumulative linear energy, preserving the low-heat-input regime characteristic of GMAW.
   - *nitel_etki:* However, current strategies to improve productivity, such as increasing wire feed speed or wire diameter, are limited by process stability and inherently result in higher heat input negatively affecting joint properties.
4. Sunflower Protein Concentrate as an Alternative to Soybean Meal in Broiler Diets: Effects on Growth Performance, Ileal Amino Acid Digestibility, and Intestinal Fermentation. (2026; Animals : an open access journal from MDPI; ülke bilgisi yok; dil en) — https://doi.org/10.3390/ani16223646
   - *olculmus_etki:* Increasing SBM replacement with SFC improved growth performance, with significant linear responses for body weight (BW), BW gain (BWG), and feed conversion ratio (FCR) over the 35-day experimental period ( p   p   p  < 0.05), indicating reduced proteolytic fermentation.
   - *olculmus_etki:* Despite higher feed costs with increasing SFC inclusion, SFC 2/3 provided the most favorable balance between performance and economic return.
   - *nitel_etki:* The combined biological and economic responses indicate that partial replacement, particularly around two-thirds of SBM protein, may provide a more favorable balance than complete replacement under the price conditions evaluated.
5. Uso de residuos citrícolas en la alimentación de bovinos y caprinos lecheros: revisión sistemática (2026; Ciencias Veterinarias y Producción Animal; MX; dil es) — https://doi.org/10.29059/cvpa.v4i1.49
   - *olculmus_etki:* En ganado bovino, la inclusión del 12.3% en MS en la dieta mejora la producción láctea diaria (38.0 kg/d.
   - *olculmus_etki:* En cabras la inclusión del 59.4% en MS mejora la producción de leche diaria (reportando hasta 2.01 kg/d).
6. Alimentos funcionales, una nueva alternativa de alimentación (2006; Orinoquia; ES; dil es) — https://doi.org/10.22579/20112629.194
   - *olculmus_etki:* El consecuente crecimiento en la producción, mercado y consumo de los alimentos funcionales crea nuevas alternativas económicas y empresariales, que para muchos países pueden constituir además de la generación de divisas, una excelente alternativa en la lucha por mejorar la nutrición y salud de sus 
   - *nitel_etki:* Resulta casi familiar encontrar actualmente en los supermercados de muchos países del mundo, alimentos que reducen el colesterol, ayudan a disminuir el peso corporal, evitan la osteoporosis, regulan la tensión arterial, o inclusive caramelos que evitan la caries dental.
   - *nitel_etki:* Foods that reduce cholesterol intake, help weight loss, avoid osteoporosis, regulate blood pressure and even candy that prevents dental cavities can habitually be found in many supermarkets around the world.
7. [ICT in the evaluation of the quality of medical care]. (2025; Revista medica del Instituto Mexicano del Seguro Social; ülke bilgisi yok; dil sp) — https://doi.org/10.5281/zenodo.14901762
   - *olculmus_etki:* The cost of the IP was 9.3 times higher than that of the VV.
   - *nitel_etki:* Background The Virtual Verification Application (VVA) was developed as an information and communication technology with the potential to support the formative aspect of evaluation, reduce costs, improve productivity, and provide results and feedback immediately.
   - *nitel_etki:* Conclusions The VVA and the IP evaluations have similar performance, with a significant reduction in costs.
8. <b>Fish by-product meal in diets for commercial laying hens (2017; Acta Scientiarum: Animal Sciences; BR; dil en) — https://doi.org/10.4025/actascianimsci.v39i3.34102
   - *olculmus_etki:* This study aimed to evaluate the increasing levels (0, 1, 2, 3 e 4%) of fish by-product meal in diets for laying hens on performance, egg quality and economic analysis.
   - *nitel_etki:* It can be concluded that fish by-product meal can be used in diets for hens as alternative feed, with better results in egg production, feed conversion, egg weight, yolk-albumen ratio and a reduction in feed cost and production cost.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=alternatif%20yem%20maliyet%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=alternatif%20yem%20maliyet%20azaltma), [HAL](https://hal.science/search/index/?q=alternatif%20yem%20maliyet%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=alternatif%20yem%20maliyet%20azaltma)
