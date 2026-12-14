# Pilot 17 — TAGEM araştırmaları

**Soru:** TAGEM ve bağlı araştırma enstitülerinin bilimsel yayınları hangi ürün ve konularda yoğunlaşıyor; açık erişim, lisans ve Türkiye için öncelikli araştırma açıkları neler?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-tagem-20261213T182149Z-be74af35` |
| İller | Konya, Adana, İzmir, Bursa, Samsun, Erzurum, Şanlıurfa — Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok) |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 47 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 7585 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 13, düzey {'B2': 7, 'B3': 6} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 339 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 13.4 sn / 209.9 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# TAGEM ve bağlı araştırma enstitülerinin bilimsel yayınları hangi ürün ve konularda yoğunlaşıyor; açık erişim, lisans ve Türkiye için öncelikli araştırma açıkları neler?

Görev: `pilot20-tagem-20261213T182149Z-be74af35` · iç analiz, yayın yok · 2026-12-13T18:21:49Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 9760 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 3547 ms |  |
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
| iklim | tamam | 791 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 24 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 86 ms | 19 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1198 ms | 5 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 873 ms | 238 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 8 ms | 33 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 300 ms | 7 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 11 | Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister. |
| thi | tamam | 260 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Adana | cotton | 2025 | 46.550 | Pamuk. Çırçırlanmamış (Kütlü): 466 Kg/Dekar |
| Adana | citrus | 2025 | 1.931.403 | Diğer Portakallar: 109 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 168 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 64 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 103 Kg/Meyve Veren Ağaç |
| İzmir | wheat | 2025 | 91.077 | Buğday. Durum Buğdayı Hariç: 375 Kg/Dekar |
| İzmir | maize | 2025 | 76.882 | Mısır: 814 Kg/Dekar |
| İzmir | cotton | 2025 | 129.768 | Pamuk. Çırçırlanmamış (Kütlü): 488 Kg/Dekar |
| İzmir | citrus | 2025 | 137.221 | Diğer Portakallar: 55 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 27 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 38 Kg/Meyve Veren Ağaç; Mandalina (Klemantin): 30 Kg/Meyve Veren Ağaç |
| Bursa | wheat | 2025 | 216.363 | Buğday. Durum Buğdayı Hariç: 404 Kg/Dekar |
| Bursa | maize | 2025 | 165.827 | Mısır: 914 Kg/Dekar |
| Bursa | cotton | 2023 | 6 | Pamuk. Çırçırlanmamış (Kütlü): 375 Kg/Dekar |
| Bursa | citrus | 2024 | 0 | Limon Ve Misket Limonu: 0 Kg/Meyve Veren Ağaç |
| Samsun | wheat | 2025 | 304.535 | Buğday. Durum Buğdayı Hariç: 327 Kg/Dekar |
| Samsun | maize | 2025 | 28.664 | Mısır: 375 Kg/Dekar |
| Samsun | citrus | 2009 | 0 | Limon Ve Misket Limonu: 0 Kg/Meyve Veren Ağaç; Mandalina (King): 0 Kg/Meyve Veren Ağaç; Mandalina (Satsuma): 0 Kg/Meyve Veren Ağaç; Portakal (Washington): 0 Kg/Meyve Veren Ağaç |
| Erzurum | wheat | 2025 | 212.488 | Buğday. Durum Buğdayı Hariç: 223 Kg/Dekar |
| Erzurum | maize | 2025 | 302 | Mısır: 188 Kg/Dekar |
| Şanlıurfa | wheat | 2025 | 519.328 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |
| Şanlıurfa | maize | 2025 | 1.108.056 | Mısır: 816 Kg/Dekar |
| Şanlıurfa | cotton | 2025 | 807.082 | Pamuk. Çırçırlanmamış (Kütlü): 476 Kg/Dekar |
| Şanlıurfa | citrus | 2004 | 0 | Limon Ve Misket Limonu: 0 Kg/Meyve Veren Ağaç |

## Üretim, alan ve ağaç varlığı (TAGEM/TOB SPB; her kaydın en son yılı)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 2.6866e+06 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 731831 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Veren Yaşta; Birim: adet | 2023 | 1.01693e+06 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Vermeyen Yaşta; Birim: adet | 2023 | 130086 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 1.66967e+06 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 601745 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 9.21393e+06 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 3.2275e+06 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 6.0827e+06 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| Adana/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 3.71189e+06 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| Adana/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 124729 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| Adana/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 235 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Adana/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 631276 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Adana/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 44158 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| Adana/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 232 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Adana/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 235426 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Adana/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 80571 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| Adana/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 237.1 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Adana/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 395850 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Adana/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 333358 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| Adana/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 437 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Adana/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 1.32317e+06 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Adana/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 247156 (Alan) | turuncgil SPB, EK 4.15, PDF s.284 |
| Adana/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 152 (Verim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Adana/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 921667 (Üretim) | turuncgil SPB, EK 4.15, PDF s.284 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 8846 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 1112 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Veren Yaşta; Birim: adet | 2023 | 7272 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Vermeyen Yaşta; Birim: adet | 2023 | 675 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 1574 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 437 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 1.75104e+06 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 50520 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 8733 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| İzmir/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 4560 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| İzmir/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 245 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| İzmir/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 61 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| İzmir/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 539 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| İzmir/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 198 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| İzmir/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 64 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| İzmir/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 467 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| İzmir/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 47 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| İzmir/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 45.7 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| İzmir/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 72 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| İzmir/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 47024 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| İzmir/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 159 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| İzmir/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 167297 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| İzmir/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 269 (Alan) | turuncgil SPB, EK 4.15, PDF s.284 |
| İzmir/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 31 (Verim) | turuncgil SPB, EK 4.15, PDF s.284 |
| İzmir/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 267 (Üretim) | turuncgil SPB, EK 4.15, PDF s.284 |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Konya / maize: ekim 01-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Adana / cotton: ekim 11-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- İzmir / maize: ekim 01-04, son don en geç 17/03 → hic_bir_yil_sonrasinda_don_yok
- İzmir / cotton: ekim 11-04, son don en geç 17/03 → hic_bir_yil_sonrasinda_don_yok
- Bursa / maize: ekim 01-05, son don en geç 25/04 → hic_bir_yil_sonrasinda_don_yok
- Bursa / cotton: ekim 11-04, son don en geç 25/04 → bazi_yillarda_sonrasinda_don
- Samsun / maize: ekim 11-05, son don en geç 11/04 → hic_bir_yil_sonrasinda_don_yok
- Erzurum / maize: ekim 11-05, son don en geç 22/06 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / maize: ekim 01-04, son don en geç 05/04 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / cotton: ekim 01-05, son don en geç 05/04 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410; mısır (dane): 628; mısır (silajlık): 358; narenciye: 741; pamuk: 763 | 0.98 (2024) |
| Bursa | 1085.0 | 2015-2025 | — | 0.77 (2024) |
| Erzurum | 1000.0 | 2015-2025 | buğday: 447; mısır (dane): 509; mısır (silajlık): 470 | 0.53 (2024) |
| İzmir | 1358.0 | 2015-2025 | buğday: 407; mısır (dane): 714; mısır (silajlık): 599; narenciye: 792 | 0.76 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518; mısır (dane): 692; mısır (silajlık): 597 | 0.56 (2024) |
| Samsun | 998.0 | 2015-2025 | buğday: 383; mısır (dane): 475; mısır (silajlık): 431 | 0.66 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | buğday: 363; mısır (dane): 919; mısır (silajlık): 769; pamuk: 933 | 1.0091 (2024) |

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
| Türkiye/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2023 | 5.33 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Washington Novel Portakal [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2023 | 6.11 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Diğer Portakallar [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2023 | 6.49 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Mandarin (satsuma) [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2023 | 5.55 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Diğer Mandarinler [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2023 | 7.36 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Altıntop [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2023 | 7.91 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.3]; Pazar: Üretici fiyatı (ülkeler karşılaştırması); Para_birimi: ABD doları; Birim: $/ton | 2022 | 223.7 (Fiyat) | turuncgil SPB, EK 2.3, PDF s.209 |
| Türkiye/citrus | Ürün: Yafa Portakal [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2022 | 3.12 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Klemantin (Mandarin) [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2022 | 3.97 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: King (Mandarin) [TAGEM Turunçgil SPB EK 2.34]; Pazar: Çiftçi eline geçen fiyat (Türkiye); Para_birimi: TL; Birim: TL/kg | 2022 | 3.92 (Fiyat) | turuncgil SPB, EK 2.34, PDF s.240 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.3]; Pazar: Üretici fiyatı (ülkeler karşılaştırması); Para_birimi: ABD doları; Birim: $/ton | 2022 | 321.4 (Fiyat) | turuncgil SPB, EK 3.3, PDF s.244 |
| Türkiye/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.3]; Pazar: Üretici fiyatı (ülkeler karşılaştırması); Para_birimi: ABD doları; Birim: $/ton | 2022 | 353.7 (Fiyat) | turuncgil SPB, EK 4.3, PDF s.272 |
| Türkiye/citrus | Ürün: Altıntop [TAGEM Turunçgil SPB EK 5.3]; Pazar: Üretici fiyatı (ülkeler karşılaştırması); Para_birimi: ABD doları; Birim: $/ton | 2022 | 309.8 (Fiyat) | turuncgil SPB, EK 5.3, PDF s.296 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| maize | Maize | 2026-10 | 14.45 | 11.06–14.45 (2025-11–2026-10) | 11.04 | TL/kg |
| cotton | Cotton (not ginned) | 2026-10 | 36.92 | 27.17–36.92 (2025-11–2026-10) | 28.28 | TL/kg |
| citrus | Grapefruits | 2026-10 | 10.18 | 9.78–30.11 (2024-11–2026-10) | 30.11 | TL/kg |
| citrus | Lemons and limes | 2026-10 | 9.57 | 8.43–51.91 (2025-01–2026-10) | 30.76 | TL/kg |
| citrus | Mandarins | 2026-10 | 8.05 | 6.51–19.53 (2024-02–2026-10) | 13.1 | TL/kg |
| citrus | Oranges | 2026-04 | 17.94 | 13.25–20.66 (2024-11–2026-04) | 19.12 | TL/kg |
| dairy | Raw milk from dairy cattle (exclude buffalo) | 2026-10 | 25.83 | 18.58–25.83 (2025-11–2026-10) | 17.77 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / cotton: işlem görmüş fiyat 3; hal bülteninde yok; Kütlü Pamuk (40 Rand. Makine Toplama) 38.0–39.5 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. 1B (51-52R) 93.0–94.0 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. Eks.(41R) 94.0–95.0 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Adana / maize: işlem görmüş fiyat 2; hal bülteninde yok; Mısır (1.Sınıf Serbest Piyasa Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09); Mısır (1.Sınıf TÜRİB Ort. Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Bursa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bursa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / cotton: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / cotton: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (339)

- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- don / cotton / Konya: don–ekim karşılaştırması bu ürün için yok
- don / cotton / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / cotton / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Konya: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Adana: don–ekim karşılaştırması bu ürün için yok
- don / citrus / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Konya: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Adana: don–ekim karşılaştırması bu ürün için yok
- don / dairy / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / dairy / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / cotton / Konya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / citrus / Konya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / İzmir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / cotton / İzmir: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Bursa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / maize / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / cotton / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / citrus / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Samsun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / cotton / Samsun: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / citrus / Samsun: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Erzurum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / cotton / Erzurum: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / citrus / Erzurum: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / citrus / Şanlıurfa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- uretim / cotton / Konya: MEDAS'ta kayıt yok
- uretim / citrus / Konya: MEDAS'ta kayıt yok
- uretim / cotton / Samsun: MEDAS'ta kayıt yok
- uretim / cotton / Erzurum: MEDAS'ta kayıt yok
- uretim / citrus / Erzurum: MEDAS'ta kayıt yok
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
- ekonomi / cotton / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Konya: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / maize / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Adana: İşçilik: miktarın dönemi belgede yok
- ekonomi / cotton / Adana: Sulama: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Adana: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / maize / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cotton / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / İzmir: Kira: fiyat başka bir ile ait
- ekonomi / citrus / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / İzmir: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / maize / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Bursa: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Bursa: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / maize / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Samsun: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Samsun: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / maize / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Erzurum: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Erzurum: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / maize / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / dairy / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / dairy / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / maize / Konya: işlem görmüş borsa fiyatı yok
- pazar / cotton / Konya: işlem görmüş borsa fiyatı yok
- pazar / citrus / Konya: işlem görmüş borsa fiyatı yok
- pazar / dairy / Konya: işlem görmüş borsa fiyatı yok
- pazar / citrus / Adana: işlem görmüş borsa fiyatı yok
- pazar / dairy / Adana: işlem görmüş borsa fiyatı yok
- pazar / wheat / İzmir: işlem görmüş borsa fiyatı yok
- pazar / maize / İzmir: işlem görmüş borsa fiyatı yok
- pazar / cotton / İzmir: işlem görmüş borsa fiyatı yok
- pazar / citrus / İzmir: işlem görmüş borsa fiyatı yok
- pazar / dairy / İzmir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bursa: işlem görmüş borsa fiyatı yok
- pazar / maize / Bursa: işlem görmüş borsa fiyatı yok
- pazar / cotton / Bursa: işlem görmüş borsa fiyatı yok
- pazar / citrus / Bursa: işlem görmüş borsa fiyatı yok
- pazar / dairy / Bursa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Samsun: işlem görmüş borsa fiyatı yok
- pazar / maize / Samsun: işlem görmüş borsa fiyatı yok
- pazar / cotton / Samsun: işlem görmüş borsa fiyatı yok
- pazar / citrus / Samsun: işlem görmüş borsa fiyatı yok
- pazar / dairy / Samsun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / maize / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / cotton / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / citrus / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / dairy / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / maize / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / cotton / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / citrus / Şanlıurfa: işlem görmüş borsa fiyatı yok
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
- yem / citrus / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / cotton / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13106.1–17123.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Konya/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/cotton**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12661.22–17204.72 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/citrus**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Adana/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9002.84–11762.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **İzmir/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13258.96–18016.96 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **İzmir/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **İzmir/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10108.84–13207.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bursa/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10188.75–13845.0 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bursa/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — dekardaki ağaç sayısı kaynağı yok.
- **Bursa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4147.5–5418.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Samsun/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — dekardaki ağaç sayısı kaynağı yok.
- **Samsun/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2079.28–2716.6 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Erzurum/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9024.96–11791.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12932.92–17573.92 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — dekardaki ağaç sayısı kaynağı yok.
- **Şanlıurfa/dairy**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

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
| Konya | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Konya | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Konya | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Konya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Konya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Konya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Konya | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Adana | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Adana | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Adana | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Adana | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Adana | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| İzmir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İzmir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İzmir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İzmir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| İzmir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| İzmir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| İzmir | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| İzmir | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| İzmir | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| İzmir | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| İzmir | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| İzmir | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| İzmir | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Bursa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bursa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bursa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bursa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bursa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bursa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bursa | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Bursa | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Bursa | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Bursa | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Bursa | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Bursa | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Bursa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Samsun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Samsun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Samsun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Samsun | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Samsun | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Samsun | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Samsun | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Samsun | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Samsun | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Samsun | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Samsun | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Samsun | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Samsun | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Erzurum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzurum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzurum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzurum | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Erzurum | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Erzurum | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Erzurum | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Erzurum | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Erzurum | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Erzurum | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Erzurum | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Erzurum | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Erzurum | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |
| Şanlıurfa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şanlıurfa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şanlıurfa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şanlıurfa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Şanlıurfa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Şanlıurfa | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Şanlıurfa | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Şanlıurfa | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Şanlıurfa | dairy | — | — | bitkisel üretim desteği hayvansal ürüne uygulanmaz |

## Bilimsel kanıt

Eşleşen kayıt 13; düzey {'B2': 7, 'B3': 6}; bulgu metni okunmamış 13. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir).
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/dairy: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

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
- tzob-2021-11:01 (maliyet_kaynagi) — https://www.tzob.org.tr/kasim-ayi-uretici-market-fiyatlari-artan-girdi-maliyetleri-ve-ihracatta-yasanan-sorunlar/ · adres_var_ozet_yok
- bolat-2023-adana-pamuk:02 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- tzob-2021-11:02 (maliyet_kaynagi) — https://www.tzob.org.tr/kasim-ayi-uretici-market-fiyatlari-artan-girdi-maliyetleri-ve-ihracatta-yasanan-sorunlar/ · adres_var_ozet_yok
- bolat-2023-adana-pamuk:03 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:24 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:25 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:22 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:23 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:19 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- kadirli-2023-pamuk:20 (maliyet_kaynagi) — https://kadirliubfd.com/index.php/kubfd/article/view/69 · adres_var_ozet_yok
- tzob-2022-01:03 (maliyet_kaynagi) — https://www.tzob.org.tr/tzob-genel-baskani-bayraktar-2021-yilini-degerlendirdi-ve-2022-beklentilerini-acikladi/ · adres_var_ozet_yok
- tzob-2022-01:04 (maliyet_kaynagi) — https://www.tzob.org.tr/tzob-genel-baskani-bayraktar-2021-yilini-degerlendirdi-ve-2022-beklentilerini-acikladi/ · adres_var_ozet_yok
- epdk-petrol-2021:01 (maliyet_kaynagi) — https://www.epdk.gov.tr/Detay/DownloadDocument?id=ILaKljYWr0Y= · adres_var_ozet_yok
- epdk-petrol-2021:02 (maliyet_kaynagi) — https://www.epdk.gov.tr/Detay/DownloadDocument?id=ILaKljYWr0Y= · adres_var_ozet_yok
- candemir-2025-adana-mandarin:06 (maliyet_kaynagi) — https://doi.org/10.24925/turjaf.v13i5.1292-1298.7635 · adres_var_ozet_yok
- tuik-sdmx-isgucu-illere-gore:TR621:2021:e (maliyet_kaynagi) — https://nsiws.tuik.gov.tr/rest/data/DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2/all?startPeriod=2019 · adres_var_ozet_yok
- tuik-sdmx-isgucu-illere-gore:TR621:2022:e (maliyet_kaynagi) — https://nsiws.tuik.gov.tr/rest/data/DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2/all?startPeriod=2019 · adres_var_ozet_yok
- tuik-sdmx-isgucu-illere-gore:TR621:2021:k (maliyet_kaynagi) — https://nsiws.tuik.gov.tr/rest/data/DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2/all?startPeriod=2019 · adres_var_ozet_yok
- tuik-sdmx-isgucu-illere-gore:TR621:2022:k (maliyet_kaynagi) — https://nsiws.tuik.gov.tr/rest/data/DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2/all?startPeriod=2019 · adres_var_ozet_yok
- candemir-2025-adana-mandarin:01 (maliyet_kaynagi) — https://doi.org/10.24925/turjaf.v13i5.1292-1298.7635 · adres_var_ozet_yok
- tzob-2022-01:05 (maliyet_kaynagi) — https://www.tzob.org.tr/tzob-genel-baskani-bayraktar-2021-yilini-degerlendirdi-ve-2022-beklentilerini-acikladi/ · adres_var_ozet_yok
- candemir-2025-adana-mandarin:07 (maliyet_kaynagi) — https://doi.org/10.24925/turjaf.v13i5.1292-1298.7635 · adres_var_ozet_yok
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- Adana Ticaret Borsası (borsa_bulteni, 2026-12-09) — https://adanatb.org.tr/wp-content/uploads/2026/12/09122026.pdf · sha256 d820a61c4bb8 · izlenebilir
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

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 26, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review** (2026, Computers and Electronics in Agriculture; lisans: cc-by) — https://doi.org/10.1016/j.compag.2025.111378
  - ekonomik: “The estimated cost of surveying a hectare with PSS oscillates between 15.5€/ha and 130€/ha, according to research data, whereas our company survey resulted in an interval between 142 and 362€/ha.”

- **Multivariate analysis of wild Prunus × keredjensis (Browicz) A.E.Murray based on morphological and pomological characterizations** (2026, Scientific Reports; lisans: cc-by-nc-nd) — https://doi.org/10.1038/s41598-025-34349-w
  - anlamlilik: “One-way analysis of variance (ANOVA) revealed highly significant differences among accessions (p < 0.05), with coefficients of variation (CV) ranging from 10.28% (exocarp thickness) to 291.36% (petal apex notching).”
  - anlamlilik: “Multiple regression analysis (MRA) identified kernel length (β = 0.49, p < 0.001), kernel width (β = 0.31, p < 0.001), and stigma length (β = 0.22, p < 0.001) as the most influential predictors of kernel weight.”

- **Path and Correlation Analysis of Yield Its Components in Dry Pea (Pisum sativum L.) Lines Eastern Mediterranean, Türkiye** (2026, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1763403
  - girdiler: “According to the results of the path analysis in the study, the highest negative and direct effect on yield was found to be through 100-seed weight (-0.217), while the highest positive and direct effect was through plant height (+0.063).”
  - anlamlilik: “The interaction effect between year and genotype (Variety*Year) was found to be statistically non-significant (P=0.9993), indicating that genotype responses were consistent across years.”

- **Genomic Characterisation and In Vivo Therapeutic Evaluation of the Novel Phage Lp ACM616_1 Targeting Lactococcus petauri** (2026, Journal of Fish Diseases; lisans: belirtilmemiş) — https://doi.org/10.1111/jfd.70124
  - verim: “In contrast, oral delivery via feed was found to be ineffective, yielding a survival rate of 42%.”
  - girdiler: “In contrast, oral delivery via feed was found to be ineffective, yielding a survival rate of 42%.”

- **Emergence of Severe Stemphylium Leaf Blight on Leek (Allium porrum) During Seed Production in Türkiye** (2026, Journal of Phytopathology; lisans: belirtilmemiş) — https://doi.org/10.1111/jph.70248
  - verim: “The disease occurred in early summer 2025 during the second year of a biennial seed production cycle, where incidence reached 50%–75%.”
  - girdiler: “The disease occurred in early summer 2025 during the second year of a biennial seed production cycle, where incidence reached 50%–75%.”
  - girdiler: “The extended cultivation period characteristic of seed production (12–18 months) likely served as a key epidemiological driver, enabling pathogen overwintering and extensive inoculum accumulation, in contrast to the shorter cropping period of annual vegetable production systems.”

- **The Selection of Superior Late‐Leafing Walnut (Juglans regia L.) Trees Among Seedling‐Originated Genotypes With Morphological and Pomological Evaluations** (2026, New Zealand Journal of Crop and Horticultural Science; lisans: belirtilmemiş) — https://doi.org/10.1002/nzc2.70102
  - girdiler: “This study was conducted to identify and characterize superior late‐leafing genotypes among 240 seedling‐originated walnut trees.”

- **Morphological characterization of Calotropis procera (Aiton) W.T. Aiton, a neglected medicinal plant** (2026, PLoS ONE; lisans: cc-by) — https://doi.org/10.1371/journal.pone.0341425
  - girdiler: “Notably, accessions such as 'Dargas-10' (100-seed weight: 2.40 g), 'Rask-8' (seed hair length: 30.19 mm), and 'Pishin-8,' distinguished by its exceptional leaf dimensions (mature leaf width: 139.20 mm), were identified as potential candidates for breeding.”
  - girdiler: “The remarkable leaf size of 'Pishin-8' suggests a high level of photosynthetic efficiency, which could enhance biomass production, further contributing to the ecological and agronomic value of this accession due to its exceptional seed characteristics.”
  - anlamlilik: “Multiple regression analysis revealed a strong positive correlation between fruit weight and fruit length (β = 0.73, p ≤ 0.00).”
  - anlamlilik: “A trade-off was observed between flower number and fruit weight (β = -0.32, p ≤ 0.00).”

## TAGEM yayın analizi (OpenAlex künyesi, `scripts/tob_openalex.py` → `config/tob_openalex.json`)

TAGEM grubundaki 10 OpenAlex kurumunun benzersiz yayını: **3455** (Bakanlık ve bağlı kuruluşların tümü: 7585). Künye sayımıdır; bulgu metni okunmadı.

| Kurum | OpenAlex | Künyede yayın |
|---|---|---|
| Tarımsal Araştırmalar ve Politikalar Genel Müdürlüğü | I4210105427 | 691 |
| Plant Protection Central Research Institute | I4405262793 | 544 |
| Su Ürünleri Merkez Araştırma Enstitüsü | I4405255127 | 527 |
| Black Sea Agricultural Research Institute | I4405253952 | 459 |
| Atatürk Bahçe Kültürleri Merkez Araştırma Enstitüsü | I4405272623 | 339 |
| Aegean Agricultural Research Institute | I4405263252 | 295 |
| Alata Bahçe Kültürleri̇ Araştirma Ensti̇tüsü Müdürlüğü | I4405257798 | 279 |
| Doğu Akdeniz Geçit Kuşağı Tarımsal Araştırma Enstitüsü | I4405258191 | 226 |
| Gıda ve Yem Kontrol Merkez Araştırma Enstitüsü Müdürlüğü | I4405290913 | 135 |
| Koyunculuk Araştırma Enstitüsü Müdürlüğü | I4405259273 | 135 |

Ana konu (OpenAlex birincil konu), ilk 15:

| Konu | Yayın |
|---|---|
| Plant Pathogens and Fungal Diseases | 99 |
| Genetics and Plant Breeding | 96 |
| Plant Physiology and Cultivation Studies | 90 |
| Wheat and Barley Genetics and Pathology | 84 |
| Marine and fisheries research | 83 |
| Genetic diversity and population structure | 77 |
| Plant Virus Research Studies | 76 |
| Aquaculture Nutrition and Growth | 75 |
| Genetic and phenotypic traits in livestock | 72 |
| Hemiptera Insect Studies | 64 |
| Insect Pest Control Strategies | 63 |
| Postharvest Quality and Shelf Life Management | 62 |
| Irrigation Practices and Water Management | 61 |
| Nematode management and characterization studies | 52 |
| Fish Biology and Ecology Studies | 47 |

Beş yıllık dönem:

| Dönem | Yayın |
|---|---|
| 1980-1984 | 2 |
| 1985-1989 | 1 |
| 1990-1994 | 6 |
| 1995-1999 | 10 |
| 2000-2004 | 41 |
| 2005-2009 | 137 |
| 2010-2014 | 302 |
| 2015-2019 | 832 |
| 2020-2024 | 1405 |
| 2025-2029 | 716 |

Erişim ve lisans:

| Durum | Yayın |
|---|---|
| CC lisanslı | 1321 |
| açık erişim, CC dışı/lisans belirtilmemiş (yalnız bilgi) | 1319 |
| kapalı (yalnız künye ve özet) | 815 |

Açık PDF adresi olan: 2182. Bunlar sunucuda `tob_belge` kuyruğundadır (CC önce, döngü başına 4 belge).

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Gam Arabik Uygulamasının ‘Owari Satsuma’ Mandarin Çeşidinin Soğukta Muhafazası Üzerine Etkisi | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğ | cc-by | https://doi.org/10.18016/ksutarimdoga.vi.1722368 |
| 2026 | Field-level evaluation of honey bee exposure and risk from pesticides used in maize production | Environmental Monitoring and Assessment | cc-by | https://doi.org/10.1007/s10661-026-15482-z |
| 2026 | Fusarium culmorum ve Fusarium graminearum başak yanıklığı hastalıklarına karşı Türkiye’de tescil edilmiş bazı arpa (Hordeum vulgare L.) çeşi | Bitki Koruma Bülteni | belirtilmemiş | https://doi.org/10.16955/bitkorb.1619789 |
| 2026 | Artificial intelligence-based modeling for accurate leaf area estimation in olive (Olea europaea L.) cultivars | PLoS ONE | cc-by | https://doi.org/10.1371/journal.pone.0339865 |
| 2026 | Genetic structure, species boundaries, and evidence of hybridization in Turkish brown trout populations | Hydrobiologia | cc-by | https://doi.org/10.1007/s10750-025-06101-y |
| 2026 | Mass multiplication of Funneliformis mosseae and Acaulospora laevis using oilseed agro-industrial meals with cereal hosts | 3 Biotech | belirtilmemiş | https://doi.org/10.1007/s13205-025-04680-0 |
| 2026 | Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review | Computers and Electronics in Agriculture | cc-by | https://doi.org/10.1016/j.compag.2025.111378 |
| 2026 | Unveiling the antimicrobial potential of essential oils from medicinal and aromatic plants against foodborne pathogens | Pamukkale University Journal of Engineering Scienc | cc-by-nc | https://doi.org/10.65206/pajes.84738 |
| 2026 | Analyzing Mediterranean fruit fly Ceratitis capitata (Wiedemann) (Diptera: Tephrididae) dispersal from South to Northward in Türkiye | Phytoparasitica | cc-by | https://doi.org/10.1007/s12600-025-01350-y |
| 2026 | Morpho-pomological, chemical, and nutritional characterizations of fig (Ficus carica L.) genotypes under semi-arid conditions in Western Ind | Cogent Food & Agriculture | cc-by | https://doi.org/10.1080/23311932.2025.2610022 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `pilot20-17-konu`, —, puan None): **TAGEM araştırmaları** — konu `bilim`, ürün `—`, kapsam Türkiye.

Arama: 25 kaynak × dil, 3 erişilemedi; 88 ham sonuç, 51 ilgili yayın, 31 yayında aday cümle, 11 yayında ölçülmüş etki; Türkiye adresli 1. Süre 180.7 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. İlk Atama Branşı Sınıf Öğretmenliği Olan Alan Dışı Eğitim Fakültesi Mezunlarının Öğretmenliğe Yönelik Motivasyonları, Karşılaştıkları Sorunlar ve Mesleki Deneyimleri (2025; Upues Journal; TR; dil tr) — https://doi.org/10.64087/upues.2025.14
   - *oneri:* Önerilen stratejiler arasında, öğretmen adaylarına yönelik özel olarak tasarlanmış yoğun pedagojik formasyon programlarının uygulanması, yeni atanmış öğretmenler için mentorluk sistemlerinin kurulması ve öğretmenlerin mesleki gelişimlerini sürekli destekleyecek eğitimlerin düzenlenmesi bulunmaktadır
2. Conservation agriculture for closing maize yield gap and enhancing climate resilience in semi-arid Eastern Rwanda (2025; Farming System; NL; dil en) — https://doi.org/10.1016/j.farsys.2025.100151
   - *olculmus_etki:* However, national maize yields (1.52 ​t ​ha−1) remain significantly lower than the global (5.88 ​t ​ha−1) and African (2.27 ​t ​ha−1) averages, posing a challenge to food security and economic growth.
   - *olculmus_etki:* This study evaluates the agronomic and economic performance of CA compared to conventional tillage (CT) using survey data from 222 farms in the Kirehe district.
   - *olculmus_etki:* Results show that CA farmers incurred higher total production costs (p ​< ​0.001), particularly for fertilizers, seeds, weeding, and irrigation, while CT farmers had significantly higher land preparation costs (p ​< ​0.001).
3. Closing yield gaps in oil palm production systems in Ghana through Best Management Practices (2020; European Journal of Agronomy; GB, GH, NL, US; dil en) — https://doi.org/10.1016/j.eja.2020.126011
   - *olculmus_etki:* We evaluated short-term (≤1 year) yield increases with 'yield taking' (improved crop recovery), and long-term increases (>1 year) with 'yield making' (better agronomy) practices and identified the factors that contributed most to yield improvements.
   - *olculmus_etki:* Average fruit bunch yield increases with BMP were 2.1 t ha−1 (+19%) and 4.7 t ha−1 (+89%) with yield taking and 4.7 t ha−1 (+36%) and 7.6 t ha−1 (+76%) with yield making at plantations and smallholder farms respectively.
   - *olculmus_etki:* Increasing yields to 21.0 t ha−1 on land already planted to oil palm, can increase national fruit bunch production from 2.5 Mt to 6.9 Mt, sparing 600,000 ha of land.
4. Incremento del potencial de rendimiento (2012; Revista de la Facultad de Agronomía; CO; dil es) — https://saber.ucv.ve/ojs/index.php/rev_agro/article/view/15061
   - *olculmus_etki:* La inversión de recursos en el mejoramiento del rendimiento potencial debe ser analizada en relación con la inversión en el mejoramiento del manejo agronómico del cultivo, pues la mayoría de los productores alcanzan menos del 60% del potencial genético de la variedad y del clima en un determinado si
   - *olculmus_etki:* Según los mismos autores, esto significa que existe una brecha en el rendimiento de aproximadamente 35 a 40% que podría cerrarse con mejores prácticas de manejo agronómico.
   - *olculmus_etki:* Entretanto, suponiendo que con el mejoramiento se pueden alcanzar unas 12 toneladas de rendimiento potencial, esto significaría un 20% de oportunidad para aumentar la producción.
5. Beyond soil quality mapping: integrating fertility indices and TOPSIS for sustainable land management in arid areas (2026; Frontiers in Sustainable Food Systems; CH; dil en) — https://doi.org/10.3389/fsufs.2026.1930186
   - *olculmus_etki:* The recently cultivated soils exhibit a somewhat coarser texture compared to the older cultivated soils, with a correspondingly lower fine-fraction content: mean sand, silt and clay percentages of 67.7, 12.5 and 19.7%.
   - *olculmus_etki:* Old cultivated soils, by contrast, benefit from higher organic carbon (up to 1.46%), lower salinity (below 4 dS/m), and a more balanced ESP, which together produce their higher aggregate stability and SQI values.
   - *olculmus_etki:* Upstream dam construction and increasingly erratic precipitation are projected to reduce Nile discharge and to raise irrigation demand for major crops such as wheat by roughly 15%, even as groundwater in hyper-arid regions continues to be depleted; Upper Egypt is especially exposed to intensifying d
6. Exploiting Co-Benefits of Increased Rice Production and Reduced Greenhouse Gas Emission through Optimized Crop and Soil Management. (2015; PLoS ONE; US; dil en) — https://doi.org/10.1371/journal.pone.0140023
   - *olculmus_etki:* Extrapolating from our farm data, this strategy could increase rice production in China by 18%, which would meet the demand for direct human consumption of rice by 2030.
   - *olculmus_etki:* It would also reduce fertilizer nitrogen consumption by 22% and decrease CO2-equivalent emissions during the rice growing period by 7% compared with current farming practice continues.
   - *nitel_etki:* Advances in nitrogen, water and crop management (Best Management Practices-BMPs) helped closing existing yield gaps and resulted in a substantial reduction in CO2-equivalent emission of rice farming despite a tradeoff of increase N2O emission.
7. Farklı Sulama Uygulamaları ile Farklı Ekim Yöntemlerinin Çeltikte Verim, Büyüme Parametrelerine Etkisi (2024; Turkish Journal of Agriculture - Food Science and Technology; ülke bilgisi yok; dil —) — https://doi.org/10.24925/turjaf.v12is3.2734-2741.7180
   - *olculmus_etki:* Tane verimi açısından su uygulamasında geleneksel sulama ile alternatif ıslatma kurutma sulama yöntemi arasında %25 oranında tane verimin azaldığı tespit edilmiştir.
   - *nitel_etki:* Küresel ölçekte su kaynakları hızla azalmaktadır ve çeltik üretiminde ihtiyaç duyulan toplam sulama suyu miktarı; kullanılan çeltik çeşidi, toprağın özellikleri ve ekim yöntemleri gibi çeşitli faktörlere göre farklılık göstermektedir.
8. Nivelación de Brechas de Rendimiento Académico a través de Tecnología en Tiempo de Pandemia (2022; Políticas públicas; ülke bilgisi yok; dil es) — https://doi.org/10.35588/pp.v15i1.5578
   - *olculmus_etki:* Además, en la nivelación de la asignatura de lenguaje, el quintil con más bajos resultado en el diagnóstico, logró disminuir la brecha con respecto al quintil con más alto, en un 10.39%.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=verim%20a%C3%A7%C4%B1%C4%9F%C4%B1%20kapatma%20uygulamalar%C4%B1), [DergiPark](https://dergipark.org.tr/tr/search?q=verim%20a%C3%A7%C4%B1%C4%9F%C4%B1%20kapatma%20uygulamalar%C4%B1), [HAL](https://hal.science/search/index/?q=verim%20a%C3%A7%C4%B1%C4%9F%C4%B1%20kapatma%20uygulamalar%C4%B1), [AGRIS](https://agris.fao.org/search/en?query=verim%20a%C3%A7%C4%B1%C4%9F%C4%B1%20kapatma%20uygulamalar%C4%B1)
