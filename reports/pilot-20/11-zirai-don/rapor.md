# Pilot 11 — Zirai don

**Soru:** Akdeniz, İç Anadolu ve Doğu Anadolu'da zirai don riski ekim takvimiyle nasıl örtüşüyor; hangi ürün ve illerde don koruması öncelikli?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-zirai-don-20261213T180711Z-233d173f` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), uretim (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 10 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 27 |
| Veri | iklim, don, uretim, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yapılmadı — TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok; maliyet hesabı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 12, düzey {'B2': 5, 'B3': 7} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 12 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 11.6 sn / 193.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Akdeniz, İç Anadolu ve Doğu Anadolu'da zirai don riski ekim takvimiyle nasıl örtüşüyor; hangi ürün ve illerde don koruması öncelikli?

Görev: `pilot20-zirai-don-20261213T180711Z-233d173f` · iç analiz, yayın yok · 2026-12-13T18:07:11Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 9087 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2322 ms |  |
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
| iklim | tamam | 668 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 10 |  |
| uretim | tamam | 1634 ms | 2 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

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

## Eksik bilgiler (12)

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
- uretim / citrus / Konya: MEDAS'ta kayıt yok
- uretim / citrus / Malatya: MEDAS'ta kayıt yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/maize**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/maize**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/maize**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Bilimsel kanıt

Eşleşen kayıt 12; düzey {'B2': 5, 'B3': 7}; bulgu metni okunmamış 12. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil).
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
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
- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 27 yayın seçildi; özeti olan 21, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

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
