# Pilot 18 — AB/Türkiye destekleri

**Soru:** Konya ve Adana'da buğday, mısır, pamuk ve ayçiçeğinde Türkiye tarımsal destekleri üretici gelirinin ne kadarını oluşturuyor; AB proje fonlarından (CORDIS) Türkiye ortaklı tarım projeleri hangi alanlarda?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-destekler-20261213T180835Z-23727114` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 19 izlenebilir kaynak (adres + SHA-256), 1 DOI; Bakanlık/TAGEM künye eşleşmesi 64 |
| Veri | uretim, ekonomi, pazar, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 1 yayın, 2020 sonrası 1 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 9, düzey {'B2': 4, 'B3': 5} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 58 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 6.1 sn / 182.5 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Konya ve Adana'da buğday, mısır, pamuk ve ayçiçeğinde Türkiye tarımsal destekleri üretici gelirinin ne kadarını oluşturuyor; AB proje fonlarından (CORDIS) Türkiye ortaklı tarım projeleri hangi alanlarda?

Görev: `pilot20-destekler-20261213T180835Z-23727114` · iç analiz, yayın yok · 2026-12-13T18:08:35Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 4327 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 1602 ms |  |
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
| uretim | tamam | 1266 ms | 1 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 303 ms | 51 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 12 ms | 6 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 7 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 13 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Konya | maize | 2025 | 1.900.999 | Mısır: 1185 Kg/Dekar |
| Konya | sunflower | 2025 | 217.045 | Ayçiçeği Tohumu (Yağlık): 347 Kg/Dekar |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Adana | cotton | 2025 | 46.550 | Pamuk. Çırçırlanmamış (Kütlü): 466 Kg/Dekar |
| Adana | sunflower | 2025 | 160.541 | Ayçiçeği Tohumu (Yağlık): 224 Kg/Dekar |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| maize | Maize | 2026-10 | 14.45 | 11.06–14.45 (2025-11–2026-10) | 11.04 | TL/kg |
| cotton | Cotton (not ginned) | 2026-10 | 36.92 | 27.17–36.92 (2025-11–2026-10) | 28.28 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / cotton: işlem görmüş fiyat 3; hal bülteninde yok; Kütlü Pamuk (40 Rand. Makine Toplama) 38.0–39.5 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. 1B (51-52R) 93.0–94.0 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. Eks.(41R) 94.0–95.0 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / maize: işlem görmüş fiyat 2; hal bülteninde yok; Mısır (1.Sınıf Serbest Piyasa Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09); Mısır (1.Sınıf TÜRİB Ort. Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / sunflower: işlem görmüş fiyat 1; hal bülteninde yok; Ayçiçeği (40 Rand. Serbest Piyasa Fiyatı) 32.5–33.5 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Konya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / sunflower: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (58)

- uretim / cotton / Konya: MEDAS'ta kayıt yok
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
- ekonomi / sunflower / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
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
- ekonomi / sunflower / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Adana: Kira: fiyat başka bir ile ait
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / maize / Konya: işlem görmüş borsa fiyatı yok
- pazar / cotton / Konya: işlem görmüş borsa fiyatı yok
- pazar / sunflower / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- pazar / sunflower: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13106.1–17123.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Konya/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/sunflower**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/cotton**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12661.22–17204.72 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/sunflower**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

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
| Konya | sunflower (Ayçiçeği (yağlık)) | 2025 | 366.0 | planli_uretim: 366, yeralti_su_kisiti: 292.8, yerli_sertifikali_tohum: 146.4 |
| Konya | sunflower (Ayçiçeği (yağlık)) | 2026 | 550.5 | planli_uretim: 550.5, yeralti_su_kisiti: 440.4, yerli_sertifikali_tohum: 220.2 |
| Konya | sunflower (Ayçiçeği (yağlık)) | 2027 | 663.0 | planli_uretim: 663, yeralti_su_kisiti: 530.4, yerli_sertifikali_tohum: 265.2 |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Adana | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Adana | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Adana | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Adana | sunflower (Ayçiçeği (yağlık)) | 2025 | 366.0 | planli_uretim: 366, yeralti_su_kisiti: 292.8, yerli_sertifikali_tohum: 146.4 |
| Adana | sunflower (Ayçiçeği (yağlık)) | 2026 | 550.5 | planli_uretim: 550.5, yeralti_su_kisiti: 440.4, yerli_sertifikali_tohum: 220.2 |
| Adana | sunflower (Ayçiçeği (yağlık)) | 2027 | 663.0 | planli_uretim: 663, yeralti_su_kisiti: 530.4, yerli_sertifikali_tohum: 265.2 |

## Bilimsel kanıt

Eşleşen kayıt 9; düzey {'B2': 4, 'B3': 5}; bulgu metni okunmamış 9. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/sunflower: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/sunflower: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Kaynaklar

- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir
- dugmeci-2020-konya-aycicegi:01 (maliyet_kaynagi) — https://doi.org/10.30910/turkjans.708919 · adres_var_ozet_yok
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
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- Adana Ticaret Borsası (borsa_bulteni, 2026-12-09) — https://adanatb.org.tr/wp-content/uploads/2026/12/09122026.pdf · sha256 d820a61c4bb8 · izlenebilir
- TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2) (resmi_istatistik, 2024-01–2026-10) — https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019 · sha256 9a06048d5795 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **1** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Analysis of canola (rapeseed) production cost and income in context of oilseeds production support policies: A case study from Trakya region of Turkey** (2020, Ekonomika poljoprivrede; lisans: cc-by-sa) — https://doi.org/10.5937/ekopolj2002483y
  - “In this study, the average production costs of canola were calculated as 600.13 US$ ha-1.”
  - “Gross profit and net profit excluding support payments were found as 515.98 and 310.32 US$ ha-1, respectively.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 35, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Patates Üretiminde Sertifikalı Tohum Kullanımını Etkileyen Faktörler ve Politika Tercihlerinin Analizi** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1947964
  - girdiler: “Bulgulara göre, sertifikalı tohum kullanan üreticilerin %76.74’ünün her yıl, %11.63’ünün ise iki yılda bir sertifikalı tohum kullanmayı tercih ettiği belirlenmiştir.”
  - girdiler: “Sertifikalı tohum kullanmayan üreticilerin %37.88’inin bu tohumu kullanmayı hiç tercih etmediği, hem sertifikalı hem de sertifikasız tohum kullanan üreticilerin yaklaşık yarısının 2–3 yılda bir sertifikalı tohum kullanımını tercih ettiği görülmüştür.”

- **The dynamic effects of price delays on soybean production in Türkiye** (2026, Ciência Rural; lisans: cc-by) — https://doi.org/10.1590/0103-8478cr20250297
  - verim: “The explanatory power of lagged price changes in soybean production changes was found to be 81%.”
  - verim: “According to the model, only 37% of the variation in soybean production can be explained by changes in lagged prices.”

- **Türkiye’de Yeraltı Suyu Kısıtı Destekleri ve Suya Göre Üretim Planlaması: Alakova YAS Sulaması Örneği** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i10.3081-3090.9425
  - girdiler: “Alakova’nın 2021–2025 dönemindeki sulama performansı ve ürün deseni DSİ verileriyle değerlendirilmiş; alternatif ürünlerin su tasarrufu potansiyeli, Konya Kapalı Havzası Sektörel Su Tahsis Planı’nda yer alan net sulama suyu ihtiyaçları kullanılarak hesaplanmıştır.”
  - girdiler: “Macar fiği için 174,6 mm net sulama suyu ihtiyacı esas alınmış; bu ürüne geçişte mısırın dane veya silajlık olmasına bağlı olarak 439–554 bin m³ teorik net su tasarrufu sağlanabileceği belirlenmiştir.”

- **A research on agricultural land market in Turkey** (2022, Ciência Rural; lisans: cc-by) — https://doi.org/10.1590/0103-8478cr20210491
  - ekonomik: “In this study, the socio-economic characteristics of the farmers who made agricultural land purchases and sales (230 farmers) in September, October and November of 2019 in Konya province and the structural developments after the new land law were examined, and the factors affecting their perspectiv…”

- **Tarım Arazilerinin Değeri Üzerine Etki Eden Faktörlerin Analizi: Ankara İli Evren İlçesi Örneği** (2021, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v9i5.848-854.4266
  - verim: “Araştırma sonucuna göre arazi değerini etkileyen faktörler, arazi verimliliği %19,63, arazi genişliği %9,60, arazi şekli %4,47, arazi eğimi %3,63, arazinin yola uzaklığı %2,57, arazinin yerleşim yerine uzaklığı %2,84, arazinin sulama olanakları %30,38, arazi satışının hareketli olması %3,31, arazin…”

- **Kırsal kalkınma kapsamında, genç çiftçi projeleri ile desteklenen küçükbaş hayvancılık işletmelerinin sosyo-ekonomik analizi** (2021, Eurasian journal of veterinary sciences; lisans: belirtilmemiş) — https://doi.org/10.15312/eurasianjvetsci.2021.353
  - ekonomik: “Proje kapsamında işletmelere 2016 yılında ayni olarak verilen 40 küçükbaş hayvanın (2 erkek+38 dişi) projenin kontrol ve denetim süresi sonundaki akıbetleri, bu süreçten sonra işletmelerden ne kadarının faaliyetine devam ettiği; devam eden işletmelerin sosyal ve ekonomik açıdan durumları ve sürdürü…”
  - ekonomik: “İşletme sahiplerinin ortalama 30 yaşında olduğu, % 98'inin evli, % 86'sının kadın, % 90'dan fazlasının ortaokul sonuna kadar eğitim gören, gelir seviyesi düşük genç çiftçilerden oluştuğu saptanmıştır.”
  - ekonomik: “Öneri: Genç çiftçi projesi sayesinde Türkiye'de uygulanan küçükbaş hayvancılık projelerinin % 85'inin faaliyetini sürdürmesi olumlu bir durum olsa da, genç çiftçilerin kendi içinde ve kamu kurum/kuruluşları ile işbirliği yapabileceği, sosyal ve ekonomik haklarını savunabilecekleri sivil toplum kuru…”

- **Ağri İli Merkez İlçe Tarim Arazilerinde Kapitalizasyon Oranının Tespiti** (2018, Alınteri Zirai Bilimler Dergisi; lisans: belirtilmemiş) — https://doi.org/10.28955/alinterizbd.384530
  - ekonomik: “Ağrı ili merkez ilçeye bağlı köylerde ortalama net gelir kuru tarla, sulu tarla ve çayır arazilerinde sırasıyla 42.76, 71.69 ve 71.50 ₺ da-1 olarak hesaplanmıştır.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **64** yayın; 2010 sonrası 62, açık erişim 54. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Unintended Effects of Water‐Saving Policy: Irrigated Corn Expansion in Türkiye | Australian Journal of Agricultural and Resource Ec | belirtilmemiş | https://doi.org/10.1111/1467-8489.70090 |
| 2026 | Patates Üretiminde Sertifikalı Tohum Kullanımını Etkileyen Faktörler ve Politika Tercihlerinin Analizi | Tarım Ekonomisi Araştırmaları Dergisi | belirtilmemiş | https://doi.org/10.61513/tead.1947964 |
| 2026 | The dynamic effects of price delays on soybean production in Türkiye | Ciência Rural | cc-by | https://doi.org/10.1590/0103-8478cr20250297 |
| 2026 | Türkiye’de Yeraltı Suyu Kısıtı Destekleri ve Suya Göre Üretim Planlaması: Alakova YAS Sulaması Örneği | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i10.3081-3090.9425 |
| 2026 | Türkiye’de Tarımsal Destekler ve Üretim İlişkisi | Özgür Yayınları eBooks | cc-by | https://doi.org/10.58830/ozgur.pub1520.c6137 |
| 2026 | The impact of rural investment: an evaluation of support programs for fresh tea processors in Türkiye | Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi | belirtilmemiş | https://doi.org/10.37908/mkutbd.1928132 |
| 2025 | Geographical Indication Regulations and Practices in Türkiye | Springer eBooks | cc-by-nc-sa | https://doi.org/10.1007/978-3-031-71641-6_11 |
| 2025 | Dijital Dönüşüm ve Yapay Zekanın Tarım Politikası ve Uygulamalarındaki Yeri | Sayıştay Dergisi | cc-by-nc-nd | https://doi.org/10.52836/sayistay.1792920 |
| 2024 | KAMU KAYNAĞI BAĞLAMINDA DESTEKLEME ÖDEMELERİNİN HACZİNE İLİŞKİN HUKUKİ ANALİZ | Kırıkkale Hukuk Mecmuası | cc-by-nc | https://doi.org/10.59909/khm.1326046 |
| 2024 | Impact of Young Farmers Supports on the Young Farmers’ Willingness to Continue Farm Activities: A Case of TR52 Region in Türkiye | New Medit | cc-by | https://doi.org/10.30682/nm2401g |
