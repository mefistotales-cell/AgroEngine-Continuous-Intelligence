# Motor devri

Kapsam: turkiye_81_il (81 il).
Değerler depodaki kayıtlardan kopyalandı. Talep miktarı kaynakta yoksa olculemedi.

- Giren: 3927
- İşlenen: 3927
- Tutar: True

## Motorlar

- ortak_muhakeme: görev 1682, üretilen 0, tüketilen 1662, başarılı 1682, hata 0, kaynakli_cikti 1660
- agtech_arastirma: görev 516, üretilen 0, tüketilen 513, başarılı 516, hata 0, maliyet_degeri_tasiyan 513
- hayvancilik_arastirmasi: görev 1166, üretilen 603, tüketilen 225, başarılı 1166, hata 0, olculu_besin 603
- ekonomik_veri: görev 1682, üretilen 516, tüketilen 1149, başarılı 1682, hata 0, kaynakli_fiyat 513
- bolgesel_urun_takvimleri: görev 563, üretilen 563, tüketilen 0, başarılı 563, hata 0, penceresi_dolu 546

## Devir matrisi (gönderilen / tüketilen)

| | ortak_muhakeme | agtech_arastirma | hayvancilik_arastirmasi | ekonomik_veri | bolgesel_urun_takvimleri |
|---|---|---|---|---|---|
| ortak_muhakeme | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| agtech_arastirma | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 |
| hayvancilik_arastirmasi | 603/603 | 0/0 | 0/0 | 603/603 | 0/0 |
| ekonomik_veri | 516/513 | 516/513 | 0/0 | 0/0 | 0/0 |
| bolgesel_urun_takvimleri | 563/546 | 0/0 | 563/225 | 563/546 | 0/0 |

## Ret nedenleri

- bolgesel_urun_takvimleri->ekonomik_veri:pencere_yok: 17
- bolgesel_urun_takvimleri->hayvancilik_arastirmasi:pencere_yok: 17
- bolgesel_urun_takvimleri->hayvancilik_arastirmasi:yem_bitkisi_degil: 321
- bolgesel_urun_takvimleri->ortak_muhakeme:pencere_yok: 17
- ekonomik_veri->agtech_arastirma:deger_yok: 3
- ekonomik_veri->ortak_muhakeme:deger_yok: 3

## Eşzamanlılık

- Önce (tek motor kuyruğu) ortalama: 0.953, verim/saat 126184782.0
- Sonra (motor başına kuyruk) ortalama: 1.063, verim/saat 122256825.1
- Ortalama çalışan: 1.063
- Tepe: 2
- Boş slot %: 78.73
- Verim (iş/saat): 122256825.1
- Bellek zirvesi (KB, bu süreç): 161136

## Kilit

- Üretim yazımı kilit hatası: 0
- Zaman aşımı: 0
- Bekleme sayısı: 22
- Toplam bekleme ms: 125.113
- Önceki yol kilit hatası: 4
- Sonraki yol kilit hatası: 0, kayıp satır 0

## Çelişki

yok, 0

## Atlananlar

yok, 0
