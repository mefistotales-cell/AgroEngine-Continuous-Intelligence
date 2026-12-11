# Ham veri hazinesi — teslimat alanı
Durum: yalnız arşivleme; işleme ve birleştirme yasak.
11 Aralık 2026. Mevcut config/bilgi_hazinesi_eksikleri.json esas alınır.
## USDA teslimat envanteri
Kullanıcının bildirdiği paketler; dosya baytları henüz GitHub'a aktarılmadı, SHA ve lisans doğrulaması bekliyor.
- Foundation Foods: 2019-04-02, 2019-12-17, 2020-04-29, 2020-10-30, 2021-04-28, 2021-10-28, 2022-04-28, 2022-10-28, 2023-04-20, 2023-10-26, 2024-04-18, 2025-04-24, 2025-12-18, 2026-04-30.
- Survey Foods: 2019-04-02, 2020-03-31, 2020-10-30, 2022-10-28, 2024-10-31.
- Branded Foods: 2023-10-26, 2024-10-31, 2025-04-24, 2025-12-18, 2026-04-30.
- BFPD_csv_07132018.zip.
Kaynak: https://fdc.nal.usda.gov/download-datasets/
Aynı tarihli tekrar yüklemeler SHA doğrulanmadan özdeş kabul edilmez.
## Temin listesi
| Öncelik | Kaynak | Veri |
|---|---|---|
| P0 | https://arastirma.tarimorman.gov.tr/tepge | Ürün maliyetleri |
| P0 | https://data.tuik.gov.tr/ | 81 il üretim, fiyat, işçilik |
| P0 | https://www.tarimorman.gov.tr/TAGEM | Girdi miktarları, saha deneyleri |
| P0 | https://www.tzob.org.tr/ | Girdi ve üretici fiyatları |
| P0 | https://dergipark.org.tr/ | Yerel bilimsel çalışmalar |
| P0 | https://tez.yok.gov.tr/UlusalTezMerkezi/ | Tezler |
| P1 | https://www.turkomp.gov.tr/ | Gıda bileşimi |
| P1 | https://www.feedipedia.org/ | Yem |
| P1 | https://www.feedtables.com/ | Yem |
| P1 | https://ulusalsutkonseyi.org.tr/ | Süt ekonomisi |
| P1 | https://www.tigem.gov.tr/ | Irk ve verim |
| P1 | https://wahis.woah.org/ | Hayvan sağlığı |
| P2 | https://www.dsi.gov.tr/ | Su ve sulama |
| P2 | https://www.mgm.gov.tr/ | İstasyon ölçümleri |
| P2 | https://esdac.jrc.ec.europa.eu/ | Toprak |
| P2 | https://cds.climate.copernicus.eu/ | İklim |
| P2 | https://openalex.org/ | Yayın künyeleri |
| P2 | https://europepmc.org/ | İzinli tam metin |
| P3 | https://comtradeplus.un.org/ | Ticaret |
| P3 | https://data-explorer.oecd.org/ | Politika |
| P3 | https://patentscope.wipo.int/ | Patent |
## Teslimat kuralları
Orijinal dosya adı, kaynak URL, sürüm, tarih, bayt, SHA256, lisans, depolama adresi ve durum kaydedilir. Büyük ZIP dosyaları Git geçmişine girmez; izinli arşiv depolaması kullanılır. Yeniden dağıtım izni belirsiz dosyalar kamuya açılmaz. Erişim engelleri aşılmaz; resmi başvuru veya izinli elle indirme kullanılır.
CSV ayrıştırma, dönüşüm, bilimsel analiz, DuckDB yazımı, motor değişikliği, sunucu/Cloudflare değişikliği, iş akışı değişikliği, #260 müdahalesi ve main birleştirmesi yapılmaz. Editör yeni talimat verene kadar taslak PR olarak kalır.
