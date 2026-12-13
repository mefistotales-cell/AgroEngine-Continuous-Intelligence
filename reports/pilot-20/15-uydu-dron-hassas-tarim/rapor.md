# Pilot 15 — Uydu/dron hassas tarım

**Soru:** Çukurova ve Güneydoğu'da pamukta hassas tarım teknolojileri (değişken oranlı uygulama, akıllı sulama, uzaktan algılama) su, gübre ve işçilik maliyetini ne kadar azaltabilir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-pamuk-hassas-tarim-20261213T181848Z-06219f46` |
| İller | Adana, Şanlıurfa |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 33 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 173 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 3 yayın, 2020 sonrası 3 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 1, düzey {'B2': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 9 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 20 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 4.5 sn / 179.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Çukurova ve Güneydoğu'da pamukta hassas tarım teknolojileri (değişken oranlı uygulama, akıllı sulama, uzaktan algılama) su, gübre ve işçilik maliyetini ne kadar azaltabilir?

Görev: `v7-pamuk-hassas-tarim-20261213T181848Z-06219f46` · iç analiz, yayın yok · 2026-12-13T18:18:48Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 1770 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2600 ms |  |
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
| iklim | tamam | 479 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 0 |  |
| toprak | tamam | 14 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 86 ms | 2 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1244 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 172 ms | 10 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 9 ms | 1 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 322 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir. |
| yem | tamam | 0 ms | 1 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 260 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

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
| Adana | cotton | 2025 | 46.550 | Pamuk. Çırçırlanmamış (Kütlü): 466 Kg/Dekar |
| Şanlıurfa | cotton | 2025 | 807.082 | Pamuk. Çırçırlanmamış (Kütlü): 476 Kg/Dekar |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Adana / cotton: ekim 11-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Şanlıurfa / cotton: ekim 01-05, son don en geç 05/04 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | pamuk: 763 | 0.98 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | pamuk: 933 | 1.0091 (2024) |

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

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| cotton | Cotton (not ginned) | 2026-10 | 36.92 | 27.17–36.92 (2025-11–2026-10) | 28.28 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Adana / cotton: işlem görmüş fiyat 3; hal bülteninde yok; Kütlü Pamuk (40 Rand. Makine Toplama) 38.0–39.5 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. 1B (51-52R) 93.0–94.0 TL (birim: kanit_gerekli, 2026-12-09); Roll. Çuk. Std. Eks.(41R) 94.0–95.0 TL (birim: kanit_gerekli, 2026-12-09)
- Şanlıurfa / cotton: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (20)

- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- ekonomi / cotton / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Adana: İşçilik: miktarın dönemi belgede yok
- ekonomi / cotton / Adana: Sulama: kaynaklı fiyat bulunamadı
- ekonomi / cotton / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / cotton / Şanlıurfa: Kira: fiyat başka bir ile ait
- pazar / cotton / Şanlıurfa: işlem görmüş borsa fiyatı yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Şanlıurfa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / cotton / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- teknoloji yatırımı için Türkiye teklif fiyatları: bu konu için uzman motor ya da veri yok
- kooperatif ortak kullanım örnekleri: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/cotton**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12661.22–17204.72 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/cotton**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12932.92–17573.92 TL/da; fiyat Cotton (not ginned) 27.17–36.92 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Adana | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Adana | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2025 | 549.0 | planli_uretim: 549, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2026 | 825.75 | planli_uretim: 825.75 |
| Şanlıurfa | cotton (Pamuk (kütlü)) | 2027 | 994.5 | planli_uretim: 994.5 |

## Bilimsel kanıt

Eşleşen kayıt 1; düzey {'B2': 1}; bulgu metni okunmamış 1. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- Türkiye düzeyindedir; il düzeyi değildir.
- Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Adana/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/cotton: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- damla sulama: 0 kayıt; yapılmadı: okunmuş bulgu yok
- değişken oranlı gübreleme: 0 kayıt; yapılmadı: okunmuş bulgu yok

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
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **3** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **A real-time variable rate air and liquid sprayer for orchard applications** (2026, Precision Agriculture; lisans: cc-by) — https://doi.org/10.1007/s11119-026-10331-y
  - “VRA also achieved drift reductions in ground losses (86.95%) and airborne drift (89.98%).”

- **Spray deposition and coverage on nursery trees from precision applications of a laser-guided variable-rate spray system** (2025, Smart Agricultural Technology; lisans: cc-by-nc) — https://doi.org/10.1016/j.atech.2025.101589
  - “Ground deposition was notably lower with VRM (0.17 ± 0.10 µL cm⁻², 4 ± 3 % coverage) than CRM (0.38 ± 0.18 µL cm⁻², 9 ± 6 % coverage), indicating reduced spray loss.”
  - “Thus, the conventional sprayer retrofitted with the laser-guided VRM system could potentially reduce chemical usage by 50 %, reduce ground spray loss by 55 %, while maintaining comparable level of spray deposition and coverage inside canopies.”

- **Tarım İşletmelerinin Sermaye Yapılarının Akıllı Tarıma Uygunluğunun Değerlendirilmesi** (2022, Tarım Ekonomisi Dergisi; lisans: belirtilmemiş) — https://doi.org/10.24181/tarekoder.1009535
  - “Konvansiyonel tarım işletmelerinin yıllık faaliyet sonuçları ise sırasıyla Gayrisafi Üretim Değeri 4 200.90 TL/da, Gayrisafi Hasıla 4 273.38 TL/da, Saf Hasıla 1 448.17 TL/da ve Tarımsal Gelir 1 692.72 TL/da olarak belirlenmiştir.”
  - “Buna karşılık akıllı tarım işletmesinde kullanılan akıllı sistemlerin maliyetleri ise sırasıyla akıllı sulama sistemleri 10 204.08 TL/da, meteoroloji istasyonu 204.08 TL/da, erken uyarı sistemi 204.08 TL/da, zararlı tespiti 30.61 TL/da, drone ile arazi takibi 102.04 TL/da, drone ile ilaçlama 20.00 T”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **9**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review** (2026, Computers and Electronics in Agriculture; lisans: cc-by) — https://doi.org/10.1016/j.compag.2025.111378
  - ekonomik: “The estimated cost of surveying a hectare with PSS oscillates between 15.5€/ha and 130€/ha, according to research data, whereas our company survey resulted in an interval between 142 and 362€/ha.”

- **TRCN100, High-Resolution Gridded Curve Numbers of Türkiye to Use in Hydrological Models** (2026, Journal of Computing in Civil Engineering; lisans: belirtilmemiş) — https://doi.org/10.1061/jccee5.cpeng-6701
  - uygulanabilirlik: “The results suggest that TRCN100, derived from higher resolution ground-based data, offers significant improvements for use in hydrological model studies for Türkiye.”

- **Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review** (2026, EGU General Assembly Conference Abstracts; lisans: cc-by) — https://doi.org/10.5194/egusphere-egu26-19447
  - ekonomik: “According to data, the estimated cost of surveying a hectare with PSS oscillates between 15.5€/ha and 130€/ha, whereas our company survey yielded an interval of 142-362€/ha.”

- **SWOT Uydu Verilerinin Dar Nehir Kesitlerinde Kullanım Potansiyeli** (2026, Turkish Journal of Civil Engineering; lisans: belirtilmemiş) — https://doi.org/10.18400/tjce.1858946
  - uygulanabilirlik: “Sonuçlar, SWOT’un 7–20 m genişlikteki dar nehir kesitlerinde bile saha ölçümleriyle yüksek düzeyde uyum sağladığını göstermiş; bu yönüyle çalışma SWOT’un Türkiye’de, üstelik geniş olmayan akarsularda uygulanabilirliğini ve akım ölçümü olmayan akarsu uygulamalarında kullanılabilirliğini ortaya konmu…”

- **Macar meşesi (Quercus frainetto) meşcerelerinde tek ağaç odun ürün sınıflarının hacim oranlarının belirlenmesi** (2026, Turkish Journal of Forestry | Türkiye Ormancılık Dergisi; lisans: cc-by) — https://doi.org/10.18182/tjf.1965367
  - ekonomik: “Özellikle 20–34 cm çap aralığında tomruk hacim oranındaki hızlı artış, ağaçların çap gelişimiyle birlikte ekonomik ürün potansiyelinin önemli ölçüde yükseldiğini göstermiştir.”

- **Data-Driven Estimation of Eggplant Leaf Chlorophyll Content Under Deficit Irrigation** (2026, Plants; lisans: cc-by) — https://doi.org/10.3390/plants15223567
  - anlamlilik: “Models were validated using stratified hold-out testing (n = 452), leave-one-series-out (LOSO; 15 series), and leave-one-year-out (LOYO; 3 seasons) cross-validation with nested hyperparameter tuning.”
  - anlamlilik: “Parsimonious CatBoost-M5 (irrigation level, cumulative growing degree days, cumulative solar radiation, plant height) achieved RMSE = 0.044 mg g-1 FW on hold-out testing and 0.111 mg g-1 FW (NSE = 0.87) under LOSO, outperforming the best simple benchmark (0.246 mg g-1 FW).”
  - anlamlilik: “0.082-0.094 mg g-1 FW; p < 0.001).”

- **Use of plant indices in early yield estimation for winter wheat** (2025, Journal of Agricultural Faculty of Gaziosmanpasa University; lisans: belirtilmemiş) — https://doi.org/10.55507/gopzfd.1532706
  - girdiler: “The experiment was established according to random blocks experimental design with three replicates and 0, 4, 8, 12 and 16 kg/da nitrogen applications were made.”

- **Early detection of Cercospora beticola and powdery mildew diseases in sugar beet using uncrewed aerial vehicle-based remote sensing and machine learning** (2025, PeerJ; lisans: cc-by) — https://doi.org/10.7717/peerj.19530
  - girdiler: “To effectively evaluate different detection methods in agricultural contexts, the study targeted two key areas: (1) monitoring Cercospora in fields without pesticide application, utilizing the Metos climate station early warning system alongside UAV-based image analysis, and (2) monitoring powdery…”

- **Investigation of the Use of Some Satellite Indices in Monitoring Leaf Area Index in Cotton Plants** (2025, Iğdır Üniversitesi Fen Bilimleri Enstitüsü Dergisi; lisans: other-oa) — https://doi.org/10.21597/jist.1549664
  - girdiler: “This work; In order to realize the LAI estimation without damage, in a shorter time and with less labor-intensive effort, it was made on a total of 27 parcels where cotton cultivation is carried out in 8 villages in Artuklu and Kızıltepe districts of Mardin province.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **173** yayın; 2010 sonrası 167, açık erişim 127. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Linking drought indicators and crop yields through causality and information transfer: a phenology-based analysis | Scientific Reports | cc-by-nc-nd | https://doi.org/10.1038/s41598-025-32185-6 |
| 2026 | Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review | Computers and Electronics in Agriculture | cc-by | https://doi.org/10.1016/j.compag.2025.111378 |
| 2026 | TRCN100, High-Resolution Gridded Curve Numbers of Türkiye to Use in Hydrological Models | Journal of Computing in Civil Engineering | belirtilmemiş | https://doi.org/10.1061/jccee5.cpeng-6701 |
| 2026 | Comparison of soil property predictions in Lithuanian croplands using UAV, satellite, EMI data and machine learning | Computers and Electronics in Agriculture | other-oa | https://doi.org/10.1016/j.compag.2026.111543 |
| 2026 | Saf Kızılçam (Pinus brutia Ten.) Meşcerelerinde Topraküstü Biyokütle ile Yaprak Alan İndeksi Arasındaki İlişkilerin Modellenmesi: Sarıyayla  | Artvin Çoruh Üniversitesi Orman Fakültesi Dergisi | cc-by | https://doi.org/10.17474/artvinofd.1676490 |
| 2026 | Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review | EGU General Assembly Conference Abstracts | cc-by | https://doi.org/10.5194/egusphere-egu26-19447 |
| 2026 | Instance segmentation of different spatial resolution satellite images with Mask R-CNN integration | Acta Geodaetica et Geophysica | belirtilmemiş | https://doi.org/10.1007/s40328-026-00498-1 |
| 2026 | SWOT Uydu Verilerinin Dar Nehir Kesitlerinde Kullanım Potansiyeli | Turkish Journal of Civil Engineering | belirtilmemiş | https://doi.org/10.18400/tjce.1858946 |
| 2026 | Longitudinal multispectral image dataset for ToBRFV disease detection in tomato and pepper plants | Data in Brief | cc-by | https://doi.org/10.1016/j.dib.2026.112927 |
| 2026 | AlphaEarth embeddings versus engineered predictors for soil organic carbon prediction and vegetation greenness-anomaly classification | Zenodo (CERN European Organization for Nuclear Res | belirtilmemiş | https://doi.org/10.5281/zenodo.20683594 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-d557273a76801b1e`, P2, puan 60): **ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı** — konu `su`, ürün `—`, kapsam Adana.

Arama: 25 kaynak × dil, 1 erişilemedi; 83 ham sonuç, 68 ilgili yayın, 36 yayında aday cümle, 26 yayında ölçülmüş etki; Türkiye adresli 5. Süre 123.8 sn.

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
4. Efeito de déficit hídrico transiente e doses crescentes de boro sobre a fertilidade de gemas de videira cv. Itália Effects of transient water stress and increasing doses of boron on the bud fertility in grapevines cv. Itália (2011; Revista Brasileira de Fruticultura; BR; dil en) — http://www.scielo.br/scielo.php?script=sci_arttext&pid=S0100-29452011000200019
   - *olculmus_etki:* Verificou-se que a fertilidade de gemas mostrou efeito linear negativo em função do aumento da tensão de água no solo, diminuindo de 31,88% (-30 kPa), para 23,66% (-70 kPa).
   - *olculmus_etki:* Contudo, a fertilidade de gemas nas videiras submetidas a uma restrição hídrica de -30 kPa foi superior à tensão de -10 kPa; o boro a 3% propiciou a maior taxa de fertilidade de gemas em comparação aos demais tratamentos com boro; a restrição hídrica no solo a -30 kPa ocasionou economia no volume de
   - *olculmus_etki:* It was observed that the bud fertility showed a negative linear effect in keeping with the increase of soil water tension, decreasing from 31.88% (-30 kPa) to 23.66% (-70 kPa).
5. Balancing Water and Nitrogen Inputs to Improve Nitrogen Use Efficiency and Yield in Water-Saving Rice. (2026; Plants (Basel, Switzerland); ülke bilgisi yok; dil en) — https://doi.org/10.3390/plants15223585
   - *olculmus_etki:* Results showed that sprinkler irrigation (I2) increased irrigation water use efficiency by 38.2-50.0% but did not result in a consistent yield advantage.
   - *olculmus_etki:* The application of nitrogen 180 kg ha -1  (N2) better coordinated root uptake, plant N accumulation, and yield attributes, whereas the application of nitrogen 225 kg ha -1  (N3) increased nitrification potential by 25.90-66.12% but also increased ammonia volatilization by 20.39-52.49% and exacerbate
   - *olculmus_etki:* Compared with the application of N 180 kg ha -1  along with furrow irrigation (N2I1), the application of N 180 kg ha -1  along with furrow-sprinkler irrigation (N2I3) increased nitrification potential by 33.54-45.93%, reduced ammonia volatilization by 18.08-21.02%, and improved root activity and pan
6. AI optimized fertilization and irrigation improve wheat yield and quality in semi-arid calcareous soils. (2026; iScience; ülke bilgisi yok; dil en) — https://doi.org/10.1016/j.isci.2026.118194
   - *olculmus_etki:* The AI system reduced water use by 12.5% and nitrogen fertilizer by 28% while increasing grain yield by 8.5%.
   - *olculmus_etki:* Water productivity improved by 24%, nitrogen use efficiency rose from 43% to 72%, grain protein increased by 13%, zinc by 43%, and iron by 33%.
   - *olculmus_etki:* Soil organic carbon increased from 0.42% to 0.48%, microbial biomass carbon increased by 68%, and net greenhouse gas emissions fell by 43%.
7. Evaluación de Cinco Técnicas de Conservación de Agua en Riego por Gravedad en el Cultivo de Maíz (Zea mays) (2025; Ciencia Latina Revista Científica Multidisciplinar; MX; dil es) — https://doi.org/10.37811/cl_rcm.v9i4.19225
   - *olculmus_etki:* Con el fin de generar alternativas tecnológicas de aplicación inmediata que contribuyan a mejorar la eficiencia en el uso del agua del maíz, en el presente estudio se evaluaron tres técnicas parcelarias de riego por gravedad de alta eficiencia: 1) surcos alternos, 2) camas, 3) riego deficitario, com
   - *olculmus_etki:* El mejor tratamiento fue reducción de gasto con 89.1 y 92 % de eficiencia de aplicación y uniformidad, seguido del riego intermitente con eficiencia de aplicación de 85.7 % y 93.3 % de uniformidad.
   - *nitel_etki:* Desde el punto de vista de ahorro y productividad del agua, el mejor tratamiento fue el riego deficitario.
8. Detección de estrés hídrico y niveles de NPK en algodón (Gossypium barbadense L.) mediante imágenes térmicas (2025; Agronomía Mesoamericana; CR; dil es) — https://doi.org/10.15517/jf693w79
   - *olculmus_etki:* El uso de imágenes térmicas obtenidas con VANT permitió estimar un IEHC máximo de 0,39, optimizar el momento del riego y lograr un ahorro de agua del 50 %.
   - *olculmus_etki:* El IEHC demostró ser una herramienta útil para la programación precisa del riego, con potencial para mejorar la eficiencia del uso del agua hasta 2,27 kg/m3 en zonas áridas como La Molina, Perú.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=sulama%20su%20tasarrufu%20programlama), [DergiPark](https://dergipark.org.tr/tr/search?q=sulama%20su%20tasarrufu%20programlama), [HAL](https://hal.science/search/index/?q=sulama%20su%20tasarrufu%20programlama), [AGRIS](https://agris.fao.org/search/en?query=sulama%20su%20tasarrufu%20programlama)
