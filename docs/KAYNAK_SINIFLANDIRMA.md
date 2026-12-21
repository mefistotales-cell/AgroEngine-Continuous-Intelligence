# Kaynak sınıflandırma envanteri

Bu belge `config/global_sources.json` dosyasından `python -m app.source_inventory` ile üretilir; elle düzenlenmez.
Sayılar üretim anına aittir; güncel değerler panelin Kaynaklar sekmesinde ve CLI çıktısında dinamik hesaplanır.
Aktif = `enabled: true`, Manuel inceleme = `enabled: false`. Yayın kapalıdır (publish_enabled=false).

## Özet

- Toplam kaynak: **1212**
- Aktif: **1033**
- Manuel inceleme: **179**

## Kaynak türü

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| Araştırma / akademik (`research`) | 723 | 688 | 35 |
| Resmi kurum (`official`) | 294 | 169 | 125 |
| Tarım medyası (`media`) | 121 | 110 | 11 |
| Sektör / birlik (`industry`) | 74 | 66 | 8 |

## Bölge

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| Avrupa | 332 | 249 | 83 |
| Dünya | 260 | 255 | 5 |
| Asya | 147 | 114 | 33 |
| Türkiye | 146 | 142 | 4 |
| Güney Amerika | 110 | 74 | 36 |
| ABD | 86 | 84 | 2 |
| Afrika | 74 | 65 | 9 |
| Okyanusya | 43 | 38 | 5 |
| Kanada | 14 | 12 | 2 |

## Konu alanı (çoklu etiket)

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| science | 753 | 709 | 44 |
| livestock | 601 | 543 | 58 |
| crops | 575 | 546 | 29 |
| policy | 220 | 145 | 75 |
| technology | 138 | 114 | 24 |
| market | 121 | 92 | 29 |
| finance | 113 | 68 | 45 |
| production | 95 | 60 | 35 |
| consumption | 70 | 33 | 37 |
| economics | 55 | 48 | 7 |
| trade | 49 | 33 | 16 |
| machinery | 37 | 33 | 4 |
| feed | 30 | 26 | 4 |
| inputs | 22 | 21 | 1 |

## Veri çekim kanalı

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| API (`api`) | 663 | 663 | 0 |
| RSS (`rss`) | 322 | 322 | 0 |
| belirtilmemiş | 182 | 3 | 179 |
| liste | 39 | 39 | 0 |
| Haber site haritası (`news_sitemap`) | 6 | 6 | 0 |

## Dil

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| en | 877 | 775 | 102 |
| tr | 146 | 141 | 5 |
| es | 72 | 37 | 35 |
| de | 21 | 12 | 9 |
| pt | 21 | 17 | 4 |
| fr | 18 | 14 | 4 |
| it | 12 | 8 | 4 |
| pl | 8 | 7 | 1 |
| da | 7 | 3 | 4 |
| nl | 7 | 4 | 3 |
| el | 5 | 2 | 3 |
| no | 5 | 4 | 1 |
| sv | 4 | 2 | 2 |
| fi | 3 | 2 | 1 |
| ja | 3 | 3 | 0 |
| zh | 2 | 1 | 1 |
| ru | 1 | 1 | 0 |

## Durum

| Değer | Toplam | Aktif | Manuel inceleme |
|---|---:|---:|---:|
| Aktif (`active`) | 1033 | 1033 | 0 |
| Manuel inceleme (`manual_review`) | 179 | 0 | 179 |

## Çapraz özet: tür × bölge

| Tür | ABD | Afrika | Asya | Avrupa | Dünya | Güney Amerika | Kanada | Okyanusya | Türkiye |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| industry | 11 | 2 | 0 | 17 | 14 | 6 | 2 | 6 | 16 |
| media | 15 | 1 | 5 | 32 | 36 | 11 | 2 | 3 | 16 |
| official | 17 | 15 | 35 | 105 | 27 | 46 | 7 | 10 | 32 |
| research | 43 | 56 | 107 | 178 | 183 | 47 | 3 | 24 | 82 |
