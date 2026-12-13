# Pilot 10 — 81 il kuraklık

**Soru:** Türkiye'nin 81 ilinde son on yılda kuraklık sıklığı (SPEI-12), yağış normali ve buğday üretimi nasıl; hangi iller öncelikli kuraklık riski taşıyor?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-81-il-kuraklik-20261213T180636Z-fbb651de` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | iklim (tamam), su (tamam), uretim (tamam) |
| Kaynak | 10 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 119 |
| Veri | iklim, su, uretim motorlarından bulgu |
| Ekonomik hesap | yapılmadı — TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok; maliyet hesabı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 0, düzey {} (—); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 9 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: soil, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 93 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 33.1 sn / 282.6 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'nin 81 ilinde son on yılda kuraklık sıklığı (SPEI-12), yağış normali ve buğday üretimi nasıl; hangi iller öncelikli kuraklık riski taşıyor?

Görev: `pilot20-81-il-kuraklik-20261213T180636Z-fbb651de` · iç analiz, yayın yok · 2026-12-13T18:06:36Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 26453 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 6529 ms |  |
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
| iklim | tamam | 5127 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| su | tamam | 89 ms | 91 | Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.; AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.; DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı. |
| uretim | tamam | 1313 ms | 2 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |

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

## Eksik bilgiler (93)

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

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adıyaman/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Afyonkarahisar/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ağrı/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Amasya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ankara/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Artvin/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aydın/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Balıkesir/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bilecik/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bingöl/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bitlis/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bolu/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Burdur/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çanakkale/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çankırı/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çorum/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Denizli/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Diyarbakır/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Edirne/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Elazığ/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzincan/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Eskişehir/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gaziantep/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Giresun/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gümüşhane/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hakkari/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hatay/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Isparta/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İstanbul/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kars/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kastamonu/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kayseri/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırklareli/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırşehir/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kocaeli/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kütahya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Manisa/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kahramanmaraş/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mardin/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muğla/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muş/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Nevşehir/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Niğde/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ordu/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Rize/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sakarya/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Siirt/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sinop/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sivas/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tekirdağ/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tokat/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Trabzon/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tunceli/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Uşak/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Van/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yozgat/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Zonguldak/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aksaray/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bayburt/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karaman/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırıkkale/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Batman/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şırnak/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bartın/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ardahan/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Iğdır/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yalova/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karabük/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kilis/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Osmaniye/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Düzce/wheat**: marj hesaplanmadı — maliyet hesabı yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Türkiye uyarlaması

Eksik etkenler: soil, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca işaretlidir.
- AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).
- DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); maliyete konmadı.
- ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil).
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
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
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Kaynaklar

- Copernicus AgERA5 il yıllık özeti (tek hücre) (model_yeniden_analiz_turevi, 2015-2025) — https://doi.org/10.24381/cds.6c68c9bb · sha256 5fdab0397584 · izlenebilir
- Copernicus ERA5-Land il yıllık özeti (tarım alanı ağırlıklı) (model_yeniden_analiz_turevi, 2015-2025) — https://doi.org/10.24381/cds.e2161bac · sha256 c878c60d49e3 · izlenebilir
- CHIRPS il yağış normali 1991-2020 (tarım alanı ağırlıklı) (uydu_istasyon_birlesik, 1991-2020) — datasets/iklim/chirps_il_normal_1991_2020.csv.gz · sha256 e58f18bc054c · izlenebilir
- SPI/SPEI il aylık (CHIRPS + AgERA5 ET₀, il alanı ortalaması) (model_yeniden_analiz_turevi) — datasets/iklim/kuraklik_spi_spei_il_aylik.csv.gz · sha256 36d2f57e1180 · izlenebilir
- AgERA5 FAO-56 ET₀ (tarım ağırlıklı) (model_yeniden_analiz_turevi) — datasets/iklim/agera5_et0_il_yillik.csv.gz · sha256 3a7c2e7cbf81 · izlenebilir
- FAO AQUASTAT Türkiye (kurumsal_derleme) — https://data.apps.fao.org/aquastat/ · sha256 032cf169db75 · izlenebilir
- TAGEM-DSİ 2017 bitki su tüketimi rehberi × MEDAS (resmi_yayin, 2017) — datasets/ekim/il_urun_rehber_medas.csv · sha256 c0b86de2716e · izlenebilir
- DSİ 2024 istatistikleri, sulama oranı (resmi_istatistik) — datasets/su_toprak/dsi_su_kaynaklari_2024.csv.gz · sha256 8d6bfe09d74b · izlenebilir
- DSİ sulama ücret tarifeleri 2017–2026 (ikincil derleme) (ikincil_derleme, 2026) — config/tepge_raporlari.json · sha256 73ffd8292177 · izlenebilir
- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 26, sayısal bulgu çıkan **9**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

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
