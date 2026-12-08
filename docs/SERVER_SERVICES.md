# Sunucu servisleri (V10-C başlangıcı)

Sürekli çalışan, yapay zekâdan bağımsız servisler Hetzner sunucusunda Docker ile çalışır. GitHub Actions düzeni aynen sürer; sunucu paralel çalışır.

## SearXNG (çok dilli meta arama)
- `deploy/searxng/compose.yaml`: tek kapsayıcı (`agroengine-searxng`), **yalnızca `127.0.0.1:8888`**. Docker yayınladığı portlarda ufw'yu atladığı için dışarıya açık port yoktur. 512 MB bellek, 1 işlemci sınırı; yetkiler düşürülür (`cap_drop: ALL`, `no-new-privileges`); günlük 3×1 MB ile sınırlı.
- `deploy/searxng/settings.yml`: şablon. Gizli anahtar sunucuda `openssl rand -hex 32` ile üretilir, `/etc/agroengine/searxng/settings.yml`'de durur ve sonraki kurulumlarda korunur; depoda gerçek anahtar yoktur. Sınırlayıcı kapalıdır (dışarıya açık değil), JSON çıktısı açıktır.
- Kurulum: **Server bootstrap → `deploy`, ardından `services`**. `services` adımı sırayla: ayarları yazar, imajı çeker, kapsayıcıyı başlatır, imaj özetini yazdırır, **127.0.0.1 dışında dinleniyorsa kapsayıcıyı durdurup hata verir**, deneme araması (JSON, en az bir sonuç) yapar; sonuç yoksa günlüğü yazdırıp kapsayıcıyı durdurur.
- `status` adımı kapsayıcı durumunu, yeniden başlama sayısını, yalnızca yerel dinlediğini ve son Türkiye karşılığı aramasının özetini gösterir.

## Türkiye karşılığı araması (`app/turkey_search.py`)
- Sunucu döngüsünde, eksik tespitinden sonra: "Türkiye karşılığı bulunamadı" denen açık dünya gelişmeleri (en çok 12, Çukurova önceliği önce) için ürün + konu + "Türkiye" ifadesiyle Türkçe arama yapılır. Sonuçlar `.tr` alan adları önce, alan adı başına bir sonuç, en çok 5.
- Sonuçlar **kanıt değildir**: editörün inceleyeceği olası karşılıklardır; eksik kaydı ve güven değişmez.
- SearXNG erişilemezse durum `unavailable` olur ve adım başarısız sayılır (kalp atışında `degraded`); boş sonuç "karşılık yok" diye raporlanmaz. SearXNG kurulmadıysa adım atlanır ve `steps.txt`'ye yazılır.

## Scrapy
- `requirements-server.txt` ile yalnızca sunucu sanal ortamına kurulur (`deploy`); `services` adımı `scrapy version` ile doğrular.
- Sonraki adım: RSS/Atom ile okunamayan kaynaklar için sistematik tarama (robots.txt'e uyar, hız sınırlı).

## Tek bilgi hazinesi (sunucu ↔ `data` dalı)
- Ortak hazine `data` dalındaki `archive/research.duckdb`'dir. Sunucu GitHub'a yazmaz.
- Döngü başında sunucu hazineyi `data` dalından indirir ve doğrular (`archive_refresh`); indirilemezse yerel kopyayla sürer ve adım `FAIL archive_refresh` olarak kaydedilir. Böylece sunucu ayrı bir hazine büyütmez.
- Döngü sonunda `python -m app.server_sync export` `/var/lib/agroengine/export/latest.json` paketini atomik yazar: son 6 çalışmanın zamanı, durumu, başarısız adımları, adım listesi, Türkiye karşılığı adayları; kod sürümü; bellek, disk, yük.
- `server-sync.yml` (2 saatte bir, elle de): paketi SSH ile **yalnızca okur** ve `server_runs` ile `turkey_candidates` tablolarına birleştirir; `archive/server-status.json` yazar. Aynı çalışma/aday iki kez gelirse çoğalmaz. Paket yoksa (ilk döngü öncesi) bildirim verip çıkar. `source-intake` kalıcılaştırmasıyla aynı sırada çalışır.
- Kaynak okuma çalışması (`server_sync attach`) açık eksiklere `possible_turkey_counterparts` ekler (en çok 3, `.tr` önce). Eksik kanıtına ve güvenine eklenmez; haftalık eksikler raporunda "olası karşılık" olarak görünür.
- Sistem sağlığı: son sunucu çalışması 9 saatten eskiyse, paket 6 saattir okunamıyorsa ya da son iki çalışma `degraded` ise "Sistem sağlığı" issue'su açılır.

## GitHub zamanlayıcı bekçisi (`app/github_watch.py`)
7–8 Aralık 2026'da GitHub'ın zamanlanmış işleri saatlerce başlamadı; sağlık kontrolü de zamanlanmış olduğu için bunu fark edemedi. Sunucu her döngünün sonunda herkese açık GitHub API'sinden son zamanlanmış çalışmaların yaşını okur:

| İş akışı | En çok sessizlik |
|---|---|
| Source intake and category validation | 3 saat |
| Server sync | 5 saat |
| Health check | 3 saat |

Sonuç (`ok` / `gecikme` / `bilinmiyor`) kalp atışına (`github_schedule`), döngü kaydına ve sunucu paketine yazılır; `server-status.json` üzerinden sağlık kontrolü "GitHub zamanlanmış işleri gecikiyor" sorununu açar. Ağ hatası `bilinmiyor` sayılır, sorun açmaz. Bekçi yalnızca okur: yazma yetkisi yoktur, iş tetiklemez, döngünün başarı durumunu etkilemez.

### Gecikmede iş başlatma (editör kararı, 8 Aralık 2026)
**Tazelik ölçüsü** (yalnızca zamanlanmış çalışmalara bakılmaz):
- Kaynak okuma: data dalındaki son `Archive research run` kaydı, yani hafızanın gerçekten güncellendiği an. Kapının atladığı çalışmalar ve sunucu eşitlemesi kayıtları sayılmaz. Eşik 5 saat.
- Eşitleme ve sağlık kontrolü: zamanlanmış, elle ya da başka iş akışıyla başlatılmış son **başarılı** çalışma. PR çalışmaları sayılmaz. Eşik 3 saat.

**Tetikleme yalnızca saatlik zamanlayıcıdan yapılır** (`agroengine-watch.timer`, her saatin 41. dakikası, `--kick`). Araştırma döngüsü yalnızca gözler. Durum dosyası `flock` ile kilitlidir; aynı anda iki bekçi tetikleme yapmaz. Her iş akışı en çok 2 saatte bir başlatılır. Kaynak okumada kapı `workflow_dispatch` için de geçerlidir: hafıza son 3,5 saatte güncellendiyse okuma atlanır. Elle zorlamak için `force` seçeneği işaretlenir.

**Görünürlük:** Başlatılan işler (`kicked`), hatalar (`kick_errors`) ve "anahtar yok" bilgisi `GITHUB_WATCH` satırında, sunucu paketinde ve `server-status.json`'da görünür. Sağlık kontrolü tetikleme hatasını ayrı bir sorun olarak açar.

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
  - Kurulum: `TUIK_SDMX_API_KEY` secret'ı eklenir ve Server Bootstrap → `tuik-key` adımı çalıştırılır. Kurulumdan sonra **secret silinir.**
  - Anahtar ve erişim belirteci hiçbir loga ya da pakete yazılmaz.
- **Döngü:** Her döngüde (`cycle.sh` → `tuik_sdmx`) akışların SDMX-CSV yanıtı alınır. Özeti değişmeyen akış yeniden ayrıştırılmaz. Değişen yanıt `/var/lib/agroengine/tuik/files/<akış>-<özet>.csv` olarak arşivlenir.
  - Anahtar dosyası yoksa adım atlanır ve döngü kaydına yazılır.
- **Hazineye aktarım:** Gözlemler sunucu paketinin `tuik` bölümünde taşınır. GitHub server-sync bunları `tuik_observations` tablosuna yazar; aynı (akış, seri, dönem, değer) tekrar yazılmaz. Akış durumları `tuik_flows` tablosundadır.
- **Bitkisel üretim:** Alan, üretim ve verim SDMX servisinde henüz yok (8 Aralık 2026, 539 akış tarandı). Bu tablolar editörün veri portalından indirdiği Excel dosyalarından ayrı modülle okunur.

