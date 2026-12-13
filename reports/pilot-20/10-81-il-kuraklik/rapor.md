# Pilot 10 — 81 il kuraklık

**Soru:** Türkiye'nin 81 ilinde son on yılda kuraklık sıklığı (SPEI-12), yağış normali ve buğday üretimi nasıl; hangi iller öncelikli kuraklık riski taşıyor?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-81-il-kuraklik-20261213T182000Z-4f1985bb` |
| İller | 81 il |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 39 izlenebilir kaynak (adres + SHA-256), 4 DOI; Bakanlık/TAGEM künye eşleşmesi 119 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 2'si eksik; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 4, düzey {'B2': 2, 'B3': 2} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 9 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 895 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 34.7 sn / 267.6 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'nin 81 ilinde son on yılda kuraklık sıklığı (SPEI-12), yağış normali ve buğday üretimi nasıl; hangi iller öncelikli kuraklık riski taşıyor?

Görev: `pilot20-81-il-kuraklik-20261213T182000Z-4f1985bb` · iç analiz, yayın yok · 2026-12-13T18:20:00Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 25970 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 8650 ms |  |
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
| iklim | tamam | 4617 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 81 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 88 ms | 91 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1294 ms | 2 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 2021 ms | 558 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 10 ms | 79 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 320 ms | 81 | Türkiye düzeyindedir; il düzeyi değildir. |
| yem | tamam | 0 ms | 1 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
| thi | tamam | 272 ms | 1 | THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.; NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir. |

## İklim

AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.

| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |
|---|---|---|---|---|---|---|---|---|
| Adana | 37.4, 35.6 | 2015-2025 | 19.2 | 1119.9 | 751.2 | 67.6 | 5.0 | 5/2016-2025 |
| Adıyaman | 37.8, 38.3 | 2015-2025 | 16.4 | 555.7 | 604.0 | 58.2 | 33.6 | 4/2016-2025 |
| Afyonkarahisar | 38.6, 30.6 | 2015-2025 | 11.1 | 509.7 | 510.5 | 0.1 | 94.5 | 4/2016-2025 |
| Ağrı | 39.6, 43.3 | 2015-2025 | 6.6 | 711.1 | 500.2 | 0.0 | 168.1 | 4/2016-2025 |
| Amasya | 40.7, 35.7 | 2015-2025 | 13.5 | 523.7 | 543.6 | 9.1 | 56.8 | 4/2016-2025 |
| Ankara | 39.8, 32.6 | 2015-2025 | 11.9 | 452.0 | 475.8 | 1.7 | 86.4 | 2/2016-2025 |
| Antalya | 36.9, 30.9 | 2015-2025 | 19.8 | 905.6 | 751.8 | 36.9 | 0.7 | 4/2016-2025 |
| Artvin | 41.1, 41.8 | 2015-2025 | 8.9 | 1657.6 | 885.7 | 0.0 | 121.7 | 3/2016-2025 |
| Aydın | 37.7, 28.0 | 2015-2025 | 18.2 | 639.1 | 694.9 | 64.6 | 11.9 | 5/2016-2025 |
| Balıkesir | 39.7, 27.9 | 2015-2025 | 14.9 | 603.1 | 664.2 | 4.9 | 27.4 | 4/2016-2025 |
| Bilecik | 40.1, 30.1 | 2015-2025 | 13.6 | 589.6 | 569.1 | 6.0 | 48.9 | 3/2016-2025 |
| Bingöl | 39.0, 40.6 | 2015-2025 | 9.6 | 922.4 | 825.3 | 0.0 | 132.4 | 4/2016-2025 |
| Bitlis | 38.5, 42.4 | 2015-2025 | 8.9 | 704.5 | 696.2 | 0.0 | 124.5 | 4/2016-2025 |
| Bolu | 40.6, 31.6 | 2015-2025 | 8.1 | 791.1 | 765.2 | 0.0 | 120.0 | 3/2016-2025 |
| Burdur | 37.4, 30.1 | 2015-2025 | 12.3 | 492.8 | 566.9 | 0.6 | 68.1 | 5/2016-2025 |
| Bursa | 40.1, 29.0 | 2015-2025 | 12.3 | 872.0 | 692.4 | 0.0 | 44.3 | 4/2016-2025 |
| Çanakkale | 40.0, 26.8 | 2015-2025 | 14.6 | 934.2 | 715.7 | 4.5 | 29.7 | 5/2016-2025 |
| Çankırı | 40.7, 33.5 | 2015-2025 | 10.2 | 625.6 | 519.8 | 1.2 | 114.6 | 2/2016-2025 |
| Çorum | 40.6, 34.7 | 2015-2025 | 11.8 | 524.5 | 555.9 | 3.3 | 87.0 | 2/2016-2025 |
| Denizli | 37.7, 29.3 | 2015-2025 | 13.3 | 434.9 | 640.1 | 2.9 | 59.0 | 5/2016-2025 |
| Diyarbakır | 38.1, 40.3 | 2015-2025 | 16.9 | 672.7 | 612.7 | 81.9 | 45.6 | 6/2016-2025 |
| Edirne | 41.3, 26.6 | 2015-2025 | 15.3 | 569.3 | 725.8 | 13.7 | 41.0 | 5/2016-2025 |
| Elazığ | 38.7, 39.4 | 2015-2025 | 15.5 | 597.8 | 543.3 | 33.9 | 43.3 | 4/2016-2025 |
| Erzincan | 39.7, 39.3 | 2015-2025 | 9.3 | 909.4 | 555.9 | 0.0 | 124.6 | 5/2016-2025 |
| Erzurum | 40.1, 41.5 | 2015-2025 | 4.6 | 752.1 | 524.4 | 0.0 | 181.5 | 4/2016-2025 |
| Eskişehir | 39.6, 31.1 | 2015-2025 | 12.1 | 451.0 | 491.4 | 2.0 | 75.7 | 3/2016-2025 |
| Gaziantep | 37.1, 37.4 | 2015-2025 | 16.0 | 533.0 | 537.3 | 40.9 | 27.4 | 8/2016-2025 |
| Giresun | 40.6, 38.6 | 2015-2025 | 5.2 | 1337.2 | 610.8 | 0.0 | 156.0 | 5/2016-2025 |
| Gümüşhane | 40.3, 39.4 | 2015-2025 | 5.4 | 670.9 | 546.1 | 0.0 | 171.9 | 6/2016-2025 |
| Hakkari | 37.5, 44.1 | 2015-2025 | 6.0 | 961.3 | 708.2 | 0.0 | 167.6 | 3/2016-2025 |
| Hatay | 36.4, 36.3 | 2015-2025 | 19.5 | 632.5 | 801.4 | 66.5 | 2.2 | 3/2016-2025 |
| Isparta | 37.9, 30.9 | 2015-2025 | 12.9 | 568.8 | 597.7 | 0.0 | 37.6 | 3/2016-2025 |
| Mersin | 36.7, 33.8 | 2015-2025 | 10.4 | 520.3 | 731.1 | 0.0 | 113.5 | 3/2016-2025 |
| İstanbul | 41.2, 28.8 | 2015-2025 | 14.8 | 596.7 | 709.0 | 0.2 | 13.9 | 4/2016-2025 |
| İzmir | 38.5, 27.3 | 2015-2025 | 15.5 | 736.6 | 706.0 | 8.3 | 17.6 | 5/2016-2025 |
| Kars | 40.5, 43.1 | 2015-2025 | 6.1 | 775.4 | 554.7 | 0.0 | 170.3 | 6/2016-2025 |
| Kastamonu | 41.5, 33.7 | 2015-2025 | 9.9 | 938.2 | 666.4 | 0.0 | 108.9 | 2/2016-2025 |
| Kayseri | 38.6, 35.8 | 2015-2025 | 8.8 | 567.2 | 446.6 | 0.0 | 128.1 | 4/2016-2025 |
| Kırklareli | 41.7, 27.4 | 2015-2025 | 13.7 | 625.1 | 710.3 | 0.5 | 42.9 | 4/2016-2025 |
| Kırşehir | 39.3, 34.1 | 2015-2025 | 10.6 | 498.3 | 473.0 | 0.4 | 103.2 | 3/2016-2025 |
| Kocaeli | 40.9, 29.9 | 2015-2025 | 14.0 | 953.5 | 855.3 | 0.4 | 21.3 | 3/2016-2025 |
| Konya | 38.0, 32.6 | 2015-2025 | 12.8 | 345.2 | 427.9 | 4.7 | 84.1 | 3/2016-2025 |
| Kütahya | 39.3, 29.6 | 2015-2025 | 10.9 | 576.8 | 605.1 | 1.3 | 102.4 | 5/2016-2025 |
| Malatya | 38.5, 38.1 | 2015-2025 | 15.1 | 433.2 | 476.1 | 51.3 | 57.3 | 6/2016-2025 |
| Manisa | 38.8, 28.1 | 2015-2025 | 15.0 | 488.9 | 660.4 | 14.0 | 44.4 | 4/2016-2025 |
| Kahramanmaraş | 37.9, 37.0 | 2015-2025 | 9.7 | 613.4 | 571.4 | 0.0 | 108.7 | 5/2016-2025 |
| Mardin | 37.3, 40.8 | 2015-2025 | 17.4 | 543.5 | 535.8 | 68.1 | 19.7 | 6/2016-2025 |
| Muğla | 37.0, 28.5 | 2015-2025 | 18.5 | 913.0 | 904.7 | 64.8 | 7.3 | 5/2016-2025 |
| Muş | 39.0, 41.8 | 2015-2025 | 9.3 | 701.3 | 622.5 | 0.0 | 134.8 | 4/2016-2025 |
| Nevşehir | 38.8, 34.7 | 2015-2025 | 12.4 | 376.1 | 422.6 | 5.2 | 92.0 | 3/2016-2025 |
| Niğde | 37.9, 34.7 | 2015-2025 | 9.9 | 524.5 | 464.4 | 0.0 | 109.3 | 4/2016-2025 |
| Ordu | 40.8, 37.5 | 2015-2025 | 10.8 | 1492.5 | 864.1 | 0.0 | 66.3 | 4/2016-2025 |
| Rize | 40.9, 40.9 | 2015-2025 | 5.5 | 1947.7 | 2091.2 | 0.0 | 150.4 | 1/2016-2025 |
| Sakarya | 40.7, 30.5 | 2015-2025 | 14.7 | 986.3 | 865.9 | 0.7 | 22.6 | 3/2016-2025 |
| Samsun | 41.2, 36.0 | 2015-2025 | 11.1 | 871.4 | 744.9 | 0.0 | 62.2 | 2/2016-2025 |
| Siirt | 37.9, 42.1 | 2015-2025 | 15.3 | 845.7 | 740.9 | 49.6 | 66.1 | 3/2016-2025 |
| Sinop | 41.6, 34.9 | 2015-2025 | 10.5 | 788.0 | 757.1 | 0.0 | 72.2 | 2/2016-2025 |
| Sivas | 39.6, 37.3 | 2015-2025 | 8.5 | 513.9 | 497.7 | 0.1 | 129.3 | 5/2016-2025 |
| Tekirdağ | 41.1, 27.4 | 2015-2025 | 14.5 | 604.8 | 709.7 | 1.5 | 31.4 | 5/2016-2025 |
| Tokat | 40.4, 36.6 | 2015-2025 | 10.3 | 674.1 | 573.9 | 0.4 | 90.3 | 5/2016-2025 |
| Trabzon | 40.8, 39.8 | 2015-2025 | 9.6 | 2392.7 | 895.7 | 0.0 | 87.8 | 1/2016-2025 |
| Tunceli | 39.2, 39.5 | 2015-2025 | 10.0 | 806.3 | 715.4 | 0.7 | 132.3 | 5/2016-2025 |
| Şanlıurfa | 37.2, 39.1 | 2015-2025 | 19.0 | 364.9 | 461.1 | 95.6 | 12.9 | 5/2016-2025 |
| Uşak | 38.6, 29.4 | 2015-2025 | 13.5 | 467.5 | 588.6 | 6.6 | 66.7 | 4/2016-2025 |
| Van | 38.5, 43.6 | 2015-2025 | 6.6 | 474.3 | 470.8 | 0.0 | 163.5 | 4/2016-2025 |
| Yozgat | 39.7, 35.2 | 2015-2025 | 11.4 | 464.8 | 518.7 | 3.6 | 105.6 | 3/2016-2025 |
| Zonguldak | 41.3, 31.8 | 2015-2025 | 12.2 | 1016.0 | 1290.4 | 0.0 | 51.6 | 2/2016-2025 |
| Aksaray | 38.4, 33.8 | 2015-2025 | 13.0 | 362.0 | 402.5 | 6.8 | 86.8 | 3/2016-2025 |
| Bayburt | 40.3, 40.2 | 2015-2025 | 7.2 | 598.0 | 542.2 | 0.2 | 162.8 | 5/2016-2025 |
| Karaman | 37.1, 33.3 | 2015-2025 | 11.8 | 360.3 | 500.0 | 0.1 | 69.7 | 6/2016-2025 |
| Kırıkkale | 39.9, 33.7 | 2015-2025 | 12.0 | 472.0 | 506.1 | 2.4 | 82.3 | 2/2016-2025 |
| Batman | 37.9, 41.4 | 2015-2025 | 16.9 | 725.3 | 578.5 | 77.6 | 46.8 | 4/2016-2025 |
| Şırnak | 37.5, 42.5 | 2015-2025 | 14.1 | 720.5 | 722.4 | 24.1 | 77.7 | 5/2016-2025 |
| Bartın | 41.6, 32.5 | 2015-2025 | 13.6 | 1027.1 | 1226.0 | 0.5 | 36.2 | 2/2016-2025 |
| Ardahan | 41.1, 42.8 | 2015-2025 | 4.6 | 961.5 | 664.0 | 0.0 | 194.7 | 5/2016-2025 |
| Iğdır | 39.9, 44.0 | 2015-2025 | 13.1 | 640.7 | 291.1 | 12.5 | 77.9 | 4/2016-2025 |
| Yalova | 40.6, 29.2 | 2015-2025 | 14.0 | 819.3 | 835.8 | 0.2 | 19.5 | 4/2016-2025 |
| Karabük | 41.2, 32.6 | 2015-2025 | 11.1 | 929.2 | 820.3 | 0.5 | 89.9 | 2/2016-2025 |
| Kilis | 36.8, 37.1 | 2015-2025 | 17.4 | 420.0 | 513.8 | 66.5 | 19.2 | 8/2016-2025 |
| Osmaniye | 37.3, 36.3 | 2015-2025 | 18.8 | 789.3 | 884.2 | 27.2 | 5.1 | 5/2016-2025 |
| Düzce | 40.9, 31.2 | 2015-2025 | 13.4 | 1173.9 | 979.0 | 0.3 | 39.2 | 2/2016-2025 |
- **Adana**: tek hücre yağışı 1119.9 mm, tarım alanı normali 751.2 mm (%+49); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Ağrı**: tek hücre yağışı 711.1 mm, tarım alanı normali 500.2 mm (%+42); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Artvin**: tek hücre yağışı 1657.6 mm, tarım alanı normali 885.7 mm (%+87); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Çanakkale**: tek hücre yağışı 934.2 mm, tarım alanı normali 715.7 mm (%+31); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Denizli**: tek hücre yağışı 434.9 mm, tarım alanı normali 640.1 mm (%-32); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Erzincan**: tek hücre yağışı 909.4 mm, tarım alanı normali 555.9 mm (%+64); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Erzurum**: tek hücre yağışı 752.1 mm, tarım alanı normali 524.4 mm (%+43); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Giresun**: tek hücre yağışı 1337.2 mm, tarım alanı normali 610.8 mm (%+119); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Hakkari**: tek hücre yağışı 961.3 mm, tarım alanı normali 708.2 mm (%+36); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Kars**: tek hücre yağışı 775.4 mm, tarım alanı normali 554.7 mm (%+40); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Kastamonu**: tek hücre yağışı 938.2 mm, tarım alanı normali 666.4 mm (%+41); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Ordu**: tek hücre yağışı 1492.5 mm, tarım alanı normali 864.1 mm (%+73); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Trabzon**: tek hücre yağışı 2392.7 mm, tarım alanı normali 895.7 mm (%+167); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Ardahan**: tek hücre yağışı 961.5 mm, tarım alanı normali 664 mm (%+45); tek hücre değerleri bu il için tarımı temsil etmiyor.
- **Iğdır**: tek hücre yağışı 640.7 mm, tarım alanı normali 291.1 mm (%+120); tek hücre değerleri bu il için tarımı temsil etmiyor.

ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.

| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |
|---|---|---|---|---|---|---|
| Adana | 2015-2025 | 18.2 | 885.8 | 19.7 | 8.5 | 0.9525 |
| Adıyaman | 2015-2025 | 16.6 | 588.2 | 68.3 | 46.7 | 1.0 |
| Afyonkarahisar | 2015-2025 | 12.1 | 468.9 | 2.1 | 87.5 | 1.0 |
| Ağrı | 2015-2025 | 7.8 | 679.9 | 0.0 | 163.1 | 1.0 |
| Amasya | 2015-2025 | 12.0 | 611.5 | 2.3 | 76.8 | 1.0 |
| Ankara | 2015-2025 | 12.5 | 428.0 | 4.8 | 88.9 | 1.0 |
| Antalya | 2015-2025 | 14.4 | 768.9 | 3.5 | 39.3 | 0.9733 |
| Artvin | 2015-2025 | 7.7 | 1144.7 | 0.0 | 140.4 | 0.9968 |
| Aydın | 2015-2025 | 18.1 | 675.3 | 52.1 | 12.9 | 0.9886 |
| Balıkesir | 2015-2025 | 14.8 | 659.0 | 4.0 | 26.5 | 0.9669 |
| Bilecik | 2015-2025 | 12.2 | 638.3 | 2.6 | 77.5 | 1.0 |
| Bingöl | 2015-2025 | 9.2 | 932.0 | 0.3 | 144.9 | 1.0 |
| Bitlis | 2015-2025 | 9.8 | 700.3 | 0.0 | 116.7 | 1.0 |
| Bolu | 2015-2025 | 9.8 | 857.8 | 0.3 | 106.7 | 1.0 |
| Burdur | 2015-2025 | 13.1 | 548.1 | 1.8 | 64.6 | 1.0 |
| Bursa | 2015-2025 | 14.4 | 728.1 | 2.5 | 28.5 | 0.998 |
| Çanakkale | 2015-2025 | 15.5 | 692.4 | 2.4 | 16.1 | 0.9115 |
| Çankırı | 2015-2025 | 11.5 | 536.8 | 2.5 | 95.9 | 1.0 |
| Çorum | 2015-2025 | 11.9 | 542.2 | 3.9 | 91.1 | 1.0 |
| Denizli | 2015-2025 | 14.9 | 460.4 | 18.1 | 49.6 | 1.0 |
| Diyarbakır | 2015-2025 | 16.6 | 663.7 | 76.2 | 52.4 | 1.0 |
| Edirne | 2015-2025 | 15.2 | 595.5 | 10.0 | 34.3 | 0.9769 |
| Elazığ | 2015-2025 | 13.9 | 704.1 | 25.4 | 76.8 | 1.0 |
| Erzincan | 2015-2025 | 8.5 | 735.6 | 0.3 | 141.5 | 1.0 |
| Erzurum | 2015-2025 | 7.2 | 642.1 | 0.0 | 162.1 | 1.0 |
| Eskişehir | 2015-2025 | 12.3 | 451.3 | 5.5 | 91.2 | 1.0 |
| Gaziantep | 2015-2025 | 17.4 | 500.0 | 73.1 | 27.5 | 1.0 |
| Giresun | 2015-2025 | 8.1 | 670.9 | 0.8 | 138.8 | 0.9992 |
| Gümüşhane | 2015-2025 | 7.2 | 612.8 | 0.0 | 156.4 | 1.0 |
| Hakkari | 2015-2025 | 7.9 | 844.7 | 0.0 | 159.4 | 1.0 |
| Hatay | 2015-2025 | 18.8 | 582.8 | 39.4 | 4.5 | 0.9734 |
| Isparta | 2015-2025 | 12.1 | 574.2 | 0.7 | 70.1 | 1.0 |
| Mersin | 2015-2025 | 16.2 | 621.3 | 1.6 | 15.7 | 0.9699 |
| İstanbul | 2015-2025 | 15.2 | 632.2 | 0.5 | 11.4 | 0.991 |
| İzmir | 2015-2025 | 17.2 | 713.5 | 31.0 | 16.1 | 0.9836 |
| Kars | 2015-2025 | 6.7 | 717.3 | 0.0 | 169.6 | 1.0 |
| Kastamonu | 2015-2025 | 10.1 | 755.5 | 0.5 | 101.0 | 0.9998 |
| Kayseri | 2015-2025 | 9.7 | 499.2 | 0.6 | 129.1 | 1.0 |
| Kırklareli | 2015-2025 | 14.4 | 614.2 | 2.7 | 40.4 | 0.9998 |
| Kırşehir | 2015-2025 | 12.3 | 430.7 | 4.4 | 94.0 | 1.0 |
| Kocaeli | 2015-2025 | 14.0 | 898.8 | 0.6 | 24.6 | 0.9908 |
| Konya | 2015-2025 | 12.9 | 371.5 | 4.4 | 82.0 | 1.0 |
| Kütahya | 2015-2025 | 11.5 | 557.2 | 2.8 | 95.7 | 1.0 |
| Malatya | 2015-2025 | 12.5 | 478.0 | 10.2 | 99.5 | 1.0 |
| Manisa | 2015-2025 | 16.1 | 560.9 | 30.3 | 30.5 | 1.0 |
| Kahramanmaraş | 2015-2025 | 12.8 | 569.7 | 6.5 | 81.9 | 1.0 |
| Mardin | 2015-2025 | 18.6 | 461.6 | 89.7 | 27.4 | 1.0 |
| Muğla | 2015-2025 | 16.7 | 779.5 | 11.9 | 13.9 | 0.9516 |
| Muş | 2015-2025 | 10.3 | 703.3 | 1.7 | 130.5 | 1.0 |
| Nevşehir | 2015-2025 | 11.5 | 419.2 | 3.3 | 114.5 | 1.0 |
| Niğde | 2015-2025 | 10.7 | 502.0 | 0.4 | 116.5 | 1.0 |
| Ordu | 2015-2025 | 9.0 | 1208.2 | 0.0 | 107.2 | 0.9683 |
| Rize | 2015-2025 | 10.8 | 2245.8 | 0.0 | 65.2 | 0.6356 |
| Sakarya | 2015-2025 | 13.7 | 896.5 | 0.6 | 34.0 | 0.9974 |
| Samsun | 2015-2025 | 12.5 | 725.4 | 0.1 | 46.0 | 0.9767 |
| Siirt | 2015-2025 | 14.9 | 852.1 | 49.3 | 80.9 | 1.0 |
| Sinop | 2015-2025 | 12.5 | 665.6 | 0.8 | 58.0 | 0.9345 |
| Sivas | 2015-2025 | 8.5 | 528.8 | 0.4 | 139.7 | 1.0 |
| Tekirdağ | 2015-2025 | 15.0 | 610.1 | 2.5 | 28.9 | 0.9925 |
| Tokat | 2015-2025 | 10.8 | 670.0 | 1.6 | 109.0 | 1.0 |
| Trabzon | 2015-2025 | 9.1 | 1749.9 | 0.0 | 101.4 | 0.9449 |
| Tunceli | 2015-2025 | 12.1 | 683.7 | 8.4 | 108.1 | 1.0 |
| Şanlıurfa | 2015-2025 | 18.7 | 444.2 | 89.4 | 23.5 | 1.0 |
| Uşak | 2015-2025 | 14.0 | 477.3 | 15.2 | 72.9 | 1.0 |
| Van | 2015-2025 | 7.8 | 524.3 | 0.0 | 157.5 | 1.0 |
| Yozgat | 2015-2025 | 11.2 | 470.6 | 3.2 | 112.5 | 1.0 |
| Zonguldak | 2015-2025 | 13.4 | 930.7 | 0.0 | 34.2 | 0.9955 |
| Aksaray | 2015-2025 | 12.7 | 377.8 | 3.7 | 88.6 | 1.0 |
| Bayburt | 2015-2025 | 6.8 | 654.0 | 0.0 | 160.2 | 1.0 |
| Karaman | 2015-2025 | 12.8 | 348.9 | 3.4 | 76.6 | 1.0 |
| Kırıkkale | 2015-2025 | 12.8 | 434.1 | 6.8 | 87.1 | 1.0 |
| Batman | 2015-2025 | 16.7 | 745.1 | 75.5 | 48.5 | 1.0 |
| Şırnak | 2015-2025 | 17.6 | 682.1 | 84.1 | 51.6 | 1.0 |
| Bartın | 2015-2025 | 13.6 | 942.4 | 0.1 | 29.1 | 0.9986 |
| Ardahan | 2015-2025 | 4.4 | 959.4 | 0.0 | 187.7 | 1.0 |
| Iğdır | 2015-2025 | 12.4 | 717.3 | 11.8 | 116.3 | 1.0 |
| Yalova | 2015-2025 | 14.8 | 722.5 | 1.8 | 16.0 | 0.8825 |
| Karabük | 2015-2025 | 9.7 | 896.4 | 0.5 | 116.4 | 1.0 |
| Kilis | 2015-2025 | 17.6 | 409.7 | 72.5 | 26.1 | 1.0 |
| Osmaniye | 2015-2025 | 18.0 | 773.6 | 40.5 | 15.7 | 1.0 |
| Düzce | 2015-2025 | 12.3 | 1200.2 | 0.1 | 53.4 | 0.9981 |
- **Ordu**: ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in 1.42 katı; bu ilde ERA5-Land yağışı tek başına kullanılmamalı.
- **Trabzon**: ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in 1.94 katı; bu ilde ERA5-Land yağışı tek başına kullanılmamalı.
- **Zonguldak**: ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in 0.7 katı; bu ilde ERA5-Land yağışı tek başına kullanılmamalı.
- **Batman**: ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in 1.38 katı; bu ilde ERA5-Land yağışı tek başına kullanılmamalı.
- **Ardahan**: ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in 1.43 katı; bu ilde ERA5-Land yağışı tek başına kullanılmamalı.
- **Iğdır**: ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in 2.25 katı; bu ilde ERA5-Land yağışı tek başına kullanılmamalı.

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Adıyaman | wheat | 2025 | 139.698 | Buğday. Durum Buğdayı Hariç: 227 Kg/Dekar |
| Afyonkarahisar | wheat | 2025 | 293.573 | Buğday. Durum Buğdayı Hariç: 279 Kg/Dekar |
| Ağrı | wheat | 2025 | 224.458 | Buğday. Durum Buğdayı Hariç: 222 Kg/Dekar |
| Amasya | wheat | 2025 | 233.832 | Buğday. Durum Buğdayı Hariç: 243 Kg/Dekar |
| Ankara | wheat | 2025 | 772.389 | Buğday. Durum Buğdayı Hariç: 192 Kg/Dekar |
| Antalya | wheat | 2025 | 206.089 | Buğday. Durum Buğdayı Hariç: 319 Kg/Dekar |
| Artvin | wheat | 2025 | 347 | Buğday. Durum Buğdayı Hariç: 211 Kg/Dekar |
| Aydın | wheat | 2025 | 107.623 | Buğday. Durum Buğdayı Hariç: 415 Kg/Dekar |
| Balıkesir | wheat | 2025 | 297.009 | Buğday. Durum Buğdayı Hariç: 321 Kg/Dekar |
| Bilecik | wheat | 2025 | 43.800 | Buğday. Durum Buğdayı Hariç: 133 Kg/Dekar |
| Bingöl | wheat | 2025 | 17.895 | Buğday. Durum Buğdayı Hariç: 216 Kg/Dekar |
| Bitlis | wheat | 2025 | 93.446 | Buğday. Durum Buğdayı Hariç: 258 Kg/Dekar |
| Bolu | wheat | 2025 | 142.992 | Buğday. Durum Buğdayı Hariç: 290 Kg/Dekar |
| Burdur | wheat | 2025 | 65.288 | Buğday. Durum Buğdayı Hariç: 291 Kg/Dekar |
| Bursa | wheat | 2025 | 216.363 | Buğday. Durum Buğdayı Hariç: 404 Kg/Dekar |
| Çanakkale | wheat | 2025 | 209.403 | Buğday. Durum Buğdayı Hariç: 331 Kg/Dekar |
| Çankırı | wheat | 2025 | 175.069 | Buğday. Durum Buğdayı Hariç: 197 Kg/Dekar |
| Çorum | wheat | 2025 | 316.360 | Buğday. Durum Buğdayı Hariç: 188 Kg/Dekar |
| Denizli | wheat | 2025 | 93.289 | Buğday. Durum Buğdayı Hariç: 292 Kg/Dekar |
| Diyarbakır | wheat | 2025 | 448.573 | Buğday. Durum Buğdayı Hariç: 229 Kg/Dekar |
| Edirne | wheat | 2025 | 500.597 | Buğday. Durum Buğdayı Hariç: 342 Kg/Dekar |
| Elazığ | wheat | 2025 | 104.852 | Buğday. Durum Buğdayı Hariç: 273 Kg/Dekar |
| Erzincan | wheat | 2025 | 139.768 | Buğday. Durum Buğdayı Hariç: 303 Kg/Dekar |
| Erzurum | wheat | 2025 | 212.488 | Buğday. Durum Buğdayı Hariç: 223 Kg/Dekar |
| Eskişehir | wheat | 2025 | 472.345 | Buğday. Durum Buğdayı Hariç: 271 Kg/Dekar |
| Gaziantep | wheat | 2025 | 161.435 | Buğday. Durum Buğdayı Hariç: 362 Kg/Dekar |
| Giresun | wheat | 2025 | 10.178 | Buğday. Durum Buğdayı Hariç: 145 Kg/Dekar |
| Gümüşhane | wheat | 2025 | 40.500 | Buğday. Durum Buğdayı Hariç: 222 Kg/Dekar |
| Hakkari | wheat | 2025 | 6.567 | Buğday. Durum Buğdayı Hariç: 138 Kg/Dekar |
| Hatay | wheat | 2025 | 125.470 | Buğday. Durum Buğdayı Hariç: 243 Kg/Dekar |
| Isparta | wheat | 2025 | 27.836 | Buğday. Durum Buğdayı Hariç: 178 Kg/Dekar |
| Mersin | wheat | 2025 | 146.558 | Buğday. Durum Buğdayı Hariç: 250 Kg/Dekar |
| İstanbul | wheat | 2025 | 133.074 | Buğday. Durum Buğdayı Hariç: 449 Kg/Dekar |
| İzmir | wheat | 2025 | 91.077 | Buğday. Durum Buğdayı Hariç: 375 Kg/Dekar |
| Kars | wheat | 2025 | 196.628 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Kastamonu | wheat | 2025 | 115.649 | Buğday. Durum Buğdayı Hariç: 250 Kg/Dekar |
| Kayseri | wheat | 2025 | 306.698 | Buğday. Durum Buğdayı Hariç: 197 Kg/Dekar |
| Kırklareli | wheat | 2025 | 379.488 | Buğday. Durum Buğdayı Hariç: 303 Kg/Dekar |
| Kırşehir | wheat | 2025 | 129.205 | Buğday. Durum Buğdayı Hariç: 157 Kg/Dekar |
| Kocaeli | wheat | 2025 | 26.065 | Buğday. Durum Buğdayı Hariç: 286 Kg/Dekar |
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Kütahya | wheat | 2025 | 191.176 | Buğday. Durum Buğdayı Hariç: 199 Kg/Dekar |
| Malatya | wheat | 2025 | 83.583 | Buğday. Durum Buğdayı Hariç: 220 Kg/Dekar |
| Manisa | wheat | 2025 | 188.987 | Buğday. Durum Buğdayı Hariç: 241 Kg/Dekar |
| Kahramanmaraş | wheat | 2025 | 221.237 | Buğday. Durum Buğdayı Hariç: 287 Kg/Dekar |
| Mardin | wheat | 2025 | 295.540 | Buğday. Durum Buğdayı Hariç: 349 Kg/Dekar |
| Muğla | wheat | 2025 | 70.634 | Buğday. Durum Buğdayı Hariç: 283 Kg/Dekar |
| Muş | wheat | 2025 | 242.545 | Buğday. Durum Buğdayı Hariç: 159 Kg/Dekar |
| Nevşehir | wheat | 2025 | 149.477 | Buğday. Durum Buğdayı Hariç: 170 Kg/Dekar |
| Niğde | wheat | 2025 | 170.116 | Buğday. Durum Buğdayı Hariç: 288 Kg/Dekar |
| Ordu | wheat | 2025 | 5.305 | Buğday. Durum Buğdayı Hariç: 126 Kg/Dekar |
| Sakarya | wheat | 2025 | 22.216 | Buğday. Durum Buğdayı Hariç: 274 Kg/Dekar |
| Samsun | wheat | 2025 | 304.535 | Buğday. Durum Buğdayı Hariç: 327 Kg/Dekar |
| Siirt | wheat | 2025 | 52.076 | Buğday. Durum Buğdayı Hariç: 276 Kg/Dekar |
| Sinop | wheat | 2025 | 44.077 | Buğday. Durum Buğdayı Hariç: 278 Kg/Dekar |
| Sivas | wheat | 2025 | 519.258 | Buğday. Durum Buğdayı Hariç: 193 Kg/Dekar |
| Tekirdağ | wheat | 2025 | 665.016 | Buğday. Durum Buğdayı Hariç: 347 Kg/Dekar |
| Tokat | wheat | 2025 | 346.252 | Buğday. Durum Buğdayı Hariç: 240 Kg/Dekar |
| Tunceli | wheat | 2025 | 25.664 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Şanlıurfa | wheat | 2025 | 519.328 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |
| Uşak | wheat | 2025 | 29.385 | Buğday. Durum Buğdayı Hariç: 232 Kg/Dekar |
| Van | wheat | 2025 | 83.228 | Buğday. Durum Buğdayı Hariç: 142 Kg/Dekar |
| Yozgat | wheat | 2025 | 329.214 | Buğday. Durum Buğdayı Hariç: 172 Kg/Dekar |
| Zonguldak | wheat | 2025 | 866 | Buğday. Durum Buğdayı Hariç: 94 Kg/Dekar |
| Aksaray | wheat | 2025 | 205.887 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |
| Bayburt | wheat | 2025 | 48.762 | Buğday. Durum Buğdayı Hariç: 201 Kg/Dekar |
| Karaman | wheat | 2025 | 57.394 | Buğday. Durum Buğdayı Hariç: 152 Kg/Dekar |
| Kırıkkale | wheat | 2025 | 191.141 | Buğday. Durum Buğdayı Hariç: 153 Kg/Dekar |
| Batman | wheat | 2025 | 70.284 | Buğday. Durum Buğdayı Hariç: 233 Kg/Dekar |
| Şırnak | wheat | 2025 | 49.221 | Buğday. Durum Buğdayı Hariç: 227 Kg/Dekar |
| Bartın | wheat | 2025 | 4.113 | Buğday. Durum Buğdayı Hariç: 187 Kg/Dekar |
| Ardahan | wheat | 2025 | 26.903 | Buğday. Durum Buğdayı Hariç: 130 Kg/Dekar |
| Iğdır | wheat | 2025 | 56.891 | Buğday. Durum Buğdayı Hariç: 388 Kg/Dekar |
| Yalova | wheat | 2025 | 5.639 | Buğday. Durum Buğdayı Hariç: 358 Kg/Dekar |
| Karabük | wheat | 2025 | 28.632 | Buğday. Durum Buğdayı Hariç: 230 Kg/Dekar |
| Kilis | wheat | 2025 | 11.264 | Buğday. Durum Buğdayı Hariç: 92 Kg/Dekar |
| Osmaniye | wheat | 2025 | 74.638 | Buğday. Durum Buğdayı Hariç: 207 Kg/Dekar |
| Düzce | wheat | 2025 | 1.145 | Buğday. Durum Buğdayı Hariç: 147 Kg/Dekar |

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410 | 0.98 (2024) |
| Adıyaman | 1425.0 | 2015-2025 | buğday: 411 | 0.5 (2024) |
| Afyonkarahisar | 1171.0 | 2015-2025 | buğday: 499 | 0.46 (2024) |
| Ağrı | 1031.0 | 2015-2025 | buğday: 476 | 0.26 (2024) |
| Amasya | 1046.0 | 2015-2025 | buğday: 523 | 0.7522 (2024) |
| Ankara | 1192.0 | 2015-2025 | buğday: 492 | 0.44 (2024) |
| Antalya | 1237.0 | 2015-2025 | buğday: 455 | 0.5455 (2024) |
| Artvin | 842.0 | 2015-2025 | — | — (—) |
| Aydın | 1358.0 | 2015-2025 | buğday: 418 | 0.95 (2024) |
| Balıkesir | 1163.0 | 2015-2025 | buğday: 407 | 0.7109 (2024) |
| Bilecik | 1012.0 | 2015-2025 | buğday: 487 | 0.4405 (2024) |
| Bingöl | 1073.0 | 2015-2025 | buğday: 722 | 0.36 (2024) |
| Bitlis | 1078.0 | 2015-2025 | buğday: 686 | 0.09 (2024) |
| Bolu | 915.0 | 2015-2025 | — | 0.27 (2024) |
| Burdur | 1203.0 | 2015-2025 | buğday: 535 | 0.55 (2024) |
| Bursa | 1085.0 | 2015-2025 | — | 0.77 (2024) |
| Çanakkale | 1209.0 | 2015-2025 | buğday: 412 | 0.65 (2024) |
| Çankırı | 1077.0 | 2015-2025 | buğday: 457 | 0.6 (2024) |
| Çorum | 1120.0 | 2015-2025 | buğday: 443 | 0.68 (2024) |
| Denizli | 1239.0 | 2015-2025 | buğday: 446 | 0.5909 (2024) |
| Diyarbakır | 1395.0 | 2015-2025 | buğday: 391 | 0.61 (2024) |
| Edirne | 1201.0 | 2015-2025 | buğday: 478 | 0.69 (2024) |
| Elazığ | 1277.0 | 2015-2025 | buğday: 574 | 0.24 (2024) |
| Erzincan | 1068.0 | 2015-2025 | buğday: 741 | 0.532 (2024) |
| Erzurum | 1000.0 | 2015-2025 | buğday: 447 | 0.53 (2024) |
| Eskişehir | 1170.0 | 2015-2025 | buğday: 516 | 0.72 (2024) |
| Gaziantep | 1599.0 | 2015-2025 | buğday: 357 | 0.83 (2024) |
| Giresun | 995.0 | 2015-2025 | buğday: 424 | 0.08 (2024) |
| Gümüşhane | 979.0 | 2015-2025 | buğday: 613 | 0.15 (2024) |
| Hakkari | 1029.0 | 2015-2025 | buğday: 651 | — (—) |
| Hatay | 1462.0 | 2015-2025 | buğday: 420 | 0.71 (2024) |
| Isparta | 1116.0 | 2015-2025 | buğday: 539 | 0.3625 (2024) |
| Mersin | 1316.0 | 2015-2025 | buğday: 512 | 0.76 (2024) |
| İstanbul | 1115.0 | 2015-2025 | — | — (—) |
| İzmir | 1358.0 | 2015-2025 | buğday: 407 | 0.76 (2024) |
| Kars | 957.0 | 2015-2025 | buğday: 596 | 0.63 (2024) |
| Kastamonu | 946.0 | 2015-2025 | buğday: 419 | 0.45 (2024) |
| Kayseri | 1139.0 | 2015-2025 | buğday: 479 | 0.81 (2024) |
| Kırklareli | 1124.0 | 2015-2025 | buğday: 468 | 0.29 (2024) |
| Kırşehir | 1209.0 | 2015-2025 | buğday: 517 | 0.47 (2024) |
| Kocaeli | 996.0 | 2015-2025 | — | 0.42 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518 | 0.56 (2024) |
| Kütahya | 1128.0 | 2015-2025 | buğday: 483 | 0.33 (2024) |
| Malatya | 1290.0 | 2015-2025 | buğday: 569 | 0.72 (2024) |
| Manisa | 1289.0 | 2015-2025 | buğday: 493 | 0.87 (2024) |
| Kahramanmaraş | 1245.0 | 2015-2025 | buğday: 386 | 0.86 (2024) |
| Mardin | 1563.0 | 2015-2025 | buğday: 494 | 0.27 (2024) |
| Muğla | 1273.0 | 2015-2025 | buğday: 411 | 0.4824 (2024) |
| Muş | 1089.0 | 2015-2025 | buğday: 702 | 0.37 (2024) |
| Nevşehir | 1232.0 | 2015-2025 | buğday: 517 | 0.38 (2024) |
| Niğde | 1188.0 | 2015-2025 | buğday: 570 | 0.54 (2024) |
| Ordu | 824.0 | 2015-2025 | — | — (—) |
| Rize | 772.0 | 2015-2025 | — | — (—) |
| Sakarya | 963.0 | 2015-2025 | — | 0.53 (2024) |
| Samsun | 998.0 | 2015-2025 | buğday: 383 | 0.66 (2024) |
| Siirt | 1245.0 | 2015-2025 | buğday: 590 | — (—) |
| Sinop | 974.0 | 2015-2025 | buğday: 386 | 0.38 (2024) |
| Sivas | 1097.0 | 2015-2025 | buğday: 457 | 0.5 (2024) |
| Tekirdağ | 1162.0 | 2015-2025 | buğday: 429 | 0.28 (2024) |
| Tokat | 1017.0 | 2015-2025 | buğday: 525 | 0.62 (2024) |
| Trabzon | 741.0 | 2015-2025 | — | — (—) |
| Tunceli | 1175.0 | 2015-2025 | buğday: 695 | 0.56 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | buğday: 363 | 1.0091 (2024) |
| Uşak | 1296.0 | 2015-2025 | buğday: 501 | 0.29 (2024) |
| Van | 1074.0 | 2015-2025 | buğday: 818 | 0.23 (2024) |
| Yozgat | 1202.0 | 2015-2025 | buğday: 456 | 0.29 (2024) |
| Zonguldak | 938.0 | 2015-2025 | buğday: 509 | — (—) |
| Aksaray | 1307.0 | 2015-2025 | buğday: 579 | 0.69 (2024) |
| Bayburt | 974.0 | 2015-2025 | buğday: 605 | 0.28 (2024) |
| Karaman | 1303.0 | 2015-2025 | buğday: 571 | 0.44 (2024) |
| Kırıkkale | 1216.0 | 2015-2025 | — | 0.48 (2024) |
| Batman | 1301.0 | 2015-2025 | buğday: 365 | 0.8 (2024) |
| Şırnak | 1427.0 | 2015-2025 | buğday: 429 | 0.49 (2024) |
| Bartın | 934.0 | 2015-2025 | buğday: 429 | — (—) |
| Ardahan | 825.0 | 2015-2025 | buğday: 569 | — (—) |
| Iğdır | 1192.0 | 2015-2025 | buğday: 524 | 0.72 (2024) |
| Yalova | 1042.0 | 2015-2025 | buğday: 443 | 0.37 (2024) |
| Karabük | 895.0 | 2015-2025 | buğday: 488 | 0.12 (2024) |
| Kilis | 1603.0 | 2015-2025 | buğday: 466 | 0.28 (2024) |
| Osmaniye | 1295.0 | 2015-2025 | buğday: 422 | 0.66 (2024) |
| Düzce | 874.0 | 2015-2025 | buğday: 435 | 0.13 (2024) |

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
- Adıyaman: clay_0-5cm_mean 40.0366 %; phh2o_0-5cm_mean 7.2107 pH; sand_0-5cm_mean 20.6314 %; soc_0-5cm_mean 38.0475 g/kg; ocd_0-5cm_250m 36.6646 kg/m3; ocs_0-30cm_250m 47.5535 t/ha; cfvo_0-5cm_250m 18.9515 vol%; wv0033_0-5cm_250m 30.0013 vol%; wv1500_0-5cm_250m 23.7207 vol%
- Afyonkarahisar: clay_0-5cm_mean 28.4444 %; phh2o_0-5cm_mean 7.1209 pH; sand_0-5cm_mean 34.4334 %; soc_0-5cm_mean 38.5508 g/kg; ocd_0-5cm_250m 37.7493 kg/m3; ocs_0-30cm_250m 45.3292 t/ha; cfvo_0-5cm_250m 14.6558 vol%; wv0033_0-5cm_250m 30.7615 vol%; wv1500_0-5cm_250m 17.7938 vol%
- Aksaray: clay_0-5cm_mean 33.4064 %; phh2o_0-5cm_mean 7.6002 pH; sand_0-5cm_mean 24.5246 %; soc_0-5cm_mean 28.0525 g/kg; ocd_0-5cm_250m 28.5286 kg/m3; ocs_0-30cm_250m 38.3295 t/ha; cfvo_0-5cm_250m 11.5099 vol%; wv0033_0-5cm_250m 30.1786 vol%; wv1500_0-5cm_250m 19.2001 vol%
- Amasya: clay_0-5cm_mean 29.9494 %; phh2o_0-5cm_mean 7.0060 pH; sand_0-5cm_mean 28.5169 %; soc_0-5cm_mean 50.6948 g/kg; ocd_0-5cm_250m 40.7424 kg/m3; ocs_0-30cm_250m 49.4385 t/ha; cfvo_0-5cm_250m 14.6741 vol%; wv0033_0-5cm_250m 31.8703 vol%; wv1500_0-5cm_250m 16.6635 vol%
- Ankara: clay_0-5cm_mean 30.2678 %; phh2o_0-5cm_mean 7.2685 pH; sand_0-5cm_mean 32.0251 %; soc_0-5cm_mean 36.2230 g/kg; ocd_0-5cm_250m 34.2125 kg/m3; ocs_0-30cm_250m 44.5173 t/ha; cfvo_0-5cm_250m 14.6278 vol%; wv0033_0-5cm_250m 30.6099 vol%; wv1500_0-5cm_250m 18.1568 vol%
- Antalya: clay_0-5cm_mean 23.1445 %; phh2o_0-5cm_mean 6.9140 pH; sand_0-5cm_mean 38.8401 %; soc_0-5cm_mean 47.4318 g/kg; ocd_0-5cm_250m 40.5699 kg/m3; ocs_0-30cm_250m 49.7693 t/ha; cfvo_0-5cm_250m 20.981 vol%; wv0033_0-5cm_250m 30.6359 vol%; wv1500_0-5cm_250m 19.2303 vol%
- Ardahan: clay_0-5cm_mean 27.6100 %; phh2o_0-5cm_mean 6.5660 pH; sand_0-5cm_mean 32.9417 %; soc_0-5cm_mean 68.1647 g/kg; ocd_0-5cm_250m 48.2667 kg/m3; ocs_0-30cm_250m 63.3429 t/ha; cfvo_0-5cm_250m 14.2154 vol%; wv0033_0-5cm_250m 31.6682 vol%; wv1500_0-5cm_250m 16.9548 vol%
- Artvin: clay_0-5cm_mean 24.8837 %; phh2o_0-5cm_mean 6.2044 pH; sand_0-5cm_mean 35.0718 %; soc_0-5cm_mean 83.6191 g/kg; ocd_0-5cm_250m 51.4999 kg/m3; ocs_0-30cm_250m 65.4656 t/ha; cfvo_0-5cm_250m 16.2236 vol%; wv0033_0-5cm_250m 32.2125 vol%; wv1500_0-5cm_250m 17.118 vol%
- Aydın: clay_0-5cm_mean 27.8473 %; phh2o_0-5cm_mean 6.6846 pH; sand_0-5cm_mean 31.8770 %; soc_0-5cm_mean 41.7301 g/kg; ocd_0-5cm_250m 41.8327 kg/m3; ocs_0-30cm_250m 47.2918 t/ha; cfvo_0-5cm_250m 17.992 vol%; wv0033_0-5cm_250m 30.4291 vol%; wv1500_0-5cm_250m 19.4606 vol%
- Ağrı: clay_0-5cm_mean 26.7705 %; phh2o_0-5cm_mean 7.0177 pH; sand_0-5cm_mean 33.9559 %; soc_0-5cm_mean 49.5243 g/kg; ocd_0-5cm_250m 39.6905 kg/m3; ocs_0-30cm_250m 58.727 t/ha; cfvo_0-5cm_250m 17.0321 vol%; wv0033_0-5cm_250m 30.3572 vol%; wv1500_0-5cm_250m 17.1035 vol%
- Balıkesir: clay_0-5cm_mean 26.5898 %; phh2o_0-5cm_mean 6.5093 pH; sand_0-5cm_mean 38.5810 %; soc_0-5cm_mean 52.1706 g/kg; ocd_0-5cm_250m 43.996 kg/m3; ocs_0-30cm_250m 52.5668 t/ha; cfvo_0-5cm_250m 16.1892 vol%; wv0033_0-5cm_250m 30.6138 vol%; wv1500_0-5cm_250m 19.4331 vol%
- Bartın: clay_0-5cm_mean 30.0222 %; phh2o_0-5cm_mean 6.5858 pH; sand_0-5cm_mean 30.6291 %; soc_0-5cm_mean 75.1397 g/kg; ocd_0-5cm_250m 48.0065 kg/m3; ocs_0-30cm_250m 64.4249 t/ha; cfvo_0-5cm_250m 12.3479 vol%; wv0033_0-5cm_250m 34.4412 vol%; wv1500_0-5cm_250m 18.4685 vol%
- Batman: clay_0-5cm_mean 34.7807 %; phh2o_0-5cm_mean 7.1387 pH; sand_0-5cm_mean 23.6390 %; soc_0-5cm_mean 38.1920 g/kg; ocd_0-5cm_250m 37.3931 kg/m3; ocs_0-30cm_250m 50.038 t/ha; cfvo_0-5cm_250m 19.214 vol%; wv0033_0-5cm_250m 30.0634 vol%; wv1500_0-5cm_250m 22.0813 vol%
- Bayburt: clay_0-5cm_mean 29.2077 %; phh2o_0-5cm_mean 6.9840 pH; sand_0-5cm_mean 32.0741 %; soc_0-5cm_mean 51.8302 g/kg; ocd_0-5cm_250m 40.8134 kg/m3; ocs_0-30cm_250m 56.239 t/ha; cfvo_0-5cm_250m 17.1321 vol%; wv0033_0-5cm_250m 30.6031 vol%; wv1500_0-5cm_250m 17.3129 vol%
- Bilecik: clay_0-5cm_mean 28.3337 %; phh2o_0-5cm_mean 6.7983 pH; sand_0-5cm_mean 35.3114 %; soc_0-5cm_mean 52.7776 g/kg; ocd_0-5cm_250m 41.3291 kg/m3; ocs_0-30cm_250m 46.2534 t/ha; cfvo_0-5cm_250m 15.6434 vol%; wv0033_0-5cm_250m 30.9474 vol%; wv1500_0-5cm_250m 15.7454 vol%
- Bingöl: clay_0-5cm_mean 26.6334 %; phh2o_0-5cm_mean 6.7589 pH; sand_0-5cm_mean 34.5465 %; soc_0-5cm_mean 62.0422 g/kg; ocd_0-5cm_250m 44.2331 kg/m3; ocs_0-30cm_250m 71.1671 t/ha; cfvo_0-5cm_250m 22.0369 vol%; wv0033_0-5cm_250m 28.3411 vol%; wv1500_0-5cm_250m 18.4338 vol%
- Bitlis: clay_0-5cm_mean 24.0747 %; phh2o_0-5cm_mean 6.8122 pH; sand_0-5cm_mean 36.0097 %; soc_0-5cm_mean 64.9920 g/kg; ocd_0-5cm_250m 44.4482 kg/m3; ocs_0-30cm_250m 70.206 t/ha; cfvo_0-5cm_250m 22.5707 vol%; wv0033_0-5cm_250m 28.8165 vol%; wv1500_0-5cm_250m 18.4332 vol%
- Bolu: clay_0-5cm_mean 24.8773 %; phh2o_0-5cm_mean 6.4960 pH; sand_0-5cm_mean 35.1746 %; soc_0-5cm_mean 69.0549 g/kg; ocd_0-5cm_250m 44.7224 kg/m3; ocs_0-30cm_250m 53.0521 t/ha; cfvo_0-5cm_250m 14.9966 vol%; wv0033_0-5cm_250m 30.9907 vol%; wv1500_0-5cm_250m 15.6033 vol%
- Burdur: clay_0-5cm_mean 24.0423 %; phh2o_0-5cm_mean 6.9515 pH; sand_0-5cm_mean 38.9905 %; soc_0-5cm_mean 37.5409 g/kg; ocd_0-5cm_250m 39.5215 kg/m3; ocs_0-30cm_250m 45.8844 t/ha; cfvo_0-5cm_250m 17.6829 vol%; wv0033_0-5cm_250m 30.0765 vol%; wv1500_0-5cm_250m 20.6836 vol%
- Bursa: clay_0-5cm_mean 26.4728 %; phh2o_0-5cm_mean 6.6052 pH; sand_0-5cm_mean 37.0629 %; soc_0-5cm_mean 58.7476 g/kg; ocd_0-5cm_250m 43.18 kg/m3; ocs_0-30cm_250m 50.2467 t/ha; cfvo_0-5cm_250m 15.9228 vol%; wv0033_0-5cm_250m 30.3721 vol%; wv1500_0-5cm_250m 17.3162 vol%
- Denizli: clay_0-5cm_mean 25.4773 %; phh2o_0-5cm_mean 6.8071 pH; sand_0-5cm_mean 37.1602 %; soc_0-5cm_mean 38.6535 g/kg; ocd_0-5cm_250m 40.4322 kg/m3; ocs_0-30cm_250m 45.3219 t/ha; cfvo_0-5cm_250m 17.5599 vol%; wv0033_0-5cm_250m 30.3549 vol%; wv1500_0-5cm_250m 20.9176 vol%
- Diyarbakır: clay_0-5cm_mean 37.2011 %; phh2o_0-5cm_mean 7.2300 pH; sand_0-5cm_mean 20.5770 %; soc_0-5cm_mean 35.3939 g/kg; ocd_0-5cm_250m 36.291 kg/m3; ocs_0-30cm_250m 47.8597 t/ha; cfvo_0-5cm_250m 15.9535 vol%; wv0033_0-5cm_250m 30.0822 vol%; wv1500_0-5cm_250m 22.7504 vol%
- Düzce: clay_0-5cm_mean 28.2871 %; phh2o_0-5cm_mean 6.3494 pH; sand_0-5cm_mean 30.8719 %; soc_0-5cm_mean 77.0708 g/kg; ocd_0-5cm_250m 45.7398 kg/m3; ocs_0-30cm_250m 58.0171 t/ha; cfvo_0-5cm_250m 14.4872 vol%; wv0033_0-5cm_250m 32.1813 vol%; wv1500_0-5cm_250m 16.2821 vol%
- Edirne: clay_0-5cm_mean 31.1497 %; phh2o_0-5cm_mean 6.8932 pH; sand_0-5cm_mean 31.2923 %; soc_0-5cm_mean 42.6228 g/kg; ocd_0-5cm_250m 39.9057 kg/m3; ocs_0-30cm_250m 41.128 t/ha; cfvo_0-5cm_250m 11.7868 vol%; wv0033_0-5cm_250m 33.0271 vol%; wv1500_0-5cm_250m 16.5162 vol%
- Elazığ: clay_0-5cm_mean 31.6846 %; phh2o_0-5cm_mean 7.1378 pH; sand_0-5cm_mean 27.5464 %; soc_0-5cm_mean 40.3997 g/kg; ocd_0-5cm_250m 38.4477 kg/m3; ocs_0-30cm_250m 55.817 t/ha; cfvo_0-5cm_250m 18.7934 vol%; wv0033_0-5cm_250m 29.4495 vol%; wv1500_0-5cm_250m 20.0495 vol%
- Erzincan: clay_0-5cm_mean 30.1695 %; phh2o_0-5cm_mean 7.0359 pH; sand_0-5cm_mean 32.6105 %; soc_0-5cm_mean 52.8989 g/kg; ocd_0-5cm_250m 40.4198 kg/m3; ocs_0-30cm_250m 57.5265 t/ha; cfvo_0-5cm_250m 22.1428 vol%; wv0033_0-5cm_250m 29.2937 vol%; wv1500_0-5cm_250m 18.7179 vol%
- Erzurum: clay_0-5cm_mean 27.9807 %; phh2o_0-5cm_mean 6.8834 pH; sand_0-5cm_mean 34.0050 %; soc_0-5cm_mean 57.8647 g/kg; ocd_0-5cm_250m 42.9051 kg/m3; ocs_0-30cm_250m 61.0659 t/ha; cfvo_0-5cm_250m 18.5129 vol%; wv0033_0-5cm_250m 29.964 vol%; wv1500_0-5cm_250m 17.1419 vol%
- Eskişehir: clay_0-5cm_mean 31.3758 %; phh2o_0-5cm_mean 7.2673 pH; sand_0-5cm_mean 32.2302 %; soc_0-5cm_mean 37.3088 g/kg; ocd_0-5cm_250m 34.4554 kg/m3; ocs_0-30cm_250m 43.8688 t/ha; cfvo_0-5cm_250m 13.4877 vol%; wv0033_0-5cm_250m 30.4373 vol%; wv1500_0-5cm_250m 18.01 vol%
- Gaziantep: clay_0-5cm_mean 43.3382 %; phh2o_0-5cm_mean 7.1362 pH; sand_0-5cm_mean 19.0036 %; soc_0-5cm_mean 29.2953 g/kg; ocd_0-5cm_250m 32.6302 kg/m3; ocs_0-30cm_250m 41.262 t/ha; cfvo_0-5cm_250m 16.2214 vol%; wv0033_0-5cm_250m 29.7424 vol%; wv1500_0-5cm_250m 23.1741 vol%
- Giresun: clay_0-5cm_mean 29.5718 %; phh2o_0-5cm_mean 6.4459 pH; sand_0-5cm_mean 32.2338 %; soc_0-5cm_mean 70.6860 g/kg; ocd_0-5cm_250m 48.0946 kg/m3; ocs_0-30cm_250m 62.2045 t/ha; cfvo_0-5cm_250m 16.7816 vol%; wv0033_0-5cm_250m 31.5515 vol%; wv1500_0-5cm_250m 17.4609 vol%
- Gümüşhane: clay_0-5cm_mean 30.0990 %; phh2o_0-5cm_mean 6.8303 pH; sand_0-5cm_mean 32.1849 %; soc_0-5cm_mean 60.3451 g/kg; ocd_0-5cm_250m 44.0917 kg/m3; ocs_0-30cm_250m 57.1049 t/ha; cfvo_0-5cm_250m 17.2118 vol%; wv0033_0-5cm_250m 30.6725 vol%; wv1500_0-5cm_250m 17.2413 vol%
- Hakkari: clay_0-5cm_mean 27.1569 %; phh2o_0-5cm_mean 7.0969 pH; sand_0-5cm_mean 31.2126 %; soc_0-5cm_mean 62.4757 g/kg
- Hatay: clay_0-5cm_mean 28.3547 %; phh2o_0-5cm_mean 6.5127 pH; sand_0-5cm_mean 34.0367 %; soc_0-5cm_mean 51.3986 g/kg; ocd_0-5cm_250m 39.6746 kg/m3; ocs_0-30cm_250m 49.8199 t/ha; cfvo_0-5cm_250m 17.2602 vol%; wv0033_0-5cm_250m 31.8485 vol%; wv1500_0-5cm_250m 18.6194 vol%
- Isparta: clay_0-5cm_mean 23.1216 %; phh2o_0-5cm_mean 6.9360 pH; sand_0-5cm_mean 38.5847 %; soc_0-5cm_mean 42.3883 g/kg; ocd_0-5cm_250m 41.0523 kg/m3; ocs_0-30cm_250m 48.3429 t/ha; cfvo_0-5cm_250m 18.7628 vol%; wv0033_0-5cm_250m 29.9752 vol%; wv1500_0-5cm_250m 19.7562 vol%
- Iğdır: clay_0-5cm_mean 26.5226 %; phh2o_0-5cm_mean 7.3076 pH; sand_0-5cm_mean 32.9082 %; soc_0-5cm_mean 33.9427 g/kg; ocd_0-5cm_250m 32.1142 kg/m3; ocs_0-30cm_250m 44.939 t/ha; cfvo_0-5cm_250m 14.4578 vol%; wv0033_0-5cm_250m 30.2857 vol%; wv1500_0-5cm_250m 15.9908 vol%
- Kahramanmaraş: clay_0-5cm_mean 31.8168 %; phh2o_0-5cm_mean 7.1602 pH; sand_0-5cm_mean 29.8493 %; soc_0-5cm_mean 41.5337 g/kg; ocd_0-5cm_250m 36.8093 kg/m3; ocs_0-30cm_250m 49.1677 t/ha; cfvo_0-5cm_250m 19.2338 vol%; wv0033_0-5cm_250m 30.1788 vol%; wv1500_0-5cm_250m 20.5411 vol%
- Karabük: clay_0-5cm_mean 25.2452 %; phh2o_0-5cm_mean 6.4054 pH; sand_0-5cm_mean 33.4714 %; soc_0-5cm_mean 72.5340 g/kg; ocd_0-5cm_250m 46.1274 kg/m3; ocs_0-30cm_250m 57.5068 t/ha; cfvo_0-5cm_250m 14.4695 vol%; wv0033_0-5cm_250m 31.484 vol%; wv1500_0-5cm_250m 16.0814 vol%
- Karaman: clay_0-5cm_mean 29.1934 %; phh2o_0-5cm_mean 7.2758 pH; sand_0-5cm_mean 31.5384 %; soc_0-5cm_mean 32.4121 g/kg; ocd_0-5cm_250m 33.5184 kg/m3; ocs_0-30cm_250m 41.5297 t/ha; cfvo_0-5cm_250m 17.8046 vol%; wv0033_0-5cm_250m 29.7631 vol%; wv1500_0-5cm_250m 19.1229 vol%
- Kars: clay_0-5cm_mean 28.5477 %; phh2o_0-5cm_mean 6.8479 pH; sand_0-5cm_mean 33.1632 %; soc_0-5cm_mean 51.0919 g/kg; ocd_0-5cm_250m 41.3521 kg/m3; ocs_0-30cm_250m 58.7853 t/ha; cfvo_0-5cm_250m 13.4601 vol%; wv0033_0-5cm_250m 30.8928 vol%; wv1500_0-5cm_250m 17.339 vol%
- Kastamonu: clay_0-5cm_mean 26.7987 %; phh2o_0-5cm_mean 6.4720 pH; sand_0-5cm_mean 32.3607 %; soc_0-5cm_mean 69.7161 g/kg; ocd_0-5cm_250m 46.2407 kg/m3; ocs_0-30cm_250m 59.1999 t/ha; cfvo_0-5cm_250m 12.9329 vol%; wv0033_0-5cm_250m 31.8632 vol%; wv1500_0-5cm_250m 16.3884 vol%
- Kayseri: clay_0-5cm_mean 32.8942 %; phh2o_0-5cm_mean 7.4809 pH; sand_0-5cm_mean 30.9021 %; soc_0-5cm_mean 35.6340 g/kg; ocd_0-5cm_250m 33.5427 kg/m3; ocs_0-30cm_250m 47.4367 t/ha; cfvo_0-5cm_250m 18.425 vol%; wv0033_0-5cm_250m 30.5949 vol%; wv1500_0-5cm_250m 20.1127 vol%
- Kilis: clay_0-5cm_mean 44.3759 %; phh2o_0-5cm_mean 7.2003 pH; sand_0-5cm_mean 18.5199 %; soc_0-5cm_mean 29.0704 g/kg; ocd_0-5cm_250m 32.0542 kg/m3; ocs_0-30cm_250m 40.234 t/ha; cfvo_0-5cm_250m 17.026 vol%; wv0033_0-5cm_250m 29.585 vol%; wv1500_0-5cm_250m 22.844 vol%
- Kocaeli: clay_0-5cm_mean 31.1063 %; phh2o_0-5cm_mean 6.8007 pH; sand_0-5cm_mean 29.5130 %; soc_0-5cm_mean 61.9083 g/kg; ocd_0-5cm_250m 45.771 kg/m3; ocs_0-30cm_250m 55.0266 t/ha; cfvo_0-5cm_250m 11.0083 vol%; wv0033_0-5cm_250m 33.9716 vol%; wv1500_0-5cm_250m 17.8586 vol%
- Konya: clay_0-5cm_mean 30.3750 %; phh2o_0-5cm_mean 7.3679 pH; sand_0-5cm_mean 28.9746 %; soc_0-5cm_mean 31.5282 g/kg; ocd_0-5cm_250m 33.0637 kg/m3; ocs_0-30cm_250m 42.7469 t/ha; cfvo_0-5cm_250m 13.5161 vol%; wv0033_0-5cm_250m 30.4316 vol%; wv1500_0-5cm_250m 19.3488 vol%
- Kütahya: clay_0-5cm_mean 25.0763 %; phh2o_0-5cm_mean 6.6138 pH; sand_0-5cm_mean 38.8336 %; soc_0-5cm_mean 48.6162 g/kg; ocd_0-5cm_250m 42.1182 kg/m3; ocs_0-30cm_250m 50.0946 t/ha; cfvo_0-5cm_250m 16.3518 vol%; wv0033_0-5cm_250m 30.3193 vol%; wv1500_0-5cm_250m 16.941 vol%
- Kırklareli: clay_0-5cm_mean 29.0286 %; phh2o_0-5cm_mean 6.6244 pH; sand_0-5cm_mean 33.5850 %; soc_0-5cm_mean 49.8421 g/kg; ocd_0-5cm_250m 42.671 kg/m3; ocs_0-30cm_250m 46.9989 t/ha; cfvo_0-5cm_250m 11.6202 vol%; wv0033_0-5cm_250m 32.8019 vol%; wv1500_0-5cm_250m 16.0159 vol%
- Kırıkkale: clay_0-5cm_mean 32.6981 %; phh2o_0-5cm_mean 7.5025 pH; sand_0-5cm_mean 30.1497 %; soc_0-5cm_mean 31.1468 g/kg; ocd_0-5cm_250m 32.2421 kg/m3; ocs_0-30cm_250m 42.3604 t/ha; cfvo_0-5cm_250m 14.8084 vol%; wv0033_0-5cm_250m 30.6196 vol%; wv1500_0-5cm_250m 19.2656 vol%
- Kırşehir: clay_0-5cm_mean 32.3497 %; phh2o_0-5cm_mean 7.5780 pH; sand_0-5cm_mean 30.2391 %; soc_0-5cm_mean 31.1159 g/kg; ocd_0-5cm_250m 32.2919 kg/m3; ocs_0-30cm_250m 43.7312 t/ha; cfvo_0-5cm_250m 13.5155 vol%; wv0033_0-5cm_250m 30.9001 vol%; wv1500_0-5cm_250m 19.161 vol%
- Malatya: clay_0-5cm_mean 32.9848 %; phh2o_0-5cm_mean 7.3640 pH; sand_0-5cm_mean 28.0741 %; soc_0-5cm_mean 38.6427 g/kg; ocd_0-5cm_250m 35.5964 kg/m3; ocs_0-30cm_250m 48.9525 t/ha; cfvo_0-5cm_250m 20.1712 vol%; wv0033_0-5cm_250m 30.4767 vol%; wv1500_0-5cm_250m 20.7539 vol%
- Manisa: clay_0-5cm_mean 28.8681 %; phh2o_0-5cm_mean 6.6404 pH; sand_0-5cm_mean 32.8868 %; soc_0-5cm_mean 39.2107 g/kg; ocd_0-5cm_250m 41.3311 kg/m3; ocs_0-30cm_250m 46.3634 t/ha; cfvo_0-5cm_250m 16.3348 vol%; wv0033_0-5cm_250m 31.0036 vol%; wv1500_0-5cm_250m 20.309 vol%
- Mardin: clay_0-5cm_mean 37.5677 %; phh2o_0-5cm_mean 7.2652 pH; sand_0-5cm_mean 19.7683 %; soc_0-5cm_mean 28.4796 g/kg; ocd_0-5cm_250m 33.1107 kg/m3; ocs_0-30cm_250m 43.9169 t/ha; cfvo_0-5cm_250m 16.0744 vol%; wv0033_0-5cm_250m 29.3775 vol%; wv1500_0-5cm_250m 22.2885 vol%
- Mersin: clay_0-5cm_mean 25.9723 %; phh2o_0-5cm_mean 7.0898 pH; sand_0-5cm_mean 36.2646 %; soc_0-5cm_mean 44.9070 g/kg; ocd_0-5cm_250m 38.9118 kg/m3; ocs_0-30cm_250m 45.9255 t/ha; cfvo_0-5cm_250m 20.0835 vol%; wv0033_0-5cm_250m 29.7991 vol%; wv1500_0-5cm_250m 19.4424 vol%
- Muğla: clay_0-5cm_mean 23.5725 %; phh2o_0-5cm_mean 6.6546 pH; sand_0-5cm_mean 38.0465 %; soc_0-5cm_mean 50.1950 g/kg; ocd_0-5cm_250m 40.9671 kg/m3; ocs_0-30cm_250m 51.7706 t/ha; cfvo_0-5cm_250m 20.9917 vol%; wv0033_0-5cm_250m 31.4982 vol%; wv1500_0-5cm_250m 18.5932 vol%
- Muş: clay_0-5cm_mean 29.5603 %; phh2o_0-5cm_mean 6.9945 pH; sand_0-5cm_mean 32.0791 %; soc_0-5cm_mean 55.0415 g/kg; ocd_0-5cm_250m 42.1096 kg/m3; ocs_0-30cm_250m 68.7358 t/ha; cfvo_0-5cm_250m 19.3151 vol%; wv0033_0-5cm_250m 29.5128 vol%; wv1500_0-5cm_250m 19.4371 vol%
- Nevşehir: clay_0-5cm_mean 31.4058 %; phh2o_0-5cm_mean 7.6648 pH; sand_0-5cm_mean 29.4517 %; soc_0-5cm_mean 25.3654 g/kg; ocd_0-5cm_250m 28.9263 kg/m3; ocs_0-30cm_250m 40.0662 t/ha; cfvo_0-5cm_250m 13.637 vol%; wv0033_0-5cm_250m 30.6648 vol%; wv1500_0-5cm_250m 19.0904 vol%
- Niğde: clay_0-5cm_mean 29.6504 %; phh2o_0-5cm_mean 7.4879 pH; sand_0-5cm_mean 32.6327 %; soc_0-5cm_mean 31.7889 g/kg; ocd_0-5cm_250m 31.4731 kg/m3; ocs_0-30cm_250m 43.2055 t/ha; cfvo_0-5cm_250m 19.2422 vol%; wv0033_0-5cm_250m 30.0456 vol%; wv1500_0-5cm_250m 18.6087 vol%
- Ordu: clay_0-5cm_mean 31.4273 %; phh2o_0-5cm_mean 6.4590 pH; sand_0-5cm_mean 29.7545 %; soc_0-5cm_mean 71.8820 g/kg; ocd_0-5cm_250m 50.5952 kg/m3; ocs_0-30cm_250m 65.6823 t/ha; cfvo_0-5cm_250m 15.3094 vol%; wv0033_0-5cm_250m 31.6418 vol%; wv1500_0-5cm_250m 18.4677 vol%
- Osmaniye: clay_0-5cm_mean 28.8719 %; phh2o_0-5cm_mean 6.6125 pH; sand_0-5cm_mean 33.0480 %; soc_0-5cm_mean 47.5418 g/kg; ocd_0-5cm_250m 39.6386 kg/m3; ocs_0-30cm_250m 49.4004 t/ha; cfvo_0-5cm_250m 16.0095 vol%; wv0033_0-5cm_250m 31.199 vol%; wv1500_0-5cm_250m 19.0065 vol%
- Rize: clay_0-5cm_mean 26.3762 %; phh2o_0-5cm_mean 5.8277 pH; sand_0-5cm_mean 34.5687 %; soc_0-5cm_mean 101.0475 g/kg; ocd_0-5cm_250m 55.1308 kg/m3; ocs_0-30cm_250m 73.0088 t/ha; cfvo_0-5cm_250m 15.8534 vol%; wv0033_0-5cm_250m 32.9433 vol%; wv1500_0-5cm_250m 17.2816 vol%
- Sakarya: clay_0-5cm_mean 28.5860 %; phh2o_0-5cm_mean 6.6459 pH; sand_0-5cm_mean 30.7595 %; soc_0-5cm_mean 66.4029 g/kg; ocd_0-5cm_250m 45.2046 kg/m3; ocs_0-30cm_250m 54.0458 t/ha; cfvo_0-5cm_250m 13.3513 vol%; wv0033_0-5cm_250m 32.8116 vol%; wv1500_0-5cm_250m 17.0199 vol%
- Samsun: clay_0-5cm_mean 32.5975 %; phh2o_0-5cm_mean 6.7896 pH; sand_0-5cm_mean 27.9404 %; soc_0-5cm_mean 60.3251 g/kg; ocd_0-5cm_250m 47.2748 kg/m3; ocs_0-30cm_250m 56.3171 t/ha; cfvo_0-5cm_250m 12.3541 vol%; wv0033_0-5cm_250m 33.1571 vol%; wv1500_0-5cm_250m 17.8946 vol%
- Siirt: clay_0-5cm_mean 33.3049 %; phh2o_0-5cm_mean 7.0311 pH; sand_0-5cm_mean 25.0320 %; soc_0-5cm_mean 44.9590 g/kg; ocd_0-5cm_250m 39.6973 kg/m3; ocs_0-30cm_250m 55.1899 t/ha; cfvo_0-5cm_250m 21.9007 vol%; wv0033_0-5cm_250m 29.6856 vol%; wv1500_0-5cm_250m 21.3292 vol%
- Sinop: clay_0-5cm_mean 29.1373 %; phh2o_0-5cm_mean 6.7005 pH; sand_0-5cm_mean 31.4182 %; soc_0-5cm_mean 65.9372 g/kg; ocd_0-5cm_250m 47.8221 kg/m3; ocs_0-30cm_250m 57.6441 t/ha; cfvo_0-5cm_250m 12.2804 vol%; wv0033_0-5cm_250m 33.1958 vol%; wv1500_0-5cm_250m 17.6169 vol%
- Sivas: clay_0-5cm_mean 34.5953 %; phh2o_0-5cm_mean 7.3498 pH; sand_0-5cm_mean 28.6202 %; soc_0-5cm_mean 42.0229 g/kg; ocd_0-5cm_250m 37.1533 kg/m3; ocs_0-30cm_250m 52.9501 t/ha; cfvo_0-5cm_250m 19.6272 vol%; wv0033_0-5cm_250m 30.5504 vol%; wv1500_0-5cm_250m 20.2785 vol%
- Tekirdağ: clay_0-5cm_mean 30.4048 %; phh2o_0-5cm_mean 6.8157 pH; sand_0-5cm_mean 30.9585 %; soc_0-5cm_mean 45.2177 g/kg; ocd_0-5cm_250m 40.2457 kg/m3; ocs_0-30cm_250m 46.6673 t/ha; cfvo_0-5cm_250m 13.2449 vol%; wv0033_0-5cm_250m 32.0366 vol%; wv1500_0-5cm_250m 16.565 vol%
- Tokat: clay_0-5cm_mean 29.7394 %; phh2o_0-5cm_mean 6.9610 pH; sand_0-5cm_mean 30.5207 %; soc_0-5cm_mean 53.9325 g/kg; ocd_0-5cm_250m 41.1525 kg/m3; ocs_0-30cm_250m 51.8652 t/ha; cfvo_0-5cm_250m 15.7442 vol%; wv0033_0-5cm_250m 31.3503 vol%; wv1500_0-5cm_250m 16.6788 vol%
- Trabzon: clay_0-5cm_mean 26.5734 %; phh2o_0-5cm_mean 6.1342 pH; sand_0-5cm_mean 34.8263 %; soc_0-5cm_mean 83.1598 g/kg; ocd_0-5cm_250m 52.3448 kg/m3; ocs_0-30cm_250m 66.4974 t/ha; cfvo_0-5cm_250m 15.8522 vol%; wv0033_0-5cm_250m 32.8698 vol%; wv1500_0-5cm_250m 16.9588 vol%
- Tunceli: clay_0-5cm_mean 28.3645 %; phh2o_0-5cm_mean 6.7977 pH; sand_0-5cm_mean 34.4030 %; soc_0-5cm_mean 66.8537 g/kg; ocd_0-5cm_250m 44.0051 kg/m3; ocs_0-30cm_250m 66.6371 t/ha; cfvo_0-5cm_250m 21.8626 vol%; wv0033_0-5cm_250m 28.4544 vol%; wv1500_0-5cm_250m 18.9134 vol%
- Uşak: clay_0-5cm_mean 26.3980 %; phh2o_0-5cm_mean 6.8239 pH; sand_0-5cm_mean 37.2934 %; soc_0-5cm_mean 38.2404 g/kg; ocd_0-5cm_250m 40.4191 kg/m3; ocs_0-30cm_250m 44.3336 t/ha; cfvo_0-5cm_250m 16.42 vol%; wv0033_0-5cm_250m 30.6201 vol%; wv1500_0-5cm_250m 19.5875 vol%
- Van: clay_0-5cm_mean 26.2401 %; phh2o_0-5cm_mean 7.0720 pH; sand_0-5cm_mean 35.8320 %; soc_0-5cm_mean 51.2017 g/kg; ocd_0-5cm_250m 37.8646 kg/m3; ocs_0-30cm_250m 57.0726 t/ha; cfvo_0-5cm_250m 21.9304 vol%; wv0033_0-5cm_250m 30.0215 vol%; wv1500_0-5cm_250m 17.6073 vol%
- Yalova: clay_0-5cm_mean 28.5164 %; phh2o_0-5cm_mean 6.6046 pH; sand_0-5cm_mean 32.1978 %; soc_0-5cm_mean 64.8517 g/kg; ocd_0-5cm_250m 43.6558 kg/m3; ocs_0-30cm_250m 51.6814 t/ha; cfvo_0-5cm_250m 15.0363 vol%; wv0033_0-5cm_250m 31.9888 vol%; wv1500_0-5cm_250m 16.4307 vol%
- Yozgat: clay_0-5cm_mean 32.8478 %; phh2o_0-5cm_mean 7.4428 pH; sand_0-5cm_mean 30.7596 %; soc_0-5cm_mean 36.6590 g/kg; ocd_0-5cm_250m 33.9976 kg/m3; ocs_0-30cm_250m 47.4471 t/ha; cfvo_0-5cm_250m 14.7629 vol%; wv0033_0-5cm_250m 31.1578 vol%; wv1500_0-5cm_250m 18.9585 vol%
- Zonguldak: clay_0-5cm_mean 32.1965 %; phh2o_0-5cm_mean 6.6297 pH; sand_0-5cm_mean 28.2457 %; soc_0-5cm_mean 73.2282 g/kg; ocd_0-5cm_250m 46.5826 kg/m3; ocs_0-30cm_250m 63.6276 t/ha; cfvo_0-5cm_250m 13.7584 vol%; wv0033_0-5cm_250m 34.3693 vol%; wv1500_0-5cm_250m 18.4835 vol%
- Çanakkale: clay_0-5cm_mean 26.2412 %; phh2o_0-5cm_mean 6.4714 pH; sand_0-5cm_mean 39.4479 %; soc_0-5cm_mean 56.4893 g/kg; ocd_0-5cm_250m 42.5678 kg/m3; ocs_0-30cm_250m 51.2285 t/ha; cfvo_0-5cm_250m 14.2334 vol%; wv0033_0-5cm_250m 30.5704 vol%; wv1500_0-5cm_250m 17.2961 vol%
- Çankırı: clay_0-5cm_mean 28.7229 %; phh2o_0-5cm_mean 6.9017 pH; sand_0-5cm_mean 32.1876 %; soc_0-5cm_mean 49.9814 g/kg; ocd_0-5cm_250m 40.4669 kg/m3; ocs_0-30cm_250m 49.685 t/ha; cfvo_0-5cm_250m 15.5158 vol%; wv0033_0-5cm_250m 30.8588 vol%; wv1500_0-5cm_250m 16.9818 vol%
- Çorum: clay_0-5cm_mean 29.6068 %; phh2o_0-5cm_mean 7.0795 pH; sand_0-5cm_mean 30.4952 %; soc_0-5cm_mean 47.4786 g/kg; ocd_0-5cm_250m 39.4082 kg/m3; ocs_0-30cm_250m 48.6248 t/ha; cfvo_0-5cm_250m 15.4954 vol%; wv0033_0-5cm_250m 31.2946 vol%; wv1500_0-5cm_250m 17.1474 vol%
- İstanbul: clay_0-5cm_mean 31.5620 %; phh2o_0-5cm_mean 6.7418 pH; sand_0-5cm_mean 28.3720 %; soc_0-5cm_mean 60.0022 g/kg; ocd_0-5cm_250m 44.2735 kg/m3; ocs_0-30cm_250m 52.8587 t/ha; cfvo_0-5cm_250m 11.7775 vol%; wv0033_0-5cm_250m 33.1563 vol%; wv1500_0-5cm_250m 17.4249 vol%
- İzmir: clay_0-5cm_mean 27.9408 %; phh2o_0-5cm_mean 6.6411 pH; sand_0-5cm_mean 33.8723 %; soc_0-5cm_mean 45.0181 g/kg; ocd_0-5cm_250m 41.542 kg/m3; ocs_0-30cm_250m 48.599 t/ha; cfvo_0-5cm_250m 15.9069 vol%; wv0033_0-5cm_250m 30.7705 vol%; wv1500_0-5cm_250m 18.8838 vol%
- Şanlıurfa: clay_0-5cm_mean 44.4922 %; phh2o_0-5cm_mean 7.2960 pH; sand_0-5cm_mean 15.6886 %; soc_0-5cm_mean 24.5869 g/kg; ocd_0-5cm_250m 29.2254 kg/m3; ocs_0-30cm_250m 38.4611 t/ha; cfvo_0-5cm_250m 13.7412 vol%; wv0033_0-5cm_250m 29.4867 vol%; wv1500_0-5cm_250m 23.7835 vol%
- Şırnak: clay_0-5cm_mean 34.5854 %; phh2o_0-5cm_mean 7.1356 pH; sand_0-5cm_mean 23.0142 %; soc_0-5cm_mean 47.3458 g/kg; ocd_0-5cm_250m 38.4882 kg/m3; ocs_0-30cm_250m 52.6554 t/ha; cfvo_0-5cm_250m 21.6182 vol%; wv0033_0-5cm_250m 29.4045 vol%; wv1500_0-5cm_250m 21.8682 vol%

## Sıcaklık-nem indeksi (THI, 2025, aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre)

81 ilde yılın en yüksek aylık öğle THI'si: en düşük 63.5, medyan 77.1, en yüksek 85.4. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).

| İl | En yüksek aylık THI | Ay |
|---|---|---|
| Adana | 85.4 | 8 |
| Osmaniye | 85.3 | 7 |
| Antalya | 84.3 | 8 |
| Şanlıurfa | 82.9 | 7 |
| Aydın | 82.6 | 7 |

**NASA POWER günlük (2025).** günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük). Rakımı ≤ 300 m olan 17 ayrı hücre (119 yüksek hücreli nokta elendi): en düşük 75.52, medyan 79.63, en yüksek 83.39.

| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |
|---|---|---|---|---|
| INCIRLIK | Adana | 80.9 | 83.39 | 8 |
| IZMIR/GUZELYALI | İzmir | 127.14 | 80.58 | 7 |
| İzmir | İzmir | 249.06 | 80.34 | 7 |
| EDIRNE | Edirne | 118.81 | 80.24 | 7 |
| Trabzon | Trabzon | 155.92 | 80.02 | 7 |

## Pazar (borsa bültenleri)

- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Adıyaman / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Afyonkarahisar / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Aksaray / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Amasya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ankara / wheat: işlem görmüş fiyat 8; hal bülteninde yok; DÜŞÜK VASIFLI BEYAZ EKMEKLİK BUĞDAY 17.47–17.47 kanit_gerekli (birim: kanit_gerekli, 2026-12-02); DÜŞÜK VASIFLI KIRMIZI EKMEKLİK BUĞDAY 16.41–21.87 kanit_gerekli (birim: kanit_gerekli, 2026-12-02); KIRMIZI EKMEKLİK BUĞDAY (2.DERECE) 20.51–21.52 kanit_gerekli (birim: kanit_gerekli, 2026-12-02)
- Antalya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ardahan / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Artvin / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Aydın / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ağrı / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Balıkesir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bartın / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Batman / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bayburt / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bilecik / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bingöl / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bitlis / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bolu / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Burdur / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bursa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Denizli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Diyarbakır / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Düzce / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Edirne / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Elazığ / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzincan / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Eskişehir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Gaziantep / wheat: işlem görmüş fiyat 7; hal bülteninde yok; EKMEKLİK BUĞDAY (1. GRUP) 19.0–19.5 kanit_gerekli (birim: kanit_gerekli, 2026-12-10); EKMEKLİK BUĞDAY (2. GRUP) 18.6–18.8 kanit_gerekli (birim: kanit_gerekli, 2026-12-10); EKMEKLİK BUĞDAY (3. GRUP) 17.2–17.5 kanit_gerekli (birim: kanit_gerekli, 2026-12-10)
- Giresun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Gümüşhane / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Hakkari / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Hatay / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Isparta / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Iğdır / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kahramanmaraş / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Karabük / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Karaman / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kars / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kastamonu / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kayseri / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kilis / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kocaeli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kütahya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kırklareli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kırıkkale / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kırşehir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Malatya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Manisa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Mardin / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Muğla / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Muş / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Nevşehir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Niğde / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ordu / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Osmaniye / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Sakarya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Siirt / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Sinop / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Sivas / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Tekirdağ / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Tokat / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Tunceli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Uşak / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Van / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Yalova / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Yozgat / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Zonguldak / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Çanakkale / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Çankırı / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Çorum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İstanbul / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şırnak / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (895)

- don / wheat / Adana: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Adıyaman: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Afyonkarahisar: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Ağrı: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Amasya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Ankara: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Antalya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Artvin: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Aydın: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Balıkesir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bilecik: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bingöl: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bitlis: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bolu: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Burdur: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bursa: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Çanakkale: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Çankırı: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Çorum: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Denizli: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Diyarbakır: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Edirne: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Elazığ: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Erzincan: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Erzurum: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Eskişehir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Gaziantep: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Giresun: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Gümüşhane: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Hakkari: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Hatay: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Isparta: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Mersin: don–ekim karşılaştırması bu ürün için yok
- don / wheat / İstanbul: don–ekim karşılaştırması bu ürün için yok
- don / wheat / İzmir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kars: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kastamonu: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kayseri: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kırklareli: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kırşehir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kocaeli: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Konya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kütahya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Malatya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Manisa: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kahramanmaraş: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Mardin: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Muğla: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Muş: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Nevşehir: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Niğde: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Ordu: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Rize: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Sakarya: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Samsun: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Siirt: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Sinop: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Sivas: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Tekirdağ: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Tokat: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Trabzon: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Tunceli: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Şanlıurfa: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Uşak: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Van: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Yozgat: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Zonguldak: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Aksaray: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bayburt: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Karaman: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kırıkkale: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Batman: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Şırnak: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Bartın: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Ardahan: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Iğdır: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Yalova: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Karabük: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Kilis: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Osmaniye: don–ekim karşılaştırması bu ürün için yok
- don / wheat / Düzce: don–ekim karşılaştırması bu ürün için yok
- su / Adana: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Adıyaman: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Afyonkarahisar: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Ağrı: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Amasya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Ankara: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Antalya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Artvin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Artvin: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Aydın: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Balıkesir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bilecik: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bingöl: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bitlis: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bolu: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Bolu: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Burdur: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bursa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Çanakkale: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Çankırı: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Çorum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Denizli: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Diyarbakır: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Edirne: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Elazığ: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Erzincan: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Erzurum: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Eskişehir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Gaziantep: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Giresun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Gümüşhane: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Hakkari: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Hatay: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Isparta: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mersin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / İstanbul: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / İstanbul: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / İzmir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kars: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kastamonu: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kayseri: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kırklareli: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kırşehir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kocaeli: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Kocaeli: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Konya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kütahya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Malatya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Manisa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kahramanmaraş: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Mardin: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Muğla: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Muş: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Nevşehir: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Niğde: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Ordu: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Ordu: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Rize: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Rize: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Sakarya: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Sakarya: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Samsun: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Siirt: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Sinop: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Sivas: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Tekirdağ: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Tokat: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Trabzon: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Trabzon: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Tunceli: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şanlıurfa: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Uşak: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Van: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Yozgat: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Zonguldak: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Aksaray: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bayburt: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Karaman: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kırıkkale: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / wheat / Kırıkkale: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
- su / Batman: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Şırnak: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Bartın: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Ardahan: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Iğdır: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Yalova: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Karabük: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Kilis: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Osmaniye: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- su / Düzce: ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı
- uretim / wheat / Rize: MEDAS'ta kayıt yok
- uretim / wheat / Trabzon: MEDAS'ta kayıt yok
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Adıyaman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Afyonkarahisar: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Ağrı: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Amasya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Ankara: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Artvin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Aydın: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Balıkesir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bilecik: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bingöl: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bitlis: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bolu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Burdur: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Çanakkale: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Çankırı: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Çorum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Denizli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Diyarbakır: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Edirne: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Edirne: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Erzincan: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Eskişehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Gaziantep: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Giresun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Gümüşhane: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Hakkari: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Hatay: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Mazot: miktarın dönemi belgede yok
- ekonomi / wheat / Hatay: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Tohum: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hatay: Sulama: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Isparta: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Kira: fiyat başka bir ile ait
- ekonomi / wheat / İstanbul: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Kira: fiyat başka bir ile ait
- ekonomi / wheat / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kars: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kastamonu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kayseri: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kırklareli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kırşehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kocaeli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kütahya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Manisa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kahramanmaraş: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: Mazot: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: Tohum: miktarın dönemi belgede yok
- ekonomi / wheat / Kahramanmaraş: İşçilik: miktarın dönemi belgede yok
- ekonomi / wheat / Kahramanmaraş: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kahramanmaraş: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Mardin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Muğla: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Muş: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Nevşehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Niğde: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Ordu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Rize: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Sakarya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Siirt: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Sinop: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Sivas: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Tekirdağ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Tokat: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Trabzon: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Tunceli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Uşak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Van: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Yozgat: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yozgat: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yozgat: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Aksaray: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bayburt: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Karaman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kırıkkale: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Batman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Şırnak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Bartın: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Ardahan: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Iğdır: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Yalova: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Karabük: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Kilis: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Osmaniye: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Düzce: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Kira: fiyat başka bir ile ait
- pazar / wheat / Adıyaman: işlem görmüş borsa fiyatı yok
- pazar / wheat / Afyonkarahisar: işlem görmüş borsa fiyatı yok
- pazar / wheat / Ağrı: işlem görmüş borsa fiyatı yok
- pazar / wheat / Amasya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Antalya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Artvin: işlem görmüş borsa fiyatı yok
- pazar / wheat / Aydın: işlem görmüş borsa fiyatı yok
- pazar / wheat / Balıkesir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bilecik: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bingöl: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bitlis: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bolu: işlem görmüş borsa fiyatı yok
- pazar / wheat / Burdur: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bursa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Çanakkale: işlem görmüş borsa fiyatı yok
- pazar / wheat / Çankırı: işlem görmüş borsa fiyatı yok
- pazar / wheat / Çorum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Denizli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Diyarbakır: işlem görmüş borsa fiyatı yok
- pazar / wheat / Edirne: işlem görmüş borsa fiyatı yok
- pazar / wheat / Elazığ: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzincan: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Eskişehir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Giresun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Gümüşhane: işlem görmüş borsa fiyatı yok
- pazar / wheat / Hakkari: işlem görmüş borsa fiyatı yok
- pazar / wheat / Hatay: işlem görmüş borsa fiyatı yok
- pazar / wheat / Isparta: işlem görmüş borsa fiyatı yok
- pazar / wheat / Mersin: işlem görmüş borsa fiyatı yok
- pazar / wheat / İstanbul: işlem görmüş borsa fiyatı yok
- pazar / wheat / İzmir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kars: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kastamonu: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kayseri: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kırklareli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kırşehir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kocaeli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kütahya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Malatya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Manisa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kahramanmaraş: işlem görmüş borsa fiyatı yok
- pazar / wheat / Mardin: işlem görmüş borsa fiyatı yok
- pazar / wheat / Muğla: işlem görmüş borsa fiyatı yok
- pazar / wheat / Muş: işlem görmüş borsa fiyatı yok
- pazar / wheat / Nevşehir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Niğde: işlem görmüş borsa fiyatı yok
- pazar / wheat / Ordu: işlem görmüş borsa fiyatı yok
- pazar / wheat / Rize: işlem görmüş borsa fiyatı yok
- pazar / wheat / Sakarya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Samsun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Siirt: işlem görmüş borsa fiyatı yok
- pazar / wheat / Sinop: işlem görmüş borsa fiyatı yok
- pazar / wheat / Sivas: işlem görmüş borsa fiyatı yok
- pazar / wheat / Tekirdağ: işlem görmüş borsa fiyatı yok
- pazar / wheat / Tokat: işlem görmüş borsa fiyatı yok
- pazar / wheat / Trabzon: işlem görmüş borsa fiyatı yok
- pazar / wheat / Tunceli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Uşak: işlem görmüş borsa fiyatı yok
- pazar / wheat / Van: işlem görmüş borsa fiyatı yok
- pazar / wheat / Yozgat: işlem görmüş borsa fiyatı yok
- pazar / wheat / Zonguldak: işlem görmüş borsa fiyatı yok
- pazar / wheat / Aksaray: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bayburt: işlem görmüş borsa fiyatı yok
- pazar / wheat / Karaman: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kırıkkale: işlem görmüş borsa fiyatı yok
- pazar / wheat / Batman: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şırnak: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bartın: işlem görmüş borsa fiyatı yok
- pazar / wheat / Ardahan: işlem görmüş borsa fiyatı yok
- pazar / wheat / Iğdır: işlem görmüş borsa fiyatı yok
- pazar / wheat / Yalova: işlem görmüş borsa fiyatı yok
- pazar / wheat / Karabük: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kilis: işlem görmüş borsa fiyatı yok
- pazar / wheat / Osmaniye: işlem görmüş borsa fiyatı yok
- pazar / wheat / Düzce: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- hayvancilik / Adana: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Adıyaman: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Afyonkarahisar: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Ağrı: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Amasya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Ankara: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Antalya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Artvin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Aydın: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Balıkesir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bilecik: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bingöl: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bitlis: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bolu: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Burdur: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bursa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Çanakkale: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Çankırı: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Çorum: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Denizli: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Diyarbakır: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Edirne: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Elazığ: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Erzincan: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Erzurum: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Eskişehir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Gaziantep: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Giresun: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Gümüşhane: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Hakkari: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Hatay: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Isparta: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mersin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / İstanbul: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / İzmir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kars: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kastamonu: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kayseri: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kırklareli: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kırşehir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kocaeli: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Konya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kütahya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Malatya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Manisa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kahramanmaraş: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Mardin: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Muğla: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Muş: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Nevşehir: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Niğde: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Ordu: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Rize: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Sakarya: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Samsun: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Siirt: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Sinop: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Sivas: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Tekirdağ: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Tokat: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Trabzon: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Tunceli: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Şanlıurfa: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Uşak: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Van: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Yozgat: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Zonguldak: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Aksaray: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bayburt: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Karaman: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kırıkkale: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Batman: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Şırnak: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Bartın: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Ardahan: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Iğdır: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Yalova: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Karabük: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Kilis: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Osmaniye: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- hayvancilik / Düzce: il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adıyaman/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Afyonkarahisar/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ağrı/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Amasya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ankara/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Artvin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aydın/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Balıkesir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bilecik/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bingöl/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bitlis/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bolu/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Burdur/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çanakkale/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çankırı/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çorum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Denizli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Diyarbakır/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Edirne/wheat**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 2'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Elazığ/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzincan/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Eskişehir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gaziantep/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Giresun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gümüşhane/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hakkari/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hatay/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Isparta/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İstanbul/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kars/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kastamonu/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kayseri/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırklareli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırşehir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kocaeli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kütahya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Manisa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kahramanmaraş/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mardin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muğla/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muş/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Nevşehir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Niğde/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ordu/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Rize/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sakarya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Siirt/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sinop/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sivas/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tekirdağ/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tokat/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Trabzon/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tunceli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Uşak/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Van/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yozgat/wheat**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Zonguldak/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aksaray/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bayburt/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karaman/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırıkkale/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Batman/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şırnak/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bartın/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ardahan/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Iğdır/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yalova/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karabük/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kilis/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Osmaniye/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Düzce/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adıyaman | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adıyaman | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adıyaman | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Afyonkarahisar | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Afyonkarahisar | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Afyonkarahisar | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ağrı | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ağrı | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ağrı | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Amasya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Amasya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Amasya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ankara | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ankara | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ankara | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Antalya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Antalya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Antalya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Artvin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Artvin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Artvin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Aydın | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Aydın | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Aydın | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Balıkesir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Balıkesir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Balıkesir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bilecik | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bilecik | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bilecik | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bingöl | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bingöl | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bingöl | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bitlis | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bitlis | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bitlis | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bolu | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bolu | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bolu | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Burdur | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Burdur | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Burdur | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bursa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bursa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bursa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Çanakkale | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Çanakkale | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Çanakkale | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Çankırı | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Çankırı | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Çankırı | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Çorum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Çorum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Çorum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Denizli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Denizli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Denizli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Diyarbakır | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Diyarbakır | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Diyarbakır | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Edirne | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Edirne | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Edirne | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Elazığ | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Elazığ | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Elazığ | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzincan | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzincan | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzincan | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzurum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzurum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzurum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Eskişehir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Eskişehir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Eskişehir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Gaziantep | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Gaziantep | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Gaziantep | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Giresun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Giresun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Giresun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Gümüşhane | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Gümüşhane | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Gümüşhane | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Hakkari | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Hakkari | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Hakkari | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Hatay | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Hatay | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Hatay | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Isparta | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Isparta | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Isparta | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Mersin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Mersin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Mersin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İstanbul | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İstanbul | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İstanbul | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İzmir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İzmir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İzmir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kars | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kars | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kars | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kastamonu | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kastamonu | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kastamonu | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kayseri | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kayseri | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kayseri | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kırklareli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kırklareli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kırklareli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kırşehir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kırşehir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kırşehir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kocaeli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kocaeli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kocaeli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kütahya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kütahya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kütahya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Malatya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Malatya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Malatya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Manisa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Manisa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Manisa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kahramanmaraş | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kahramanmaraş | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kahramanmaraş | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Mardin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Mardin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Mardin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Muğla | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Muğla | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Muğla | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Muş | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Muş | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Muş | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Nevşehir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Nevşehir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Nevşehir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Niğde | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Niğde | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Niğde | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ordu | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ordu | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ordu | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Rize | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Rize | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Rize | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Sakarya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Sakarya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Sakarya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Samsun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Samsun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Samsun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Siirt | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Siirt | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Siirt | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Sinop | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Sinop | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Sinop | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Sivas | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Sivas | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Sivas | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Tekirdağ | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Tekirdağ | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Tekirdağ | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Tokat | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Tokat | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Tokat | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Trabzon | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Trabzon | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Trabzon | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Tunceli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Tunceli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Tunceli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şanlıurfa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şanlıurfa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şanlıurfa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Uşak | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Uşak | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Uşak | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Van | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Van | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Van | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Yozgat | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Yozgat | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Yozgat | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Zonguldak | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Zonguldak | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Zonguldak | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Aksaray | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Aksaray | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Aksaray | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bayburt | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bayburt | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bayburt | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Karaman | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Karaman | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Karaman | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kırıkkale | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kırıkkale | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kırıkkale | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Batman | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Batman | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Batman | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şırnak | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şırnak | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şırnak | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bartın | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bartın | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bartın | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ardahan | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ardahan | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ardahan | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Iğdır | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Iğdır | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Iğdır | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Yalova | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Yalova | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Yalova | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Karabük | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Karabük | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Karabük | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kilis | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kilis | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kilis | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Osmaniye | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Osmaniye | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Osmaniye | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Düzce | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Düzce | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Düzce | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |

## Bilimsel kanıt

Eşleşen kayıt 4; düzey {'B2': 2, 'B3': 2}; bulgu metni okunmamış 4. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adıyaman/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Afyonkarahisar/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ağrı/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Amasya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ankara/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Artvin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Aydın/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Balıkesir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilecik/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bingöl/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bitlis/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bolu/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Burdur/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çanakkale/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çankırı/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çorum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Denizli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Diyarbakır/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Edirne/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Elazığ/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzincan/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Eskişehir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Gaziantep/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Giresun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Gümüşhane/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Hakkari/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Hatay/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Isparta/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İstanbul/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kars/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kastamonu/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kayseri/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırklareli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırşehir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kocaeli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kütahya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Manisa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kahramanmaraş/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mardin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Muğla/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Muş/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Nevşehir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Niğde/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ordu/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Rize/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sakarya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Siirt/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sinop/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sivas/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tekirdağ/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tokat/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Trabzon/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tunceli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Uşak/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Van/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Yozgat/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Zonguldak/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Aksaray/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bayburt/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Karaman/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırıkkale/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Batman/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şırnak/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bartın/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ardahan/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Iğdır/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Yalova/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Karabük/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kilis/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Osmaniye/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Düzce/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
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
- aydin-2022-edirne-bugday:05 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:06 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:07 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:08 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:03 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:04 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:01 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:02 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- aydin-2022-edirne-bugday:09 (maliyet_kaynagi) — https://doi.org/10.25308/aduziraat.1057144 · adres_var_ozet_yok
- erbas-2020-yozgat-bugday:02 (maliyet_kaynagi) — https://doi.org/10.21597/jist.607975 · adres_var_ozet_yok
- erbas-2020-yozgat-bugday:03 (maliyet_kaynagi) — https://doi.org/10.21597/jist.607975 · adres_var_ozet_yok
- erbas-2020-yozgat-bugday:01 (maliyet_kaynagi) — https://doi.org/10.21597/jist.607975 · adres_var_ozet_yok
- erbas-2020-yozgat-bugday:04 (maliyet_kaynagi) — https://doi.org/10.21597/jist.607975 · adres_var_ozet_yok
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- Adana Ticaret Borsası (borsa_bulteni, 2026-12-09) — https://adanatb.org.tr/wp-content/uploads/2026/12/09122026.pdf · sha256 d820a61c4bb8 · izlenebilir
- Gaziantep Ticaret Borsası (borsa_bulteni, 2026-12-10) — https://www.gtb.org.tr/salon-satis-fiyatlari · sha256 d4c38ba91dc5 · izlenebilir
- Polatlı Ticaret Borsası (borsa_bulteni, 2026-12-02) — https://bulten.polatliborsa.org.tr/BultenGunluk.ashx?tarih=02.12.2026 · sha256 6e387cb391e6 · izlenebilir
- Polatlı Ticaret Borsası (borsa_bulteni, 2026-12-10) — https://bulten.polatliborsa.org.tr/BultenGunluk.ashx?tarih=10.12.2026 · sha256 33f179e4df94 · izlenebilir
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

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 26, sayısal bulgu çıkan **9**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Exogenous Nitric Oxide Donor Mitigates Drought Stress in Pot Marigold (Calendula officinalis) Via Enhanced Osmoregulation and Oxidative Stress Management** (2026, Journal of Plant Growth Regulation; lisans: cc-by) — https://doi.org/10.1007/s00344-025-12029-3
  - anlamlilik: “Stress treatment and SNP concentration significantly influenced all measured parameters (p ≤ 0.01).”

- **Quantifying the Causal Strength of Compound Drought–Heatwaves: Implications for Fire Events and Cropland Productivity** (2026, EarthArXiv (California Digital Library); lisans: cc-by) — https://doi.org/10.31223/x5bx8v
  - verim: “The causal strengths of CDHW events and severity on fire regimes explain up to 38.3% of burned‑area variability and crop yield reductions during critical phenological periods, affecting both rainfed winter wheat (up to 71.6%) and irrigated crops such as maize, rice, and soybean (up to 69.8%).”

- **Multi-Year Field Evaluation of Parthenocarpic Cucumber (Cucumis sativus L.) Genotypes under Natural Heat-Drought Stress in Semi-Arid Environments** (2026, Türkiye Tarımsal Araştırmalar Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.19159/tutad.1901564
  - anlamlilik: “Significant genotypic differences were detected for yield (p<0.001), with mean fruit yield ranging from 510.64 to 698.24 g plant⁻¹.”
  - anlamlilik: “Although the genotype × year interaction was statistically significant (p= 0.037), the ranking of the highest-yielding genotypes remained consistent across growing seasons, indicating broad adaptation and practical yield stability.”

- **Evaluation of irrigation strategies and crop water stress index in maize under Mediterranean conditions** (2026, Chilean journal of agricultural research; lisans: cc-by-nc) — https://doi.org/10.4067/s0718-58392026000500845
  - verim: “Grain yield was highest under FI (17 370 kg ha -1 ) and lowest under RF (7460 kg ha -1 ).”
  - girdiler: “Five irrigation strategies were compared: Full irrigation (FI), where the measured soil water deficit in the 0-60 cm profile was refilled to field capacity at 7 d intervals; DI75, DI50 and DI25, receiving 75%, 50% and 25% of the irrigation water applied in FI; and rainfed (RF) without irrigation.”
  - girdiler: “Although yield decreased with increasing water restriction, water productivity (WP) and irrigation water productivity (IWP) improved as irrigation inputs declined, with maximum WP and IWP obtained in DI25.”

- **Adaptive variation in drought-related traits across southern and central European white oak (Quercus sect. Quercus) populations** (2026, bioRxiv (Cold Spring Harbor Laboratory); lisans: belirtilmemiş) — https://doi.org/10.64898/2026.08.23.746538
  - girdiler: “Almost 900 oak seedlings were measured at key water-use efficiency and life history traits for their first two year of life and genotyped with low coverage whole-genome sequencing.”

- **Physiological and biochemical responses of ‘Divadona’ peach on Rootpac 20 and Rootpac 40 under drought and heat stress adaptation and its recovery mechanisms** (2025, Physiologia Plantarum; lisans: cc-by) — https://doi.org/10.1111/ppl.70250
  - girdiler: “Nutrient analysis showed that Rootpac 40/'Divadona' maintained higher levels of essential nutrients under stress, with nitrogen content declining less compared to Rootpac 20/'Divadona'.”

- **Differential Rootstock‐Mediated Regulation of Physiological and Hormonal Responses Enhances Apricot Resilience to Combined Drought and Heat Stress** (2025, Physiologia Plantarum; lisans: belirtilmemiş) — https://doi.org/10.1111/ppl.70423
  - anlamlilik: “Rootstock genotype and stress treatment significantly influenced all measured parameters (p ≤ 0.01).”

- **İklim Değişikliğinin İzinde: Uzun Dönem Sıcaklık ve Yağış Verilerinin Analizi, Menemen Ovası Örneği** (2025, Anadolu Ege Tarımsal Araştırma Enstitüsü Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.18615/anadolu.1766147
  - anlamlilik: “Diğer taraftan, SNHT ve Von Neumann yöntemlerine göre incelenen minimum sıcaklık, ortalama sıcaklık, maksimum sıcaklık ve yağış değişkenlerinde yöntemlere göre sırasıyla 2012, 1995, 1995, 1994; 2012, 2017, 2019 ve 2000 yıllarında kırılmalar olduğu, ancak Mann-Kendall ve Sen’in Eğilim testlerine gör…”

- **Combined Effects of Drought and Low Temperature on Germination and Seedling Growth of Melon Cultivars** (2024, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1394747
  - girdiler: “The study aimed to determine the effects of drought (0.0, -2.0, -4.0, and -6.0 bar PEG 6000) and low temperature (18°C) on the germination and early seedling growth of three melon cultivars (Kırkağaç 589, Hasanbey 1, and Toros Sarıbal).”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **119** yayın; 2010 sonrası 119, açık erişim 85. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Linking drought indicators and crop yields through causality and information transfer: a phenology-based analysis | Scientific Reports | cc-by-nc-nd | https://doi.org/10.1038/s41598-025-32185-6 |
| 2026 | Exogenous Nitric Oxide Donor Mitigates Drought Stress in Pot Marigold (Calendula officinalis) Via Enhanced Osmoregulation and Oxidative Stre | Journal of Plant Growth Regulation | cc-by | https://doi.org/10.1007/s00344-025-12029-3 |
| 2026 | An Investigation of the Variability of Short-Term Drought with SPEI-Based Severity, Duration and Magnitude Parameters in a Transboundary Bas | Pure and Applied Geophysics | belirtilmemiş | https://doi.org/10.1007/s00024-025-03893-x |
| 2026 | Effects of Biochar on Soil Chemical, Physical, and Biochemical Properties, Silage Maize Yield, Water Productivity and Economic Returns under | Pedosphere | belirtilmemiş | https://doi.org/10.1016/j.pedsph.2026.02.011 |
| 2026 | Quantifying the Causal Strength of Compound Drought–Heatwaves: Implications for Fire Events and Cropland Productivity | EarthArXiv (California Digital Library) | cc-by | https://doi.org/10.31223/x5bx8v |
| 2026 | Multi-Index evaluation of meteorological drought across Türkiye: a temporal and seasonal perspective | Natural Hazards | cc-by | https://doi.org/10.1007/s11069-025-07961-2 |
| 2026 | The state’s efforts for effective water storage management to enhance resilience against droughts: case studies from the Bursa District | Elsevier eBooks | belirtilmemiş | https://doi.org/10.1016/b978-0-443-34205-9.00009-3 |
| 2026 | Comparison of Machine Learning and Empirical Methods for Data-Efficient Estimation of Reference Evapotranspiration in a Semiarid Region | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10693 |
| 2026 | Identification of micro RNAs related to drought stress in wild beet (Beta corolliflora) roots | Euphytica | cc-by | https://doi.org/10.1007/s10681-026-03741-6 |
| 2026 | Marmara Bölgesi’nde Klimatolojik Yağış Açığı İndisinin Zamansal Değişimi | Adnan Menderes Üniversitesi Ziraat Fakültesi Dergi | belirtilmemiş | https://doi.org/10.25308/aduziraat.1778126 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `arg-8157616c48e029a6`, P2, puan 50): **TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok** — konu `su`, ürün `wheat`, kapsam Bursa.

Arama: 25 kaynak × dil, 1 erişilemedi; 68 ham sonuç, 19 ilgili yayın, 13 yayında aday cümle, 11 yayında ölçülmüş etki; Türkiye adresli 0. Süre 104.6 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Effects of On-Farm Pond Storage on Irrigation Timing, Kernel Number and Water Use of Drip-Irrigated Spring Wheat Under Canal Rotation. (2026; Plants (Basel, Switzerland); ülke bilgisi yok; dil en) — https://doi.org/10.3390/plants15223547
   - *olculmus_etki:* Relative to CD, PD increased kernels per spike by 9-15%, grain yield by 12-14% (0.15-0.19 g more grain per spike) and evapotranspiration (ET) by 28 mm, without changing spike number or kernel weight.
   - *olculmus_etki:* Drip irrigation on canal dates did not affect yield and reduced irrigation by 106 mm, mainly through less estimated drainage.
   - *olculmus_etki:* PDR diverted 79 mm (19%) less water than CB, but its ET was not lower (+9 mm; 95% CI: -3 to 20 mm).
2. AI optimized fertilization and irrigation improve wheat yield and quality in semi-arid calcareous soils. (2026; iScience; ülke bilgisi yok; dil en) — https://doi.org/10.1016/j.isci.2026.118194
   - *olculmus_etki:* The AI system reduced water use by 12.5% and nitrogen fertilizer by 28% while increasing grain yield by 8.5%.
   - *olculmus_etki:* Water productivity improved by 24%, nitrogen use efficiency rose from 43% to 72%, grain protein increased by 13%, zinc by 43%, and iron by 33%.
   - *olculmus_etki:* Soil organic carbon increased from 0.42% to 0.48%, microbial biomass carbon increased by 68%, and net greenhouse gas emissions fell by 43%.
3. Irrigation Schedules for Wheat Crop and Water Saving (2023; —; ülke bilgisi yok; dil —) — https://doi.org/10.5194/egusphere-egu23-15530
   - *olculmus_etki:* There was a decrease of 6.9% and 2.3% in grain yield of 50% SMD irrigation treatment when compared to the fully irrigated treatment.
   - *olculmus_etki:* 50% SMD treatment has the highest water productivity of all the irrigation treatments with values of 17.34 kg/ha-mm and 14.1 kg/ha-mm for two crop seasons while values of water productivity for the fully irrigated treatment are 13.29 kg/ha-mm and 11.14 kg/ha-mm.&amp;#160; 50% SMD treatment resulted 
   - *oneri:* A substantial decline in grain yield of 60% SMD irrigation treatment points out that irrigation should be applied in the wheat crop at a maximum soil moisture deficit of 50%.
4. Advancing irrigation strategies for wheat production in Morocco: Combining AquaCrop model and optimization techniques (2026; Agricultural Water Management; NL; dil en) — https://doi.org/10.1016/j.agwat.2026.110418
   - *olculmus_etki:* In Field 1, optimized SMT reduced irrigation by 26–31% relative to farmers’ practices and 23–31% relative to the pre-optimized SMT baseline, while sustaining yields of 6.43 t/ha in S1 and 6.24 t/ha in S2 and increasing WPIrrigation to 2.08–2.33 kg/m³ .
   - *olculmus_etki:* In Field 2, optimized SMT reduced irrigation by 42–45% compared to farmers (23–31% relative to pre-optimization), while maintaining yields of 6.43 t/ha in S1 and 6.24 t/ha in S2, with similarly high water productivity.
5. Evaluating the Effectiveness of Water-Saving Irrigation on Wheat (<i>Triticum aestivum</i> L.) Production in China: A Meta-Analytical Approach (2025; Plants; CH; dil en) — https://doi.org/10.3390/plants14182837
   - *olculmus_etki:* The results showed that optimized irrigation, particularly drip and micro-sprinkler systems, significantly reduced irrigation water and nitrogen inputs by 35.1% and 7.2%, respectively, without yield penalties.
   - *olculmus_etki:* Drip and micro-sprinkler irrigation, which together accounted for over 97% of observations, improved WUE by 18.7% and 10.1%, respectively, and increased PFPN by 6.8% and 5.5%, highlighting their dominant role in current WSI practices.
6. Developing a tactical irrigation and nitrogen fertilizer management strategy for winter wheat through drip irrigation (2023; Frontiers in Plant Science; CH; dil en) — https://doi.org/10.3389/fpls.2023.1231294
   - *olculmus_etki:* To counteract the negative impacts, a deeper understanding of the different resource management strategies is an essential prerequisite to assess the resource saving potential of crops.MethodsWe explored plausible adaptation strategies including drip irrigation lateral spacings of 40 and 80 cm (here
   - *olculmus_etki:* While NS0:100 increased the plant height, leaf area index (LAI), and aboveground biomass as compared to the other application strategies, but high nitrogen was observed in deeper soil layers.
7. Study on the Irrigation Schedule for High-yield and Water-saving Production of Spring Wheat in Hetao Irrigation District of Inner Mongolia (2013; Mailei zuowu xuebao; CN; dil zh) — https://oversea.cnki.net/kcms/detail/detail.aspx?dbcode=CJFD&filename=MLZW201301020
   - *olculmus_etki:* When the irrigation water amount of 750~1 050 m3·hm-2 was applied at each time,the economic yield and WUE were increased up to 6 750 kg·hm-2 and 1.75 kg·m-3,respectively.
   - *nitel_etki:* The results demonstrated that the water consumption during the whole growth season significantly increased with the increasing irrigation rates,while water use efficiency(WUE) and groundwater recharge decreased with the increasing irrigation rates on spring wheat.
   - *nitel_etki:* The irrigation rates for the highest yield were higher than the irrigation rates when the highest WUE was observed.
8. Farklı sulama miktarlarında yetiştirilen buğday bitkisinin su kullanma randımanı ile verimlilik parametreleri arasındaki ilişkiler (2020; Toprak Bilimi ve Bitki Besleme Dergisi; ülke bilgisi yok; dil —) — https://doi.org/10.33409/tbbbd.757010
   - *olculmus_etki:* Bitkiye uygulanan toplam sulama suyu miktarı 378 mm’den (%100 BYS) 286 mm (%50 BYS) ve 249 mm’ye (%25) düştükçe bitki boyu %14,5 ve %23.0, toplam biyokütle %37,3 ve %56,1, dane verimi %31,5 ve %53,3 oranlarında azalmıştır.
   - *nitel_etki:* Sonuç olarak toprak nem düzeyinin bitki gelişimi için önemli bir faktör olduğu ve aynı zamanda toprak nem miktarının azalmasıyla fotosentez oranın düşmesine bağlı olarak SKR, bitki gelişimi ve verim değerlerinin azaldığı belirlenmiştir.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=bu%C4%9Fday%20sulama%20su%20tasarrufu%20programlama), [DergiPark](https://dergipark.org.tr/tr/search?q=bu%C4%9Fday%20sulama%20su%20tasarrufu%20programlama), [HAL](https://hal.science/search/index/?q=bu%C4%9Fday%20sulama%20su%20tasarrufu%20programlama), [AGRIS](https://agris.fao.org/search/en?query=bu%C4%9Fday%20sulama%20su%20tasarrufu%20programlama)
