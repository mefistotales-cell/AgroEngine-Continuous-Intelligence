# Pilot 18 — AB/Türkiye destekleri

**Soru:** Konya ve Adana'da buğday, mısır, pamuk ve ayçiçeğinde Türkiye tarımsal destekleri üretici gelirinin ne kadarını oluşturuyor; AB proje fonlarından (CORDIS) Türkiye ortaklı tarım projeleri hangi alanlarda?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-destekler-20261213T181918Z-0cbcad15` |
| İller | Konya, Adana |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 35 izlenebilir kaynak (adres + SHA-256), 3 DOI; Bakanlık/TAGEM künye eşleşmesi 64 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 1 yayın, 2020 sonrası 1 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 9, düzey {'B2': 4, 'B3': 5} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 73 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 7.1 sn / 187.8 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Konya ve Adana'da buğday, mısır, pamuk ve ayçiçeğinde Türkiye tarımsal destekleri üretici gelirinin ne kadarını oluşturuyor; AB proje fonlarından (CORDIS) Türkiye ortaklı tarım projeleri hangi alanlarda?

Görev: `pilot20-destekler-20261213T181918Z-0cbcad15` · iç analiz, yayın yok · 2026-12-13T18:19:18Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 4 ms |  |
| 3 | Ortak hazine taraması | tamam | 4145 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 2796 ms |  |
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
| iklim | tamam | 495 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 5 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 91 ms | 3 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1251 ms | 1 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 348 ms | 51 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 9 ms | 6 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 312 ms | 2 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 4 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 261 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |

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

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Konya / maize: ekim 01-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Adana / cotton: ekim 11-04, son don en geç 11/04 → bazi_yillarda_sonrasinda_don

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | ayçiçeği: 540; buğday: 410; mısır (dane): 628; mısır (silajlık): 358; pamuk: 763 | 0.98 (2024) |
| Konya | 1291.0 | 2015-2025 | ayçiçeği: 678; buğday: 518; mısır (dane): 692; mısır (silajlık): 597 | 0.56 (2024) |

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
- Konya: clay_0-5cm_mean 30.3750 %; phh2o_0-5cm_mean 7.3679 pH; sand_0-5cm_mean 28.9746 %; soc_0-5cm_mean 31.5282 g/kg; ocd_0-5cm_250m 33.0637 kg/m3; ocs_0-30cm_250m 42.7469 t/ha; cfvo_0-5cm_250m 13.5161 vol%; wv0033_0-5cm_250m 30.4316 vol%; wv1500_0-5cm_250m 19.3488 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

2 ilde yılın en yüksek aylık öğle THI'si: en düşük 77.5, medyan 85.4, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Konya | 77.5 | 7 |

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
- Adana / sunflower: işlem görmüş fiyat 1; hal bülteninde yok; Ayçiçeği (40 Rand. Serbest Piyasa Fiyatı) 32.5–33.5 TL (birim: kanit_gerekli, 2026-12-09)
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Konya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / sunflower: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (73)

- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / cotton / Konya: don–ekim karşılaştırması bu ürün için yok
- don / sunflower / Konya: don–ekim karşılaştırması bu ürün için yok
- don / sunflower / Adana: don–ekim karşılaştırması bu ürün için yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / cotton / Konya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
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
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / cotton / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / sunflower / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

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

Konuya uyan **1** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **Analysis of canola (rapeseed) production cost and income in context of oilseeds production support policies: A case study from Trakya region of Turkey** (2020, Ekonomika poljoprivrede; lisans: cc-by-sa) — https://doi.org/10.5937/ekopolj2002483y
  - “In this study, the average production costs of canola were calculated as 600.13 US$ ha-1.”
  - “Gross profit and net profit excluding support payments were found as 515.98 and 310.32 US$ ha-1, respectively.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 35, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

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

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-21bdd8a1d99ef168`, P0, puan 80): **İlaç: kullanım miktarı kaynağı bulunamadı** — konu `ekonomi`, ürün `wheat`, kapsam Adana.

Arama: 25 kaynak × dil, 1 erişilemedi; 90 ham sonuç, 24 ilgili yayın, 13 yayında aday cümle, 7 yayında ölçülmüş etki; Türkiye adresli 0. Süre 76.7 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. The Effect of Plant Growth-Promoting Rhizobacteria on Soil Properties and the Physiological and Anatomical Characteristics of Wheat under Water-Deficit Stress Conditions (2023; Agriculture; CH; dil en) — https://doi.org/10.3390/agriculture13112042
   - *olculmus_etki:* Results showed that water stress significantly decreased physiological characters such as chlorophyll content (6.7 and 9.8%) and relative water content (13.7 and 11.2%) in both seasons, respectively.
   - *olculmus_etki:* Nevertheless, proline and malondialdehyde (MDA) were increased significantly (26.9, 12.3% and 90.2, 96.4%) in both seasons, respectively, as signals for water stress.
   - *olculmus_etki:* Moreover, the combination of integrated PGPR and 140 kg N ha<sup>−1</sup> significantly improved grain yield and its components as well as grain N uptake in comparison to control treatments.
2. Bridging industrial pretreatment and downstream bioconversion through low-enzyme high-solids ethanol production from unwashed wheat straw (2026; Industrial Crops and Products; NL; dil en) — https://doi.org/10.1016/j.indcrop.2026.124311
   - *olculmus_etki:* Combining sodium hydroxide neutralization, PVA-assisted enzyme protection, and fed-batch feeding improved hydrolysis yield by 18.4%.
   - *olculmus_etki:* The optimized unwashed fed-batch process produced 35.4 g/L ethanol at 25% solids and 2.7 FPU/g dry substrate, with improved ethanol productivity per unit enzyme and a hydrolysis-stage consumables cost of 2988.8 CNY per metric tonne of ethanol under the tested conditions, excluding costs outside the 
   - *nitel_etki:* Baseline hydrolysis showed that enzyme dosage was the main limitation under low-enzyme conditions, while increasing solids loading intensified mass-transfer resistance.
3. USO DE SENSORES ÓPTICOS PARA LA FERTILIZACIÓN DE TRIGO (Triticum aestivum L.) (2013; Terra Latinoamericana; MX, US; dil es) — https://www.redalyc.org/pdf/573/57328308002.pdf
   - *olculmus_etki:* No se detectó reducción en los rendimientos al comparar la práctica convencional de los productores y el uso de sensores (P = 0.2713), la fertilización media aplicada, de acuerdo con la tecnología del uso de sensores, fue inferior en 68 kg de N ha-1 en comparación con la aplicada por los productores
   - *olculmus_etki:* Estos ahorros representaron $1339 ha-1.
   - *oneri:* Se obtuvo una ecuación de predicción del rendimiento, que demostró ser útil en la recomendación de dosis óptimas de fertilizante nitrogenado.
4. Wheat yield sensitivity to compound hot-dry-windy events is increasing in China. (2026; Nature food; ülke bilgisi yok; dil en) — https://doi.org/10.1038/s43016-026-01452-8
   - *olculmus_etki:* High-temperature, low-humidity events increased by 0.7 hours per decade and were associated with the largest yield losses, reducing county-level yield by up to 7.6% at approximately 10 hours of exposure.
   - *olculmus_etki:* County-level yield sensitivity also became increasingly negative during 1981-2018, with estimated changes of -31.5 kg ha -  1  h -1  to -15.6 kg ha -1  h -1 , particularly during the middle and late reproductive stages.
5. Análisis econométrico de la rentabilidad de los inversionistas en la industria panificadora y de pastas colombiana, 2000-2013 (2016; Cuadernos de Administración; CO; dil en) — https://doi.org/10.25100/cdea.v32i55.4255
   - *olculmus_etki:* La rentabilidad del patrimonio (ROE) evidencia una reducción progresiva al pasar de 14,1% en 2000 a 4,4% en 2013; asimismo, el modelo de regresión lineal confirma este comportamiento, explicado en gran medida por los cambios en el margen bruto y la rentabilidad de sus activos.
   - *olculmus_etki:* De otro lado, un aumento en los precios de venta ajustados a la inflación y una reducción sustancial en el consumo per cápita de pan en los 13 últimos años, al pasar de 32 a 24 kilos-habitante-año, indican un pobre desempeño de los ingresos y el uso de sus activos fijos.
6. Dinâmica da produção de grãos no estado de Santa Catarina no período de 2014 a 2024 (2025; Agropecuária Catarinense; BR; dil en) — https://publicacoes.epagri.sc.gov.br/rac/article/view/2054
   - *olculmus_etki:* Como resultado, a área total cultivada com grãos em Santa Catarina aumentou 289 mil hectares no período avaliado, refletindo mudanças no uso do solo e na estratégia produtiva dos agricultores.
   - *nitel_etki:* O milho resultando no aumento da dependência de grãos de outros estados e países.
7. Agricultura en el Cono Sur ¿Qué se conoce, qué falta por conocer? (2018; Siembra; EC; dil en) — https://doi.org/10.29166/siembra.v2i1.1443
   - *olculmus_etki:* El aumento de la producción de granos de los últimos 20 años se ha basado principalmente en una fuerte expansión del área sembrada, en especial la de soya, a partir de la incorporación de nuevas áreas y del cambio de uso de la tierra con una drástica reducción de las áreas bajo pasturas y, en menor 
   - *oneri:* En este artículo se discuten aspectos relacionados al manejo de suelos y cultivos y de los sistemas de producción en cuatro países del Cono Sur en lo que se refiere a: 1) su compleja actualidad (que se conoce), y 2) conceptos y líneas de trabajo que podrían contribuir a una agricultura sostenible (¿
8. Abschätzung der Chancen aus der Förderung von Biokraftstoffen für die ländlichen Regionen in Nordrhein-Westfalen (2006; bonndoc (University of Bonn); ülke bilgisi yok; dil de) — http://hdl.handle.net/20.500.11811/1231
   - *oneri:* Damit eine Steigerung der Wertschöpfung im Ländlichen Raum in NRW durch die Biokraftstoffe/ Bioenergie realisiert werden kann, sollten die Landwirte zu Energiewirten werden.
   - *oneri:* Hier wäre der Aufbau eines Kompetenzzentrums mit regionalen Agenturen in den verschiedenen Agrarlandschaften (Regionalmanagement Nachwachsende Rohstoffe) als optimaler Förderansatz zu empfehlen.
   - *oneri:* Es zeigt sich, dass die nachhaltige Nutzung der Nachwachsenden Rohstoffe ein Querschnittsthema darstellt, und entsprechend sollte die weitere Forschung integrativ und entlang der Produktionskette ausgerichtet sein.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma), [DergiPark](https://dergipark.org.tr/tr/search?q=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma), [HAL](https://hal.science/search/index/?q=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma), [AGRIS](https://agris.fao.org/search/en?query=bu%C4%9Fday%20%C3%BCretim%20maliyeti%20azaltma)
