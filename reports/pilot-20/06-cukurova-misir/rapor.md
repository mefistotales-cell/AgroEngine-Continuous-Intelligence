# Pilot 06 — Çukurova mısır

**Soru:** Adana ve Mersin koşullarında mısır üretim maliyeti, verim korunarak bilimsel yöntemler ve yeni teknolojilerle nasıl azaltılabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `prototip-a-cukurova-misir-20261213T181629Z-a15fb428` |
| İller | Adana, Mersin |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 24 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 103 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 11 yayın, 2020 sonrası 8 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 5, düzey {'B3': 4, 'B2': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 11 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 22 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 4.5 sn / 175.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Adana ve Mersin koşullarında mısır üretim maliyeti, verim korunarak bilimsel yöntemler ve yeni teknolojilerle nasıl azaltılabilir?

Görev: `prototip-a-cukurova-misir-20261213T181629Z-a15fb428` · iç analiz, yayın yok · 2026-12-13T18:16:29Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 1866 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2507 ms |  |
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
| iklim | tamam | 465 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 0 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 85 ms | 2 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1202 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 162 ms | 14 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 1 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 4 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 8 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 300 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 1 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 260 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Mersin | maize | 2025 | 144.216 | Mısır: 1231 Kg/Dekar |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Mersin / maize: ekim 01-04, son don en geç 03/03 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | mısır (dane): 628; mısır (silajlık): 358 | 0.98 (2024) |
| Mersin | 1316.0 | 2015-2025 | mısır (dane): 850; mısır (silajlık): 514 | 0.76 (2024) |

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
| Türkiye/maize | Ürün: Mısır (dane) [TOB Kanatlı SPB T23; TÜİK]; Üretim_birimi: bin ton | 2022 | 8500 (Üretim) | kanatli SPB, Tablo 23, PDF s.31 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| maize | Maize | 2026-10 | 14.45 | 11.06–14.45 (2025-11–2026-10) | 11.04 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / maize: işlem görmüş fiyat 2; hal bülteninde yok; Mısır (1.Sınıf Serbest Piyasa Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09); Mısır (1.Sınıf TÜRİB Ort. Fiyatı) 14.8–15.1 TL (birim: kanit_gerekli, 2026-12-09)
- Mersin / maize: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (22)

- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mersin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / maize / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adana: Kira: kaynaklı fiyat bulunamadı
- ekonomi / maize / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Kira: kaynaklı fiyat bulunamadı
- pazar / maize / Mersin: işlem görmüş borsa fiyatı yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mersin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Mersin/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13614.86–17787.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Mersin | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Mersin | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Mersin | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |

## Bilimsel kanıt

Eşleşen kayıt 5; düzey {'B3': 4, 'B2': 1}; bulgu metni okunmamış 5. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Mersin/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- damla sulama: 1 kayıt; yapılmadı: okunmuş bulgu yok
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

Konuya uyan **11** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Mısır Tüccarlarının Sosyo-Ekonomik, Ticari ve Karlılık Yapısı: Adana Örneği** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1930940
  - “Karlılık analizi sonuçlarına göre mısır ticaretinde ton başına ortalama gelir 3,588.27 TL, toplam masraf 2,927.15 TL, değişken masraf 2,644.63 TL, brüt kar 943.64 TL ve net kar 661.12 TL olarak hesaplanmıştır.”

- **İklim Değişikliği Boyutunda Tarımsal Üreticilerin Net Karı Yüksek Ürünlere Yönlendirilmesi; Şakayık (Paeonia) Bitkisi Örneği** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1797137
  - “İncelenen işletmelerde arpanın dekara net getirisi 828 TL, çerezlik ayçiçeğinin dekara net getirisi 2.364 TL, dane mısırın dekara net getirisi 5.498 TL, ekmeklik buğdayın dekara net getirisi 1.583 TL, fasulyenin (kuru) dekara net getirisi 8.203TL, şeker pancarının dekara net getirisi 9.465 TL olduğu”
  - “2 yaşında bir şakayık bahçesinin dekara net getirisinin 466.104 TL, 5 yıllık bir şakayık bahçesinin dekara net getirisinin 1.641.080 TL, 7 yıllık bir şakayık bahçesinin dekara net getirisinin 1.976.474 TL, 10 yıllık şakayık bahçesinin dekara net getirisinin 2.323.078 TL olduğu tespit edilmiştir.”

- **Mısır Üretiminde Organomineral ve Yaprak Gübre Uygulaması Etkinliğinin Verim ve Karlılık Açısından Değerlendirilmesi** (2024, Türk Tarım ve Doğa Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.30910/turkjans.1459086
  - “Buna göre DAP-ÜRE uygulaması net kar 7828.85 ₺ da-1,bürüt kar 8267.96 ₺ da-1 ve nispi kar 3.296 ₺ da-1 olarak kaydedilmiştir.”

- **Bingöl İli Silajlık Mısır Üretim Faaliyetinin Mevcut Durumu ve Ekonomik Analizi** (2022, ÇOMÜ Ziraat Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33202/comuagri.1177119
  - “1 kg kuru fasulye üretim maliyeti 0.18₺ olarak belirlenmiştir.”

- **Gümüşhane İli Kelkit İlçesinde Konvansiyonel ve Organik Silajlık Mısır Üretim Maliyeti** (2021, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.913874
  - “Silajlık mısırın maliyeti konvansiyonel ve organik üretim yapan işletmelerde sırasıyla 0.086 ₺ kg-1 ve 0.072 ₺ kg-1 olarak hesaplanmıştır.”
  - “Devlet desteği çıkarıldıktan sonra silajlık mısırın maliyeti konvansiyonel ve organik üretim yapan işletmelerde sırasıyla 0.061 ₺ kg-1 ve 0.035 ₺ kg-1 olarak bulunmuştur.”

- **Total costs, labor requirements and work efficiencies in second fodder corn silage production: A case study from Samsun Province in Turkey*** (2021, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.932426
  - “The total variable and fixed costs are calculated as 3047.70 TL ha-1 and 7986.60 TL ha-1, respectively The share of variable and fixed costs in total production costs was determined as 27.59 and 72.41%, respectively.”

- **Damla Sulama Desteklemelerinin Silajlık Mısır Üretimi Üzerine Etkisi: Edirne İli Örneği** (2020, Uluslararası Tarım ve Yaban Hayatı Bilimleri Dergisi; lisans: cc-by-nc) — https://doi.org/10.24180/ijaws.754046
  - “Üretim masrafları toplamı destek alan işletmelerde 1538.20 TL da-1, destek almayan işletmelerde 1597.09 TL da-1 olarak belirlenmiştir.”
  - “Brüt kâr destek alan ve almayan işletmelerde sırasıyla 865.03 TL da-1 ve 483.18 TL da-1 olarak hesaplanmıştır.”

- **Amasya İli Merkez İlçeye Bağlı Köylerde Mısır Üretim Maliyetinin Saptanması** (2020, Gaziosmanpaşa Bilimsel Araştırma Dergisi; lisans: belirtilmemiş) — https://openalex.org/W4225718251
  - “1 kg dane mısır maliyeti 0.56 TL’dir.”
  - “1 kg silajlık mısırın maliyeti 0.13 TL olarak hesaplanmıştır.”

- **Çanakkale‘de Tarımsal Faaliyet Gösteren İşletmelerin Üretim Tercihlerinin Ürün Maliyetleriyle Değerlendirilmesi** (2019, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v7i11.1990-2000.2985
  - “Ürün maliyetlerine bakıldığında ise domates 0,52 TL/ kg, çeltik 1,56 TL/kg, tane mısır 1,16 TL/kg, silajlık mısır 0,14 TL/kg, buğday 0,69 TL/kg ve ayçiçeği 1,44 TL/kg bulunmuştur.”

- **Samsun İli Bafra İlçesinde İkinci Ürün Silajlık Mısır Üretiminde Toplam Masraf, İş Gücü Gereksinimi ve İş Başarılarının Belirlenmesi** (2016, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v4i12.1149-1156.967
  - “According to the results, total variable and fixed costs were calculated 2827.80 TL ha-1 and 4224.60 TL ha-1.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 33, sayısal bulgu çıkan **11**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Multiyear evaluation of agronomic traits, nutritional quality, macro and microelement profiles of white maize genotypes (Zea mays L.) under Black Sea conditions** (2026, Frontiers in Plant Science; lisans: cc-by) — https://doi.org/10.3389/fpls.2026.1793293
  - verim: “Grain yield showed wide genotypic variation (7.23-11.43 t ha-1), with P2948W ranking highest and TTBYM2019-37 lowest on the across-year mean basis, whereas pollen shedding occurred within a narrower window (73.7-78.1 days after planting).”

- **Agronomic performance and grain quality assessment of selected maize genotypes in the Black Sea Region of Türkiye** (2026, Frontiers in Plant Science; lisans: cc-by) — https://doi.org/10.3389/fpls.2026.1880606
  - verim: “Among the tested genotypes, P2088 yielded the highest average grain yield (14.50 t ha-1), while KALUMET showed the latest flowering and the tallest plants.”

- **Evaluation of irrigation strategies and crop water stress index in maize under Mediterranean conditions** (2026, Chilean journal of agricultural research; lisans: cc-by-nc) — https://doi.org/10.4067/s0718-58392026000500845
  - verim: “Grain yield was highest under FI (17 370 kg ha -1 ) and lowest under RF (7460 kg ha -1 ).”
  - girdiler: “Five irrigation strategies were compared: Full irrigation (FI), where the measured soil water deficit in the 0-60 cm profile was refilled to field capacity at 7 d intervals; DI75, DI50 and DI25, receiving 75%, 50% and 25% of the irrigation water applied in FI; and rainfed (RF) without irrigation.”
  - girdiler: “Although yield decreased with increasing water restriction, water productivity (WP) and irrigation water productivity (IWP) improved as irrigation inputs declined, with maximum WP and IWP obtained in DI25.”

- **Bio-ecology of the harmful leafhopper Zyginidia sohrab Zachvatkin, 1947 (Hemiptera: Cicadellidae) in maize fields of the Central Anatolia Region** (2026, Bitki Koruma Bülteni; lisans: belirtilmemiş) — https://doi.org/10.16955/bitkorb.1841836
  - girdiler: “Following emergence, adults feed for approximately 1–1.5 months on barley, wheat, and weeds growing along field margins.”

- **Cold atmospheric plasma‐mediated zearalenone degradation in corn: process optimization and nutritional quality implications** (2026, Journal of the Science of Food and Agriculture; lisans: belirtilmemiş) — https://doi.org/10.1002/jsfa.71178
  - anlamlilik: “RESULTS: Treatment distance (2-6 cm), exposure time (20-300 s), and initial ZEN concentration (100-900 μg L-1) significantly affected ZEN reduction (P < 0.05; adjusted R2 = 0.9711).”

- **Ceviz Kabuğu Atığının Mısır Silajında Katkı Maddesi Olarak Kullanımı** (2025, Euroasia Journal of Mathematics Engineering Natural and Medical Sciences; lisans: cc-by-nc) — https://doi.org/10.5281/zenodo.16901907
  - anlamlilik: “The addition of walnut green husks to maize was reduce total yeast mold density (P=0.000).”

- **Akdeniz Ekolojik Koşulları Altında Mısır Yetiştiriciliği Yapılan Tarım Topraklarının Ekim Öncesi ve Sonrası N, P ve K Elementlerinin Konumsal Dağılımlarının Bel** (2024, ÇOMÜ Ziraat Fakültesi Dergisi; lisans: cc-by) — https://doi.org/10.33202/comuagri.1430126
  - girdiler: “Bu çalışma, mısır yetiştiriciliği yapılan 61.5 dekar sulu tarım arazisinde ekim öncesi ve hasat sonrasında toprakların temel besin elementlerinden olan toplam azot (N), alınabilir fosfor (Pal) ve alınabilir potasyum (Kal) içeriklerinin alansal dağılımlarının belirlenmesi amacıyla yürütülmüştür.”

- **The Effect of Covering Corn Silage with Tomato or Apple Pomace on Fermentation Parameters and Feed Quality** (2024, Fermentation; lisans: cc-by) — https://doi.org/10.3390/fermentation10070372
  - anlamlilik: “The gas production from the immediately soluble fraction (a) of corn silage was only affected when the corn silage was covered with a combination of AP and PE compared to the CPE group (p < 0.001).”

- **Mısır Bitkisinde Yapraktan Uygulanan Eksogen Uygulamalarının Bitkideki Azota ve Verime Etkisi** (2023, Osmaniye Korkut Ata Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: cc-by) — https://doi.org/10.47495/okufbed.1223343
  - verim: “Glisinbetain uygulaması ile kontrol uygulaması arasında P.2088 çeşidinde %9,2’lik, Sancia çeşidinde ise %16.2’lik dane veriminde artış sağlanmıştır.”

- **Determination of Nutritional Quality and Aerobic Stability of Sorghum, Maize, and Sorghum-Maize Mixture Silages** (2022, Tekirdağ Ziraat Fakültesi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33462/jotaf.889657
  - anlamlilik: “The NDF and ADF values of silages varied between 520.52-588.32 and 234.98-309.01 g kg-1, and the differences between silages were significant (P<0.01).”
  - anlamlilik: “The lactobacilli and yeast content of silages were significant and varied between 5.18-7.41 and 5.18-7.29 log cfu g-1, and the highest and lowest values were observed in SM and S silages, respectively (P<0.01).”

- **Measurement of resource use efficiency in corn production: a two-stage data envelopment analysis approach in Turkey** (2022, Ciência Rural; lisans: cc-by) — https://doi.org/10.1590/0103-8478cr20210022
  - girdiler: “The most ineffective source in terms of farms performance is machine expenditures with 68.2% of excessive use followed by labor use.”
  - uygulanabilirlik: “These results suggested that if farms reduced their input use by 11.3% on average, they can achieve the same output level and be able to reach full technical efficiency.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **103** yayın; 2010 sonrası 97, açık erişim 78. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Field-level evaluation of honey bee exposure and risk from pesticides used in maize production | Environmental Monitoring and Assessment | cc-by | https://doi.org/10.1007/s10661-026-15482-z |
| 2026 | Evaluating the Effectiveness of Biogenic Silicon Sources and Na-Silicate as Silicon Fertilizers in Mitigating Boron Toxicity in Maize | Journal of soil science and plant nutrition | cc-by | https://doi.org/10.1007/s42729-025-02920-z |
| 2026 | Effects of Biochar on Soil Chemical, Physical, and Biochemical Properties, Silage Maize Yield, Water Productivity and Economic Returns under | Pedosphere | belirtilmemiş | https://doi.org/10.1016/j.pedsph.2026.02.011 |
| 2026 | Unintended Effects of Water‐Saving Policy: Irrigated Corn Expansion in Türkiye | Australian Journal of Agricultural and Resource Ec | belirtilmemiş | https://doi.org/10.1111/1467-8489.70090 |
| 2026 | Multiyear evaluation of agronomic traits, nutritional quality, macro and microelement profiles of white maize genotypes (Zea mays L.) under  | Frontiers in Plant Science | cc-by | https://doi.org/10.3389/fpls.2026.1793293 |
| 2026 | Multi-year evaluation of silage yield, quality, and stability of maize (Zea mays L.) genotypes in the central Black Sea region of Türkiye | Scientific Reports | cc-by-nc-nd | https://doi.org/10.1038/s41598-026-48410-9 |
| 2026 | Reduced irrigation demand in maize cultivation through soil amendment with sheep wool: a natural water retention strategy | Plant and Soil | cc-by | https://doi.org/10.1007/s11104-026-08625-1 |
| 2026 | Agronomic performance and grain quality assessment of selected maize genotypes in the Black Sea Region of Türkiye | Frontiers in Plant Science | cc-by | https://doi.org/10.3389/fpls.2026.1880606 |
| 2026 | Diversity and occurrence of plant-parasitic nematodes in maize, cotton, soybean and peanut, with morphological and molecular characterisatio | Nematology | belirtilmemiş | https://doi.org/10.1163/15685411-bja10512 |
| 2026 | Genomic prediction of silage traits in maize hybrids using additive, dominance, and epistatic models | Euphytica | belirtilmemiş | https://doi.org/10.1007/s10681-026-03789-4 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-4e5694fa3673c475`, P0, puan 80): **Mazot: kullanım miktarı kaynağı bulunamadı** — konu `ekonomi`, ürün `maize`, kapsam Adana.

Arama: 25 kaynak × dil, 1 erişilemedi; 96 ham sonuç, 38 ilgili yayın, 29 yayında aday cümle, 20 yayında ölçülmüş etki; Türkiye adresli 3. Süre 123.3 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Analitik Hiyerarşi Yöntemi ile Bitki Koruma Makinesi Seçimi: Mısır Bitkisi Örneği (2024; Turkish Journal of Agriculture - Food Science and Technology; TR; dil tr) — https://doi.org/10.24925/turjaf.v12i3.453-461.6722
   - *olculmus_etki:* Literatürden yararlanılarak belirlenen kriterler arasından bitki koruma makinesi seçimi probleminde yöntemin etkililiği (%30) en önemli kriter olmuştur.
   - *olculmus_etki:* Erken dönemde bitki koruma makinaları tercih ağırlığı birbirine yakın olup zirai insansız hava aracı için 0,35, traktör tahrikli pülverizatör için 0,34, sırt pülverizatörü için 0,31 olduğu görülmüştür.
   - *nitel_etki:* Belirlenen yedi kriter, üç farklı bitki koruma makinası için Analitik Hiyerarşi Süreci (AHP) değerlendirme formu ile uzmanların görüşlerine sunulmuş ve elde edilen kriter ağırlıklar dikkate alınarak sonuçlar hesaplanmıştır.
2. Kahramanmaraş İli Pazarcık İlçesinde Mısır Üretim Faaliyetinin Ekonomik Analizi (2018; Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; TR; dil tr) — https://doi.org/10.18016/ksutarimdoga.vi.472962
   - *oneri:* Bu sebeple prim desteklerinin ve diğer girdi desteklerinin arttırılması önerilmektedir.
3. Exploring Winter Legume Cover Crop Management Strategies in Irrigated Maize Monoculture Systems (2026; Agronomy; CH; dil en) — https://doi.org/10.3390/agronomy16060630
   - *olculmus_etki:* During a four-year field trial, under irrigated conditions in the Ebro valley (NE Spain), three leguminous cover crop species (pea, common vetch and hairy vetch), two cover crop seeding methods (conventional tillage and no-tillage) and two seeding rates (normal and 25% reduced) were tested and compa
   - *olculmus_etki:* Pea and common vetch produced more biomass (+76%) and had a higher N uptake (+50 to 60%) compared to hairy vetch.
   - *olculmus_etki:* The sowing of the cover crops after no-tillage combined with a reduced sowing rate reduced biomass production by 14%.
4. Préface (2011; INRAE Productions Animales; FR; dil fr) — https://doi.org/10.20870/productions-animales.2010.23.2.3292
   - *olculmus_etki:* La sélection génétique a renforcé les gains de productivité (+ 40 oeufs pour une année de production et réduction de l’indice de consommation de 15% en 20 ans !).
   - *olculmus_etki:* La consommation de protéines de l’oeuf a augmenté de plus de 25% en 20 ans (2,53 g/personne/j vs 4,3 g pour le lait en 2005) et poursuivra sa croissance rapide notamment dans les pays en développement
   - *nitel_etki:* L’objet de ce numéro spécial d’INRA Productions Animales est de rassembler les principales informations qui ont contribué au développement économique récent de ce produit, de rappeler les efforts en génétique, élevage et nutrition qui ont assuré des progrès quantitatifs et qualitatifs remarquables d
5. <b>Impactos financeiros da adoção de manejo integrado de pragas na cultura do tomateiro</b> - DOI: 10.4025/actasciagron.v26i2.1889 (2008; Acta Scientiarum. Agronomy; BR; dil en) — https://doi.org/10.4025/actasciagron.v26i2.1889
   - *olculmus_etki:* O uso de NC reduziu de 25 a 87% as aplicações de inseticidas e em 20% o custo de produção.
   - *olculmus_etki:* A adoção de NC + faixas de cultivo reduziu em 37% o custo de produção e possibilitou a ocorrência de maiores populações de Hymenoptera predadores, principalmente no cultivo de inverno-primavera.
   - *nitel_etki:* O tratamento que apresentou as maiores produtividades e rentabilidade econômica, além de proporcionar a maior redução nas aplicações de inseticidas, foi o uso de faixa de cultivo com sorgo + NC
6. Avaliação econômica da terminação em confinamento de novilhos jovens e superjovens de diferentes grupos genéticos (2006; Revista Brasileira de Zootecnia; BR; dil en) — http://www.scielo.br/scielo.php?script=sci_arttext&pid=S1516-35982006000100039
   - *olculmus_etki:* Objetivou-se avaliar economicamente a terminação em confinamento de novilhos jovens e superjovens dos grupos genéticos 5/8Charolês (CH) 3/8Nelore (NE) e 5/8NE 3/8CH.
   - *olculmus_etki:* As lucratividades total e mensal foram, respectivamente, de 25,79 e 4,19% para os novilhos jovens, de 26,19 e 2,68% para os superjovens PF e de 28,11 e 3,60% para os superjovens ECF, demonstrando que a redução no período de alimentação em confinamento de novilhos de corte promoveu aumento na lucrati
7. Propuesta de agrupación de pequeños productores de maíz para alcanzar la eficiencia económica en el Estado de México (2023; Revista Mexicana de Ciencias Agrícolas; MX; dil es) — https://doi.org/10.29312/remexca.v14i3.3036
   - *olculmus_etki:* Los resultados indican que la agrupación para movilización de semilla mejorada (UPISM) sea 33-40 ha o de 6-27 UP reduciendo el costo en 55%, para el caso de fertilizante (UPIF) de 15-25 ha o de 3 a 14 UP que permite reducir el costo en 27%, la adquisición de maquinaria (UPITR) es rentable a partir d
   - *olculmus_etki:* Por último, la UPI Integral sugiere la agrupación de 40 ha lo que permitiría reducir los costos en 55, 38, 10 y 48%, respectivamente.
8. Determinación del potencial promotor del crecimiento vegetal de Azotobacter spp. aislados de la rizósfera de malezas en cultivos de maíz (Zea mays L.) (2015; Scientia Agropecuaria; PE; dil en) — http://www.redalyc.org/articulo.oa?id=357643270002
   - *olculmus_etki:* Los fertilizantes químicos representan entre 20% y 30% de los costos de producción de un cultivo, utilizados correctamente incrementan la productividad y rentabilidad; sin embargo, cada año aumenta la cantidad de fertilizantes por aplicar, debido a la deficiencia de adsorción en el suelo y absorción
   - *olculmus_etki:* Las bacterias se aislaron de la rizósfera de malezas, obteniendo 305 cultivos puros de bacterias, de los cuales 133 cultivos puros (43,7%) se identificaron como Azotobacter spp., investigándose su reacción bioquímica en reducción de nitratos, utilización de sacarosa, glucosa, maltosa, manitol, ramno

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=m%C4%B1s%C4%B1r%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=m%C4%B1s%C4%B1r%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=m%C4%B1s%C4%B1r%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=m%C4%B1s%C4%B1r%20%C3%BCretim%20maliyeti%20azaltma)
