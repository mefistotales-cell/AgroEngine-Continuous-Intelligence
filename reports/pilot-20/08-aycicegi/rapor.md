# Pilot 08 — Ayçiçeği

**Soru:** Trakya ve Konya'da ayçiçeği üretiminde maliyet, verim, kuraklık ve fiyat riski nasıl; kuraklığa dayanıklı çeşit ve azaltılmış toprak işleme geliri korur mu?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-aycicegi-20261213T181645Z-aca74fa2` |
| İller | Edirne, Tekirdağ, Kırklareli, Konya |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 23 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 78 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 8 yayın, 2020 sonrası 6 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 1, düzey {'B3': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 21 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 47 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 5.3 sn / 168.6 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Trakya ve Konya'da ayçiçeği üretiminde maliyet, verim, kuraklık ve fiyat riski nasıl; kuraklığa dayanıklı çeşit ve azaltılmış toprak işleme geliri korur mu?

Görev: `pilot20-aycicegi-20261213T181645Z-aca74fa2` · iç analiz, yayın yok · 2026-12-13T18:16:45Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2457 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2727 ms |  |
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
| iklim | tamam | 585 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 4 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 85 ms | 4 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1236 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 223 ms | 27 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 5 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 8 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 304 ms | 4 | Türkiye düzeyindedir; il düzeyi değildir. |
| yem | tamam | 0 ms | 1 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 258 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Edirne | 41.3, 26.6 | 2015-2025 | 15.3 | 569.3 | 725.8 | 13.7 | 41.0 | 5/2016-2025 |
| Tekirdağ | 41.1, 27.4 | 2015-2025 | 14.5 | 604.8 | 709.7 | 1.5 | 31.4 | 5/2016-2025 |
| Kırklareli | 41.7, 27.4 | 2015-2025 | 13.7 | 625.1 | 710.3 | 0.5 | 42.9 | 4/2016-2025 |
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Edirne | 2015-2025 | 15.2 | 595.5 | 10.0 | 34.3 | 0.9769 |
| Tekirdağ | 2015-2025 | 15.0 | 610.1 | 2.5 | 28.9 | 0.9925 |
| Kırklareli | 2015-2025 | 14.4 | 614.2 | 2.7 | 40.4 | 0.9998 |
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Edirne | sunflower | 2025 | 173.258 | Ayçiçeği Tohumu (Yağlık): 140 Kg/Dekar |
| Tekirdağ | sunflower | 2025 | 221.806 | Ayçiçeği Tohumu (Yağlık): 130 Kg/Dekar |
| Kırklareli | sunflower | 2025 | 111.602 | Ayçiçeği Tohumu (Yağlık): 113 Kg/Dekar |
| Konya | sunflower | 2025 | 217.045 | Ayçiçeği Tohumu (Yağlık): 347 Kg/Dekar |

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Edirne | 1201.0 | 2015-2025 | ayçiçeği: 605 | 0.69 (2024) |
| Kırklareli | 1124.0 | 2015-2025 | ayçiçeği: 558 | 0.29 (2024) |
| Konya | 1291.0 | 2015-2025 | ayçiçeği: 678 | 0.56 (2024) |
| Tekirdağ | 1162.0 | 2015-2025 | ayçiçeği: 526 | 0.28 (2024) |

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

- Edirne: clay_0-5cm_mean 31.1497 %; phh2o_0-5cm_mean 6.8932 pH; sand_0-5cm_mean 31.2923 %; soc_0-5cm_mean 42.6228 g/kg; ocd_0-5cm_250m 39.9057 kg/m3; ocs_0-30cm_250m 41.128 t/ha; cfvo_0-5cm_250m 11.7868 vol%; wv0033_0-5cm_250m 33.0271 vol%; wv1500_0-5cm_250m 16.5162 vol%
- Konya: clay_0-5cm_mean 30.3750 %; phh2o_0-5cm_mean 7.3679 pH; sand_0-5cm_mean 28.9746 %; soc_0-5cm_mean 31.5282 g/kg; ocd_0-5cm_250m 33.0637 kg/m3; ocs_0-30cm_250m 42.7469 t/ha; cfvo_0-5cm_250m 13.5161 vol%; wv0033_0-5cm_250m 30.4316 vol%; wv1500_0-5cm_250m 19.3488 vol%
- Kırklareli: clay_0-5cm_mean 29.0286 %; phh2o_0-5cm_mean 6.6244 pH; sand_0-5cm_mean 33.5850 %; soc_0-5cm_mean 49.8421 g/kg; ocd_0-5cm_250m 42.671 kg/m3; ocs_0-30cm_250m 46.9989 t/ha; cfvo_0-5cm_250m 11.6202 vol%; wv0033_0-5cm_250m 32.8019 vol%; wv1500_0-5cm_250m 16.0159 vol%
- Tekirdağ: clay_0-5cm_mean 30.4048 %; phh2o_0-5cm_mean 6.8157 pH; sand_0-5cm_mean 30.9585 %; soc_0-5cm_mean 45.2177 g/kg; ocd_0-5cm_250m 40.2457 kg/m3; ocs_0-30cm_250m 46.6673 t/ha; cfvo_0-5cm_250m 13.2449 vol%; wv0033_0-5cm_250m 32.0366 vol%; wv1500_0-5cm_250m 16.565 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

4 ilde yılın en yüksek aylık öğle THI'si: en düşük 77.5, medyan 78.4, en yüksek 81.2. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Edirne | 81.2 | 7 |
| Tekirdağ | 78.4 | 7 |
| Kırklareli | 77.9 | 7 |
| Konya | 77.5 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 3 ayrı hücre (2 yüksek hücreli nokta elendi): en düşük 79.7, medyan 79.98, en yüksek 80.24.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| EDIRNE | Edirne | 118.81 | 80.24 | 7 |
| TEKIRDAG | Tekirdağ | 98.23 | 79.98 | 7 |
| Kırklareli | Kırklareli | 175.48 | 79.7 | 7 |

## Pazar (borsa bültenleri)

- Edirne / sunflower: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / sunflower: işlem görmüş fiyat 0; hal bülteninde yok
- Kırklareli / sunflower: işlem görmüş fiyat 0; hal bülteninde yok
- Tekirdağ / sunflower: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (47)

- don / sunflower / Edirne: don–ekim karşılaştırması bu ürün için yok
- don / sunflower / Tekirdağ: don–ekim karşılaştırması bu ürün için yok
- don / sunflower / Kırklareli: don–ekim karşılaştırması bu ürün için yok
- don / sunflower / Konya: don–ekim karşılaştırması bu ürün için yok
- su / Edirne: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Tekirdağ: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kırklareli: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / sunflower / Edirne: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Edirne: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Edirne: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Edirne: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Edirne: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Edirne: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Edirne: Kira: fiyat başka bir ile ait
- ekonomi / sunflower / Tekirdağ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Tekirdağ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Tekirdağ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Tekirdağ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Tekirdağ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Tekirdağ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Tekirdağ: Kira: fiyat başka bir ile ait
- ekonomi / sunflower / Kırklareli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Kırklareli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Kırklareli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Kırklareli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Kırklareli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Kırklareli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Kırklareli: Kira: fiyat başka bir ile ait
- ekonomi / sunflower / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / sunflower / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- pazar / sunflower / Edirne: işlem görmüş borsa fiyatı yok
- pazar / sunflower / Tekirdağ: işlem görmüş borsa fiyatı yok
- pazar / sunflower / Kırklareli: işlem görmüş borsa fiyatı yok
- pazar / sunflower / Konya: işlem görmüş borsa fiyatı yok
- pazar / sunflower: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Edirne: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Tekirdağ: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kırklareli: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / sunflower / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Edirne/sunflower**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tekirdağ/sunflower**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırklareli/sunflower**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/sunflower**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Edirne | sunflower (Ayçiçeği (yağlık)) | 2025 | 366.0 | planli_uretim: 366, yeralti_su_kisiti: 292.8, yerli_sertifikali_tohum: 146.4 |
| Edirne | sunflower (Ayçiçeği (yağlık)) | 2026 | 550.5 | planli_uretim: 550.5, yeralti_su_kisiti: 440.4, yerli_sertifikali_tohum: 220.2 |
| Edirne | sunflower (Ayçiçeği (yağlık)) | 2027 | 663.0 | planli_uretim: 663, yeralti_su_kisiti: 530.4, yerli_sertifikali_tohum: 265.2 |
| Tekirdağ | sunflower (Ayçiçeği (yağlık)) | 2025 | 366.0 | planli_uretim: 366, yeralti_su_kisiti: 292.8, yerli_sertifikali_tohum: 146.4 |
| Tekirdağ | sunflower (Ayçiçeği (yağlık)) | 2026 | 550.5 | planli_uretim: 550.5, yeralti_su_kisiti: 440.4, yerli_sertifikali_tohum: 220.2 |
| Tekirdağ | sunflower (Ayçiçeği (yağlık)) | 2027 | 663.0 | planli_uretim: 663, yeralti_su_kisiti: 530.4, yerli_sertifikali_tohum: 265.2 |
| Kırklareli | sunflower (Ayçiçeği (yağlık)) | 2025 | 366.0 | planli_uretim: 366, yeralti_su_kisiti: 292.8, yerli_sertifikali_tohum: 146.4 |
| Kırklareli | sunflower (Ayçiçeği (yağlık)) | 2026 | 550.5 | planli_uretim: 550.5, yeralti_su_kisiti: 440.4, yerli_sertifikali_tohum: 220.2 |
| Kırklareli | sunflower (Ayçiçeği (yağlık)) | 2027 | 663.0 | planli_uretim: 663, yeralti_su_kisiti: 530.4, yerli_sertifikali_tohum: 265.2 |
| Konya | sunflower (Ayçiçeği (yağlık)) | 2025 | 366.0 | planli_uretim: 366, yeralti_su_kisiti: 292.8, yerli_sertifikali_tohum: 146.4 |
| Konya | sunflower (Ayçiçeği (yağlık)) | 2026 | 550.5 | planli_uretim: 550.5, yeralti_su_kisiti: 440.4, yerli_sertifikali_tohum: 220.2 |
| Konya | sunflower (Ayçiçeği (yağlık)) | 2027 | 663.0 | planli_uretim: 663, yeralti_su_kisiti: 530.4, yerli_sertifikali_tohum: 265.2 |

## Bilimsel kanıt

Eşleşen kayıt 1; düzey {'B3': 1}; bulgu metni okunmamış 1. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Edirne/sunflower: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tekirdağ/sunflower: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırklareli/sunflower: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/sunflower: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- kuraklığa dayanıklı çeşit: 0 kayıt; yapılmadı: okunmuş bulgu yok
- azaltılmış toprak işleme: 0 kayıt; yapılmadı: okunmuş bulgu yok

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
- dugmeci-2020-konya-aycicegi:01 (maliyet_kaynagi) — https://doi.org/10.30910/turkjans.708919 · adres_var_ozet_yok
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

Konuya uyan **8** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **İklim Değişikliği Boyutunda Tarımsal Üreticilerin Net Karı Yüksek Ürünlere Yönlendirilmesi; Şakayık (Paeonia) Bitkisi Örneği** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1797137
  - “İncelenen işletmelerde arpanın dekara net getirisi 828 TL, çerezlik ayçiçeğinin dekara net getirisi 2.364 TL, dane mısırın dekara net getirisi 5.498 TL, ekmeklik buğdayın dekara net getirisi 1.583 TL, fasulyenin (kuru) dekara net getirisi 8.203TL, şeker pancarının dekara net getirisi 9.465 TL olduğu”
  - “2 yaşında bir şakayık bahçesinin dekara net getirisinin 466.104 TL, 5 yıllık bir şakayık bahçesinin dekara net getirisinin 1.641.080 TL, 7 yıllık bir şakayık bahçesinin dekara net getirisinin 1.976.474 TL, 10 yıllık şakayık bahçesinin dekara net getirisinin 2.323.078 TL olduğu tespit edilmiştir.”

- **Evaluation of the Profitability and Competitiveness of Strategic Products with the Policy Analysis Matrix: The Case of Tekirdağ, Türkiye** (2025, Sustainability; lisans: cc-by) — https://doi.org/10.3390/su17115112
  - “The findings reveal positive private profitability for wheat (354.86 USD/ha) and sunflower (240.82 USD/ha), with higher social profitability (431.78 USD/ha for wheat, 641.39 USD/ha for sunflower) indicating inherent efficiency.”

- **Response of conventional sunflower cultivars to drift rates of synthetic auxin herbicides** (2024, PeerJ; lisans: cc-by) — https://doi.org/10.7717/peerj.16729
  - “Quinclorac and FBP drift rates resulted in up to 52-61% and 85-100% injury and 82-88% and 100% yield loss, respectively.”

- **Yağlık Ayçiçeği (Helianthus annuus, L.) Üretiminde İşletme Büyüklük Gruplarına Göre Girdi Kullanım Etkinliğinin Analizi** (2022, Türk Tarım ve Doğa Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.30910/turkjans.903082
  - “İşletmelerin geneline göre yağlık ayçiçeği üretim maliyeti 873.29 USD ha-1 olup, en düşük maliyet 866.20 USD ha-1 ile büyük işletmelere, kg başına en düşük maliyet ise 0.48 USD ha-1 ile orta büyüklükteki işletmelere aittir.”
  - “İşletmelerin geneli bağlamında yağlık ayçiçeğinin üretim değeri 1134.64 USD ha-1 olup, Brüt kar 559.74 USD ha-1, Net Kar 261.35 USD/ha olarak hesaplanmıştır.”

- **Tarımsal Üretimde Kaynak Kullanım Etkinliğinin Belirlenmesi: Yağlık Ayçiçeği (Helianthus annuus, L.) Üretimi Örneği** (2022, Türk Tarım ve Doğa Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.30910/turkjans.903091
  - “İncelenen işletmelerde yağlık ayçiçeği üretim maliyeti 929 USD ha-1 olup, kg başına maliyetin en düşük olduğu il Edirne (0.47 USD), en yüksek olduğu il ise İstanbul (0,68 USD) olarak belirlenmiştir.”
  - “İncelenen işletmelerde birim alandan elde edilen brüt kar değeri 580 USD ha-1, bu değerin en yüksek olduğu il yine Çanakkale ilidir (716 USD ha-1).”

- **Konya İli Çumra İlçesinde Yağlık Ayçiçeği Üretim Maliyetinin Tespiti Üzerine Bir Araştırma** (2020, Türk Tarım ve Doğa Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.30910/turkjans.708919
  - “Dekara verim 450,21 kg, 1 kg yağlık ayçiçeği satış fiyatı ise 2,39 TL olarak belirlenmiştir.”
  - “İncelenen işletmelerde gayri safi üretim değeri (GSÜD) 1074,50 TL/da, brüt kar 664,27 TL/da, net kar 308,96 TL/da olarak hesaplanmıştır.”

- **Input Use Efficiency in Sunflower Production; A Case Study of Konya Province (Karatay District)** (2019, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v7i11.2012-2017.2998
  - “The total Gross Production Values (GPV) obtained from the enterprises is 50,221.43 $, the GPV acquired from the sunflower production is 23,844.70 $, the total gross profit is 36,927.29 $ and the sunflower gross profit is 18,285.16 $.”

- **Çanakkale‘de Tarımsal Faaliyet Gösteren İşletmelerin Üretim Tercihlerinin Ürün Maliyetleriyle Değerlendirilmesi** (2019, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v7i11.1990-2000.2985
  - “Ürün maliyetlerine bakıldığında ise domates 0,52 TL/ kg, çeltik 1,56 TL/kg, tane mısır 1,16 TL/kg, silajlık mısır 0,14 TL/kg, buğday 0,69 TL/kg ve ayçiçeği 1,44 TL/kg bulunmuştur.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 32, sayısal bulgu çıkan **21**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Yield and Stability in Confectionery Sunflower Genotypes: AMMI–GGE and WAASBY Approach** (2026, ISPEC Journal of Agricultural Sciences; lisans: cc-by) — https://doi.org/10.5281/zenodo.20178745
  - girdiler: “In this study, the seed yield performance and genotype × environment interaction (GEI) of five genotypes (G1–G5) were evaluated in a multi-location field trial of sunflower grown for confectionery sunflower seed production at four locations in Türkiye (Edirne, Konya, Bursa, and Manisa).”

- **Response of oilseed flax (Linum usitatissimum L.) to seeding rate in Aegean Coastal Zone** (2026, International Journal of Agriculture Environment and Food Sciences; lisans: cc-by) — https://doi.org/10.31015/jaefs.2026.2.7
  - verim: “The highest yield parameters were achieved by Karakız and Beyaz Gelin at 1250 seeds m-2 (2.00 t ha-1 and 1.83 t ha-1, respectively), and by Beyaz Gelin at 1250 seeds m-2 (1.92 t ha-1).”
  - girdiler: “Three oilseed flax cultivars (Beyaz Gelin, Karakız, and Sarı Dane) were subjected to three different seeding rates (750, 1000, 1250 seeds m-2) within the scope of this research.”

- **Investigation of Some Yield and Agronomic Characteristics of Some Oil Hybrid Sunflower (Helianthus annuus L.) Genotypes as Main Crops in Mardin Ecological Condi** (2026, Ziraat Mühendisliği; lisans: cc-by-nc-nd) — https://doi.org/10.33724/zm.1774138
  - verim: “Key traits investigated included 50% flowering time, physiological maturity, plant height, head diameter, seed yield, 1000-seed weight, hectoliter weight, and hull ratio.”
  - girdiler: “Key traits investigated included 50% flowering time, physiological maturity, plant height, head diameter, seed yield, 1000-seed weight, hectoliter weight, and hull ratio.”
  - girdiler: “Additionally, head diameter values fluctuated between 6.66 and 11.66 cm, while seed yield varied from 35.62 to 215.58 kg da⁻¹.”
  - girdiler: “Physical quality traits showed ranges of 26.13–62.29 g for 1000-seed weight, 33.48–47.54 kg hl⁻¹ for hectoliter weight, and 20.28%–34.83% for hull ratio.”

- **COMPARATIVE EVALUATION OF BIOLOGICAL EFFECT OF FOUR SUNFLOWER (HELIANTHUS ANNUUS L.) GENOTYPES: AGRO-FOOD BYPRODUCTS AS PROMISING NATURAL NEW FOOD ADDITIVES** (2025, Ankara Universitesi Eczacilik Fakultesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33483/jfpau.1577656
  - girdiler: “Material and Method: The antiproliferative effect of six different plant parts (seeds, ray florets, disc florets, leaves, stems and receptacle) of four sunflower varieties (DERAY, SY GRANIT, P64 LP 130, TR 2242 CL) against the healthy cell line L929 was investigated using the MTT method and the con…”

- **A Research on Satisfaction and Expectations of Sunflower Producers in Edirne Province Regarding Agricultural Extension and Advisory Services** (2025, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1649706
  - girdiler: “The findings reveal that only 35.8% of the producers benefit from professional agricultural advisory services, while the majority of them obtain free information from seed and pesticide dealers.”

- **Determination of Yield and Some Quality Traits of Some Oil Sunflower (Helianthus annuus L.) Genotypes as Main Crop in Mardin Ecological Conditions** (2025, International Journal of Agriculture Environment and Food Sciences; lisans: cc-by) — https://doi.org/10.31015/2025.4.16
  - verim: “The change of values and their average value are respectively for ash ratio, 3.18%-4.69%, 4.11%; starch ratio, 21.43%-39.69%, 30.25%, protein rate, 18.41%-22.89%, 20.93%; oil rate, 25.12%-36.52%, 30.69%; seed yield, 35.62 kg da-1-215.58 kg da-1, 116.25 kg da-1; internal yield, 27.78 kg da-1-155.33…”
  - girdiler: “Ash ratio (%), starch ratio (%), protein rate (%), oil rate (%), seed yield (kg.da-1) and internal yield (kg.da-1) traits were examined.”
  - girdiler: “The change of values and their average value are respectively for ash ratio, 3.18%-4.69%, 4.11%; starch ratio, 21.43%-39.69%, 30.25%, protein rate, 18.41%-22.89%, 20.93%; oil rate, 25.12%-36.52%, 30.69%; seed yield, 35.62 kg da-1-215.58 kg da-1, 116.25 kg da-1; internal yield, 27.78 kg da-1-155.33…”
  - girdiler: “For the protein rate trait, seed yield, 1000 seed weight, hectoliter weight, and internal yield traits; for the oil rate trait, physiological death; for the seed yield trait, 1000 seed weight, head diameter, hectoliter weight, internal yield, physiological death, protein ratio, shell rate, starch r…”

- **Sunflower germplasms’ response to different water and salinity stress levels in greenhouse and field conditions under subsurface drip irrigation** (2024, Irrigation and Drainage; lisans: cc-by-nc-nd) — https://doi.org/10.1002/ird.2977
  - girdiler: “The morphological and productivity (dry head weight, dry root weight, dry shoot weight, head diameter, whole seed weight, crude protein content, crude oil content, palmitic acid, stearic acid, oleic acid, linoleic acid, eicosanoic acid, 11‐eicosenoic acid, homo‐gamma‐linolenic w6 acid, lignoceric a…”

- **Susam (Sesamum indicum L.) Genotiplerinin Ana Bileşen ve Kümeleme Analizi ile Değerlendirilmesi** (2024, Anadolu Ege Tarımsal Araştırma Enstitüsü Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.18615/anadolu.1420178
  - girdiler: “Bu çalışma, Ege Tarımsal Araştırma Enstitüsü Ulusal Tohum Gen Bankası'nda muhafaza edilen ve 2021 yılında Endüstri Bitkileri Genetik Kaynakları projesi kapsamında üretim/yenileme programına alınan 40 adet susam genotipinin değerlendirmesi amacıyla gerçekleştirilmiştir.”

- **Studies of Molecular Marker in Sunflower (Helianthus annus L.)** (2024, International Journal of Life Sciences and Biotechnology; lisans: belirtilmemiş) — https://doi.org/10.38001/ijlsb.1436687
  - girdiler: “Sunflower seeds contain 18% protein, 15% cellulose, 9% water, 14% minerals and carbohydrates.”
  - girdiler: “In general, sunflower seeds contain 35% to 50% oil by weight.”

- **The Critical Period for Weed Control in Safflower Fields of Turkey** (2023, Proceedings of the Bulgarian Academy of Sciences; lisans: belirtilmemiş) — https://doi.org/10.7546/crabs.2023.12.17
  - verim: “Weeds caused 50.61, 65.87, and 63.34% safflower yield reductions in 2017, 2018, and 2019, respectively.”
  - verim: “The beginning of the CPWC was 165, 198, and 225 air growing degree days (air GDD) for these years, while the end of CPWC varied 1348, 1837, and 2268 at 5% acceptable yield loss.”

- **Breeding Sunflower (Helianthus annuus) Assisted With Speed Breeding Drough Tolerance Tests** (2023, Selcuk Journal of Agricultural and Food Sciences; lisans: cc-by-nc) — https://doi.org/10.15316/sjafs.2023.045
  - girdiler: “Number of days between sowing and floweing days, number of days between sowing and number of days between sowing and number of days to transfer the embryo to the nutrient medium, plant height, head diameter, number of seeds in the head was between 52-67 days; 65-80 days; 50-200 cm; 3.0-13.0 cm; 25-…”

- **Effects of harmful Bangasternus planifrons (Brulle, 1832) (Coleoptera: Curculionidae) control with different insecticides on yield and quality in safflower** (2022, Bitki Koruma Bülteni; lisans: belirtilmemiş) — https://doi.org/10.16955/bitkorb.1027098
  - verim: “The pest population was 73-91% effectively suppressed as of the 14th day after the application of insecticides, and the yield increased by 60.43-123.18% when compared to the control group.”
  - verim: “Regression analysis made on the data obtained from the application areas determined that there were 83.73%, 75.83%, and 75.44% negative relationship between the number of adults of the pest and the yield, oil rate, and 1000-grain weight, respectively.”
  - girdiler: “Deterioration of seed quality, loss of oil ratio, and loss of 1000 grain weight occurred as a result of damage occurred by pest feeding.”

- **Farklı Çevre Şartlarında Yetiştirilen Yağlık Ayçiçeği Genotiplerinin AMMI Analizi ile Genotip x Çevre İnteraksiyonlarının İncelenmesi** (2022, Iğdır Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: belirtilmemiş) — https://doi.org/10.21597/jist.1159707
  - uygulanabilirlik: “Ayrıca yapılan sektör analizinde ise G4 ve G6’nın E3, E4, E7, E10 ve E11 çevrelerde, G8, G7 ve G1’nun E1, E2, E5, E6 E8 ve E12 çevrelerde, G2 ve G9’un ise sadece E9 çevresinde yüksek performans sergiledikleri ve spesifik olarak bu çevrelerde önerilirken G1 ve G5 gibi diğer genotipler ise çevrelerle…”

- **Oil content determination on sunflower seeds in drought conditions** (2021, Journal of Food Processing and Preservation; lisans: belirtilmemiş) — https://doi.org/10.1111/jfpp.15481
  - verim: “The seed and oil yield, leaf area, and thousand seed weight reduced about over 90% in the drought in inbred lines.”
  - verim: “Severe droughts resulted heavy decreases in sunflower oil content as well as in the seed and oil yield and other yield traits so no need to focus on increasing oil contents over 40%–43% and it should be sacrified from this trait in that kind of conditions.”
  - verim: “Therefore, we have to focus on developing higher seed yield instead of higher oil content because sunflower sacrifice from seed yield to give higher oil content over 40%–43% during the stress conditions.”
  - girdiler: “The seed and oil yield, leaf area, and thousand seed weight reduced about over 90% in the drought in inbred lines.”

- **INTEGRATING DIFFERENT STABILITY MODELS TO INVESTIGATE HIGH YIELDING SAFFLOWER (Charthamus tinctorius L.) GENOTYPES** (2021, Turkish Journal of Field Crops; lisans: belirtilmemiş) — https://doi.org/10.17557/tjfc.797419
  - verim: “Göktürk, Dinçer, G5 and G9 genotypes were identified as stable based on majority of the methods and they had seed yields greater than the general averages (2.90, 2.85, 2.83 and 2.82 t ha-1, respectively).”
  - girdiler: “This study was conducted to investigate seed yield stability of the safflower (Carthamus tinctorius L.) genotypes grown for five years (2014 – 2018) under different climate conditions of Central Anatolia Region with large differences in climate conditions year to year in Turkey.”
  - girdiler: “Göktürk, Dinçer, G5 and G9 genotypes were identified as stable based on majority of the methods and they had seed yields greater than the general averages (2.90, 2.85, 2.83 and 2.82 t ha-1, respectively).”

- **Ana Ürün Koşullarında Bakteri (Rhizobium sp.) ve Azotlu Gübre Uygulamalarının Halisbey Yerfıstığı Çeşidinde Yağ Asitleri Üzerine Etkisi** (2020, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: cc-by) — https://doi.org/10.18016/ksutarimdoga.vi.546102
  - girdiler: “Bakteri ve farklı dozlardaki (0 kg/da, 4 kg/da, 8 kg/da, 12 kg/da, 16 kg/da, 20 kg/da ve 24 kg/da) azot gübresinin Halisbey yerfıstığı çeşidi üzerine etkileri incelenmiştir.”

- **Kakule, Ayçiçeği ve Çemen Otu Tohumları Ekstraktlarının Sazan Balığı (Cyprinus carpio L.) Sperm Motilitesine ve Oksidatif Strese In Vitro Etkileri** (2020, Turkish Journal of Agriculture - Food Science and Technology; lisans: belirtilmemiş) — https://doi.org/10.24925/turjaf.v8i1.214-219.2974
  - girdiler: “Bu amaçla, %0,1, %0,5, %1 ve %2 oranlarındaki tohum ekstratları ile muamele edilen sperm örnekleri 4Â°C‘de muhafaza edilerek, 2. ve 48. saatte ölçümleri yapılmıştır.”
  - girdiler: “Ayrıca bu grupta, oksidatif stres göstergesi olarak ölçülen TBARS değerleri azalmıştır. %2 tohum ekstraktlarının tümü negatif olarak sperm örneklerini etkilemiştir.”
  - girdiler: “Özellikle, %2 Ayçiçeği tohum ekstratı grubu yüksek oksidatif strese neden olmuştur.”
  - girdiler: “Bu çalışmanın sonuçları, 4Â°C‘de sazan balığı sperm muhafazasında, ayçiçeği ve çemen otuna göre kakule tohum ekstraktının kullanımının daha uygun olduğunu göstermiştir.”

- **SUPERIOR LINES FOR AGRO-TECHNOLOGICAL TRAITS IN SAFFLOWER (Carthamus tinctorius L.)** (2020, Turkish Journal of Field Crops; lisans: belirtilmemiş) — https://doi.org/10.17557/tjfc.737511
  - girdiler: “Therefore, aim of the study was to determine superior pure lines of sufflower in F9-10 derived three intraspecific crosses evaluating the agronomical and technological (quality) traits.A total of 25 safflower genotypes including 15 pure lines was compared with 10 standard cultivars (Dincer 5-18-1,…”
  - girdiler: “According to 1000-seed weight, oil content, seed and oil yield traits, GEMO-19, GEMO-20, GEMO-28 and GEW6-7 lines were identified as superior lines.”

- **Aspir (Charthamus tinctorius L) Genotiplerinde Fide Devresi Kuraklığının Tohum Verimi, Yağ Oranı ve Yağ Verimine Etkileri** (2020, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: cc-by) — https://doi.org/10.18016/ksutarimdoga.vi.720081
  - girdiler: “2018 yılında aspirin fide devresinde (Mayıs) toplam yağış miktarı uzun yıllar ortalamasının oldukça üzerinde 72 mm olarak gerçekleşirken, 2019 yılı Mayıs ayında bu değer 10 mm olmuş ve uzun yıllar ortalaması çok altında gerçekleşmiştir.”
  - girdiler: “Araştırmada Stressiz (2018 yılı) ve stresli (2019 yılı) şartlara ait değerler üzerinden yapılan varyans analiz sonuçlarına göre, genotip, stres arasındaki ve genotip stres interaksiyonu, tohum verimi, yağ oranı ve yağ verimi özellikleri için %1 seviyesinde önemli bulunmuştur.”
  - girdiler: “Tohum verimi bakımından, denemede yer alan genotiplerin kuraklık hassasiyet indeksi değerleri incelendiğinde G1 kuraklığa en hassas genotip olarak belirlenmiş (1.50) bunu G6 (1.33) ve G8 (1.19) takip etmiştir.”
  - anlamlilik: “Araştırmada Stressiz (2018 yılı) ve stresli (2019 yılı) şartlara ait değerler üzerinden yapılan varyans analiz sonuçlarına göre, genotip, stres arasındaki ve genotip stres interaksiyonu, tohum verimi, yağ oranı ve yağ verimi özellikleri için %1 seviyesinde önemli bulunmuştur.”

- **Konya İli Çumra İlçesinde Yağlık Ayçiçeği Üretim Maliyetinin Tespiti Üzerine Bir Araştırma** (2020, Türk Tarım ve Doğa Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.30910/turkjans.708919
  - ekonomik: “Araştırma sonuçlarına göre, işletmeler ortalaması olarak dekara değişen masraflar 410,23 TL, sabit masraflar ise 355,31 TL olarak saptanmıştır.”
  - ekonomik: “İncelenen işletmelerde gayri safi üretim değeri (GSÜD) 1074,50 TL/da, brüt kar 664,27 TL/da, net kar 308,96 TL/da olarak hesaplanmıştır.”
  - ekonomik: “Brüt kar oranı %61,82, net kar oranı ise %28,75 olarak saptanmıştır.”
  - ekonomik: “İşletmeler ortalamasında 1 kg yağlık ayçiçeğinin maliyeti 1,70 TL iken, net karı 0,69 TL’dir.”

- **Effects of sunflower meal supplementation in the diet on productive performance, egg quality and gastrointestinal tract traits of laying hens** (2020, British Poultry Science; lisans: belirtilmemiş) — https://doi.org/10.1080/00071668.2020.1814202
  - girdiler: “The hens were fed either the control diet based on corn and SBM, which contained 30 g/kg crude fibre (CF) without SFM, or test diets containing 40 g more CF/kg from adding 47 g/kg SFM or 50 g more CF/kg from adding 97 g SFM/kg.”
  - girdiler: “Body weight (P < 0.05), egg production rate (P < 0.05), egg weight (P < 0.01) and egg mass (P < 0.01) linearly increased but feed conversion ratio linearly decreased (P < 0.01) with increasing SFM supplementation.”
  - girdiler: “Productive performance of laying hens improved with 40 or 50 g/kg more CF in feed, mostly from SFM supplementation.”
  - anlamlilik: “Body weight (P < 0.05), egg production rate (P < 0.05), egg weight (P < 0.01) and egg mass (P < 0.01) linearly increased but feed conversion ratio linearly decreased (P < 0.01) with increasing SFM supplementation.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **78** yayın; 2010 sonrası 77, açık erişim 62. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | THE EVALUATION OF SUNFLOWER (HELIANTHUS ANNUUS L.) HONEY FOR APITHERAPEUTIC PURPOSES – A REVIEW | TRADITION AND MODERNITY IN VETERINARY MEDICINE | cc-by | https://doi.org/10.5281/zenodo.19630518 |
| 2026 | Yield and Stability in Confectionery Sunflower Genotypes: AMMI–GGE and WAASBY Approach | ISPEC Journal of Agricultural Sciences | cc-by | https://doi.org/10.5281/zenodo.20178745 |
| 2026 | Response of oilseed flax (Linum usitatissimum L.) to seeding rate in Aegean Coastal Zone | International Journal of Agriculture Environment a | cc-by | https://doi.org/10.31015/jaefs.2026.2.7 |
| 2026 | Investigation of Some Yield and Agronomic Characteristics of Some Oil Hybrid Sunflower (Helianthus annuus L.) Genotypes as Main Crops in Mar | Ziraat Mühendisliği | cc-by-nc-nd | https://doi.org/10.33724/zm.1774138 |
| 2026 | Immature embryo culture enables rapid generation cycling in sunflower (Helianthus annuus L.) breeding | Plant Cell Tissue and Organ Culture (PCTOC) | cc-by | https://doi.org/10.1007/s11240-026-03649-y |
| 2026 | Comparative evaluation of aflatoxin concentrations in edible oils obtained using different extraction techniques: a model study with peanut  | Journal of Food Science and Technology | belirtilmemiş | https://doi.org/10.1007/s13197-026-06969-1 |
| 2026 | Evaluating the risk to honey bees from selected pesticides applied in sunflower and cotton fields | Apidologie | belirtilmemiş | https://doi.org/10.1007/s13592-026-01326-9 |
| 2025 | COMPARATIVE EVALUATION OF BIOLOGICAL EFFECT OF FOUR SUNFLOWER (HELIANTHUS ANNUUS L.) GENOTYPES: AGRO-FOOD BYPRODUCTS AS PROMISING NATURAL NE | Ankara Universitesi Eczacilik Fakultesi Dergisi | belirtilmemiş | https://doi.org/10.33483/jfpau.1577656 |
| 2025 | A Research on Satisfaction and Expectations of Sunflower Producers in Edirne Province Regarding Agricultural Extension and Advisory Services | Tarım Ekonomisi Araştırmaları Dergisi | belirtilmemiş | https://doi.org/10.61513/tead.1649706 |
| 2025 | Metabolite and bioactivity profiling of natural and elicitor-enhanced Crocus sativus L. extracts as a biotechnological source of antioxidant | Plant Cell Tissue and Organ Culture (PCTOC) | belirtilmemiş | https://doi.org/10.1007/s11240-025-03171-7 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-0cc2051173060a4d`, P0, puan 65): **İşçilik: kullanım miktarı kaynağı bulunamadı** — konu `ekonomi`, ürün `sunflower`, kapsam Konya.

Arama: 25 kaynak × dil, 0 erişilemedi; 84 ham sonuç, 24 ilgili yayın, 22 yayında aday cümle, 18 yayında ölçülmüş etki; Türkiye adresli 3. Süre 102.7 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Akıllı Tarım Uygulamaları için Yapay Zekâ Destekli Dijital İzleme ve Karar Destek Modeli (2026; Turkish Journal of Agriculture - Food Science and Technology; TR; dil tr) — https://doi.org/10.24925/turjaf.v14i3.829-838.8769
   - *olculmus_etki:* Saha uygulamaları, geliştirilen modelin farklı ürünler ve senaryolar altında %85-96 arasında doğruluk elde ettiğini, düşük yanlış negatif oranlarını koruduğunu ve manuel yöntemlerle saatler veya günler süren incelemeleri dakikalar içinde tamamladığını göstermektedir.
   - *olculmus_etki:* Ek olarak, operasyonel süreçlerde yaklaşık %40 oranında maliyet tasarrufu sağlanmıştır.
2. Economic Analysis of Oilseed Sunflower Production in Türkiye (2026; Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; TR; dil tr) — https://doi.org/10.18016/ksutarimdoga.vi.1833689
   - *olculmus_etki:* Agricultural subsidies were determined to increase gross profit by 25.74%, net profit by 54.08%, and relative profit by 12.88% on farms engaged in oilseed sunflower production.
   - *oneri:* Targeted subsidy mechanisms should be developed to reduce major cost burdens on farmers, especially fuel expenses and land rents.
3. Gübre Miktarının Azaltılması Ve Arttırılmasının Ayçiçeği Verimi, Besin Madde İçerikleri Ve Gübre Maliyetleri Üzerine Etkisi (2023; Journal of Agriculture; TR; dil tr) — https://doi.org/10.46876/ja.1400564
   - *olculmus_etki:* Gübre uygulamaları; 1- Topraktan 400 kg da-1 ayçiçeği verimine göre gübre uygulaması, 2- Gübre uygulamasının (1) %20 azaltılması, 3- Gübre uygulamasının (1) %40 azaltılması, 4- Gübre uygulamasının (1) %20 arttırılması, 5- Gübre uygulamasının (1) %40 arttırılması ve 6- Üretici uygulaması olmak üzere 
4. The influence of sunflower meal in feed on slaughter and meat quality of pigs (2024; Науковий вісник Львівського національного університету ветеринарної медицини та біотехнологій імені С.З. Ґжицького. Серія: Харчові технології; UA; dil en) — https://doi.org/10.32718/nvlvet-f10108
   - *olculmus_etki:* In the control group, which received barley-corn-wheat compound feed, the average daily gains during the scientific and economic experiment amounted to 683 g.
   - *olculmus_etki:* At the same time, a slight increase in feed consumption per 1 kg of growth was observed in the experimental group, which was fed combined feed based on barley and sunflower meal.
   - *olculmus_etki:* A tendency to increase the slaughter yield of piglets of the research groups and a probable increase in the meat yield from the carcass in animals whose combined feed was injected with 15 % by mass of sunflower meal of increased fodder value was noted.
5. Enzyme-assisted valorization of agro-industrial byproducts for sustainable and efficient broiler production (2026; Veterinary World; ülke bilgisi yok; dil —) — https://doi.org/10.14202/vetworld.2026.782-804
   - *olculmus_etki:* These improvements enable substantially higher inclusion levels of byproducts, up to 50% substitution of conventional ingredients in some cases, without negative effects on body weight gain, feed conversion ratio, or overall performance.
   - *olculmus_etki:* Reported performance gains include 1%–16% increases in weight gain, 2%–11% in feed intake, and 1%–26% reductions in feed conversion ratio, depending on byproduct type, enzyme combination, and inclusion level.
   - *olculmus_etki:* Economically, enzyme supplementation often offsets its initial cost through better feed efficiency, resulting in lower production cost per kilogram of broiler meat (reductions of 7%–12% in several studies).
6. The efficiency of short-term crop rotations with different sunflower saturation (2024; Scientific Horizons; ülke bilgisi yok; dil —) — https://doi.org/10.48077/scihor12.2024.47
   - *olculmus_etki:* Increasing the sunflower share to 60% led to a decline in the production cost, not only for other crops but also for the sunflower itself.
   - *olculmus_etki:* A 20% sunflower share in the crop rotation exhibited the highest energy intensity at 63,348 MJ/ha, while a 60% saturation slightly reduced this figure to 63,279 MJ/ha.
   - *olculmus_etki:* However, the 60% sunflower saturation resulted in lower energy consumption compared to other crop rotation options, at 30,293 MJ.
7. Design and Integration for Biodiesel Production from Vegetable Oil via Transesterification Reaction (2018; Journal of Agricultural Machinery; IR; dil en) — https://doi.org/10.22067/jam.v8i1.34257
   - *olculmus_etki:* Applying the new system in the process, cold and hot energy reduced to 17018 kW and 16670 kW respectively.
   - *olculmus_etki:* Finally cold energy and hot energy reduced by 19.6% and 38% reaching 15160 kW and 10990 kW respectively.
   - *olculmus_etki:* Conclusions Using stream recycle and mass integration methanol, unreacted oil and feed oil consumption reduced up to 60.6%, 70% and 9% respectively.
8. Implementación de una línea de evaluación para subproductos agroindustriales como sustrato para la producción de bioetanol. Presacarificación-sacarificación/fermentación simultánea (2011; Innotec; UY; dil es) — http://ojs.latu.org.uy/index.php/INNOTEC/article/view/21
   - *olculmus_etki:* Los estudios comparativos realizados con diferentes sustratos demuestran que cuando el soporte es orujo de uva o torta de girasol, se utiliza un mayor porcentaje de los azúcares fermentables disponibles, aproximadamente un 50%. <br />Los productos de degradación, resultado de la presacarificación, p
   - *olculmus_etki:* In this study, we contemplate three assays; a Presaccharification assay to reduce the saccharification time by predigesting the substrates; an enzymatic saccharification assay using the cellulases produced by the semi solid fermentation of the presaccharification process, and a fermentation assay wh
   - *olculmus_etki:* Comparative studies using different substrates demonstrate that there is a great use of reducing sugars when the matrix is grape pomace or sunflower cake, roughly a 50%.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=ay%C3%A7i%C3%A7e%C4%9Fi%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=ay%C3%A7i%C3%A7e%C4%9Fi%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=ay%C3%A7i%C3%A7e%C4%9Fi%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=ay%C3%A7i%C3%A7e%C4%9Fi%20%C3%BCretim%20maliyeti%20azaltma)
