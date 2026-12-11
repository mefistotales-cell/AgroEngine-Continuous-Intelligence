# Başarısız kaynakların doğrulaması (11 Aralık 2026)

Çıkış noktası: kaynak toplama çalışması 48791722500 (main 458f928), 168 kaynaktan 49'u başarısız.
Bu belge "akış yok", "yönlendirme" ve TÜSEDAD gruplarını kapsar. Her satır bu ortamdan gerçek istekle
(User-Agent `AgroEngineResearch`) 11 Aralık 2026'da gözlendi; tahmin içermez. Erişim engeli aşılmaya çalışılmadı.

| Kaynak | Gözlenen | Karar |
|---|---|---|
| Copernicus | `www.copernicus.eu` → 308 `eu-space.europa.eu/earth-observation/copernicus`; eski `/en/rss.xml` → 302 `eu-space.europa.eu`. Yeni `https://eu-space.europa.eu/rss.xml` RSS 2.0, Kasım–Aralık 2026 tarihli öğeler; konu AB uzay politikası (genel). robots: izinli. | Adres güncellendi, `filter: agri_only` |
| AHDB | Ana sayfada akış bağlantısı yok. `https://ahdb.org.uk/rss` 20 öğe, 10 Aralık 2026 tarihli; içerik türü `text/html` ama gövde RSS; sonda 4784 NUL baytı. robots: `Allow: /`, yalnız `/Query/` yasak. | `feed_url` eklendi (#325'teki NUL düzeltmesi gerekli) |
| TÜSEDAD | `https://www.tusedad.org/feed/` ana sayfada ilan ediliyor; `&uuml;` gibi HTML varlıkları yüzünden XML hatası (#325 düzeltiyor). Son yazı 26 Şubat 2024. | Adres eklendi; düzeltmeden sonra durum `ok` ama 0 öğe olacak (güncel yayın yok) |
| ICRAF | `worldagroforestry.org` → 301 `www.landscapealliance.org`; yeni alan adı ve `cifor-icraf.org` HTTP 403. | Erişim engeli; değişiklik yok |
| INTA | `argentina.gob.ar` DNS'te yok, `www.argentina.gob.ar/inta` açılıyor; sayfada akış bağlantısı yok. Site haritası bütün Arjantin hükümetine ait: INTA'ya ait olmayan haberler INTA adıyla toplanırdı. | Değişiklik yok; editör kararı (INTA'nın kendi haber adresi) |
| Meat & Livestock Australia | Ana sayfa ve robots.txt HTTP 403. | Erişim engeli; değişiklik yok |
| USDA ERS | Ana sayfada akış bağlantısı yok; `https://ers.usda.gov/rss.xml` var ama boş kanal (0 öğe). | Değişiklik yok |
| Agrodigital | robots: `User-agent: * Allow: /`, `Content-Signal: search=yes, ai-train=no, use=reference` (AB 2019/790 md. 4 hak saklaması). `/feed/` ana sayfaya yönleniyor; akış yok. | Değişiklik yok; içerik sinyali editöre bildirildi |
| Embrapa | Bağlantı sıfırlandı (Errno 104). | Değişiklik yok; yeniden ölçülecek |
| Agri-Pulse, Notícias Agrícolas, DLG, INRAE, DairyNZ, Dairy Australia, World Bank, Eurostat, EU Agri-food Data, TCMB | Ana sayfa açılıyor, robots izinli, sayfada RSS/Atom bağlantısı yok. Notícias Agrícolas `/rss` 403. Eurostat RSS sayfası akış adreslerini betikle üretiyor. | Değişiklik yok; site haritası yolu zaten deneniyor (`sitemap_no_dated_news`) |

Sınırlar: Bu ortamın ağı sunucu ve GitHub çalıştırıcısından farklı olabilir; "çözüldü" ancak bir sonraki
kaynak toplama çalışmasında ilgili kaynağın `ok` görünmesiyle denir. `enabled: false` alanı kaynak toplamada
okunmuyor (`research_network.registry` bütün kayıtları döndürüyor); bu davranış değiştirilmedi.
