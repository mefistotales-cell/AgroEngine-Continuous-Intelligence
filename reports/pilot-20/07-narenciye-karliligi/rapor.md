# Pilot 07 — Narenciye kârlılığı

**Soru:** Çukurova'da narenciye üreticisinin maliyet, verim, depolama ve pazarlama sorunları nasıl azaltılabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `prototip-c-cukurova-narenciye-20261213T181635Z-e61e6f99` |
| İller | Adana, Mersin |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 35 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 65 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 2 yayın, 2020 sonrası 1 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 1, düzey {'B2': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 10 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 25 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 7.9 sn / 189.2 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Çukurova'da narenciye üreticisinin maliyet, verim, depolama ve pazarlama sorunları nasıl azaltılabilir?

Görev: `prototip-c-cukurova-narenciye-20261213T181635Z-e61e6f99` · iç analiz, yayın yok · 2026-12-13T18:16:35Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 5174 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2613 ms |  |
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
| iklim | tamam | 495 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 2 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 84 ms | 2 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1239 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 167 ms | 11 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 8 ms | 2 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 329 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 1 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 264 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| Mersin | 36.7, 33.8 | 2015-2025 | 10.4 | 520.3 | 731.1 | 0.0 | 113.5 | 3/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| Mersin | 2015-2025 | 16.2 | 621.3 | 1.6 | 15.7 | 0.9699 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Adana | citrus | 2025 | 1.931.403 | Diğer Portakallar: 109 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 168 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 64 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 103 Kg/Meyve Veren Ağaç |
| Mersin | citrus | 2025 | 1.023.122 | Diğer Portakallar: 75 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 138 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 89 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 104 Kg/Meyve Veren Ağaç |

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

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | narenciye: 741 | 0.98 (2024) |
| Mersin | 1316.0 | 2015-2025 | narenciye: 897 | 0.76 (2024) |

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
- Mersin: clay_0-5cm_mean 25.9723 %; phh2o_0-5cm_mean 7.0898 pH; sand_0-5cm_mean 36.2646 %; soc_0-5cm_mean 44.9070 g/kg; ocd_0-5cm_250m 38.9118 kg/m3; ocs_0-30cm_250m 45.9255 t/ha; cfvo_0-5cm_250m 20.0835 vol%; wv0033_0-5cm_250m 29.7991 vol%; wv1500_0-5cm_250m 19.4424 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

2 ilde yılın en yüksek aylık öğle THI'si: en düşük 73.7, medyan 85.4, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Mersin | 73.7 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 1 ayrı hücre (3 yüksek hücreli nokta elendi): en düşük 83.39, medyan 83.39, en yüksek 83.39.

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

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / citrus: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (25)

- don / citrus / Adana: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Mersin: don–ekim karşılaştırması bu ürün için yok
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mersin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / citrus / Adana: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Mersin: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Mersin: Mazot: 2013 miktarı ile 2015, 2017-2021 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / citrus / Mersin: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Mersin: İşçilik: 2013 miktarı ile 2019-2025 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / citrus / Mersin: Sulama: 2013 miktarı ile 2021 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / citrus / Mersin: Kira: kaynaklı fiyat bulunamadı
- pazar / citrus / Adana: işlem görmüş borsa fiyatı yok
- pazar / citrus / Mersin: işlem görmüş borsa fiyatı yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mersin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / citrus / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- depolama kapasitesi ve maliyeti: bu konu için uzman motor ya da veri yok
- ihracat ve pazarlama kanalı: bu konu için uzman motor ya da veri yok
- çok yıllık kuruluş maliyeti: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/citrus**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Mersin/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | citrus (Diğer ürünler) | 2027 | 442.0 | — |

## Bilimsel kanıt

Eşleşen kayıt 1; düzey {'B2': 1}; bulgu metni okunmamış 1. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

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
- **Saha:** Mersin/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- soğuk zincir / depolama: 0 kayıt; yapılmadı: okunmuş bulgu yok
- damla sulama: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

Konuya uyan **2** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Cost and Profitability in Grapefruit Farms in Türkiye** (2026, Applied Fruit Science; lisans: cc-by) — https://doi.org/10.1007/s10341-026-01923-z
  - “Total cost per farm ranged from TRY 800,086 to TRY 3,692,113; cost per kilogram ranged from TRY 6.45 to TRY 8.04; and profit margin varied between −TRY 0.09 and TRY 1.82.”

- **İyi Tarım Uygulamalarının Mandarin Üretiminde Enerji Kullanım Etkinliği ve Ekonomik Analiz Üzerine Etkisi: İzmir İli Örneği** (2018, Soil Studies; lisans: belirtilmemiş) — https://doi.org/10.21657/topraksu.410087
  - “İzmir ilinde İyi Tarım Uygulamaları yapan işletmelerde 1 kg mandarin yetiştirmenin maliyeti 0.52 TL, İyi Tarım Uygulamaları yapmayan işletmelerde 0.47 TL olarak belirlenmiştir.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **10**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **FRUIT QUALITY PARAMETERS OF MUTANT KINNOW MANDARIN GENOTYPES** (2026, CURRENT TRENDS IN NATURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.47068/ctns.2026.v15i29.004
  - girdiler: “The seed number varied between 16.8 (Genotype 21) and 3.0 (Genotype 1).”

- **The physico-chemical characteristics of peel essential oils of sweet orange with respect to cultivars, harvesting times and isolation methods** (2025, AIMS Agriculture and Food; lisans: cc-by-nc-sa) — https://doi.org/10.3934/agrfood.2025003
  - anlamlilik: “While the effects of cultivar and harvesting time on relative density, refractive index, and optical activity values were not statistically important, the effect of isolation method was important (p < 0.05).”
  - anlamlilik: “While the effect of isolation method and harvesting time on limonene was not important (p > 0.05), the effect of cultivar was significantly important (p < 0.05).”

- **The physico-chemical characteristics of peel essential oils of mandarin cultivars grown in Türkiye** (2025, AIMS Agriculture and Food; lisans: cc-by-nc-sa) — https://doi.org/10.3934/agrfood.2025034
  - anlamlilik: “While the effect of isolation method on relative density, refractive index, and optical acitivity values was statistically important, the effect of cultivar was important (p < 0.05) on refractive index and optical activity.”
  - anlamlilik: “While the effect of isolation method and harvesting time on limonene were not statistically significant (p > 0.05), the effect of cultivar was significantly important (p < 0.05).”

- **A Comprehensive Analysis of Cinnamon, Flaxseed, and Lemon Seed Essential Oils’ Effects on In Vitro Gas Formation and Nutrient Degradability in Diets** (2023, Fermentation; lisans: cc-by) — https://doi.org/10.3390/fermentation9060504
  - girdiler: “When EOs were added to the diets, they increased dry matter digestibility after 24 h of incubation as compared to control treatments.”
  - girdiler: “After 24 h of incubation, FCCEO and FCFEO had the highest CP digestibility among the diets.”
  - anlamlilik: “CEO had a substantial effect on gas formation (p < 0.05).”
  - anlamlilik: “Compared to the control treatments, gas production was significantly lower in the presence of LEO (FCLEO; p < 0.05).”

- **The policy analysis matrix with profit-efficient data: evaluating the profitability of lemon cultivation in Turkey** (2023, Ciência Rural; lisans: cc-by) — https://doi.org/10.1590/0103-8478cr20220518
  - ekonomik: “According to the findings, most enterprises are inefficient, and the profitability of lemons improved from 2863.5 USD ha-1 to 6606.0 USD ha-1 with special prices within the framework of profit-maximising production plans.”
  - ekonomik: “Regarding social prices, an increment from 3500.8 USD ha-1 to 8071.5 USD ha-1 was proposed to create a more sustainable production plan.”

- **Determination of yield parameters and essential oil composition in some lemon balm (Melisa officinalis L.) populations** (2023, Emirates Journal of Food and Agriculture; lisans: cc-by) — https://doi.org/10.9755/ejfa.2023.3115
  - verim: “According to the results of the research, it was determined that the plant height values between 41.36 cm and 100.41 cm, the yield of fresh herb varies between 164.34 g/plant and 481.45 g/plant and the essential oil ratio values vary between 0.19% and 0.325%.”

- **Geleneksel ve iyi tarım uygulanan narenciye bahçelerinin (Karataş-Adana) verimlilik durumlarının karşılaştırılması** (2022, Harran Tarım ve Gıda Bilimleri Dergisi; lisans: cc-by-nc) — https://doi.org/10.29050/harranziraat.1139525
  - girdiler: “Söz konusu toprak örneklerinde her iki derinlikte belirlenen besin elementlerinden potasyum (K) konsantrasyonunun İTU altında 48-432 mg kg-1, GTU yapılan bahçelerde 23-490 mg kg-1 aralığında değiştiği saptanmıştır.”
  - girdiler: “Fosfor (P) konsantrasyonunun İTU bahçelerinde 0.4-32.7 mg kg-1 ve GTU bahçelerinde 0.5-40.3 mg kg-1 aralığında olduğu görülmüştür.”

- **Water-Yield Relationships of Valencia Late Orange under Different Irrigation Levels in Turkish Republic of Northern Cyprus** (2021, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.15832/ankutbd.615839
  - verim: “According to the average data of 2 years, yearly yield for Kcp1, Kcp2, Kcp3, and Kcp4 irrigation levels were 45.0, 47.1, 38.7, and 19.2 t ha-1, respectively.”
  - girdiler: “The amount of irrigation water was applied based on the total evaporation amount obtained from the Class A pan (Kcp1:1.25, Kcp2:1.00, Kcp3:0.75 and Kcp4:0.50) and experimental plots were irrigated when the total evaporation of Class A pan was about 35 ± 5 mm.”

- **Influences of girdling and potassium treatments on fruit quality and some physiological characters of ‘Fremont’ mandarin variety** (2021, Folia Horticulturae; lisans: cc-by-nc-nd) — https://doi.org/10.2478/fhort-2021-0015
  - verim: “The single girdling (SG) and double girdling (DG) treatments on stems increased fruit yield (kg · tree −1) by approximately 40% relative to the control (C).”
  - girdiler: “The aim of the study was to evaluate the effects of single and double stem girdling, potassium nitrate (KNO 3) treatment on leaves and combinations of these treatments on the fruit yield, size and quality characteristics, leaf chlorophyll concentration and leaf nitrogen content, leaf fluorescence (…”

- **Bazı Turunçgil Anaçlarında Tuza Tolerans için In vitro Testleme** (2020, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v8i5.1117-1121.3295
  - girdiler: “Söz konusu turunçgil anaçlarına ait tohumlar 0, 45, 90 ve 135 mM NaCl içeren MS ortamında in vitro tohum çimlendirilme testine tabi tutulmuştur.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **65** yayın; 2010 sonrası 59, açık erişim 47. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Gam Arabik Uygulamasının ‘Owari Satsuma’ Mandarin Çeşidinin Soğukta Muhafazası Üzerine Etkisi | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğ | cc-by | https://doi.org/10.18016/ksutarimdoga.vi.1722368 |
| 2026 | Functional Analysis and Assessment of Sustainable Lemon Production Based on Varying Soil Quality Classes | Applied Fruit Science | belirtilmemiş | https://doi.org/10.1007/s10341-026-01772-w |
| 2026 | Speculative price dynamics and bubble formation in Mediterranean citrus markets: The case of Türkiye | New Medit | cc-by | https://doi.org/10.30682/nm2601i |
| 2026 | A highly versatile real-time quantitative RT-PCR method and sampling strategies for the accurate detection of citrus yellow vein clearing vi | Crop Protection | cc-by-nc-nd | https://doi.org/10.1016/j.cropro.2026.107860 |
| 2026 | Integrated morphological, pomological, biochemical, and ISSR-based assessment of genetic diversity in wild sour orange (Citrus aurantium L.) | Biological Research | cc-by | https://doi.org/10.1186/s40659-026-00708-8 |
| 2026 | Effects of Applications and Packaging on the Common and Cold Storage of ‘Gülşen’ Seedless Lemons | Horticultural Studies | belirtilmemiş | https://doi.org/10.16882/hortis.2009594 |
| 2026 | Stakeholder perceptions and barriers to the adoption of novel non-thermal food processing technologies for citrus waste valorization: A mult | Applied Food Research | cc-by | https://doi.org/10.1016/j.afres.2026.102650 |
| 2026 | Comparative Evaluation of Functional Biscuits Prepared With Oleogels Enriched With Orange and Cinnamon Essential Oils: Technological Propert | European Journal of Lipid Science and Technology | belirtilmemiş | https://doi.org/10.1002/ejlt.70154 |
| 2026 | FRUIT QUALITY PARAMETERS OF MUTANT KINNOW MANDARIN GENOTYPES | CURRENT TRENDS IN NATURAL SCIENCES | belirtilmemiş | https://doi.org/10.47068/ctns.2026.v15i29.004 |
| 2026 | Farklı Tozlama Uygulamalarının Turunçgil Anaçlarında Tohum ve Embriyo Oluşumuna Etkisi | Özgür Yayınları eBooks | cc-by | https://doi.org/10.58830/ozgur.pub1662.c7266 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-37b3374a940231da`, P0, puan 80): **Kira: kaynaklı fiyat bulunamadı** — konu `ekonomi`, ürün `citrus`, kapsam Adana.

Arama: 25 kaynak × dil, 1 erişilemedi; 66 ham sonuç, 20 ilgili yayın, 14 yayında aday cümle, 8 yayında ölçülmüş etki; Türkiye adresli 0. Süre 96.6 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. PMDS-YOLO: A Lightweight Deep Learning Model for Non-Destructive Citrus Fruit Diameter Estimation and Quality Grading. (2026; Foods (Basel, Switzerland); ülke bilgisi yok; dil en) — https://doi.org/10.3390/foods15183211
   - *olculmus_etki:* The model incorporates four key improvements: width factor compression to 0.125 to eliminate channel redundancy; adoption of a MobileOne backbone embedded with the proposed multi-scale channel-spatial residual attention module (MCSR), which reduces parameter count while enhancing multi-scale feature
   - *olculmus_etki:* Experimental results on a self-built citrus dataset show that PMDS-YOLO achieves only 0.58 M parameters and 86.41% mAP@0.5:0.95, representing a 76.4% reduction in parameter count and a 0.99 percentage point improvement in mAP over the baseline YOLOv13n.
   - *olculmus_etki:* In the diameter estimation stage, a quadratic polynomial regression calibration model reduces the MAE to 2.15 mm (R 2  = 0.85, RMSE = 3.16 mm) and achieves an overall grading accuracy of 57.0% in the grading evaluation, indicating that while the method demonstrates potential in diameter estimation a
2. Extending vase life and reducing ethylene production in rose cut flowers using Calamondin (Citrus macrocarpa) extract (2025; Journal of Horticulture and Postharvest Research; IR; dil en) — https://doi.org/10.22077/jhpr.2025.9319.1511
   - *olculmus_etki:* Findings: Cut roses subjected to calamondin extract (20 ml/L) had a statistically longer vase life of 11.67 days (37.29% higher than the control), followed by bamboo wood vinegar (9.67 days or 13.76%), while untreated samples had 8.50 days (p value = 0.000).
   - *olculmus_etki:* During the peak of ripening at day 7, calamondin treatments reduced the ethylene concentration by 10.60% and resulted in the highest carbon dioxide (0.87% vol), which was statistically different from the other treatments.
   - *nitel_etki:* This study was conducted to explore the potential of hydrating solutions in extending the vase life of roses and reducing the production of ethylene.
3. Cost Analysis of Using Cover Crops in Citrus Production (2023; HortTechnology; ülke bilgisi yok; dil —) — https://doi.org/10.21273/horttech05126-22
   - *olculmus_etki:* Considering the short-term savings from adopting cover crops, the per-acre cost of production increased by $107.3/acre or by 5.73% and constituted 5.42% of the total production cost during the first year of adoption.
   - *olculmus_etki:* After the 2018–19 peak, the yield and quality for both ‘Valencia’ and non-‘Valencia’ oranges have decreased steadily.
   - *nitel_etki:* The objective of our study was to analyze whether cover crops represent an economically feasible option for Florida citrus growers.
4. Efecto del fósforo y potasio en la producción de ácido cítrico utilizando una cepa de Aspergillus niger (2014; Acta Agronómica; CO; dil es) — https://doi.org/10.15446/acag.v63n3.35809
   - *olculmus_etki:* Se evaluaron cinco tratamientos en un diseño completamente al azar con tres repeticiones en una estructura multifactorial completo aumentado 22 + punto central.
   - *olculmus_etki:* Los mejores resultados de rendimiento y productividad se obtuvieron con 329 mg/lt de P y 271 mg/L de K (tratamiento 2), equivalentes a 63.2% de rendimiento y 1.20 g/L por hora de productividad.
   - *nitel_etki:* Se encontró que sólo el potasio es altamente significativo y que no existe interacción significativa entre K y P, adicionalmente los resultados obtenidos podrían generar una reducción en los costos de producción de ácido cítrico.
5. <i>Citrus limon</i> Wastes from Part of the Eastern Cape Province in South Africa: Medicinal, Sustainable Agricultural, and Bio-Resource Potential (2024; Molecules; CH; dil en) — https://doi.org/10.3390/molecules29071675
   - *olculmus_etki:* The oils were evaluated for their in vitro antioxidant activity using 2,2-diphenyl-1-picrylhydrazyl (DPPH) and ferric-reducing antioxidant power methods.
   - *olculmus_etki:* The simulation study showed the cost of using dry lemon peel as an alternative to maize in livestock feed formulation to be ZAR 2.8 billion, compared against the higher cost of feed formulation with maize, which currently stands at ZAR 24.9 billion.
6. Redução sustentável (2009; AgroANALYSIS; ülke bilgisi yok; dil pt) — https://periodicos.fgv.br/agroanalysis/article/view/26895
   - *olculmus_etki:* AgroanalysisA ECONOMIA mundial passa por uma crise fi nanceira sem precedentes nos últimos 80 anos.
   - *oneri:* No entanto, em tempos de desaceleração da economia e de volatilidade, a gestão da redução de custos passa a ter um foco primordial nos negócios e deve ser estrategicamente estruturada e gerenciada.
7. High-throughput DNA extraction from citrus young leaves in deep-well plates for multiplex PCR. (2026; Molecular biology reports; ülke bilgisi yok; dil en) — https://doi.org/10.1007/s11033-026-13038-5
   - *olculmus_etki:* Methods The present work shows a streamlined adaptation of the Edwards DNA extraction method to a 96-deep-well plate format, designed to improve throughput while maintaining DNA quality suitable for PCR-based analyses.
8. Les agrumes : dossier du mois (2009; Fruitrop (Ed. Française); ülke bilgisi yok; dil fr) — https://agritrop.cirad.fr/552781/
   - *olculmus_etki:* La campagne d'agrumes d'hiver 2009-10 devrait permettre d'apporter une bouffée d'oxygène aux producteurs méditerranéens fragilisés par une succession de mauvais résultats économiques lors des campagnes antérieures.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=narenciye%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=narenciye%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=narenciye%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=narenciye%20%C3%BCretim%20maliyeti%20azaltma)
