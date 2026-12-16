# AgroEngine V10 mimarisi

V10, V9'un üzerine kurulur; V9'daki hiçbir modül atılmaz. Bu belge hedef çatıyı, bugünkü karşılığını ve her teknolojinin hangi motora hangi aşamada gireceğini tanımlar.

İlke: **önce çalışan sistem, sonra güçlü sistem, ardından ölçeklenebilir sistem.** Yeni teknoloji, önceki aşama gerçek verilerle doğrulanmadan eklenmez. Gerçek API bağlantıları, saha testleri ve 7/24 çalışma doğrulanmadan proje bitmiş sayılmaz.

## Akış

```
AgroEngine Orchestrator (merkezi görev ve araştırma yönetimi)
├── Kaynak keşif motoru
├── Bilimsel araştırma motoru
└── Veri toplama motoru
        ↓
Ortak veri ve kanıt havuzu (DuckDB · PostgreSQL · belge arşivi)
        ↓
├── Karşılaştırma motoru
├── Ekonomik analiz motoru
└── Çözüm üretme motoru
        ↓
Claude · Gemini · açık kaynak modeller (bağımsız araştırma ve analiz)
        ↓
Bağımsız doğrulama motoru (bilimsel kanıt, matematik, kaynak, lisans)
        ↓
Editör onayı → Çukurova Defteri
```

## Motorlar: bugünkü karşılık ve teknoloji yerleşimi

Aşama: **A** = çalışan sistem (bugün), **B** = güçlü sistem, **C** = ölçeklenebilir sistem (sunucu gerekir).

| Motor | Bugün (V9) | Teknoloji | Aşama |
|---|---|---|---|
| Orchestrator | GitHub Actions, `app/master_orchestrator.py` (editoryal çizelge), `app/arastirma_yurutucu.py` (13 adım), `app/agroengine_orchestrator.py` (beş motorun dağıtım, devir, bellek ve çelişki katmanı; `docs/AGROENGINE_ORCHESTRATOR.md`) | LangGraph (çok motorlu görev yönetimi) | C |
| Kaynak keşif | `app/source_intake.py`, `config/global_sources.json`, `app/fairs.py`; `app/content_intake.py` makale metninde etiket yapısı farklı sayfalar için Trafilatura yedeği (B, 7 Aralık) | Trafilatura (haber metni) — B (bağlandı; kazanç `content-report.json` → `by_extractor` ile ölçülür); SearXNG (çok dilli arama), Crawl4AI (sayfa içeriği), Scrapy (sistematik toplama) — C | B / C |
| Bilimsel araştırma | `config/knowledge_entries.json` (elle, kaynaklı); `app/comparison/science.py`: OpenAlex keşfi, Crossref DOI ve geri çekme denetimi, model ilgi denetimi (çalışıyor) | Semantic Scholar (makale ilişkileri) — ücretsiz API | B |
| Veri toplama | `app/comparison/faostat.py`, Eurostat/TEPGE gözlemleri; `app/pdf_tables.py` (Docling, 3 günde bir; elle girilen değerleri doğrular, yeni değerleri editöre sunar) | Docling (PDF ve tablo) — B (bağlandı); PaddleOCR (taranmış belge) | B |
| Ortak veri ve kanıt havuzu | DuckDB arşivi (`data` dalı), `knowledge_entries`, `model_usage`, `reviewed-evidence/` | DuckDB — A (var); NetworkX (bilgi ilişkileri) — B; PostgreSQL + pgvector (anlamsal hafıza) — C | A / B / C |
| Karşılaştırma | `app/comparison/match.py`, `gaps.py`, birim/dönem/köken denetimi; ürün adları AGROVOC kavramlarıyla (B, 7 Aralık) | DuckDB; AGROVOC (FAO, CC BY 4.0) — B | A / B |
| Ekonomik analiz | `app/comparison/decision.py` (senaryo, geri ödeme) — veri bekliyor | SciPy (bilimsel hesaplama), Google OR-Tools (optimizasyon, üretim planı) | B |
| Çözüm üretme | `app/comparison/recommend.py` (öneri kartı, altı soru, koşula özel hedef) | — | A |
| Yapay zekâ modelleri | `app/model_draft.py`: Claude, Gemini, Groq, OpenRouter, Ollama; `app/model_router.py`: sıra, otomatik geçiş, günlük kota | LiteLLM işlevi kendi yönlendiricimizde — A; Ollama yerel (self-hosted runner) — C | A / C |
| Bağımsız doğrulama | `check_draft` (bölüm, atıf, kaynaksız sayı), tutarlılık ve köken denetimi | İkinci modelle bağımsız puanlama; Openverse (lisanslı görsel) | B |
| Editör onayı | `reviewed-evidence/` onayı, taslak issue'ları, `publish_enabled: false` | — | A |
| Gözlem ve işletim | `scripts/health_check.py` (sistem sağlığı issue'su), main koruması | Prometheus + Grafana (performans paneli), Apache ECharts (etkileşimli grafik) | C (ECharts: B) |
| Yedekleme | `data` dalı (Git geçmişi) | Restic (şifreli yedek) | B |

## Hibrit çalışma (yapay zekâ olmadan da çalışan sistem)
Ayrıntı: `docs/ANALYSIS_QUEUE.md`.

| İlke | Nasıl sağlanır |
|---|---|
| Yapay zekâ çalışmadığında sistem durmaz | Kaynak okuma, içerik, eşleştirme, FAOSTAT, eksik tespiti, öneri ve arşiv adımları modelsizdir; model adımları hata verince güvenli yola düşer |
| Kota dolunca araştırma ve veri toplama sürer | Aynı; sunucu döngüsü anahtarsız çalışır |
| Tamamlanamayan analizler kuyruğa alınır | `app/analysis_queue.py`, `analysis_queue` tablosu (data dalı) |
| Yapay zekâ dönünce bekleyenler tamamlanır | Her çalışmada önce bekleyen görevler denenir (en eskisi önce); tamamlanan sonuç saklanır ve yeniden kullanılır |
| Modeller uzmanlığa göre görevlendirilir | Yazar ve bağımsız denetçi ayrı sağlayıcı; görev testine göre model sırası (`docs/ZERO_SPEND.md`) |
| Bilgi hazinesi sağlayıcıya bağlı değildir | Arşiv DuckDB + `data` dalı; model çıktısı yalnızca kaynaklı ve denetimli olarak eklenir |

## Aşama kapıları

- **Not (7 Aralık 2026):** B aşaması, A → B kapısı ölçülmeden editör kararıyla erken başlatıldı. Kapı ölçümü (14 Aralık pilot raporu) yine yapılır; B bileşenleri kapı sonucuna göre gözden geçirilir.
- **A → B:** main üzerinde bir hafta boyunca 4 saatte bir kesintisiz çalışma (sistem sağlığı issue'su açılmadan), en az bir sağlayıcı düşerken otomatik geçişin gerçek kayıtta görülmesi, taslak issue'larının editörce okunması.
- **B → C:** ücretsiz API'lerle bilimsel keşif ve PDF tablo çıkarımının gerçek veride doğrulanması, ekonomik motorun kaynaklı maliyetle çalışması, şifreli yedekten geri yükleme denemesi.
- **C:** sürekli açık sunucu (SearXNG, Crawl4AI, PostgreSQL/pgvector, Prometheus/Grafana, LangGraph, yerel Ollama). Bu aşama barındırma kararı ve maliyet onayı ister.

## Sunucu altyapısı (C aşaması)
Mevcut GitHub ve Cloudflare düzeni korunur; sürekli çalışan motorlar sunucuya taşınır.

| Bileşen | Kullanım | Bugün |
|---|---|---|
| Sunucu | Sürekli çalışan araştırma motorları | Var: 4 saatlik döngü (systemd), SearXNG (Docker, yalnızca 127.0.0.1), Scrapy |
| Cloudflare | Web sitesi ve güvenli erişim | Var; AgroEngine siteye yazmaz |
| GitHub | Kod, test ve sürüm yönetimi | Var |
| Docker Compose | Motorların izole çalışması | Var: `deploy/searxng/compose.yaml` |
| PostgreSQL | Kalıcı araştırma veritabanı | Yok (DuckDB + `data` dalı) |
| Redis | Görev kuyruğu ve önbellek | Yok |
| DuckDB | Analitik veri arşivi | Var |
| MinIO | PDF, görsel ve belge arşivi | Yok (`reviewed-evidence/`, bağlantılar) |
| pgvector | Araştırma hafızası (anlamsal arama) | Yok |

Geçiş kuralları: sunucu kurulumu sırasında GitHub Actions düzeni çalışmaya devam eder; iki düzen bir süre paralel çalışır ve sonuçlar karşılaştırılır. Sunucu anahtarları yalnızca sunucuda ve GitHub Secrets'ta tutulur. Yedekler Restic ile şifrelenir ve geri yükleme denenmeden geçiş tamamlanmış sayılmaz. Sunucu kiralama bir maliyet kararıdır; editör onayı gerekir.

## Teknoloji ekleme eşikleri (ölçülmüş darboğaz)
Ölçüler `run_ledger` tablosundan (her çalışmanın tek satırlık özeti) okunur.

| Bileşen | Eklenme koşulu |
|---|---|
| Playwright / Crawl4AI / Firecrawl | RSS/HTTP ile alınamayan kritik kaynak oranı iki hafta boyunca %25'i aşarsa |
| Vektör araması (sqlite-vec ya da pgvector) | Varlık + tarih penceresiyle çok dilli mükerrer yakalama yetersiz kalırsa (aynı gelişmenin ayrı kayıt olarak kaldığı örnekler editör geri bildirimiyle görülürse) |
| Temporal / LangGraph | Günlük akış GitHub Actions süre ya da zamanlama sınırlarını düzenli olarak aşarsa |
| PostgreSQL | Birden çok yazar (site, editör aracı) aynı hafızaya eşzamanlı yazmak zorunda kalırsa |
| Prometheus / Grafana | `run_ledger` ve sağlık issue'ları izlemeye yetmezse |

## Değişmeyen kurallar
Otomatik yayın kapalı; kaynaksız sayı yok; her öneri altı soruya cevap verir; `main` ve `data` korunur; her yapay zekâ ayrı görev dalında çalışır.
