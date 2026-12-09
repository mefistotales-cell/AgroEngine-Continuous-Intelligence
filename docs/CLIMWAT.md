# CLIMWAT değerlendirmesi

Kontrol: 2026-12-09.

CLIMWAT, FAO'nun CROPWAT ile kullanılmak üzere derlediği aylık iklim istasyonu paketidir. Bu deponun aradığı 2015–2025 günlük seri değildir.

## Ne bulundu

Güncel sayfa açıldı: https://www.fao.org/land-water/resources/tools/software/climwat/en (sayfa `last-modified` 2026-11-18). Sayfa, CLIMWAT 2.0'ın 5.000'den fazla istasyon için uzun dönem aylık ortalama verdiğini yazar: en yüksek ve en düşük sıcaklık, bağıl nem, rüzgâr, güneşlenme, radyasyon, yağış, etkili yağış ve Penman–Monteith ET₀. Dönem için sayfa 1971–2000'i, o yoksa 1975'ten sonra biten en az 15 yılı anar. Kaynak FAO Agromet grubu diye geçer.

İndirme bağlantısı: https://www.fao.org/fileadmin/user_upload/faowater/Applications/CLIMWAT2.zip

- HTTP 200, `Content-Length` 9.804.876, `Last-Modified` 14 Temmuz 2018.
- Zipin içinde tek dosya var: `CLIMWAT_2.0_for_CROPWAT_Setup.EXE` (9.846.237 bayt).
- Ayrı CSV, NetCDF veya metin veritabanı yok. Kurulum dosyası açılmadı, depoya konmadı.

CROPWAT 8.0 sayfası: https://www.fao.org/land-water/resources/tools/software/cropwat/en

İndirme: https://www.fao.org/fileadmin/user_upload/faowater/Applications/CRW8.ZIP (HTTP 200, 3.472.818 bayt, aynı `Last-Modified`). Bu da program paketidir.

## Eski adresler

| Adres | Sonuç (2026-12-09) |
|---|---|
| https://www.fao.org/land-water/databases-and-software/climwat-for-cropwat/en/ | HTTP 404 |
| https://www.fao.org/land-water/databases-and-software/cropwat/en/ | HTTP 404 |
| http://www.fao.org/nr/water/infores_databases_climwat.html | Yönlenip https://www.fao.org/land-water/en/ açıldı. CLIMWAT verisi yok. |

www.fao.org robots.txt aynı gün okundu. CLIMWAT yolunu yasaklayan satır görülmedi.

## Sonuç

İndirilebilir bir CLIMWAT veri dosyası yok. Eldeki paket Windows kurulum programı. İçindeki istasyon değerleri bu yüzden okunmadı ve depoya yazılmadı. 2015–2025 günlük sıcaklık, yağış veya çim minimumu sağlamaz.
