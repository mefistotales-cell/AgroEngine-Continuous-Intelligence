# Pilot 09 — Akıllı sulama

**Soru:** Adana ve Şanlıurfa'da mısır ve pamukta akıllı sulama (sensörlü planlama, damla, kısıntılı sulama) su tüketimini ve maliyeti verim kaybı olmadan ne kadar azaltabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-akilli-sulama-20261213T181652Z-7a49d6c4` |
| İller | Adana, Şanlıurfa |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 34 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 214 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 14 yayın, 2020 sonrası 11 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 5, düzey {'B2': 2, 'B3': 3} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 16 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 34 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 5.5 sn / 175.2 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Adana ve Şanlıurfa'da mısır ve pamukta akıllı sulama (sensörlü planlama, damla, kısıntılı sulama) su tüketimini ve maliyeti verim kaybı olmadan ne kadar azaltabilir?

Görev: `pilot20-akilli-sulama-20261213T181652Z-7a49d6c4` · iç analiz, yayın yok · 2026-12-13T18:16:52Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2721 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2708 ms |  |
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
| iklim | tamam | 550 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 0 |  |
| toprak | tamam | 14 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 92 ms | 2 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1210 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 204 ms | 24 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 9 ms | 2 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 7 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 321 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 2 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 290 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| Şanlıurfa | 37.2, 39.1 | 2015-2025 | 19.0 | 364.9 | 461.1 | 95.6 | 12.9 | 5/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| Şanlıurfa | 2015-2025 | 18.7 | 444.2 | 89.4 | 23.5 | 1.0 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Adana | cotton | 2025 | 46.550 | Pamuk. Çırçırlanmamış (Kütlü): 466 Kg/Dekar |
| Şanlıurfa | maize | 2025 | 1.108.056 | Mısır: 816 Kg/Dekar |
| Şanlıurfa | cotton | 2025 | 807.082 | Pamuk. Çırçırlanmamış (Kütlü): 476 Kg/Dekar |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Adana / cotton: ekim 11-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / maize: ekim 01-04, son don en geç 05/04 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / cotton: ekim 01-05, son don en geç 05/04 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | mısır (dane): 628; mısır (silajlık): 358; pamuk: 763 | 0.98 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | mısır (dane): 919; mısır (silajlık): 769; pamuk: 933 | 1.0091 (2024) |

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
- Şanlıurfa: clay_0-5cm_mean 44.4922 %; phh2o_0-5cm_mean 7.2960 pH; sand_0-5cm_mean 15.6886 %; soc_0-5cm_mean 24.5869 g/kg; ocd_0-5cm_250m 29.2254 kg/m3; ocs_0-30cm_250m 38.4611 t/ha; cfvo_0-5cm_250m 13.7412 vol%; wv0033_0-5cm_250m 29.4867 vol%; wv1500_0-5cm_250m 23.7835 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

2 ilde yılın en yüksek aylık öğle THI'si: en düşük 82.9, medyan 85.4, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Şanlıurfa | 82.9 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 1 ayrı hücre (3 yüksek hücreli nokta elendi): en düşük 83.39, medyan 83.39, en yüksek 83.39.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| INCIRLIK | Adana | 80.9 | 83.39 | 8 |

## Hayvancılık (TAGEM/TOB SPB; her kaydın en son yılı, tarihsel değerler güncel değildir)

| İl/ürün | Kayıt | Yıl | Değer | Kaynak |
|---|---|---|---|---|
| Türkiye/maize | Ürün: Mısır (dane) [TOB Kanatlı SPB T23; TÜİK]; Üretim_birimi: bin ton | 2022 | 8500 (Üretim) | kanatli SPB, Tablo 23, PDF s.31 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| maize | Maize | 2026-10 | 14.45 | 11.06–14.45 (2025-11–2026-10) | 11.04 | TL/kg |
| cotton | Cotton (not ginned) | 2026-10 | 36.92 | 27.17–36.92 (2025-11–2026-10) | 28.28 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / cotton: işlem görmüş fiyat 3; hal bülteninde yok; Kütlü Pamuk (40 Rand. Makine Toplama) 38.0–39.5 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. 1B (51-52R) 93.0–94.0 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. Eks.(41R) 94.0–95.0 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / maize: işlem görmüş fiyat 2; hal bülteninde yok; Mısır (1.Sınıf Serbest Piyasa Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09); Mısır (1.Sınıf TÜRİB Ort. Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09)
- Şanlıurfa / cotton: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / maize: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (34)

- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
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
- pazar / maize / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / cotton / Şanlıurfa: işlem görmüş borsa fiyatı yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Şanlıurfa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / cotton / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adana/cotton**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12661.22–17204.72 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9024.96–11791.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12932.92–17573.92 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Adana | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Adana | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Adana | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Şanlıurfa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Şanlıurfa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |

## Bilimsel kanıt

Eşleşen kayıt 5; düzey {'B2': 2, 'B3': 3}; bulgu metni okunmamış 5. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Adana/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- damla sulama: 1 kayıt; yapılmadı: okunmuş bulgu yok
- sensörlü sulama planlaması: 0 kayıt; yapılmadı: okunmuş bulgu yok
- kısıntılı sulama: 1 kayıt; yapılmadı: okunmuş bulgu yok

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
- Hayvancılık kayıtları (FAOSTAT, ulusal) (resmi_istatistik) — datasets/hayvancilik/kayitlar.jsonl · sha256 cd28c471aa40 · izlenebilir
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **14** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Assessing the Economic Impact of Irrigation Modernization Projects: A Case Study from Türkiye** (2026, Water; lisans: cc-by) — https://doi.org/10.3390/w18040497
  - “At the national level, the analysis indicates that the conserved water could be used to expand Türkiye’s irrigated area by 1.77–2.98 million hectares, generating an additional $3.47–$5.84 billion in annual agricultural income.”

- **Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Lands: A Case Study of t** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805
  - “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”

- **Techno-economic analysis of a solar-powered agricultural irrigation system using PV*Sol software: A case study in Konya** (2023, International Journal of Agriculture Environment and Food Sciences; lisans: belirtilmemiş) — https://doi.org/10.31015/jaefs.2023.1.19
  - “The annual gain loss of the energy system due to shading is 1.5% and the annual CO2 emission prevented by the system is 9.201 kg.”

- **Effects of Different Irrigation Intervals and Irrigation Levels on Yield and Quality Components of Processing Tomatoes and Economical Analysis** (2023, Bilecik Şeyh Edebali Üniversitesi Fen Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.35193/bseufbd.1188145
  - “The net income values of different treatments ranged from 213.49 to 5557.54 $ ha-1 and the net income increased with the augmentation inthe irrigation water applied.”

- **Yield and water productivity of rice grown under different irrigation methods** (2023, The Journal of Agricultural Science; lisans: belirtilmemiş) — https://doi.org/10.1017/s0021859623000308
  - “20–25% yield loss.”

- **Sulama Performans Değerlendirmesi: Şanlıurfa/Bozova Yaylak Ovası Pompaj Sulaması Örneği** (2023, Ziraat fakültesi dergisi; lisans: cc-by-nc) — https://doi.org/10.54975/isubuzfd.1336115
  - “Ortalama spesifik enerji değeri 0.18 kWh m-3, sulanan alanda birim alan için tüketilen enerji 2270 kWh ha-1, sulanan alanda birim alan için harcanan enerji maliyeti 2602 TL ha-1, şebekeye alınan suyun birim enerji maliyeti 0.19 TL m-3, tüketilen enerji maliyetinin gerçekleşen gidere oranı %0.79 olar”
  - “Finansal yeterlilik göstergeleri ortalama sonuçlarına göre; gerçekleşen bakım-onarım giderinin gerçekleşen gelire oranı %33, masrafları karşılama oranı %80, sulanan alanda birim sulama alanına harcanan bakım-onarım masrafı 707 TL ha-1, ve gelir toplama performansı ise %63 olarak hesaplanmıştır.”

- **ECONOMIC ANALYSIS OF PADDY PRODUCTION WITH DRIP IRRIGATION: CASE STUDY OF DARDANELLES-TURKEY** (2022, CURRENT TRENDS IN NATURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.47068/ctns.2022.v11i21.050
  - “Economical water productivity (EWP) was calculated between 0.79-1.24 $ m-3 and the cost-benefit (B/C) ratio was calculated between 1.11-2.33.”

- **İkinci Ürün Silajlık Mısır Çeşitlerinde Ekonomik Analiz ve Sulama Suyu Kullanım Etkinliğinin Belirlenmesi** (2022, Bilecik Şeyh Edebali Üniversitesi Fen Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.35193/bseufbd.1084995
  - “En yüksek silaj verimi ve net gelir FAO olum grubu göre geççi olan DKC6308’den sırasıyla 73.60 t ha-1 ve 24597.6 TL ha-1 olarak elde edilmesine rağmen, en yüksek sulama suyu kullanım etkinliği ve birim su hacmine göre net gelir ise FAO olum grubu erkenci çeşit olan P9027’den sırasıyla 24.15 kg m-3 v”

- **Evaluation of irrigation experiments with GGE biplot method and economic analysis of drip irrigation system: a case study of peanut production** (2022, Tarım Bilimleri Dergisi; lisans: cc-by) — https://doi.org/10.15832/ankutbd.1124344
  - “Evapotranspiration values varied between 402-832 mm, applied irrigation water quantities between 313-783 mm, yields between 5269-8269 kg ha-1, water use efficiency (WUE) values between 0.63-1.55 kg ha-1 m-3, economic water productivity (EWP) over gross revenues between 1.29-3.81 $ m-3 and benefit an”

- **Mısır Bitkisinde (Zea Mays L.) Farklı Fenolojik Dönemlerdeki Su Stresi Uygulamalarının Tane Verimi, Sulama Suyu Kullanım Etkinliği ve Maliyet Üzerine Etkileri** (2020, Wheat Studies; lisans: belirtilmemiş) — https://openalex.org/W3045391450
  - “Ekonomik olarak ise vejetatif dönemde yapılan su kısıntı uygulamalarında net gelir (236 TL/da) kontrol konusundaki net gelire (242 TL/da) yakın bir durumda çıkarken, özellikle tozlaşma döneminde yapılan kısıntılarda net gelirin (72 TL/da) önemli oranda düştüğü görülmüştür.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 33, sayısal bulgu çıkan **16**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Exogenous Nitric Oxide Donor Mitigates Drought Stress in Pot Marigold (Calendula officinalis) Via Enhanced Osmoregulation and Oxidative Stress Management** (2026, Journal of Plant Growth Regulation; lisans: cc-by) — https://doi.org/10.1007/s00344-025-12029-3
  - anlamlilik: “Stress treatment and SNP concentration significantly influenced all measured parameters (p ≤ 0.01).”

- **Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye** (2026, Irrigation and Drainage; lisans: cc-by) — https://doi.org/10.1002/ird.70110
  - verim: “The yields varied substantially, ranging between 14.1–27.6 t/ha in 2014 and 6.1–40.4 t/ha in 2015.”
  - ekonomik: “RW1 achieved the highest crop water productivity (24.0 and 23.0 kg/m 3, respectively), while RW1 and RW2 provided the greatest economic returns.”
  - ekonomik: “For sustainable and profitable rainfed farming, a plastic‐covered ridge‐furrow system with 1.2‐ 1.7‐m ridges and 0.3 m furrows is recommended as the most suitable method for the region.”
  - uygulanabilirlik: “For sustainable and profitable rainfed farming, a plastic‐covered ridge‐furrow system with 1.2‐ 1.7‐m ridges and 0.3 m furrows is recommended as the most suitable method for the region.”

- **Status and perspectives for rice irrigation in the Mediterranean Basin** (2026, Irrigation Science; lisans: cc-by) — https://doi.org/10.1007/s00271-026-01087-4
  - verim: “Both SPRINKLER and HYBRID showed a higher increase in WP (by about 50%) while maintaining or even increasing yield production, but at the cost of changes in irrigation management and investments for equipment purchases (limited in the case of HYBRID and greater for SPRINKLER).”
  - verim: “DRIP and SDI increasing WP by more than 100% but, sometimes, yield was significantly reduced.”
  - ekonomik: “Both SPRINKLER and HYBRID showed a higher increase in WP (by about 50%) while maintaining or even increasing yield production, but at the cost of changes in irrigation management and investments for equipment purchases (limited in the case of HYBRID and greater for SPRINKLER).”

- **Evaluating soybean yield responses to future climate change and irrigation regimes: a DSSAT multi-model assessment** (2026, Frontiers in Plant Science; lisans: cc-by) — https://doi.org/10.3389/fpls.2026.1811299
  - verim: “Under late-century conditions, RCP 8.5 produced higher yields than RCP 4.5 by approximately 4-17% under irrigated conditions and 6-20% under rainfed conditions across the considered GCMs.”

- **Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Lands: A Case Study of t** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805
  - ekonomik: “The irrigated area expanded from 688 to 967 ha, and the Cost Recovery Ratio (CRR) increased from 113% to 298%.”
  - ekonomik: “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”
  - girdiler: “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”

- **Land Consolidation Effects on Irrigation Water Use Efficiency, Management and Economic Performance in a Collective Irrigation Agency: A Case Study From Türkiye** (2026, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70160
  - ekonomik: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”
  - girdiler: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”

- **Evaluation of irrigation strategies and crop water stress index in maize under Mediterranean conditions** (2026, Chilean journal of agricultural research; lisans: cc-by-nc) — https://doi.org/10.4067/s0718-58392026000500845
  - verim: “Grain yield was highest under FI (17 370 kg ha -1 ) and lowest under RF (7460 kg ha -1 ).”
  - girdiler: “Five irrigation strategies were compared: Full irrigation (FI), where the measured soil water deficit in the 0-60 cm profile was refilled to field capacity at 7 d intervals; DI75, DI50 and DI25, receiving 75%, 50% and 25% of the irrigation water applied in FI; and rainfed (RF) without irrigation.”
  - girdiler: “Although yield decreased with increasing water restriction, water productivity (WP) and irrigation water productivity (IWP) improved as irrigation inputs declined, with maximum WP and IWP obtained in DI25.”

- **Water management and sustainability in groundwater-based irrigation cooperatives: evidence from Türkiye** (2026, Water Science & Technology Water Supply; lisans: belirtilmemiş) — https://doi.org/10.2166/ws.2026.197
  - ekonomik: “Water pricing is predominantly time-based, with 75.5% of cooperatives applying hourly tariffs, reflecting the importance of energy costs in groundwater-dependent systems.”
  - ekonomik: “High energy costs (90.9%), insufficient water resources (54.5%), and infrastructure-related problems (40.9%) were identified as the main constraints affecting sustainability.”

- **Sugar beet residue outperforms foliar nano-MoO₃ and proline under deficit irrigation in a soybean–faba bean rotation on calcareous soil** (2026, Plant and Soil; lisans: cc-by) — https://doi.org/10.1007/s11104-026-08974-x
  - verim: “SB₂₄ at 100% ETc produced the highest seed yield and soybean oil content (21.45%), whereas SB₂₄ at 75% ETc achieved the highest water productivity (0.56 and 0.32 kg m⁻ 3).”
  - ekonomik: “Conclusions SB₂₄ at 100% ETc was the most profitable option (BCR = 3.53 in faba bean; 2.32 in soybean), while SB₂₄ at 75% ETc is recommended as the most water-efficient strategy for newly reclaimed calcareous soils.”
  - girdiler: “Results SB₂₄ delivered the highest leaf and seed N, P, and K in both crops, while N-Mo₄₀₀ maximized leaf and seed Mo, raising soybean leaf Mo by ~ 89% above the deficit control.”
  - girdiler: “SB₂₄ at 100% ETc produced the highest seed yield and soybean oil content (21.45%), whereas SB₂₄ at 75% ETc achieved the highest water productivity (0.56 and 0.32 kg m⁻ 3).”

- **Türkiye’de Yeraltı Suyu Kısıtı Destekleri ve Suya Göre Üretim Planlaması: Alakova YAS Sulaması Örneği** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i10.3081-3090.9425
  - girdiler: “Alakova’nın 2021–2025 dönemindeki sulama performansı ve ürün deseni DSİ verileriyle değerlendirilmiş; alternatif ürünlerin su tasarrufu potansiyeli, Konya Kapalı Havzası Sektörel Su Tahsis Planı’nda yer alan net sulama suyu ihtiyaçları kullanılarak hesaplanmıştır.”
  - girdiler: “Macar fiği için 174,6 mm net sulama suyu ihtiyacı esas alınmış; bu ürüne geçişte mısırın dane veya silajlık olmasına bağlı olarak 439–554 bin m³ teorik net su tasarrufu sağlanabileceği belirlenmiştir.”

- **Long-Term Evaluation of Irrigation Water Use and Agricultural Water Productivity in a Municipality-Operated Open-Canal Scheme: Evidence from Kütahya, Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i11.3195-3207.9094
  - ekonomik: “Scheme-level water economic productivity ranged from 0.30 to 1.45 US$ m⁻³.”
  - girdiler: “Official institutional records for the 2012–2025 period were used to analyse irrigated crop pattern, irrigation water diverted from the source into the irrigation network, crop-based irrigation water productivity, and water economic productivity.”

- **Data-Driven Estimation of Eggplant Leaf Chlorophyll Content Under Deficit Irrigation** (2026, Plants; lisans: cc-by) — https://doi.org/10.3390/plants15223567
  - anlamlilik: “Models were validated using stratified hold-out testing (n = 452), leave-one-series-out (LOSO; 15 series), and leave-one-year-out (LOYO; 3 seasons) cross-validation with nested hyperparameter tuning.”
  - anlamlilik: “Parsimonious CatBoost-M5 (irrigation level, cumulative growing degree days, cumulative solar radiation, plant height) achieved RMSE = 0.044 mg g-1 FW on hold-out testing and 0.111 mg g-1 FW (NSE = 0.87) under LOSO, outperforming the best simple benchmark (0.246 mg g-1 FW).”
  - anlamlilik: “0.082-0.094 mg g-1 FW; p < 0.001).”

- **Sulamalı Buğday Üretiminde Sulama Yönetimi Yoluyla Enerji Verimliliğinin İyileştirilmesi ve Çevresel Etkinin Azaltılması** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i1.194-203.7231
  - verim: “Çalışmadan elde edilen sonuçlara göre, en yüksek dane verimi (7918 kg ha- 1) ve enerji çıktısı (285857 MJ ha-1) TTS uygulamasında elde edilirken, en iyi enerji üretkenliği (0,935 kg MJ-1) ile enerji verimliliği oranı (12,46) ve en düşük çevre kirliliği (2272 kgCO2 eşd ha-1) KTS-3 rejimi altında ger…”

- **Effects of long-term wastewater irrigation on microplastics pollution in agricultural soil** (2025, Environmental Science and Pollution Research; lisans: cc-by) — https://doi.org/10.1007/s11356-025-36452-x
  - anlamlilik: “The findings of this study revealed a significant difference (P < 0.0001) in the MP count in the TWW irrigated soils, and control soils.”

- **Evaluation of Irrigation Efficiency and Economic Performance: A Case Study of the Eskişehir Water User Association** (2025, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70008
  - ekonomik: “In terms of economic assessments, the return on investment ranged from 146% to 39%, the ratio of maintenance costs to revenue varied between 54% and 21%, and the water fee collection performance was recorded between 96% and 46%.”
  - ekonomik: “The annual total agricultural production value was calculated to be between 86,188 × 10 3 US$ and 46,187 × 10 3 US$.”
  - girdiler: “The findings indicate that the total volume of distributed irrigation water varied between 103 × 10 6 m 3 and 28 × 10 6 m 3 over the years.”
  - girdiler: “The amount of irrigation water per unit area ranged from 6207 to 1670 m 3 ha −1, whereas the annual water supply ratio fluctuated between 1.13 and 0.24.”

- **Effect of Different Irrigation Treatments on Quality and Antioxidant Compounds of Virgin Olive Oils from cv. “Memecik”** (2025, Akademik Gıda; lisans: belirtilmemiş) — https://doi.org/10.24323/akademik-gida.1746595
  - verim: “In terms of oil yield and chemical quality, 25% irrigation treatment could be recommended under experimental conditions.”
  - uygulanabilirlik: “In terms of oil yield and chemical quality, 25% irrigation treatment could be recommended under experimental conditions.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **214** yayın; 2010 sonrası 203, açık erişim 151. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Exogenous Nitric Oxide Donor Mitigates Drought Stress in Pot Marigold (Calendula officinalis) Via Enhanced Osmoregulation and Oxidative Stre | Journal of Plant Growth Regulation | cc-by | https://doi.org/10.1007/s00344-025-12029-3 |
| 2026 | Effects of Biochar on Soil Chemical, Physical, and Biochemical Properties, Silage Maize Yield, Water Productivity and Economic Returns under | Pedosphere | belirtilmemiş | https://doi.org/10.1016/j.pedsph.2026.02.011 |
| 2026 | Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye | Irrigation and Drainage | cc-by | https://doi.org/10.1002/ird.70110 |
| 2026 | Status and perspectives for rice irrigation in the Mediterranean Basin | Irrigation Science | cc-by | https://doi.org/10.1007/s00271-026-01087-4 |
| 2026 | Unintended Effects of Water‐Saving Policy: Irrigated Corn Expansion in Türkiye | Australian Journal of Agricultural and Resource Ec | belirtilmemiş | https://doi.org/10.1111/1467-8489.70090 |
| 2026 | Performance assessment of the Devegeçidi irrigation scheme based on irrigation performance indicators under climatic variability (2019–2024) | International Journal of Agriculture Environment a | cc-by | https://doi.org/10.31015/jaefs.2026.1.22 |
| 2026 | Evaluating soybean yield responses to future climate change and irrigation regimes: a DSSAT multi-model assessment | Frontiers in Plant Science | cc-by | https://doi.org/10.3389/fpls.2026.1811299 |
| 2026 | Comparison of Machine Learning and Empirical Methods for Data-Efficient Estimation of Reference Evapotranspiration in a Semiarid Region | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10693 |
| 2026 | Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Land | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805 |
| 2026 | Reduced irrigation demand in maize cultivation through soil amendment with sheep wool: a natural water retention strategy | Plant and Soil | cc-by | https://doi.org/10.1007/s11104-026-08625-1 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-6a15de0bc5a4e4dd`, P2, puan 60): **ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı** — konu `su`, ürün `—`, kapsam Şanlıurfa.

Arama: 25 kaynak × dil, 0 erişilemedi; 88 ham sonuç, 71 ilgili yayın, 39 yayında aday cümle, 29 yayında ölçülmüş etki; Türkiye adresli 5. Süre 81.3 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Tarımsal Su Planlamasında CBS Tabanlı Optimum Bitki Deseni Modeli: Cihadiye Kaynarca Göleti Sulaması Örneği (2025; Adnan Menderes Üniversitesi Ziraat Fakültesi Dergisi; TR; dil tr) — https://doi.org/10.25308/aduziraat.1707671
   - *olculmus_etki:* 2023 yılı bitki deseniyle yapılan karşılaştırmada ise aynı alan kullanılarak 1 milyon TL ek kâr ve 163.000 m³ su tasarrufu sağlanmıştır.
2. PROGRAMACIÓN DE RIEGO EN CÍTRICOS EN BASE A SENSORES DE MEDIDA DEL ESTADO HÍDRICO DEL SUELO Y DE LA PLANTA IRRIGATION SCHEDULING IN CITRUS BASED ON SOIL AND PLANT WATER STATUS MEASURING SENSORS (2011; Revista U.D.C.A Actualidad & Divulgación Científica; CO; dil en) — http://www.scielo.org.co/scielo.php?script=sci_arttext&pid=S0123-42262011000200007
   - *olculmus_etki:* La distribución por calibres y por calidad de fruta no difirió significativamente (p<0,05) del control en ninguno de los tratamientos, a pesar del ahorro de agua obtenido, que osciló entre el 12 y el 19%, en base anual.<br>An experiment on regulated deficit irrigation (RDI) strategies was performed 
   - *olculmus_etki:* Yield and number of fruit per tree was significantly lower (p <0,05) respect to control the RDfixed and MCD 1,35, but not in the MCD 1,25 treatments.
   - *olculmus_etki:* Fruit size distribution and fruit quality in all treatment did not differ significantly (p <0,05) respect to control, despite the water saving achieved, which ranged from 12 to 19%, on an seasonal basis.
3. Long-term potato response to different irrigation scheduling methods using saline water in an arid environment (2024; Frontiers in Agronomy; CH; dil en) — https://doi.org/10.3389/fagro.2024.1426034
   - *olculmus_etki:* The impact of decreasing amounts of irrigation waters on crop yield and soil salinity with waters having a salinity ranging between 3 and 7 dS m−1 was evaluated.
   - *olculmus_etki:* Results showed improvements in yield (30% to 37%) obtained with the SWB strategy under actual farming conditions, supporting the use of this strategy for irrigation.
   - *olculmus_etki:* Appropriate scheduling also seems to be a key element in saving water (15%–22%) and in reducing risks of soil salinization.
4. Mitigation of greenhouse gas emissions and reduced irrigation water use in rice production through water-saving irrigation scheduling, reduced tillage and fertiliser application strategies. (2020; Science of the Total Environment; ülke bilgisi yok; dil —) — https://doi.org/10.1016/j.scitotenv.2020.140215
   - *olculmus_etki:* However, seasonal nitrous oxide (N2O) emissions were significantly reduced by 64% and 66% in the Broadcast-SWP and Liquid fertiliser-SWP treatments, respectively, compared to corresponding treatments in AWD.
   - *olculmus_etki:* The SWP also significantly reduced seasonal methane (CH4) emissions by 34 and 30% in the broadcast and liquid fertilisation treatments, respectively.
   - *olculmus_etki:* Area-scaled GWPs were reduced by 48% and 54% in Broadcast-SWP and Liquid fertiliser-SWP treatments respectively compared to the corresponding treatments in AWD.
5. Efeito de déficit hídrico transiente e doses crescentes de boro sobre a fertilidade de gemas de videira cv. Itália Effects of transient water stress and increasing doses of boron on the bud fertility in grapevines cv. Itália (2011; Revista Brasileira de Fruticultura; BR; dil en) — http://www.scielo.br/scielo.php?script=sci_arttext&pid=S0100-29452011000200019
   - *olculmus_etki:* Verificou-se que a fertilidade de gemas mostrou efeito linear negativo em função do aumento da tensão de água no solo, diminuindo de 31,88% (-30 kPa), para 23,66% (-70 kPa).
   - *olculmus_etki:* Contudo, a fertilidade de gemas nas videiras submetidas a uma restrição hídrica de -30 kPa foi superior à tensão de -10 kPa; o boro a 3% propiciou a maior taxa de fertilidade de gemas em comparação aos demais tratamentos com boro; a restrição hídrica no solo a -30 kPa ocasionou economia no volume de
   - *olculmus_etki:* It was observed that the bud fertility showed a negative linear effect in keeping with the increase of soil water tension, decreasing from 31.88% (-30 kPa) to 23.66% (-70 kPa).
6. Balancing Water and Nitrogen Inputs to Improve Nitrogen Use Efficiency and Yield in Water-Saving Rice. (2026; Plants (Basel, Switzerland); ülke bilgisi yok; dil en) — https://doi.org/10.3390/plants15223585
   - *olculmus_etki:* Results showed that sprinkler irrigation (I2) increased irrigation water use efficiency by 38.2-50.0% but did not result in a consistent yield advantage.
   - *olculmus_etki:* The application of nitrogen 180 kg ha -1  (N2) better coordinated root uptake, plant N accumulation, and yield attributes, whereas the application of nitrogen 225 kg ha -1  (N3) increased nitrification potential by 25.90-66.12% but also increased ammonia volatilization by 20.39-52.49% and exacerbate
   - *olculmus_etki:* Compared with the application of N 180 kg ha -1  along with furrow irrigation (N2I1), the application of N 180 kg ha -1  along with furrow-sprinkler irrigation (N2I3) increased nitrification potential by 33.54-45.93%, reduced ammonia volatilization by 18.08-21.02%, and improved root activity and pan
7. AI optimized fertilization and irrigation improve wheat yield and quality in semi-arid calcareous soils. (2026; iScience; ülke bilgisi yok; dil en) — https://doi.org/10.1016/j.isci.2026.118194
   - *olculmus_etki:* The AI system reduced water use by 12.5% and nitrogen fertilizer by 28% while increasing grain yield by 8.5%.
   - *olculmus_etki:* Water productivity improved by 24%, nitrogen use efficiency rose from 43% to 72%, grain protein increased by 13%, zinc by 43%, and iron by 33%.
   - *olculmus_etki:* Soil organic carbon increased from 0.42% to 0.48%, microbial biomass carbon increased by 68%, and net greenhouse gas emissions fell by 43%.
8. Evaluación de Cinco Técnicas de Conservación de Agua en Riego por Gravedad en el Cultivo de Maíz (Zea mays) (2025; Ciencia Latina Revista Científica Multidisciplinar; MX; dil es) — https://doi.org/10.37811/cl_rcm.v9i4.19225
   - *olculmus_etki:* Con el fin de generar alternativas tecnológicas de aplicación inmediata que contribuyan a mejorar la eficiencia en el uso del agua del maíz, en el presente estudio se evaluaron tres técnicas parcelarias de riego por gravedad de alta eficiencia: 1) surcos alternos, 2) camas, 3) riego deficitario, com
   - *olculmus_etki:* El mejor tratamiento fue reducción de gasto con 89.1 y 92 % de eficiencia de aplicación y uniformidad, seguido del riego intermitente con eficiencia de aplicación de 85.7 % y 93.3 % de uniformidad.
   - *nitel_etki:* Desde el punto de vista de ahorro y productividad del agua, el mejor tratamiento fue el riego deficitario.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=sulama%20su%20tasarrufu%20programlama), [DergiPark](https://dergipark.org.tr/tr/search?q=sulama%20su%20tasarrufu%20programlama), [HAL](https://hal.science/search/index/?q=sulama%20su%20tasarrufu%20programlama), [AGRIS](https://agris.fao.org/search/en?query=sulama%20su%20tasarrufu%20programlama)
