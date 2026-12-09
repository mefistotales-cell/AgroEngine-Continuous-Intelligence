# İstasyon ölçümü ile AgERA5 karşılaştırması

Kod: `app/istasyon_noaa.py` (`python -m app.istasyon_noaa isle <ham dizin>`, `karsilastir`). Veri: `datasets/iklim/noaa_istasyon_gunluk.csv.gz`, manifest `datasets/iklim/noaa_istasyon_manifest.json`.

## Kaynak

- **NOAA Global Hourly (ISD)**, AWS Open Data; Adana (WMO 17352, Şakirpaşa, 36,98° K 35,28° D, 20 m) ve Mersin (WMO 17340, 36,80° K 34,63° D, 3 m), 2015–2024 saatlik ham kayıtlar (editör paketi, 9 Aralık 2026). Ham dosyalar depoda değil; SHA-256'ları manifestte.
- Ölçümün kökeni MGM'dir (WMO ağı). NOAA, MGM'den **bağımsız kaynak sayılmaz**; AgERA5'ten (model) bağımsızdır. `kaynak_turu = istasyon_olcumu`.
- Bu tablo henüz kayıt sayımına girmez (iklim kaydı il × yıl × gösterge düzeyindedir; istasyon yıllık özetleri ayrı PR).

## Günlük değer kuralları

Yerel gün (Europe/Istanbul). Kalite işareti geçerli saatlik sıcaklık; en az 16 saatlik gözlem ve günün dört 6 saatlik diliminin her birinde gözlem yoksa gün boş. tmax/tmin saatlik gözlemlerin uç değeridir (gerçek ekstremumdan biraz ılımandır). Yağış: 06 UTC raporundaki 24 saatlik toplam; birçok günde rapor olmadığı için (yağışsız gün mü, eksik mi ayırt edilemiyor) **aylık yağış karşılaştırması yapılamadı** (tam ay: 0). Boş değer doldurulmaz.

## Sonuç (yanlılık = AgERA5 − istasyon, °C)

| İl | Gösterge | Gün | Yanlılık | Ort. mutlak hata | KOKH | r |
|---|---|---|---|---|---|---|
| Adana | tmax_c | 3632 | -0.69 | 1.75 | 2.06 | 0.986 |
| Adana | tmin_c | 3632 | -1.34 | 1.57 | 1.90 | 0.984 |
| Adana | tmean_c | 3632 | -1.15 | 1.43 | 1.70 | 0.992 |
| Mersin | tmax_c | 3558 | -8.95 | 8.95 | 9.56 | 0.972 |
| Mersin | tmin_c | 3558 | -12.55 | 12.55 | 12.66 | 0.979 |
| Mersin | tmean_c | 3558 | -10.85 | 10.85 | 11.11 | 0.982 |

**Okuma:**
- İki ilde de günlük seyir çok iyi tutuyor (r ≥ 0,97): model sıcak ve soğuk günleri doğru sırada veriyor.
- **Mersin'de AgERA5 tek hücresi istasyondan ortalama yaklaşık 11 °C daha soğuk.** Olası neden: tek hücre Mersin'in alan ağırlıklı merkezindedir (36,70° K 33,83° D), istasyondan yaklaşık 72 km batıda, Toros'un iç kesiminde; istasyon kıyıda, 3 m'dedir. Hücrenin rakımı bu çalışmada ölçülmedi. Model yanlış değildir; ölçtüğü yer tarımın yapıldığı kıyı ovası değildir.
- Adana'da fark küçüktür (AgERA5 yaklaşık 1 °C soğuk); il merkezi noktası istasyondan yaklaşık 54 km kuzeydoğudadır.
- **Sonuç:** İl merkezi tek hücresi dağlık ve kıyı illerinde tarım alanını temsil etmez. Eşik göstergeleri (don günü, sıcak gün) bu yüzden ciddi sapar (aşağıda). İl ortalaması ya da tarım alanı ağırlıklı ortalama gereklidir (editör kararı: tek hücre ve il ortalaması yan yana).

## Eşik günleri (yıl başına; ikisinde de değeri olan günler)

| İl | Yıl | Don günü istasyon | Don günü AgERA5 | Sıcak gün (≥35 °C) istasyon | Sıcak gün AgERA5 |
|---|---|---|---|---|---|
| Adana | 2015 | 2 | 3 | 35 | 55 |
| Adana | 2016 | 9 | 11 | 42 | 60 |
| Adana | 2017 | 5 | 11 | 46 | 67 |
| Adana | 2018 | 0 | 1 | 31 | 56 |
| Adana | 2019 | 0 | 4 | 43 | 60 |
| Adana | 2020 | 3 | 4 | 63 | 82 |
| Adana | 2021 | 1 | 4 | 48 | 75 |
| Adana | 2022 | 3 | 8 | 36 | 64 |
| Adana | 2023 | 0 | 2 | 50 | 59 |
| Adana | 2024 | 0 | 0 | 75 | 82 |
| Mersin | 2015 | 0 | 130 | 3 | 0 |
| Mersin | 2016 | 0 | 115 | 2 | 0 |
| Mersin | 2017 | 0 | 115 | 2 | 0 |
| Mersin | 2018 | 0 | 86 | 1 | 0 |
| Mersin | 2019 | 0 | 120 | 1 | 0 |
| Mersin | 2020 | 0 | 112 | 9 | 0 |
| Mersin | 2021 | 0 | 108 | 0 | 0 |
| Mersin | 2022 | 0 | 108 | 0 | 0 |
| Mersin | 2023 | 0 | 111 | 2 | 0 |
| Mersin | 2024 | 0 | 103 | 0 | 0 |

Mersin kıyısında hiç don günü ölçülmemişken tek hücre yılda 86–130 don günü veriyor. Don ve sıcak gün göstergeleri tek hücreden **il düzeyinde yorumlanmamalı**.

## Sınırlılıklar

- İki istasyon, iki il. Adana istasyonu havalimanıdır (Şakirpaşa).
- AgERA5 değerleri istasyonun hücresinden değil, il merkezi hücresinden; istasyon hücresi için ham AgERA5 dosyaları (editörün kutusunda) gerekir.
- Saatlik uç değerden türetilen tmax/tmin, günlük gerçek ekstremumdan biraz ılımandır.

## GHCN-Daily (NOAA günlük arşivi), 2015–2025

Kaynak: NOAA GHCN-Daily, AWS açık arşivi (`noaa-ghcn-pds`, toplu indirme için yayımlanmış; NOAA sitesine istek yok). Editör paketi, 9 Aralık 2026; arşiv 9 Kasım 2026'ya kadar. Kod: `python -m app.istasyon_noaa ghcn-isle <dizin> <il sınırı geojson>`. Veri: `datasets/iklim/noaa_ghcn_gunluk_2015_2025.csv.gz` (istasyon × gün: tmax, tmin, tavg, yağış; kalite bayraklı 193 değer alınmadı), istasyon listesi `datasets/iklim/noaa_ghcn_istasyon.csv`.

- **Kapsam:** 59 Türkiye istasyonu; 2015–2025 arasında sıcaklık verisi olan il **54**, bu dönemde en az 3.000 günlük tmax'ı olan il yalnız **12** (Artvin, Ağrı, Bolu, Denizli, Muğla, Nevşehir, Niğde, Sakarya, Sinop, Tekirdağ, Çorum, İzmir). 81 ilin geri kalanında istasyon yok ya da veri kesik. GHCN, MGM arşivinin yerini tutmaz.
- **İl ataması:** istasyon koordinatı geoBoundaries il sınırında (2 kıyı istasyonu, Rize ve Kartal, yuvarlanmış koordinatla denize düştüğü için en yakın il sınırına, 0,2 km içinde). Paketteki ada ve yaklaşık sınıra dayalı atamayla 59/59 aynı.
- **Çapraz denetim (Mersin 17340, aynı istasyon iki arşivde):** GHCN ile saatlikten türettiğimiz ISD değerleri: tmax r 0,999, yanlılık +0,38 °C; tmin r 0,999, yanlılık −0,24 °C (beklenen yön: saatlik uç değer gerçek ekstremumdan ılımandır); aynı gün yağış r 0,964. ISD işlemesi doğrulandı.

### AgERA5 il merkezi tek hücresi ile (yanlılık / KOKH / r; AgERA5 − istasyon)

| İstasyon | İl | Gün | tmax °C | tmin °C | Tam ay | Aylık yağış mm |
|---|---|---|---|---|---|---|
| TUM00017130 ANKARA/CENTRAL | Ankara | 2972 | -1.84 / 2.12 / 0.996 | -1.72 / 2.09 / 0.988 | 32 | +3.92 / 20.86 / 0.684 |
| TUM00017340 MERSIN | Mersin | 2179 | -9.26 / 9.93 / 0.967 | -12.33 / 12.44 / 0.981 | 78 | -12.42 / 58.36 / 0.853 |
| TUM00017370 ISKENDERUN | Hatay | 1863 | +0.48 / 3.34 / 0.966 | -3.90 / 4.28 / 0.972 | 33 | -6.02 / 26.85 / 0.863 |
| TUW00033308 INCIRLIK | Adana | 360 | -0.76 / 2.30 / 0.981 | -0.54 / 1.65 / 0.979 | 1 | — |

### Don günü (istasyon / AgERA5 tek hücre, yıl başına)

| İl | Yıl: istasyon/AgERA5 |
|---|---|
| Ankara | 2015: 53/82, 2016: 62/74, 2017: 45/69, 2018: 29/41, 2019: 38/54, 2020: 32/57, 2021: 37/68, 2022: 49/77, 2023: 36/56, 2024: 25/55, 2025: 50/83 |
| Mersin | 2015: 1/107, 2016: 0/86, 2017: 0/92, 2018: 0/76, 2019: 0/97, 2020: 0/96, 2021: 0/94, 2022: 0/90, 2023: 0/101, 2024: 0/82, 2025: 0/115 |
| Hatay | 2015: 0/2, 2016: 0/6, 2017: 0/5, 2018: 0/0, 2019: 0/0, 2020: 0/3, 2021: 0/0, 2022: 0/0, 2023: 0/0, 2024: 0/0, 2025: 0/4 |

**Okuma:** Ankara'da tek hücre 1,7–1,8 °C soğuk ve don gününü yaklaşık 1,5 kat fazla veriyor; Mersin'de istasyon 11 yılda 1 don günü ölçmüşken tek hücre yılda 76–115 veriyor. Aylık yağışta günlük ilişki iyi (r 0,68–0,86) ama tutarlar sapıyor. İl düzeyi yorumdan önce il ortalaması ya da tarım alanı ağırlıklı değer gerekir.
