# İstasyon ölçümü ile AgERA5 karşılaştırması (Adana, Mersin)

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
