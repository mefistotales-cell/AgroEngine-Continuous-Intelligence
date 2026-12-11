# Türkiye yem besin değerleri: USDA FoodData Central ile kıyas (açık referans, CC0 1.0)

Referans: USDA ARS FoodData Central, SR Legacy (April 2018), CC0 1.0 (kamu malı). ABD örnekleri, insan gıdası analizi; HP N × 6,25'e, mineraller KM temeline tanımsal olarak çevrildi (`scripts/usda_fdc_yem_referans.py`). Referans değerler Türkiye değeri yerine kullanılmaz. Sapma, hata kanıtı değildir; çeşit, iklim ve yöntem farkını da gösterebilir. Eşikler ön taramadır (≤%10 yakın, %10-25 orta, >%25 kontrol).

Dosya: okundu (114 referans değer).

## Özet

- Referans tablolardaki yem: 9; Türkiye'de kaynaklı ölçümü olan: 9 (eşleşen 6 Türkiye yemi).
- Eşleşen yemlerde parametre durumu: Türkiye ölçümü yok 60, kıyaslandı (temel uyumlu) 6, referansta yok 54, temel belirtilmemiş (yön göstergesi) 12.
- Büyük sapma (kontrol edilmeli): 0.

## Yem sınıfına göre kapsam

| Sınıf | Referans yem | Türkiye ölçümü olan | Eksik |
|---|---:|---:|---:|
| kuspe | 1 | 1 | 0 |
| tahil | 7 | 7 | 0 |
| yan_urun | 1 | 1 | 0 |

## Türkiye ölçümü olan yemlerde ölçülmemiş parametreler

| Türkiye yemi | Öncelik | Eksik parametre sayısı | Eksik parametreler |
|---|---|---:|---|
| Buğday | normal | 10 | Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn |
| Buğday (dane) | normal | 10 | Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn |
| Buğday kepeği | normal | 10 | Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn |
| Dane mısır | normal | 10 | Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn |
| Mısır | normal | 10 | Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn |
| Soya fasulyesi küspesi (SFK) | normal | 10 | Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn |

## Ölçülen değerlerin referansla kıyası (temel uyumlu)

| Türkiye yemi | Parametre | Birim | Türkiye ort. (kayıt) | Referans ort. [aralık] | Fark % | Değerlendirme |
|---|---|---|---|---|---:|---|
| Buğday | KM  | % | 88.415 (2) | 88.507 [86.9-90.43] | -0.1 | referans aralığında |
| Buğday (dane) | KM  | % | 90.0 (1) | 88.507 [86.9-90.43] | 1.7 | referans aralığında |
| Buğday kepeği | KM  | % | 87.827 (3) | 90.11 [90.11-90.11] | -2.5 | yakın (≤%10) |
| Dane mısır | KM  | % | 88.14 (2) | 89.63 [89.63-89.63] | -1.7 | yakın (≤%10) |
| Mısır | KM  | % | 86.585 (2) | 89.63 [89.63-89.63] | -3.4 | yakın (≤%10) |
| Soya fasulyesi küspesi (SFK) | KM  | % | 88.858 (4) | 93.06 [93.06-93.06] | -4.5 | yakın (≤%10) |

## Temeli yazılmamış Türkiye değerleri (yön göstergesi)

Makale temeli (KM / yaş) yazmamış. Fark iki temele göre verilir. Bu raporda temel belirlenmez; makalenin kendisinden doğrulanmalıdır.

| Türkiye yemi | Parametre | Türkiye ort. | Fark % (KM ref.) | Fark % (yaş eşdeğeri) | Yakın olduğu temel |
|---|---|---|---:|---:|---|
| Buğday | HK  | 3.16 | 68.0 | 89.8 | ayırt edilemez |
| Buğday | HP  | 13.285 | -11.2 | 0.3 | ayırt edilemez |
| Buğday (dane) | HK  | 1.3 | -30.9 | -21.9 | ayırt edilemez |
| Buğday (dane) | HP  | 7.8 | -47.9 | -41.1 | ayırt edilemez |
| Buğday kepeği | HK  | 4.94 | -23.1 | -14.7 | ayırt edilemez |
| Buğday kepeği | HP  | 15.02 | -12.1 | -2.5 | ayırt edilemez |
| Dane mısır | HK  | 1.305 | -2.5 | 8.8 | ayırt edilemez |
| Dane mısır | HP  | 7.71 | -26.6 | -18.2 | ayırt edilemez |
| Mısır | HK  | 1.665 | 24.4 | 38.8 | ayırt edilemez |
| Mısır | HP  | 8.78 | -16.5 | -6.8 | ayırt edilemez |
| Soya fasulyesi küspesi (SFK) | HK  | 6.117 | 2.0 | 9.6 | ayırt edilemez |
| Soya fasulyesi küspesi (SFK) | HP  | 45.843 | -13.3 | -6.8 | ayırt edilemez |

## Öneri projeleri için aday ölçüm ihtiyaçları

Proje taslağına girdi olmak için hazırlanmıştır; öneri değildir. Taslak hazırlanırken altı soru (`app/comparison/decision.py`) ayrıca cevaplanır. Maliyet, sorumlu kurum ve başarısızlık olasılığı için burada kanıt yoktur: **kanıt gerekli**.

1. **Diğer eşleşen yemlerde (tahıl, küspe, tavuk unu) mineral içeriği**: Buğday, Buğday (dane), Buğday kepeği, Dane mısır, Mısır, Soya fasulyesi küspesi (SFK). Parametreler: Ca, Cu, Fe, K, Mg, Mn, Na, P, Se, Zn.
2. **Temeli yazılmamış Türkiye değerlerinin kaynağından doğrulanması (KM / yaş)**: Buğday, Buğday (dane), Buğday kepeği, Dane mısır, Mısır, Soya fasulyesi küspesi (SFK). Parametreler: HK, HP.

## Türkiye ölçümü hiç olmayan referans yemler


Bulunamamak yokluğun kanıtı değildir. Yalnızca bu hazinedeki 603 kaynaklı Türkiye satırına göre eksiktir; Türkiye'de yayımlanmış ama hazineye girmemiş ölçümler olabilir.
