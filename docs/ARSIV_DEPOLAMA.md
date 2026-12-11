# Ortak bilgi hazinesinin depolanması: ölçüm, seçenekler, öneri

Tarih: 10 Aralık 2026 · Durum: **editör kararı verildi (10 Aralık 2026, §6)** · Kod ve iş akışı değişikliği yok (pilot dondurması 14 Aralık 2026 13.50 TSİ'ye kadar).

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
- **Köprü (10 Aralık 2026):** `server-sync` her çalışmada `app.consistency run` komutunu zaten çalıştırıyor. Bu komut artık sonunda `research.duckdb` 80 MB'ı aşarsa canlı tabloları sıkıştırarak yeniden yazıyor (`shrink_if_large`). Yeni dosya yalnızca daha küçükse ve her tablonun satır sayısıyla birincil anahtar ve tekillik kısıtları aynıysa eskisinin yerine geçiyor. Gerçek arşiv kopyasında 88,6 → 81,5 MB oldu, içerik ve kısıtlar aynı kaldı, ikinci bilgi adımı 0 yeni sürüm ekledi. İş akışı dosyası değişmedi. Bu önlem git geçmişinin büyümesini durdurmaz; kalıcı çözüm §6'daki Parquet geçişidir.
- Önceden uygulanan önlemler:
  - #267: USDA önbellek kırıcı parametresi her çalışmada ~2.400 mükerrer satır üretmesin.
  - #266: yeniden ayrıştırmada eski satırlar sürümlensin.

## 6. Editör kararı (10 Aralık 2026)

| Soru | Karar |
|---|---|
| 1. Öneri A (Parquet, `data` dalında), B yalnız gerektiğinde | **Kabul.** Parquet depolama mimarisi uygulanacak. |
| 2. Yeni `hazine` dalı mı, `data` dalında devam mı | **`data` dalı ve ortak hazine yapısı korunur.** Parquet `data` dalında `archive/hazine/` altına yazılır; yeni dal açılmaz; `data` geçmişi yeniden yazılmaz, dal silinmez. |
| 3. Dondurma boyunca `server-sync` sıklığı | **Dokunulmaz.** Pilot süresince iş akışları değiştirilmez. |
| Uygulama zamanı | **14 Aralık 2026 13.50 TSİ sonrası**, §4'teki ayrı küçük PR'larla ve §7 kabul ölçütleriyle. |

Uygulama sırası (14 Aralık sonrası):
1. `app/hazine_store.py` (`kur`, `yaz`, manifest) ve gerçek arşivle gidiş-dönüş testi; iş akışı değişmez.
2. İş akışlarına "kur" ve "yaz" adımları; DuckDB dosyaları bir geçiş süresi boyunca Parquet'le birlikte yazılır.
3. §7 ölçütleri gerçek çalışmalarla sağlanınca DuckDB dosyalarının `data` dalına yazılması bırakılır (dosyalar geçmişte kalır).
4. `backup.yml`: `tuik` ve `consistency` dahil bütün hazine (bkz. #264).

**Adım 1 hazır (10 Aralık 2026, `app/hazine_store.py`; iş akışına bağlı değil):** `data` dalı `c746fb92` kopyasıyla gerçek gidiş-dönüş denendi:
- `research` (25 tablo, 650.499 satır), `consistency` (4 tablo, 326.353 satır) ve `tuik` (2 tablo, 178.542 satır) Parquet'e yazıldı, Parquet'ten yeniden kuruldu. Her tabloda satır sayısı ve içerik özeti eşleşti; 25 PK/UNIQUE kısıtı korundu.
- DuckDB'de toplam 159 MB olan hazine Parquet'te **12,5 MB** tutuyor; en büyük tablo `livestock_records` 3,1 MB.
- Yazım 5,1 sn, kurulum 9 sn, RSS 536 MB.
- İkinci yazımda 0 tablo yazıldı. Tek tablo değişince yalnızca o tablo yazıldı (24 tablo aynı kaldı). Aynı içerik bayt bayt aynı Parquet dosyasını üretti.
- `target_progress` asıl arşivde ve Parquet'ten kurulan arşivde aynı sayıları verdi.
- Adım 2 (iş akışlarına "kur" ve "yaz" adımları) 14 Aralık 13.50 TSİ sonrasına kalır.

## 7. Kabul ölçütleri (A uygulandığında)

- Parquet'ten kurulan DuckDB ile bugünkü arşiv aynı: bütün tablolarda satır sayısı ve sıralı içerik özeti eşleşir.
- Bir çalışma yalnız değişen tabloları yazar; değişmeyen tablo yeni git nesnesi üretmez.
- Yedekleme ve geri yükleme testi (`backup.yml`) Parquet hazineyle geçer.
- Pilot ölçümleri (`target_progress`) geçişten önce ve sonra aynı sayıları verir.

## 8. Taşıma doğrulaması ve kayıt üst verisi (V2 §13, 11 Aralık 2026)

İş akışı değişmedi; `hazine_store` hâlâ hiçbir iş akışına bağlı değil (bağlama dondurma sonrasına, ayrı PR).

**Taşıma artık iki aşamalı (`yaz`).**
1. Değişen tablolar geçici dosyaya yazılır. Her dosya geri okunur ve denetlenir:
   - satır sayısı ve içerik özeti arşivle aynı mı (veri kaybı);
   - sütun adları aynı mı;
   - birincil anahtar ve tekillik kısıtlarında mükerrer satır var mı.
2. Yeni durumdan geçici bir DuckDB kurulur ve arşivle sorgu sonuçları karşılaştırılır (`sorgu_karsilastir`). Tablo başına karşılaştırılanlar:
   - satır sayısı;
   - sütun adları ve veri tipleri;
   - her anahtarın farklı değer sayısı ve mükerrer satır sayısı;
   - sütun başına boş değer sayısı;
   - sayısal sütunlarda toplam, en küçük ve en büyük değer;
   - içerik özeti.
3. Bir fark bile varsa işlem durur: geçici dosyalar silinir, hazine ve manifest bayt bayt önceki hâlinde kalır. Fark yoksa dosyalar yerine konur. Yerine koyma sırasında hata olursa eski dosyalar ve manifest geri yüklenir.

Testler dört bozulmayı ayrı ayrı dener: veri kaybı, mükerrer kayıt, sorgu farkı, yerine koyma sırasında disk hatası. Dördünde de hazine bayt bayt eski hâlinde kalıyor. Geri yükleme satırları kaldırılınca test kırılıyor (mutasyonla denendi).

**Gerçek arşivle deneme** (`data` dalı `ad448a7`, 10 Aralık 17:48 UTC; bu makinede ölçüldü):

| Arşiv | Tablo | Satır | İlk yazım (tam doğrulamayla) | Tepe bellek | Değişiklik yokken | `kur` + sorgu karşılaştırması | Fark |
|---|---|---|---|---|---|---|---|
| `research.duckdb` 81,0 MB | 25 | 650.510 | 7,5 sn | 554 MB | 0,9 sn | 5,1 sn | 0 |
| `consistency.duckdb` 37,5 MB | 4 | 326.353 | 3,4 sn | 442 MB | 0,4 sn | 2,2 sn | 0 |
| `tuik.duckdb` 35,1 MB | 2 | 178.542 | 3,9 sn | 524 MB | 0,5 sn | 2,6 sn | 0 |

Üç arşiv birlikte 153,6 MB → Parquet 12 MB. Tepe bellek 4 GB sunucu sınırının altında.

Bu kopyada `regional_statistics` (533.668 satır) hâlâ `research.duckdb` içinde. MEDAS'ın `tuik.duckdb`'ye taşınması (yukarıdaki bölüm) bu kopyadan sonraki ilk source-intake çalışmasında gerçekleşir.

**Kayıt üst verisi: ölçülen kapsam.** Komut: `python -m app.hazine_store meta research.duckdb consistency.duckdb tuik.duckdb`. Aynı kopya üzerinde ölçüldü.

Okuma kuralları:
- Eşleme sütun adına göredir. JSON `payload` içindeki alanlar sayılmaz: ayrı sütunda olmayan bilgi sorguda süzülemez.
- "Kimlik" bir sütun adı aramaz; birincil anahtar ya da tekillik kısıtı ister.
- "—" o tabloda sütun yok demektir. Yüzde, dolu satır oranıdır.
- `status` sütunu sekiz tabloda iş durumudur (kuyruk, çalışma, dosya değişimi, sayım), doğrulama sayılmadı.
- `regional_statistics` ve `consistency_checks` tablolarındaki SHA-256 kaynak **dosyanın** özetidir, kaydın değil.
- `regional_statistics`'te kaynak adı (`source`) var, kaynak adresi yok; kaynak sütunu bu yüzden "—".


| Tablo | Satır | Kimlik | Kaynak | Yayın t. | Dönem | Coğrafya | Ürün/konu | Birim | Lisans | Kanıt | Doğrulama | Belirsizlik | Sürüm | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `research.analysis_queue` | 91 | %100 | — | — | — | — | %100 | — | — | — | — | — | — | — |
| `research.audit_results` | 20 | %100 | — | — | %100 | — | — | — | — | — | %100 | — | — | — |
| `research.comparisons` | 118 | %100 | %100 | — | %14 | %14 | %15 | %14 | — | %100 | — | — | — | — |
| `research.cost_observations` | 2.538 | %100 | — | — | %100 | %100 | %100 | %100 | — | — | %100 | — | %100 | — |
| `research.cross_verifications` | 703 | %100 | %100 | — | %100 | %100 | %100 | %100 | — | %53 | %100 | %92 | — | — |
| `research.decisions` | 15 | %100 | %100 | — | — | — | — | — | — | — | %100 | — | — | — |
| `research.feasibility_studies` | 1 | %100 | %100 | — | %100 | — | — | %100 | — | — | — | — | — | — |
| `research.indicator_observations` | 2.716 | %100 | — | — | %100 | %100 | %100 | — | — | — | — | — | — | — |
| `research.indicator_verifications` | 5 | %100 | %100 | — | %100 | %100 | %100 | — | — | — | %100 | — | — | — |
| `research.intake_sightings` | 5.940 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `research.intake_versions` | 3.364 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `research.knowledge_entries` | 4.500 | %100 | %82 | — | — | — | — | — | — | — | — | — | — | — |
| `research.livestock_identity` | 30.460 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `research.livestock_records` | 30.460 | %100 | %100 | %96 | %100 | %100 | %100 | %100 | %100 | %100 | %100 | — | — | %100 |
| `research.livestock_versions` | 30.460 | %100 | — | — | — | — | — | — | — | — | — | — | — | %100 |
| `research.model_usage` | 920 | %100 | — | — | %100 | — | — | — | — | — | — | — | — | — |
| `research.open_data_records` | 3.758 | %100 | %100 | — | %100 | %100 | %100 | %100 | — | — | — | — | — | — |
| `research.regional_statistics` | 533.668 | %100 | — | — | %100 | %100 | %100 | %100 | — | — | — | — | — | %100 |
| `research.review_queue_listings` | 262 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `research.run_ledger` | 43 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `research.server_runs` | 30 | %100 | — | — | — | — | — | — | — | — | — | — | %40 | — |
| `research.source_files` | 1 | %100 | %100 | — | — | — | — | — | — | — | — | — | — | %100 |
| `research.source_yield` | 2 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `research.target_progress` | 3 | %100 | — | — | %100 | — | — | — | — | — | — | — | — | — |
| `research.turkey_candidates` | 432 | %100 | %100 | — | — | — | — | — | — | — | — | — | — | — |
| `consistency.consistency_checks` | 318.289 | %100 | — | — | %100 | %100 | %100 | %100 | — | — | %100 | — | — | %100 |
| `consistency.consistency_counts` | 4 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `consistency.consistency_untested_cells` | 8.054 | %100 | — | — | %100 | %100 | %100 | — | — | — | — | — | — | — |
| `consistency.consistency_untested_reasons` | 6 | %100 | — | — | — | — | — | — | — | — | — | — | — | — |
| `tuik.tuik_flows` | 43 | %100 | — | — | — | — | — | — | — | — | — | — | — | %100 |
| `tuik.tuik_observations` | 178.499 | %100 | %100 | — | %100 | — | %100 | %64 | — | — | — | — | — | — |

Satır ağırlıklı (toplam 1.155.405 satır):

| Alan | Dolu satır oranı |
|---|---|
| Kimlik | %100,0 |
| Kaynak | %18,8 |
| Yayın t, | %2,5 |
| Dönem | %93,4 |
| Coğrafya | %77,9 |
| Ürün/konu | %93,4 |
| Birim | %86,9 |
| Lisans | %2,6 |
| Kanıt | %2,7 |
| Doğrulama | %30,5 |
| Belirsizlik | %0,1 |
| Sürüm | %0,2 |
| SHA-256 | %79,0 |

**Okuma.**
- Kimlik her tabloda var.
- Dönem, ürün/konu, birim, coğrafya ve SHA-256 büyük tablolarda var.
- Zayıf alanlar:
  - kaynak adresi %18,8;
  - doğrulama durumu %30,5;
  - yayın tarihi, lisans ve kanıt seviyesi %2,5–2,7 (yalnız `livestock_records` taşıyor);
  - belirsizlik %0,1;
  - sürüm %0,2.
- Bu alanlar bilinmeden doldurulmadı; eksik olarak raporlandı.

Kapatma yolu: alanları yeni sütunlar olarak toplayıcılara eklemek gerekiyor. `livestock_records` örnek yapıdır. Bu, şema değişikliği ve iş akışına bağlı yazımdır; tablo başına ayrı PR ile ve dondurma sonrasına bırakıldı. `MEDAS` ve `TÜİK` için kaynak adresi ve lisans akış düzeyinde (`tuik_flows`, `source_files`) bir kez tutulup kayda bağlanabilir. Kayıt başına kopyalamak gerekmez.

## MEDAS il tablosu `tuik.duckdb`'ye taşındı (10 Aralık 2026)

**Belirti.** 19:42 UTC'deki source-intake çalıştırmasında `persist-memory` adımı "Archive exceeds Git data branch limit" hatasıyla durdu. data dalındaki `research.duckdb` 82,6 MB'tı; birleştirme 90 MB sınırını aştı. Veri kaybı yok: hedef dosya yazılmadı, data dalındaki eski arşiv aynen duruyor.

**Neden.** Dosyada şişme yok: kopyalama dosyayı yalnız 82,6 → 81,8 MB küçültüyor. Yer, birincil anahtar dizinleriyle birlikte iki tablo grubunda:
- `regional_statistics` (TÜİK MEDAS, 533.668 satır): yaklaşık 33 MB;
- `livestock_*` (üç tablo): yaklaşık 28 MB.

Tablolar tek tek kopyalanınca dizinler oluşmadığı için bu yer ölçümde görünmüyordu.

**Onarım (iş akışı değişmedi).**
- `official_tables.store_medas` artık önce `migrate_medas` çalıştırıyor. Bu, `tuik_sdmx.migrate_from_archive` ile aynı yöntemdir:
  - tablo kardeş `tuik.duckdb`'ye kopyalanır;
  - satır sayısı tutmazsa hiçbir şey düşürülmez;
  - tutarsa tablo hazineden düşürülür ve dosya yeniden yazılır.
- Yeni MEDAS yazımları doğrudan `tuik.duckdb`'ye gider.
- `server-sync.yml` bu dosyayı data dalına zaten yazıyor ve 90 MB sınırını onda da denetliyor.
- Okuyucular (`consistency.load`, `cross_verify`, `kayit.summarize`, `target_progress`, `cause_groups`) `official_tables.medas_view` kullanıyor: tablo bağlantının dosyasında yoksa kardeş dosya salt okunur bağlanır ve aynı adla geçici bir görünüm açılır. Görünüm dosyaya yazılmaz.

**Gerçek arşivle doğrulama** (data dalı, 10 Aralık 20:31 UTC kopyası):

| Ölçüm | Önce | Sonra |
|---|---|---|
| `research.duckdb` | 82,6 MB | 47,5 MB |
| `tuik.duckdb` | 35,1 MB | 63,7 MB |
| `consistency.load` | 533.668 satır, özet aynı | aynı |
| `cause_groups` | özet aynı | aynı |
| `kayit.summarize` | aynı | aynı |
| `target_progress` il sayıları | aynı | aynı |
| `cross_verify` | 703 karşılaştırma | aynı |
| `consistency run` | 305.119 eşleşme | aynı |
| source-intake birleştirme betiği (iş akışındaki betik, üretim arşivi gelen olarak) | 90 MB'ı aşıp duruyor | geçiyor, 48,5 MB |

**Bilinen sınır.** Bağımsız yedek (`backup.yml`) yalnız `research.duckdb`'yi paketliyor; MEDAS tablosu artık yedeğe girmiyor. Asıl kaynak depodaki `datasets/official/medas_il.csv.gz`'dir (SHA-256 manifestli) ve her an yeniden kurulabilir. Önceki 8 yedek tabloyu içeriyor. `tuik.duckdb`'nin yedeğe eklenmesi dondurma (14 Aralık 2026 13.50 TSİ) sonrasına bekleyen `backup.yml` değişikliğidir.

**Sıradaki büyüme.** `livestock_*` (~28 MB) hâlâ hazinede. `tuik.duckdb` 63,7 MB olduğu için oraya sığmaz. Kalıcı çözüm Parquet geçişidir (yukarıda).

## Yedek bütünlük profili ve gerçek geri yükleme sınaması (11 Aralık 2026)

`scripts/backup_verify.py` artık yalnız satır saymıyor. Manifestin `profiles` alanında her veritabanının her tablosu için şunlar tutulur:
- sütun adı ve veri tipi;
- birincil ve benzersiz anahtarlar ile her birindeki mükerrer sayısı;
- satır sayısı;
- içerik parmak izi: satır özetlerinin XOR'u (`bit_xor(hash(satır))`). Satır sırasından bağımsızdır.

Geri yüklenen kopya bunlarla birebir karşılaştırılır. Tip, anahtar ya da parmak izi farkı hatadır. Kaynakta mükerrer anahtar varsa manifest adımı durur; yedek "doğrulanmış" sayılmaz. Eski manifestlerde bu alan yok; onlarda yalnız sayım denetlenir.

**Gerçek arşivle sınama.** data dalı `e60dbeb` (11 Aralık 03.46 UTC, #288 sonrası ilk server-sync). İş akışının adımları bu ortamda aynen uygulandı; iş akışı değişmedi.

| Adım | Sonuç |
|---|---|
| Dosyalar | research 50,6 MB, tuik 63,5 MB, consistency 37,5 MB, gaps-registry |
| Manifest | 32 tablo, 1.155.516 satır, 32 anahtar, mükerrer 0 |
| Paket | tar.gz → AES-256 (gpg, geçici parola), 28,3 MB; gzip şifreli paketi okuyamıyor |
| Geri yükleme | sha256 tuttu, çözüldü, açıldı, `verify`: sorun yok |
| Ters sınama | geri yüklenen `regional_statistics` içinde tek hücre değiştirildi → "içerik parmak izi farklı" |
| Kaynak tüketimi | manifest 0,8 s, tepe bellek 205 MB; verify 0,8 s, 209 MB |

Veritabanı başına: research 25 tablo, 116.953 satır; tuik 3 tablo, 712.210 satır (`regional_statistics` 533.668); consistency 4 tablo, 326.353 satır.

**Sınır.** Bu sınama bu çalışma ortamında yapıldı; Release'e yükleme yapılmadı. Üretimdeki haftalık yedek hâlâ yalnız `research.duckdb` ve `gaps-registry.json` dosyalarını paketliyor. `tuik.duckdb` ve `consistency.duckdb` için gereken `backup.yml` satırları `docs/PILOT_SUREKLILIK_DOGRULAMA.md` içinde yazılı. Dondurma sonrasında (14 Aralık 2026 13.50 TSİ) uygulanacak. O zamana kadar üç dosyalı yedek **üretimde yok**.

## #288 üretim doğrulaması (11 Aralık 2026)

Taşımanın üretim sonucu deneme değerleriyle karşılaştırıldı. Öncesi: data dalı `766b27e`, 00.47 UTC, taşınmamış. Sonrası: `e60dbeb`, 03.46 UTC, ilk server-sync.

| Ölçüm | Deneme (#288) | Üretim | Kaynak |
|---|---|---|---|
| research.duckdb | 82,6 → 47,5 MB | 82,1 → 50,6 MB | data dalı `archive/` |
| tuik.duckdb | 35,1 → 63,7 MB | 35,1 → 63,5 MB | data dalı `archive/` |
| `regional_statistics` | 533.668 | 533.668 (tuik), research'te yok | sayım |
| `consistency.load` | 533.668 | 533.668; önce/sonra özeti aynı | okuyucu çıktısı |
| `cross_verify.collect` | — | 6.743; önce/sonra aynı (yalnız sıra farklı) | okuyucu çıktısı |
| `kayit.summarize` | aynı | aynı (yalnız liste sırası farklı) | okuyucu çıktısı |
| `cause_groups` serisi | aynı | 533.668; aynı | okuyucu çıktısı |
| `target_progress` il sayısı | aynı | 81; aynı | okuyucu çıktısı |
| `consistency run` eşleşme | 305.119 | 305.119 (kopya üzerinde; 22 s, tepe 1,36 GB) | `CONSISTENCY` satırı |
| Mükerrer anahtar | — | 0 (32 tablo) | `backup_verify` profili |

Okuyucu sırası farkının nedeni şu: tablo artık kardeş dosyadan geçici görünümle okunuyor. İçerik aynı. Research'teki 3 MB'lık fark (47,5'e karşı 50,6 MB), denemeden sonra gelen kayıtlardır.
