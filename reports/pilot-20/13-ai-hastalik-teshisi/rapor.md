# Pilot 13 — AI hastalık teşhisi

**Soru:** Yapay zekâ ve akıllı telefonla bitki hastalığı teşhisi Türkiye ürünlerinde (domates, narenciye, buğday) saha koşullarında ne kadar doğru, ilaç kullanımını azaltır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-yz-bitki-hastaligi-20261213T181123Z-62be3742` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | uretim (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 5 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 116 |
| Veri | uretim, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yapılmadı — TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok; maliyet hesabı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 8, düzey {'B2': 4, 'B3': 4} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 3 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 8.5 sn / 201.3 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Yapay zekâ ve akıllı telefonla bitki hastalığı teşhisi Türkiye ürünlerinde (domates, narenciye, buğday) saha koşullarında ne kadar doğru, ilaç kullanımını azaltır mı?

Görev: `v7-yz-bitki-hastaligi-20261213T181123Z-62be3742` · iç analiz, yayın yok · 2026-12-13T18:11:23Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 7158 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 1215 ms |  |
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
| uretim | tamam | 1198 ms | 1 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 12 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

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

## Eksik bilgiler (3)

- uretim / citrus / Konya: MEDAS'ta kayıt yok
- Türkiye saha görüntü veri seti: bu konu için uzman motor ya da veri yok
- ilaç kullanımına etki ölçümü: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Antalya/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/tomato**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/citrus**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Bilimsel kanıt

Eşleşen kayıt 8; düzey {'B2': 4, 'B3': 4}; bulgu metni okunmamış 8. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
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

- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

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
