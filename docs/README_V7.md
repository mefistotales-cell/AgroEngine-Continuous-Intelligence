# Çukurova Defteri | Research Pro v0.2

Çalışan yerel editör MVP'si; canlı araştırma sağlayıcıları henüz bağlı değildir. Wix yok; mevcut Cloudflare dağıtımına müdahale edilmez.

## Başlatma
Python 3.11+, Docker Compose. `.env.example` dosyasını `.env` olarak kopyala. `python -c 'import secrets; print(secrets.token_urlsafe(32))'` ile anahtar üret ve ADMIN_TOKEN alanına yaz. `docker compose -p cukurova-research-pro up -d --build`. Panel: http://127.0.0.1:8765/ . Uzak sunucuda SSH tüneli kullan; portu internete açma. Anahtarı panelde gir. Kaynakları manuel ekle; incelemeye al, iki farklı alan adı ve editör notuyla onayla. Onay yayın anlamına gelmez. DuckDB aktarımı panelden elle başlatılır. Durdurma: `docker compose -p cukurova-research-pro down` (volume silme).

## Test
`python -m pip install -r requirements.txt pytest` ardından `python -m pytest -q`. Bu ortamda 13 test başarılı. DuckDB paketi mevcut olmadığı için arşiv aktarımı, Docker ve harici sağlayıcılar canlı test edilmedi. Panelin tarayıcı testi yapılmadı.

## Veri ve entegrasyon
SQLite operasyonel kayıt/işlem günlüğü, DuckDB analitik arşiv. Tek servis ve tek yönetici MVP'si. Kaynak kataloğu aday listesi; etkin canlı akış yok. `docs/PRO_ROADMAP.md` üretim geçiş planı. Eski sürümün veri dosyalarını doğrudan paylaşma; önce yedek ve kontrollü aktarım. `app.cli demo` eski sürüm arşiv örneğidir, yeni editör kuyruğunu doldurmaz.

## v0.3 analiz katmanı
`docs/POLICY_ENGINE.md` ve `app/policy.py`: 13 analiz işlevi için görev sözleşmesi, karşılaştırma ve varsayımsal maliyet hesapları, makale planı. Yeni API yalnızca taslak döndürür; canlı yapay zekâ, otomatik tetikleyici, kalıcı analiz arşivi ve panel bağlantısı henüz yoktur.

## v5 site adaptörü
`app/site_memory.py` salt okunur envanter, sürüm arşivi ve çift haber inceleme adayları sağlar. `docs/CLOUDFLARE_SITE.md` gerçek siteye göre yayın sözleşmesidir. Otomatik yayın kapalı; harici motorlar entegrasyon hedefidir.

## v6 — Global Research Network
- `config/global_sources.json`: 82 kaynak adayı, 9 coğrafi küme, 10 sorgu dili. Ana sayfa adresleri keşif tohumu; RSS/API ve erişim hakları tek tek doğrulanmadı. Kaynaklar varsayılan olarak etkin değil.
- `app/research_network.py`: kaynak tekrarını azaltan, geçmiş kullanım ağırlığı kabul eden, bölge/konu bazlı çok dilli sorgu planlayıcı ve tarih kontrollü taslak kabulü.
- `python -m app.research_network --date 2026-12-06 --output examples/query-plan.json`: 341 sorgu görevi; ağ isteği veya yayın yapmaz.
- `docs/GLOBAL_NETWORK.md`: bütün motorların üretim sözleşmesi, derin araştırma, kaynak kalitesi, seri sentezi ve Cloudflare koruma kapıları.
- Bu sürümde yerel `python -m pytest -q`: 30 başarılı. Harici motorlar ve canlı sağlayıcılar çalıştırılmadı. Eski bileşenler ve dosyalar korunmuştur. SQLite MVP korunur; PostgreSQL, Qdrant, Temporal ve diğer üretim bileşenleri hedef entegrasyonlardır.

## v7 — Continuous Intelligence (6 Aralık 2026)
V6 bütün dosyaları korunmuştur; canlı entegrasyonlar tamamlanmış sayılmaz. V7, kalıcı SQLite görev kuyruğu ve editör geri bildirimlerine dayalı kaynak rotasyonu, kaynak inceleme önerileri, site envanteri ve seri bağları ekler. Kendi kodunu değiştirmez. Her saat/3 saat/6 saat/gün/hafta/90 günlük aralıklar UTC slotlarına göre planlanır; araştırma günü İstanbul saatidir. Kesinti sonrası mevcut işler korunur; kaçırılan tüm zaman dilimlerini geriye dönük oluşturmaz. Ağ sağlayıcısı yapılandırılmadığından sorgular planlanır, yürütülmez; ilgili görevler `blocked` durumuna geçer. Başarısız görevler raporlanır, zaman aşımına uğrayan iş en çok 3 kez alınır. 

### Yerel pilot
`python -m app.continuous --inventory /path/to/icerik.json --loop` (envanteri güncel ana depodan dışarı aktar; orijinal dosya salt okunur). Bu süreç araştırma planı ve görev çıktılarını `data/tasks` içinde, öğrenme hafızasını `data/continuous.sqlite3` içinde tutar. Durdurmak için Ctrl+C. Docker ile `docker compose -p agroengine-v7 up -d --build` mevcut web panelini ve sürekli planlayıcıyı başlatır; `data/site/icerik.json` envanter dosyasını yönetici sağlamalıdır. Envanter mevcut değilse site eşitlemesi bloklanır/başarısız olur, boş bir arşiv oluşturup mevcut yazıları silmez. Canlı siteye push/deploy yapılmaz.

Yeni fonksiyonlar ve üretim gereksinimleri: `docs/CONTINUOUS_INTELLIGENCE.md`. Test: `python -m pytest -q`. Gerçek sonuç `docs/TEST_V7.txt`.
