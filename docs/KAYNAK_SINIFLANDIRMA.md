# Kaynak sınıflandırma envanteri

Bu belge `config/global_sources.json` dosyasından `python -m app.source_inventory` ile üretilir; elle düzenlenmez.
Sayılar üretim anına aittir; güncel değerler panelin Kaynaklar sekmesinde ve CLI çıktısında dinamik hesaplanır.
Aktif = `enabled: true`, Manuel inceleme = `enabled: false`. Yayın kapalıdır (publish_enabled=false).

## Özet

- Toplam kaynak: **1212**
- Aktif: **1095**
- Manuel inceleme: **117**

## Kaynak türü

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| Araştırma / akademik (`research`) | 723 | 696 | 27 |
| Resmi kurum (`official`) | 294 | 215 | 79 |
| Tarım medyası (`media`) | 121 | 116 | 5 |
| Sektör / birlik (`industry`) | 74 | 68 | 6 |

## Bölge

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| Avrupa | 332 | 283 | 49 |
| Dünya | 260 | 257 | 3 |
| Asya | 147 | 121 | 26 |
| Türkiye | 146 | 144 | 2 |
| Güney Amerika | 110 | 86 | 24 |
| ABD | 86 | 84 | 2 |
| Afrika | 74 | 67 | 7 |
| Okyanusya | 43 | 40 | 3 |
| Kanada | 14 | 13 | 1 |

## Konu alanı (çoklu etiket)

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| science | 753 | 718 | 35 |
| livestock | 601 | 562 | 39 |
| crops | 575 | 556 | 19 |
| policy | 220 | 176 | 44 |
| technology | 138 | 125 | 13 |
| market | 121 | 100 | 21 |
| finance | 113 | 84 | 29 |
| production | 95 | 72 | 23 |
| consumption | 70 | 47 | 23 |
| economics | 55 | 49 | 6 |
| trade | 49 | 37 | 12 |
| machinery | 37 | 34 | 3 |
| feed | 30 | 29 | 1 |
| inputs | 22 | 22 | 0 |

## Veri çekim kanalı

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| API (`api`) | 694 | 694 | 0 |
| RSS (`rss`) | 332 | 332 | 0 |
| belirtilmemiş | 120 | 3 | 117 |
| liste | 60 | 60 | 0 |
| Haber site haritası (`news_sitemap`) | 6 | 6 | 0 |

## Dil

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| en | 877 | 809 | 68 |
| tr | 146 | 143 | 3 |
| es | 72 | 47 | 25 |
| de | 21 | 15 | 6 |
| pt | 21 | 21 | 0 |
| fr | 18 | 15 | 3 |
| it | 12 | 9 | 3 |
| pl | 8 | 8 | 0 |
| da | 7 | 5 | 2 |
| nl | 7 | 6 | 1 |
| el | 5 | 3 | 2 |
| no | 5 | 4 | 1 |
| sv | 4 | 2 | 2 |
| fi | 3 | 3 | 0 |
| ja | 3 | 3 | 0 |
| zh | 2 | 1 | 1 |
| ru | 1 | 1 | 0 |

## Durum

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| Aktif (`active`) | 1095 | 1095 | 0 |
| Manuel inceleme (`manual_review`) | 117 | 0 | 117 |

## Çapraz özet: tür × bölge

| Tür | ABD | Afrika | Asya | Avrupa | Dünya | Güney Amerika | Kanada | Okyanusya | Türkiye |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| industry | 11 | 2 | 0 | 17 | 14 | 6 | 2 | 6 | 16 |
| media | 15 | 1 | 5 | 32 | 36 | 11 | 2 | 3 | 16 |
| official | 17 | 15 | 35 | 105 | 27 | 46 | 7 | 10 | 32 |
| research | 43 | 56 | 107 | 178 | 183 | 47 | 3 | 24 | 82 |
