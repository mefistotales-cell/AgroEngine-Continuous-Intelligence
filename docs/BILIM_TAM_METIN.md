# Bilimsel tam metin kanıt katmanı

Docling burada yalnız bir PDF okuyucu değildir: AgroEngine'in **bilimsel kanıt çıkarma katmanıdır**. Hakemli yayının künyesi
ve lisansı doğrulandıktan sonra tam metin okunur; yöntem, deney koşulları, sonuçlar ve sınırlılıklar kaynağının sayfası ve
tablosuyla birlikte ortak bilgi hazinesine sürümlü yazılır. Yeni veritabanı, ayrı motor ya da paralel hazine yoktur.

Modül: `app/comparison/science_fulltext.py` · Yapılandırma: `config/bilim_tam_metin.json` (şema:
`config/schemas/bilim_tam_metin.schema.json`) · Testler: `tests/test_science_fulltext.py`

## Çalışma sırası

| Adım | Ne yapılır | Nerede |
|---|---|---|
| 1. OpenAlex ve Crossref | DOI, yazar, geri çekme ve lisans doğrulaması | `science.py` (`complete_citations`, `fulltext_access`) |
| 2. PDF erişimi | Yalnız CC lisanslı (`fulltext.processable`) ve geri çekilmemiş yayın; izinli alan adı, HTTPS, robots.txt, boyut sınırı, `%PDF` imzası, SHA-256 | `download` (`robots_gate`, `source_files.fetch`) |
| 3. Docling | Metin, başlık, tablo, sayfa yapısı (OCR kapalı) | `convert`, `blocks_from_docling` (`pdf_tables.converter`) |
| 4. Bilimsel ayrıştırma | Bölümler; tasarım, örneklem, kontrol grubu, deney koşulları, istatistik yöntemi; sayısal sonuç cümleleri; sınırlılıklar | `analyse` (kural tabanlı) |
| 5. Kanıt doğrulama | Sonuç cümlesindeki sayılar belgenin tablolarında aranır: tablo, sayfa, satır, sütun | `table_matches` |
| 6. Ortak bilgi hazinesi | `science-fulltext.json` → `knowledge` aynı anahtarın yeni sürümü | `run`, `knowledge.merge_science` |
| 7. Araştırma motorları | İncelenmiş kanıtı konu etiketiyle okuma noktası | `bulgular(archive, subject, min_level)` |

## Bilimsel düzey (B0–B6)

Düzey yalnız inceleme gerçekten yapıldığında yükselir, hiçbir zaman düşmez:

- **B2** — özet bölümü tam metinde bulundu ve okundu.
- **B3** — yöntem bölümü bulundu; deney tasarımı ile örneklem ya da kontrol grubu kaynak alıntısıyla çıkarıldı.
- **B4** — otomatik verilmez. B3 kaydında en az bir sayısal sonuç tabloyla eşleşti ve istatistik yöntemi bulunduysa
  `b4_candidate: true` yazılır; B4'ü editör onaylar.
- **B5, B6** — bu katmanda üretilmez (bağımsız araştırmalarla karşılaştırma ve Türkiye saha kanıtı gerekir).

Yalnız başlığı ya da DOI'si bulunan yayın tam metni incelenmiş sayılmaz. Tam metnin bulunması tek başına B3 değildir.

## Kayıt (`evidence` alanı)

`status` (`incelendi` | `erişilemedi`), `reason`, `pdf_url`, `pdf_sha256`, `bytes`, `pages`, `license`, `reuse`, `checked`,
`method` (Docling sürümü + "kural tabanlı ayrıştırma (yapay zekâ yok)"), `sections_found`, `abstract`,
`methods` {`section_found`, `design`, `sample`, `control`, `conditions`, `statistics`}, `results` [{`text`, `page`, `section`,
`numbers`, `table_match`, `match`}], `limitations`, `tables`, `level`, `level_reason`, `b4_candidate`.

Her öğe özgün dilde, değiştirilmemiş kısa alıntıdır (en çok 300 karakter) ve sayfa numarası taşır. Çeviri, özet ya da yapay
zekâ yorumu bu alana yazılmaz; ileride eklenecek Türkçe açıklama ayrı alanda tutulur. Tablo içeriği hazineye yazılmaz;
yalnız eşleşen değerin tablo, sayfa, satır ve sütun yeri yazılır.

## Lisans, erişim ve depolama

- Yalnız OpenAlex'in CC lisansı bildirdiği açık erişimli yayınlar işlenir. ND lisanslılar analiz edilir; kısa alıntı özgün
  hâliyle kalır, çeviri ve türev yayımlanmaz. Lisanssız ya da yayıncıya özgü açık metinler işlenmez.
- Ham PDF yalnız yerel önbellekte (`--cache`, ör. `data/tam_metin_pdf/`, gitignore'da) kalır; depoya ve `data` dalına girmez.
- Erişim engeli aşılmaz: robots.txt izin vermiyorsa, yayıncı reddediyorsa (ör. HTTP 403) ya da PDF yerine engel/giriş sayfası
  dönüyorsa kayıt `erişilemedi` ve nedeniyle sürümlenir; 30 gün sonra bir kez daha denenir.
- PDF ayrıştırılamazsa kayıt sürümlenmez; sonraki çalışmada yeniden denenir.
- İzinli alan adı listesi bilerek dardır; yeni yayıncı eklemek bir yapılandırma değişikliğidir (PR ile, robots ve koşulları
  denetlenerek).

## Çalıştırma

```
pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements-pdf.txt
python -m app.comparison.science_fulltext pilot-output --archive pilot-output/research.duckdb --cache data/tam_metin_pdf --limit 5
python -m app.knowledge pilot-output   # science-fulltext.json varsa aynı anahtarın yeni sürümü olarak saklar
```

Docling ağır olduğu için (torch, model dosyaları) pilot iş akışına (`source-intake`) eklenmedi. İş akışı bağlantısı
14 Aralık 2026 13.50 TSİ dondurmasından sonra ayrı bir adım olarak yapılacak; `data` dalına yazan tek yazar kuralı korunur.

## İlk gerçek deneme (10 Aralık 2026, arşiv kopyası)

| | Sayı |
|---|---|
| CC lisanslı, işlenebilir yayın | 72 |
| İzinli 6 yayıncıda PDF'i olan | 40 (29'u izinli alan adı dışında, 3'ünde PDF adresi yok) |
| İncelendi | 8 (Frontiers 6, PLOS 2) |
| Erişim engeli (aşılmadı, sürümlendi) | 32: MDPI 13, Wiley 10, OUP 5 (HTTP 403); Cambridge 4 (robots.txt) — sayılar alan adı bazında |
| B3 / B2 / yükselmedi | 2 / 2 / 4 |
| B4 adayı | 0 |
| Tabloyla eşleşen sonuç cümlesi | 10 |
| Süre, bellek | 8 PDF 296 sn, RSS 2,9 GB (4 CPU) |
| İkinci çalışma | 0 belge, 0 sürüm |

Sonuç: izinli yayıncıların çoğu otomatik PDF indirmeyi reddediyor; engel aşılmadı. Açık erişim tam metinlerin
metin madenciliği için sunulduğu resmî kanal (ör. Europe PMC açık erişim alt kümesi, JATS XML) ayrı bir karar olarak
değerlendirilmelidir; bu sürümde eklenmedi.
