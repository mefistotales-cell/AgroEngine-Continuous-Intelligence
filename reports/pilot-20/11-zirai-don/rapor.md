# Pilot 11 — Zirai don

**Soru:** Akdeniz, İç Anadolu ve Doğu Anadolu'da zirai don riski ekim takvimiyle nasıl örtüşüyor; hangi ürün ve illerde don koruması öncelikli?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-zirai-don-20261213T182036Z-fe69c294` |
| İller | Adana, Mersin, Antalya, Konya, Malatya |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 36 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 27 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 12, düzey {'B2': 5, 'B3': 7} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 186 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 11.9 sn / 186.7 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Akdeniz, İç Anadolu ve Doğu Anadolu'da zirai don riski ekim takvimiyle nasıl örtüşüyor; hangi ürün ve illerde don koruması öncelikli?

Görev: `pilot20-zirai-don-20261213T182036Z-fe69c294` · iç analiz, yayın yok · 2026-12-13T18:20:36Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 4 ms |  |
| 3 | Ortak hazine taraması | tamam | 8471 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 3278 ms |  |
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
| iklim | tamam | 634 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 10 |  |
| toprak | tamam | 14 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 98 ms | 8 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1287 ms | 2 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 604 ms | 137 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 8 ms | 19 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 354 ms | 5 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 4 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 261 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| Mersin | 36.7, 33.8 | 2015-2025 | 10.4 | 520.3 | 731.1 | 0.0 | 113.5 | 3/2016-2025 |
| Antalya | 36.9, 30.9 | 2015-2025 | 19.8 | 905.6 | 751.8 | 36.9 | 0.7 | 4/2016-2025 |
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |
| Malatya | 38.5, 38.1 | 2015-2025 | 15.1 | 433.2 | 476.1 | 51.3 | 57.3 | 6/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| Mersin | 2015-2025 | 16.2 | 621.3 | 1.6 | 15.7 | 0.9699 |
| Antalya | 2015-2025 | 14.4 | 768.9 | 3.5 | 39.3 | 0.9733 |
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |
| Malatya | 2015-2025 | 12.5 | 478.0 | 10.2 | 99.5 | 1.0 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Adana | citrus | 2025 | 1.931.403 | Diğer Portakallar: 109 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 168 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 64 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 103 Kg/Meyve Veren Ağaç |
| Adana | tomato | 2025 | 119.036 |  |
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Mersin | citrus | 2025 | 1.023.122 | Diğer Portakallar: 75 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 138 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 89 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 104 Kg/Meyve Veren Ağaç |
| Mersin | tomato | 2025 | 725.007 |  |
| Mersin | maize | 2025 | 144.216 | Mısır: 1231 Kg/Dekar |
| Mersin | wheat | 2025 | 146.558 | Buğday. Durum Buğdayı Hariç: 250 Kg/Dekar |
| Antalya | citrus | 2025 | 579.511 | Diğer Portakallar: 121 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 134 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 106 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 72 Kg/Meyve Veren Ağaç |
| Antalya | tomato | 2025 | 2.684.609 |  |
| Antalya | maize | 2025 | 18.354 | Mısır: 757 Kg/Dekar |
| Antalya | wheat | 2025 | 206.089 | Buğday. Durum Buğdayı Hariç: 319 Kg/Dekar |
| Konya | tomato | 2025 | 765.150 |  |
| Konya | maize | 2025 | 1.900.999 | Mısır: 1185 Kg/Dekar |
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Malatya | tomato | 2025 | 32.378 |  |
| Malatya | maize | 2025 | 35 | Mısır: 69 Kg/Dekar |
| Malatya | wheat | 2025 | 83.583 | Buğday. Durum Buğdayı Hariç: 220 Kg/Dekar |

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
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 1.67024e+06 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 449578 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Veren Yaşta; Birim: adet | 2023 | 613919 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Vermeyen Yaşta; Birim: adet | 2023 | 28445 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 1.05632e+06 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 421133 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 1.8181e+06 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 715343 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 6.46272e+06 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 947683 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 61130 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 154 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 256674 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 19732 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 156 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 95806 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 41398 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 152.3 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 160868 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 72361 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 657 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 310359 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 233374 (Alan) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 166 (Verim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 1.0696e+06 (Üretim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 3.43236e+06 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal ağaç varlığı [TAGEM Turunçgil SPB EK 2.12]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 191758 (Değer) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Veren Yaşta; Birim: adet | 2023 | 2.633e+06 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (Washington novel) ağaç varlığı [TAGEM Turunçgil SPB EK 2.14]; Gösterge: Meyve Vermeyen Yaşta; Birim: adet | 2023 | 123545 (Değer) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Veren Yaşta (adet); Birim: adet | 2023 | 799359 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Portakal (diğer) ağaç varlığı [TAGEM Turunçgil SPB EK 2.18]; Gösterge: Meyve Vermeyen Yaşta (Adet); Birim: adet | 2023 | 68213 (Değer) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 281327 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Mandarin ağaç varlığı [TAGEM Turunçgil SPB EK 3.11]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 33895 (Değer) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Veren Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 365499 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | İlçe_veya_alt_bölge: İl geneli; Konu: Limon ağaç varlığı [TAGEM Turunçgil SPB EK 4.15]; Gösterge: Meyve Vermeyen Yaşta Ağaç Sayısı (adet); Birim: adet | 2023 | 44095 (Değer) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 130062 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 168 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 578105 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 100091 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 182 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 479762 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 29971 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 123 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 98343 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 8846 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 278 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 27128 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 14167 (Alan) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 115 (Verim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 41897 (Üretim) | turuncgil SPB, EK 4.15, PDF s.284 |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Adana / tomato: ekim 01-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Mersin / tomato: ekim 01-04, son don en geç 03/03 → hic_bir_yil_sonrasinda_don_yok
- Mersin / maize: ekim 01-04, son don en geç 03/03 → hic_bir_yil_sonrasinda_don_yok
- Antalya / tomato: ekim 01-04, son don en geç 15/03 → hic_bir_yil_sonrasinda_don_yok
- Antalya / maize: ekim 01-04, son don en geç 15/03 → hic_bir_yil_sonrasinda_don_yok
- Konya / tomato: ekim 11-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Konya / maize: ekim 01-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Malatya / tomato: ekim 11-05, son don en geç 23/04 → hic_bir_yil_sonrasinda_don_yok
- Malatya / maize: ekim 21-04, son don en geç 23/04 → bazi_yillarda_sonrasinda_don

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410; domates (sofralık): 568; mısır (dane): 628; mısır (silajlık): 358; narenciye: 741 | 0.98 (2024) |
| Antalya | 1237.0 | 2015-2025 | buğday: 455; domates (sofralık): 656; mısır (dane): 737; mısır (silajlık): 435; narenciye: 901 | 0.5455 (2024) |
| Mersin | 1316.0 | 2015-2025 | buğday: 512; mısır (dane): 850; mısır (silajlık): 514; narenciye: 897 | 0.76 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518; domates (sofralık): 689; mısır (dane): 692; mısır (silajlık): 597 | 0.56 (2024) |
| Malatya | 1290.0 | 2015-2025 | buğday: 569; domates (sofralık): 778; mısır (dane): 782; mısır (silajlık): 671 | 0.72 (2024) |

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
- Antalya: clay_0-5cm_mean 23.1445 %; phh2o_0-5cm_mean 6.9140 pH; sand_0-5cm_mean 38.8401 %; soc_0-5cm_mean 47.4318 g/kg; ocd_0-5cm_250m 40.5699 kg/m3; ocs_0-30cm_250m 49.7693 t/ha; cfvo_0-5cm_250m 20.981 vol%; wv0033_0-5cm_250m 30.6359 vol%; wv1500_0-5cm_250m 19.2303 vol%
- Konya: clay_0-5cm_mean 30.3750 %; phh2o_0-5cm_mean 7.3679 pH; sand_0-5cm_mean 28.9746 %; soc_0-5cm_mean 31.5282 g/kg; ocd_0-5cm_250m 33.0637 kg/m3; ocs_0-30cm_250m 42.7469 t/ha; cfvo_0-5cm_250m 13.5161 vol%; wv0033_0-5cm_250m 30.4316 vol%; wv1500_0-5cm_250m 19.3488 vol%
- Malatya: clay_0-5cm_mean 32.9848 %; phh2o_0-5cm_mean 7.3640 pH; sand_0-5cm_mean 28.0741 %; soc_0-5cm_mean 38.6427 g/kg; ocd_0-5cm_250m 35.5964 kg/m3; ocs_0-30cm_250m 48.9525 t/ha; cfvo_0-5cm_250m 20.1712 vol%; wv0033_0-5cm_250m 30.4767 vol%; wv1500_0-5cm_250m 20.7539 vol%
- Mersin: clay_0-5cm_mean 25.9723 %; phh2o_0-5cm_mean 7.0898 pH; sand_0-5cm_mean 36.2646 %; soc_0-5cm_mean 44.9070 g/kg; ocd_0-5cm_250m 38.9118 kg/m3; ocs_0-30cm_250m 45.9255 t/ha; cfvo_0-5cm_250m 20.0835 vol%; wv0033_0-5cm_250m 29.7991 vol%; wv1500_0-5cm_250m 19.4424 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

5 ilde yılın en yüksek aylık öğle THI'si: en düşük 73.7, medyan 79.6, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Antalya | 84.3 | 8 |
| Malatya | 79.6 | 8 |
| Konya | 77.5 | 7 |
| Mersin | 73.7 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 1 ayrı hücre (10 yüksek hücreli nokta elendi): en düşük 83.39, medyan 83.39, en yüksek 83.39.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| INCIRLIK | Adana | 80.9 | 83.39 | 8 |

## Hayvancılık (TAGEM/TOB SPB; her kaydın en son yılı, tarihsel değerler güncel değildir)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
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
| Antalya/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 130062 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 168 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 578105 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Antalya/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 100091 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 182 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 479762 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Antalya/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 29971 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 123 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 98343 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Antalya/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 8846 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 278 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 27128 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Antalya/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 14167 (Alan) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 115 (Verim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Antalya/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 41897 (Üretim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 61130 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 154 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 256674 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Mersin/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 19732 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 156 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 95806 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Mersin/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 41398 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 152.3 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 160868 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Mersin/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 72361 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 657 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 310359 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Mersin/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Alan_birimi: da | 2023 | 233374 (Alan) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Verim_birimi: kg/meyve veren ağaç | 2023 | 166 (Verim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Mersin/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 4.15]; İlçe_veya_alt_bölge: İl geneli; Üretim_birimi: ton | 2023 | 1.0696e+06 (Üretim) | turuncgil SPB, EK 4.15, PDF s.284 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 1.4]; Alan_birimi: da | 2023 | 494817 (Alan) | turuncgil SPB, EK 1.4, PDF s.197 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 1.4]; Alan_birimi: da | 2023 | 692613 (Alan) | turuncgil SPB, EK 1.4, PDF s.197 |
| Türkiye/citrus | Ürün: Limon [TAGEM Turunçgil SPB EK 1.4]; Alan_birimi: da | 2023 | 564389 (Alan) | turuncgil SPB, EK 1.4, PDF s.197 |
| Türkiye/citrus | Ürün: Altıntop [TAGEM Turunçgil SPB EK 1.4]; Alan_birimi: da | 2023 | 49450 (Alan) | turuncgil SPB, EK 1.4, PDF s.197 |
| Türkiye/citrus | Ürün: Turunç [TAGEM Turunçgil SPB EK 1.4]; Alan_birimi: da | 2023 | 3 (Alan) | turuncgil SPB, EK 1.4, PDF s.197 |
| Türkiye/citrus | Ürün: Turunçgil (toplam) [TAGEM Turunçgil SPB EK 1.4]; Alan_birimi: da | 2023 | 1.80127e+06 (Alan) | turuncgil SPB, EK 1.4, PDF s.197 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.11]; Alan_birimi: da | 2023 | 494817 (Alan) | turuncgil SPB, EK 2.11, PDF s.217 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.11]; Verim_birimi: kg/meyve veren ağaç | 2023 | 491 (Verim) | turuncgil SPB, EK 2.11, PDF s.217 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.11]; Üretim_birimi: ton | 2023 | 2.31134e+06 (Üretim) | turuncgil SPB, EK 2.11, PDF s.217 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Alan_birimi: da | 2023 | 494816 (Alan) | turuncgil SPB, EK 2.12, PDF s.218 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Verim_birimi: kg/meyve veren ağaç | 2023 | 175 (Verim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Türkiye/citrus | Ürün: Portakal [TAGEM Turunçgil SPB EK 2.12]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Üretim_birimi: ton | 2023 | 2.31133e+06 (Üretim) | turuncgil SPB, EK 2.12, PDF s.218 |
| Türkiye/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.13]; Alan_birimi: da | 2023 | 305352 (Alan) | turuncgil SPB, EK 2.13, PDF s.219 |
| Türkiye/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.13]; Verim_birimi: kg/meyve veren ağaç | 2023 | 176 (Verim) | turuncgil SPB, EK 2.13, PDF s.219 |
| Türkiye/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.13]; Üretim_birimi: ton | 2023 | 1.50026e+06 (Üretim) | turuncgil SPB, EK 2.13, PDF s.219 |
| Türkiye/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Alan_birimi: da | 2023 | 305352 (Alan) | turuncgil SPB, EK 2.14, PDF s.220 |
| Türkiye/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Verim_birimi: kg/meyve veren ağaç | 2023 | 176 (Verim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Türkiye/citrus | Ürün: Portakal (Washington novel) [TAGEM Turunçgil SPB EK 2.14]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Üretim_birimi: ton | 2023 | 1.50026e+06 (Üretim) | turuncgil SPB, EK 2.14, PDF s.220 |
| Türkiye/citrus | Ürün: Portakal (Yafa) [TAGEM Turunçgil SPB EK 2.15]; Alan_birimi: da | 2023 | 10922 (Alan) | turuncgil SPB, EK 2.15, PDF s.221 |
| Türkiye/citrus | Ürün: Portakal (Yafa) [TAGEM Turunçgil SPB EK 2.15]; Verim_birimi: kg/meyve veren ağaç | 2023 | 137 (Verim) | turuncgil SPB, EK 2.15, PDF s.221 |
| Türkiye/citrus | Ürün: Portakal (Yafa) [TAGEM Turunçgil SPB EK 2.15]; Üretim_birimi: ton | 2023 | 57867 (Üretim) | turuncgil SPB, EK 2.15, PDF s.221 |
| Türkiye/citrus | Ürün: Portakal (Yafa) [TAGEM Turunçgil SPB EK 2.16]; Alan_birimi: da | 2023 | 10922 (Alan) | turuncgil SPB, EK 2.16, PDF s.222 |
| Türkiye/citrus | Ürün: Portakal (Yafa) [TAGEM Turunçgil SPB EK 2.16]; Verim_birimi: kg/meyve veren ağaç | 2023 | 137 (Verim) | turuncgil SPB, EK 2.16, PDF s.222 |
| Türkiye/citrus | Ürün: Portakal (Yafa) [TAGEM Turunçgil SPB EK 2.16]; Üretim_birimi: ton | 2023 | 57867 (Üretim) | turuncgil SPB, EK 2.16, PDF s.222 |
| Türkiye/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.17]; Alan_birimi: da | 2023 | 178543 (Alan) | turuncgil SPB, EK 2.17, PDF s.223 |
| Türkiye/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.17]; Verim_birimi: kg/meyve veren ağaç | 2023 | 178 (Verim) | turuncgil SPB, EK 2.17, PDF s.223 |
| Türkiye/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.17]; Üretim_birimi: ton | 2023 | 753211 (Üretim) | turuncgil SPB, EK 2.17, PDF s.223 |
| Türkiye/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Alan_birimi: da | 2023 | 189465 (Alan) | turuncgil SPB, EK 2.18, PDF s.224 |
| Türkiye/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Verim_birimi: kg/meyve veren ağaç | 2023 | 174.5 (Verim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Türkiye/citrus | Ürün: Portakal (diğer) [TAGEM Turunçgil SPB EK 2.18]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Üretim_birimi: ton | 2023 | 811078 (Üretim) | turuncgil SPB, EK 2.18, PDF s.224 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.10]; Alan_birimi: da | 2023 | 692613 (Alan) | turuncgil SPB, EK 3.10, PDF s.251 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.10]; Verim_birimi: kg/meyve veren ağaç | 2023 | 571 (Verim) | turuncgil SPB, EK 3.10, PDF s.251 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.10]; Üretim_birimi: ton | 2023 | 2.95278e+06 (Üretim) | turuncgil SPB, EK 3.10, PDF s.251 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Alan_birimi: da | 2023 | 692613 (Alan) | turuncgil SPB, EK 3.11, PDF s.252 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Verim_birimi: kg/meyve veren ağaç | 2023 | 3918 (Verim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Türkiye/citrus | Ürün: Mandarin [TAGEM Turunçgil SPB EK 3.11]; İlçe_veya_alt_bölge: Türkiye toplamı (tablodaki); Üretim_birimi: ton | 2023 | 2.95278e+06 (Üretim) | turuncgil SPB, EK 3.11, PDF s.252 |
| Türkiye/citrus | Ürün: Mandarin (Satsuma Mandarini Üretimi) [TAGEM Turunçgil SPB EK 3.12]; Üretim_birimi: ton | 2023 | 1.22318e+06 (Üretim) | turuncgil SPB, EK 3.12, PDF s.253 |
| Türkiye/citrus | Ürün: Mandarin (King Mandarini Üretimi) [TAGEM Turunçgil SPB EK 3.12]; Üretim_birimi: ton | 2023 | 8452 (Üretim) | turuncgil SPB, EK 3.12, PDF s.253 |
| Türkiye/citrus | Ürün: Mandarin (Klemantine Mandarini Üretimi) [TAGEM Turunçgil SPB EK 3.12]; Üretim_birimi: ton | 2023 | 123896 (Üretim) | turuncgil SPB, EK 3.12, PDF s.253 |
| Türkiye/citrus | Ürün: Mandarin (Diğer Mandarin Üretimi) [TAGEM Turunçgil SPB EK 3.12]; Üretim_birimi: ton | 2023 | 1.59725e+06 (Üretim) | turuncgil SPB, EK 3.12, PDF s.253 |
| Türkiye/citrus | … ve 34 kayıt daha (kayit.json) | | | |
| Türkiye/maize | Ürün: Mısır (dane) [TOB Kanatlı SPB T23; TÜİK]; Üretim_birimi: bin ton | 2022 | 8500 (Üretim) | kanatli SPB, Tablo 23, PDF s.31 |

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
| citrus | Grapefruits | 2026-10 | 10.18 | 9.78–30.11 (2024-11–2026-10) | 30.11 | TL/kg |
| citrus | Lemons and limes | 2026-10 | 9.57 | 8.43–51.91 (2025-01–2026-10) | 30.76 | TL/kg |
| citrus | Mandarins | 2026-10 | 8.05 | 6.51–19.53 (2024-02–2026-10) | 13.1 | TL/kg |
| citrus | Oranges | 2026-04 | 17.94 | 13.25–20.66 (2024-11–2026-04) | 19.12 | TL/kg |
| tomato | Tomatoes | 2026-10 | 19.85 | 15.73–64.33 (2025-11–2026-10) | 17.36 | TL/kg |
| maize | Maize | 2026-10 | 14.45 | 11.06–14.45 (2025-11–2026-10) | 11.04 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Adana / maize: işlem görmüş fiyat 2; hal bülteninde yok; Mısır (1.Sınıf Serbest Piyasa Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09); Mısır (1.Sınıf TÜRİB Ort. Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Antalya / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Antalya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Antalya / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Antalya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Malatya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Malatya / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Malatya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Mersin / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (186)

- don / citrus / Adana: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Mersin: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Konya: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Malatya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Mersin: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Malatya: don–ekim karşılaştırması bu ürün için yok
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mersin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / tomato / Mersin: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Antalya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / citrus / Konya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Malatya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / citrus / Malatya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- uretim / citrus / Konya: MEDAS'ta kayıt yok
- uretim / citrus / Malatya: MEDAS'ta kayıt yok
- ekonomi / citrus / Adana: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / maize / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Mersin: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Mersin: Mazot: 2013 miktarı ile 2015, 2017-2021 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / citrus / Mersin: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Mersin: İşçilik: 2013 miktarı ile 2019-2025 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / citrus / Mersin: Sulama: 2013 miktarı ile 2021 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / citrus / Mersin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / maize / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / maize / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / maize / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Kira: fiyat başka bir ile ait
- ekonomi / citrus / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Malatya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Malatya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / maize / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Kira: fiyat başka bir ile ait
- pazar / citrus / Adana: işlem görmüş borsa fiyatı yok
- pazar / tomato / Adana: işlem görmüş borsa fiyatı yok
- pazar / citrus / Mersin: işlem görmüş borsa fiyatı yok
- pazar / tomato / Mersin: işlem görmüş borsa fiyatı yok
- pazar / maize / Mersin: işlem görmüş borsa fiyatı yok
- pazar / wheat / Mersin: işlem görmüş borsa fiyatı yok
- pazar / citrus / Antalya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Antalya: işlem görmüş borsa fiyatı yok
- pazar / maize / Antalya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Antalya: işlem görmüş borsa fiyatı yok
- pazar / citrus / Konya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Konya: işlem görmüş borsa fiyatı yok
- pazar / maize / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / citrus / Malatya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Malatya: işlem görmüş borsa fiyatı yok
- pazar / maize / Malatya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Malatya: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mersin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Antalya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Malatya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / citrus / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / tomato / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/citrus**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Adana/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Mersin/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13614.86–17787.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Mersin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Antalya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 8372.42–10938.65 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Antalya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13106.1–17123.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 763.14–997.05 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Malatya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Adana | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Mersin | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Mersin | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Mersin | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Mersin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Mersin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Mersin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Antalya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Antalya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Antalya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Antalya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Antalya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Antalya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Konya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Konya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Konya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Konya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Konya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Konya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Konya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Konya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Konya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Malatya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Malatya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Malatya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Malatya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Malatya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Malatya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Malatya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Malatya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Malatya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Malatya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Malatya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Malatya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |

## Bilimsel kanıt

Eşleşen kayıt 12; düzey {'B2': 5, 'B3': 7}; bulgu metni okunmamış 12. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir).
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı.
- Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Adana/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- don koruma (rüzgâr makinesi, yağmurlama): 0 kayıt; yapılmadı: okunmuş bulgu yok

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
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 27 yayın seçildi; özeti olan 21, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Ppe.CR.1 DNA test for predicting chilling requirement in peach** (2023, Scientific Reports; lisans: cc-by) — https://doi.org/10.1038/s41598-023-27475-w
  - ekonomik: “Coupled with the crude DNA extraction, the Ppe.CR.1 DNA test provides a low-cost option for breeders and growers to predict CR in peach material with more than 70% accuracy.”

- **Ammonium Sulfate and Repeated Freeze‐Thawing Recover Oil from Emulsion Separated from Salmon Skin Hydrolysate** (2022, European Journal of Lipid Science and Technology; lisans: belirtilmemiş) — https://doi.org/10.1002/ejlt.202200027
  - verim: “Highest yield (4.01%) and recovery (87.36%) (p < 0.05) are obtained for oil recovered from emulsion added with 10% AS in conjunction with freeze–thawing for three cycles.”
  - anlamlilik: “Emulsion added with AS shows larger oil droplet size (p < 0.05) with lower negative charge (p< 0.05).”
  - anlamlilik: “Oil yield and recovery are increased (p < 0.05) with augmenting concentrations of AS and freeze–thawing cycles.”
  - anlamlilik: “Highest yield (4.01%) and recovery (87.36%) (p < 0.05) are obtained for oil recovered from emulsion added with 10% AS in conjunction with freeze–thawing for three cycles.”

- **The Effects of Different Doses of ROCK Inhibitor, Antifreeze Protein III, and Boron Added to Semen Extender on Semen Freezeability of Ankara Bucks** (2022, Molecules; lisans: cc-by) — https://doi.org/10.3390/molecules27228070
  - anlamlilik: “Differences were significant (p < 0.01) for 5 and 10 µM doses of ROCK inhibitor (71.82% and 74.04 % motility), as well as for 0.25 and 1 mM doses of boron (76.36% and 72.08% motility), compared to the control group (66.15% motility).”
  - anlamlilik: “It was observed that DNA damage was improved by antifreeze protein III at 1 µg/mL (1.23% ± 0.23%) and by boron at all doses (0.25 mM: 1.83% and 1 mM: 1.18%) compared to the control group (3.37%) (p < 0.01), following the thawing process.”

- **Combination of fetuin and trehalose in presence of low glycerol has beneficial effects on freeze‐thawed ram spermatozoa** (2021, Andrology; lisans: belirtilmemiş) — https://doi.org/10.1111/andr.12974
  - anlamlilik: “RESULTS: G3F5 group resulted in the highest motility, mitochondrial activity and viability and the lowest DNA fragmentation and DNA damage (p < 0.05).”
  - anlamlilik: “Also, G3F0 displayed considerably more cryoprotective effect compared with G5F0 group (p < 0.05) in terms of motility, mitochondrial activity and viability rates.”
  - anlamlilik: “Lipid peroxidation levels decreased in G5F5 group compared with G5F0 group (p < 0.05).”
  - anlamlilik: “The levels of total glutathione increased in G3F2.5 group (p < 0.05) in comparison with the G5F0 group.”

- **Effect of Cold Stress on Milk Yield, Milk Composition and Some Behavioral Patterns of Simmental Cows Kept in Open Shed Barns** (2021, Kocatepe Veterinary Journal; lisans: belirtilmemiş) — https://doi.org/10.30607/kvj.952295
  - anlamlilik: “In the present study, diffence between mean value of wind speed, temperature, relative humidity rate and WCT characteristics were proved as significant (P<0.01)depending on months in winter.”
  - anlamlilik: “Difference between mean value determined in months winter as for milk composition traits such as protein and total dry matter rate, and SCC were proved as significant (P<0.05).”
  - anlamlilik: “It was also confirmed that negative phenotypic correlation exists between milk fat and total dry matter rate, and WCT (P<0.05).”
  - anlamlilik: “There were also significant differences as for rate of incidence of behavioural patterns such as lying and walking during months winter (P<0.05).”

- **Mineral composition and nutritional properties of Trachystemon orientalis (L.) G. Don populations in the Central Black Sea Region of Turkey** (2019, Acta Scientiarum Polonorum Hortorum Cultus; lisans: cc-by-nc-nd) — https://doi.org/10.24326/asphc.2019.4.15
  - girdiler: “Mineral analysis showed that Trachystemon orientalis contained considerably high amounts of potassium (3883.8 to 5791.4 mg/100g), phosphorus (339.7 to 540.9 mg/100 g), calcium (159.4 to 432.4 mg/100g), magnesium (108.0 to 176.4 mg/100 g), iron (10.7 to 63.1 mg/100 g), sodium (22.1 to 66.3 mg/100g),…”

- **Orta Karadeniz Bölgesi’nden Toplanan Kaldırayak (Trachystemon orientalis (L.) G. Don.) Genotiplerinin Morfolojik Karakterizasyonu** (2018, Uluslararası Tarım ve Yaban Hayatı Bilimleri Dergisi; lisans: cc-by-nc) — https://doi.org/10.24180/ijaws.424603
  - girdiler: “Bitkideki tohum miktarının 0.1-21.6 g, genotiplerin bin tane ağırlığının 1.6 g (55 ÇA 01) ile 4.2 g (52 AK 03) arasında değiştiği tespit edilmiştir.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **27** yayın; 2010 sonrası 25, açık erişim 20. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Phosphorus and cold stress: physiological and biochemical assessment in two grape (Vitis vinifera L.) cultivars | Biological Research | cc-by | https://doi.org/10.1186/s40659-026-00683-0 |
| 2026 | Phosphorus and cold stress: physiological and biochemical assessment in two grape (Vitis vinifera L.) cultivars | Figshare | cc-by | https://doi.org/10.6084/m9.figshare.c.8434601 |
| 2026 | DTA-CIFE modeling for predicting freezing dynamics and frost tolerance in deciduous fruit buds | Scientific Reports | cc-by-nc-nd | https://doi.org/10.1038/s41598-026-50323-6 |
| 2026 | Partitioning photoperiod- and chilling-driven cold hardiness in a Vitis riparia × V. vinifera F1 population | Frontiers in Plant Science | cc-by | https://doi.org/10.3389/fpls.2026.1916819 |
| 2026 | Antioxidant and antimicrobial activities of freeze-dried blueberry extract and its effects on the storage stability of refrigerated meatball | Meat Science | belirtilmemiş | https://doi.org/10.1016/j.meatsci.2026.110262 |
| 2026 | The receptacle or the pistil? Separating where ice forms from where injury appears in frost-exposed apricot (Prunus armeniaca L.) flowers | Tree Physiology | cc-by-nc | https://doi.org/10.1093/treephys/tpag179 |
| 2025 | Effect of Prunus Hybrid Rootstocks on Yield and Fruit Quality in Peach-Nectarine Cultivation in Low Chilling Areas of the Eastern Mediterran | Applied Fruit Science | belirtilmemiş | https://doi.org/10.1007/s10341-024-01259-6 |
| 2025 | Sprat Protein Hydrolysate as a Natural Cryoprotectant: A Sustainable Strategy to Preserve Freeze-thawed Fish Mince Quality | Aquatic Food Studies | belirtilmemiş | https://doi.org/10.4194/afs321 |
| 2024 | Effects of cold stress on protein metabolism of certain walnut cultivars | Frontiers in Life Sciences and Related Technologie | cc-by | https://doi.org/10.51753/flsrt.1375108 |
| 2024 | Enhanced preservation of viability and species stratification in Lacticaseibacillus group using levan-fortified skim milk as a cryoprotectan | Food Science and Biotechnology | belirtilmemiş | https://doi.org/10.1007/s10068-024-01802-x |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-a6ccdee23f0e126f`, P2, puan 50): **don–ekim karşılaştırması bu ürün için yok** — konu `don`, ürün `wheat`, kapsam Konya.

Arama: 25 kaynak × dil, 1 erişilemedi; 63 ham sonuç, 9 ilgili yayın, 4 yayında aday cümle, 3 yayında ölçülmüş etki; Türkiye adresli 0. Süre 75.6 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. PROTECTION OF TOMATO PLANTS AGAINST COLD AND FROST CONDITIONS BY INTERCROPPING UNDER SOHAG GOVERNORATE (2013; Journal of Plant Production; EG; dil ar) — https://doi.org/10.21608/jpp.2013.73729
   - *olculmus_etki:* The reduction was estimated 15.5% for fruit set percentage, 25.3% for average fruit weight, 14.5% for number of tomato fruits/plant and 15.8% for yield/fed as compared with solid planting.
   - *olculmus_etki:* However, the seed and bulb yield/fed were more decreased especially under low density (7.4% for wheat, 57.0% for faba bean and 70.1% for onion).
   - *nitel_etki:* The obtained results indicated that the intercropping tomato plants with the mentioned crops resulted in protective producer against the low cold temperature and wind which led to decrease percentage of injured plants and flowers as compared with the solid planting.
2. Improvement of stress tolerance of wheat and barley by modulation of expression of DREB/CBF factors (2011; Plant Biotechnology Journal; AU; dil en) — https://doi.org/10.1111/j.1467-7652.2010.00547.x
   - *olculmus_etki:* The increased expression of TaDREB2 and TaDREB3 lead to elevated expression in the transgenics of 10 other CBF/DREB genes and a large number of stress responsive LEA/COR/DHN genes known to be responsible for the protection of cell from damage and desiccation under stress.
   - *nitel_etki:* Transgenic populations with constitutive over-expression showed slower growth, delayed flowering and lower grain yields relative to the nontransgenic controls.
   - *nitel_etki:* However, both the TaDREB2 and TaDREB3 transgenic plants showed improved survival under severe drought conditions relative to nontransgenic controls.
3. Frost Hardiness Expression and Characterisation in Wheat at Ear Emergence (2012; Journal of Agronomy and Crop Science; EG, GB; dil en) — https://doi.org/10.1111/j.1439-037x.2012.00524.x
   - *olculmus_etki:* Molecular analysis of the upregulation of Cbf14 showed that as ear emergence progressed the ability to induce Cbf14 decreased but at early stages of ear emergence Cbf14 was able to be induced by exposure to acclimating temperatures (4 °C).
   - *nitel_etki:* It was hypothesised that wherever spikelet freezing occurred the spikelet was sterile and grain production per ear was drastically reduced, and in contrary, spikelet survival was as a result of supercooling.
4. Estimating Effects of Radiation Frost on Wheat Using a Field-Based Frost Control Treatment to Stop Freezing Damage (2022; Genes; AU; dil en) — https://doi.org/10.3390/genes13040578
   - *nitel_etki:* An automated diesel heater was used to protect field plots of wheat (Triticum aestivum L.) from frost damage.
   - *nitel_etki:* These results demonstrate that a plot heater is a useful tool to study frost-induced freezing damage in cereal crops, by way of preventing freezing damage in heated field plots for direct comparison to naturally frosted plots.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=bu%C4%9Fday%20don%20zarar%C4%B1%20korunma), [DergiPark](https://dergipark.org.tr/tr/search?q=bu%C4%9Fday%20don%20zarar%C4%B1%20korunma), [HAL](https://hal.science/search/index/?q=bu%C4%9Fday%20don%20zarar%C4%B1%20korunma), [AGRIS](https://agris.fao.org/search/en?query=bu%C4%9Fday%20don%20zarar%C4%B1%20korunma)
