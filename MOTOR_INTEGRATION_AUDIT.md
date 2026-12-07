# Motorlar arası uyum denetimi (V10 tamamlanma şartı)

Tarih: 7 Aralık 2026 · Kapsam: `main` (`ccd3d69`), `data` dalı, GitHub iş akışı günlükleri, sunucu `check`/`status` çıktıları.
Yöntem: **salt okunur**. Kod, iş akışı ve sunucu değiştirilmedi. Bulgular kod incelemesi ve gerçek çalışma günlüklerinden çıkarıldı; ölçülemeyen değer "ölçülmedi" olarak yazıldı.

Öncelik ölçütü:
- **Kritik:** Bilgi kaybı ya da iki ayrı, birbirinden habersiz bilgi hazinesi oluşuyor.
- **Yüksek:** Üretilen doğrulanmış bilgi kullanılmıyor ya da yanlış kullanılıyor.
- **Orta:** Bağlantı eksik ama veri kaybolmuyor.
- **Düşük:** Düzen ve görünürlük.

---

## 1. Motor haritası

### 1a. Ana zincir (GitHub, `source-intake.yml`, 4 saatte bir)
| # | Motor | Aldığı veri | Ürettiği bilgi | Kaydettiği yer | Kullanan motorlar | Kullanılmayan çıktı | Hazineye katkı |
|---|---|---|---|---|---|---|---|
| 1 | source_intake | `global_sources.json` (168 kaynak), RSS/Atom, site envanteri | Tarihli haber adayları, kaynak durumu | `source-intake.json` (geçici) | content_intake, corroboration, research_scoring, seo_preview, research_memory, match, events, knowledge, review_queue, run_ledger | — | Dolaylı (research_memory üzerinden) |
| 2 | content_intake (+Trafilatura) | Haber adresleri (en çok 20) | 20 kelimelik önizleme, metin özeti, `extractor` | `content-report.json` (geçici) | research_scoring | `extractor` ölçüsü run_ledger'a girmiyor | Yok (kalıcı değil) |
| 3 | corroboration | source-intake | Başlık benzerliğiyle olası doğrulama | `corroboration-report.json` (geçici) | research_scoring, review_queue | — | Yok |
| 4 | research_scoring | content, corroboration, intake | Editör önceliği | `research-scoring.json` (geçici) | review_queue | — | Yok |
| 5 | seo_preview | source-intake | Başlık/açıklama önizlemesi | `seo-preview.json` (geçici) | **Hiçbiri** | Tamamı | Yok |
| 6 | research_memory | source-intake, arşiv | Sürümlü haber kaydı, görülme geçmişi | `intake_versions`, `intake_sightings` (**kalıcı**) | match (arşiv), review_queue | — | **2004 sürüm, 2223 görülme** |
| 7 | match (+AGROVOC) | source-intake, arşiv, site envanteri | Dünya–Türkiye eşleşmesi, ürünler, AGROVOC kimliği | `comparison-report.json` (geçici) | events, gaps, knowledge, review_queue, run_ledger | **`agrovoc` kimlikleri başka motora geçmiyor** | Dolaylı (knowledge) |
| 8 | events | comparison, intake, analiz kuyruğu | Diller arası aynı olay çiftleri | `events.json` (geçici), `analysis_queue` | gaps | — | Kuyrukta karar geçmişi |
| 9 | faostat | FAOSTAT API/toplu dosya | 99 verim gözlemi | `faostat-observations.json` (geçici) | gaps, indicators | — | indicators üzerinden |
| 10 | gaps | comparison, events, gözlemler, kalıcı eksik kaydı, `gap_status.json` | Eksikler (gelişme, gösterge, veri boşluğu) | `gaps-report.json` → data: `archive/gaps-registry.json` (**kalıcı**) | science, recommend, knowledge, draft, image_check, review_queue, turkey_search (sunucu), weekly_gaps, run_ledger | — | Eksik kaydı |
| 11 | indicators | elle girilen + FAOSTAT gözlemleri | Sürümlü gösterge kaydı | `indicator_observations` (**kalıcı**, 103) | **Hiçbiri** (gaps dosyalardan okur) | Tablonun tamamı | 103 gözlem; okunmuyor |
| 12 | science (OpenAlex, Crossref) | gaps, analiz kuyruğu, model | Hakemli yayınlar (DOI doğrulamalı) | `gaps-report.json` içinde `scientific_evidence`, `analysis_queue` sonucu | gaps (aynı çalışma), knowledge (yalnızca adres), draft | **Yayın başlığı/dergi/yıl knowledge'a `research` kaydı olarak girmiyor** | Kuyrukta 15 tamamlanmış analiz |
| 13 | recommend | gaps, `scenario_assumptions.json`, `pilot_targets.json` | Öneri kartı, senaryo | `recommendations.json` (geçici) | draft, knowledge, review_queue, weekly_gaps | — | knowledge (`recommendation_outcome`) |
| 14 | editor_feedback | Taslak issue yorumları | onay / ret / düzeltme | `editor-feedback.json` (geçici) | **Yalnızca** knowledge | Düzeltme taslağı yeniden üretmiyor (bkz. Y1) | knowledge (`editor_correction`) |
| 15 | knowledge | intake, comparison, gaps, recommendations, editor-feedback, reviewed-evidence, `knowledge_entries.json` | 10 türde sürümlü bilgi | `knowledge_entries` (**kalıcı**, 2464) | **Yalnızca** draft (`prior_knowledge`) | recommend, science, turkey_search ve decision okumuyor | Ana bilgi hazinesi |
| 16 | draft (+bağımsız denetim) | gaps, recommendations, reviewed-evidence, knowledge, kuyruk | Taslak, denetim sonucu | `drafts/*.json` (geçici), `analysis_queue` (sonuç **kalıcı**) | image_check, draft_issues | — | Kuyrukta taslak metni |
| 17 | image_check (Openverse) | drafts | Lisanslı görsel adayları | drafts içine, `image-candidates.json` | draft_issues | — | Yok |
| 18 | analysis_queue | events, science, draft | Bekleyen/tamamlanan analizler | `analysis_queue` (**kalıcı**, 24), `archive/analysis-queue.json` | health_check, run_ledger | — | 15 bilimsel analiz tamamlandı, 9 taslak bekliyor |
| 19 | run_ledger | 7 rapor dosyası | Çalışma özeti, devre kesici | `run_ledger` (**kalıcı**) | pilot_report (14 Aralık), health (dolaylı) | Motor başına katkı ölçüsü yok | Çalışma geçmişi |
| 20 | review_queue / weekly_gaps / draft_issues | Arşiv, raporlar | Günlük, haftalık ve taslak issue'ları | GitHub issue'ları, `review_queue_listings` (**kalıcı**) | Editör | — | Editör arayüzü |
| 21 | model_router | Model istekleri | Kullanım ve kota sayacı | `model_usage` (**kalıcı**) | model_router, spend_audit | — | İşletim |

### 1b. Ayrı zamanlı motorlar (GitHub)
| Motor | Sıklık | Üretir | Kaydettiği yer | Kullanan | Durum |
|---|---|---|---|---|---|
| pdf_tables (Docling) | 3 günde bir | doğrulandı / uyuşmuyor / aday değerleri | `pdf-tables.json` (yalnızca iş akışı çıktısı), denetim issue'su | Editör | **Arşive ve gösterge kaydına yazılmıyor** (bkz. Y2) |
| agrovoc_build | Ayda bir | Kavram dosyası farkı | Uyarı | Geliştirici | Uygun |
| backup | Haftalık | Şifreli arşiv yedeği + geri yükleme testi | GitHub Releases | — | Çalışıyor (7 Aralık: 5 tablo geri yüklendi); yeni tablolar denetlenmiyor (bkz. O3) |
| health_check / spend_audit | Saatlik/günlük | Sağlık ve harcama issue'su | Issue | Editör | Sunucuyu görmüyor (bkz. Y4) |
| provider_check / provider_eval | Günlük | Sağlayıcı ve görev testi | İş akışı çıktısı | Geliştirici | Uygun |
| source_discovery | Zamanlı | Aday kaynak doğrulaması | Rapor | Editör (PR ile) | Uygun |
| pilot_report | 14 Aralık | Kapı ölçümü | Rapor | Editör | Bekliyor |

### 1c. Sunucu (Hetzner, systemd, 4 saatte bir)
| Motor | Üretir | Kaydettiği yer | Kullanan | Durum |
|---|---|---|---|---|
| cycle.sh (ana zincirin modelsiz kopyası) | Aynı çıktılar | `/var/lib/agroengine/research.duckdb`, `runs/` (son 12 çalışma) | Hiçbir GitHub motoru | **Ayrı hazine** (bkz. K1) |
| SearXNG (Docker, 127.0.0.1) | Meta arama | — | turkey_search | Kuruldu; deneme araması 28 sonuç; 95 MB bellek |
| turkey_search | Olası Türkiye karşılıkları (ilk çalışma, 7 Aralık 19:42: 12 eksik arandı, 12'sinde aday, toplam 60 aday) | `runs/*/turkey-search.json` | Yalnızca `status` özeti | **GitHub'a ulaşmıyor; 12 çalışma sonra siliniyor** (bkz. K2). Sorgular genel (bkz. O7) |
| Scrapy | — | — | — | Kurulu (2.20.0), henüz görev yok |

### 1d. Ana zincire bağlı olmayan eski modüller (V6–V8)
`continuous`, `workflow`, `store`, `master_orchestrator` (SQLite), `engine_evolution`, `engine_readiness`, `*_pilot`. Bunlar kendi tablolarını tutuyor. `live-pilot.yml` dışında ana zincirle veri alışverişleri yok. Silinmemeli; ama "motor kaydı" ve "orkestratör" işlevleri bugün bu adalarda kalıyor (bkz. O5).

---

## 2. İstenen konular

| Konu | Bulgu | Öncelik |
|---|---|---|
| Sunucudaki Türkiye karşılığı aramalarının GitHub hazinesine ulaşması | Ulaşmıyor. Sonuç yalnızca sunucudaki çalışma klasöründe duruyor ve 12 çalışma (≈2 gün) sonra siliniyor. Sunucunun GitHub'a yazma yetkisi bilinçli olarak yok. | **Kritik (K2)** |
| Docling'in doğruladığı değerlerin gösterge arşivine işlenmesi | İşlenmiyor. `doğrulandı` sonucu yalnızca iş akışı çıktısında ve issue'da. `indicator_observations.json`'da "PDF ile doğrulandı" alanı yok; aday değerler editör PR'ı bekliyor (bu doğru). | **Yüksek (Y2)** |
| AGROVOC'un diğer motorlarca kullanılması | Yalnızca match kullanıyor. Kimlikler `comparison-report.json`'da kalıyor; gaps, knowledge, science sorguları, indicators ve turkey_search kullanmıyor. | **Orta (O1)** |
| Önceki araştırmaların yeniden kullanılması | Kısmen. knowledge yalnızca taslak brifine giriyor. Analiz kuyruğu tamamlanan sonuçları yeniden kullanıyor ama bu bir önbellek, bilgi kaydı değil. recommend, science ve turkey_search geçmişe bakmıyor. | **Yüksek (Y3)** |
| Bilimsel araştırmaların ekonomik analizle ilişkilendirilmesi | Bağlantı yok. Ekonomik senaryo yalnızca `scenario_assumptions.json`'dan geliyor. knowledge'da `production_cost` kaydı yok (5 kayıt, hepsi `research`). Yayınların maliyet/verim bulguları çıkarılmıyor. | **Orta (O2)**. Veri yokluğu, kod sorunu değil. |
| Sunucu ve GitHub bilgi bütünlüğü | Bozuk. Sunucu arşivi yalnızca ilk kurulumda `data` dalından kopyalandı, sonra ayrı büyüyor. İki taraf aynı 168 kaynağı ayrı ayrı okuyor; sunucunun sonuçları birleşmiyor. | **Kritik (K1)** |
| Editör düzeltmelerinin diğer motorlara aktarılması | Yalnızca knowledge'a yazılıyor. "düzelt" yorumu taslağı yeniden ürettirmiyor. #100'den beri tamamlanan taslak saklanıp yeniden kullanıldığı için düzeltme hiç uygulanmıyor. "ret" de recommend ve gaps'e geri bildirim olmuyor. | **Yüksek (Y1)** |
| Bilgi hazinesinin yedeklenmesi ve geri yüklenmesi | GitHub hazinesi: `data` dalı + haftalık şifreli Releases yedeği; 7 Aralık'ta geri yükleme denendi ve başarılı. Ancak denetim listesinde `indicator_observations`, `analysis_queue`, `review_queue_listings` yok. Sunucu arşivinin yedeği yok (Restic proje sonuna ertelendi). | **Orta (O3)**; sunucu kısmı K1'e bağlı |

---

## 3. Kopukluklar (öncelik sırasıyla)

### Kritik
- **K1. İki ayrı bilgi hazinesi (sunucu ↔ GitHub).**
  - **Kanıt:** Sunucu `research.duckdb`'si (12,6 MB, 7 Aralık 18:56) ile `data` dalı ayrı ayrı büyüyor. Sunucunun beş kalp atışı ve çalışma geçmişi GitHub `run_ledger`'ında yok.
  - **Etki:** Aynı kaynaklar iki kez okunuyor ve iki ayrı kayıt oluşuyor. Sunucuya özgü bilgi (Türkiye araması, gelecekte Scrapy) hazineye girmiyor.
  - **Öneri:** Tek yazar kuralı. `data` dalı tek hazine olarak kalır; sunucu kendi sonuçlarını bir "sunucu çıktısı" paketi olarak dışa verir; GitHub kalıcılaştırma işi bu paketi `INSERT OR IGNORE`/`REPLACE` kurallarıyla birleştirir. Sunucuya GitHub yazma yetkisi verilmez: GitHub iş akışı paketi SSH ile çeker (mevcut `server-bootstrap` anahtarıyla, salt okuma komutu).
- **K2. Türkiye karşılığı adayları kayboluyor.**
  - **Kanıt:** `runs/` klasörü son 12 çalışmayı tutuyor. `turkey-search.json` başka hiçbir yere yazılmıyor.
  - **Öneri:** K1'deki paketle `data` dalına taşınır. Adaylar eksik kaydına kanıt olarak değil, ayrı bir "olası karşılık" alanı olarak eklenir; editör kararı `gap_status.json` ile işlenir.

### Yüksek
- **Y1. Editör düzeltmesi taslağa geri dönmüyor** (#100 ile belirginleşti).
  - **Kanıt:** Taslak girdi anahtarı brif ve alıntılardan oluşuyor; editör düzeltmesi anahtara girmiyor. Tamamlanan taslak saklanıp yeniden kullanılıyor.
  - **Öneri:** "düzelt" kararı ilgili `draft` görevini yeni girdi anahtarıyla (düzeltme metni dahil) bekleyen duruma alır. Düzeltme metni brife `editor_correction` olarak girer. "ret" görevi kapatır ve recommend'e işaret bırakır.
- **Y2. Docling doğrulaması gösterge kaydına işlenmiyor.**
  - **Öneri:** `pdf-tables.json` kalıcılaştırılır. Doğrulanan gözleme `verified_by: pdf_tables` ve tarih eklenir (gözlemin değeri değişmez). Uyuşmayan değer gösterge eksiklerinde kanıtı zayıflatır.
- **Y3. Bilgi hazinesi yalnızca taslakta okunuyor.**
  - **Öneri:** `knowledge.context` science'a (aynı gelişme için önceki yayınlar), recommend'e (önceki öneri sonuçları, editör retleri) ve turkey_search'e (önceki adaylar) verilir. Bilimsel yayınlar `research` türünde kalıcı kayıt olur: başlık, DOI, dergi, yıl, ilgili eksik.
- **Y4. Sistem sağlığı denetimi sunucuyu görmüyor.**
  - **Kanıt:** `health_check.py` yalnızca GitHub çalışmalarını ve `data` dalını denetliyor. Sunucu kalp atışı ancak elle `status` adımıyla görülüyor.
  - **Öneri:** K1 paketiyle birlikte sunucu kalp atışı da gelir; health_check 9 saati aşan sunucu sessizliğini ya da `degraded` durumunu bildirir.

### Orta
- **O1. AGROVOC kimlikleri yalnızca match'te.** Ortak kanıt sözleşmesinde zorunlu alan olur (gaps → knowledge → indicators → science sorgusu).
- **O2. Bilim ile ekonomi arasında bağ yok.** Bilimsel yayınlardan maliyet ve verim bulgusu ancak editör onaylı `production_cost`/`research` kaydıyla girer. Ekonomik senaryo bu kayıtları kaynak olarak gösterebilmeli. Önce veri: maliyet kaynakları (TEPGE maliyet raporları) Docling kaynaklarına eklenebilir.
- **O3. Yedek denetimi yeni tabloları kapsamıyor.** `scripts/backup_verify.py` `TABLES` listesine `indicator_observations`, `analysis_queue` ve `review_queue_listings` eklenir.
- **O4. Gösterge arşivi okunmuyor.** gaps, gözlemleri dosyalardan okuyor; `indicator_observations` tablosu yalnızca birikiyor. Tablo, dönemler arası değişim (ör. TEPGE'nin geriye dönük düzeltmesi) için kaynak olmalı.
- **O5. Motor kaydı ve orkestratör adalarda.** `engine_evolution`, `engine_readiness` ve `master_orchestrator` ana zincirden kopuk. Talimata göre motor kaydı `run_ledger` üzerinden kurulur. Eski modüller silinmez; işlevleri belgelenip ya ana zincire bağlanır ya da "pilot arşivi" olarak işaretlenir.
- **O7. Türkiye karşılığı sorguları gelişmeye özgü değil.** İlk gerçek çalışmada sorgular "mısır tarım Türkiye" ve "soya tarım Türkiye" gibi ürün + konu ifadeleriydi. Sonuçlar (Bakanlık, ticaret borsası, tohum firmaları) gelişmenin kendisiyle ilgili değil. Gelişmeye özgü terim (ör. "TELA mısırı", "robotik hasat") Türkçe karşılığıyla sorguya girmeli. Kaynak AGROVOC Türkçe adları ve gelişme başlığındaki teknik terimlerdir; model gerekirse kuyruk üzerinden.
- **O6. Motor başına katkı ölçülmüyor.** `run_ledger` toplu sayıları tutuyor; "bu çalışmada hangi motor hazineye kaç yeni kayıt ekledi" yok.

### Düşük
- **D1. `seo-preview.json` hiçbir motorca kullanılmıyor.** Ya draft_issues SEO önerisine bağlanır ya da adım kaldırılır (karar editörde).
- **D2. Trafilatura'nın `by_extractor` ölçüsü `run_ledger`'a girmiyor.** Kazanç yalnızca günlükten okunabiliyor.
- **D3. Mükerrer kaynak okuma:** GitHub ve sunucu aynı kaynakları 4 saatte bir ayrı ayrı okuyor (geçiş dönemi kararı). K1 çözülünce sunucu tek okuyucu olabilir; bu bir V10-C kararıdır.

---

## 4. Bilgi hazinesi: bugünkü ölçüler (`data` dalı, 7 Aralık 15:39 UTC)
| Tablo | Kayıt | Üreten motor | Okuyan motor |
|---|---|---|---|
| intake_versions | 2004 | research_memory | match, review_queue |
| intake_sightings | 2223 | research_memory | match |
| knowledge_entries | 2464 | knowledge | draft |
| indicator_observations | 103 | indicators | — |
| analysis_queue | 24 (15 tamamlandı, 9 bekliyor) | events, science, draft | aynı motorlar, health_check |
| run_ledger | ölçülmedi (bu denetimde sayılmadı) | run_ledger | pilot_report |
| model_usage | ölçülmedi | model_router | spend_audit |
| gaps-registry.json | 61 eksik + 19 `superseded` (7 Aralık PR çalışması) | gaps | gaps, weekly_gaps |

Sunucu arşivi: 12,6 MB; içeriği GitHub'dan görülemiyor (K1).

## 5. Kurulmamış teknolojiler (eşikler: `docs/ARCHITECTURE_V10.md`)
Crawl4AI, PaddleOCR, Semantic Scholar, NetworkX, PostgreSQL, pgvector, SciPy, OR-Tools, Redis, LangGraph, MinIO, ECharts, Prometheus, Grafana ve Restic kurulu değildir; kurulu sayılmaz.
- **Ayrı bir Event Bus kurulmayacak.** DuckDB tabloları ve `analysis_queue` olay ve görev aktarımını karşılıyor. K1'deki sunucu paketi de mevcut kalıcılaştırma işiyle birleşir.
- **NetworkX** ilk aday. Bilgi ilişkileri (eksik–yayın–öneri–editör kararı) için Y3'ten sonra değerlendirilir. Sunucu kapasitesi yeterli: 4 GB RAM'in 3,1 GB'ı boş, SearXNG 95 MB.

## 6. V10 tamamlanma ölçütleri (önerilen ölçüm)
| Ölçüt | Ölçüm | Bugün |
|---|---|---|
| Kaynak izlenebilirliği | Kalıcı kayıtlarda kaynak adresi olan oran | ölçülmedi (knowledge kaynaksız kaydı reddediyor; diğer tablolar ölçülecek) |
| Sessiz veri kaybı | Üretilip kalıcılaştırılmayan çıktı türü sayısı | 3: turkey-search, pdf-tables, Docling doğrulamaları |
| Başarısız görev kaydı | Model görevlerinde %100 (analysis_queue) | Model dışı görevler (ağ, Docling) yalnızca günlükte |
| Mükerrer işlem | Aynı kaynak/gelişme için tekrarlanan analiz | Taslakta giderildi (#100). Kaynak okuma çift (D3). |
| Yapay zekâ olmadan çalışma | Model yokken tamamlanan adımlar | Doğrulandı (7 Aralık: kota dolu, zincir tamamlandı) |
| Sunucu yeniden başlayınca görev koruma | Kuyruk ve arşiv kalıcı | GitHub tarafında evet. Sunucuda `research.duckdb` diskte, ama K1. |
| Motor başına katkı | Çalışma başına yeni kalıcı kayıt (motor bazında) | Ölçülmüyor (O6) |

## 7. Sıradaki adımlar (14 Aralık pilot değerlendirmesinden sonra; her biri ayrı PR ve gerçek veri testiyle)
1. **K1 + K2 + Y4:** Sunucu çıktı paketi → `data` dalına birleştirme (tek yazar kuralı). Sunucu kalp atışı sağlık denetimine girer.
2. **Y1:** Editör düzeltmesi ve retinin kuyruğa ve öneriye dönmesi.
3. **Ortak kanıt sözleşmesi:** Kaynak, tarih, ülke, dil, birim, AGROVOC kimliği, doğrulama durumu (`varsayım` / `aday` / `doğrulandı` / `editör onaylı`), değişiklik geçmişi. Mevcut tablolar korunur; sözleşme şema testleriyle zorunlu tutulur.
4. **Y2 + O4:** Docling doğrulamasının gösterge kaydına işlenmesi.
5. **Y3 + O1:** Bilgi hazinesinin science, recommend ve turkey_search'e verilmesi; yayınların `research` kaydı; AGROVOC kimliklerinin taşınması.
6. **O6 + O5:** `run_ledger` üzerinden motor kaydı ve motor başına katkı ölçümü.
7. **O3, D1, D2:** Küçük düzeltmeler.

Bu denetimde kod değişikliği yapılmadı. Pilot (A → B kapısı ölçümü) etkilenmedi.
