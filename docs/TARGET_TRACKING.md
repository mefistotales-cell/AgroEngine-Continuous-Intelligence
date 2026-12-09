# Hedef takibi (vizyon 2027–2029)

`VISION_AND_TARGETS.md` hedeflerinin ölçülebilir karşılığı `config/targets.json`'dadır. Ölçüm `app/target_progress.py` ile, `server-sync` iş akışında (2 saatte bir; gün başına tek kayıt, gün içinde güncellenir) bilgi hazinesinden yapılır. Tahmin yapılmaz.

**Çıktılar (data dalı):**
- `archive/target-progress.json`: günün raporu
- `archive/TARGET_PROGRESS.md`: okunur tablo
- `target_progress` tablosu (`research.duckdb`): günlük geçmiş; bilgi büyümesi 7 günlük farkla hesaplanır
- `archive/consistency.duckdb`: doğrulama fabrikası A1 sonuçları (`app/consistency.py`). `research.duckdb` içinde tutulmaz. `eşleşti ve tutarlı`, `tutarlılık testinden kaldı` ve `sıçrama işaretli` satırları `consistency_checks` tablosundadır. `test edilemedi` satırları tek tek yazılmaz; toplam `consistency_counts` tablosunda, kapsamı etkileyen üretim hücreleri (il, ürün, yıl) `consistency_untested_cells` tablosunda durur. A1 kayıt sayıları ve kapsam yüzdesi, satırların tamamı duruyormuş gibi aynıdır. Eski `consistency_checks` tablosu `research.duckdb` içindeyse bir sonraki çalışma onu bu dosyaya taşır, düşürür ve dosyayı küçültür. `server-sync` her iki dosyayı da data dalına yazar; her biri 90.000.000 baytın altında olmalıdır.

**A1 eşik sayısı:** Tam kapsanan il yüzdesi ve ürün yüzdesi, hedefleriyle birlikte durur. Rapor satırında ve `archive/target-progress.json` metriklerinde bir de sayı vardır: üretimi olan hücrelerinin en az `coverage.cell_share_min` kadarı kapsanan il sayısı ve aynı kuraldaki ürün sayısı. Varsayılan eşik 0,90 (`config/consistency_checks.json`, şema `cell_share_min`). Bu sayılar tam kapsanan hedefin yerine geçmez.

**Durumlar ayrı sayılır:** aday, künye, doğrulandı, editör onaylı. Hedefe ("doğrulanmış benzersiz kayıt") yalnızca **doğrulandı** ve **editör onaylı** kayıtlar girer:

| Kaynak | Doğrulandı / editör onaylı sayılan |
|---|---|
| `indicator_verifications` | Kaynak tablosuyla bağımsız doğrulanan gösterge değeri (`status = doğrulandı`) |
| `knowledge_entries` | `verification = doğrulandı`; `review_status = onaylandı`; editör düzeltmesi ve öneri sonucu kayıtları |
| `cost_observations` | `status = onaylı` (editör) |
| `cross_verifications` | En az iki farklı yayıncıda (alan adı) aynı ölçü, bölge, dönem ve birimde, göreli farkı ≤ %1 olan değer (`app/cross_verify.py`) |

**Çapraz doğrulama (`app/cross_verify.py`):** Gösterge gözlemleri, PDF'ten doğrulanan gösterge değerleri ve maliyet adayları aynı ölçüye göre gruplanır. Birim (kg/ha, t/ha, kg/da) ve sayı yazımı (3.482 / 3,482) tek biçime çevrilir. Her yayıncının kökeni (asıl kaynağı) `config/source_provenance.json`'dan okunur: FAO ve Eurostat bir ülkenin verisini o ülkenin resmî istatistik kurumundan derler; TEPGE Türkiye üretim/alan/verimde TÜİK kökenlidir (tablonun kaynak satırında TÜİK dışı kaynak varsa gözlemde `primary_source` ile belirtilir). İki farklı **kökenden** değer uyuşursa kayıt **doğrulandı** olur. Aynı kökenli yayıncıların uyuşması (ör. FAO–TÜİK) yalnız grupta başka köken yoksa **aktarım tutarlılığı**dır; doğrulanmış sayısına girmez. Bağımsız köken (USDA FAS) toleransın dışındaysa kayıt **çelişkili**dir; aynı kökenlilerin uyuşması bunu değiştirmez. Hiçbir çift uyuşmazsa da **çelişkili**dir. Çelişki nedeni (köken çifti, sapma, tolerans) kayda yazılır. Hasat edilen alan serisi yokken USDA hasat alanı ekilen alanla kıyaslanmaz: **karşılaştırılamaz (tanım farkı)**; doğrulanmış sayılmaz. Tek yayıncılı kayıt burada sınıflanmaz. Tolerans varsayılan %1; tahmin kurumu USDA PSD ile karşılaştırmada %5 (ürün bazında değiştirilebilir, `config/cross_verify.json`); kullanılan tolerans kayda ve rapora yazılır. USDA PSD ve Eurostat kayıtları (`open_data_records`) karşılaştırmaya girer. Tablo her çalışmada hazineden yeniden hesaplanır. `server-sync` içinde, hedef ölçümünden önce çalışır.

Künye (bilimsel kayıt), aday maliyet, Türkiye karşılığı adayı ve haber kayıtları hedefe sayılmaz; ayrı raporlanır.

**Metrikler:** doğrulanmış kayıt, Türkiye–dünya karşılaştırması (`comparisons` tablosu, aşılmamış benzersiz kayıt), aktif kaynak (son 7 günde okunan alan adı), bilimsel yayın, teknoloji kaydı, güncel maliyeti olan ürün, maliyet verisi olan il, göstergelerde ülke/bölge, döngü başarı oranı (sunucu, son 7 gün), kanıt sözleşmesi uyumu, sayısal veride dönem ve birim, mükerrer oranı. Kayıt tanımı (9 Aralık 2026, `docs/KAYIT_TANIMI.md`): mükerrer oranı kaynak + il + ürün/tür + dönem + gösterge anahtarıyla bütün kayıt tablolarında (mükerrer ÷ gelen satır; hedef %1'in altı), bilimsel yayın ve teknoloji yalnız kalıcı bağlantılı ve tam künyeli kayıt (kalanı "eksik künye"), hayvancılık kaydı (hedef 500).

**Hız:** Sayısal hedeflerde başlangıçtan (7 Aralık 2026) kilometre taşına doğrusal beklenen değer hesaplanır; altındaysa "geride". Hedefler ilk 30 günlük ölçümle editör kararıyla gözden geçirilir; gerekçesiz değiştirilmez.

**Ölçülmeyenler** (`not_measured`, gerekçesiyle): çözüm önerisi, yedekleme başarısı (sağlık kontrolünde). Gerçekleşmeyen hedef tamamlanmış gösterilmez.

**Karşılaştırma tablosu (`app/comparison/store.py`):** Kaynak okuma eksik kaydını (`gaps-registry.json`) her çalışmada yeniden yazdığı için geçmiş durumlar kayboluyordu. Her karşılaştırma artık `comparisons` tablosunda sürümlü tutulur: değerler, durum, güven, kanıt değişirse yeni sürüm eklenir, eskisi silinmez. Yalnızca son görülme tarihi ve olası Türkiye karşılıkları değiştiğinde yeni sürüm açılmaz. `server-sync` içinde çalışır.

**Editör örneklem denetimi (`app/sample_audit.py`):** Her ISO haftası hazineden tabakalı, haftaya bağlı belirlenimci 20 kayıt seçilir (çapraz doğrulanmış değer, PDF doğrulaması, maliyet adayı, bilimsel künye, Türkiye–dünya karşılaştırması). `ornekleme-denetimi` etiketli bir issue açılır: her kayıt için iddia, kaynak bağlantısı, **Doğru / Yanlış** kutuları. Editör işaretleyip kapatınca kararlar `audit_results` tablosuna yazılır. Doğruluk = doğru / (doğru + yanlış); boş ya da iki kutusu işaretli kayıt sayılmaz. Hedef ≥ %98. `server-sync` içinde çalışır; issue yazma dışında dışarıya yazmaz.

**Denetim kuralları (8 Aralık 2026):** Sayısal maddeler (karşılaştırma, maliyet, doğrulanmış değer) en az %60, künye en çok %40; yeterli sayısal madde yoksa örnek küçülür, oran bozulmaz. Aynı eksik kaydına (gap id) ya da aynı DOI'ye bağlı iki madde aynı haftaya düşmez. Karşılaştırma maddelerinde kayıttaki **tüm** kaynaklar ülke ve yılıyla etiketlenir (ör. "FAOSTAT – Türkiye 2023"); iddiadaki her ülke/yıl bir kaynakla eşleşmezse madde "kaynak eksik" uyarısı alır. Denetimden önce her kaynak bağlantısı denenir: 404/410 dönen "açılmıyor" diye işaretlenir ve varsa Wayback Machine arşivi eklenir (ağ hatası ölü sayılmaz). Künye başlığı DOI varsa Crossref'le karşılaştırılır; elle girilen künyelerde `title_verified` (PDF/Crossref, tarih) zorunludur (şema).

**Fizibilite çalışmaları (`app/feasibility.py`):** `config/scenario_assumptions.json`'daki her ekonomik vaka `app/economics.py` ile çözülür (NBD, İVO, geri ödeme, Monte Carlo, duyarlılık) ve `feasibility_studies` tablosuna sürümlü yazılır. Kaynaksız ya da eksik girdili vaka hesaplanmaz, raporda hata olarak görünür. Her vaka için hazinedeki maliyet verisi aranır: editör onaylı maliyet "kullanılabilir kanıt", aday "editör onayı bekleyen kanıt" olarak listelenir. Girdi kendiliğinden değiştirilmez. Hedef: 25 (Haziran 2027), 100 (Aralık 2027).

**Denetim kararlarının kayda yansıması (editör kararı, 8 Aralık 2026):** Kapanan denetimdeki son karar her eşitlemede uygulanır.
- Maliyet adayı: **Doğru** → `onaylı` (öneri kartında ve fizibilitede "kullanılabilir kanıt"), **Yanlış** → `reddedildi` (adaylardan ve sayımdan çıkar). Kaynakta değer sonradan değişirse onay eski değer içindir; kayıt yeniden `aday` olur.
- Türkiye–dünya karşılaştırması: **Doğru** → editör onaylı sayılır.
- Bilimsel künye: **Doğru** yalnızca künyenin (başlık, adres) doğruluğudur; bulgu onayı sayılmaz, künye olarak kalır.
- **Yanlış** işaretlenen kayıtlar editörün notuyla `denetim-duzeltme` etiketli "Denetimde yanlış bulunan kayıtlar" issue'sunda listelenir.

