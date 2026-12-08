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

**Ölçülmeyenler** (`not_measured`, gerekçesiyle): karşılaştırma sayısı, çözüm önerisi, yedekleme başarısı (sağlık kontrolünde), örneklem doğruluğu. Gerçekleşmeyen hedef tamamlanmış gösterilmez.

**Fizibilite çalışmaları (`app/feasibility.py`):** `config/scenario_assumptions.json`'daki her ekonomik vaka `app/economics.py` ile çözülür (NBD, İVO, geri ödeme, Monte Carlo, duyarlılık) ve `feasibility_studies` tablosuna sürümlü yazılır. Kaynaksız ya da eksik girdili vaka hesaplanmaz, raporda hata olarak görünür. Her vaka için hazinedeki maliyet verisi aranır: editör onaylı maliyet "kullanılabilir kanıt", aday "editör onayı bekleyen kanıt" olarak listelenir. Girdi kendiliğinden değiştirilmez. Hedef: 25 (Haziran 2027), 100 (Aralık 2027).
