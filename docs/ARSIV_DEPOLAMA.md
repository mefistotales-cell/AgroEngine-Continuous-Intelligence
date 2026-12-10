# Ortak bilgi hazinesinin depolanması: ölçüm, seçenekler, öneri

Tarih: 10 Aralık 2026 · Durum: **editör kararı bekliyor** · Kod ve iş akışı değişikliği yok (pilot dondurması 14 Aralık 2026 13.50 TSİ'ye kadar).

Amaç: yem, TAGEM ve teknoloji hazineleri eklendiğinde dosya ve depo sınırlarına takılmamak. **Ortak hazine mantığı korunur:** tek hazine, tek yazar (yalnız GitHub iş akışları yazar), aynı tablolar, aynı kanıt sözleşmesi.

## 1. Ölçüm (`data` dalı `d183f45a`, 10 Aralık 2026)

| Ölçü | Değer |
|---|---|
| Depo boyutu (GitHub API `size`) | **2,48 GB** |
| `data` dalı commit sayısı | 215 (6–10 Aralık; günde 6–88) |
| Arşiv dosyaları | `research.duckdb` 85,5 MB · `consistency.duckdb` 37,8 MB · `tuik.duckdb` 30,9 MB |
| Son 40 `data` commit'inde DuckDB yazımı | 25'i üç dosyanın üçünü, 14'ü yalnız `research.duckdb`'yi yeniden yazdı |
| Yazanlar (215 commit) | Archive research run 69 · Record editorial queue run 52 · Server sync 39 · diğer |
| Aynı veri tablo başına Parquet (zstd) | **14,2 MB** (DuckDB'nin %9'u); en büyük tablo `consistency_checks` 3,6 MB, `regional_statistics` 2,8 MB |
| DuckDB'yi sıkıştırarak yeniden yazmak (`COPY FROM DATABASE`) | 85,5 → 80,8 MB; işe yaramıyor |
| Parquet gidiş-dönüş sınaması | 31 tablonun 31'i satır sayısı ve satır özetiyle (`bit_xor(hash(satır))`) birebir aynı; 0,6 s |

**Asıl sorun dosya sınırı değil, git geçmişi.** Her yazımda 154 MB'lık ikili DuckDB dosyaları baştan yazılıyor; git bunları farkla saklayamıyor. Geçmiş, verinin kendisinden (14 MB) yüzlerce kat hızlı büyüyor. GitHub sınırları: dosya başına 100 MB (50 MB'ta uyarı); depo için önerilen 1 GB altı, 5 GB'tan sonra kısıtlama riski. `research.duckdb` 100 MB'a, depo 5 GB'a bu hızla günler-haftalar içinde ulaşır. #262'deki 90 MB kontrolü aktarımı durdurur ama büyümeyi durdurmaz.

## 2. Kısıtlar

- Tek yazar kuralı (AGENTS.md 5, MOTOR_INTEGRATION_AUDIT K1): sunucu GitHub'a yazmaz; `data` dalına yalnız iş akışları yazar.
- `main` ve `data` dalına force push ve dal silme yok (AGENTS.md 4).
- Ücretli servis açılmaz; Cloudflare altyapısı değiştirilmez (R2 dışarıda).
- Sunucu 4 CPU / 4 GB RAM; sunucu arşivinin bağımsız yedeği yok (Restic ertelendi).
- İş akışı dosyaları 14 Aralık 13.50'ye kadar değişmez.

## 3. Seçenekler

| | Seçenek | Git büyümesi | Yeni servis | Hazine mantığı | Risk |
|---|---|---|---|---|---|
| A | **Tablo başına Parquet, `data` dalında** (manifest + içerik özeti; yalnız değişen tablo yazılır) | Yalnız değişen tablolar (KB–birkaç MB/commit) | Yok | Aynı: iş başında DuckDB Parquet'ten kurulur, sonunda değişen tablolar yazılır | Düşük; okuyan her iş "kur" adımı ister |
| B | GitHub Releases nesne deposu (arşiv varlık olarak; `data`'da yalnız manifest) | ~0 | Yok (GitHub) | Aynı; manifest hangi sürümün geçerli olduğunu söyler | Orta: saklama ve temizleme kuralı, eşzamanlı yazım manifestle korunmalı |
| C | Sunucu birincil depo | 0 | Yok | **Bozulur**: iki yazar, tek nokta arızası, yedeksiz | Yüksek |
| D | Harici nesne deposu (S3 uyumlu, ücretsiz katman) | 0 | Var (hesap, sır, kullanım şartları) | Aynı | Orta; editör ve hesap kararı |
| E | Git LFS | Sürümler LFS kotasına | GitHub LFS (ücretsiz 1 GB depolama ve trafik) | Aynı | Kota birkaç günde dolar |

## 4. Öneri

1. **A'yı uygulamak (14 Aralık 13.50 sonrası, ayrı PR'larla).**
   - `archive/hazine/<veritabanı>/<tablo>.parquet` ve `archive/hazine/MANIFEST.json` (tablo, satır sayısı, sıralı içerik sha256'sı, şema).
   - Tek modül (`app/hazine_store.py`):
     - `kur(klasör) → duckdb`: Parquet'ten geçici DuckDB kurar; manifestteki satır sayısı ve özetle doğrular.
     - `yaz(duckdb, klasör)`: yalnız özeti değişen tabloyu yeniden yazar.
   - Mevcut motorlar DuckDB'yi aynen kullanmaya devam eder; yalnız iş akışlarının başına "kur", sonuna "yaz" adımı gelir.
   - 100 MB sınırı fiilen ortadan kalkar: bugünkü bütün hazine 14 MB, en büyük tablo 3,6 MB. Yem, TAGEM ve teknoloji eklense bile tablo başına sınırın çok altında kalır.
   - Bir tablo büyürse dönem ya da kaynak bölümlerine ayrılır.
2. **Sunucu salt okuyucu ayna olur.** Sunucu `data` dalından Parquet'i çeker; K1'deki tek yazar kuralı aynen kalır. Sunucu motorları hazineyi okuyabilir, yazdıklarını mevcut sunucu paketiyle gönderir.
3. **B, yedek ve büyük ham dosyalar için.** Parquet hazine 1 GB'ı aşarsa ya da ham iklim ve PDF arşivleri gerekirse GitHub Releases'e taşınır. Haftalık şifreli yedek zaten Releases'te; `backup_verify` artık bütün tabloları doğruluyor (#264).
4. **Mevcut 2,48 GB geçmiş.**
   - Kurallar gereği `data` geçmişi yeniden yazılmaz. Seçenek: A'ya geçişte yeni bir `hazine` dalı tek commit'le Parquet anlık görüntüsünden başlar; `data` dalı salt okunur arşiv olarak donar.
   - Dal silme ve GitHub'dan depo küçültme talebi ayrı bir editör kararıdır.
   - Dal adı değişirse `data` dalını okuyan iş akışları ve sunucu birlikte güncellenir.

## 5. Geçişe kadar (dondurma boyunca)

- Yazım sıklığı değişmeden büyüme sürer. Tahmin: günde birkaç yüz MB git geçmişi.
- İsteğe bağlı geçici önlem (editör kararı): `server-sync` zamanlamasını 14 Aralık'a kadar seyreltmek. Bu, iş akışını devre dışı bırakmak ya da dosyayı değiştirmek demek; pilot ölçümünü etkileyebilir. Bu yüzden ajan yapmaz.
- Önceden uygulanan önlemler:
  - #267: USDA önbellek kırıcı parametresi her çalışmada ~2.400 mükerrer satır üretmesin.
  - #266: yeniden ayrıştırmada eski satırlar sürümlensin.

## 6. Editörden beklenen kararlar

1. Öneri A (Parquet, `data` dalında), B yalnız gerektiğinde: kabul mü?
2. A'ya geçişte yeni `hazine` dalı mı, aynı `data` dalında devam mı?
3. Dondurma bitene kadar `server-sync` sıklığına dokunulsun mu?

## 7. Kabul ölçütleri (A uygulandığında)

- Parquet'ten kurulan DuckDB ile bugünkü arşiv aynı: bütün tablolarda satır sayısı ve sıralı içerik özeti eşleşir.
- Bir çalışma yalnız değişen tabloları yazar; değişmeyen tablo yeni git nesnesi üretmez.
- Yedekleme ve geri yükleme testi (`backup.yml`) Parquet hazineyle geçer.
- Pilot ölçümleri (`target_progress`) geçişten önce ve sonra aynı sayıları verir.
