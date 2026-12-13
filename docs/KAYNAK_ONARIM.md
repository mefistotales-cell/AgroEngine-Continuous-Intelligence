# Erişilemeyen kaynakların onarımı (13 Aralık 2026)

Sunucunun son okumasında başarısız 35 kaynak. Hatalar hazinedeki `kaynak_ortam_basari` tablosundan alındı (sunucu ortamı, 13 Aralık 2026).

## Sunucuda nasıl ilerler

Sunucu ilkesiyle bu kaynakları artık GitHub okumuyor. Onarım sunucuda iki adımda yapılır.

1. **Onarım keşfi.** `step onarim_kesfi` günde bir kez çalışır: `app.kaynak_kesfi --basarisiz`. Son 3 günde sunucuda hiç okunamamış kayıt kaynaklarını ölçer, en çok 40 kaynak.
   - Ana sayfadaki tarihli bağlantı gruplarını bulur.
   - Liste okuyucusunu ve üretim okuyucusunu dener.
   - Gerçek robots yasağı olan kaynağa istek göndermez.
   - Sonuç `onarim-kesfi.json` dosyasına, oradan sunucu paketiyle `server-status.json` → `onarim_kesfi` alanına gelir.
2. **Kayda işleme.** Ölçümde tarihli öğe veren liste adresi ve deseni insan incelemesiyle PR'da kayda girer. TMO bu yolla onarıldı.

Engeller aşılmaz: robots yasağı, 403/402 ve ücretli erişim olduğu gibi kalır.

## Özet

| Sınıf | Kaynak |
|---|---|
| Akış / haber haritası yok | 12 |
| Erişim engeli (403/402) | 11 |
| Ağ / sertifika | 4 |
| Akış adresi bozuk | 3 |
| Robots yasağı | 2 |
| Hız sınırı (429) | 1 |
| Alan adı taşındı | 1 |
| Onarıldı | 1 |

## Kaynak başına

| Kaynak | Sınıf | Son sunucu hatası | Yol |
|---|---|---|---|
| Agbiz South Africa | Akış / haber haritası yok | no_feed_discovered | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Dairy Australia | Akış / haber haritası yok | sitemap_no_dated_news | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| EU Agri-food Data | Akış / haber haritası yok | no_feed_discovered | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Embrapa | Akış / haber haritası yok | sitemap_no_dated_news | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Farmers Weekly | Akış / haber haritası yok | sitemap_no_dated_news | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| INRAE | Akış / haber haritası yok | sitemap_no_dated_news | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Meat & Livestock Australia | Akış / haber haritası yok | no_feed_discovered | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Notícias Agrícolas | Akış / haber haritası yok | sitemap_no_dated_news | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| TÜİK | Akış / haber haritası yok | sitemap_no_dated_news | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| USDA FAS | Akış / haber haritası yok | no_feed_discovered | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Çin Tarım Bakanlığı | Akış / haber haritası yok | no_feed_discovered | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Çin İstatistik Bürosu | Akış / haber haritası yok | no_feed_discovered | Onarım keşfi ana sayfadaki tarihli bağlantı gruplarından liste okuyucu adayı ölçer. |
| Fruitnet | Akış adresi bozuk | boş gövde: no element found: line 1, column 0 | Kayıtlı akış adresi çalışmıyor. Onarım keşfi ana sayfadan yeni akış ya da liste adayı arar. |
| IFPRI | Akış adresi bozuk | akış yerine HTML sayfası: mismatched tag: line 7, column 9 | Kayıtlı akış adresi çalışmıyor. Onarım keşfi ana sayfadan yeni akış ya da liste adayı arar. |
| TAGEM | Akış adresi bozuk | HTTP Error 404: NOT FOUND | Kayıtlı akış adresi çalışmıyor. Onarım keşfi ana sayfadan yeni akış ya da liste adayı arar. |
| ICRAF | Alan adı taşındı | Redirect outside approved publisher: https://www.landscapealliance.org/ | Kurum başka alan adına yönlendiriyor. Yeni alan adı kurumca doğrulanıp kayda girmeli. |
| AMIS | Ağ / sertifika | robots disallows homepage: erişilemez (bağlantı yok: gaierror: [Errno -5] No address assoc | Alan adı, sertifika ya da zaman aşımı. Onarım keşfi her gün yeniden ölçer. Kalıcıysa adres değişikliği gerekir. |
| CSIRO | Ağ / sertifika | robots disallows homepage: erişilemez (bağlantı yok: SSLError: [SSL: WRONG_VERSION_NUMBER] | Alan adı, sertifika ya da zaman aşımı. Onarım keşfi her gün yeniden ölçer. Kalıcıysa adres değişikliği gerekir. |
| IBGE | Ağ / sertifika | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [SSL: CERTI | Alan adı, sertifika ya da zaman aşımı. Onarım keşfi her gün yeniden ölçer. Kalıcıysa adres değişikliği gerekir. |
| Valencia Fruits | Ağ / sertifika | <urlopen error timed out> | Alan adı, sertifika ya da zaman aşımı. Onarım keşfi her gün yeniden ölçer. Kalıcıysa adres değişikliği gerekir. |
| AgFunderNews | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| AgWeb | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| Agronotizie | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| CIP | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| DairyNZ | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| INIA Uruguay | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| IWMI | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| Morning Ag Clips | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| RealAgriculture | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| Successful Farming | Erişim engeli (403/402) | HTTP Error 402: Payment Required | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| Western Producer | Erişim engeli (403/402) | HTTP Error 403: Forbidden | Sunucu IP'si engelli ya da ücretli. Engel aşılmaz. Kurumdan erişim izni ya da başka resmî kanal gerekir. |
| Agronews Castilla y León | Hız sınırı (429) | HTTP Error 429: Too Many Requests | Okuma sıklığı düşürülmeli. Onarım keşfi yeniden ölçer. |
| TMO | Onarıldı | no_feed_discovered | Sunucu keşfinin ölçtüğü liste okuyucusu kayda işlendi (/kurum-haber/). |
| DSİ | Robots yasağı | robots disallows homepage: robots.txt okundu | Engel aşılmaz. Veri resmî kanallardan (TÜİK SDMX, il müdürlükleri, TEPGE) gelir. |
| Tarım ve Orman Bakanlığı | Robots yasağı | robots disallows homepage: robots.txt okundu | Engel aşılmaz. Veri resmî kanallardan (TÜİK SDMX, il müdürlükleri, TEPGE) gelir. |
