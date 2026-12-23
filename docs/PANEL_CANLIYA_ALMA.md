# Panelin canlıya alınması: kontrollü aşama tasarımı

Durum (21 Aralık 2026): Aşama 0 (0.1–0.7), Aşama 1 ve Aşama 3'ün sunucu tarafı **kodlandı**
(`ai/claude/panel-canli`, #554'ün üstüne). Sunucuda henüz **çalışmıyor**: birleştirme, kurulum, Cloudflare
Access ve ilk yönetici editör adımlarıdır (aşağıda "Açılış sırası"). Panel kodu PR #554'te.

Kapsam: panelin (`app/api.py` + `app/panel_rbac.py` + `app/panel_backend.py`) sunucuda systemd ile çalışması,
ilk yöneticinin kurulması ve panele Cloudflare üzerinden erişim. Kapsam dışı: siteye yayın. `publish_enabled`
`false` kalır (AGENTS.md kural 6); paneldeki "yayımlandı" durumu bir iş akışı etiketidir, siteye bir şey yazmaz.

## Aşama 0: Canlı öncesi kod önkoşulları (PR #554 incelemesinden)

Bunlar kapanmadan panel internete açılmaz. Her biri #554'e ya da ayrı küçük PR'a girer.

| # | Önkoşul | Neden |
|---|---------|-------|
| 0.1 | `X-Admin-Token` varsayılan **kapalı** olmalı; yalnız `ALLOW_LEGACY_ADMIN_TOKEN=1` ile açılsın | Bugün `PANEL_ENV=production` yazılmazsa statik anahtar tam yönetici yetkisi verir (fail-open) |
| 0.2 | Son etkin yönetici rolünden düşürülemez, pasifleştirilemez | Bugün yönetici kendini düşürünce panelde yönetici kalmıyor (yerelde doğrulandı) |
| 0.3 | İlk yönetici için güvenli kurulum komutu (bkz. Aşama 2) | Bugün tek yol `ADMIN_TOKEN` ya da Python'dan elle `create_user` |
| 0.4 | Giriş hız sınırı gerçek istemci adresini kullanmalı | Tünel arkasında `request.client.host` hep `127.0.0.1`; herhangi biri 10 yanlış denemeyle 5 dakika boyunca **herkesin** girişini kilitliyor (yerelde doğrulandı) |
| 0.5 | CSRF köken denetimi `Host` yerine yapılandırılmış genel adresle (`PANEL_PUBLIC_ORIGIN`) karşılaştırmalı | Vekil `Host`'u değiştirirse tüm yazma istekleri 403 alır |
| 0.6 | `require_source_verification_for_approval` ayarı onayda uygulanmalı | Ayar kaydediliyor ama `approve_content` okumuyor (yerelde doğrulandı) |
| 0.7 | Panel verisini Parquet hazineden kurulan salt okunur kopyadan okumalı | `panel_backend` `archive/research.duckdb` okuyor; bu dosya #542'den beri yalnız geri dönüş kopyası, güncellenmiyor |
| 0.8 | Eski editoryal uçlar (`/drafts…`) canlıda kapalı: `DISABLE_LEGACY_WORKFLOW=1` | İki paralel iş akışı olur; eskisinde kimlik denetim kaydına yazılmıyor |

## Aşama 1: systemd birimi

Yeni birim `deploy/systemd/agroengine-panel.service` (mevcut birimlere dokunulmaz):

- **Ayrı kullanıcı:** `agroengine-panel`. Döngü süreçleri (`agroengine`) internetten gelen HTML/PDF ayrıştırıyor
  (`docs/GUVENILIRLIK_DENETIMI_2026-12-17.md`); panelin kullanıcı ve oturum veritabanı o kullanıcıdan okunamamalı.
- **Adres:** yalnız `127.0.0.1:8790`, `--workers 1`. Dışarı port açılmaz (ufw değişmez). 8765, 8788, 8888 aynı kalır.
- **Ortam:** `/etc/agroengine/panel.env` (0600, sahibi root). En az şu satırlar:
  `PANEL_ENV=production`, `ALLOW_LEGACY_ADMIN_TOKEN=0`, `PANEL_COOKIE_SECURE=1`, `DISABLE_LEGACY_WORKFLOW=1`,
  `PANEL_PUBLIC_ORIGIN=https://<panel alan adı>`, `PANEL_RBAC_DB=/var/lib/agroengine-panel/panel_rbac.sqlite3`.
  `ADMIN_TOKEN` yazılmaz. Birim `Environment=PUBLISH_BRIDGE=off` ile ortam dosyasının yayını açmasını engeller.
- **Dosya erişimi:** `StateDirectory=agroengine-panel` (yalnız SQLite), veri için `ReadOnlyPaths=` salt okunur
  anlık görüntü. `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateTmp=yes`, `NoNewPrivileges=yes`,
  `RestrictSUIDSGID=yes`, `MemoryMax=512M`. Bunlar `agroengine-mza-read.service` ile aynı çizgide.
- **Kurulum adımı:** `bootstrap.sh`'a yeni `panel-setup` / `panel-status` adımları. `deploy` ve `services`
  paneli başlatmaz. Kod, yayın kapısından (#553) geçen etiketle gelir.
- **Yedek:** `panel_rbac.sqlite3` için günlük `sqlite3 .backup` (sunucuda, 7 gün). Denetim kaydı yalnız eklenir;
  yedek dönüşü ayrıca prova edilir.

Kabul: `panel-status` birimi `active`, `curl 127.0.0.1:8790/health` `publish_enabled:false`, dışarıdan 8790 kapalı.

## Aşama 2: İlk yönetici

Parola GitHub iş akışı girdisine, job günlüğüne, kabuk geçmişine ya da sohbete hiçbir zaman yazılmaz.

**Önerilen: sunucuda etkileşimli komut.**
`sudo -u agroengine-panel /opt/agroengine/venv/bin/python -m app.panel_rbac ilk-yonetici --kullanici <ad> --ad-soyad "<ad>"`

- Parolayı `getpass` ile iki kez sorar; argüman ya da ortam değişkeni olarak kabul etmez.
- Etkin bir yönetici varsa reddeder (yalnız ilk kurulum içindir; sonrası panelden).
- Denetim kaydına `user_create`, aktör `bootstrap` olarak yazılır.

**Seçenek (editör SSH kullanmak istemezse):** `bootstrap.sh panel-ilk-yonetici` tek kullanımlık, 30 dakikalık
kurulum kodu üretir. Kod yalnız sunucuda root'a açık dosyaya yazılır, job günlüğüne yazılmaz. Editör paneldeki
"ilk kurulum" ekranında kodu ve kendi parolasını girer. Bu seçenek ek kod ister: kodun özetle saklanması,
tek kullanım ve süre denetimi.

Kabul: ikinci kez çalıştırılan komut reddeder. Yönetici kendini düşüremez (0.2). Denetim kaydında tek
`bootstrap` satırı var.

## Aşama 3: Cloudflare erişimi

- **Ayrı alan adı** (ör. `panel.<alan>`), mevcut tünelde ayrı giriş kuralı → `http://127.0.0.1:8790`.
  `scripts/server/mza_tunnel_ingress.py` bugün yalnız `127.0.0.1:8788`'e izin veriyor. İzin listesi bilinçli
  olarak iki adrese genişletilir ve testlenir. `8765`/`8888` yasağı kalır.
- **Cloudflare Access** uygulaması panelin önünde: yalnız editörün belirlediği e-posta adresleri (tek kullanımlık
  kod ya da kurum kimliği). Panelin kendi girişi kalır; Access ikinci kapıdır. Panel internete Access'siz açılmaz.
- **İstemci adresi:** panel `CF-Connecting-IP`'yi yalnız istek `127.0.0.1`'den geldiğinde ve
  `PANEL_TRUST_CF=1` iken kullanır (0.4). Başka durumda başlık yok sayılır.
- **Önbellek:** `/api/*` için Cloudflare önbelleği kapalı (panel `Cache-Control: no-store` gönderiyor; kural
  ayrıca yazılır).
- **Köken:** `httpHostHeader` ayarlanmaz; CSRF denetimi `PANEL_PUBLIC_ORIGIN` ile yapılır (0.5).

Kabul: Access dışından istek panel koduna ulaşmaz (Access 302/403). Access içinden giriş, onaya gönderme,
role bağlı onay yetkisi ve çıkış uçtan uca çalışır. Yanlış parola denemeleri yalnız o istemciyi kilitler.

## Aşama 4: Açılış ve geri dönüş

1. Access politikası yalnız editör. Bir hafta yalnız okuma ve deneme içerikleri.
2. Sonra editör, onaylayıcı ve diğer kullanıcılar panelden eklenir.
3. **Geri dönüş (tek komut):** `systemctl stop agroengine-panel` ve tünelden panel kuralının kaldırılması.
   Döngü, köprü ve arşiv etkilenmez, çünkü panel yalnız kendi SQLite'ına yazar ve veriyi salt okunur kopyadan okur.

## Açılış sırası (editör adımları)

1. #554 ve bu PR yeşil olunca birleştirilir (yalnız editör).
2. Sunucuya kurulum: Server bootstrap → `deploy` (yayın kapısı #553 birleştiyse yayın etiketiyle).
3. GitHub depo değişkeni `PANEL_PUBLIC_ORIGIN` = `https://<panel alan adı>` (sır değil).
4. Server bootstrap → `panel-setup`. Panel yalnız `127.0.0.1:8790`'da açılır; çıktı `etkin_yonetici=0` ve ilk
   yönetici komutunu yazar.
5. Sunucuda SSH ile ilk yönetici: çıktıdaki `ilk-yonetici` komutu (parolayı terminal sorar).
6. Cloudflare panosu: tünele `panel.<alan>` → `http://127.0.0.1:8790` genel ana makine adı ve aynı alan adı için
   Access uygulaması (yalnız editörün e-postaları). Access olmadan bu kural eklenmez.
7. Server bootstrap → `panel-status` ve tarayıcıdan giriş denemesi.

Geri dönüş: Cloudflare'da panel kuralı silinir, sunucuda `systemctl disable --now agroengine-panel`.

## Editör kararları

1. İlk yönetici yöntemi: SSH ile etkileşimli komut mu, tek kullanımlık kurulum kodu mu?
2. Panel alan adı ve Cloudflare Access'te izin verilecek e-posta adresleri.
3. Panel verisinin kaynağı: mevcut MZA anlık görüntüsü mü (`/var/lib/agroengine/snapshot`), yoksa panel için
   ayrı bir anlık görüntü mü?
