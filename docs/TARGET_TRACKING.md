# Hedef takibi (vizyon 2027–2029)

`VISION_AND_TARGETS.md` hedeflerinin ölçülebilir karşılığı `config/targets.json`'dadır. Ölçüm `app/target_progress.py` ile, `server-sync` iş akışında (2 saatte bir; gün başına tek kayıt, gün içinde güncellenir) bilgi hazinesinden yapılır. Tahmin yapılmaz.

**Çıktılar (data dalı):**
- `archive/target-progress.json`: günün raporu
- `archive/TARGET_PROGRESS.md`: okunur tablo
- `target_progress` tablosu (`research.duckdb`): günlük geçmiş; bilgi büyümesi 7 günlük farkla hesaplanır

**Durumlar ayrı sayılır:** aday, künye, doğrulandı, editör onaylı. Hedefe ("doğrulanmış benzersiz kayıt") yalnızca **doğrulandı** ve **editör onaylı** kayıtlar girer:

| Kaynak | Doğrulandı / editör onaylı sayılan |
|---|---|
| `indicator_verifications` | Kaynak tablosuyla bağımsız doğrulanan gösterge değeri (`status = doğrulandı`) |
| `knowledge_entries` | `verification = doğrulandı`; `review_status = onaylandı`; editör düzeltmesi ve öneri sonucu kayıtları |
| `cost_observations` | `status = onaylı` (editör) |

Künye (bilimsel kayıt), aday maliyet, Türkiye karşılığı adayı ve haber kayıtları hedefe sayılmaz; ayrı raporlanır.

**Metrikler:** doğrulanmış kayıt, aktif kaynak (son 7 günde okunan alan adı), bilimsel yayın, teknoloji kaydı, güncel maliyeti olan ürün, maliyet verisi olan il, göstergelerde ülke/bölge, döngü başarı oranı (sunucu, son 7 gün), kanıt sözleşmesi uyumu, sayısal veride dönem ve birim, mükerrer oranı.

**Hız:** Sayısal hedeflerde başlangıçtan (7 Aralık 2026) kilometre taşına doğrusal beklenen değer hesaplanır; altındaysa "geride". Hedefler ilk 30 günlük ölçümle editör kararıyla gözden geçirilir; gerekçesiz değiştirilmez.

**Ölçülmeyenler** (`not_measured`, gerekçesiyle): karşılaştırma sayısı, çözüm önerisi, fizibilite, yedekleme başarısı (sağlık kontrolünde). Gerçekleşmeyen hedef tamamlanmış gösterilmez.

**Editör örneklem denetimi (`app/sample_audit.py`):** Her ISO haftası hazineden tabakalı, haftaya bağlı belirlenimci 20 kayıt seçilir (çapraz doğrulanmış değer, PDF doğrulaması, maliyet adayı, bilimsel künye, Türkiye–dünya karşılaştırması). `ornekleme-denetimi` etiketli bir issue açılır: her kayıt için iddia, kaynak bağlantısı, **Doğru / Yanlış** kutuları. Editör işaretleyip kapatınca kararlar `audit_results` tablosuna yazılır. Doğruluk = doğru / (doğru + yanlış); boş ya da iki kutusu işaretli kayıt sayılmaz. Hedef ≥ %98. `server-sync` içinde çalışır; issue yazma dışında dışarıya yazmaz.
