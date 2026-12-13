# Dağıtık bilgi toplama ve senkronizasyon

**Karar (editör, 13 Aralık 2026):** sunucu ana bilgi toplama merkezi, GitHub bilgi işleme ve geliştirme merkezi.
GitHub'un her kaynağa doğrudan erişmesi gerekmez. Türkiye kamu siteleri (TÜİK, Tarım ve Orman Bakanlığı, TMO, TKDK)
GitHub'dan (yabancı IP) okunamıyor; sunucu TÜİK'in resmî servisine ulaşıyor (44 akış, 13 Aralık 01:25 UTC denetimi).

## Akış

```
sunucu (cycle.sh, 4 saatte bir)                         GitHub (server-sync.yml, SSH ile yalnız okur)
  toplayıcılar → paket zarfı → outbox/<id>.json.gz  ──►  latest.json içinde paketler
                                                           ingest: SHA-256 doğrula → server_packages (bir kez)
                                                           → türün birleştiricisi → hazine (tek yazar)
  döngü başı: data dalından hazine indir  ◄──────────────  data dalı (research.duckdb, server-status.json)
  → server_packages'ta özeti eşleşeni outbox'tan sil
GitHub source-intake: server-status.json'daki kaynak_yonlendirme'de "sunucu" olan kaynağı sorgulamaz.
```

## Talimat maddeleri

| # | Madde | Durum (A1 = bu PR) |
|---|---|---|
| 1 | #375'i temel al | A1: #375 paket düzenine çevrildi |
| 2 | Bütün bilgi türleri | A1: zarf 10 türü tanır; birleştirici `haber` ve `kaynak_durumu`. Diğer türler A2'de (her toplayıcı ve birleştiricisiyle) |
| 3 | GitHub ve sunucu başarı oranı ayrı | A1: `kaynak_ortam_basari` (kaynak, ortam, gün, deneme, başarı, son hata, son başarı) |
| 4 | Erişebilen ortamdan oku, çift sorgu yok | A1: `yonlendirme`; sunucu son 3 günde ≥%50 başarılı ve son başarı ≤24 saat ise GitHub o kaynağı sorgulamaz |
| 5 | Erişim hafızası kalıcı | A1: hazine tablosu (data dalı) |
| 6 | JSON, Parquet, sıkıştırma | A1: JSON + gzip. Parquet A2'de tablo türlerinde (istatistik, iklim) |
| 7 | Büyük belgeler R2 üzerinden | **Editör kararı gerekli:** depoda R2 kodu yok; AGENTS.md kural 6 Cloudflare'a yazan kodu yasaklıyor. Öneri: sunucu outbox + SSH çekimi + mevcut `veri-*` Release ekleri (dondurma sonrası) |
| 8 | Büyük ham veriyi sürekli commit etme | A1: paketler data dalına commit edilmez, yalnız işlenmiş satırlar hazineye girer |
| 9 | Kaynak, tarih, lisans, sürüm, doğrulama, SHA-256 | A1: zarf alanları |
| 10 | Başarısızlıkta sunucuda sakla, kontrollü yeniden dene | A1: onaysız paket kalır, sonraki dışa aktarımda en eskiden başlayarak bütçe (40 MB açık JSON) kadar yeniden gider |
| 11 | Doğrulanmadan silme | A1: yalnız `server_packages`'ta kimliği **ve** özeti eşleşen paket silinir; okunamayan dosya `outbox/bozuk/`'a taşınır |
| 12 | Mükerrer önleme | A1: paket kimliği içerikten; `server_packages` birincil anahtar; haber birleştiricisi yalnız hazinede olmayan makaleyi ekler |
| 13 | Tek yazıcı | A1: hazineye yalnız GitHub birleştirmesi yazar; sunucu yazmaz |
| 14 | Sunucu–GitHub farkı denetimi | A1: `server-status.json` → `server_outbox` (bekleyen, ertelenen, bozuk); A3'te düzenli fark raporu |
| 15 | Doğrulanmadan kesin bilgi yok | A1: zarf `dogrulama: aday` dışını reddeder |
| 16 | Siteyi toplama yükünden ayır | A2: sunucu döngüsündeki `inventory` adımı (site içerik listesi, 4 saatte bir tek JSON) GitHub'a taşınacak |
| 17 | Siteye yalnız onaylı sonuç | Değişmedi: `publish_enabled` kapalı, yayın köprüsü yalnız tasarım |
| 18 | robots, izin, API limitleri | Değişmedi: aynı okuma kodu, `robots_gate` |
| 19 | 4 GB RAM, 4 CPU | A1: ek süreç yok; paketleme dışa aktarımın içinde |
| 20 | Yeni motor/veritabanı yok | A1: yeni veritabanı yok; iki tablo mevcut hazinede |
| 21 | İş akışı dondurması | A1: iş akışı dosyasına dokunulmadı |
| 22 | Hata senaryoları testi | A1: `tests/test_toplama_paketi.py` (kesinti, yarım paket, bozuk veri, mükerrer, yeniden başlatma, onay özeti, yönlendirme) |
| 23 | 72 saatlik pilot | A3: sunucuda `bootstrap.sh` sonrası |
| 24 | Kaynak başına okuma, aktarım, işlenme raporu | A3 |
| 25 | Testler olmadan birleştirme yok | Her PR'da |

## Devreye alma

1. PR birleşir.
2. Sunucuda `scripts/server/bootstrap.sh` (kod güncellemesi).
3. İlk döngüde paketler outbox'a yazılır; `server-sync` çekiminde hazineye işlenir; sonraki döngüde onaylananlar silinir.
4. `kaynak_ortam_basari`'da sunucu verisi birikince (≥1 başarılı taze okuma) `server-status.json` yönlendirmesi oluşur; GitHub o kaynakları sorgulamayı bırakır. Sunucu durursa yönlendirme 24 saatte bayatlar ve GitHub hepsini yeniden okur.
