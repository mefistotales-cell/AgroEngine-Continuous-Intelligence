# Pilot 13 — AI hastalık teşhisi

**Soru:** Yapay zekâ ve akıllı telefonla bitki hastalığı teşhisi Türkiye ürünlerinde (domates, narenciye, buğday) saha koşullarında ne kadar doğru, ilaç kullanımını azaltır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-yz-bitki-hastaligi-20261213T182128Z-8654e455` |
| İller | Antalya, Adana, Konya |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 36 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 116 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 8, düzey {'B2': 4, 'B3': 4} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 89 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 10.1 sn / 189.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Yapay zekâ ve akıllı telefonla bitki hastalığı teşhisi Türkiye ürünlerinde (domates, narenciye, buğday) saha koşullarında ne kadar doğru, ilaç kullanımını azaltır mı?

Görev: `v7-yz-bitki-hastaligi-20261213T182128Z-8654e455` · iç analiz, yayın yok · 2026-12-13T18:21:28Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 7080 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2874 ms |  |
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
| iklim | tamam | 532 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 6 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 85 ms | 4 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1277 ms | 1 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 322 ms | 60 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.; Çok yıllık ürün (citrus): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.; SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına konmaz (yıl, kapsam ve birim farklı olabilir). |
| pazar | tamam | 8 ms | 9 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 349 ms | 3 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 3 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 271 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Antalya | 36.9, 30.9 | 2015-2025 | 19.8 | 905.6 | 751.8 | 36.9 | 0.7 | 4/2016-2025 |
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Antalya | 2015-2025 | 14.4 | 768.9 | 3.5 | 39.3 | 0.9733 |
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Antalya | tomato | 2025 | 2.684.609 |  |
| Antalya | citrus | 2025 | 579.511 | Diğer Portakallar: 121 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 134 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 106 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 72 Kg/Meyve Veren Ağaç |
| Antalya | wheat | 2025 | 206.089 | Buğday. Durum Buğdayı Hariç: 319 Kg/Dekar |
| Adana | tomato | 2025 | 119.036 |  |
| Adana | citrus | 2025 | 1.931.403 | Diğer Portakallar: 109 Kg/Meyve Veren Ağaç; Greyfurt (Altıntop): 168 Kg/Meyve Veren Ağaç; Limon Ve Misket Limonu: 64 Kg/Meyve Veren Ağaç; Mandalina (Diğer): 103 Kg/Meyve Veren Ağaç |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Konya | tomato | 2025 | 765.150 |  |
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |

## Üretim, alan ve ağaç varlığı (TAGEM/TOB SPB; her kaydın en son yılı)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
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

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Antalya / tomato: ekim 01-04, son don en geç 15/03 → hic_bir_yil_sonrasinda_don_yok
- Adana / tomato: ekim 01-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Konya / tomato: ekim 11-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410; domates (sofralık): 568; narenciye: 741 | 0.98 (2024) |
| Antalya | 1237.0 | 2015-2025 | buğday: 455; domates (sofralık): 656; narenciye: 901 | 0.5455 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518; domates (sofralık): 689 | 0.56 (2024) |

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

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

3 ilde yılın en yüksek aylık öğle THI'si: en düşük 77.5, medyan 84.3, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Antalya | 84.3 | 8 |
| Konya | 77.5 | 7 |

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
| tomato | Tomatoes | 2026-10 | 19.85 | 15.73–64.33 (2025-11–2026-10) | 17.36 | TL/kg |
| citrus | Grapefruits | 2026-10 | 10.18 | 9.78–30.11 (2024-11–2026-10) | 30.11 | TL/kg |
| citrus | Lemons and limes | 2026-10 | 9.57 | 8.43–51.91 (2025-01–2026-10) | 30.76 | TL/kg |
| citrus | Mandarins | 2026-10 | 8.05 | 6.51–19.53 (2024-02–2026-10) | 13.1 | TL/kg |
| citrus | Oranges | 2026-04 | 17.94 | 13.25–20.66 (2024-11–2026-04) | 19.12 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Adana / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Antalya / citrus: işlem görmüş fiyat 0; hal bülteninde yok
- Antalya / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Antalya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / tomato: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (89)

- don / citrus / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Adana: don–ekim karşılaştırması bu ürün için yok
- don / citrus / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- su / Antalya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / citrus / Konya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- uretim / citrus / Konya: MEDAS'ta kayıt yok
- ekonomi / tomato / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Kira: fiyat başka bir ile ait
- ekonomi / tomato / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- ekonomi / tomato / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / citrus / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / citrus / Konya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Kira: fiyat başka bir ile ait
- pazar / tomato / Antalya: işlem görmüş borsa fiyatı yok
- pazar / citrus / Antalya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Antalya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Adana: işlem görmüş borsa fiyatı yok
- pazar / citrus / Adana: işlem görmüş borsa fiyatı yok
- pazar / tomato / Konya: işlem görmüş borsa fiyatı yok
- pazar / citrus / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- hayvancilik / Antalya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / citrus / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / tomato / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- Türkiye saha görüntü veri seti: bu konu için uzman motor ya da veri yok
- ilaç kullanımına etki ölçümü: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Antalya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Antalya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/citrus**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 4'ü eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir hesaplanmadı: verim birimi Kg/Meyve Veren Ağaç; kg/da'ya çevrilmedi — SPB'de il alanı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) ve ağaç sayısı (EK 2.12, EK 2.14, EK 2.18, EK 3.11, EK 4.15) var, ancak alan genç (meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor.
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/citrus**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Antalya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Antalya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Antalya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Adana | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Adana | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Adana | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Konya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Konya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Konya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Konya | citrus (Diğer ürünler) | 2025 | 244.0 | — |
| Konya | citrus (Diğer ürünler) | 2026 | 367.0 | — |
| Konya | citrus (Diğer ürünler) | 2027 | 442.0 | — |
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |

## Bilimsel kanıt

Eşleşen kayıt 8; düzey {'B2': 4, 'B3': 4}; bulgu metni okunmamış 8. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Antalya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/citrus: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- akıllı telefon uygulaması: 0 kayıt; yapılmadı: okunmuş bulgu yok
- drone görüntüsü: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 32, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Artificial intelligence in soil salinity monitoring and management: Current practices and future directions** (2026, Agronomy Journal; lisans: belirtilmemiş) — https://doi.org/10.1002/agj2.70441
  - verim: “Furthermore, AI‐integrated irrigation systems can reduce water use by up to 30% while increasing crop yields.”

- **GLORIF1, a global river flow dataset created by integrating process-based modelling and machine learning** (2026, Scientific Data; lisans: cc-by) — https://doi.org/10.1038/s41597-026-07658-6
  - uygulanabilirlik: “With its global coverage and public accessibility, GLORIF1 can be used to support more accurate hydrological and water-related studies, making it a valuable resource for global hydrology studies.”

- **Integrating experimental and python-based machine learning analyses to evaluate growth, morpho-physiological responses and nutrient dynamics of buxus species in** (2026, Scientific Reports; lisans: cc-by) — https://doi.org/10.1038/s41598-026-67947-3
  - girdiler: “Wool fertilizer was applied at four doses (0, 50, 100, and 200 g pot⁻¹), and growth, root architecture, chlorophyll content, and leaf and root nutrient concentrations were evaluated.”
  - girdiler: “Leaf potassium concentrations increased by 48.6% in B. sempervirens and 128.2% in B. balearica, while chlorophyll content increased by 29.8% in B. balearica at 100 g.”

- **Growth, nutrient dynamics, and root architecture responses of Buxus sempervirens to chemical and biofertilizer applications: an integrated experimental and mach** (2026, BMC Plant Biology; lisans: cc-by-nc-nd) — https://doi.org/10.1186/s12870-026-09942-4
  - girdiler: “RESULTS: Nitrogen was the most effective treatment, increasing plant height (25%), plant width (34%), shoot length (29%), and leaf length (18%) relative to the control.”
  - girdiler: “Shoot number was also numerically higher under nitrogen (51%), although the overall treatment effect was not significant.”
  - girdiler: “Potassium was the second most effective, improving plant height (25%), plant width (33%), and shoot length (9%) compared with the control.”

- **Daily Reservoir Storage Ratio Prediction Using Machine Learning: Germeçtepe Dam, Türkiye** (2026, Water; lisans: cc-by) — https://doi.org/10.3390/w18232974
  - verim: “RNN, GRU, and LSTM yielded RMSE values of 0.82%, 0.88%, and 1.23%, respectively.”

- **Effect of vermicompost application on the development of plant properties and root architecture analysis with machine learning in Buxus herlandii** (2025, Folia Horticulturae; lisans: cc-by-nc-nd) — https://doi.org/10.2478/fhort-2025-0005
  - girdiler: “The highest nitrogen (31%) and manganese (57%) values were found at 10 mL · pot −1.”
  - girdiler: “Phosphorus (–41%) and magnesium (40%) were lowest at 80 mL · pot −1, while zinc (–46%) was lowest at 10 mL · pot −1.”
  - girdiler: “The highest potassium content was recorded at 40 mL · pot −1 (58%).”

- **Early detection of Cercospora beticola and powdery mildew diseases in sugar beet using uncrewed aerial vehicle-based remote sensing and machine learning** (2025, PeerJ; lisans: cc-by) — https://doi.org/10.7717/peerj.19530
  - girdiler: “To effectively evaluate different detection methods in agricultural contexts, the study targeted two key areas: (1) monitoring Cercospora in fields without pesticide application, utilizing the Metos climate station early warning system alongside UAV-based image analysis, and (2) monitoring powdery…”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **116** yayın; 2010 sonrası 112, açık erişim 83. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Artificial intelligence-based modeling for accurate leaf area estimation in olive (Olea europaea L.) cultivars | PLoS ONE | cc-by | https://doi.org/10.1371/journal.pone.0339865 |
| 2026 | Age recognition of a semi-pelagic fish (Carangiformes: Carangidae) using a Swin Transformer and Gaussian Process Classifier with otolith ima | Fisheries Research | cc-by-nc-nd | https://doi.org/10.1016/j.fishres.2026.107658 |
| 2026 | Comparison of soil property predictions in Lithuanian croplands using UAV, satellite, EMI data and machine learning | Computers and Electronics in Agriculture | other-oa | https://doi.org/10.1016/j.compag.2026.111543 |
| 2026 | Machine learning–driven discovery of host genetic factors for paratuberculosis in goats within the one health framework | BMC Veterinary Research | cc-by-nc-nd | https://doi.org/10.1186/s12917-026-05430-x |
| 2026 | Comparison of Machine Learning and Empirical Methods for Data-Efficient Estimation of Reference Evapotranspiration in a Semiarid Region | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10693 |
| 2026 | Determınıng the Water Level of Çamgazi Dam (Adıyaman) Reservoır Usıng Artıfıcıal Intellıgence Methods; A Case Study of Türkiye | International Journal of Engineering and Advanced  | cc-by | https://doi.org/10.37745/ijeats.13/vol14n12140 |
| 2026 | Instance segmentation of different spatial resolution satellite images with Mask R-CNN integration | Acta Geodaetica et Geophysica | belirtilmemiş | https://doi.org/10.1007/s40328-026-00498-1 |
| 2026 | Artificial Intelligence for Sustainable Agriculture: Early Disease Detection in Vineyards | — | cc-by-nc | https://doi.org/10.2991/978-94-6239-666-1_12 |
| 2026 | Acute, synergistic and antagonistic effects of some aromatic compounds and essential oils on Planococcus citri by machine learning and featu | Journal of Pest Science | cc-by | https://doi.org/10.1007/s10340-026-02049-7 |
| 2026 | Artificial intelligence in soil salinity monitoring and management: Current practices and future directions | Agronomy Journal | belirtilmemiş | https://doi.org/10.1002/agj2.70441 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-2fa69b32a04d3052`, P2, puan 30): **bu konu için uzman motor ya da veri yok** — konu `Türkiye saha görüntü veri seti`, ürün `—`, kapsam Türkiye.

Arama: 4 kaynak × dil, 0 erişilemedi; 10 ham sonuç, 10 ilgili yayın, 3 yayında aday cümle, 1 yayında ölçülmüş etki; Türkiye adresli 4. Süre 34.8 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Korunga (Onobrychis viciifolia) Gelişim Evrelerinin Makine Öğrenmesiyle Sınıflandırılması için Referans Tabanlı Sentetik Veri Seti (2026; Journal of Agriculture; TR; dil tr) — https://doi.org/10.46876/ja.2072266
   - *olculmus_etki:* Standartlaştırılmış veride K-means kümeleme üç evreyi hatasız ayırmış (düzeltilmiş Rand indeksi = 1.000; k = 3 için ortalama silhouette genişliği = 0.772); Destek Vektör Makineleri (SVM), Rassal Ormanlar (RF) ve Aşırı Gradyan Artırma (XGBoost) algoritmaları test setinde 1.000 doğruluk sağlamıştır.
   - *olculmus_etki:* Duyarlılık analizinde, evre içi varyans n = 182 varsayımıyla artırıldığında doğruluk 0.817–0.850 düzeyine gerilemiş ve fiziksel olarak olanaksız gözlemler ortaya çıkmıştır.
2. Reçeteden Kotaya: Türkiye İlaç ve OTC Sektörünün Görünmeyen Saha Ekonomisi (2026; Zenodo (CERN European Organization for Nuclear Research); TR; dil tr) — https://doi.org/10.5281/zenodo.22739233
   - *oneri:* Bu çalışma, Türkiye’de ilaç ve OTC ürünlerinin üreticiden hastaya uzanan tanıtım, tavsiye, reçeteleme, satış ve dağıtım zincirinde ortaya çıkan ticari, etik, hukuki ve örgütsel gerilimleri eleştirel bir uygulayıcı perspektifiyle incelemektedir.
   - *oneri:* Tıbbi tanıtım temsilcilerinin çalışma koşulları ve performans baskısı; kota ve ziyaret hedefleri; CRM, GPS ve dijital çalışan gözetimi; hekim reçeteleme kararlarının çevresindeki tanıtım dinamikleri; eczanelerde OTC ve takviye edici gıda tavsiyeleri; iskonto, mal fazlası ve stok yükleme uygulamaları
3. İnsansız Hava Aracı ve Görüntü İşleme Destekli Yasaklı Bitki Tespiti (2026; Savunma Bilimleri Dergisi; TR; dil tr) — https://doi.org/10.17134/khosbd.1886801
   - *oneri:* Önerilen çalışma ile tarım arazilerinde ekilmesi yasak olan bitkilerin tespiti yapılarak erken müdahale edilmesinin avantajı sağlanacaktır.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=T%C3%BCrkiye%20saha%20g%C3%B6r%C3%BCnt%C3%BC%20veri%20seti), [DergiPark](https://dergipark.org.tr/tr/search?q=T%C3%BCrkiye%20saha%20g%C3%B6r%C3%BCnt%C3%BC%20veri%20seti), [HAL](https://hal.science/search/index/?q=T%C3%BCrkiye%20saha%20g%C3%B6r%C3%BCnt%C3%BC%20veri%20seti), [AGRIS](https://agris.fao.org/search/en?query=T%C3%BCrkiye%20saha%20g%C3%B6r%C3%BCnt%C3%BC%20veri%20seti)
