# Pilot 14 — Tarım robotları

**Soru:** Küçük ve orta ölçekli Türkiye işletmelerine uygun (ucuz, ortak kullanılabilir) tarım robotları hangileri, hangi işte işçilik tasarrufu sağlar ve kooperatif kullanımında maliyeti nedir?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-kucuk-uretici-robot-20261213T181840Z-977d6d08` |
| İller | Antalya, Mersin |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 22 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 1 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 2 yayın, 2020 sonrası 2 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 4, düzey {'B3': 3, 'B2': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 3 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 45 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 5.3 sn / 177.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Küçük ve orta ölçekli Türkiye işletmelerine uygun (ucuz, ortak kullanılabilir) tarım robotları hangileri, hangi işte işçilik tasarrufu sağlar ve kooperatif kullanımında maliyeti nedir?

Görev: `v7-kucuk-uretici-robot-20261213T181840Z-977d6d08` · iç analiz, yayın yok · 2026-12-13T18:18:40Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2587 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2598 ms |  |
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
| iklim | tamam | 488 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 2 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 86 ms | 3 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1224 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 208 ms | 28 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 5 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 299 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir. |
| yem | tamam | 0 ms | 2 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 254 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Antalya | 36.9, 30.9 | 2015-2025 | 19.8 | 905.6 | 751.8 | 36.9 | 0.7 | 4/2016-2025 |
| Mersin | 36.7, 33.8 | 2015-2025 | 10.4 | 520.3 | 731.1 | 0.0 | 113.5 | 3/2016-2025 |

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Antalya | 2015-2025 | 14.4 | 768.9 | 3.5 | 39.3 | 0.9733 |
| Mersin | 2015-2025 | 16.2 | 621.3 | 1.6 | 15.7 | 0.9699 |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Antalya | tomato | 2025 | 2.684.609 |  |
| Antalya | pepper | 2025 | 778.798 |  |
| Mersin | tomato | 2025 | 725.007 |  |
| Mersin | pepper | 2025 | 235.854 |  |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Antalya / tomato: ekim 01-04, son don en geç 15/03 → hic_bir_yil_sonrasinda_don_yok
- Mersin / tomato: ekim 01-04, son don en geç 03/03 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Antalya | 1237.0 | 2015-2025 | biber (sivri): 734; domates (sofralık): 656 | 0.5455 (2024) |
| Mersin | 1316.0 | 2015-2025 | biber (sivri): 810 | 0.76 (2024) |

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

- Antalya: clay_0-5cm_mean 23.1445 %; phh2o_0-5cm_mean 6.9140 pH; sand_0-5cm_mean 38.8401 %; soc_0-5cm_mean 47.4318 g/kg; ocd_0-5cm_250m 40.5699 kg/m3; ocs_0-30cm_250m 49.7693 t/ha; cfvo_0-5cm_250m 20.981 vol%; wv0033_0-5cm_250m 30.6359 vol%; wv1500_0-5cm_250m 19.2303 vol%
- Mersin: clay_0-5cm_mean 25.9723 %; phh2o_0-5cm_mean 7.0898 pH; sand_0-5cm_mean 36.2646 %; soc_0-5cm_mean 44.9070 g/kg; ocd_0-5cm_250m 38.9118 kg/m3; ocs_0-30cm_250m 45.9255 t/ha; cfvo_0-5cm_250m 20.0835 vol%; wv0033_0-5cm_250m 29.7991 vol%; wv1500_0-5cm_250m 19.4424 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

2 ilde yılın en yüksek aylık öğle THI'si: en düşük 73.7, medyan 84.3, en yüksek 84.3. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Antalya | 84.3 | 8 |
| Mersin | 73.7 | 7 |

## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)

| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |
|---|---|---|---|---|---|---|
| tomato | Tomatoes | 2026-10 | 19.85 | 15.73–64.33 (2025-11–2026-10) | 17.36 | TL/kg |

Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir.

## Pazar (borsa bültenleri)

- Antalya / pepper: işlem görmüş fiyat 0; hal bülteninde var
- Antalya / tomato: işlem görmüş fiyat 0; hal bülteninde var
- Mersin / pepper: işlem görmüş fiyat 0; hal bülteninde var
- Mersin / tomato: işlem görmüş fiyat 0; hal bülteninde var

## Eksik bilgiler (45)

- don / pepper / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / pepper / Mersin: don–ekim karşılaştırması bu ürün için yok
- su / Antalya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mersin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / tomato / Mersin: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- ekonomi / tomato / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / pepper / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / tomato / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / tomato / Mersin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / pepper / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / pepper / Mersin: Kira: kaynaklı fiyat bulunamadı
- pazar / tomato / Antalya: işlem görmüş borsa fiyatı yok
- pazar / pepper / Antalya: işlem görmüş borsa fiyatı yok
- pazar / tomato / Mersin: işlem görmüş borsa fiyatı yok
- pazar / pepper / Mersin: işlem görmüş borsa fiyatı yok
- pazar / pepper: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- hayvancilik / Antalya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mersin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / pepper / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / tomato / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)
- robotların Türkiye fiyatı ve servis ağı: bu konu için uzman motor ya da veri yok
- küçük işletmede işçilik süresi kaydı: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Antalya/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/pepper**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/tomato**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/pepper**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Antalya | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Antalya | pepper (Diğer ürünler) | 2025 | 244.0 | — |
| Antalya | pepper (Diğer ürünler) | 2026 | 367.0 | — |
| Antalya | pepper (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | tomato (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | tomato (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | tomato (Diğer ürünler) | 2027 | 442.0 | — |
| Mersin | pepper (Diğer ürünler) | 2025 | 244.0 | — |
| Mersin | pepper (Diğer ürünler) | 2026 | 367.0 | — |
| Mersin | pepper (Diğer ürünler) | 2027 | 442.0 | — |

## Bilimsel kanıt

Eşleşen kayıt 4; düzey {'B3': 3, 'B2': 1}; bulgu metni okunmamış 4. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Antalya/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/pepper: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/tomato: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/pepper: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- ot alma robotu: 0 kayıt; yapılmadı: okunmuş bulgu yok
- kooperatif ortak kullanım: 0 kayıt; yapılmadı: okunmuş bulgu yok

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

- **Cost analysis in peanut bagging (human labor & prototype bagging machine)** (2022, Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.37908/mkutbd.1056912
  - “As a result of the cost analysis made within the scope of the study, the cost of bagging using human labor costs 7.2 $ t-1, and the prototype bagging machine costs 9.6 $ t-1.”
  - “It was determined that an average of 2.5% loss occurs due to crushing while the bags were filled with human labor.”

- **Determination of Cost Components Concerning Combine Harvester Use: A Case of Yozgat Province** (2020, Tarım Makinaları Bilimi Dergisi; lisans: belirtilmemiş) — https://openalex.org/W3082052085
  - “According to the research findings, the annual total income regarding combine harvester use was calculated as 18 416 USD and the annual total cost as 14 703 USD.”
  - “The annual net profit was 3 713 USD and the annual profitability was 7.45%.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 31 yayın seçildi; özeti olan 31, sayısal bulgu çıkan **3**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **TobSet: A New Tobacco Crop and Weeds Image Dataset and Its Utilization for Vision-Based Spraying by Agricultural Robots** (2022, Applied Sciences; lisans: cc-by · Türkiye adresli arama) — https://doi.org/10.3390/app12031308
  - girdiler: “Moreover, the precise smart application of pesticides with the proposed system offered a 52% reduction in pesticide usage by spotting the targets only, i.e., tobacco plants.”

- **Adaptive Metaheuristic-Based Methods for Autonomous Robot Path Planning: Sustainable Agricultural Applications** (2022, Applied Sciences; lisans: cc-by · Türkiye adresli arama) — https://doi.org/10.3390/app12030943
  - ekonomik: “According to the simulation results, the proposed method based on the Ex-GWO algorithm has a better success rate of 55.56% in optimal path cost.”

- **Digital Agriculture in Fruit Production** (2026, Erciyes Tarım ve Hayvan Bilimleri Dergisi; lisans: cc-by-nc · Türkiye adresli arama) — https://doi.org/10.55257/ethabd.1867683
  - verim: “Image processing and deep learning–based algorithms (e.g., YOLO, Faster R-CNN) achieve accuracy levels exceeding 90% in fruit detection and disease classification, providing significant advantages for pre-harvest planning and yield forecasting.”
  - girdiler: “As the global population is projected to approach 10 billion by 2050, the resulting increase in food demand, combined with challenges such as climate change, water scarcity, and labor shortages, has made technology-driven approaches in agriculture indispensable.”
  - girdiler: “In fruit production, which is characterized by high labor intensity, this transformation is taking place within the framework of Agriculture 4.0 (Digital Agriculture), through the digitalization of production processes and the integration of Precision Agriculture practices based on the 5R principle…”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **1** yayın; 2010 sonrası 1, açık erişim 1. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2022 | Elhik’s Metamathematics and the robot Philia: Internet Communication Protocol Modelling of Observeds according to Observers | European Journal of Artificial Intelligence and Ma | cc-by-nc | https://doi.org/10.24018/ejai.2022.1.2.3 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-734b3d0856b261d1`, P2, puan 40): **bu konu için uzman motor ya da veri yok** — konu `robotların Türkiye fiyatı ve servis ağı`, ürün `—`, kapsam Türkiye.

Arama: 4 kaynak × dil, 1 erişilemedi; 10 ham sonuç, 8 ilgili yayın, 4 yayında aday cümle, 2 yayında ölçülmüş etki; Türkiye adresli 6. Süre 40.7 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Petrol Fiyatı ve Döviz Kurunun Gıda Fiyatları Üzerine Asimetrik Etkisi: Türkiye Örneği (2021; Business and Economics Research Journal; TR; dil tr) — https://doi.org/10.20409/berj.2021.340
   - *olculmus_etki:* If oil prices increase by 1 U.S.
   - *olculmus_etki:* Dollar, the food price index increases by 0.30 units, and when the U.S.
   - *olculmus_etki:* Dollar rate increases by 1 TL (Turkish Lira), the food price index increases by 16.6 units.
2. Akıllı Turizm (Turizm 4.0) Teknolojileri Üzerine İktisadi Bir Yaklaşım: Türkiye Örneği (2023; Journal of Tourism Intelligence and Smartness; TR; dil tr) — https://doi.org/10.58636/jtis.1244836
   - *olculmus_etki:* Dolayısıyla Endüstri 4.0 ile yaşanan süreçte teknoloji ve inovasyona ilişkin gelişmeler, dijital dönüşüm noktasında turizm işletmelerinin rekabetlerini artırmaktadır.
3. Aracı Kurum Tavsiyelerinin Hisse Senedi Fiyatı Üzerindeki Etkisi: Türkiye Örneği (2017; Muhasebe ve Finansman Dergisi; TR; dil tr) — https://doi.org/10.25095/mufad.396861
   - *oneri:* The purpose of this study is to examine the impact of analysts` recommendations on the stock prices of the listed companies in Borsa Istanbul.
   - *oneri:* Using the event study analysis, it is revealed that there is a significant relationship between analysts’ recommendations and stock prices in the short term and it is possible to earn abnormal returns in the post- event period.
4. Hasta Akışı ve Bekleme Süreleri: Acil Servis ve Poliklinikte Yalın Çözümler (2026; Yalın Sağlıkta Türkiye: Örnekler ve Gelecek Vizyonu; ülke bilgisi yok; dil —) — https://doi.org/10.55094/holistence.599.c38
   - *nitel_etki:* Sonuç olarak, yalın ve nicel araçların entegrasyonu, beklemeyi azaltan, öğrenmeye dayalı, sürdürülebilir bir akış yönetim sisteminin kurulmasını sağlar.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=robotlar%C4%B1n%20T%C3%BCrkiye%20fiyat%C4%B1%20ve%20servis%20a%C4%9F%C4%B1), [DergiPark](https://dergipark.org.tr/tr/search?q=robotlar%C4%B1n%20T%C3%BCrkiye%20fiyat%C4%B1%20ve%20servis%20a%C4%9F%C4%B1), [HAL](https://hal.science/search/index/?q=robotlar%C4%B1n%20T%C3%BCrkiye%20fiyat%C4%B1%20ve%20servis%20a%C4%9F%C4%B1), [AGRIS](https://agris.fao.org/search/en?query=robotlar%C4%B1n%20T%C3%BCrkiye%20fiyat%C4%B1%20ve%20servis%20a%C4%9F%C4%B1)
