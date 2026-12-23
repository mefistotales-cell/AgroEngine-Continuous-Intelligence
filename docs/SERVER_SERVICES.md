# Sunucu servisleri (V10-C başlangıcı)

**Yayın kapısı (16 Aralık 2026).** Kurulum (`deploy`) ve sunucunun yayın etiketine çekilmesi ancak GitHub yayını çıktıktan ve editör onayladıktan sonra yapılır. Yayından önce birleştirme ve kurulum yoktur. **İş akışına bağlı (21 Aralık 2026):** Server bootstrap `deploy` adımı `scripts/server/yayin_kapisi.py` geçmeden çalışmaz. Koşullar: `release` alanı bir kod yayını etiketi (`v…` veya `surum-…`; `archive-*`, `veri-*` veri yayınları kurulamaz); bu etiketle yayımlanmış GitHub yayını var (taslak ve ön sürüm değil); etiketin commit'i `main`'de; editör onayı olarak `confirm` alanına etiket adı aynen yazılmış. Sunucu `main`'in ucuna değil, etiketin commit'ine kurulur. Bir koşul tutmazsa ya da GitHub API'ye ulaşılamazsa sunucuya hiçbir şey gönderilmez (anahtarlar dahil).

**Kayıt atlanmaz.** Tarama, sınıflama, motor ataması ve motor devrinde her kayıt tek tek işlenir. Raporda **Atlananlar**: neden ve sayı, yoksa `yok, 0`. İşlenen + atlanan = giren.

Sürekli çalışan, yapay zekâdan bağımsız servisler sunucuda Docker ile çalışır. GitHub Actions düzeni aynen sürer; sunucu paralel çalışır.

## SearXNG (çok dilli meta arama)
- `deploy/searxng/compose.yaml`: tek kapsayıcı (`agroengine-searxng`), **yalnızca `127.0.0.1:8888`**. Docker yayınladığı portlarda ufw'yu atladığı için dışarıya açık port yoktur. 512 MB bellek, 1 işlemci sınırı; yetkiler düşürülür (`cap_drop: ALL`, `no-new-privileges`); günlük 3×1 MB ile sınırlı.
- `deploy/searxng/settings.yml`: şablon. Gizli anahtar sunucuda `openssl rand -hex 32` ile üretilir, `/etc/agroengine/searxng/settings.yml`'de durur ve sonraki kurulumlarda korunur; depoda gerçek anahtar yoktur. Sınırlayıcı kapalıdır (dışarıya açık değil), JSON çıktısı açıktır.
- Kurulum: **Server bootstrap → `deploy`, ardından `services`**. `services` adımı sırayla: ayarları yazar, imajı çeker, kapsayıcıyı başlatır, imaj özetini yazdırır, **127.0.0.1 dışında dinleniyorsa kapsayıcıyı durdurup hata verir**, deneme araması (JSON, en az bir sonuç) yapar; sonuç yoksa günlüğü yazdırıp kapsayıcıyı durdurur.
- `status` adımı kapsayıcı durumunu, yeniden başlama sayısını, yalnızca yerel dinlediğini ve son Türkiye karşılığı aramasının özetini gösterir.

## Türkiye karşılığı araması (`app/turkey_search.py`)
- Sunucu döngüsünde, eksik tespitinden sonra: "Türkiye karşılığı bulunamadı" denen açık dünya gelişmeleri (en çok 12, Çukurova önceliği önce) için ürün + konu + "Türkiye" ifadesiyle Türkçe arama yapılır. Sonuçlar `.tr` alan adları önce, alan adı başına bir sonuç, en çok 5.
- Sonuçlar **kanıt değildir**: editörün inceleyeceği olası karşılıklardır; eksik kaydı ve güven değişmez.
- **Motor başına ölçüm ve otomatik alternatif (11 Aralık 2026, V3 arama eksikleri).**
  - Her sorguda SearXNG'nin bildirdiği cevap vermeyen motorlar (`unresponsive_engines`, nedeniyle) ve her motorun getirdiği sonuç sayılır.
  - Sorgu sonuçsuz kalırsa bir kez kalan izinli motorlarla yeniden aranır: o sorguda cevap vermeyenler ve devre kesici açık olanlar çıkarılır.
  - Ölçüm `turkey-search.json` içindeki `engines` ve `fallback_used` alanlarına yazılır.
- **İzinli kaynak ve engelli motor (23 Aralık 2026).** Son döngü ölçümü (`search_engines`): Bing 20 sorgunun 15'inde sonuç verdi; Google CSE 20 sorgunun 1'inde sonuç verdi; Brave `too many requests`, DuckDuckGo `CAPTCHA`, Qwant `access denied` ile 0 sonuç. Kök neden: ilk istek SearXNG varsayılan motorlarını (DuckDuckGo dahil) çalıştırıyordu; sonuç gelince yedek liste Brave, Qwant ve Bing'i adıyla istiyordu. SearXNG'de `disabled` motor, istemci adı verince yine çalışır. Yapılan: `deploy/searxng/settings.yml` Brave, DuckDuckGo ve Qwant'ı `remove` ile yüklemez, Bing'i açar. `app/turkey_search.py` yalnız `config/turkey_search_engines.json` içindeki izinli motorları (`bing`, `google cse`) sorar; engelli motora istek gitmez. CAPTCHA, 403 ve hız sınırı aşılmaz; vekil, gizli kimlik ve doğrulama çözücü yoktur. Aday sayısı eşiğin altındaysa anahtarsız akademik API'ler sırayla denenir: Crossref, Europe PMC, DOAJ, OpenAlex (`app/multilingual_pilot.py`, robots kapısı ve 429 geri çekilmesi). API kaydı adaydır, kanıt değildir. DOI sonuçları `doi.org` alan adına göre değil DOI kimliğine göre tekillenir; farklı DOI'ler ayrı adaydır, aynı DOI bir kez alınır. Ayar şeması: `config/schemas/turkey_search_engines.schema.json`.
  - `server_sync` bunu hazinede `search_engine_runs` tablosuna taşır: çalışma × motor başına bir satır; aynı paket iki kez gelirse çoğalmaz. Son döngünün ölçümü `server-status.json` dosyasında `search_engines` alanına da yazılır.
  - Sistem paneli 4. göstergede motor başına "sonuç getirdiği sorgu / sorgu"yu gösterir. Hiç sonuç getirmeyen motor için uyarı yazar. Ölçüm gelmemişse "ölçülmedi" yazar.
  - Sınır: SearXNG'de kapalı olan motor yedek listede olsa da kullanılmaz. Ölçüm yalnız gerçekten cevap veren ya da cevapsız bildirilen motorları gösterir; tahmin yapılmaz.
- **Çok dilli dünya araması (11 Aralık 2026).** Aynı adım, her eksik için Türkçe sorgudan sonra dünya dillerinde de arar.
  - **Diller:** her döngüde İngilizce ve sırayla bir dil daha (es, pt, fr, de, it); dört saatlik döngüyle döner. Sunucu yükü böyle sınırlı kalır.
  - **Sorgu:** ürün adı AGROVOC'tan (FAO, CC BY 4.0), o dilin tercih edilen adıdır. Teknik terim, başlıktaki İngilizce terimler ve kısaltmalardır. Çeviri yapılmaz.
    - İngilizcede sözlük terimi yoksa başlığın anlamlı kelimeleri kullanılır.
    - Diğer dillerde terim yoksa aranmaz.
    - Başlığın çoğu büyük harfse kısaltma sayılmaz. Bu düzeltme Türkçe sorgu için de geçerlidir.
  - **Kapsam** (gerçek eksik kaydı, data dalı 11 Aralık, 87 açık eksik): sorgu kurulabilen eksik İngilizce 86, es/pt/fr/de 32, it 30.
  - **Sonuçlar:** `.tr` alan adları alınmaz. Alan adı başına tek sonuç tutulur; ülke alan adı uzantısından okunur (`country_tld`; `.com` gibi genel uzantıda boş). Sonuçlar `world_candidates` tablosuna yazılır. Türkiye karşılığı adaylarına karışmaz, eksiklere iliştirilmez; bağımsız kanıt değildir.
  - **Hata:** dünya araması düşerse Türkiye araması etkilenmez; hata `world_error` alanına yazılır. Motor ölçümü dünya sorgularını da sayar.
  - **Sınır:** başlığı İngilizce olmayan haberde İngilizce sorgu o dilin kelimeleriyle kurulur.
- SearXNG erişilemezse durum `unavailable` olur ve adım başarısız sayılır (kalp atışında `degraded`); boş sonuç "karşılık yok" diye raporlanmaz. SearXNG kurulmadıysa adım atlanır ve `steps.txt`'ye yazılır.

## Scrapy
- `requirements-server.txt` ile yalnızca sunucu sanal ortamına kurulur (`deploy`); `services` adımı `scrapy version` ile doğrular.
- Sonraki adım: RSS/Atom ile okunamayan kaynaklar için sistematik tarama (robots.txt'e uyar, hız sınırlı).

## Tek bilgi hazinesi (sunucu ↔ `data` dalı)
- Ortak hazine `data` dalındaki `archive/research.duckdb`'dir. A1 tutarlılık sonuçları aynı dalda `archive/consistency.duckdb` dosyasındadır (`docs/TARGET_TRACKING.md`). Sunucu GitHub'a yazmaz. Her dosya 90.000.000 baytın altında kalır.
- Döngü başında sunucu hazineyi `data` dalından indirir ve doğrular (`archive_refresh`); indirilemezse yerel kopyayla sürer ve adım `FAIL archive_refresh` olarak kaydedilir. Böylece sunucu ayrı bir hazine büyütmez.
- Döngü sonunda `python -m app.server_sync export` `/var/lib/agroengine/export/latest.json` paketini atomik yazar: son 6 çalışmanın zamanı, durumu, başarısız adımları, adım listesi, Türkiye karşılığı adayları; kod sürümü; bellek, disk, yük. Kod sürümü `deploy` adımının yazdığı `/opt/agroengine/CODE_VERSION` dosyasıdır (tam commit, kip 0644). Dosya okunamazsa git denenir; o da olmazsa `code_version` boştur ve git hatası `code_version_error` alanındadır.
- `server-sync.yml` (2 saatte bir, elle de): paketi SSH ile **yalnızca okur** ve `server_runs` ile `turkey_candidates` tablolarına birleştirir; `archive/server-status.json` yazar. Aynı çalışma/aday iki kez gelirse çoğalmaz. Paket yoksa (ilk döngü öncesi) bildirim verip çıkar. `source-intake` kalıcılaştırmasıyla aynı sırada çalışır.
- Kaynak okuma çalışması (`server_sync attach`) açık eksiklere `possible_turkey_counterparts` ekler (en çok 3, `.tr` önce). Eksik kanıtına ve güvenine eklenmez; haftalık eksikler raporunda "olası karşılık" olarak görünür.
- Sistem sağlığı: son sunucu çalışması 9 saatten eskiyse, paket 6 saattir okunamıyorsa ya da son iki çalışma `degraded` ise "Sistem sağlığı" issue'su açılır.

## GitHub zamanlayıcı bekçisi (`app/github_watch.py`)
7–8 Aralık 2026'da GitHub'ın zamanlanmış işleri saatlerce başlamadı; sağlık kontrolü de zamanlanmış olduğu için bunu fark edemedi. Eşikler `app/schedule_limits.py` içindedir. Yaş eşiğe **eşitse** gecikmedir (`>=`): bekçi saatte bir baktığı için eşitliği kaçırmak tetiklemeyi bir sonraki saate bırakır. Tetikleme eşiği ile sağlık uyarısı eşiği ayrıdır (`GITHUB_LIMITS_H` / `GITHUB_ALARM_H`): GitHub zamanlayıcısı işlerin çoğunu atladığından (8–9 Aralık 2026'da 13 eşitlemenin 2'si zamanlayıcıdan) bekçinin başlattığı iş olağan düzendir ve uyarı açmaz; iş başlatılamadıysa ya da yaş uyarı eşiğine ulaştıysa uyarı açılır.

| İş akışı | Eşik | Zamanlayıcı |
|---|---|---|
| Source intake and category validation | 5 saat | `23 * * * *` (saatlik, :23); tazelik hafıza kaydından |
| Server sync | 1,5 saat (9 Aralık 2026'dan önce 2 saat) | `53 */2 * * *` (2 saatte bir, :53) |
| Health check | 2 saat (9 Aralık 2026'dan önce 3 saat) | `47 * * * *` (saatlik, :47) |

Server sync eşiği 2 saattir. Bekçi her saatin 41. dakikasında bakar (en çok 2 dk rastgele gecikme). Kaçan `:53` turunun yaşı bir sonraki bakışta yaklaşık 2,8 saattir ve eşik aşılmış sayılır; eşitleme en geç yaklaşık 3 saatte bir başlar. Eski 3 saatlik eşik bu 2,8 saati taze sayıp tetiklemeyi yaklaşık 4. saate itiyordu. Tetikleme aralığı 2 saattir; süre tam 2 saate eşitse yeniden başlatmaya izin verilir. Bu aralık, başarılı bir eşitlemeden sonraki meşru tetiklemeyi (yaklaşık 3 sa) engellemez.

Sağlık kontrolü saatlik olduğu için eşiği 3 saatte kaldı. Sağlıklı turda :41'deki yaş yaklaşık 1 saattir; bekçi normal tura karışmaz. Zamanlayıcı durursa tetikleme yaklaşık 4. saatte olur (eşik 3 sa + sonraki bakış). Eşiği 2'ye indirmek sessizliği yaklaşık 3 saate çeker; saatlik işte üst üste iki kaçan turu tolere eden pay bilerek duruyor. Karşılaştırma yine `>=`: yaş tam 3,0 sa ise gecikmedir, bir saat daha beklenmez.

**9 Aralık 2026 değişikliği (editör onayı):** Sunucudaki bekçi 12.41 TSİ'de baktığında eşitleme yaşı 1,9 sa (eşik 2), sağlık denetimi yaşı 2,5 sa (eşik 3) idi; ikisi de gecikme sayılmadı ve 10.43–13.17 TSİ arasında eşitleme yapılmadı. Eşikler sunucu eşitlemesi için 1,5 saate, sağlık denetimi için 2 saate indirildi. Bekçi saatte bir (:41) baktığı için eşitlemede en kötü boşluk yaklaşık 2,5 saattir. Yukarıdaki iki paragraftaki 2 ve 3 saatlik eşikler önceki düzendir. Tetikleme aralığı (aynı iş akışı en çok 2 saatte bir) değişmedi.

Sonuç (`ok` / `gecikme` / `bilinmiyor`) kalp atışına (`github_schedule`), döngü kaydına ve sunucu paketine yazılır; `server-status.json` üzerinden sağlık kontrolü "GitHub zamanlanmış işleri gecikiyor" sorununu açar. Ağ hatası `bilinmiyor` sayılır, sorun açmaz. Bekçi hazineye yazmaz ve döngünün başarı durumunu etkilemez. Anahtar varsa gecikmiş işi `workflow_dispatch` ile başlatır; anahtar yoksa yalnızca izler.

### Gecikmede iş başlatma (editör kararı, 8 Aralık 2026)
**Tazelik ölçüsü** (yalnızca zamanlanmış çalışmalara bakılmaz):
- Kaynak okuma: data dalındaki son `Archive research run` kaydı, yani hafızanın gerçekten güncellendiği an. Kapının atladığı çalışmalar ve sunucu eşitlemesi kayıtları sayılmaz. Eşik 5 saat.
- Eşitleme: zamanlanmış, elle ya da başka iş akışıyla başlatılmış son **başarılı** çalışma. PR çalışmaları sayılmaz. Eşik 2 saat.
- Sağlık kontrolü: aynı ölçü (başarılı üretim çalışması; PR sayılmaz). Eşik 3 saat.

**Üst denetçi** (`agroengine-denetci.timer`, her saatin 11. dakikası): `scripts/server/denetci.sh` döngüden bağımsız çalışır, raporu `/var/lib/agroengine/sistem_denetci_raporu.json` dosyasına yazar. Özetini saatlik bekçi dosyası taşır; `archive/server-status.json` içinde `sistem_denetci` alanıdır. Sağlık kontrolü kritik durumu ve 3 saatten eski raporu bildirir. Yalnız güvenli onarım yapar (bayat kilit, devre kesici kaydı, bozuk dosyanın karantina kopyası).

**Tetikleme iki yerden yapılır.** (1) Araştırma döngüsü paketini yazınca `Server sync` işini beklemeden başlatır (`--paket`, 23 Aralık 2026); son başlatmadan yarım saat geçmediyse, bir koşu sürüyorsa ya da iş üst üste üç kez düştüyse başlatmaz. (2) Saatlik zamanlayıcı (`agroengine-watch.timer`, her saatin 41. dakikası, `--kick`) yedektir, yalnız gecikmiş işi başlatır. Döngünün `github_watch` adımı yalnızca gözler. Durum dosyası `flock` ile kilitlidir; aynı anda iki bekçi tetikleme yapmaz. Bekçi her iş akışını en çok 2 saatte bir başlatır; süre tam 2 sa ise yeni tetiklemeye izin verilir. Başlatma başarısız olursa (ör. 403, anahtar yetkisi yok) o an pencereye yazılmaz; sonraki bakış yeniden dener. Kaynak okumada kapı `workflow_dispatch` için de geçerlidir: hafıza son 3,5 saatte güncellendiyse okuma atlanır. Elle zorlamak için `force` seçeneği işaretlenir.

**Görünürlük:** Başlatılan işler (`kicked`), hatalar (`kick_errors`) ve "anahtar yok" bilgisi `GITHUB_WATCH` satırında, saatlik `github-watch.json` dosyasında, sunucu paketinin `github_watch` alanında ve `archive/server-status.json` içindeki `github_schedule` alanında durur. Döngü bu dosyayı pakete 4 saatte bir kopyalar. `server-sync` paketi okurken saatlik dosyayı ayrıca çeker (`apply-watch`); daha yeni `checked_at` `github_schedule` olur, eşitleme döngünün kopyasını beklemez. Sağlık kontrolü tetikleme hatasını ayrıca issue'ya yazar. Sağlık kontrolü de zamanlanmış olduğu için kayıt issue'ya bağlı değildir: hata, server-sync birleştirmesiyle `server-status.json`'a geçer.

**Anahtar** (yalnızca bu depo, **Actions: Read and write**, başka izin yok, en çok 1 yıl). GitHub → Settings → Developer settings → Fine-grained personal access tokens. Kurulumun iki yolu var; **GitHub Secrets'a koymak zorunlu değildir**:

1. **Doğrudan sunucuya (önerilen; anahtar GitHub'da hiç durmaz).** Sunucuda yönetici olarak:
   ```
   sudo install -d -m 755 /etc/agroengine
   sudo sh -c 'umask 077; cat > /etc/agroengine/github-dispatch.token'   # anahtarı yapıştır, Enter, Ctrl+D
   sudo chgrp agroengine /etc/agroengine/github-dispatch.token && sudo chmod 640 /etc/agroengine/github-dispatch.token
   sudo systemctl start agroengine-watch.service
   ```
2. **GitHub Secrets üzerinden.** `SERVER_DISPATCH_TOKEN` sırrını ekle, sonra Server bootstrap → `dispatch-token` adımını çalıştır. Anahtar ssh'nin standart girdisinden kurulur, loga yazılmaz. **İş bitince sırrı GitHub'dan sil**; sunucudaki kopya yeterlidir.

Önce Server bootstrap → `deploy` adımı (zamanlayıcıyı kurar) çalıştırılmalıdır. Anahtar yoksa bekçi yalnızca izler ve sağlık kontrolüne bildirir.

## Kesintisiz çalışma ölçümü (`scripts/uptime_report.py`)

Eşikler `app/schedule_limits.py` içinde: döngü aralığı 4 sa, iki döngü arasında kabul edilen boşluk 5 sa, sağlık kontrolünün sessizlik sınırı 9 sa. Rapor `server_runs`'tan "geçerli pencere"yi hesaplar: 5 saati aşan boşluk ya da başarısız döngü pencereyi keser. Ara hedef 72 sa, pilot hedefi 168 sa. Servis başlangıcı (`SERVER_SERVICE_START`) girilmemişse ilk `server_runs` kaydı "tahmini başlangıç" olarak yazılır. GitHub zamanlayıcısı ve bekçinin başlattığı çalışmalar ayrı bölümdedir; sunucunun kesintisizliğine sayılmaz. Rapor her gün pilot raporunun içinde (`.github/workflows/pilot-report.yml`).

Sunucuya deploy ve dispatch anahtarının kurulumu kullanıcıdadır (bu belgede anlatıldığı gibi); otomatik ajanlar bunları yapmaz.

## TÜİK SDMX toplayıcısı (`app/tuik_sdmx.py`)

- **Anahtar:** Kullanıcının TÜİK API anahtarı sunucuda `/etc/agroengine/tuik-api-key` dosyasında (izin 640 root:agroengine).
  - Kurulum: Server Bootstrap → `deploy` adımı GitHub secret'ındaki anahtarı (`TUIK_API_KEY`, yoksa `TUIK_SDMX_API_KEY`) ssh'nin standart girdisinden bu dosyaya yazar. Secret boşsa sunucudaki dosyaya dokunulmaz. Anahtar loga yazılmaz.
  - Anahtar ve erişim belirteci hiçbir loga ya da pakete yazılmaz.
- **Döngü:** Her döngüde (`cycle.sh` → `tuik_sdmx`) akışların SDMX-CSV yanıtı alınır. Özeti değişmeyen akış yeniden ayrıştırılmaz. Değişen yanıt `/var/lib/agroengine/tuik/files/<akış>-<özet>.csv` olarak arşivlenir.
  - Anahtar dosyası yoksa adım atlanır ve döngü kaydına yazılır.
- **Hazineye aktarım:** Gözlemler sunucu paketinin `tuik` bölümünde taşınır. GitHub server-sync bunları `tuik_observations` tablosuna yazar; aynı (akış, seri, dönem, değer) tekrar yazılmaz. Akış durumları `tuik_flows` tablosundadır.
- **Bitkisel üretim:** Alan, üretim ve verim SDMX servisinde henüz yok (8 Aralık 2026, 539 akış tarandı). Bu tablolar editörün veri portalından indirdiği Excel dosyalarından ayrı modülle okunur.

## Salt okunur MZA köprüsü

Aşama 5. Yayın köprüsü değildir (`docs/PUBLISH_BRIDGE.md`). Ayrıntı `docs/MZA_SALT_OKUMA_KOPRUSU.md`.

- Anlık görüntü zamanlayıcısı canlı DuckDB dosyasını açmaz; doğrulanmış kopyayı `/var/lib/agroengine/snapshot/research-readonly.duckdb` yapar.
- Okuma API'si `MZA-Research-Core` `app/mza_read_api.py` üzerinden yalnız `127.0.0.1:8788` dinler. `8765` ve `8888` aynı kalır, tünele verilmez.
- Kurulum elle: Server bootstrap → `bridge-setup`. `SERVER_HOST_FINGERPRINT` boşsa veya sunucu anahtarıyla uyuşmazsa iş akışı bağlanmadan durur. Durum elle ve yalnız okuma: `bridge-status`. Döngü, stres, bekçi ve SearXNG bu adımda yeniden başlatılmaz.
- Tünel girişi kurulumu bitirmeden doğrulanır. Yerel `/etc/cloudflared/config.yml` yoksa uzak tünel okunur. İzinli tek servis `http://127.0.0.1:8788`, sonda `http_status:404`. Başka rota veya eksik bilgi kurulumu durdurur.
- Sırlar `/etc/agroengine/mza-read.env` ve `/etc/agroengine/cloudflared.env` (ikisi de `0600`). Günlük ve birim dosyası değeri taşımaz.

