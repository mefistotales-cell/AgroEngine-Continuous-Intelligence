# Kaynak durumları

6 Aralık 2026, [CI #47657013677](https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/actions/runs/47657013677), artifact 15990299680. 82 kaynak: 15 RSS, 1 news sitemap, 66 manuel inceleme. FAOSTAT kaydı FAO Newsroom akışına yönelir; doğrudan FAOSTAT veri akışı değildir. Aktif olmak yayın onayı değildir.

| Kaynak | Bölge | Son durum / hata | İşlem |
|---|---|---|---|
| USDA AMS | ABD | robots: TLS hostname mismatch | manual_review |
| USDA ERS | ABD | no_feed_discovered | manual_review |
| USDA FAS | ABD | robots: HTTP 403 | manual_review |
| Iowa State Extension | ABD | no_feed_discovered | manual_review |
| Successful Farming | ABD | failed: HTTP 403 | manual_review |
| AgWeb | ABD | failed: HTTP 403 | manual_review |
| Farm Progress | ABD | failed: HTTP 403 | manual_review |
| Agri-Pulse | ABD | sitemap_no_dated_news | manual_review |
| Feedstuffs | ABD | failed: HTTP 403 | manual_review |
| WATT Poultry | ABD | robots: HTTP 403 | manual_review |
| AgFunderNews | ABD | sitemap_no_dated_news | manual_review |
| Statistics Canada | Kanada | no_feed_discovered | manual_review |
| Agriculture and Agri-Food Canada | Kanada | no_feed_discovered | manual_review |
| Western Producer | Kanada | robots: HTTP 403 | manual_review |
| RealAgriculture | Kanada | failed: HTTP 403 | manual_review |
| Embrapa | Güney Amerika | robots: timeout | manual_review |
| CONAB | Güney Amerika | robots: TLS hostname mismatch | manual_review |
| CEPEA | Güney Amerika | robots: redirect outside publisher | manual_review |
| IBGE | Güney Amerika | robots: TLS certificate chain | manual_review |
| Globo Rural | Güney Amerika | failed: invalid XML | manual_review |
| Notícias Agrícolas | Güney Amerika | sitemap_no_dated_news | manual_review |
| INTA | Güney Amerika | failed: redirect outside publisher | manual_review |
| ODEPA Chile | Güney Amerika | robots: redirect outside publisher | manual_review |
| INIA Uruguay | Güney Amerika | no_feed_discovered | manual_review |
| EU Agri-food Data | Avrupa | no_feed_discovered | manual_review |
| Eurostat | Avrupa | no_feed_discovered | manual_review |
| Teagasc | Avrupa | sitemap_no_dated_news | manual_review |
| AHDB | Avrupa | no_feed_discovered | manual_review |
| Farmers Weekly | Avrupa | sitemap_no_dated_news | manual_review |
| Agriland | Avrupa | sitemap_no_dated_news | manual_review |
| Dairy Global | Avrupa | robots: redirect outside publisher | manual_review |
| All About Feed | Avrupa | robots: redirect outside publisher | manual_review |
| Future Farming | Avrupa | no_feed_discovered | manual_review |
| Profi | Avrupa | failed: HTTP 403 | manual_review |
| Agrarheute | Avrupa | no_feed_discovered | manual_review |
| DLG | Avrupa | sitemap_no_dated_news | manual_review |
| INRAE | Avrupa | sitemap_no_dated_news | manual_review |
| Nieuwe Oogst | Avrupa | no_feed_discovered | manual_review |
| Agrodigital | Avrupa | no_feed_discovered | manual_review |
| Agronotizie | Avrupa | failed: HTTP 403 | manual_review |
| TÜİK | Türkiye | robots: redirect outside publisher | manual_review |
| Tarım ve Orman Bakanlığı | Türkiye | robots: disallowed homepage | manual_review |
| TMO | Türkiye | robots: timeout | manual_review |
| TCMB | Türkiye | no_feed_discovered | manual_review |
| TÜSEDAD | Türkiye | failed: invalid XML | manual_review |
| TKDK | Türkiye | no_feed_discovered | manual_review |
| Tarım Dünyası | Türkiye | RSS doğrulandı: https://www.tarimdunyasi.net/feed/ (6 Aralık 2026) | active |
| Çin Tarım Bakanlığı | Asya | robots: DNS failure | manual_review |
| Çin İstatistik Bürosu | Asya | robots: DNS failure | manual_review |
| MAFF Japan | Asya | robots: DNS failure | manual_review |
| ICAR India | Asya | robots: TLS hostname mismatch | manual_review |
| ILRI | Afrika | no_feed_discovered | manual_review |
| Agbiz South Africa | Afrika | robots: HTTP 404 | manual_review |
| ICRAF | Afrika | failed: redirect outside publisher | manual_review |
| ABARES | Okyanusya | robots: timeout | manual_review |
| CSIRO | Okyanusya | robots: TLS unrecognized name | manual_review |
| DairyNZ | Okyanusya | sitemap_no_dated_news | manual_review |
| Dairy Australia | Okyanusya | sitemap_no_dated_news | manual_review |
| Meat & Livestock Australia | Okyanusya | no_feed_discovered | manual_review |
| Farmonline | Okyanusya | sitemap_no_dated_news | manual_review |
| AMIS | Dünya | robots: DNS failure | manual_review |
| World Bank | Dünya | sitemap_no_dated_news | manual_review |
| CGIAR | Dünya | sitemap_no_dated_news | manual_review |
| AgriBusiness Global | Dünya | sitemap_no_dated_news | manual_review |
| OpenAlex | Dünya | sitemap_no_dated_news | manual_review |
| Crossref | Dünya | failed: response too large | manual_review |

Geçersiz XML döndüren Globo Rural ve TÜSEDAD ile boyut sınırına takılan Crossref adresleri otomatik etkinleştirilmedi. Manuel alternatifler ancak doğrulandıktan sonra etkinleştirilmelidir.

## 6 Aralık 2026 — Türkiye kaynak genişlemesi

Yayıncı RSS adresleri elle doğrulandı (geçerli RSS 2.0, son 7 gün içinde kayıt): Tarımdan Haber (https://www.tarimdanhaber.com/rss), Tarım Dünyası (https://www.tarimdunyasi.net/feed/), Gıda Tarım (https://www.gidatarim.com/feed/). Türkiye'de etkin kaynak sayısı 6'dan 9'a çıktı.

Denenip eklenmeyenler: Tarım Gündem (akış Ekim 2026'dan beri güncellenmiyor), Yeşil Ekonomi (tarım dışı içerik ağırlıklı), AA Ekonomi (genel ekonomi akışı; kara liste filtresi tarım dışı haberleri eleyemez), TZOB, ZMO, Hal Haber, Çiftçi TV (akış bulunamadı veya erişilemedi). TarımTürk Mekanizasyon ve Su ürünleri akışları geçerli ama 30 günlük pencerede kayıt yok (PR #8 sonucu).

## 6 Aralık 2026 — Genel haber akışları için tarım süzgeci

Kaynak kaydına `"filter": "agri_only"` eklenebilir. Bu durumda yalnızca başlığında açık tarım terimi geçen haberler alınır (`app/category_map.py` → `AGRI_TERMS`). Bu süzgeçle iki genel ekonomi akışı eklendi: Ekonomi Gazetesi (`/rss`) ve Anadolu Ajansı Ekonomi (`/tr/rss/default?cat=ekonomi`). Türkiye'de etkin kaynak sayısı 9'dan 11'e çıktı. Süzgeç; "Mısır" (ülke), "yemek", "seramik", "üretici fiyat endeksi" gibi belirsiz kelimeleri bilinçli olarak dışarıda bırakır.
