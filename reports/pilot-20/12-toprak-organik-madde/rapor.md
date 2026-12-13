# Pilot 12 — Toprak organik madde

**Soru:** Türkiye'nin 81 ilinde toprak organik karbonu (SoilGrids) ne düzeyde; örtü bitkisi, azaltılmış toprak işleme ve kompost organik maddeyi artırır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-toprak-organik-madde-20261213T182049Z-791c5889` |
| İller | 81 il |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), don (tamam), toprak (tamam), su (tamam), uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam), hayvancilik (tamam), yem (tamam), thi (tamam) |
| Kaynak | 43 izlenebilir kaynak (adres + SHA-256), 5 DOI; Bakanlık/TAGEM künye eşleşmesi 110 |
| Veri | iklim, don, toprak, su, uretim, ekonomi, pazar, bilim, teknoloji, hayvancilik, yem, thi motorlarından bulgu |
| Ekonomik hesap | yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok; Tam maliyet hesaplanamadı: 7 kalemden 2'si eksik; Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik |
| Bilimsel kanıt | hazine: eşleşen kayıt 7, düzey {'B2': 3, 'B3': 4} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 12 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 1543 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 37.1 sn / 281.9 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'nin 81 ilinde toprak organik karbonu (SoilGrids) ne düzeyde; örtü bitkisi, azaltılmış toprak işleme ve kompost organik maddeyi artırır mı?

Görev: `pilot20-toprak-organik-madde-20261213T182049Z-791c5889` · iç analiz, yayın yok · 2026-12-13T18:20:49Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 26674 ms |  |
| 4 | Eksik bilgiler | tamam | 1 ms |  |
| 5 | Uzman motorlar | tamam | 10292 ms |  |
| 6 | Kaynak doğrulama | tamam | 0 ms |  |
| 7 | Bilimsel kanıt | tamam | 0 ms |  |
| 8 | Türkiye uyarlaması | tamam | 1 ms |  |
| 9 | Ekonomik hesap | tamam | 1 ms |  |
| 10 | Alternatif çözümler | tamam | 0 ms |  |
| 11 | Rapor ve grafik | bu belge | — |  |
| 12 | Belirsizlik ve saha ihtiyacı | tamam | 0 ms |  |
| 13 | Kalıcı hafıza adayları | tamam | 0 ms |  |

## Motorlar

| Motor | Durum | Süre | Eksik | Uyarı |
|---|---|---|---|---|
| iklim | tamam | 4492 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| don | tamam | 1 ms | 81 |  |
| toprak | tamam | 13 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| su | tamam | 88 ms | 93 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1353 ms | 3 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 3731 ms | 1124 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 9 ms | 157 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |
| hayvancilik | tamam | 317 ms | 81 | Türkiye düzeyindedir; il düzeyi değildir.; SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak kullanılmaz. |
| yem | tamam | 0 ms | 2 | Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı. |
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
| Adana | maize | 2025 | 1.031.473 | Mısır: 1155 Kg/Dekar |
| Adıyaman | wheat | 2025 | 139.698 | Buğday. Durum Buğdayı Hariç: 227 Kg/Dekar |
| Adıyaman | maize | 2025 | 46.150 | Mısır: 966 Kg/Dekar |
| Afyonkarahisar | wheat | 2025 | 293.573 | Buğday. Durum Buğdayı Hariç: 279 Kg/Dekar |
| Afyonkarahisar | maize | 2025 | 145.936 | Mısır: 1040 Kg/Dekar |
| Ağrı | wheat | 2025 | 224.458 | Buğday. Durum Buğdayı Hariç: 222 Kg/Dekar |
| Ağrı | maize | 2024 | 98 | Mısır: 426 Kg/Dekar |
| Amasya | wheat | 2025 | 233.832 | Buğday. Durum Buğdayı Hariç: 243 Kg/Dekar |
| Amasya | maize | 2025 | 73.047 | Mısır: 935 Kg/Dekar |
| Ankara | wheat | 2025 | 772.389 | Buğday. Durum Buğdayı Hariç: 192 Kg/Dekar |
| Ankara | maize | 2025 | 44.650 | Mısır: 854 Kg/Dekar |
| Antalya | wheat | 2025 | 206.089 | Buğday. Durum Buğdayı Hariç: 319 Kg/Dekar |
| Antalya | maize | 2025 | 18.354 | Mısır: 757 Kg/Dekar |
| Artvin | wheat | 2025 | 347 | Buğday. Durum Buğdayı Hariç: 211 Kg/Dekar |
| Artvin | maize | 2025 | 654 | Mısır: 66 Kg/Dekar |
| Aydın | wheat | 2025 | 107.623 | Buğday. Durum Buğdayı Hariç: 415 Kg/Dekar |
| Aydın | maize | 2025 | 34.372 | Mısır: 957 Kg/Dekar |
| Balıkesir | wheat | 2025 | 297.009 | Buğday. Durum Buğdayı Hariç: 321 Kg/Dekar |
| Balıkesir | maize | 2025 | 31.943 | Mısır: 876 Kg/Dekar |
| Bilecik | wheat | 2025 | 43.800 | Buğday. Durum Buğdayı Hariç: 133 Kg/Dekar |
| Bilecik | maize | 2025 | 1.497 | Mısır: 697 Kg/Dekar |
| Bingöl | wheat | 2025 | 17.895 | Buğday. Durum Buğdayı Hariç: 216 Kg/Dekar |
| Bingöl | maize | 2022 | 833 | Mısır: 980 Kg/Dekar |
| Bitlis | wheat | 2025 | 93.446 | Buğday. Durum Buğdayı Hariç: 258 Kg/Dekar |
| Bitlis | maize | 2025 | 280 | Mısır: 233 Kg/Dekar |
| Bolu | wheat | 2025 | 142.992 | Buğday. Durum Buğdayı Hariç: 290 Kg/Dekar |
| Bolu | maize | 2025 | 23.090 | Mısır: 1004 Kg/Dekar |
| Burdur | wheat | 2025 | 65.288 | Buğday. Durum Buğdayı Hariç: 291 Kg/Dekar |
| Burdur | maize | 2025 | 11.728 | Mısır: 1132 Kg/Dekar |
| Bursa | wheat | 2025 | 216.363 | Buğday. Durum Buğdayı Hariç: 404 Kg/Dekar |
| Bursa | maize | 2025 | 165.827 | Mısır: 914 Kg/Dekar |
| Çanakkale | wheat | 2025 | 209.403 | Buğday. Durum Buğdayı Hariç: 331 Kg/Dekar |
| Çanakkale | maize | 2025 | 25.728 | Mısır: 651 Kg/Dekar |
| Çankırı | wheat | 2025 | 175.069 | Buğday. Durum Buğdayı Hariç: 197 Kg/Dekar |
| Çankırı | maize | 2024 | 49 | Mısır: 245 Kg/Dekar |
| Çorum | wheat | 2025 | 316.360 | Buğday. Durum Buğdayı Hariç: 188 Kg/Dekar |
| Çorum | maize | 2025 | 1.717 | Mısır: 709 Kg/Dekar |
| Denizli | wheat | 2025 | 93.289 | Buğday. Durum Buğdayı Hariç: 292 Kg/Dekar |
| Denizli | maize | 2025 | 128.075 | Mısır: 939 Kg/Dekar |
| Diyarbakır | wheat | 2025 | 448.573 | Buğday. Durum Buğdayı Hariç: 229 Kg/Dekar |
| Diyarbakır | maize | 2025 | 279.708 | Mısır: 1139 Kg/Dekar |
| Edirne | wheat | 2025 | 500.597 | Buğday. Durum Buğdayı Hariç: 342 Kg/Dekar |
| Edirne | maize | 2025 | 7.040 | Mısır: 1029 Kg/Dekar |
| Elazığ | wheat | 2025 | 104.852 | Buğday. Durum Buğdayı Hariç: 273 Kg/Dekar |
| Elazığ | maize | 2012 | 831 | Mısır: 481 Kg/Dekar |
| Erzincan | wheat | 2025 | 139.768 | Buğday. Durum Buğdayı Hariç: 303 Kg/Dekar |
| Erzincan | maize | 2009 | 42 | Mısır: 273 Kg/Dekar |
| Erzurum | wheat | 2025 | 212.488 | Buğday. Durum Buğdayı Hariç: 223 Kg/Dekar |
| Erzurum | maize | 2025 | 302 | Mısır: 188 Kg/Dekar |
| Eskişehir | wheat | 2025 | 472.345 | Buğday. Durum Buğdayı Hariç: 271 Kg/Dekar |
| Eskişehir | maize | 2025 | 506.787 | Mısır: 1214 Kg/Dekar |
| Gaziantep | wheat | 2025 | 161.435 | Buğday. Durum Buğdayı Hariç: 362 Kg/Dekar |
| Gaziantep | maize | 2025 | 72.189 | Mısır: 822 Kg/Dekar |
| Giresun | wheat | 2025 | 10.178 | Buğday. Durum Buğdayı Hariç: 145 Kg/Dekar |
| Giresun | maize | 2025 | 2.002 | Mısır: 115 Kg/Dekar |
| Gümüşhane | wheat | 2025 | 40.500 | Buğday. Durum Buğdayı Hariç: 222 Kg/Dekar |
| Gümüşhane | maize | 2025 | 47 | Mısır: 56 Kg/Dekar |
| Hakkari | wheat | 2025 | 6.567 | Buğday. Durum Buğdayı Hariç: 138 Kg/Dekar |
| Hakkari | maize | 2025 | 9 | Mısır: 290 Kg/Dekar |
| Hatay | wheat | 2025 | 125.470 | Buğday. Durum Buğdayı Hariç: 243 Kg/Dekar |
| Hatay | maize | 2025 | 159.694 | Mısır: 883 Kg/Dekar |
| Isparta | wheat | 2025 | 27.836 | Buğday. Durum Buğdayı Hariç: 178 Kg/Dekar |
| Isparta | maize | 2025 | 147 | Mısır: 265 Kg/Dekar |
| Mersin | wheat | 2025 | 146.558 | Buğday. Durum Buğdayı Hariç: 250 Kg/Dekar |
| Mersin | maize | 2025 | 144.216 | Mısır: 1231 Kg/Dekar |
| İstanbul | wheat | 2025 | 133.074 | Buğday. Durum Buğdayı Hariç: 449 Kg/Dekar |
| İstanbul | maize | 2025 | 100 | Mısır: 417 Kg/Dekar |
| İzmir | wheat | 2025 | 91.077 | Buğday. Durum Buğdayı Hariç: 375 Kg/Dekar |
| İzmir | maize | 2025 | 76.882 | Mısır: 814 Kg/Dekar |
| Kars | wheat | 2025 | 196.628 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Kastamonu | wheat | 2025 | 115.649 | Buğday. Durum Buğdayı Hariç: 250 Kg/Dekar |
| Kastamonu | maize | 2025 | 1.527 | Mısır: 304 Kg/Dekar |
| Kayseri | wheat | 2025 | 306.698 | Buğday. Durum Buğdayı Hariç: 197 Kg/Dekar |
| Kayseri | maize | 2025 | 19.299 | Mısır: 922 Kg/Dekar |
| Kırklareli | wheat | 2025 | 379.488 | Buğday. Durum Buğdayı Hariç: 303 Kg/Dekar |
| Kırklareli | maize | 2025 | 10.112 | Mısır: 776 Kg/Dekar |
| Kırşehir | wheat | 2025 | 129.205 | Buğday. Durum Buğdayı Hariç: 157 Kg/Dekar |
| Kırşehir | maize | 2025 | 1.349 | Mısır: 506 Kg/Dekar |
| Kocaeli | wheat | 2025 | 26.065 | Buğday. Durum Buğdayı Hariç: 286 Kg/Dekar |
| Kocaeli | maize | 2025 | 14.932 | Mısır: 506 Kg/Dekar |
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Konya | maize | 2025 | 1.900.999 | Mısır: 1185 Kg/Dekar |
| Kütahya | wheat | 2025 | 191.176 | Buğday. Durum Buğdayı Hariç: 199 Kg/Dekar |
| Kütahya | maize | 2025 | 6.245 | Mısır: 782 Kg/Dekar |
| Malatya | wheat | 2025 | 83.583 | Buğday. Durum Buğdayı Hariç: 220 Kg/Dekar |
| Malatya | maize | 2025 | 35 | Mısır: 69 Kg/Dekar |
| Manisa | wheat | 2025 | 188.987 | Buğday. Durum Buğdayı Hariç: 241 Kg/Dekar |
| Manisa | maize | 2025 | 160.424 | Mısır: 1054 Kg/Dekar |
| Kahramanmaraş | wheat | 2025 | 221.237 | Buğday. Durum Buğdayı Hariç: 287 Kg/Dekar |
| Kahramanmaraş | maize | 2025 | 199.409 | Mısır: 925 Kg/Dekar |
| Mardin | wheat | 2025 | 295.540 | Buğday. Durum Buğdayı Hariç: 349 Kg/Dekar |
| Mardin | maize | 2025 | 505.081 | Mısır: 992 Kg/Dekar |
| Muğla | wheat | 2025 | 70.634 | Buğday. Durum Buğdayı Hariç: 283 Kg/Dekar |
| Muğla | maize | 2025 | 7.937 | Mısır: 572 Kg/Dekar |
| Muş | wheat | 2025 | 242.545 | Buğday. Durum Buğdayı Hariç: 159 Kg/Dekar |
| Muş | maize | 2024 | 1.443 | Mısır: 1026 Kg/Dekar |
| Nevşehir | wheat | 2025 | 149.477 | Buğday. Durum Buğdayı Hariç: 170 Kg/Dekar |
| Nevşehir | maize | 2025 | 519 | Mısır: 449 Kg/Dekar |
| Niğde | wheat | 2025 | 170.116 | Buğday. Durum Buğdayı Hariç: 288 Kg/Dekar |
| Niğde | maize | 2025 | 1.382 | Mısır: 1106 Kg/Dekar |
| Ordu | wheat | 2025 | 5.305 | Buğday. Durum Buğdayı Hariç: 126 Kg/Dekar |
| Ordu | maize | 2025 | 9.631 | Mısır: 164 Kg/Dekar |
| Rize | maize | 2025 | 254 | Mısır: 143 Kg/Dekar |
| Sakarya | wheat | 2025 | 22.216 | Buğday. Durum Buğdayı Hariç: 274 Kg/Dekar |
| Sakarya | maize | 2025 | 141.251 | Mısır: 520 Kg/Dekar |
| Samsun | wheat | 2025 | 304.535 | Buğday. Durum Buğdayı Hariç: 327 Kg/Dekar |
| Samsun | maize | 2025 | 28.664 | Mısır: 375 Kg/Dekar |
| Siirt | wheat | 2025 | 52.076 | Buğday. Durum Buğdayı Hariç: 276 Kg/Dekar |
| Siirt | maize | 2025 | 12.986 | Mısır: 1367 Kg/Dekar |
| Sinop | wheat | 2025 | 44.077 | Buğday. Durum Buğdayı Hariç: 278 Kg/Dekar |
| Sinop | maize | 2025 | 4.935 | Mısır: 243 Kg/Dekar |
| Sivas | wheat | 2025 | 519.258 | Buğday. Durum Buğdayı Hariç: 193 Kg/Dekar |
| Sivas | maize | 2025 | 1.832 | Mısır: 770 Kg/Dekar |
| Tekirdağ | wheat | 2025 | 665.016 | Buğday. Durum Buğdayı Hariç: 347 Kg/Dekar |
| Tekirdağ | maize | 2025 | 520 | Mısır: 655 Kg/Dekar |
| Tokat | wheat | 2025 | 346.252 | Buğday. Durum Buğdayı Hariç: 240 Kg/Dekar |
| Tokat | maize | 2025 | 140.083 | Mısır: 1044 Kg/Dekar |
| Trabzon | maize | 2025 | 10.944 | Mısır: 151 Kg/Dekar |
| Tunceli | wheat | 2025 | 25.664 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |
| Tunceli | maize | 2004 | 3 | Mısır: 150 Kg/Dekar |
| Şanlıurfa | wheat | 2025 | 519.328 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |
| Şanlıurfa | maize | 2025 | 1.108.056 | Mısır: 816 Kg/Dekar |
| Uşak | wheat | 2025 | 29.385 | Buğday. Durum Buğdayı Hariç: 232 Kg/Dekar |
| Uşak | maize | 2025 | 1.321 | Mısır: 738 Kg/Dekar |
| Van | wheat | 2025 | 83.228 | Buğday. Durum Buğdayı Hariç: 142 Kg/Dekar |
| Van | maize | 2025 | 139 | Mısır: 695 Kg/Dekar |
| Yozgat | wheat | 2025 | 329.214 | Buğday. Durum Buğdayı Hariç: 172 Kg/Dekar |
| Yozgat | maize | 2025 | 57 | Mısır: 216 Kg/Dekar |
| Zonguldak | wheat | 2025 | 866 | Buğday. Durum Buğdayı Hariç: 94 Kg/Dekar |
| Zonguldak | maize | 2025 | 1.304 | Mısır: 201 Kg/Dekar |
| Aksaray | wheat | 2025 | 205.887 | Buğday. Durum Buğdayı Hariç: 341 Kg/Dekar |
| Aksaray | maize | 2025 | 167.297 | Mısır: 930 Kg/Dekar |
| Bayburt | wheat | 2025 | 48.762 | Buğday. Durum Buğdayı Hariç: 201 Kg/Dekar |
| Bayburt | maize | 2017 | 0 | Mısır: 0 Kg/Dekar |
| Karaman | wheat | 2025 | 57.394 | Buğday. Durum Buğdayı Hariç: 152 Kg/Dekar |
| Karaman | maize | 2025 | 417.423 | Mısır: 1131 Kg/Dekar |
| Kırıkkale | wheat | 2025 | 191.141 | Buğday. Durum Buğdayı Hariç: 153 Kg/Dekar |
| Kırıkkale | maize | 2025 | 14.793 | Mısır: 857 Kg/Dekar |
| Batman | wheat | 2025 | 70.284 | Buğday. Durum Buğdayı Hariç: 233 Kg/Dekar |
| Batman | maize | 2025 | 74.018 | Mısır: 1291 Kg/Dekar |
| Şırnak | wheat | 2025 | 49.221 | Buğday. Durum Buğdayı Hariç: 227 Kg/Dekar |
| Şırnak | maize | 2025 | 39.689 | Mısır: 915 Kg/Dekar |
| Bartın | wheat | 2025 | 4.113 | Buğday. Durum Buğdayı Hariç: 187 Kg/Dekar |
| Bartın | maize | 2025 | 5.259 | Mısır: 240 Kg/Dekar |
| Ardahan | wheat | 2025 | 26.903 | Buğday. Durum Buğdayı Hariç: 130 Kg/Dekar |
| Ardahan | maize | 2025 | 2 | Mısır: 67 Kg/Dekar |
| Iğdır | wheat | 2025 | 56.891 | Buğday. Durum Buğdayı Hariç: 388 Kg/Dekar |
| Iğdır | maize | 2025 | 47.738 | Mısır: 1030 Kg/Dekar |
| Yalova | wheat | 2025 | 5.639 | Buğday. Durum Buğdayı Hariç: 358 Kg/Dekar |
| Yalova | maize | 2025 | 25 | Mısır: 130 Kg/Dekar |
| Karabük | wheat | 2025 | 28.632 | Buğday. Durum Buğdayı Hariç: 230 Kg/Dekar |
| Karabük | maize | 2025 | 140 | Mısır: 194 Kg/Dekar |
| Kilis | wheat | 2025 | 11.264 | Buğday. Durum Buğdayı Hariç: 92 Kg/Dekar |
| Kilis | maize | 2025 | 3.645 | Mısır: 656 Kg/Dekar |
| Osmaniye | wheat | 2025 | 74.638 | Buğday. Durum Buğdayı Hariç: 207 Kg/Dekar |
| Osmaniye | maize | 2025 | 385.722 | Mısır: 1056 Kg/Dekar |
| Düzce | wheat | 2025 | 1.145 | Buğday. Durum Buğdayı Hariç: 147 Kg/Dekar |
| Düzce | maize | 2025 | 19.378 | Mısır: 415 Kg/Dekar |

## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)

- Adana / maize: ekim 11-03, son don en geç 11/04 → bazi_yillarda_sonrasinda_don
- Adıyaman / maize: ekim 21-04, son don en geç 12/04 → hic_bir_yil_sonrasinda_don_yok
- Afyonkarahisar / maize: ekim 01-05, son don en geç 09/05 → bazi_yillarda_sonrasinda_don
- Ağrı / maize: ekim 11-05, son don en geç 16/06 → bazi_yillarda_sonrasinda_don
- Amasya / maize: ekim 11-05, son don en geç 02/05 → hic_bir_yil_sonrasinda_don_yok
- Ankara / maize: ekim 01-05, son don en geç 01/05 → bazi_yillarda_sonrasinda_don
- Antalya / maize: ekim 01-04, son don en geç 15/03 → hic_bir_yil_sonrasinda_don_yok
- Artvin / maize: ekim 11-05, son don en geç 02/05 → hic_bir_yil_sonrasinda_don_yok
- Aydın / maize: ekim 01-04, son don en geç 10/04 → bazi_yillarda_sonrasinda_don
- Balıkesir / maize: ekim 01-05, son don en geç 26/04 → hic_bir_yil_sonrasinda_don_yok
- Bilecik / maize: ekim 21-04, son don en geç 29/04 → bazi_yillarda_sonrasinda_don
- Bingöl / maize: ekim 01-05, son don en geç 27/04 → hic_bir_yil_sonrasinda_don_yok
- Bitlis / maize: ekim 01-05, son don en geç 03/05 → bazi_yillarda_sonrasinda_don
- Bolu / maize: ekim 11-05, son don en geç 20/05 → bazi_yillarda_sonrasinda_don
- Burdur / maize: ekim 21-04, son don en geç 05/05 → bazi_yillarda_sonrasinda_don
- Bursa / maize: ekim 01-05, son don en geç 25/04 → hic_bir_yil_sonrasinda_don_yok
- Çanakkale / maize: ekim 01-05, son don en geç 10/04 → hic_bir_yil_sonrasinda_don_yok
- Çankırı / maize: ekim 11-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Çorum / maize: ekim 01-05, son don en geç 23/05 → bazi_yillarda_sonrasinda_don
- Denizli / maize: ekim 21-04, son don en geç 11/04 → hic_bir_yil_sonrasinda_don_yok
- Diyarbakır / maize: ekim 11-04, son don en geç 24/04 → bazi_yillarda_sonrasinda_don
- Edirne / maize: ekim 01-05, son don en geç 10/04 → hic_bir_yil_sonrasinda_don_yok
- Elazığ / maize: ekim 21-04, son don en geç 06/05 → bazi_yillarda_sonrasinda_don
- Erzincan / maize: ekim 11-05, son don en geç 06/05 → hic_bir_yil_sonrasinda_don_yok
- Erzurum / maize: ekim 11-05, son don en geç 22/06 → bazi_yillarda_sonrasinda_don
- Eskişehir / maize: ekim 01-05, son don en geç 23/05 → bazi_yillarda_sonrasinda_don
- Gaziantep / maize: ekim 11-04, son don en geç 12/04 → bazi_yillarda_sonrasinda_don
- Giresun / maize: ekim 01-05, son don en geç 23/03 → hic_bir_yil_sonrasinda_don_yok
- Gümüşhane / maize: ekim 01-05, son don en geç 25/05 → bazi_yillarda_sonrasinda_don
- Hakkari / maize: ekim 01-05, son don en geç 13/05 → bazi_yillarda_sonrasinda_don
- Hatay / maize: ekim 01-04, son don en geç 20/03 → hic_bir_yil_sonrasinda_don_yok
- Isparta / maize: ekim 21-04, son don en geç 03/05 → bazi_yillarda_sonrasinda_don
- Mersin / maize: ekim 01-04, son don en geç 03/03 → hic_bir_yil_sonrasinda_don_yok
- İstanbul / maize: ekim 01-05, son don en geç 24/03 → hic_bir_yil_sonrasinda_don_yok
- İzmir / maize: ekim 01-04, son don en geç 17/03 → hic_bir_yil_sonrasinda_don_yok
- Kars / maize: ekim 11-05, son don en geç 11/06 → bazi_yillarda_sonrasinda_don
- Kastamonu / maize: ekim 11-05, son don en geç 20/05 → bazi_yillarda_sonrasinda_don
- Kayseri / maize: ekim 01-05, son don en geç 15/06 → bazi_yillarda_sonrasinda_don
- Kırklareli / maize: ekim 01-05, son don en geç 18/04 → hic_bir_yil_sonrasinda_don_yok
- Kırşehir / maize: ekim 01-05, son don en geç 16/05 → bazi_yillarda_sonrasinda_don
- Kocaeli / maize: ekim 01-05, son don en geç 10/04 → hic_bir_yil_sonrasinda_don_yok
- Konya / maize: ekim 01-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Kütahya / maize: ekim 21-04, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Malatya / maize: ekim 21-04, son don en geç 23/04 → bazi_yillarda_sonrasinda_don
- Manisa / maize: ekim 21-04, son don en geç 11/04 → hic_bir_yil_sonrasinda_don_yok
- Kahramanmaraş / maize: ekim 11-04, son don en geç 12/04 → bazi_yillarda_sonrasinda_don
- Mardin / maize: ekim 11-04, son don en geç 20/04 → bazi_yillarda_sonrasinda_don
- Muğla / maize: ekim 01-04, son don en geç 17/04 → bazi_yillarda_sonrasinda_don
- Muş / maize: ekim 11-05, son don en geç 07/05 → hic_bir_yil_sonrasinda_don_yok
- Nevşehir / maize: ekim 01-05, son don en geç 16/05 → bazi_yillarda_sonrasinda_don
- Niğde / maize: ekim 01-05, son don en geç 05/05 → bazi_yillarda_sonrasinda_don
- Ordu / maize: ekim 11-05, son don en geç 27/03 → hic_bir_yil_sonrasinda_don_yok
- Rize / maize: ekim 11-05, son don en geç 05/04 → hic_bir_yil_sonrasinda_don_yok
- Sakarya / maize: ekim 01-05, son don en geç 21/04 → hic_bir_yil_sonrasinda_don_yok
- Samsun / maize: ekim 11-05, son don en geç 11/04 → hic_bir_yil_sonrasinda_don_yok
- Siirt / maize: ekim 11-04, son don en geç 17/04 → bazi_yillarda_sonrasinda_don
- Sinop / maize: ekim 11-05, son don en geç 28/03 → hic_bir_yil_sonrasinda_don_yok
- Sivas / maize: ekim 01-05, son don en geç 20/05 → bazi_yillarda_sonrasinda_don
- Tekirdağ / maize: ekim 01-05, son don en geç 10/04 → hic_bir_yil_sonrasinda_don_yok
- Tokat / maize: ekim 11-05, son don en geç 09/05 → hic_bir_yil_sonrasinda_don_yok
- Trabzon / maize: ekim 11-05, son don en geç 05/04 → hic_bir_yil_sonrasinda_don_yok
- Tunceli / maize: ekim 01-05, son don en geç 27/04 → hic_bir_yil_sonrasinda_don_yok
- Şanlıurfa / maize: ekim 01-04, son don en geç 05/04 → bazi_yillarda_sonrasinda_don
- Uşak / maize: ekim 21-04, son don en geç 14/05 → bazi_yillarda_sonrasinda_don
- Van / maize: ekim 01-05, son don en geç 03/05 → bazi_yillarda_sonrasinda_don
- Yozgat / maize: ekim 01-05, son don en geç 20/05 → bazi_yillarda_sonrasinda_don
- Zonguldak / maize: ekim 11-05, son don en geç 10/04 → hic_bir_yil_sonrasinda_don_yok
- Aksaray / maize: ekim 01-05, son don en geç 04/05 → bazi_yillarda_sonrasinda_don
- Bayburt / maize: ekim 11-05, son don en geç 15/06 → bazi_yillarda_sonrasinda_don
- Karaman / maize: ekim 01-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Kırıkkale / maize: ekim 01-05, son don en geç 28/04 → hic_bir_yil_sonrasinda_don_yok
- Batman / maize: ekim 11-04, son don en geç 21/04 → bazi_yillarda_sonrasinda_don
- Şırnak / maize: ekim 01-04, son don en geç 19/04 → bazi_yillarda_sonrasinda_don
- Bartın / maize: ekim 11-05, son don en geç 15/05 → bazi_yillarda_sonrasinda_don
- Ardahan / maize: ekim 11-05, son don en geç 25/06 → bazi_yillarda_sonrasinda_don
- Iğdır / maize: ekim 01-05, son don en geç 25/04 → hic_bir_yil_sonrasinda_don_yok
- Yalova / maize: ekim 01-05, son don en geç 25/04 → hic_bir_yil_sonrasinda_don_yok
- Karabük / maize: ekim 11-05, son don en geç 27/04 → hic_bir_yil_sonrasinda_don_yok
- Kilis / maize: ekim 11-04, son don en geç 12/04 → bazi_yillarda_sonrasinda_don
- Osmaniye / maize: ekim 01-04, son don en geç 18/03 → hic_bir_yil_sonrasinda_don_yok
- Düzce / maize: ekim 01-05, son don en geç 25/04 → hic_bir_yil_sonrasinda_don_yok

## Su

| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |
|---|---|---|---|---|
| Adana | 1350.0 | 2015-2025 | buğday: 410; mısır (dane): 628; mısır (silajlık): 358 | 0.98 (2024) |
| Adıyaman | 1425.0 | 2015-2025 | buğday: 411; mısır (dane): 885; mısır (silajlık): 482 | 0.5 (2024) |
| Afyonkarahisar | 1171.0 | 2015-2025 | buğday: 499; mısır (dane): 638; mısır (silajlık): 439 | 0.46 (2024) |
| Ağrı | 1031.0 | 2015-2025 | buğday: 476; mısır (dane): 570; mısır (silajlık): 528 | 0.26 (2024) |
| Amasya | 1046.0 | 2015-2025 | buğday: 523; mısır (dane): 572; mısır (silajlık): 527 | 0.7522 (2024) |
| Ankara | 1192.0 | 2015-2025 | buğday: 492; mısır (dane): 582; mısır (silajlık): 540 | 0.44 (2024) |
| Antalya | 1237.0 | 2015-2025 | buğday: 455; mısır (dane): 737; mısır (silajlık): 435 | 0.5455 (2024) |
| Artvin | 842.0 | 2015-2025 | — | — (—) |
| Aydın | 1358.0 | 2015-2025 | buğday: 418; mısır (dane): 704; mısır (silajlık): 591 | 0.95 (2024) |
| Balıkesir | 1163.0 | 2015-2025 | buğday: 407; mısır (dane): 686; mısır (silajlık): 592 | 0.7109 (2024) |
| Bilecik | 1012.0 | 2015-2025 | buğday: 487; mısır (dane): 594; mısır (silajlık): 514 | 0.4405 (2024) |
| Bingöl | 1073.0 | 2015-2025 | buğday: 722; mısır (dane): 683; mısır (silajlık): 638 | 0.36 (2024) |
| Bitlis | 1078.0 | 2015-2025 | buğday: 686; mısır (dane): 623; mısır (silajlık): 543 | 0.09 (2024) |
| Bolu | 915.0 | 2015-2025 | mısır (dane): 472; mısır (silajlık): 433 | 0.27 (2024) |
| Burdur | 1203.0 | 2015-2025 | buğday: 535; mısır (dane): 673; mısır (silajlık): 580 | 0.55 (2024) |
| Bursa | 1085.0 | 2015-2025 | — | 0.77 (2024) |
| Çanakkale | 1209.0 | 2015-2025 | buğday: 412; mısır (dane): 650; mısır (silajlık): 562 | 0.65 (2024) |
| Çankırı | 1077.0 | 2015-2025 | buğday: 457; mısır (dane): 564; mısır (silajlık): 519 | 0.6 (2024) |
| Çorum | 1120.0 | 2015-2025 | buğday: 443; mısır (dane): 555; mısır (silajlık): 512 | 0.68 (2024) |
| Denizli | 1239.0 | 2015-2025 | buğday: 446; mısır (dane): 673; mısır (silajlık): 566 | 0.5909 (2024) |
| Diyarbakır | 1395.0 | 2015-2025 | buğday: 391; mısır (dane): 1046; mısır (silajlık): 811 | 0.61 (2024) |
| Edirne | 1201.0 | 2015-2025 | buğday: 478; mısır (dane): 621; mısır (silajlık): 540 | 0.69 (2024) |
| Elazığ | 1277.0 | 2015-2025 | buğday: 574; mısır (dane): 823; mısır (silajlık): 704 | 0.24 (2024) |
| Erzincan | 1068.0 | 2015-2025 | buğday: 741; mısır (dane): 632; mısır (silajlık): 549 | 0.532 (2024) |
| Erzurum | 1000.0 | 2015-2025 | buğday: 447; mısır (dane): 509; mısır (silajlık): 470 | 0.53 (2024) |
| Eskişehir | 1170.0 | 2015-2025 | buğday: 516; mısır (dane): 683; mısır (silajlık): 587 | 0.72 (2024) |
| Gaziantep | 1599.0 | 2015-2025 | buğday: 357; mısır (dane): 443; mısır (silajlık): 418 | 0.83 (2024) |
| Giresun | 995.0 | 2015-2025 | buğday: 424; mısır (dane): 520 | 0.08 (2024) |
| Gümüşhane | 979.0 | 2015-2025 | buğday: 613; mısır (dane): 561; mısır (silajlık): 506 | 0.15 (2024) |
| Hakkari | 1029.0 | 2015-2025 | buğday: 651; mısır (dane): 647; mısır (silajlık): 584 | — (—) |
| Hatay | 1462.0 | 2015-2025 | buğday: 420; mısır (dane): 600; mısır (silajlık): 365 | 0.71 (2024) |
| Isparta | 1116.0 | 2015-2025 | buğday: 539; mısır (dane): 676; mısır (silajlık): 468 | 0.3625 (2024) |
| Mersin | 1316.0 | 2015-2025 | buğday: 512; mısır (dane): 850; mısır (silajlık): 514 | 0.76 (2024) |
| İstanbul | 1115.0 | 2015-2025 | mısır (dane): 557 | — (—) |
| İzmir | 1358.0 | 2015-2025 | buğday: 407; mısır (dane): 714; mısır (silajlık): 599 | 0.76 (2024) |
| Kars | 957.0 | 2015-2025 | buğday: 596; mısır (dane): 547; mısır (silajlık): 481 | 0.63 (2024) |
| Kastamonu | 946.0 | 2015-2025 | buğday: 419; mısır (dane): 481; mısır (silajlık): 446 | 0.45 (2024) |
| Kayseri | 1139.0 | 2015-2025 | buğday: 479; mısır (dane): 681; mısır (silajlık): 585 | 0.81 (2024) |
| Kırklareli | 1124.0 | 2015-2025 | buğday: 468; mısır (dane): 571; mısır (silajlık): 496 | 0.29 (2024) |
| Kırşehir | 1209.0 | 2015-2025 | buğday: 517; mısır (dane): 688; mısır (silajlık): 630 | 0.47 (2024) |
| Kocaeli | 996.0 | 2015-2025 | mısır (dane): 501; mısır (silajlık): 437 | 0.42 (2024) |
| Konya | 1291.0 | 2015-2025 | buğday: 518; mısır (dane): 692; mısır (silajlık): 597 | 0.56 (2024) |
| Kütahya | 1128.0 | 2015-2025 | buğday: 483; mısır (dane): 596; mısır (silajlık): 517 | 0.33 (2024) |
| Malatya | 1290.0 | 2015-2025 | buğday: 569; mısır (dane): 782; mısır (silajlık): 671 | 0.72 (2024) |
| Manisa | 1289.0 | 2015-2025 | buğday: 493; mısır (dane): 803; mısır (silajlık): 651 | 0.87 (2024) |
| Kahramanmaraş | 1245.0 | 2015-2025 | buğday: 386; mısır (dane): 792; mısır (silajlık): 671 | 0.86 (2024) |
| Mardin | 1563.0 | 2015-2025 | buğday: 494; mısır (dane): 1114; mısır (silajlık): 869 | 0.27 (2024) |
| Muğla | 1273.0 | 2015-2025 | buğday: 411; mısır (dane): 664; mısır (silajlık): 559 | 0.4824 (2024) |
| Muş | 1089.0 | 2015-2025 | buğday: 702; mısır (dane): 609; mısır (silajlık): 567 | 0.37 (2024) |
| Nevşehir | 1232.0 | 2015-2025 | buğday: 517; mısır (dane): 600; mısır (silajlık): 548 | 0.38 (2024) |
| Niğde | 1188.0 | 2015-2025 | buğday: 570; mısır (dane): 724 | 0.54 (2024) |
| Ordu | 824.0 | 2015-2025 | mısır (dane): 442 | — (—) |
| Rize | 772.0 | 2015-2025 | mısır (dane): 435 | — (—) |
| Sakarya | 963.0 | 2015-2025 | mısır (dane): 503; mısır (silajlık): 428 | 0.53 (2024) |
| Samsun | 998.0 | 2015-2025 | buğday: 383; mısır (dane): 475; mısır (silajlık): 431 | 0.66 (2024) |
| Siirt | 1245.0 | 2015-2025 | buğday: 590; mısır (dane): 835; mısır (silajlık): 715 | — (—) |
| Sinop | 974.0 | 2015-2025 | buğday: 386; mısır (dane): 474; mısır (silajlık): 428 | 0.38 (2024) |
| Sivas | 1097.0 | 2015-2025 | buğday: 457; mısır (dane): 573; mısır (silajlık): 499 | 0.5 (2024) |
| Tekirdağ | 1162.0 | 2015-2025 | buğday: 429; mısır (dane): 538; mısır (silajlık): 467 | 0.28 (2024) |
| Tokat | 1017.0 | 2015-2025 | buğday: 525; mısır (dane): 563; mısır (silajlık): 512 | 0.62 (2024) |
| Trabzon | 741.0 | 2015-2025 | mısır (dane): 438; mısır (silajlık): 390 | — (—) |
| Tunceli | 1175.0 | 2015-2025 | buğday: 695; mısır (silajlık): 604 | 0.56 (2024) |
| Şanlıurfa | 1648.0 | 2015-2025 | buğday: 363; mısır (dane): 919; mısır (silajlık): 769 | 1.0091 (2024) |
| Uşak | 1296.0 | 2015-2025 | buğday: 501; mısır (silajlık): 559 | 0.29 (2024) |
| Van | 1074.0 | 2015-2025 | buğday: 818; mısır (dane): 698; mısır (silajlık): 595 | 0.23 (2024) |
| Yozgat | 1202.0 | 2015-2025 | buğday: 456; mısır (dane): 537; mısır (silajlık): 498 | 0.29 (2024) |
| Zonguldak | 938.0 | 2015-2025 | buğday: 509; mısır (dane): 460; mısır (silajlık): 422 | — (—) |
| Aksaray | 1307.0 | 2015-2025 | buğday: 579; mısır (dane): 755; mısır (silajlık): 649 | 0.69 (2024) |
| Bayburt | 974.0 | 2015-2025 | buğday: 605; mısır (dane): 570; mısır (silajlık): 527 | 0.28 (2024) |
| Karaman | 1303.0 | 2015-2025 | buğday: 571; mısır (dane): 719; mısır (silajlık): 618 | 0.44 (2024) |
| Kırıkkale | 1216.0 | 2015-2025 | mısır (dane): 642; mısır (silajlık): 596 | 0.48 (2024) |
| Batman | 1301.0 | 2015-2025 | buğday: 365; mısır (dane): 839; mısır (silajlık): 663 | 0.8 (2024) |
| Şırnak | 1427.0 | 2015-2025 | buğday: 429; mısır (dane): 933; mısır (silajlık): 737 | 0.49 (2024) |
| Bartın | 934.0 | 2015-2025 | buğday: 429; mısır (dane): 446; mısır (silajlık): 414 | — (—) |
| Ardahan | 825.0 | 2015-2025 | buğday: 569; mısır (dane): 511; mısır (silajlık): 456 | — (—) |
| Iğdır | 1192.0 | 2015-2025 | buğday: 524; mısır (dane): 631; mısır (silajlık): 562 | 0.72 (2024) |
| Yalova | 1042.0 | 2015-2025 | buğday: 443; mısır (dane): 453; mısır (silajlık): 395 | 0.37 (2024) |
| Karabük | 895.0 | 2015-2025 | buğday: 488; mısır (dane): 532; mısır (silajlık): 487 | 0.12 (2024) |
| Kilis | 1603.0 | 2015-2025 | buğday: 466; mısır (dane): 569; mısır (silajlık): 531 | 0.28 (2024) |
| Osmaniye | 1295.0 | 2015-2025 | buğday: 422; mısır (dane): 680 | 0.66 (2024) |
| Düzce | 874.0 | 2015-2025 | buğday: 435; mısır (dane): 447; mısır (silajlık): 421 | 0.13 (2024) |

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
- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Adıyaman / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Adıyaman / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Afyonkarahisar / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Afyonkarahisar / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Aksaray / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Aksaray / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Amasya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Amasya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ankara / maize: işlem görmüş fiyat 2; hal bülteninde yok; STANDART DIŞI MISIR 11.15–13.87 kanit_gerekli (birim: kanit_gerekli, 2026-12-02); STANDART DIŞI MISIR 12.01–13.06 kanit_gerekli (birim: kanit_gerekli, 2026-12-10)
- Ankara / wheat: işlem görmüş fiyat 8; hal bülteninde yok; DÜŞÜK VASIFLI BEYAZ EKMEKLİK BUĞDAY 17.47–17.47 kanit_gerekli (birim: kanit_gerekli, 2026-12-02); DÜŞÜK VASIFLI KIRMIZI EKMEKLİK BUĞDAY 16.41–21.87 kanit_gerekli (birim: kanit_gerekli, 2026-12-02); KIRMIZI EKMEKLİK BUĞDAY (2.DERECE) 20.51–21.52 kanit_gerekli (birim: kanit_gerekli, 2026-12-02)
- Antalya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Antalya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ardahan / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Ardahan / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Artvin / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Artvin / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Aydın / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Aydın / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ağrı / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Balıkesir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Balıkesir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bartın / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bartın / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Batman / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Batman / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bayburt / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bilecik / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bilecik / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bingöl / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bitlis / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bitlis / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bolu / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bolu / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Burdur / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Burdur / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Bursa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Bursa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Denizli / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Denizli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Diyarbakır / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Diyarbakır / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Düzce / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Düzce / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Edirne / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Edirne / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Elazığ / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzincan / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Erzurum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Eskişehir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Eskişehir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Gaziantep / maize: işlem görmüş fiyat 2; hal bülteninde yok; MISIR (1. GRUP - NATUREL) 14.6–14.8 kanit_gerekli (birim: kanit_gerekli, 2026-12-10); MISIR (3. GRUP - RUTUBETLİ) 13.8–14.0 kanit_gerekli (birim: kanit_gerekli, 2026-12-10)
- Gaziantep / wheat: işlem görmüş fiyat 7; hal bülteninde yok; EKMEKLİK BUĞDAY (1. GRUP) 19.0–19.5 kanit_gerekli (birim: kanit_gerekli, 2026-12-10); EKMEKLİK BUĞDAY (2. GRUP) 18.6–18.8 kanit_gerekli (birim: kanit_gerekli, 2026-12-10); EKMEKLİK BUĞDAY (3. GRUP) 17.2–17.5 kanit_gerekli (birim: kanit_gerekli, 2026-12-10)
- Giresun / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Giresun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Gümüşhane / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Gümüşhane / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Hakkari / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Hakkari / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Hatay / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Hatay / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Isparta / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Isparta / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Iğdır / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Iğdır / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kahramanmaraş / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kahramanmaraş / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Karabük / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Karabük / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Karaman / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Karaman / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kars / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kastamonu / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kastamonu / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kayseri / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kayseri / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kilis / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kilis / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kocaeli / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kocaeli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kütahya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kütahya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kırklareli / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kırklareli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kırıkkale / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kırıkkale / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Kırşehir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Kırşehir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Malatya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Malatya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Manisa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Manisa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Mardin / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Mardin / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Mersin / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Muğla / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Muğla / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Muş / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Nevşehir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Nevşehir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Niğde / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Niğde / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Ordu / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Ordu / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Osmaniye / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Osmaniye / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Rize / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Sakarya / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Sakarya / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Samsun / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Siirt / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Siirt / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Sinop / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Sinop / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Sivas / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Sivas / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Tekirdağ / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Tekirdağ / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Tokat / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Tokat / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Trabzon / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Tunceli / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Uşak / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Uşak / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Van / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Van / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Yalova / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Yalova / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Yozgat / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Yozgat / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Zonguldak / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Zonguldak / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Çanakkale / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Çanakkale / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Çankırı / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Çorum / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Çorum / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İstanbul / maize: işlem görmüş fiyat 0; hal bülteninde yok
- İstanbul / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / maize: işlem görmüş fiyat 0; hal bülteninde yok
- İzmir / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Şanlıurfa / wheat: işlem görmüş fiyat 0; hal bülteninde yok
- Şırnak / maize: işlem görmüş fiyat 0; hal bülteninde yok
- Şırnak / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (1543)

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
- su / maize / Artvin: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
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
- su / maize / Bursa: TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok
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
- uretim / maize / Kars: MEDAS'ta kayıt yok
- uretim / wheat / Rize: MEDAS'ta kayıt yok
- uretim / wheat / Trabzon: MEDAS'ta kayıt yok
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
- ekonomi / wheat / Adıyaman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adıyaman: Kira: fiyat başka bir ile ait
- ekonomi / maize / Adıyaman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adıyaman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adıyaman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adıyaman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adıyaman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adıyaman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Adıyaman: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Afyonkarahisar: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Afyonkarahisar: Kira: fiyat başka bir ile ait
- ekonomi / maize / Afyonkarahisar: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Afyonkarahisar: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Afyonkarahisar: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Afyonkarahisar: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Afyonkarahisar: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Afyonkarahisar: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Afyonkarahisar: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Ağrı: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ağrı: Kira: fiyat başka bir ile ait
- ekonomi / maize / Ağrı: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ağrı: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ağrı: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ağrı: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ağrı: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ağrı: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ağrı: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Amasya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Amasya: Kira: fiyat başka bir ile ait
- ekonomi / maize / Amasya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Amasya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Amasya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Amasya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Amasya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Amasya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Amasya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Ankara: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ankara: Kira: fiyat başka bir ile ait
- ekonomi / maize / Ankara: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ankara: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ankara: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ankara: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ankara: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ankara: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ankara: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Antalya: Kira: fiyat başka bir ile ait
- ekonomi / maize / Antalya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Antalya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Artvin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Artvin: Kira: fiyat başka bir ile ait
- ekonomi / maize / Artvin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Artvin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Artvin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Artvin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Artvin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Artvin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Artvin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Aydın: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aydın: Kira: fiyat başka bir ile ait
- ekonomi / maize / Aydın: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aydın: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aydın: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aydın: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aydın: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aydın: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aydın: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Balıkesir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Balıkesir: Kira: fiyat başka bir ile ait
- ekonomi / maize / Balıkesir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Balıkesir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Balıkesir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Balıkesir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Balıkesir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Balıkesir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Balıkesir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bilecik: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bilecik: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bilecik: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bilecik: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bilecik: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bilecik: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bilecik: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bilecik: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bilecik: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bingöl: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bingöl: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bingöl: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bingöl: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bingöl: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bingöl: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bingöl: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bingöl: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bingöl: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bitlis: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bitlis: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bitlis: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bitlis: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bitlis: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bitlis: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bitlis: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bitlis: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bitlis: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bolu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bolu: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bolu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bolu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bolu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bolu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bolu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bolu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bolu: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Burdur: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Burdur: Kira: fiyat başka bir ile ait
- ekonomi / maize / Burdur: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Burdur: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Burdur: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Burdur: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Burdur: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Burdur: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Burdur: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bursa: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bursa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bursa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Çanakkale: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çanakkale: Kira: fiyat başka bir ile ait
- ekonomi / maize / Çanakkale: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çanakkale: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çanakkale: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çanakkale: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çanakkale: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çanakkale: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çanakkale: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Çankırı: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çankırı: Kira: fiyat başka bir ile ait
- ekonomi / maize / Çankırı: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çankırı: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çankırı: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çankırı: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çankırı: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çankırı: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çankırı: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Çorum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Çorum: Kira: fiyat başka bir ile ait
- ekonomi / maize / Çorum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çorum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çorum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çorum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çorum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çorum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Çorum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Denizli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Denizli: Kira: fiyat başka bir ile ait
- ekonomi / maize / Denizli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Denizli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Denizli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Denizli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Denizli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Denizli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Denizli: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Diyarbakır: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Diyarbakır: Kira: fiyat başka bir ile ait
- ekonomi / maize / Diyarbakır: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Diyarbakır: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Diyarbakır: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Diyarbakır: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Diyarbakır: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Diyarbakır: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Diyarbakır: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Edirne: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Edirne: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Edirne: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Elazığ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Elazığ: Kira: fiyat başka bir ile ait
- ekonomi / maize / Elazığ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Elazığ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Elazığ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Elazığ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Elazığ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Elazığ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Elazığ: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Erzincan: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzincan: Kira: fiyat başka bir ile ait
- ekonomi / maize / Erzincan: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzincan: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzincan: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzincan: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzincan: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzincan: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzincan: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Erzurum: Kira: fiyat başka bir ile ait
- ekonomi / maize / Erzurum: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Erzurum: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Eskişehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Eskişehir: Kira: fiyat başka bir ile ait
- ekonomi / maize / Eskişehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Eskişehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Eskişehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Eskişehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Eskişehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Eskişehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Eskişehir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Gaziantep: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gaziantep: Kira: fiyat başka bir ile ait
- ekonomi / maize / Gaziantep: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gaziantep: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gaziantep: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gaziantep: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gaziantep: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gaziantep: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gaziantep: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Giresun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Giresun: Kira: fiyat başka bir ile ait
- ekonomi / maize / Giresun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Giresun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Giresun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Giresun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Giresun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Giresun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Giresun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Gümüşhane: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Gümüşhane: Kira: fiyat başka bir ile ait
- ekonomi / maize / Gümüşhane: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gümüşhane: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gümüşhane: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gümüşhane: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gümüşhane: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gümüşhane: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Gümüşhane: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hakkari: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hakkari: Kira: fiyat başka bir ile ait
- ekonomi / maize / Hakkari: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hakkari: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hakkari: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hakkari: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hakkari: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hakkari: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hakkari: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Mazot: miktarın dönemi belgede yok
- ekonomi / wheat / Hatay: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Tohum: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Hatay: Sulama: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Hatay: Kira: fiyat başka bir ile ait
- ekonomi / maize / Hatay: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hatay: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hatay: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hatay: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hatay: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hatay: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Hatay: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Isparta: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Isparta: Kira: fiyat başka bir ile ait
- ekonomi / maize / Isparta: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Isparta: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Isparta: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Isparta: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Isparta: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Isparta: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Isparta: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mersin: Kira: fiyat başka bir ile ait
- ekonomi / maize / Mersin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mersin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / İstanbul: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İstanbul: Kira: fiyat başka bir ile ait
- ekonomi / maize / İstanbul: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İstanbul: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İstanbul: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İstanbul: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İstanbul: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İstanbul: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İstanbul: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / İzmir: Kira: fiyat başka bir ile ait
- ekonomi / maize / İzmir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / İzmir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kars: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kars: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kars: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kars: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kars: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kars: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kars: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kars: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kars: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kastamonu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kastamonu: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kastamonu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kastamonu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kastamonu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kastamonu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kastamonu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kastamonu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kastamonu: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kayseri: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kayseri: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kayseri: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kayseri: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kayseri: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kayseri: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kayseri: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kayseri: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kayseri: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kırklareli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırklareli: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kırklareli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırklareli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırklareli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırklareli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırklareli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırklareli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırklareli: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kırşehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırşehir: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kırşehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırşehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırşehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırşehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırşehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırşehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırşehir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kocaeli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kocaeli: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kocaeli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kocaeli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kocaeli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kocaeli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kocaeli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kocaeli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kocaeli: Kira: kaynaklı fiyat bulunamadı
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
- ekonomi / wheat / Kütahya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kütahya: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kütahya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kütahya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kütahya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kütahya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kütahya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kütahya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kütahya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Malatya: Kira: fiyat başka bir ile ait
- ekonomi / maize / Malatya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Malatya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Manisa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Manisa: Kira: fiyat başka bir ile ait
- ekonomi / maize / Manisa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Manisa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Manisa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Manisa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Manisa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Manisa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Manisa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: Gübre: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: Mazot: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: İlaç: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kahramanmaraş: Tohum: miktarın dönemi belgede yok
- ekonomi / wheat / Kahramanmaraş: İşçilik: miktarın dönemi belgede yok
- ekonomi / wheat / Kahramanmaraş: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kahramanmaraş: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kahramanmaraş: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kahramanmaraş: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kahramanmaraş: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kahramanmaraş: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kahramanmaraş: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kahramanmaraş: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kahramanmaraş: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Mardin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Mardin: Kira: fiyat başka bir ile ait
- ekonomi / maize / Mardin: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mardin: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mardin: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mardin: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mardin: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mardin: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Mardin: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Muğla: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muğla: Kira: fiyat başka bir ile ait
- ekonomi / maize / Muğla: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muğla: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muğla: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muğla: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muğla: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muğla: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muğla: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Muş: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Muş: Kira: fiyat başka bir ile ait
- ekonomi / maize / Muş: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muş: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muş: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muş: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muş: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muş: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Muş: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Nevşehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Nevşehir: Kira: fiyat başka bir ile ait
- ekonomi / maize / Nevşehir: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Nevşehir: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Nevşehir: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Nevşehir: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Nevşehir: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Nevşehir: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Nevşehir: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Niğde: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Niğde: Kira: fiyat başka bir ile ait
- ekonomi / maize / Niğde: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Niğde: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Niğde: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Niğde: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Niğde: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Niğde: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Niğde: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Ordu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ordu: Kira: fiyat başka bir ile ait
- ekonomi / maize / Ordu: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ordu: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ordu: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ordu: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ordu: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ordu: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ordu: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Rize: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Rize: Kira: fiyat başka bir ile ait
- ekonomi / maize / Rize: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Rize: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Rize: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Rize: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Rize: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Rize: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Rize: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Sakarya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sakarya: Kira: fiyat başka bir ile ait
- ekonomi / maize / Sakarya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sakarya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sakarya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sakarya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sakarya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sakarya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sakarya: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Samsun: Kira: fiyat başka bir ile ait
- ekonomi / maize / Samsun: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Samsun: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Siirt: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Siirt: Kira: fiyat başka bir ile ait
- ekonomi / maize / Siirt: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Siirt: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Siirt: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Siirt: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Siirt: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Siirt: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Siirt: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Sinop: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sinop: Kira: fiyat başka bir ile ait
- ekonomi / maize / Sinop: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sinop: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sinop: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sinop: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sinop: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sinop: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sinop: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Sivas: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Sivas: Kira: fiyat başka bir ile ait
- ekonomi / maize / Sivas: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sivas: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sivas: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sivas: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sivas: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sivas: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Sivas: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Tekirdağ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tekirdağ: Kira: fiyat başka bir ile ait
- ekonomi / maize / Tekirdağ: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tekirdağ: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tekirdağ: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tekirdağ: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tekirdağ: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tekirdağ: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tekirdağ: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Tokat: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tokat: Kira: fiyat başka bir ile ait
- ekonomi / maize / Tokat: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tokat: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tokat: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tokat: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tokat: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tokat: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tokat: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Trabzon: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Trabzon: Kira: fiyat başka bir ile ait
- ekonomi / maize / Trabzon: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Trabzon: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Trabzon: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Trabzon: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Trabzon: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Trabzon: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Trabzon: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Tunceli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Tunceli: Kira: fiyat başka bir ile ait
- ekonomi / maize / Tunceli: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tunceli: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tunceli: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tunceli: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tunceli: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tunceli: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Tunceli: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şanlıurfa: Kira: fiyat başka bir ile ait
- ekonomi / maize / Şanlıurfa: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şanlıurfa: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Uşak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Uşak: Kira: fiyat başka bir ile ait
- ekonomi / maize / Uşak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Uşak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Uşak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Uşak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Uşak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Uşak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Uşak: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Van: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Van: Kira: fiyat başka bir ile ait
- ekonomi / maize / Van: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Van: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Van: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Van: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Van: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Van: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Van: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Yozgat: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yozgat: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yozgat: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yozgat: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Zonguldak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Zonguldak: Kira: fiyat başka bir ile ait
- ekonomi / maize / Zonguldak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Zonguldak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Zonguldak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Zonguldak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Zonguldak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Zonguldak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Zonguldak: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Aksaray: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Aksaray: Kira: fiyat başka bir ile ait
- ekonomi / maize / Aksaray: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aksaray: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aksaray: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aksaray: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aksaray: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aksaray: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Aksaray: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bayburt: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bayburt: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bayburt: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bayburt: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bayburt: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bayburt: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bayburt: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bayburt: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bayburt: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Karaman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karaman: Kira: fiyat başka bir ile ait
- ekonomi / maize / Karaman: Gübre: 2020 miktarı ile 2021 fiyatının yılı farklı; endeksleme kapalı (varsayılan)
- ekonomi / maize / Karaman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karaman: Tohum: kaynaklı fiyat bulunamadı
- ekonomi / maize / Karaman: İşçilik: fiyat başka bir ile ait
- ekonomi / maize / Karaman: Sulama: kaynaklı fiyat bulunamadı
- ekonomi / maize / Karaman: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kırıkkale: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kırıkkale: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kırıkkale: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırıkkale: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırıkkale: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırıkkale: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırıkkale: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırıkkale: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kırıkkale: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Batman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Batman: Kira: fiyat başka bir ile ait
- ekonomi / maize / Batman: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Batman: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Batman: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Batman: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Batman: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Batman: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Batman: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Şırnak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Şırnak: Kira: fiyat başka bir ile ait
- ekonomi / maize / Şırnak: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şırnak: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şırnak: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şırnak: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şırnak: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şırnak: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Şırnak: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Bartın: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Bartın: Kira: fiyat başka bir ile ait
- ekonomi / maize / Bartın: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bartın: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bartın: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bartın: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bartın: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bartın: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Bartın: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Ardahan: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Ardahan: Kira: fiyat başka bir ile ait
- ekonomi / maize / Ardahan: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ardahan: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ardahan: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ardahan: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ardahan: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ardahan: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Ardahan: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Iğdır: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Iğdır: Kira: fiyat başka bir ile ait
- ekonomi / maize / Iğdır: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Iğdır: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Iğdır: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Iğdır: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Iğdır: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Iğdır: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Iğdır: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Yalova: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Yalova: Kira: fiyat başka bir ile ait
- ekonomi / maize / Yalova: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yalova: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yalova: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yalova: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yalova: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yalova: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Yalova: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Karabük: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Karabük: Kira: fiyat başka bir ile ait
- ekonomi / maize / Karabük: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karabük: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karabük: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karabük: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karabük: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karabük: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Karabük: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Kilis: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Kilis: Kira: fiyat başka bir ile ait
- ekonomi / maize / Kilis: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kilis: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kilis: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kilis: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kilis: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kilis: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Kilis: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Osmaniye: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Osmaniye: Kira: fiyat başka bir ile ait
- ekonomi / maize / Osmaniye: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Osmaniye: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Osmaniye: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Osmaniye: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Osmaniye: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Osmaniye: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Osmaniye: Kira: kaynaklı fiyat bulunamadı
- ekonomi / wheat / Düzce: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Düzce: Kira: fiyat başka bir ile ait
- ekonomi / maize / Düzce: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Düzce: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Düzce: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Düzce: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Düzce: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Düzce: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / maize / Düzce: Kira: kaynaklı fiyat bulunamadı
- pazar / wheat / Adıyaman: işlem görmüş borsa fiyatı yok
- pazar / maize / Adıyaman: işlem görmüş borsa fiyatı yok
- pazar / wheat / Afyonkarahisar: işlem görmüş borsa fiyatı yok
- pazar / maize / Afyonkarahisar: işlem görmüş borsa fiyatı yok
- pazar / wheat / Ağrı: işlem görmüş borsa fiyatı yok
- pazar / maize / Ağrı: işlem görmüş borsa fiyatı yok
- pazar / wheat / Amasya: işlem görmüş borsa fiyatı yok
- pazar / maize / Amasya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Antalya: işlem görmüş borsa fiyatı yok
- pazar / maize / Antalya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Artvin: işlem görmüş borsa fiyatı yok
- pazar / maize / Artvin: işlem görmüş borsa fiyatı yok
- pazar / wheat / Aydın: işlem görmüş borsa fiyatı yok
- pazar / maize / Aydın: işlem görmüş borsa fiyatı yok
- pazar / wheat / Balıkesir: işlem görmüş borsa fiyatı yok
- pazar / maize / Balıkesir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bilecik: işlem görmüş borsa fiyatı yok
- pazar / maize / Bilecik: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bingöl: işlem görmüş borsa fiyatı yok
- pazar / maize / Bingöl: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bitlis: işlem görmüş borsa fiyatı yok
- pazar / maize / Bitlis: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bolu: işlem görmüş borsa fiyatı yok
- pazar / maize / Bolu: işlem görmüş borsa fiyatı yok
- pazar / wheat / Burdur: işlem görmüş borsa fiyatı yok
- pazar / maize / Burdur: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bursa: işlem görmüş borsa fiyatı yok
- pazar / maize / Bursa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Çanakkale: işlem görmüş borsa fiyatı yok
- pazar / maize / Çanakkale: işlem görmüş borsa fiyatı yok
- pazar / wheat / Çankırı: işlem görmüş borsa fiyatı yok
- pazar / maize / Çankırı: işlem görmüş borsa fiyatı yok
- pazar / wheat / Çorum: işlem görmüş borsa fiyatı yok
- pazar / maize / Çorum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Denizli: işlem görmüş borsa fiyatı yok
- pazar / maize / Denizli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Diyarbakır: işlem görmüş borsa fiyatı yok
- pazar / maize / Diyarbakır: işlem görmüş borsa fiyatı yok
- pazar / wheat / Edirne: işlem görmüş borsa fiyatı yok
- pazar / maize / Edirne: işlem görmüş borsa fiyatı yok
- pazar / wheat / Elazığ: işlem görmüş borsa fiyatı yok
- pazar / maize / Elazığ: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzincan: işlem görmüş borsa fiyatı yok
- pazar / maize / Erzincan: işlem görmüş borsa fiyatı yok
- pazar / wheat / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / maize / Erzurum: işlem görmüş borsa fiyatı yok
- pazar / wheat / Eskişehir: işlem görmüş borsa fiyatı yok
- pazar / maize / Eskişehir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Giresun: işlem görmüş borsa fiyatı yok
- pazar / maize / Giresun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Gümüşhane: işlem görmüş borsa fiyatı yok
- pazar / maize / Gümüşhane: işlem görmüş borsa fiyatı yok
- pazar / wheat / Hakkari: işlem görmüş borsa fiyatı yok
- pazar / maize / Hakkari: işlem görmüş borsa fiyatı yok
- pazar / wheat / Hatay: işlem görmüş borsa fiyatı yok
- pazar / maize / Hatay: işlem görmüş borsa fiyatı yok
- pazar / wheat / Isparta: işlem görmüş borsa fiyatı yok
- pazar / maize / Isparta: işlem görmüş borsa fiyatı yok
- pazar / wheat / Mersin: işlem görmüş borsa fiyatı yok
- pazar / maize / Mersin: işlem görmüş borsa fiyatı yok
- pazar / wheat / İstanbul: işlem görmüş borsa fiyatı yok
- pazar / maize / İstanbul: işlem görmüş borsa fiyatı yok
- pazar / wheat / İzmir: işlem görmüş borsa fiyatı yok
- pazar / maize / İzmir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kars: işlem görmüş borsa fiyatı yok
- pazar / maize / Kars: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kastamonu: işlem görmüş borsa fiyatı yok
- pazar / maize / Kastamonu: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kayseri: işlem görmüş borsa fiyatı yok
- pazar / maize / Kayseri: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kırklareli: işlem görmüş borsa fiyatı yok
- pazar / maize / Kırklareli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kırşehir: işlem görmüş borsa fiyatı yok
- pazar / maize / Kırşehir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kocaeli: işlem görmüş borsa fiyatı yok
- pazar / maize / Kocaeli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / maize / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kütahya: işlem görmüş borsa fiyatı yok
- pazar / maize / Kütahya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Malatya: işlem görmüş borsa fiyatı yok
- pazar / maize / Malatya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Manisa: işlem görmüş borsa fiyatı yok
- pazar / maize / Manisa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kahramanmaraş: işlem görmüş borsa fiyatı yok
- pazar / maize / Kahramanmaraş: işlem görmüş borsa fiyatı yok
- pazar / wheat / Mardin: işlem görmüş borsa fiyatı yok
- pazar / maize / Mardin: işlem görmüş borsa fiyatı yok
- pazar / wheat / Muğla: işlem görmüş borsa fiyatı yok
- pazar / maize / Muğla: işlem görmüş borsa fiyatı yok
- pazar / wheat / Muş: işlem görmüş borsa fiyatı yok
- pazar / maize / Muş: işlem görmüş borsa fiyatı yok
- pazar / wheat / Nevşehir: işlem görmüş borsa fiyatı yok
- pazar / maize / Nevşehir: işlem görmüş borsa fiyatı yok
- pazar / wheat / Niğde: işlem görmüş borsa fiyatı yok
- pazar / maize / Niğde: işlem görmüş borsa fiyatı yok
- pazar / wheat / Ordu: işlem görmüş borsa fiyatı yok
- pazar / maize / Ordu: işlem görmüş borsa fiyatı yok
- pazar / wheat / Rize: işlem görmüş borsa fiyatı yok
- pazar / maize / Rize: işlem görmüş borsa fiyatı yok
- pazar / wheat / Sakarya: işlem görmüş borsa fiyatı yok
- pazar / maize / Sakarya: işlem görmüş borsa fiyatı yok
- pazar / wheat / Samsun: işlem görmüş borsa fiyatı yok
- pazar / maize / Samsun: işlem görmüş borsa fiyatı yok
- pazar / wheat / Siirt: işlem görmüş borsa fiyatı yok
- pazar / maize / Siirt: işlem görmüş borsa fiyatı yok
- pazar / wheat / Sinop: işlem görmüş borsa fiyatı yok
- pazar / maize / Sinop: işlem görmüş borsa fiyatı yok
- pazar / wheat / Sivas: işlem görmüş borsa fiyatı yok
- pazar / maize / Sivas: işlem görmüş borsa fiyatı yok
- pazar / wheat / Tekirdağ: işlem görmüş borsa fiyatı yok
- pazar / maize / Tekirdağ: işlem görmüş borsa fiyatı yok
- pazar / wheat / Tokat: işlem görmüş borsa fiyatı yok
- pazar / maize / Tokat: işlem görmüş borsa fiyatı yok
- pazar / wheat / Trabzon: işlem görmüş borsa fiyatı yok
- pazar / maize / Trabzon: işlem görmüş borsa fiyatı yok
- pazar / wheat / Tunceli: işlem görmüş borsa fiyatı yok
- pazar / maize / Tunceli: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / maize / Şanlıurfa: işlem görmüş borsa fiyatı yok
- pazar / wheat / Uşak: işlem görmüş borsa fiyatı yok
- pazar / maize / Uşak: işlem görmüş borsa fiyatı yok
- pazar / wheat / Van: işlem görmüş borsa fiyatı yok
- pazar / maize / Van: işlem görmüş borsa fiyatı yok
- pazar / wheat / Yozgat: işlem görmüş borsa fiyatı yok
- pazar / maize / Yozgat: işlem görmüş borsa fiyatı yok
- pazar / wheat / Zonguldak: işlem görmüş borsa fiyatı yok
- pazar / maize / Zonguldak: işlem görmüş borsa fiyatı yok
- pazar / wheat / Aksaray: işlem görmüş borsa fiyatı yok
- pazar / maize / Aksaray: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bayburt: işlem görmüş borsa fiyatı yok
- pazar / maize / Bayburt: işlem görmüş borsa fiyatı yok
- pazar / wheat / Karaman: işlem görmüş borsa fiyatı yok
- pazar / maize / Karaman: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kırıkkale: işlem görmüş borsa fiyatı yok
- pazar / maize / Kırıkkale: işlem görmüş borsa fiyatı yok
- pazar / wheat / Batman: işlem görmüş borsa fiyatı yok
- pazar / maize / Batman: işlem görmüş borsa fiyatı yok
- pazar / wheat / Şırnak: işlem görmüş borsa fiyatı yok
- pazar / maize / Şırnak: işlem görmüş borsa fiyatı yok
- pazar / wheat / Bartın: işlem görmüş borsa fiyatı yok
- pazar / maize / Bartın: işlem görmüş borsa fiyatı yok
- pazar / wheat / Ardahan: işlem görmüş borsa fiyatı yok
- pazar / maize / Ardahan: işlem görmüş borsa fiyatı yok
- pazar / wheat / Iğdır: işlem görmüş borsa fiyatı yok
- pazar / maize / Iğdır: işlem görmüş borsa fiyatı yok
- pazar / wheat / Yalova: işlem görmüş borsa fiyatı yok
- pazar / maize / Yalova: işlem görmüş borsa fiyatı yok
- pazar / wheat / Karabük: işlem görmüş borsa fiyatı yok
- pazar / maize / Karabük: işlem görmüş borsa fiyatı yok
- pazar / wheat / Kilis: işlem görmüş borsa fiyatı yok
- pazar / maize / Kilis: işlem görmüş borsa fiyatı yok
- pazar / wheat / Osmaniye: işlem görmüş borsa fiyatı yok
- pazar / maize / Osmaniye: işlem görmüş borsa fiyatı yok
- pazar / wheat / Düzce: işlem görmüş borsa fiyatı yok
- pazar / maize / Düzce: işlem görmüş borsa fiyatı yok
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
- yem / maize / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- yem / wheat / Türkiye: bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır
- thi / Türkiye: öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12774.3–16689.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Adıyaman/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adıyaman/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10683.96–13958.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Afyonkarahisar/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Afyonkarahisar/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11502.4–15028.0 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Ağrı/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ağrı/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4711.56–6155.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Amasya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Amasya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10341.1–13510.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Ankara/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ankara/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9445.24–12340.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Antalya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 8372.42–10938.65 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Artvin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Artvin/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 729.96–953.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Aydın/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aydın/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10584.42–13828.65 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Balıkesir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Balıkesir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9688.56–12658.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bilecik/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bilecik/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 7708.82–10071.65 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bingöl/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bingöl/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10838.8–14161.0 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bitlis/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bitlis/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2576.98–3366.85 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bolu/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bolu/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11104.24–14507.8 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Burdur/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Burdur/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12519.92–16357.4 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bursa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10108.84–13207.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Çanakkale/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çanakkale/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 7200.06–9406.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Çankırı/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çankırı/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2709.7–3540.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Çorum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çorum/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 7841.54–10245.05 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Denizli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Denizli/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10385.34–13568.55 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Diyarbakır/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Diyarbakır/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12597.34–16458.55 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Edirne/wheat**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 2'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Edirne/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11380.74–14869.05 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Elazığ/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Elazığ/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 5319.86–6950.45 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Erzincan/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzincan/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 3019.38–3944.85 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Erzurum/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2079.28–2716.6 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Eskişehir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Eskişehir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13426.84–17542.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Gaziantep/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gaziantep/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9091.32–11877.9 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Giresun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Giresun/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 1271.9–1661.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Gümüşhane/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gümüşhane/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 619.36–809.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Hakkari/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hakkari/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 3207.4–4190.5 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Hatay/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hatay/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9765.98–12759.35 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Isparta/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Isparta/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2930.9–3829.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Mersin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13614.86–17787.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **İstanbul/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İstanbul/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4612.02–6025.65 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **İzmir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9002.84–11762.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kars/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kars/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kastamonu/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kastamonu/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 3362.24–4392.8 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kayseri/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kayseri/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10197.32–13322.9 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kırklareli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırklareli/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 8582.56–11213.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kırşehir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırşehir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 5596.36–7311.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kocaeli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kocaeli/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 5596.36–7311.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 13106.1–17123.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kütahya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kütahya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 8648.92–11299.9 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Malatya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 763.14–997.05 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Manisa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Manisa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11657.24–15230.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kahramanmaraş/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kahramanmaraş/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10230.5–13366.25 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Mardin/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mardin/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10971.52–14334.4 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Muğla/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muğla/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 6326.32–8265.4 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Muş/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muş/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11347.56–14825.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Nevşehir/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Nevşehir/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4965.94–6488.05 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Niğde/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Niğde/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12232.36–15981.7 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Ordu/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ordu/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 1813.84–2369.8 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Rize/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Rize/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 1581.58–2066.35 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Sakarya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sakarya/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 5751.2–7514.0 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Samsun/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4147.5–5418.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Siirt/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Siirt/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 15119.02–19753.15 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Sinop/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sinop/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2687.58–3511.35 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Sivas/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sivas/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 8516.2–11126.5 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Tekirdağ/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tekirdağ/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 7244.3–9464.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Tokat/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tokat/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11546.64–15085.8 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Trabzon/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Trabzon/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 1670.06–2181.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Tunceli/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tunceli/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 1659.0–2167.5 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şanlıurfa/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9024.96–11791.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Uşak/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Uşak/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 8162.28–10664.1 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Van/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Van/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 7686.7–10042.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Yozgat/wheat**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yozgat/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2388.96–3121.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Zonguldak/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Zonguldak/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2223.06–2904.45 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Aksaray/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aksaray/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10285.8–13438.5 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bayburt/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bayburt/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 0.0–0.0 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Karaman/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karaman/maize**: marj hesaplanmadı — Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 12508.86–16342.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kırıkkale/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırıkkale/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 9478.42–12383.65 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Batman/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Batman/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 14278.46–18654.95 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Şırnak/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şırnak/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 10119.9–13221.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Bartın/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bartın/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2654.4–3468.0 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Ardahan/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ardahan/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 741.02–968.15 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Iğdır/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Iğdır/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11391.8–14883.5 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Yalova/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yalova/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 1437.8–1878.5 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Karabük/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karabük/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 2145.64–2803.3 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Kilis/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kilis/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 7255.36–9479.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Osmaniye/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Osmaniye/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 11679.36–15259.2 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).
- **Düzce/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Düzce/maize**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
  - Brüt gelir (maliyet düşülmemiş, marj değil): 4589.9–5996.75 TL/da; fiyat Maize 11.06–14.45 TL/kg (2025-11–2026-10, son 12 kayıt); Türkiye geneli aylık üretici fiyatı (il fiyatı değil).

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adana | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adana | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Adıyaman | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adıyaman | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adıyaman | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adıyaman | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Adıyaman | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Adıyaman | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Afyonkarahisar | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Afyonkarahisar | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Afyonkarahisar | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Afyonkarahisar | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Afyonkarahisar | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Afyonkarahisar | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Ağrı | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ağrı | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ağrı | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ağrı | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Ağrı | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Ağrı | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Amasya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Amasya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Amasya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Amasya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Amasya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Amasya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Ankara | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ankara | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ankara | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ankara | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Ankara | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Ankara | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Antalya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Antalya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Antalya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Antalya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Antalya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Antalya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Artvin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Artvin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Artvin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Artvin | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Artvin | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Artvin | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Aydın | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Aydın | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Aydın | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Aydın | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Aydın | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Aydın | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Balıkesir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Balıkesir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Balıkesir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Balıkesir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Balıkesir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Balıkesir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bilecik | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bilecik | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bilecik | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bilecik | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bilecik | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bilecik | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bingöl | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bingöl | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bingöl | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bingöl | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bingöl | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bingöl | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bitlis | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bitlis | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bitlis | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bitlis | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bitlis | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bitlis | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bolu | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bolu | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bolu | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bolu | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bolu | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bolu | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Burdur | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Burdur | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Burdur | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Burdur | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Burdur | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Burdur | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bursa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bursa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bursa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bursa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bursa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bursa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Çanakkale | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Çanakkale | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Çanakkale | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Çanakkale | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Çanakkale | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Çanakkale | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Çankırı | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Çankırı | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Çankırı | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Çankırı | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Çankırı | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Çankırı | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Çorum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Çorum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Çorum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Çorum | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Çorum | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Çorum | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Denizli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Denizli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Denizli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Denizli | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Denizli | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Denizli | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Diyarbakır | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Diyarbakır | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Diyarbakır | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Diyarbakır | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Diyarbakır | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Diyarbakır | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Edirne | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Edirne | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Edirne | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Edirne | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Edirne | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Edirne | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Elazığ | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Elazığ | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Elazığ | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Elazığ | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Elazığ | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Elazığ | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Erzincan | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzincan | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzincan | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzincan | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Erzincan | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Erzincan | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Erzurum | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Erzurum | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Erzurum | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Erzurum | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Erzurum | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Erzurum | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Eskişehir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Eskişehir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Eskişehir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Eskişehir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Eskişehir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Eskişehir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Gaziantep | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Gaziantep | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Gaziantep | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Gaziantep | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Gaziantep | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Gaziantep | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Giresun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Giresun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Giresun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Giresun | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Giresun | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Giresun | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Gümüşhane | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Gümüşhane | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Gümüşhane | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Gümüşhane | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Gümüşhane | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Gümüşhane | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Hakkari | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Hakkari | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Hakkari | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Hakkari | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Hakkari | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Hakkari | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Hatay | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Hatay | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Hatay | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Hatay | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Hatay | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Hatay | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Isparta | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Isparta | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Isparta | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Isparta | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Isparta | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Isparta | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Mersin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Mersin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Mersin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Mersin | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Mersin | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Mersin | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| İstanbul | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İstanbul | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İstanbul | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İstanbul | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| İstanbul | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| İstanbul | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| İzmir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| İzmir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| İzmir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| İzmir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| İzmir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| İzmir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kars | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kars | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kars | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kars | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kars | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kars | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kastamonu | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kastamonu | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kastamonu | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kastamonu | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kastamonu | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kastamonu | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kayseri | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kayseri | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kayseri | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kayseri | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kayseri | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kayseri | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kırklareli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kırklareli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kırklareli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kırklareli | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kırklareli | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kırklareli | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kırşehir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kırşehir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kırşehir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kırşehir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kırşehir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kırşehir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kocaeli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kocaeli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kocaeli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kocaeli | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kocaeli | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kocaeli | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Konya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Konya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Konya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kütahya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kütahya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kütahya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kütahya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kütahya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kütahya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Malatya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Malatya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Malatya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Malatya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Malatya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Malatya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Manisa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Manisa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Manisa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Manisa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Manisa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Manisa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kahramanmaraş | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kahramanmaraş | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kahramanmaraş | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kahramanmaraş | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kahramanmaraş | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kahramanmaraş | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Mardin | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Mardin | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Mardin | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Mardin | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Mardin | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Mardin | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Muğla | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Muğla | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Muğla | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Muğla | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Muğla | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Muğla | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Muş | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Muş | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Muş | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Muş | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Muş | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Muş | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Nevşehir | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Nevşehir | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Nevşehir | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Nevşehir | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Nevşehir | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Nevşehir | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Niğde | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Niğde | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Niğde | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Niğde | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Niğde | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Niğde | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Ordu | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ordu | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ordu | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ordu | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Ordu | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Ordu | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Rize | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Rize | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Rize | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Rize | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Rize | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Rize | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Sakarya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Sakarya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Sakarya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Sakarya | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Sakarya | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Sakarya | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Samsun | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Samsun | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Samsun | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Samsun | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Samsun | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Samsun | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Siirt | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Siirt | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Siirt | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Siirt | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Siirt | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Siirt | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Sinop | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Sinop | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Sinop | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Sinop | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Sinop | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Sinop | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Sivas | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Sivas | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Sivas | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Sivas | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Sivas | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Sivas | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Tekirdağ | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Tekirdağ | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Tekirdağ | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Tekirdağ | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Tekirdağ | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Tekirdağ | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Tokat | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Tokat | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Tokat | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Tokat | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Tokat | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Tokat | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Trabzon | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Trabzon | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Trabzon | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Trabzon | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Trabzon | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Trabzon | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Tunceli | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Tunceli | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Tunceli | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Tunceli | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Tunceli | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Tunceli | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Şanlıurfa | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şanlıurfa | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şanlıurfa | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şanlıurfa | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Şanlıurfa | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Şanlıurfa | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Uşak | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Uşak | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Uşak | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Uşak | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Uşak | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Uşak | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Van | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Van | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Van | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Van | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Van | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Van | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Yozgat | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Yozgat | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Yozgat | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Yozgat | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Yozgat | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Yozgat | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Zonguldak | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Zonguldak | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Zonguldak | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Zonguldak | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Zonguldak | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Zonguldak | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Aksaray | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Aksaray | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Aksaray | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Aksaray | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Aksaray | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Aksaray | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bayburt | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bayburt | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bayburt | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bayburt | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bayburt | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bayburt | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Karaman | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Karaman | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Karaman | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Karaman | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Karaman | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Karaman | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kırıkkale | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kırıkkale | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kırıkkale | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kırıkkale | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kırıkkale | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kırıkkale | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Batman | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Batman | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Batman | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Batman | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Batman | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Batman | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Şırnak | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Şırnak | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Şırnak | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Şırnak | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Şırnak | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Şırnak | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Bartın | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Bartın | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Bartın | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Bartın | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Bartın | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Bartın | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Ardahan | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Ardahan | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Ardahan | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Ardahan | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Ardahan | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Ardahan | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Iğdır | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Iğdır | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Iğdır | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Iğdır | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Iğdır | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Iğdır | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Yalova | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Yalova | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Yalova | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Yalova | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Yalova | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Yalova | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Karabük | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Karabük | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Karabük | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Karabük | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Karabük | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Karabük | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Kilis | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Kilis | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Kilis | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Kilis | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Kilis | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Kilis | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Osmaniye | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Osmaniye | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Osmaniye | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Osmaniye | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Osmaniye | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Osmaniye | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |
| Düzce | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Düzce | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Düzce | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Düzce | maize (Mısır (dane)) | 2025 | 244.0 | planli_uretim: 244, yerli_sertifikali_tohum: 146.4 |
| Düzce | maize (Mısır (dane)) | 2026 | 477.1 | planli_uretim: 477.1, yerli_sertifikali_tohum: 220.2 |
| Düzce | maize (Mısır (dane)) | 2027 | 574.6 | planli_uretim: 574.6, yerli_sertifikali_tohum: 442 |

## Bilimsel kanıt

Eşleşen kayıt 7; düzey {'B2': 3, 'B3': 4}; bulgu metni okunmamış 7. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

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
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adıyaman/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adıyaman/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Afyonkarahisar/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Afyonkarahisar/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ağrı/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ağrı/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Amasya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Amasya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ankara/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ankara/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Antalya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Artvin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Artvin/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Aydın/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Aydın/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Balıkesir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Balıkesir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilecik/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilecik/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bingöl/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bingöl/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bitlis/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bitlis/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bolu/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bolu/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Burdur/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Burdur/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bursa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çanakkale/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çanakkale/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çankırı/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çankırı/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çorum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Çorum/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Denizli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Denizli/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Diyarbakır/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Diyarbakır/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Edirne/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Edirne/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Elazığ/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Elazığ/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzincan/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzincan/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Erzurum/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Eskişehir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Eskişehir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Gaziantep/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Gaziantep/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Giresun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Giresun/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Gümüşhane/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Gümüşhane/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Hakkari/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Hakkari/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Hatay/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Hatay/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Isparta/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Isparta/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mersin/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İstanbul/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İstanbul/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** İzmir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kars/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kars/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kastamonu/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kastamonu/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kayseri/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kayseri/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırklareli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırklareli/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırşehir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırşehir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kocaeli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kocaeli/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Konya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kütahya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kütahya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Malatya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Manisa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Manisa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kahramanmaraş/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kahramanmaraş/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mardin/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Mardin/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Muğla/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Muğla/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Muş/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Muş/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Nevşehir/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Nevşehir/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Niğde/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Niğde/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ordu/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ordu/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Rize/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Rize/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sakarya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sakarya/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Samsun/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Siirt/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Siirt/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sinop/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sinop/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sivas/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Sivas/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tekirdağ/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tekirdağ/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tokat/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tokat/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Trabzon/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Trabzon/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tunceli/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Tunceli/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şanlıurfa/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Uşak/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Uşak/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Van/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Van/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Yozgat/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Yozgat/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Zonguldak/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Zonguldak/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Aksaray/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Aksaray/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bayburt/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bayburt/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Karaman/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Karaman/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırıkkale/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kırıkkale/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Batman/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Batman/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şırnak/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Şırnak/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bartın/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bartın/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ardahan/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Ardahan/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Iğdır/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Iğdır/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Yalova/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Yalova/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Karabük/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Karabük/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kilis/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Kilis/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Osmaniye/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Osmaniye/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Düzce/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Düzce/maize: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- örtü bitkisi: 0 kayıt; yapılmadı: okunmuş bulgu yok
- azaltılmış toprak işleme: 0 kayıt; yapılmadı: okunmuş bulgu yok
- kompost: 0 kayıt; yapılmadı: okunmuş bulgu yok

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
- epdk-petrol-2020:01 (maliyet_kaynagi) — https://www.epdk.gov.tr/Detay/DownloadDocument?id=tRaLJlNFifw= · adres_var_ozet_yok
- epdk-petrol-2020:02 (maliyet_kaynagi) — https://www.epdk.gov.tr/Detay/DownloadDocument?id=tRaLJlNFifw= · adres_var_ozet_yok
- dilay-2021-karaman-misir:04 (maliyet_kaynagi) — https://doi.org/10.31590/ejosat.978458 · adres_var_ozet_yok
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
- TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar (resmi_yayin) — datasets/bilgi_hazinesi/uretici/spb_std.csv.gz · sha256 e5c17ed3a181 · izlenebilir
- THI il aylık (AgERA5 türevi, NRC 1971 formülü) (model_yeniden_analiz_turevi) — datasets/iklim/thi_il_aylik.csv.gz · sha256 65fce599b17f · izlenebilir
- NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre) (model_yeniden_analiz_turevi) — datasets/iklim/nasa_power_nokta_aylik.csv.gz · sha256 34a6eef9afe7 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 38, sayısal bulgu çıkan **12**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **How do long-term land uses affect the organic carbon contents associated with aggregate fractions in an alluvial plain?** (2026, The Journal of Agricultural Science; lisans: belirtilmemiş) — https://doi.org/10.1017/s0021859626100641
  - anlamlilik: “Our results regarding average values revealed that the labile SOC LC and recalcitrant SOC RC fractions, OC contents associated with aggregates, and SOC Stocks changed significantly (p < 0.01) in response to the effects of different LUTs.”
  - anlamlilik: “Compared to pasture land use, the contents of SOC LC and SOC RC were statistically decreased from 5.98 to 3.16 g/kg and from 6.37 to 3.43 g/kg (p < 0.01), respectively, in soils under soybean land use.”
  - anlamlilik: “Also, it was found that both SOC fractions reduced statistically (p < 0.01) with increasing soil depth.”

- **The Effect of Different Plant Wastes on Yield, Quality and Enzyme Activity in Pleurotus eryngii Cultivation** (2026, Cukurova University - AVESIS; lisans: belirtilmemiş) — https://doi.org/10.5281/zenodo.20589128
  - girdiler: “As a result of the study, the highest and the lowest nitrogen amount was found at the end of harvest (1.31%) and after mycelia development (1.15%) periods, respectively.”

- **Sustainable Cultivation of Enoki Mushroom Using Olive Pomace: An Eco-Friendly Solution for Agricultural Waste Management** (2026, Biology Bulletin; lisans: belirtilmemiş) — https://doi.org/10.1134/s1062359025602320
  - verim: “Yield and biological efficiency values varied between 79.41–127.72 g kg–1 and 19.29–27.37%, respectively.”
  - uygulanabilirlik: “In the study, it was concluded that 10BS + 20RB + 70OP and 20RB + 80OP substrates gave better results in terms of yield and can be recommended for cultivation.”

- **Split Versus Single Applications of Solid and Liquid Vermicompost: Impacts on Growth, Chlorophyll Content and Soil Characteristics of Tea (Camellia sinensis L.)** (2026, Plants; lisans: cc-by) — https://doi.org/10.3390/plants15203082
  - girdiler: “This 135-day humid outdoor nursery study evaluated solid and liquid vermicompost applied at two doses as either single or three split applications to 270 individually potted Camellia sinensis seedlings assigned to eight factorial treatments and an untreated control.”
  - girdiler: “Application schedule significantly affected root collar diameter (F = 7.35, p = 0.007) and chlorophyll content (F = 19.74, p < 0.001), but not seedling height, whereas dose within form showed no significant main effect on any of these traits.”
  - anlamlilik: “Application schedule significantly affected root collar diameter (F = 7.35, p = 0.007) and chlorophyll content (F = 19.74, p < 0.001), but not seedling height, whereas dose within form showed no significant main effect on any of these traits.”

- **Effects of Afforestation on Soil Organic Carbon and Nitrogen Stocks in the Long Term in Semi-Arid Regions of Türkiye** (2025, Forests; lisans: cc-by) — https://doi.org/10.3390/f16101524
  - girdiler: “This study aims to examine the effects of afforestation carried out in 1968, 1973, 1985, 1996, and 2002 on soil properties, especially soil organic carbon (SOC) and nitrogen (N) in a semi-arid region of Türkiye.”

- **The Effects of Long-Term Land Uses on Organic Carbon Associated With Aggregate Fractions in the Çarşamba Plain** (2025, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://openalex.org/W4414974060
  - anlamlilik: “Elde edilen sonuçlar, farklı arazi kullanım tiplerinin incelenen bütün toprak özelliklerini istatistiksel olarak (p<0.05, p<0.01) etkilediğini göstermiştir.”

- **Doğu Akdeniz Geçit Kuşağında tek yıllık bitkilerin yetiştirildiği toprakların verimlilik potansiyelleri** (2025, Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi; lisans: belirtilmemiş) — https://doi.org/10.37908/mkutbd.1489635
  - girdiler: “Toprak örneklerinde saturasyon, tekstür sınıfları, toprak reaksiyonu (pH), elektriksel iletkenlik (EC), kireç (CaCO3), toprak organik maddesi (TOM), alınabilir fosfor (P2O5) ve alınabilir potasyum (K2O) belirlenmiştir.”

- **Bafra Delta Ovası sol sahil alüviyal arazilerde yetiştirilen lahana bitkisinin bazı fiziko-kimyasal toprak özellikleri, besin element içerikleri ve konumsal dağ** (2024, Toprak Bilimi ve Bitki Besleme Dergisi; lisans: belirtilmemiş) — https://doi.org/10.33409/tbbbd.1457533
  - girdiler: “Toprakların %16.27’sinde yüksek toplam azot, %39.53’ünde çok yüksek yarayışlı fosfor ve %51.16’sında düşük potasyum içerdiği belirlenmiştir.”
  - girdiler: “Toprakların %20.9’ unun düşük düzeyde toplam azot, %39.53’ünde çok yüksek düzeyde yarayışlı fosfor ve %51.16’sında düşük potasyum içerikli oldukları tesbit edilmiştir.”

- **Akdeniz Ekolojik Koşulları Altında Mısır Yetiştiriciliği Yapılan Tarım Topraklarının Ekim Öncesi ve Sonrası N, P ve K Elementlerinin Konumsal Dağılımlarının Bel** (2024, ÇOMÜ Ziraat Fakültesi Dergisi; lisans: cc-by) — https://doi.org/10.33202/comuagri.1430126
  - girdiler: “Bu çalışma, mısır yetiştiriciliği yapılan 61.5 dekar sulu tarım arazisinde ekim öncesi ve hasat sonrasında toprakların temel besin elementlerinden olan toplam azot (N), alınabilir fosfor (Pal) ve alınabilir potasyum (Kal) içeriklerinin alansal dağılımlarının belirlenmesi amacıyla yürütülmüştür.”

- **Farklı Tarımsal Atıkların Pleurotus citrinopileatus ve Pleurotus ostreatus Yetiştiriciliğinde Verim ve Kalite Üzerine Etkisi** (2023, Ordu Üniversitesi Bilim ve Teknoloji Dergisi; lisans: cc-by-nc) — https://doi.org/10.54370/ordubtd.1350120
  - verim: “P. citrinopileatus-3040 suşunda, mantar ağırlığı (13.19 g) ve kuru madde miktarı (%11.99) en yüksek olan kombinasyon P2B, toplam verim değeri en yüksek olan kombinasyon P1B (159 g/kg) olarak belirlenmiştir.”
  - verim: “P. ostreatus’da en yüksek, mantar ağırlığı (15.85 g), kuru madde miktarı (%13.81) ve toplam verim (93.18 g/kg) P2C kombinasyonunda tespit edilmiştir.”

- **Temel Bileşenler Analizi Kullanılarak Fındık Bahçesi Toprak Özelliklerine Farklı Sulama Yönetimlerinin Etkilerinin Değerlendirilmesi** (2023, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.1384558
  - girdiler: “Mevcut çalışma, Samsun ili Terme ilçesinde kurulmuş bir fındık bahçesinde toprak özellikleri üzerine dört farklı sulama suyu düzeyinin (Kontrol, % 70 sulama, % 100 sulama, %130 sulama) etkilerinin araştırılması amacıyla yürütülmüştür.”
  - girdiler: “Elde edilen sonuçlar, çalışma alanı toprak özellikleri üzerine en yüksek etkileri ortaya koyan uygulamanın %70 sulama suyu yönetimi olduğunu göstermiştir.”
  - girdiler: “Kontrol ve %130 sulama suyu uygulamaları ise en düşük istatistiksel etkileri ortaya koyan sulama yönetimleri olmuşlardır.”

- **Compost Effect on Organic Pepper and Olive Sapling Growth** (2022, Preprints.org; lisans: cc-by) — https://doi.org/10.20944/preprints202201.0308.v1
  - verim: “The article describes the made locally produced 70% in volume olive pruning branches compost (COMP) performance in two trials as an organic amendment in pepper production and an olive sapling substrate during 2019-2021 organic management in Turkey.”
  - anlamlilik: “The application of COMP to pepper trial conducted using factorial randomised block design with 4 replications and 6 treatments increased total organic matter and soil organic carbon, significantly (p<0.05) as compared to non-used plots in two locations.”
  - anlamlilik: “After the 12 months of growth, compost had the largest architecture rooted plants significantly different (p<0.05).”
  - anlamlilik: “Fresh volume (cm3) of COMP used saplings were obtained 35% less than 40% peat treatment, significantly (p<0.05) while 6th month measurement was found as 40%.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **110** yayın; 2010 sonrası 103, açık erişim 97. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Saf Kızılçam (Pinus brutia Ten.) Meşcerelerinde Topraküstü Biyokütle ile Yaprak Alan İndeksi Arasındaki İlişkilerin Modellenmesi: Sarıyayla  | Artvin Çoruh Üniversitesi Orman Fakültesi Dergisi | cc-by | https://doi.org/10.17474/artvinofd.1676490 |
| 2026 | Bafra Ovası Üzerinde Farklı Arazi Kullanımları Altındaki Toprakların Karbon Depolama Potansiyellerinin Belirlenmesi | Türkiye Tarımsal Araştırmalar Dergisi | cc-by-nc-nd | https://doi.org/10.19159/tutad.1821908 |
| 2026 | How do long-term land uses affect the organic carbon contents associated with aggregate fractions in an alluvial plain? | The Journal of Agricultural Science | belirtilmemiş | https://doi.org/10.1017/s0021859626100641 |
| 2026 | Comparative Analysis of Physicochemical Properties and Agronomic Performance of Different Vermicompost Feedstocks | Horticulturae | cc-by | https://doi.org/10.3390/horticulturae12050635 |
| 2026 | The Effect of Different Plant Wastes on Yield, Quality and Enzyme Activity in Pleurotus eryngii Cultivation | Cukurova University - AVESIS | belirtilmemiş | https://doi.org/10.5281/zenodo.20589128 |
| 2026 | AlphaEarth embeddings versus engineered predictors for soil organic carbon prediction and vegetation greenness-anomaly classification | Zenodo (CERN European Organization for Nuclear Res | belirtilmemiş | https://doi.org/10.5281/zenodo.20683594 |
| 2026 | Sustainable Cultivation of Enoki Mushroom Using Olive Pomace: An Eco-Friendly Solution for Agricultural Waste Management | Biology Bulletin | belirtilmemiş | https://doi.org/10.1134/s1062359025602320 |
| 2026 | Environmental Controls of Soil Inorganic and Organic Carbon Revealed Through Multivariate Analysis and Machine Learning in the Eastern Black | Soil Use and Management | cc-by-nc-nd | https://doi.org/10.1111/sum.70297 |
| 2026 | Split Versus Single Applications of Solid and Liquid Vermicompost: Impacts on Growth, Chlorophyll Content and Soil Characteristics of Tea (C | Plants | cc-by | https://doi.org/10.3390/plants15203082 |
| 2025 | Plant residue-based compost can replace peat in growing media for organically grown olive tree saplings in Mediterranean climates | Biological Agriculture & Horticulture | belirtilmemiş | https://doi.org/10.1080/01448765.2024.2448445 |

## Açık kaynak keşfi (hazinede bulunamayanı araştırma)

Hazinede kapanmayan eksik (kuyruk görevi `pilot20-12-konu`, —, puan None): **Toprak organik madde** — konu `toprak`, ürün `—`, kapsam Türkiye.

Arama: 25 kaynak × dil, 4 erişilemedi; 87 ham sonuç, 78 ilgili yayın, 40 yayında aday cümle, 16 yayında ölçülmüş etki; Türkiye adresli 1. Süre 176.0 sn.

> Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.

1. Assessment of ecosystem service benefits from sloping agricultural land technology in hilly sub-tropics (2026; Frontiers in Agronomy; CH; dil en) — https://doi.org/10.3389/fagro.2026.1778290
   - *olculmus_etki:* BackgroundThe Lower Shivalik region of the Indian Himalayas is characterized by fragile agro-ecosystems where sloping lands suffer from severe soil erosion, high runoff losses, declining soil fertility, and low agricultural productivity, leading to ecological degradation and socio-economic stress.Pu
   - *olculmus_etki:* Economic valuation of ecosystem services was carried out using prevailing market prices.ResultsSALT implementation enhanced provisioning services through the production of 5.47 Mg ha-¹ of crops, fodder, fuelwood, and grasses and generated 80 additional man-days ha-¹ year-¹ of employment.
   - *olculmus_etki:* Regulating services improved significantly, where runoff harvesting increased by 3,383 m³ ha-¹ year-¹, soil loss was reduced by 0.91 t ha-¹ year-¹, and an additional 62.2 Mg ha-¹ of carbon was sequestered with the inclusion of agroforestry components.
2. The effect of plantation silviculture on soil organic matter and particle-size fractions in Amazonia O efeito de manejo silvicultural de eucalipto sobre matéria orgânica e frações de solo na Amazônia (2009; Revista Brasileira de Ciência do Solo; BR; dil en) — https://doi.org/10.1590/s0100-06832009000600008
   - *olculmus_etki:* Aggregates of the managed soils did not decrease in mass as hypothesized, which indicates that soil cultivation in 6 year cycles did not cause large decreases in soil aggregation in either soil texture.
   - *olculmus_etki:* Agregados dos solos manejados não diminuíram em massa, o que indica que a subsolagem e o manejo em ciclos de 6 anos não causaram um efeito negativo na agregação do solo em ambas as texturas.
   - *nitel_etki:* The organic matter in the clay plantation soil increased in the fractions considered less protected while this shift from C to structural forms considered more protected was not observed.<br>Este trabalho teve como objetivo investigar a dinâmica dos agregados do solo e das suas frações derivadas dos
3. Validation of a site speciï¬c management for plant nutrition in the cocoa crop in the province of Guayas, Ecuador Validación del manejo de la nutrición por sitio especíï¬co en una plantación de cacao en la provincia de Guayas, Ecuador (2006; Acta Agronómica; CO; dil en) — http://revistas.unal.edu.co/index.php/acta_agronomica/article/view/234
   - *olculmus_etki:* This area cover 62.7 ha and represent 20.2% of the total area, in which it is necessary to improve the drainage system.
   - *olculmus_etki:* La implantaci&amp;oacute;n del manejo por sitio espec&amp;iacute;ï¬co permiti&amp;oacute; corregir problemas de acidez del suelo y toxicidad de hierro y mejorar la productividad en los lotes de la hacienda Las Ca&amp;ntilde;as. &lt;/p&gt;&lt;p align="justify"&gt;&lt;strong&gt;Palabras clave:&lt;/st
   - *nitel_etki:* In the cocoa crop at Las Ca&amp;ntilde;as Farm, Puerto Inca, Canton Naranjal, province of Guayas, Ecuador, a site speciï¬c management experiment for plant nutrition to optimize the use of fertilizers and to improve productivity was carried out.
4. Agricultural Use of Lands Affected by Deep-Seated Landslides in the Transylvanian Basin and Its Consequences on Soil Physicochemical Properties (2026; Applied Sciences; CH; dil en) — https://doi.org/10.3390/app16083744
   - *olculmus_etki:* Exposed zones exhibit reduced nitrogen and humus content, altered textures, and higher carbonate influence, indicating lower fertility potential despite 65 years of pedogenesis.
   - *olculmus_etki:* Spatial assessment using Sentinel-2-derived NDMI and USLE-based erosion modelling confirms increased moisture stress and higher erosion susceptibility in areas with exposed substratum.
   - *nitel_etki:* These findings demonstrate that the leveling of the two studied deep-seated landslide bodies, although effective in expanding arable surfaces, leads to persistent soil degradation patterns and reduced agro-ecological resilience.
5. Tarımsal Kirlilik ve Toprak Sağlığı (2026; Akademisyen Kitabevi eBooks; ülke bilgisi yok; dil tr) — https://doi.org/10.37609/akya.4095.c6483
   - *olculmus_etki:* Bölüm, 4R esaslı besin yönetimi, entegre zararlı yönetimi, koruyucu toprak işleme, hassas tarım uygulamaları ve biyokömür gibi iyileştirici stratejileri değerlendirerek sürdürülebilir toprak yönetimi için bütüncül bir çerçeve sunmaktadır.
   - *olculmus_etki:* The chapter further presents an integrated framework for sustainable soil management by assessing remedial and preventive strategies, including 4R nutrient stewardship, integrated pest management, conservation tillage, precision agriculture practices, and biochar applications.
6. Gestion intégrée de la fertilité du sol et des mauvaises  herbes en riziculture de bas-fond dans l’ouest du  Burkina Faso. (2023; Journal of Applied Biosciences; ülke bilgisi yok; dil —) — https://doi.org/10.35759/jabs.191.5
   - *olculmus_etki:* Le traitement désherbage chimique + compost + fumure minérale a permis une réduction de la  biomasse des mauvaises herbes de 78 % et de relever le niveau du pH de 15,9 % par rapport à  l’association désherbage chimique témoin sans fertilisation.
   - *olculmus_etki:* The chemical weed control + compost + mineral fertilizer treatment reduced weed  biomass by 78% and raised pH levels by 15.9% compared with the chemical weed control without  fertilization.
7. Effets de différents modes de gestion de la fertilité du sol sur les performances du niébé (Vigna unguiculata) et de l’Ambérique (Vigna radiata) à l’Ouest du Burkina Faso (2023; International Journal of Biological and Chemical Sciences; BF; dil fr) — https://doi.org/10.4314/ijbcs.v17i1.19
   - *olculmus_etki:* Les résultats montrent une augmentation significative du nombre de nodules avec T2 (25,74 nodules/pied) par rapport aux autres modes de travail du sol.
   - *olculmus_etki:* The results show a significant increase in nodule number with T2 (25.74 nodules/foot) compared to the other tillage modes.
8. The Potential of Microgranular Fertilizers to Reduce Nutrient Surpluses When Growing Maize (<i>Zea mays</i>) in Regions with High Livestock Farming Intensity. (2024; Life (Basel, Switzerland); ülke bilgisi yok; dil en) — https://doi.org/10.3390/life14010081
   - *olculmus_etki:* The application of the organomineral microgranular fertilizer resulted in dry matter yields that were 15% higher (2.8 Mg per hectare) than the DAP variant, while higher yields using the mineral microgranular fertilizer only occurred in a single year.
   - *olculmus_etki:* The higher yield of the organomineral microgranular fertilizer and the lower phosphorus amounts as a result of using that product resulted in a moderate phosphorus excess of 2.7 kg P ha -1 , while DAP fertilization resulted in a surplus of 25.5 kg per hectare.

Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): [SciELO](https://search.scielo.org/?q=toprak%20verimlili%C4%9Fi%20y%C3%B6netimi), [DergiPark](https://dergipark.org.tr/tr/search?q=toprak%20verimlili%C4%9Fi%20y%C3%B6netimi), [HAL](https://hal.science/search/index/?q=toprak%20verimlili%C4%9Fi%20y%C3%B6netimi), [AGRIS](https://agris.fao.org/search/en?query=toprak%20verimlili%C4%9Fi%20y%C3%B6netimi)
