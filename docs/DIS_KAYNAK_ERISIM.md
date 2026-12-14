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

## OSF üstverisi: DataCite (14 Aralık 2026)

api.osf.io robots.txt ile tümü yasak olduğu için OSF kayıtları DataCite REST API'sinden (OSF DOI öneki 10.17605) okunur. DataCite üstverisi CC0'dır ve toplu okumaya açıktır (support.datacite.org, "Harvesting DataCite DOI Metadata"). Kod: app/datacite_osf.py. Yalnız üstveri (DOI, başlık, tür, yıl, yayıncı, konu etiketleri, lisans etiketi, adres); yazar adı ve dosya alınmaz. Hız: ana bilgisayar başına en az 1 sn (config/dis_kaynak_erisim.json aralik_sn), robots.txt ve Retry-After uyulur, anahtar gerekmez. Çıktı aday üstveridir; hazineye ya da siteye yazılmaz.

    python -m app.datacite_osf "agriculture" --sayfa 2

Online Farm Trials (farmtrials.com.au): okuyucu `app/oft_arama.py`. Kullanım koşulları (14 Aralık 2026) siteyi 'open and free access' diye tanımlar ve otomatik erişimi yasaklamaz; istenenler siteyi aksatmamak, her denemenin lisansına uymak ve kaynak göstermektir. Kullanım ticari olmayan bilgi taramasıdır. Yalnız `/Advanced-Search` arama sayfası okunur; `export.php`, `/admin`, `/error`, `/utils` robots ile yasaktır ve `trial_data_explorer.php` 403 verir, bunlara gidilmez. Hız ≥1 sn (Crawl-delay 1), Retry-After'a uyulur. Alınan alanlar: başlık, ürün, yıl, yer, katkıcı kurum, fon veren, lisans, adres ve sitenin 'Citations' bölümündeki atıf biçimi. Araştırmacı adı, e-posta, dosya ve sonuç verisi alınmaz. Lisansı belli olmayan kayıt `lisans_belirsiz` işaretlenir, doğrulanmış sayılmaz. Bkz. config/kaynak_envanteri_v7.json (grdc).

CSIRO Data Access Portal (data.csiro.au): okuyucu `app/csiro_dap.py`. Portalın arayüzü betikle yüklendiği için sayfa okunmaz; belgelenmiş REST ucu `/dap/ws/v2/collections` JSON döner. robots.txt (14 Aralık 2026) `Allow: /dap/ws/v2/` diyor; indirme uçları (`…/data/`, `downloadzip`, `downloadtar`, `downloadfile`, `mount`, `data/token`), `/dap/api/v2/` ve `/dap/ws/v2/domains/` yasak ve çağrılmaz. Content-Signal: `search=yes, ai-train=no, use=reference`; bu yüzden kayıtlar yalnız bilgi taraması (başvuru) içindir, model eğitimine girmez. Hız ≥1 sn, Retry-After'a uyulur. Alınan: DOI, başlık, kısa açıklama (300 karakter), lisans adı ve bağlantısı, sitenin atıf cümlesi, yayın tarihi, tür, alan, kısıtlı mı, açılış sayfası. Araştırmacı ve katkıcı adı alanları alınmaz; sitenin kendi atıf cümlesi (lisansın istediği kaynak gösterme) olduğu gibi taşınır ve yazar adı içerebilir. Lisansı belli olmayan kayıt `lisans_belirsiz` işaretlenir, doğrulanmış sayılmaz.
