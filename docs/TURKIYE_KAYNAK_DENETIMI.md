# Türkiye kaynakları: erişim ve bilgi aktarım denetimi (V7 Türkiye, Aşama 1)

Tarih: 13 Aralık 2026.

Veri: `data` dalı.
- `archive/server-status.json`: sunucu dışa aktarımı, 13 Aralık 05:13 UTC.
- `archive/research.duckdb`: tablolar `server_source_status`, `kaynak_ortam_basari`, `server_packages`,
  `intake_versions`, `target_progress`.
- Okuma kodu, yerel ortamda bir kez çalıştırıldı. Robots kapısı dahildi ve hiçbir engel aşılmadı.

Bu denetim kod değiştirmez, kaynak eklemez. Bulgular Aşama 2'nin girdisidir.

## Özet

| Ölçüt | Değer |
|---|---|
| Sunucunun son döngüsü (04:56 UTC), bütün kaynaklar | 130 / 168 başarılı. Döngü hatasız; 1350 haber adayı |
| Sunucu kaynak kullanımı | Boş bellek 3,1 GB (toplam 3,9 GB), boş disk 70 GB, yük 0,11 |
| Paket aktarımı | 3 paket alındı, 3 işlendi. 0 mükerrer, 0 bozuk |
| Kayıtlı Türkiye haber kaynağı | 15 kayıt; **12 benzersiz** (TarımTürk'ün 4 akışı tek kaynak) |
| Sunucudan gelen Türkiye haber adayı | 20 / 1350 |
| V7 §3'teki merkezi kurumlardan sistemde geçen | 18 / 30 (5'i yalnız aday/envanter listesinde) |

Sonuç: **aktarım zincirinde kayıp yok.** "ok" görünüp aday üretmeyen akışların her birinin açıklanabilir bir nedeni
var (aşağıda). Asıl eksik kapsam:
- 12 benzersiz Türkiye haber kaynağı, V7'nin ilk aşama hedefi olan 100'ün çok altında.
- Merkezi kurumların 12'si için hiçbir kanal yok.

## Kaynak bazında (sunucu son döngüsü ve yerel ölçüm)

| Kaynak | Sunucu | Sunucu adayı | Ham akış → geçen (yerel) | Neden / not |
|---|---|---|---|---|
| TarımTürk – Genel | ok | 8 | 20 → 8 | 12 öğe 30 günlük pencere dışında |
| TarımTürk – Bitkisel / Ekonomi / Hayvancılık | ok | 0 | 50 → 1, 50 → 5, 50 → 2 | Geçen 8 öğenin **hepsi** Genel akışta da var; sunucu tekilleştiriyor. Kayıp değil. Tek kaynak sayılmalı (V7 §29) |
| SETBİR | ok | 4 | 10 → 4 | Seyrek yayın; en yeni 17 Kasım |
| Agro TV | ok | 3 | 40 → 3 | Pencere dışı 37 |
| Anadolu Ajansı – Tarım süzgeci | ok | 2 | 30 → 2 | Genel ekonomi akışı; tarım süzgecinden 28 öğe elendi (tasarım gereği) |
| TÜRİB | ok | 2 | 10 → 2 | En yeni 24 Kasım |
| Ulusal Süt Konseyi | ok | 1 | 10 → 1 | En yeni 4 Aralık. Maliyet PDF'i ayrıca `cost_observations`'a giriyor (33 satır) |
| TÜBİTAK | ok | 0 | 10 → 0 | 10 öğenin hepsi tarım süzgecinden elendi. Genel bilim haberi; tarım verimi düşük |
| TKDK | ok | 0 | — | Sunucu okudu ama aday çıkmadı. Bulut IP'sinden bağlantı sıfırlanıyor (yerel ölçüm yapılamadı) |
| TÜİK | sitemap_no_dated_news | 0 | — | Erişilebilir, ama tarihli haber listesi yok. TÜİK verisi ayrı kanaldan geliyor (SDMX) |
| TMO | no_feed_discovered | 0 | — | Erişilebilir; akış bulunamadı |
| TCMB | no_feed_discovered | 0 | — | Erişilebilir; akış bulunamadı |
| Tarım ve Orman Bakanlığı | robots yasağı | 0 | — | Ana sayfa robots.txt ile kapalı; uyuluyor. Alt alan `arastirma.tarimorman.gov.tr` (TEPGE) belge kanalından okunuyor |

TÜİK, TMO, TCMB, TAGEM ve DSİ için liste sayfası keşfi #381'de. Keşif sunucuda 24 saatte bir çalışacak.

## Haber dışı Türkiye kanalları (aktarım var)

| Kanal | Hazinedeki karşılığı |
|---|---|
| TÜİK SDMX (`tuik_sdmx` adımı) | `target_progress`: 169.648 otomatik seri gözlemi. Ayrıca girdi fiyat endeksi 5427, üretici fiyatı 2746, işçilik ücreti 844 satır |
| TEPGE ürün ve durum-tahmin raporları | `cost_observations` (ör. Çay 2025, Süt 2025) |
| Ulusal Süt Konseyi maliyet PDF'i | `cost_observations`: 33 satır |
| DergiPark makale dosyaları | `cost_observations`: 69 satır (2 makale) |
| Türkiye araması (`turkey_search`) | `turkey_candidates`: 568 aday. DuckDuckGo'da 2 CAPTCHA (aşılmadı) |
| 81 il bölgesel istatistik | `target_progress` → `regional_statistics` (ör. Adana 9222 satır) |

## V7 §3 merkezi kurumların kapsamı (yapılandırma ve kod taraması)

- **Kanalı olanlar (13):** TÜİK, Tarım ve Orman Bakanlığı (TEPGE alt alanı), TAGEM (belge), TEPGE, DSİ (su-toprak
  verisi), MGM (istasyon), TMO, TKDK, TÜBİTAK, TCMB, TÜRİB, EPDK (girdi fiyatları), Resmî Gazete (destek ve don
  kararları).
- **Yalnız aday ya da envanter listesinde (5):** TİGEM, Et ve Süt Kurumu, TARSİM, YÖK, SBB.
- **Hiç geçmeyenler (12):** KOSGEB, Ticaret Bakanlığı, Sanayi ve Teknoloji Bakanlığı, Enerji Bakanlığı, EPİAŞ, BDDK, SGK,
  TSE, TÜRKPATENT, MTA, AFAD, OGM.

Bu tablo depodaki yapılandırma ve kodun metin taramasıdır. "Kanalı var" ifadesi, o kanalın sürekli veri ürettiği
anlamına gelmez. Her kurumun gerçek okuma durumu Aşama 2'de kurum kurum doğrulanacak.

## Bulgular

1. **Aktarım sağlam.** Sunucu, paket ve hazine arasında kayıp, bozuk paket ya da mükerrer kayıt yok.
2. **"ok", bilgi üretti anlamına gelmiyor.** Akış okunuyor ama 30 günlük pencere ya da tarım süzgeci nedeniyle 0 aday
   çıkabiliyor (TÜBİTAK, TarımTürk alt akışları). Günlük rapor (V7 §31), "başarılı" ile "bilgi üreten" kaynakları
   ayrı saymalı.
3. **Mükerrer sayım.** TarımTürk 4 kayıtla görünüyor; benzersiz kaynak sayısı 12. V7 §29 hedefleri benzersiz
   kurum ve akış üzerinden sayılmalı.
4. **Ortam başarı kaydı tek taraflı.** `kaynak_ortam_basari` tablosunda yalnız sunucu satırları var (13 Aralık).
   Yönlendirmede "github" olan TÜİK, TMO, TCMB ve Bakanlık için GitHub ortamı satırı yok. V7 §25 iki ortam için ayrı
   kayıt istiyor; GitHub tarafının bu tabloya yazıp yazmadığı Aşama 2'de doğrulanmalı.
5. **Geçmiş bilgi.** Haber kanalı 30 günlük pencereyle çalışıyor; tasarımı böyle. V7'nin istediği 2015–2026 geçmiş
   araştırma ve raporları haber kanalından gelmez. Belge ve bilim kanalları (TEPGE, TAGEM, DergiPark, AGRIS ODS
   Türkiye sağlayıcıları) bunun için genişletilmeli.
6. **Kapsam açığı.** 12 benzersiz haber kaynağı ve 13 kanallı kurum var; ilk aşama hedefi 100 benzersiz kaynak.

## Aşama 2 için öneriler (sırayla)

1. #381'in keşif sonucuyla TÜİK, TMO, TCMB, TAGEM ve DSİ'nin liste adreslerini kayda yazmak.
2. `kaynak_ortam_basari` tablosunun GitHub tarafındaki yazımını doğrulamak (bulgu 4).
3. Günlük rapora "bilgi üreten kaynak" ve "benzersiz kaynak" sayılarını eklemek (bulgu 2 ve 3).
4. Hiç geçmeyen 12 kurum için izinli kanal keşfi; sıra V7 §24'teki önceliğe göre: API, açık veri, RSS, site haritası,
   liste sayfası.
5. AGRIS ODS'deki 24 Türkiye sağlayıcısını bilim zincirine bağlamak (CC BY 4.0, FAO'nun makine erişimi kanalı).
   Robots yorumu editör kararıdır; bkz. `docs/COZUM_KESFI.md`.
