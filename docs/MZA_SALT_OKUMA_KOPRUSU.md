# Salt okunur MZA köprüsü (Aşama 5)

Bu, `docs/PUBLISH_BRIDGE.md` içindeki yayın köprüsü değildir. Site deposuna ve canlı siteye yazılmaz. Cloudflare'a yazılmaz; `bridge-setup` tünel girişini yalnız okur (GET). `publish_enabled` false kalır. `PUBLISH_BRIDGE` birimde `off` sabitlenir; ortam dosyası bunu açamaz.

## API nerede

`app/mza_read_api.py` bu depoda yoktur. Modül `MZA-Research-Core` deposundadır (`app/mza_read_api.py`, uvicorn hedefi `app.mza_read_api:app`). Sunucuda ayrı kurulur; varsayılan kök `/opt/mza-research-core`. Kök `MZA_APP_ROOT` ile değişir. Bu depo modülü kopyalamaz.

Uçlar `GET /v1/status`, `/v1/engines`, `/v1/knowledge`. İstek başlığı `X-MZA-Token`. Dinleme yalnız `127.0.0.1:8788`, tek worker. `8765` (mevcut panel) ve `8888` (SearXNG) bu köprüye ve tünele bağlanmaz.

## Anlık görüntü

`scripts/server/refresh_mza_snapshot.sh` canlı `/var/lib/agroengine/research.duckdb` dosyasını duckdb ile açmaz. Dosyayı `/var/lib/agroengine/snapshot/` altında geçici bir kopyaya alır, kopyayı doğrular (`knowledge_entries`, `run_ledger`), `0640` yapar ve `research-readonly.duckdb` adına atomik taşır. Kopyadan önce ve sonra kaynak `st_size`, `st_ino`, `st_mtime_ns`, `st_ctime_ns` ve SHA-256 ile karşılaştırılır. Aynı saniye içinde yazılsa, checkpoint olsa veya WAL belirirse önceki anlık görüntü durur ve geçici dosya silinir. Zamanlayıcı 15 dakikada birdir. Çalışan kullanıcı `agroengine`dir.

Okuma servisi `MZA_ARCHIVE_SNAPSHOT` ile bu kopyayı açar. Canlı arşive okuyucu kilit binmez.

## Kurulum

Sıra: bu sürüm sunucuya deploy edilir, `MZA-Research-Core` `/opt/mza-research-core` altına konur, sonra Server bootstrap elle `bridge-setup` çalışır.

`bridge-setup` resmi `cloudflared` paketini kurar, `/etc/agroengine/mza-read.env` ve `/etc/agroengine/cloudflared.env` dosyalarını `0600` bekler, anlık görüntü zamanlayıcısını ve `agroengine-mza-read.service` birimini açar, `http://127.0.0.1:8788/v1/status` adresini yerelde doğrular. `agroengine-cycle`, `agroengine-stres`, `agroengine-watch` ve SearXNG durdurulmaz.

`MZA_READ_TOKEN` (en az 40 karakter) ve `CF_TUNNEL_TOKEN` GitHub sırlarıdır. İş akışı bunları ssh standart girdisiyle yazar. Betikler, birim dosyaları ve günlük değeri yazdırmaz. Tünel jetonu `cloudflared` komut satırında değildir; süreç `TUNNEL_TOKEN` ortam değişkenini okur. Giriş kuralları kurulumu bitirmeden doğrulanır. İzinli tek servis `http://127.0.0.1:8788`, sonda `http_status:404`. `https://127.0.0.1:8788`, `8765`, `8888` veya başka bir rota kurulumu durdurur. `result.config.ingress` baştan sona okunur. `result_info` başka sayfa gösterirse sayfalar birleştirilir; imleç veya eksik sayım şüphesinde kurulum durur. API 401/403/500, ağ hatası, zaman aşımı, bozuk JSON veya `success: false` de durdurur. Hata metnine jeton yazılmaz. Yerel `/etc/cloudflared/config.yml` yoksa `CLOUDFLARE_API_TOKEN`, `CF_ACCOUNT_ID` ve `CF_TUNNEL_ID` ile uzak kayıt okunur. İkisi de yoksa kurulum, eksik olanı yazarak durur.

`bridge-status` yalnız okur: anlık görüntünün yaşı, `agroengine-mza-read.service`, `cloudflared` ve ortam dosyasının varlığı. Sır dosyasının içeriği yazdırılmaz.

Yapılandırma sözleşmesi `config/mza_read_bridge.json`.
