# 30 günlük işletme pilotu: tasarım ve ölçüm planı (V2 §18)

**Durum (11 Aralık 2026): pilot BAŞLAMADI.** Bu belge bir tasarım ve ölçüm planıdır, gerçekleşmiş bir pilot değildir. Ön koşulların bir kısmı karşılanmadı (aşağıda). Pilot, gerçek sunucu erişimi ve 30 günlük çalışma kanıtı olmadan "tamamlandı" sayılmaz.

`config/pilot_targets.json` başka bir konudur: ürün verim hedeflerini tutar. Bu belge ise sistemin işletme pilotunu anlatır.

## 1. Ön koşullar: bugünkü durum

Kanıtlar ölçülmüş ya da PR'a bağlıdır.

| Ön koşul | Durum | Kanıt |
|---|---|---|
| #288 doğrulandı (MEDAS taşıması) | **Karşılandı, birleştirme bekliyor** | #292: üretim arşiviyle bütünlük profili |
| #251 düzeltildi (analiz kuyruğu > 48 saat) | **Karşılanmadı** | Kuyrukta 5 kayıt bekliyor, en eskisi 88,5 saat (11 Aralık 08.10 UTC). Düzeltmeler birleşmedi: #295 (Groq) ve #309/#310 (DeepSeek yedeği; iş akışı bağlantısı dondurma sonrası). |
| Üç veritabanının yedeği | **Kısmen** | `backup.yml` son çalışma 10 Aralık 10.50 UTC, başarılı. `tuik.duckdb` yedek kapsamına dondurma sonrası girecek. |
| Geri yükleme testi | **Karşılandı (tek çalışma)** | `backup.yml` "Geri yükleme testi" adımı, 10 Aralık: başarılı |
| Orchestrator çalışıyor | **Karşılandı, birleştirme bekliyor** | #299: 13 adım, motor yalıtımı |
| Üç prototip uçtan uca | **Karşılandı, birleştirme bekliyor** | #300, #308: üçü de 13/13 adım |
| Kaynak kullanımı ölçüldü | **Kısmen** | Döngü başına yük, bellek ve disk var. Adım başına süre ve bellek yok (`cycle.sh`, dondurma sonrası). |

**Sonuç.** Pilot bugün başlatılamaz. En erken başlangıç için şunlar gerekir:
1. İş akışı dondurmasının bitmesi (14 Aralık 2026 13.50 TSİ).
2. Yukarıdaki PR'ların birleştirilmesi.
3. #251'in sağlık denetimince kendiliğinden kapanması.
4. `tuik.duckdb`'nin yedeğe eklenmesi.

## 2. Hedefler ve ölçüm yöntemi

Değerler V2 §18'den alındı. Ölçüm araçları mevcut olanlardır; yeni izleme sistemi kurulmaz (`scripts/sistem_paneli.py`, #305).

| Hedef | Eşik | Nasıl ölçülür | Kaynak |
|---|---|---|---|
| Erişilebilirlik | ≥ %99 | Beklenen sunucu döngüsü içinde "ok" döngü oranı. Döngüler arası en uzun boşluk ayrıca raporlanır. | `research.server_runs` (data dalı) |
| Zamanlanmış görev başarısı | ≥ %95 | 30 günde zamanlanmış GitHub çalışmalarının başarılı oranı, iş akışı başına ve toplam | GitHub Actions REST |
| Doğrulanmış veri kaybı | 0 | Her gün: arşiv tablolarının satır sayısı azalmaz. Haftada bir geri yükleme testi başarılı. Yedek SHA-256'sı tutar. | `server_runs`, `backup.yml`, `hazine_store dogrula` (#297) |
| Kritik güvenlik hatası | 0 | Açık güvenlik uyarısı ve gizli anahtar sızıntısı yok. `spend_audit` ihlali yok. | GitHub güvenlik sekmesi, `health-check` |

Ek göstergeler (hedef değil, raporlanır): kaynak erişimi (çalışan/kayıtlı), 24 saatte yeni benzersiz kayıt, yapay zekâ başarı oranı, DeepSeek bakiyesi ve harcaması.

## 3. Başlangıç çizgisi (ölçülmüş, pilot öncesi)

Bunlar pilot sonucu değildir; karşılaştırma için alındı.

- **Sunucu döngüleri (7 Aralık 14.09 – 11 Aralık 04.03 UTC):** 34 döngü; 33 "ok", 1 "degraded" (%97,1). Döngüler arası medyan 2,7 saat, en çok 4,0 saat.
- **Son 10 çalışma (11 Aralık 08.10 UTC):**
  - `source-intake` 1/10. 10–11 Aralık'ta 8 başarısız; son çalışma başarılı.
  - `server-sync` 10/10, `health-check` 10/10.
  - `backup` 3/3, `provider-check` 4/4, `pilot-report` 3/3.
- **Kaynak:** yük 0,09; boş bellek 3.037/3.915 MB; boş disk 70,3 GB.
- **Arşiv boyutları:** research 62,9 MB, tuik 64,2 MB, consistency 37,5 MB. Tek dosya sınırı 90 MB.

Bu çizgiye göre en büyük risk `source-intake` başarısıdır: %10, hedef %95. Pilot başlamadan önce kök nedenin çözülmesi gerekir.

## 4. Günlük ve haftalık işler (pilot sırasında)

- **Günlük:**
  - `python scripts/sistem_paneli.py --arsiv <data kopyası> --github` çalıştırılır.
  - 15 gösterge `pilot/gunluk/<tarih>.md` dosyasına yazılır. Data dalına ajan yazmaz; editör ya da sunucu yazar.
- **Haftalık:**
  - geri yükleme testi;
  - `hazine_store karsilastir` ile Parquet ve DuckDB karşılaştırması;
  - DeepSeek bakiyesi.
- **Olay kaydı:** her başarısız döngü ve iş akışı için neden, etki, düzeltme ve PR bağlantısı.
- **Durdurma ölçütü:** doğrulanmış veri kaybı ya da kritik güvenlik hatası. Pilot durur ve yeniden sayım başlar.

## 5. Sonuç raporu (30. gün)

Her hedef için şunlar yazılır:
- ölçülen değer, eşik, geçti/kaldı ve kanıt bağlantısı;
- tahmini ve ölçülmüş değerlerin ayrı tutulması.

Eksik gün varsa pilot uzatılır. Eksik gün tahminle doldurulmaz.

## 6. Bu belgenin sınırları

- Sunucuya doğrudan erişim bu oturumda yoktu. Değerler data dalı arşivinden ve GitHub API'sinden okundu.
- Erişilebilirlik, döngü kaydına dayanır. Döngü hiç başlamazsa kayıt da oluşmaz. Bu yüzden beklenen döngü sayısı zamanlamadan hesaplanır ve kayıtla karşılaştırılır.
