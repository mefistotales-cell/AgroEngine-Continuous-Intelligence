# Pilot 12 — Toprak organik madde

**Soru:** Türkiye'nin 81 ilinde toprak organik karbonu (SoilGrids) ne düzeyde; örtü bitkisi, azaltılmış toprak işleme ve kompost organik maddeyi artırır mı?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-toprak-organik-madde-20261213T180724Z-0fcae42d` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | toprak (tamam), iklim (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 9 izlenebilir kaynak (adres + SHA-256), 2 DOI; Bakanlık/TAGEM künye eşleşmesi 110 |
| Veri | toprak, iklim, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yapılmadı — TL/kg birimi doğrulanmış işlem fiyatı yok; kg/da verim yok; maliyet hesabı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 7, düzey {'B2': 3, 'B3': 4} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 12 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 1 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 34.5 sn / 218.5 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'nin 81 ilinde toprak organik karbonu (SoilGrids) ne düzeyde; örtü bitkisi, azaltılmış toprak işleme ve kompost organik maddeyi artırır mı?

Görev: `pilot20-toprak-organik-madde-20261213T180724Z-0fcae42d` · iç analiz, yayın yok · 2026-12-13T18:07:24Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 28674 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 5624 ms |  |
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
| toprak | tamam | 17 ms | 0 | SoilGrids model tahminidir; tarla analizinin yerini tutmaz. |
| iklim | tamam | 5586 ms | 0 | İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.; AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).; ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil). |
| bilim | tamam | 8 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 14 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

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

## Eksik bilgiler (1)

- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Adana/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adıyaman/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adıyaman/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Afyonkarahisar/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Afyonkarahisar/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ağrı/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ağrı/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Amasya/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Amasya/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ankara/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ankara/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Antalya/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Artvin/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Artvin/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aydın/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aydın/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Balıkesir/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Balıkesir/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bilecik/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bilecik/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bingöl/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bingöl/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bitlis/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bitlis/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bolu/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bolu/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Burdur/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Burdur/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bursa/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çanakkale/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çanakkale/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çankırı/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çankırı/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çorum/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Çorum/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Denizli/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Denizli/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Diyarbakır/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Diyarbakır/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Edirne/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Edirne/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Elazığ/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Elazığ/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzincan/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzincan/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Erzurum/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Eskişehir/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Eskişehir/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gaziantep/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gaziantep/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Giresun/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Giresun/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gümüşhane/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Gümüşhane/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hakkari/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hakkari/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hatay/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Hatay/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Isparta/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Isparta/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mersin/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İstanbul/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İstanbul/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **İzmir/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kars/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kars/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kastamonu/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kastamonu/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kayseri/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kayseri/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırklareli/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırklareli/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırşehir/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırşehir/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kocaeli/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kocaeli/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Konya/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kütahya/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kütahya/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Malatya/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Manisa/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Manisa/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kahramanmaraş/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kahramanmaraş/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mardin/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Mardin/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muğla/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muğla/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muş/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Muş/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Nevşehir/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Nevşehir/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Niğde/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Niğde/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ordu/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ordu/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Rize/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Rize/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sakarya/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sakarya/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Samsun/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Siirt/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Siirt/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sinop/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sinop/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sivas/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Sivas/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tekirdağ/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tekirdağ/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tokat/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tokat/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Trabzon/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Trabzon/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tunceli/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Tunceli/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şanlıurfa/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Uşak/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Uşak/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Van/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Van/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yozgat/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yozgat/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Zonguldak/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Zonguldak/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aksaray/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Aksaray/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bayburt/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bayburt/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karaman/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karaman/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırıkkale/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kırıkkale/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Batman/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Batman/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şırnak/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Şırnak/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bartın/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Bartın/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ardahan/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Ardahan/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Iğdır/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Iğdır/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yalova/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Yalova/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karabük/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Karabük/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kilis/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Kilis/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Osmaniye/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Osmaniye/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Düzce/wheat**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Düzce/maize**: marj hesaplanmadı — maliyet hesabı yok; kg/da verim yok; TL/kg birimi doğrulanmış işlem fiyatı yok

## Bilimsel kanıt

Eşleşen kayıt 7; düzey {'B2': 3, 'B3': 4}; bulgu metni okunmamış 7. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru).
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil).
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- SoilGrids model tahminidir; tarla analizinin yerini tutmaz.
- İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.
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

- ISRIC SoilGrids 2.0 il ortalaması (model_tahmini) — datasets/su_toprak/soilgrids_il.csv.gz · sha256 cce16bc49353 · izlenebilir
- ISRIC SoilGrids 2.0, 250 m il özeti (Google Earth Engine, ek dosya) (model_tahmini) — datasets/su_toprak/ek/soilgrids_gee_250m_il_ozet.csv.gz · sha256 bbb427090f5d · izlenebilir
- Copernicus AgERA5 il yıllık özeti (tek hücre) (model_yeniden_analiz_turevi, 2015-2025) — https://doi.org/10.24381/cds.6c68c9bb · sha256 5fdab0397584 · izlenebilir
- Copernicus ERA5-Land il yıllık özeti (tarım alanı ağırlıklı) (model_yeniden_analiz_turevi, 2015-2025) — https://doi.org/10.24381/cds.e2161bac · sha256 c878c60d49e3 · izlenebilir
- CHIRPS il yağış normali 1991-2020 (tarım alanı ağırlıklı) (uydu_istasyon_birlesik, 1991-2020) — datasets/iklim/chirps_il_normal_1991_2020.csv.gz · sha256 e58f18bc054c · izlenebilir
- SPI/SPEI il aylık (CHIRPS + AgERA5 ET₀, il alanı ortalaması) (model_yeniden_analiz_turevi) — datasets/iklim/kuraklik_spi_spei_il_aylik.csv.gz · sha256 36d2f57e1180 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

![Yıllık yağış normali](yagis.svg)

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 38, sayısal bulgu çıkan **12**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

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
