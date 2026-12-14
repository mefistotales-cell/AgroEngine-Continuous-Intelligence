# Dış kaynak erişimi (14 Aralık 2026)

Sekiz dış kaynağın erişim sorunu, kök nedeni ve ücretsiz, yasal yolu. Kod: app/dis_kaynak_erisim.py, ayar:
config/dis_kaynak_erisim.json. Anahtarlar yalnız sunucu ortamında (ortam değişkeni ya da /etc/agroengine dosyası) durur;
depoya, rapora ve günlüğe değer yazılmaz, yalnız değişken adı ve var/yok durumu görünür. Ücretli hizmet açılmaz,
robots.txt ve engeller aşılmaz, tarayıcı taklidi yapılmaz, TLS doğrulaması kapatılmaz. Yayın yok.

| Kaynak | Kök neden (gerçek istek, 14 Aralık 2026) | Ücretsiz yol | Ortam değişkeni |
|---|---|---|---|
| TÜİK | Kaynak keşfi data.tuik.gov.tr → veriportali.tuik.gov.tr yönlendirmesini "onaylı yayıncı dışı" sayıyordu. SDMX (nsiws.tuik.gov.tr) anahtarsız 401; biruni 503. | Eş ad düzeltmesi (app/kaynak_kesfi.py); SDMX için ücretsiz TÜİK anahtarı; bitkisel üretim tabloları portaldan tarayıcıyla. | TUIK_API_KEY ya da /etc/agroengine/tuik-api-key |
| Lens.org | api.lens.org belirteçsiz 401. | Ücretsiz, ticari olmayan erişim belirteci (lens.org hesabı). | LENS_API_TOKEN |
| WIPO | Ücretsiz PATENTSCOPE API'si bulunmadı. | PATENTSCOPE web araması; ücretsiz WIPO hesabıyla 10.000 sonuca kadar tarayıcıdan dışa aktarma. EP yayınları EPO açık kanalında. | yok |
| USPTO | search.patentsview.org DNS'te çözülmüyor (ODP'ye taşındı); api.uspto.gov anahtarsız 401. | ODP API ücretsiz anahtar (USPTO.gov hesabı + ID.me); anahtarsız: ODP toplu veri dosyaları. | USPTO_ODP_API_KEY |
| OpenAlex | Anahtarsız istek IP başına ortak günlük bütçeye sayılıyor; bütçe bitince 429 (daily_budget, Retry-After ~10 saat). | Ücretsiz API anahtarı (api_key), isteğe bağlı mailto, host başına hız, Retry-After'a uyan geri çekilme, sürdürülebilir imleç. Anahtar yoksa yalnız ilk sayfa. | OPENALEX_API_KEY, OPENALEX_MAILTO |
| Springer | Tam metin ücretli; OpenAccess API anahtarsız 401. | Yalnız açık erişim: Springer OA API, Unpaywall, CORE, Europe PMC (anahtarsız). | SPRINGER_OA_API_KEY, UNPAYWALL_EMAIL, CORE_API_KEY |
| Feedipedia | Yem tabloları lisans gereği git dışında; sunucuda dosya ve okuyucu yoktu. robots.txt /node/ serbest, Crawl-delay 10. | 10 sn aralıkla yem sayfası tabloları, git dışı data/ klasörüne; araştırma amaçlı iç kullanım. | yok |
| MGM | Ham veri ücretli/başvurulu; editör kuralı: mgm.gov.tr taranmaz. | Depodaki ücretsiz karşılıklar: ERA5-Land, AgERA5, CHIRPS, NASA POWER. MGM açık sayfaları yalnız tarayıcıyla. | yok |

Sunucuda kullanım:

    python -m app.dis_kaynak_erisim durum <out>      # kaynak başına hazır mı, eksik değişken adları, tarayıcı listesi
    python -m app.dis_kaynak_erisim openalex-dene     # tek istek: anahtar var/yok, sonuç sayısı
    python -m app.dis_kaynak_erisim feedipedia --en-cok 5

OpenAlex anahtarı GitHub Actions gizlisi OPENALEX_API_KEY olarak durur; Server bootstrap deploy adımı onu yapay zekâ
anahtarlarıyla aynı yoldan sunucudaki /etc/agroengine/ai.env dosyasına yazar (scripts/server/ai_env.py, DIS_KAYNAK).
Mevcut OpenAlex istemcileri (bilim motoru, çok dilli pilot, AgTech, TOB, maliyet keşfi, V7 doğrulama) isteği atarken
app.dis_kaynak_erisim.openalex_url ile anahtarı ekler; anahtar yoksa adres değişmez.
