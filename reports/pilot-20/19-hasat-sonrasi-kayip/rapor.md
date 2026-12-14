# Pilot 19 — Hasat sonrası kayıp

**Soru:** Çukurova ve Antalya'da narenciye, domates ve buğdayda hasat sonrası kayıp ne düzeyde; soğuk zincir ve modifiye atmosfer ambalaj kaybı ve maliyeti azaltır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-hasat-sonrasi-20261213T181927Z-d99bc96a` |
| İller | Adana, Mersin, Antalya |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 36 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 271 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 23 yayın, 2020 sonrası 18 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 9, düzey {'B2': 4, 'B3': 4, 'B1': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 16 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 86 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 10.0 sn / 176.4 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Çukurova ve Antalya'da narenciye, domates ve buğdayda hasat sonrası kayıp ne düzeyde; soğuk zincir ve modifiye atmosfer ambalaj kaybı ve maliyeti azaltır mı?

Görev: `pilot20-hasat-sonrasi-20261213T181927Z-d99bc96a` · iç analiz, yayın yok · 2026-12-13T18:19:27Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 6991 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2860 ms |  |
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
| iklim | tamam | 523 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 6 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 84 ms | 4 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1248 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 345 ms | 60 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 8 ms | 9 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 14 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 360 ms | 3 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 3 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 257 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| Mersin | 36.7, 33.8 | 2015-2025 | 10.4 | 520.3 | 731.1 | 0.0 | 113.5 | 3/2016-2025 |
| Antalya | 36.9, 30.9 | 2015-2025 | 19.8 | 905.6 | 751.8 | 36.9 | 0.7 | 4/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| Mersin | 2015-2025 | 16.2 | 621.3 | 1.6 | 15.7 | 0.9699 |
| Antalya | 2015-2025 | 14.4 | 768.9 | 3.5 | 39.3 | 0.9733 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Adana | citrus | 2025 | 1.931.403 | Diğer Portakallar: 109 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 168 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 64 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 103 Kg/Meyve Veren Ağaç |
| Adana | tomato | 2025 | 119.036 |  |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Mersin | citrus | 2025 | 1.023.122 | Diğer Portakallar: 75 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 138 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 89 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 104 Kg/Meyve Veren Ağaç |
| Mersin | tomato | 2025 | 725.007 |  |
| Mersin | wheat | 2025 | 146.558 | Buğday. Durum Buğdayı Hariç: 250 Kg/Dekar |
| Antalya | citrus | 2025 | 579.511 | Diğer Portakallar: 121 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 134 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 106 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 72 Kg/Meyve Veren Ağaç |
| Antalya | tomato | 2025 | 2.684.609 |  |
| Antalya | wheat | 2025 | 206.089 | Buğday. Durum Buğdayı Hariç: 319 Kg/Dekar |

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
- Mersin / tomato: ekim 01-04, son don en geç 03/03 → hic_bir_yil_sonrasinda_don_yok
- Antalya / tomato: ekim 01-04, son don en geç 15/03 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410; domates (sofralık): 568; narenciye: 741 | 0.98 (2024) |
| Antalya | 1237.0 | 2015-2025 | buğday: 455; domates (sofralık): 656; narenciye: 901 | 0.5455 (2024) |
| Mersin | 1316.0 | 2015-2025 | buğday: 512; narenciye: 897 | 0.76 (2024) |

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
- Mersin: clay_0-5cm_mean 25.9723 %; phh2o_0-5cm_mean 7.0898 pH; sand_0-5cm_mean 36.2646 %; soc_0-5cm_mean 44.9070 g/kg; ocd_0-5cm_250m 38.9118 kg/m3; ocs_0-30cm_250m 45.9255 t/ha; cfvo_0-5cm_250m 20.0835 vol%; wv0033_0-5cm_250m 29.7991 vol%; wv1500_0-5cm_250m 19.4424 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

3 ilde yılın en yüksek aylık öğle THI'si: en düşük 73.7, medyan 84.3, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Antalya | 84.3 | 8 |
| Mersin | 73.7 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 1 ayrı hücre (6 yüksek hücreli nokta elendi): en düşük 83.39, medyan 83.39, en yüksek 83.39.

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

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Adana / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Antalya / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Antalya / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Antalya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Mersin / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (86)

- don / citrus / Adana: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Mersin: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Mersin: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Antalya: don–ekim karşılaştırması bu ürün için yok
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mersin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / tomato / Mersin: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Antalya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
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
- ekonomi / wheat / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Kira: fiyat başka bir ile ait
- pazar / citrus / Adana: işlem görmüş borsa fiyatı yok
- pazar / tomato / Adana: işlem görmüş borsa fiyatı yok
- pazar / citrus / Mersin: işlem görmüş borsa fiyatı yok
- pazar / tomato / Mersin: işlem görmüş borsa fiyatı yok
- pazar / wheat / Mersin: işlem görmüş borsa fiyatı yok
- pazar / citrus / Antalya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Antalya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Antalya: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mersin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Antalya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / citrus / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / tomato / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/citrus**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Adana/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Mersin/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Antalya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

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
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Mersin | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Mersin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Mersin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Antalya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Antalya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Antalya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |

## Bilimsel kanıt

Eşleşen kayıt 9; düzey {'B2': 4, 'B3': 4, 'B1': 1}; bulgu metni okunmamış 9. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- soğuk zincir / soğuk depo: 0 kayıt; yapılmadı: okunmuş bulgu yok
- modifiye atmosfer ambalaj: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **23** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Effects of Different Postharvest Treatments on Storability and Fruit Quality of ‘Angeleno’ Plum** (2026, Manas Journal of Agriculture Veterinary and Life Sciences; lisans: belirtilmemiş) — https://doi.org/10.53518/mjavl.1910992
  - “Weight loss gradually increased during storage, reaching 5.94% at 120 days and 7.18% after a three-day shelf-life period.”

- **Melatonin ve Bazı Bakteri Uygulamalarının Hasat Sonrası ‘Granny Smith’ Elma Çeşidinin Muhafazası Üzerine Etkileri** (2026, DergiPark; lisans: cc-by) — https://openalex.org/W7225846815
  - “The lowest weight loss was observed in the RC521 treatment (2.31%), while the highest was recorded in the control group (3.01%).”

- **Influence of postharvest putrescine application on respiration rate and physicochemical properties of tomato** (2025, BMC Plant Biology; lisans: cc-by-nc-nd) — https://doi.org/10.1186/s12870-025-06613-8
  - “The weight loss rate increased up to 9.31%, putrescine applications reduced this loss to 4.24% especially with the highest dose of 1.5 mM.”

- **Effects of modified atmosphere packaging and putrescine application on postharvest storage and shelf life of ‘Rosy Glow’ apple cultivar** (2025, Journal of Agricultural Faculty of Gaziosmanpasa University; lisans: belirtilmemiş) — https://doi.org/10.55507/gopzfd.1646576
  - “Low levels of weight loss were observed in all applications during the 30th day while losses increased in control treatment after the 60th day (3.58%) and the lowest loss rate (1.27%) was recorded in the MAP + Putrescine application.”
  - “The MAP + Putrescine group showed the lowest loss rate (2.28%) on the 120th day making it the most effective preservation technique.”

- **Effect of postharvest melatonin and salicylic acid applications on quality characteristics and primary and secondary metabolite physiology of tomato fruits** (2025, BMC Plant Biology; lisans: cc-by-nc-nd) — https://doi.org/10.1186/s12870-025-07013-8
  - “RESULTS: With the extension of storage period, the increase in spoilage and ripening symptoms such as weight loss (8.53%), pH increase (5.01) and soluble solids content (SSC) accumulation (4.95%) was observed in tomatoes.”

- **Malatya İli Akçadağ İlçesinde Deprem Sonrası Kayısı Üretiminin Sosyo-Ekonomik Analizi** (2025, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1728249
  - “İşletmelerin ortalama dekara brüt karı 13236.71 TL/da, net karı 9478.84 TL/da ve nispi karı 2.07 olarak hesaplanmıştır.”
  - “Üreticilerin %87.78’inin deprem nedeni ile kuru kayısı üretiminde kayıp yaşadığı ve kaybın normal yıllardaki üretime oranla ortalama %18.52 oranında gerçekleştiği görülmüştür.”

- **Effects of Melatonin and Modified Atmosphere Packaging on Postharvest Quality and Organic Acid Composition of Strawberry Fruits** (2025, Iğdır Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: belirtilmemiş) — https://openalex.org/W7207529504
  - “Depolama süresi sonunda ağırlık kaybının en düşük olduğu uygulama %0.70 ile MAP+Melatonin uygulaması olurken en yüksek kayıp ise %6.55 ile kontrol uygulaması meyvelerinden elde edilmiştir.”

- **Vegetable Losses and Waste Along the Supply Chain and Farmers’ Willingness to Pay for Recycling: Towards to Green Supply Chain** (2024, Tekirdağ Ziraat Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33462/jotaf.1251261
  - “According to the research findings, the loss rates of vegetables produced per hectare in the greenhouse at the farm, wholesaler and retailer levels were respectively 2.2%;”
  - “The loss rates of vegetables produced per hectare in the conventional farm at the farm, wholesaler and retailer levels were 3%, respectively;”

- **Impact of Postharvest Putrescine Treatments on Phenolic Compounds, Antioxidant Capacity, Organic Acid Contents and Some Quality Characteristics of Fresh Fig Fru** (2023, Plants; lisans: cc-by) — https://doi.org/10.3390/plants12061291
  - “At the end of the cold storage, the decay rate and weight loss in the fruit were in the ranges of 1.0-1.6% and 1.0-5.0 %, respectively.”

- **Dondurarak depolamaya karşılık geleneksel depolama yönteminde nar ve portakal sularının toplam antioksidan kapasitelerindeki değişimler** (2023, Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.37908/mkutbd.1131086
  - “Altı ay sonunda ise geleneksel depolama ile depolanan nar ve portakalların antioksidan aktivitelerinde %20 ve %33 oranında kayıp gerçekleşirken dondurucuda depolanan meyve sularının antioksidan aktivitelerinde istatistiksel olarak anlamlı bir değişim gözlenmemiştir.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 34, sayısal bulgu çıkan **16**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Synergistic Antimicrobial Activity of Juniperus excelsa Essential Oil and Streptococcus thermophilus Postbiotic in Inhibiting Foodborne Pathogens in Chicken Mea** (2026, Microorganisms; lisans: cc-by) — https://doi.org/10.3390/microorganisms14020399
  - anlamlilik: “In vitro assays revealed that JEO showed high antimicrobial activity against Gram-positive S. aureus with a zone diameter of 35.50 mm (p < 0.05).”
  - anlamlilik: “Further evaluation of the in vivo antimicrobial efficacy using chicken meat stored at 4 °C revealed that the JEOCFS treatment significantly inhibited microbial growth (p < 0.05).”

- **Linking Pre-Harvest Management to Storage Quality in Table Grape: A Variety-Based Approach** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i2.395-407.8299
  - uygulanabilirlik: “When the data of the Tilki Kuyruğu variety is evaluated, pre-harvest 0.5% C, and 1% C applications can be recommended due to their positive effects on weight loss (day 120 0.5% C: 1.92 % 2021, 1.40% 2022; 1% C: 1.48 % 2021, 1.84 % 2022, berry removal force (day 120 0.5% C: 394.8 gf 2021, 485.3 gf 2…”

- **Effects of tomato cultivars on drying performance and physicochemical quality of organic sun-dried tomatoes** (2026, Turkish Journal of Food and Agriculture Sciences; lisans: cc-by-nc-nd) — https://doi.org/10.53663/turjfas.1903653
  - verim: “In contrast, its effects on antioxidant activity, salt content, and mold–yeast load were limited. ‘Albeni’ and ‘Toro’ cultivars exhibited the highest total soluble solids content (68.93% and 61.97%, respectively), drying yield (8.14% and 8.72%), titratable acidity (5.97% and 5.39%), and lycopene co…”

- **Effects of different coating formulations on the quality and shelf life of lettuce (Lactuca sativa L.)** (2026, International Journal of Food Properties; lisans: cc-by) — https://doi.org/10.1080/10942912.2026.2662781
  - anlamlilik: “At the end of the 10-day storage period, the CsMPs+SeMPs application at 4°C reduced weight loss from 11.59% to 6.42% compared to the control (p < .05).”

- **Long-term evaluation of GF-677 and rootpac series rootstocks on growth, yield, and fruit quality of peach cultivars** (2026, Scientia Horticulturae; lisans: cc-by-nc-nd) — https://doi.org/10.1016/j.scienta.2026.114849
  - girdiler: “Resource use efficiency analyses revealed that Rootpac-20 and Rootpac-40 produced higher yields from the same inputs, enhancing fertilizer, pesticide, and water efficiency.”
  - uygulanabilirlik: “Rootpac-R is recommended for vigorous growth, Rootpac-40 for high yield efficiency in both open-field and protected cultivation systems, and Rootpac-20 for ultra-high-density and industrial processing-oriented production.”

- **Controlled and Modified Atmospheres Combined with 1-MCP Improve Postharvest Quality and Suppress Botrytis cinerea in Cut Roses (Rosa hybrida L.)** (2026, Plants; lisans: cc-by) — https://doi.org/10.3390/plants15101452
  - anlamlilik: “The results indicated that CA conditions in combination with 1-MCP maintained higher SPAD values, improved color stability, and were associated with lower Botrytis incidence (p < 0.01).”

- **Bibliometric Analysis of Research Literature on Pesticide Residue Removal in Strawberry** (2026, Bahçe; lisans: cc-by) — https://doi.org/10.53471/bahce.1932412
  - girdiler: “As a result of the search conducted in the Web of Science database, a total of 124 research articles on pesticide removal in strawberry were identified.”

- **The Effects of Bio‐Fertilizer Applications on Post‐Harvest Fruit Quality in Soilless‐Grown Tomatoes** (2026, Food Science & Nutrition; lisans: cc-by) — https://doi.org/10.1002/fsn3.72075
  - ekonomik: “Tomatoes (Solanum lycopersicum) are widely cultivated for nutrition and economic importance; quality losses of 25%-45% during cold storage pose a significant problem.”

- **Important Post‐Harvest Characteristics of Some Kiwifruits Dried Using Innovative Technology** (2026, Food Science & Nutrition; lisans: cc-by) — https://doi.org/10.1002/fsn3.72128
  - ekonomik: “In addition, not only small fruits (under 80-90 g) but also normal-sized fruits can be sold at higher prices and provide more profit to their growers if they are dried in addition to fresh consumption.”

- **Optimization of Potassium Carbonate and Oil‐Based Dipping Pretreatments to Enhance Drying Rate and Quality of Sun‐Dried and Hot‐Air‐Dried Red Pepper** (2026, Journal of Food Process Engineering; lisans: cc-by-nc-nd) — https://doi.org/10.1111/jfpe.70675
  - girdiler: “Based on the drying time, the optimum dipping solution concentrations to be applied to fresh red peppers before drying were determined as 7.5% potassium carbonate + 7.5% olive oil and 7.5% potassium carbonate + 5% ethyl oleate using the response surface method.”

- **An essential-oil blend delivers dual-action control of grey mold in pomegranate by suppressing Botrytis cinerea and reshaping the husk volatilome** (2026, Current Research in Food Science; lisans: cc-by-nc) — https://doi.org/10.1016/j.crfs.2026.101566
  - uygulanabilirlik: “These observations, together with the known antifungal activity of the oil constituents and the recognized role of C6 and apocarotenoid volatiles in plant defense, suggest that the essential-oil blend controls pomegranate grey mold through a combination of direct antifungal activity and an induced…”

- **Sustainable preservation of shell eggs using ultrasound and electrolyzed water: individual and synergistic effects** (2026, Journal of the Science of Food and Agriculture; lisans: cc-by) — https://doi.org/10.1002/jsfa.71077
  - anlamlilik: “RESULTS: The results demonstrated that all treatments significantly improved quality retention compared to the control (P < 0.05).”

- **Effect of Different Storage Temperatures and Times on the Pollen Quality of Some Old and Modern Garden Rose Genotypes** (2026, Tekirdağ Ziraat Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33462/jotaf.1662571
  - girdiler: “Pollen viability was evaluated using three staining methods: safranin, 2,3,5-triphenyl tetrazolium chloride (TTC), and iodine–potassium iodide (IKI), while germination was assessed using the agar plate method.”

- **Effects of Saffron (Crocus sativus L.) Addition on Physicochemical, Microbiological, and Mineral Characteristics of Vacuum-Packaged Beef Meatballs During Refrig** (2026, Journal of Agricultural Production; lisans: cc-by) — https://doi.org/10.56430/japro.1994674
  - verim: “Meatball samples were prepared in four different formulations: control (0%), 0.25%, 0.50%, and 1% saffron addition, vacuum-packaged, and stored at 4°C for 28 days. pH, moisture, color parameters (L*, a*, and b*), thiobarbituric acid reactive substances (TBARS), and microbiological analyses were per…”
  - anlamlilik: “Saffron level significantly affected pH, moisture, color parameters, TBARS, mineral content, Enterobacteriaceae, and yeast and mold counts (P<0.01), but had no significant effect on total aerobic mesophilic bacteria counts (P>0.05).”
  - anlamlilik: “Storage time significantly affected all physicochemical and microbiological parameters evaluated during storage (P<0.01).”

- **Watermelon seeds harvested from grafted plants have enhanced potential seed longevity** (2026, Seed Science and Technology; lisans: cc-by-nc) — https://doi.org/10.15258/sst.2026.54.3.08
  - girdiler: “This work was conducted to test whether grafting enhances seed longevity in watermelon. ‘Crimson Sweet’ plants grafted onto three different interspecific rootstock hybrids (‘Nun9075’, ‘Carnivor’ and ‘Strongtosa’) and an ungrafted control were grown at two sites, Adana (site 1) and Manisa (site 2).”
  - girdiler: “Seeds were harvested from mature fruits (i.e., 40-45 days after anthesis) and stored hermetically at 35°C with 17.0 ± 0.2% seed moisture content over 56 days.”
  - girdiler: “K i (initial seed lot viability), -1/σ (the rate of viability loss) and p 50 (days to reach 50% viability) were calculated through probit analysis.”
  - girdiler: “The highest longevity was obtained for seeds from plants grafted on ‘Nun9075’, for which K i was 3.28 and 2.85 probits and p 50 was 46 and 40 days for seeds from sites 1 and 2, respectively.”

- **Daily Reservoir Storage Ratio Prediction Using Machine Learning: Germeçtepe Dam, Türkiye** (2026, Water; lisans: cc-by) — https://doi.org/10.3390/w18232974
  - verim: “RNN, GRU, and LSTM yielded RMSE values of 0.82%, 0.88%, and 1.23%, respectively.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **271** yayın; 2010 sonrası 262, açık erişim 206. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Gam Arabik Uygulamasının ‘Owari Satsuma’ Mandarin Çeşidinin Soğukta Muhafazası Üzerine Etkisi | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğ | cc-by | https://doi.org/10.18016/ksutarimdoga.vi.1722368 |
| 2026 | Effects of edible microparticle-based coatings on postharvest quality, ascorbic acid, total phenolic, and total antioxidant capacity of spin | Journal of Food Measurement & Characterization | belirtilmemiş | https://doi.org/10.1007/s11694-025-03990-4 |
| 2026 | Synergistic Antimicrobial Activity of Juniperus excelsa Essential Oil and Streptococcus thermophilus Postbiotic in Inhibiting Foodborne Path | Microorganisms | cc-by | https://doi.org/10.3390/microorganisms14020399 |
| 2026 | Linking Pre-Harvest Management to Storage Quality in Table Grape: A Variety-Based Approach | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i2.395-407.8299 |
| 2026 | Advances in Ozone Oxidation Technology: Mechanisms, Applications, and Challenges in Postharvest Fruit Preservation | Comprehensive Reviews in Food Science and Food Saf | belirtilmemiş | https://doi.org/10.1111/1541-4337.70437 |
| 2026 | Early Morpho-Physiological and Biochemical Indicators of Graft Compatibility in ‘Sakıt 6’ Apricot on Plum Rootstocks | Journal of Plant Growth Regulation | cc-by | https://doi.org/10.1007/s00344-026-12120-3 |
| 2026 | The state’s efforts for effective water storage management to enhance resilience against droughts: case studies from the Bursa District | Elsevier eBooks | belirtilmemiş | https://doi.org/10.1016/b978-0-443-34205-9.00009-3 |
| 2026 | Bafra Ovası Üzerinde Farklı Arazi Kullanımları Altındaki Toprakların Karbon Depolama Potansiyellerinin Belirlenmesi | Türkiye Tarımsal Araştırmalar Dergisi | cc-by-nc-nd | https://doi.org/10.19159/tutad.1821908 |
| 2026 | Postharvest preservation of apples and potatoes using a Dictyosphaerium algal oil emulsion–chitosan hydrogel coating: efficacy against Enter | Materials Today Communications | cc-by | https://doi.org/10.1016/j.mtcomm.2026.115051 |
| 2026 | Development of Quince Peel Extract Loaded Chitosan/PVA‐Based Edible Films for Food Coating | Journal of Food Science | cc-by-nc | https://doi.org/10.1111/1750-3841.71028 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-1346f9db3075194e`, P3, puan 50): **işlem görmüş borsa fiyatı yok** — konu `pazar`, ürün `wheat`, kapsam Antalya.

Arama: 25 kaynak × dil, 2 erişilemedi; 66 ham sonuç, 21 ilgili yayın, 11 yayında aday cümle, 3 yayında ölçülmüş etki; Türkiye adresli 2. Süre 158.9 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Yozgat İlinde Makarnalık Buğday Üretim ve Pazarlama Yapısının İncelenmesi (2020; Anadolu Ege Tarımsal Araştırma Enstitüsü Dergisi; TR; dil tr) — https://doi.org/10.18615/anadolu.834935
   - *oneri:* Ayrıca gelecek yıllardaki makarnalık buğday ekim alanlarında ve üretim miktarında azalmanın olabileceği de göz önünde bulundurularak, özellikle Güneydoğu Anadolu ve Orta Anadolu Bölgeleri’nde makarnalık buğday üretim alanları belirlenerek, bu alanlarda makarnalık buğdaya ayrı bir tarımsal destekleme
2. Exploring the effects, mechanisms, and heterogeneity of cluster agriculture on wheat production technical efficiency: evidence from Ethiopia (2026; Journal of the science of food and agriculture.; ülke bilgisi yok; dil en) — 
   - *olculmus_etki:* Cluster‐farming participants achieved higher mean TE (0.842) than non‐participants (0.738).
   - *oneri:* The aims of policy should be to expand cluster farming participation, strengthen the identified mechanisms of input supply chains, enhance knowledge transfer for yield improvement, and promote collective marketing.
   - *nitel_etki:* Mediation analysis showed that cluster farming enhanced TE primarily through improved yield per hectare, better access to inputs, and higher farm‐gate selling prices.
3. Preços do trigo em alta garantem o retorno do produtor (2022; AgroANALYSIS; ülke bilgisi yok; dil pt) — https://periodicos.fgv.br/agroanalysis/article/view/86637
   - *olculmus_etki:* Mesmo com um aumento de 10,0% nos custos de produção, o produtor de trigo deve registar um lucro médio de R$ 795,05 por hectare na safra 2020/21.
4. Volatilidade e Transmissão dos Preços Internacionais do Trigo para os Preços Domésticos do Trigo e Derivados no Brasil (2018; Future Studies Research Journal Trends and Strategies; BR; dil pt) — https://doi.org/10.24023/futurejournal/2175-5825/2018.v10i1.334
   - *olculmus_etki:* No curto prazo, o modelo VEC indicou que uma hipotética variação de 1% no preço do trigo argentino levaria a um aumento de 1,34%, no preço do trigo brasileiro, e a variação de 1% no preço do trigo norte-americano, ampliaria em 1,29% a variação do preço da farinha de trigo no Brasil.
5. FROM GOVERNMENT OUTLAYS TO FARM GATE: REVISITING THE IMPACT OF U.S. FARM PROGRAMS ON WHEAT SPOT PRICE VOLATILITY (2025; International Journal of Professional Business Review; ülke bilgisi yok; dil —) — https://doi.org/10.26668/businessreview/2025.v10i7.5566
   - *oneri:* Results and Discussion: Our empirical findings suggest that the government does, in fact, respond to volatility in wheat prices.
   - *oneri:* Conversely, when wheat prices are high, government outlays remain largely unaffected, suggesting a more market-oriented approach with limited government involvement.
   - *nitel_etki:* When wheat prices are relatively low, government outlays increase in response to price volatility, indicating more active intervention.
6. Abschätzung der Chancen aus der Förderung von Biokraftstoffen für die ländlichen Regionen in Nordrhein-Westfalen (2006; bonndoc (University of Bonn); ülke bilgisi yok; dil de) — http://hdl.handle.net/20.500.11811/1231
   - *oneri:* Damit eine Steigerung der Wertschöpfung im Ländlichen Raum in NRW durch die Biokraftstoffe/ Bioenergie realisiert werden kann, sollten die Landwirte zu Energiewirten werden.
   - *oneri:* Hier wäre der Aufbau eines Kompetenzzentrums mit regionalen Agenturen in den verschiedenen Agrarlandschaften (Regionalmanagement Nachwachsende Rohstoffe) als optimaler Förderansatz zu empfehlen.
   - *oneri:* Es zeigt sich, dass die nachhaltige Nutzung der Nachwachsenden Rohstoffe ein Querschnittsthema darstellt, und entsprechend sollte die weitere Forschung integrativ und entlang der Produktionskette ausgerichtet sein.
7. Minimum Support Price and Farm-Level Losses: Evidence from Wheat Farmers in Punjab, Pakistan (2026; —; PK; dil en) — https://doi.org/10.66843/zdtp7300
   - *oneri:* Collectively, these findings suggest that the incomestabilization potential of MSP schemes is dependent not on the announced price level alone, but also on the institutional infrastructure which govern procurement access, intermediation, and the temporal distribution of sales.
   - *nitel_etki:* Decomposing the price gap, we find that sales intermediated through commission agents were associated with significantly lower realized prices relative to direct local market sales, consistent with incomplete competition at the farm-gate.
8. BUĞDAY ÜRETİCİLERİNİN YÖNETSEL, ÜRETİMSEL, İKTİSADİ VE PAZARLAMA PROBLEMLERİ ÜZERİNE KARS İLİNDE BİR ARAŞTIRMA (2013; Kafkas Üniversitesi Sosyal Bilimler Enstitüsü Dergisi; ülke bilgisi yok; dil tr) — https://dergipark.org.tr/tr/pub/sbedergi/issue/11261/134567
   - *oneri:* Araştırmanın önemi, tarım ve hayvancılığın ekonominin temelini oluşturduğu Kars ilindeki buğday verimini arttırıcı öneriler getiren ilk çalışma olmasıdır.
   - *oneri:* Netice itibariyle, bölgede oldukça düşük olan verimi arttırıcı öneriler getirilmiştir.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=bu%C4%9Fday%20pazarlama%20%C3%BCretici%20fiyat%C4%B1), [DergiPark](https://dergipark.org.tr/tr/search?q=bu%C4%9Fday%20pazarlama%20%C3%BCretici%20fiyat%C4%B1), [HAL](https://hal.science/search/index/?q=bu%C4%9Fday%20pazarlama%20%C3%BCretici%20fiyat%C4%B1), [AGRIS](https://agris.fao.org/search/en?query=bu%C4%9Fday%20pazarlama%20%C3%BCretici%20fiyat%C4%B1)
