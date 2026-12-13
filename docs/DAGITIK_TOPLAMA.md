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
| 2 | Bütün bilgi türleri | A1: `haber`, `kaynak_durumu`. A2: tablo farkı — sunucu toplayıcılarının hazine kopyasına yazdığı yeni satırlar: bilimsel (`knowledge_entries`), istatistik (`indicator_observations`, `indicator_verifications`, `open_data_records`), maliyet (`cost_observations`, `cost_doc_progress`), hayvancılık (`livestock_*`), belge (`source_files`). Dosya çıktılı türler (iklim, fenoloji, teknoloji veri setleri, büyük belgeler) A2b: dondurma sonrası SSH çekimi |
| 3 | GitHub ve sunucu başarı oranı ayrı | A1: `kaynak_ortam_basari` (kaynak, ortam, gün, deneme, başarı, son hata, son başarı) |
| 4 | Erişebilen ortamdan oku, çift sorgu yok | A1: `yonlendirme`; sunucu son 3 günde ≥%50 başarılı ve son başarı ≤24 saat ise GitHub o kaynağı sorgulamaz |
| 5 | Erişim hafızası kalıcı | A1: hazine tablosu (data dalı) |
| 6 | JSON, Parquet, sıkıştırma | A1–A2: JSON + gzip (tablo paketi 50.000 satırda bölünür). Parquet A2b'de dosya çıktılı türlerde |
| 7 | Büyük belgeler R2 üzerinden | **Editör kararı gerekli:** depoda R2 kodu yok; AGENTS.md kural 6 Cloudflare'a yazan kodu yasaklıyor. Öneri: sunucu outbox + SSH çekimi + mevcut `veri-*` Release ekleri (dondurma sonrası) |
| 8 | Büyük ham veriyi sürekli commit etme | A1: paketler data dalına commit edilmez, yalnız işlenmiş satırlar hazineye girer |
| 9 | Kaynak, tarih, lisans, sürüm, doğrulama, SHA-256 | A1: zarf alanları |
| 10 | Başarısızlıkta sunucuda sakla, kontrollü yeniden dene | A1: onaysız paket kalır, sonraki dışa aktarımda en eskiden başlayarak bütçe (40 MB açık JSON) kadar yeniden gider |
| 11 | Doğrulanmadan silme | A1: yalnız `server_packages`'ta kimliği **ve** özeti eşleşen paket silinir; okunamayan dosya `outbox/bozuk/`'a taşınır |
| 12 | Mükerrer önleme | A1: paket kimliği içerikten; `server_packages` birincil anahtar; haber birleştiricisi yalnız hazinede olmayan makaleyi ekler |
| 13 | Tek yazıcı | A1: hazineye yalnız GitHub birleştirmesi yazar; sunucu yazmaz |
| 14 | Sunucu–GitHub farkı denetimi | A1: `server-status.json` → `server_outbox` (bekleyen, ertelenen, bozuk); A3'te düzenli fark raporu |
| 15 | Doğrulanmadan kesin bilgi yok | A1: zarf `dogrulama: aday` dışını reddeder |
| 16 | Siteyi toplama yükünden ayır | A2: sunucu döngüsü siteden okumaz (`inventory` adımı kaldırıldı); site listesi yalnız GitHub işleme zincirinde mükerrer kontrolü için |
| 17 | Siteye yalnız onaylı sonuç | Değişmedi: `publish_enabled` kapalı, yayın köprüsü yalnız tasarım |
| 18 | robots, izin, API limitleri | Değişmedi: aynı okuma kodu, `robots_gate` |
| 19 | 4 GB RAM, 4 CPU | A1: ek süreç yok; paketleme dışa aktarımın içinde |
| 20 | Yeni motor/veritabanı yok | A1: yeni veritabanı yok; iki tablo mevcut hazinede |
| 21 | İş akışı dondurması | A1: iş akışı dosyasına dokunulmadı |
| 22 | Hata senaryoları testi | A1: `tests/test_toplama_paketi.py` (kesinti, yarım paket, bozuk veri, mükerrer, yeniden başlatma, onay özeti, yönlendirme) |
| 23 | 72 saatlik pilot | A3: sunucuda `bootstrap.sh` sonrası |
| 24 | Kaynak başına okuma, aktarım, işlenme raporu | A3 |
| 25 | Testler olmadan birleştirme yok | Her PR'da |

## A2: tablo farkı ve işleme zinciri

- Sunucu döngüsü data dalından indirdiği hazineyi `runs/<ts>/baseline.duckdb` olarak saklar; toplayıcılar çalışma
  kopyasına yazar; dışa aktarımda izinli tablolardaki yeni satırlar (`EXCEPT`) türüne göre paketlenir, taban silinir.
  Hazine tazelenemediyse taban yoktur ve tablo paketi üretilmez (bütün tabloyu göndermemek için).
- GitHub'da `tablo_birlestir`: tablo yoksa paketteki şemayla (birincil anahtarıyla) oluşturur; `INSERT OR IGNORE`
  (aynı satır ikinci kez gelirse eklenmez). Listede olmayan tablo, ya da hazinedeki tabloyla sütun farkı olan paket
  reddedilir; onay yazılmaz, paket sunucuda kalır.
- İşleme zinciri: GitHub sunucuya yönlendirilen kaynağı okumaz; sunucunun bu kaynaklardan son 48 saatte okuduğu
  adaylar `server-status.json` → `sunucu_adaylari` ile gelir, GitHub'ın tarih penceresinden yeniden geçer ve
  eşleştirme, eksik, bilim, inceleme kuyruğu zincirine girer (`okuyan_ortam: sunucu`; sürüm özetine girmez, ikinci
  sürüm oluşmaz).

## Devreye alma

1. PR birleşir.
2. Sunucuda `scripts/server/bootstrap.sh` (kod güncellemesi).
3. İlk döngüde paketler outbox'a yazılır; `server-sync` çekiminde hazineye işlenir; sonraki döngüde onaylananlar silinir.
4. `kaynak_ortam_basari`'da sunucu verisi birikince (≥1 başarılı taze okuma) `server-status.json` yönlendirmesi oluşur; GitHub o kaynakları sorgulamayı bırakır. Sunucu durursa yönlendirme 24 saatte bayatlar ve GitHub hepsini yeniden okur.
