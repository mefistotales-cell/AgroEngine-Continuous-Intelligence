# Motor envanteri (V2 §12, 11 Aralık 2026)

Bu belge `scripts/motor_envanteri.py` ile üretilir. Yeni bir kayıt sistemi kurulmadı: mevcut motor kaydı `config/engines.json` genişletildi (`module_layers`) ve kodun statik denetimi (`app.engine_registry.code_audit`) eklendi. Denetim salt okurdur, üretim döngüsünden çağrılmaz.

Katman ataması bir öneridir; editör onayı bekliyor. Katmanlar yeni servis ya da mikroservis demek değildir: mevcut modüller yalnız sınıflanır (4 GB RAM / 4 CPU tek sunucu korunur).

## Özet (ölçülen)

| Ölçü | Değer |
|---|---|
| app modülü | 119 |
| Motor kaydında olan | 30 (kayıtta 33 motor) |
| Sunucu döngüsünde doğrudan çağrılan | 18 |
| Sunucuda yüklü (doğrudan ya da içe aktarılarak) | 55 |
| GitHub iş akışında yüklü | 71 |
| Hiçbir otomatik çalıştırıcıya ulaşmayan | 24 |
| Birebir aynı gövdeli işlev grubu | 2 |
| Kayıt ile kod çelişkisi | 0 |

## Katman dağılımı

| Katman | Modül |
|---|---|
| Kaynak keşfi | 8 |
| Veri toplama | 18 |
| Veri temizleme ve doğrulama | 14 |
| Ortak bilgi hazinesi | 15 |
| Uzman araştırma motorları | 22 |
| Ortak orchestrator | 13 |
| Yapay zekâ analiz katmanı | 5 |
| Türkiye uyarlama katmanı | 7 |
| Ekonomik hesaplama | 4 |
| Raporlama ve görselleştirme | 10 |
| Saha doğrulaması ve geri bildirim | 3 |

## Modüller (katmana göre)

Sütunlar kodda yazandan çıkarılır. *Yer*: sunucu döngüsü, GitHub iş akışı ya da betik (içe aktarma dahil). *Girdi*: kodda adı geçen config dosyaları ve veritabanları. *Ağ*: kodda yazılı alan adları. *Hata*: geniş `except` sayısı (statik ipucu; kayıttaki yedek yol ayrı sütunda). *Kaynak*: yalnız ölçülmüş değer.

### Kaynak keşfi

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_discovery` | yok | sunucu GitHub betik | — | — | robots_gate | api.openalex.org | — | 0 | kayıtta yok | ölçülmedi | OpenAlex bibliyografik keşfi. Tam metin ve sağlayıcı siteleri indirilmez. |
| `cost_discovery` | aktif | sunucu GitHub betik | — | cost_sources.json, knowledge_entries.json, research.duckdb | comparison.match, comparison.science, knowledge, pdf_tables, robots_gate … | api.openalex.org | COST_ARCHIVE, COST_CHUNK_PAGES, COST_DISCOVERY_BUDGET_S | 15 | Erişilemeyen kaynak editör issue'sunda; süre bütçesi dolarsa kalan belgeler sonraki çalışmada | ölçülmedi | Üretim maliyeti keşfi (yapay zekâ kullanmaz, yayın yok). |
| `discovery_pilot` | yok | otomatik çalıştırıcı yok | — | — | — | api.crossref.org, api.openverse.org, doi.org | — | 1 | kayıtta yok | ölçülmedi | Public photo and scholarly metadata discovery; no downloads or publication. |
| `extended_discovery` | yok | otomatik çalıştırıcı yok | — | — | — | api.github.com, europepmc.org, www.ebi.ac.uk | — | 1 | kayıtta yok | ölçülmedi | Read-only public scholarly and software discovery. Candidates are never installed or published. |
| `multilingual_pilot` | yok | otomatik çalıştırıcı yok | — | — | discovery_pilot | api.crossref.org, doi.org | — | 1 | kayıtta yok | ölçülmedi | Bounded multilingual scholarly discovery via Crossref; not a general web crawler. |
| `news_pilot` | yok | otomatik çalıştırıcı yok | — | — | research_network, site_memory | www.fao.org, www.nass.usda.gov | — | 1 | kayıtta yok | ölçülmedi | Read-only RSS discovery pilot; no credentials or publishing. |
| `sitemap_intake` | yok | sunucu GitHub | — | — | category_map, research_network | www.google.com | — | 1 | kayıtta yok | ölçülmedi | Bounded discovery of dated news entries in publisher-declared sitemaps. |
| `source_discovery` | yok | GitHub | — | global_sources.json, source_candidates.json | robots_gate, source_intake | — | — | 3 | kayıtta yok | ölçülmedi | Kaynak keşif ve doğrulama motoru (V10 Global Source Discovery Engine, 1. aşama). |

### Veri toplama

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `comparison.faostat` | aktif | sunucu GitHub | faostat | — | — | bulks-faostat.fao.org, fenixservices.fao.org, www.fao.org | — | 2 | API → toplu dosya → 'unavailable' (boş veri 'eksik yok' sayılmaz) | ölçülmedi | FAOSTAT'tan karşılaştırılabilir gösterge gözlemleri (salt okunur). |
| `content_intake` | aktif | sunucu GitHub | content_intake | — | research_network, robots_gate, source_intake | — | — | 1 | HTML yolu yetersizse Trafilatura; ikisi de olmazsa kayıt 'failed' | ölçülmedi | Read-only bounded article screening. No paywall bypass or automatic evidence approval. |
| `cost_open_sources` | yok | betik | — | cost_open_sources.json, schemas/cost_open_sources.schema.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Açık ara kaynaklardan üretim maliyeti değerleri (Aşama 1): yalnız belgede literal yazan değerler. |
| `fulltext_pilot` | yok | otomatik çalıştırıcı yok | — | — | extended_discovery | www.ebi.ac.uk | — | 2 | kayıtta yok | ölçülmedi | Open access JATS structure screening; no claim verification or publication. |
| `hayvancilik_hazine` | yok | GitHub | — | — | hayvancilik, kayit | — | — | 0 | kayıtta yok | ölçülmedi | Offline livestock archive import. Existing archive only; no publishing. |
| `istasyon_meteostat` | yok | otomatik çalıştırıcı yok | — | — | robots_gate | meteostat.net | — | 0 | kayıtta yok | ölçülmedi | Meteostat günlük istasyon dosyası. Lisans sayfası CC BY 4.0 (2026-12-09). |
| `istasyon_noaa` | yok | otomatik çalıştırıcı yok | — | il_merkezleri.json | — | noaa-global-hourly-pds.s3.amazonaws.com, registry.opendata.aws, www.ncei.noaa.gov | — | 0 | kayıtta yok | ölçülmedi | İstasyon ölçümü: NOAA Global Hourly (ISD) saatlik kayıtlarından günlük sıcaklık ve yağış, AgERA5 ile karşılaşt |
| `live_pilot` | yok | otomatik çalıştırıcı yok | — | — | integration | api.worldbank.org, www.cukurovadefteri.com | — | 1 | kayıtta yok | ölçülmedi | Bounded read-only pilot: official public data and public site snapshot; no publishing. |
| `mgm_istasyon` | yok | otomatik çalıştırıcı yok | — | iklim_ham_veri.json | — | — | — | 0 | kayıtta yok | ölçülmedi | MGM istasyon listesi ve günlük dosya yükleyici. Veri bu depoda yok. |
| `official_tables` | yok | sunucu GitHub betik | — | official_tables.json, research.duckdb, tuik.duckdb | consistency, pdf_tables, robots_gate, tls, tuik_sdmx | biruni.tuik.gov.tr, veriportali.tuik.gov.tr | GH_TOKEN, GITHUB_REPOSITORY | 2 | kayıtta yok | ölçülmedi | Resmî istatistik tablolarının (TÜİK veri portalı Excel dosyaları) içe aktarımı: değişiklik kontrollü, kaynaklı |
| `open_data` | yok | GitHub | — | — | cost_discovery, pdf_tables, robots_gate, source_files | apps.fas.usda.gov, bulks-faostat.fao.org, ec.europa.eu | GH_TOKEN, GITHUB_REPOSITORY | 2 | kayıtta yok | ölçülmedi | Açık resmî toplu kaynaklar (salt okur): USDA PSD, Eurostat apro_cpsh1 (geo=TR), FAOSTAT toplu dosya denetimi. |
| `pdf_tables` | aktif | sunucu GitHub betik | — | indicator_observations.json, pdf_sources.json | comparison.indicators, source_files | api.github.com | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 3 | Okunamayan rapor denetim issue'sunda; diğer raporlar sürer | ölçülmedi | Resmi PDF raporlarından tablo çıkarımı (Docling; yapay zekâ modeli çağırmaz, yayın yok). |
| `robots_gate` | yok | sunucu GitHub betik | — | — | — | — | — | 1 | kayıtta yok | ölçülmedi | Tek robots.txt kapısı (RFC 9309). Bütün toplayıcılar buradan geçer; dağınık robots kodu yoktur. |
| `source_files` | yok | sunucu GitHub betik | — | — | tls | — | — | 0 | kayıtta yok | ölçülmedi | Resmî veri dosyaları için değişiklik kontrollü indirme ve yerel arşiv (salt okur kaynaklardan). |
| `source_intake` | aktif | sunucu GitHub | source_intake | — | category_map, research_network, robots_gate, site_memory, sitemap_intake … | www.fao.org, www.nass.usda.gov | — | 2 | Başarısız kaynak atlanır; devre kesici run_ledger'da | 52 sn (GitHub, source-intake 48707878959 adımı) | Bounded RSS/Atom discovery for registered public publishers. |
| `tls` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | TLS bağlamı: sistem kökleri + eksik zincir gönderen resmî siteler için ara sertifika paketi (certs/intermediat |
| `tuik_sdmx` | yok | sunucu GitHub betik | tuik_sdmx | tuik_sdmx.json, research.duckdb, tuik.duckdb | consistency | giris.tuik.gov.tr, nsiws.tuik.gov.tr | — | 5 | kayıtta yok | ölçülmedi | TÜİK resmî SDMX servisi toplayıcısı (sunucuda; kullanıcının kendi API anahtarıyla, salt okur). |
| `web_pilot` | yok | GitHub | — | — | — | www.fao.org, www.nass.usda.gov, www.worldbank.org | — | 1 | kayıtta yok | ölçülmedi | Bounded read-only inspection of explicitly approved public institutional pages. |

### Veri temizleme ve doğrulama

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_evidence` | yok | otomatik çalıştırıcı yok | — | — | comparison.gaps | doi.org | — | 0 | kayıtta yok | ölçülmedi | İnceleme kayıtlarının olgunluk, bağımsız kanıt ve aile kimliği kontrolleri. |
| `category_map` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Single site category contract; topic routes are reviewable suggestions. |
| `comparison.events` | aktif | sunucu GitHub | events | research.duckdb | analysis_queue, comparison.gaps, comparison.match, model_router, site_memory | — | — | 0 | Model yoksa birleştirme yapılmaz; çift kuyrukta bekler | ölçülmedi | Çok dilli olay tekilleştirme: farklı dillerde ve 1–3 gün arayla yayımlanan aynı gelişmeyi birleştirir. |
| `comparison.evidence_kinds` | yok | sunucu GitHub betik | — | — | comparison.decision | — | — | 0 | kayıtta yok | ölçülmedi | Kanıtı dört kategoride ayırır: olay, bilimsel, ekonomik, Türkiye. |
| `comparison.indicators` | aktif | sunucu GitHub betik | indicators | indicators.json, research.duckdb | comparison.gaps, policy | — | — | 1 | Dosya yoksa atlanır; geçersiz gözlem yazımı durdurur | ölçülmedi | Source-bound indicator observations, append-only storage and strict comparison. |
| `comparison.match` | aktif | sunucu GitHub betik | match | agrovoc_concepts.json | category_map, site_memory | — | — | 0 | AGROVOC dosyası yoksa elle yazılmış adlar | 545 sn ortak adımın parçası (GitHub 'Dünya–Türkiye eşleştirme ve eksik tespiti'; match, events, faostat, gaps, indicators, science, recommend, knowledge birlikte) | Conservative topic + product matching over supplied evidence; no absence claims. |
| `consistency` | yok | sunucu GitHub betik | — | consistency_checks.json, official_tables.json, consistency.duckdb, research.duckdb | official_tables, pdf_tables | — | GITHUB_REPOSITORY, GITHUB_TOKEN | 2 | kayıtta yok | 22,1 sn, en yüksek bellek 1.364 MB (`consistency.run`, data e60dbeb kopyası, 305.119 eşleşme) | Doğrulama fabrikası A1: "kaynakla eşleşti ve tutarlı" (editör kararı, 8 Aralık 2026). |
| `corroboration` | aktif | sunucu GitHub | corroboration | — | site_memory | — | — | 0 | Yok; boş liste | ölçülmedi | Find possible cross-publisher corroboration, never assert independent verification. |
| `cross_verify` | yok | GitHub | — | cross_verify.json, source_provenance.json, research.duckdb, tuik.duckdb | official_tables | — | — | 1 | kayıtta yok | ölçülmedi | Çapraz doğrulama: aynı değeri birbirinden farklı yayıncılarda bulan kayıt 'doğrulandı' olur. |
| `image_check` | aktif | GitHub | — | — | — | api.openverse.org, creativecommons.org | — | 1 | Uyarıyla atlanır | ölçülmedi | Openverse görsel adayları: lisans ve bağlam doğrulaması. İndirme ve yayın yok. |
| `kayit` | yok | GitHub | — | tuik.duckdb | comparison.gaps, cross_verify, official_tables | — | — | 0 | kayıtta yok | ölçülmedi | Kayıt tanımı (docs/KAYIT_TANIMI.md; editör kararı 9 Aralık 2026). Yapay zekâ kullanmaz, yayın yok, hazineye ya |
| `kusur_kaydi` | aktif | sunucu GitHub | — | kusurlar.json, research.duckdb | — | — | — | 0 | Hata özete yazılır; çalışma özeti düşmez | ölçülmedi | Kusur ve doğrulama hazinesi (V4 §18): yeni veritabanı yok, research.duckdb içinde ekleme-yalnız `defect_log`. |
| `quality_pilot` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Fail-closed audit of pilot artifacts. No claim verification or publication. |
| `staging` | yok | otomatik çalıştırıcı yok | — | staging_tablolari.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Verisi henüz olmayan resmî kaynaklar için DuckDB staging tabloları (`config/staging_tablolari.json`). |

### Ortak bilgi hazinesi

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_records` | yok | sunucu GitHub betik | — | agtech.json | agtech_catalog, comparison.decision, comparison.gaps | — | — | 0 | kayıtta yok | ölçülmedi | Teknoloji kayıt şeması. Eksik ölçüler 'bilinmiyor' kalır; sayı uydurulmaz. |
| `analysis_queue` | aktif | sunucu GitHub betik | — | research.duckdb | — | — | — | 1 | — | ölçülmedi | Bekleyen analiz kuyruğu (hibrit sistem): yapay zekâ olmadan veri toplama sürer, model isteyen işler bekler. |
| `cause_evidence` | yok | otomatik çalıştırıcı yok | — | cause.duckdb, research.duckdb | cause_groups, cause_sources, tls | — | — | 1 | kayıtta yok | ölçülmedi | İlk parti (10 grup) kanıt kayıtları. |
| `cause_sources` | yok | otomatik çalıştırıcı yok | — | cause_sources.json | robots_gate, tls | — | — | 1 | kayıtta yok | ölçülmedi | Neden kaynak kataloğu. |
| `comparison.store` | yok | GitHub | — | research.duckdb | — | — | — | 1 | kayıtta yok | ölçülmedi | Türkiye–dünya karşılaştırmalarının kalıcı tablosu (ortak bilgi hazinesi). |
| `engine_registry` | yok | sunucu GitHub betik | — | engines.json | — | — | — | 2 | kayıtta yok | ölçülmedi | Motor kaydı, motor başına hazine katkısı ve ortak kanıt sözleşmesi uyumu (run_ledger bunu çağırır). |
| `hayvancilik` | aktif | GitHub | — | — | hayvancilik_akil, hayvancilik_hesap | www.fao.org | — | 0 | Kayıt yoksa pilot veri_yok döner, sayı üretilmez | ölçülmedi | Hayvancılık kayıtları. Dört arşivin türetilmiş satırları ve erişim notu. |
| `hazine_store` | yok | otomatik çalıştırıcı yok | — | ARŞİV.duckdb, HEDEF.duckdb | — | — | — | 3 | kayıtta yok | ölçülmedi | Ortak hazine için tablo başına Parquet deposu (ARSIV_DEPOLAMA §4 A, editör kararı §6). |
| `knowledge` | aktif | sunucu GitHub betik | knowledge | bilgi_hazinesi_eksikleri.json, knowledge_entries.json, research.duckdb | agtech, agtech_turkiye, category_map, comparison.editor_feedback, comparison.gaps … | doi.org | — | 2 | Kaynaksız kayıt reddedilir | ölçülmedi | Kalıcı bilgi birikimi: araştırma her çalışmada sıfırdan başlamasın. |
| `memory_restore` | yok | GitHub | — | research.duckdb | — | api.github.com | GH_TOKEN, GITHUB_REF_NAME, GITHUB_REPOSITORY | 0 | kayıtta yok | ölçülmedi | Restore a bounded DuckDB archive from successful same-branch CI runs. |
| `pilot_health` | yok | otomatik çalıştırıcı yok | — | research.duckdb | — | — | — | 0 | kayıtta yok | ölçülmedi | Consolidated readiness report and persistent versioned discovery metadata. |
| `research_memory` | aktif | sunucu GitHub | research_memory | research.duckdb | site_memory | — | — | 1 | Arşiv geri yüklenemezse sürüm geçmişinden (memory_restore) | ölçülmedi | Versioned research intake archive; no automatic publication. |
| `run_ledger` | aktif | sunucu GitHub | run_ledger | research.duckdb | engine_registry, kusur_kaydi | — | GITHUB_RUN_ID | 1 | — | ölçülmedi | Her çalışma için tek özet kayıt (run ledger) ve kaynak devre kesici. |
| `server_sync` | aktif | sunucu GitHub | (adım dışı çağrı) | research.duckdb, tuik.duckdb | tuik_sdmx | nsiws.tuik.gov.tr | — | 1 | Paket yoksa bildirim; sağlık denetimi sessizliği bildirir | ölçülmedi | Sunucu ↔ ortak bilgi hazinesi (tek yazar kuralı). Yapay zekâ kullanmaz, yayın yok. |
| `store` | yok | otomatik çalıştırıcı yok | — | research.duckdb | — | — | — | 0 | kayıtta yok | ölçülmedi | — |

### Uzman araştırma motorları

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech` | yok | sunucu GitHub betik | — | il_merkezleri.json | agtech_discovery, agtech_records, agtech_turkiye, comparison.gaps, economics … | — | — | 0 | kayıtta yok | ölçülmedi | Tarımsal teknoloji araştırma katmanı. Çıktılar editör incelemesine gider. |
| `agtech_catalog` | yok | sunucu GitHub betik | — | — | agtech, agtech_discovery, agtech_watch | — | — | 0 | kayıtta yok | ölçülmedi | Kanıt inceleme kuyruğu ve izleme raporları. |
| `agtech_ip` | yok | otomatik çalıştırıcı yok | — | — | agtech_discovery, agtech_evidence, agtech_records, comparison.gaps, robots_gate | doi.org | — | 0 | kayıtta yok | ölçülmedi | Patent ve açık kaynak takibi. Anahtar isteyen servis çağrılmaz. Yayın yok. |
| `agtech_watch` | yok | sunucu GitHub betik | — | — | agtech_records | — | — | 0 | kayıtta yok | ölçülmedi | Dokuz dil izleme ve dönem raporu. Haber, patent ve çalışma sürümü ayrı durur. |
| `cause_groups` | yok | otomatik çalıştırıcı yok | — | cause.duckdb, research.duckdb | consistency, official_tables | — | — | 0 | kayıtta yok | ölçülmedi | 55 yaygın grubun kümesi ve hazine içi betimlemesi. |
| `comparison.science` | aktif | sunucu GitHub betik | science | research.duckdb | analysis_queue, comparison.gaps, knowledge, model_router | api.crossref.org, api.openalex.org, doi.org | — | 6 | Model yoksa başlık sorgusu; ilgi denetimi yoksa yayın eklenmez, kuyrukta bekler | ölçülmedi | Bilimsel doğrulama motoru (V10 paket 7, 1. aşama): dünya gelişmelerini hakemli yayınlarla ilişkilendirir. |
| `comparison.science_fulltext` | yok | sunucu GitHub betik | — | bilim_tam_metin.json, research.duckdb | knowledge, pdf_tables, robots_gate, source_files, tls | doi.org, europepmc.org | — | 4 | kayıtta yok | ölçülmedi | Bilimsel tam metin kanıt katmanı: Docling ile yöntem, koşul, sonuç ve sınırlılık çıkarımı (yapay zekâ yok, yay |
| `don_takvimi` | yok | otomatik çalıştırıcı yok | — | — | ekim_dikim | agrometeorologia.it | — | 0 | kayıtta yok | ölçülmedi | Türkiye don takvimi (Karaoğlu 2014, 81 il istasyonu, 1978–2012) ve ekim tarihiyle karşılaştırma. |
| `ekim_dikim` | yok | otomatik çalıştırıcı yok | — | il_merkezleri.json | iklim_gostergeler | — | — | 0 | kayıtta yok | ölçülmedi | Kaynaklı ekim ve dikim takvimi. Kayıtlar 81 il adıyla durur. |
| `evidence_pilot` | yok | otomatik çalıştırıcı yok | — | — | extended_discovery | europepmc.org, www.ebi.ac.uk | — | 1 | kayıtta yok | ölçülmedi | Bounded scholarly evidence dossiers. Abstracts are not full text or verified claims. |
| `fairs` | yok | sunucu GitHub betik | — | fairs.json | category_map | — | — | 0 | kayıtta yok | ölçülmedi | Tarım fuarları: haber tespiti ve yaklaşan fuar takvimi. Yayın yoktur. |
| `hayvancilik_akil` | yok | GitHub | — | — | hayvancilik_hesap | — | — | 0 | kayıtta yok | ölçülmedi | Soru, alt soru, kanıt. Aynı köken bağımsız sayılmaz. Çelişki ve belirsizlik açık yazılır. |
| `iklim_et0` | yok | GitHub | — | il_merkezleri.json | — | doi.org | — | 0 | kayıtta yok | ölçülmedi | AgERA5 v2 FAO-56 referans evapotranspirasyon (ET₀): 81 il, 2015–2025, aylık ve yıllık toplamlar. |
| `iklim_gostergeler` | yok | betik | — | — | — | doi.org, www.droughtmanagement.info, www.fao.org | — | 0 | kayıtta yok | ölçülmedi | Türetilmiş iklim göstergeleri. Kaynaksız il sayısı üretmez. |
| `iklim_katmani` | yok | GitHub betik | — | consistency_checks.json, il_merkezleri.json, source_inventory.json | robots_gate | cds.climate.copernicus.eu, doi.org | CDSAPI_KEY, CDSAPI_URL | 1 | kayıtta yok | ölçülmedi | İklim katmanı (Aşama 2): 81 il × 2015–2025 günlük tarımsal iklim serisi; model/yeniden analiz türevi veridir,  |
| `iklim_thi` | yok | betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Sıcaklık-nem indeksi (THI), 81 il, aylık yaklaşım, 2015–2025. |
| `research_network` | yok | sunucu GitHub betik | — | global_sources.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Deterministic, read-only planning and evidence intake; no implicit web or publish calls. |
| `research_synthesis` | yok | betik | — | — | visual_intelligence | — | — | 0 | kayıtta yok | ölçülmedi | Conservative comparison of structured, human-reviewed research observations. |
| `su_toprak` | yok | otomatik çalıştırıcı yok | — | su_toprak.json | — | openknowledge.fao.org | — | 0 | kayıtta yok | ölçülmedi | Su ve toprak katmanı (Aşama 1'in devamı): il × yıl (ya da ülke × yıl) su ve toprak göstergeleri. |
| `yem_besin` | yok | otomatik çalıştırıcı yok | — | — | hayvancilik_hesap | dergipark.org.tr | — | 0 | kayıtta yok | ölçülmedi | Yem besin değerleri (kaynaklı) ve besin başına maliyet örnek hesabı. |
| `yem_eksik` | yok | otomatik çalıştırıcı yok | — | — | yem_besin | — | — | 0 | kayıtta yok | ölçülmedi | Türkiye yem besin değeri eksikleri: Türkiye ölçümleri uluslararası referans tablolarla değerlendirilir. |
| `zirai_don` | yok | otomatik çalıştırıcı yok | — | — | consistency | — | — | 0 | kayıtta yok | ölçülmedi | 2025 zirai don (Karar 10396) için olayla uyumlu kanıt adayları (K2). |

### Ortak orchestrator

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `api` | yok | otomatik çalıştırıcı yok | — | — | core, policy, workflow | — | — | 0 | kayıtta yok | ölçülmedi | — |
| `arastirma_yurutucu` | yok | betik | — | research.duckdb | agroengine_hesap, master_orchestrator, research_synthesis | biruni.tuik.gov.tr, doi.org, www.w3.org | — | 2 | kayıtta yok | ölçülmedi | Ortak orchestrator'ın araştırma yürütücüsü (V2 §15): tek bir araştırma sorusundan 13 adım. |
| `cli` | yok | otomatik çalıştırıcı yok | — | — | core, store | — | — | 0 | kayıtta yok | ölçülmedi | — |
| `continuous` | pilot-arşivi | otomatik çalıştırıcı yok | — | — | research_network, site_memory | www.cukurovadefteri.com | — | 3 | — | ölçülmedi | Persistent, review-gated learning loop. Never deploys or executes generated code. |
| `core` | yok | otomatik çalıştırıcı yok | — | research.json | — | — | — | 0 | kayıtta yok | ölçülmedi | — |
| `engine_evolution` | pilot-arşivi | otomatik çalıştırıcı yok | — | — | — | — | — | 1 | live-pilot.yml içinde | ölçülmedi | Review-gated engine registry. No automatic installation or generated code execution. |
| `engine_readiness` | yok | GitHub | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Read-only engine test evidence ledger; never grants production approval. |
| `github_watch` | yok | sunucu | github_watch | — | schedule_limits | api.github.com | — | 2 | kayıtta yok | ölçülmedi | GitHub zamanlanmış iş bekçisi (sunucuda, döngü sonunda). |
| `integration` | yok | otomatik çalıştırıcı yok | — | — | engine_evolution, master_orchestrator, research_network, site_memory, visual_intelligence | — | — | 0 | kayıtta yok | ölçülmedi | Shared local integration. External providers and publication fail closed. |
| `master_orchestrator` | pilot-arşivi | betik | — | — | — | — | — | 1 | Ana zincir GitHub Actions + systemd ile yönetilir | ölçülmedi | Persistent, fail-closed editorial task graph. No live engine execution or publishing. |
| `pilot_pipeline` | yok | GitHub | — | — | — | — | — | 1 | kayıtta yok | ölçülmedi | Auditable pilot runner with dependency gates and bounded subprocesses. |
| `schedule_limits` | yok | sunucu betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Çalışma düzeni eşikleri tek yerde (sunucu döngüsü ve GitHub iş akışları). |
| `workflow` | yok | otomatik çalıştırıcı yok | — | research.duckdb | core | — | — | 2 | kayıtta yok | ölçülmedi | — |

### Yapay zekâ analiz katmanı

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `article_pilot` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Deterministic research dossier draft; not an autonomous editorial writer. |
| `comparison.draft` | aktif | sunucu GitHub betik | — | research.duckdb | analysis_queue, comparison.decision, comparison.draft_issues, comparison.evidence_kinds, comparison.gaps … | — | DRAFT_TIME_BUDGET_S | 1 | Model yoksa kuyrukta bekler | ölçülmedi | V9 PR E — Karşılaştırma, eksik ve öneri kartından Türkçe makale taslağı. |
| `model_draft` | yok | sunucu GitHub betik | — | — | category_map, model_router | api.anthropic.com, api.deepseek.com, api.groq.com … | ANTHROPIC_API_KEY, ANTHROPIC_MODEL, DEEPSEEK_API_KEY | 1 | kayıtta yok | ölçülmedi | Opt-in model draft generation from reviewed evidence; never publishes. |
| `model_router` | aktif | sunucu GitHub betik | — | — | model_draft | — | MODEL_BREAKER_H, MODEL_RETRY_WAIT_S, MODEL_USAGE_DB | 0 | Sıradaki sağlayıcı; hepsi düşerse kuyruk | ölçülmedi | Model yönlendirici (LiteLLM benzeri, bağımlılıksız): sağlayıcı sırası, otomatik geçiş, günlük kota. |
| `policy` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Evidence-first analysis scaffold; no external AI calls or publication. |

### Türkiye uyarlama katmanı

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_turkiye` | yok | sunucu GitHub betik | — | scenario_assumptions.json, teknoloji_eksik.json, research.duckdb | agtech, agtech_discovery, agtech_records, comparison.science, comparison.science_fulltext … | api.openalex.org, doi.org | — | 2 | kayıtta yok | ölçülmedi | Türkiye teknoloji eksikleri araştırma modülü (yayın yok; yatırım tavsiyesi verilmez). |
| `comparison.gaps` | aktif | sunucu GitHub betik | gaps | gap_status.json, indicators.json | comparison.indicators, comparison.match, site_memory | — | — | 0 | Olay kararı yoksa olaylar ayrı kalır | ölçülmedi | V9 PR C — Türkiye eksik tespiti. Kanıt toplar, hüküm vermez; yayın yoktur. |
| `comparison.queue_context` | yok | sunucu GitHub betik | — | — | comparison.gaps, comparison.match | — | — | 0 | kayıtta yok | ölçülmedi | V9 PR F — İnceleme kuyruğuna karar destek bağlamı: Türkiye karşılığı, ilgili eksik, öneri potansiyeli. |
| `il_urun` | yok | otomatik çalıştırıcı yok | — | rehber_medas_eslesme.json | ekim_dikim | — | — | 0 | kayıtta yok | ölçülmedi | 81 il ürün listesi: TAGEM–DSİ 2017 rehberi (ürün, ETc, Kc) + TÜİK MEDAS il ekim alanı. |
| `target_progress` | yok | GitHub | — | cross_verify.json, official_tables.json, targets.json, research.duckdb, tuik.duckdb | consistency, cost_discovery, cross_verify, engine_registry, kayit … | — | — | 3 | kayıtta yok | ölçülmedi | Vizyon hedeflerinin günlük ölçümü (VISION_AND_TARGETS.md, config/targets.json). |
| `tarimsal_destek` | yok | betik | — | tarimsal_destekler.json, tepge_raporlari.json | — | — | — | 1 | kayıtta yok | ölçülmedi | Bitkisel üretim destek tutarları (TL/da), birincil kaynaktan: 8859 sayılı Karar ve değişiklikleri (Resmî Gazet |
| `turkey_search` | aktif | sunucu | turkey_search | research.duckdb | comparison.draft, comparison.gaps | — | SEARXNG_URL | 2 | SearXNG yoksa adım atlanır ya da 'unavailable' (degraded) | ölçülmedi | Türkiye karşılığı araması (V10-C, sunucu): SearXNG ile Türkçe meta arama. Yapay zekâ kullanmaz, yayın yok. |

### Ekonomik hesaplama

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agroengine_hesap` | yok | betik | — | agroengine_donusumler.json, agrovoc_concepts.json | cost_open_sources, official_tables, tarimsal_destek | — | — | 4 | kayıtta yok | çağrı başına 17 ms (`calculate`, 20 çağrı ortalaması); 81 il × 36 ürün matrisi 28,5 sn | AgroEngine hesabı: dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı). |
| `economics` | yok | sunucu GitHub betik | — | — | comparison.gaps | — | — | 0 | kayıtta yok | ölçülmedi | Ekonomik analiz motoru: yatırım maliyeti, NBD (NPV), İVO (IRR), geri ödeme ve Monte Carlo belirsizlik analizi. |
| `feasibility` | yok | sunucu GitHub betik | — | scenario_assumptions.json, research.duckdb | comparison.science_fulltext, cost_discovery, economics | — | — | 0 | kayıtta yok | ölçülmedi | Ekonomik fizibilite çalışmaları: hesaplama, kalıcı kayıt ve maliyet verisiyle bağlantı. |
| `hayvancilik_hesap` | yok | GitHub | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Hayvancılık hesapları. Kaynaksız katsayı koymaz. |

### Raporlama ve görselleştirme

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `comparison.decision` | yok | sunucu GitHub betik | — | — | comparison.gaps, economics | — | — | 0 | kayıtta yok | ölçülmedi | Karar destek: her öneri altı soruya cevap verir. Cevap kanıtla gelir; kanıt yoksa "kanıt gerekli" yazılır. |
| `comparison.draft_issues` | yok | sunucu GitHub betik | — | — | comparison.evidence_kinds, comparison.weekly_gaps | — | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 0 | kayıtta yok | ölçülmedi | Editör onayı bekleyen taslakları GitHub issue'su olarak sunar; yayın yapmaz. |
| `comparison.recommend` | aktif | sunucu GitHub betik | recommend | pilot_targets.json, scenario_assumptions.json, research.duckdb | comparison.decision, comparison.gaps, knowledge, policy | — | — | 0 | Kaynaklı varsayım yoksa senaryo 'belirlenmedi' | ölçülmedi | V9 PR D — Eksiklerden öneri kartları. Taslaktır; editör tamamlar ve onaylar. Yayın yoktur. |
| `comparison.weekly_gaps` | yok | sunucu GitHub betik | — | — | comparison.gaps, review_queue | — | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 0 | kayıtta yok | ölçülmedi | V9 PR G — Haftalık "Türkiye eksikler raporu" issue'su. Yayın yoktur. |
| `pilot_outputs` | yok | otomatik çalıştırıcı yok | — | research.duckdb | visual_intelligence | www.w3.org | — | 0 | kayıtta yok | ölçülmedi | Render and archive pilot evidence without marking editorial checks complete. |
| `research_scoring` | aktif | sunucu GitHub betik | research_scoring | research.json | category_map, research_network | — | — | 0 | Yok | ölçülmedi | Transparent editorial triage, not verified economic impact or publication approval. |
| `review_queue` | aktif | sunucu GitHub betik | — | research.duckdb | category_map, comparison.queue_context, fairs, research_scoring, site_memory | api.github.com | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 0 | Issue yazılamazsa arşiv korunur | 11 sn (GitHub 'İnceleme kuyruğu önizlemesi') | Daily editorial queue. No publication. Durable history is written by persist-memory. |
| `seo_preview` | aktif | sunucu GitHub betik | — | agrovoc_concepts.json | category_map, comparison.match, site_memory | — | — | 0 | Yok (çıktısı kullanılmıyor: denetim D1) | ölçülmedi | Editorial metadata preview, not publication or search ranking assurance. |
| `site_memory` | yok | sunucu GitHub betik | — | — | category_map | www.cukurovadefteri.com | — | 0 | kayıtta yok | ölçülmedi | Read-only site inventory and conservative duplicate/series suggestions. |
| `visual_intelligence` | yok | betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Editorial visual plans and deterministic calculations; no downloading or publishing. |

### Saha doğrulaması ve geri bildirim

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `benchmark_pilot` | yok | GitHub | — | — | web_pilot | — | — | 1 | kayıtta yok | ölçülmedi | Repeatable local extraction benchmark; never grants engine approval. |
| `comparison.editor_feedback` | aktif | sunucu GitHub betik | — | — | knowledge, review_queue | — | GH_TOKEN, GITHUB_REPOSITORY | 0 | Okunamazsa uyarı; çalışma sürer | ölçülmedi | Editör geri bildirimi: taslak issue'larındaki onay, düzeltme ve ret yorumları kalıcı hafızaya döner. |
| `sample_audit` | yok | GitHub | — | indicators.json, research.duckdb | comparison.gaps, cross_verify | api.crossref.org, api.github.com, archive.org | GITHUB_REPOSITORY, GITHUB_TOKEN | 1 | kayıtta yok | ölçülmedi | Editör örneklem denetimi (bilimsel doğruluk ölçümü). |

## Kayıt ile kod karşılaştırması

- Çelişki yok.
- Bilgi: seo_preview: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: pdf_tables: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: cost_discovery: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: editor_feedback: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: draft: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: model_router: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: review_queue: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)

Çalıştığı hâlde motor kaydında olmayan 30 modül: `agtech`, `agtech_catalog`, `agtech_discovery`, `benchmark_pilot`, `category_map`, `comparison.draft_issues`, `comparison.store`, `comparison.weekly_gaps`, `consistency`, `cross_verify`, `engine_readiness`, `feasibility`, `github_watch`, `hayvancilik_hazine`, `iklim_et0`, `iklim_katmani`, `memory_restore`, `model_draft`, `official_tables`, `open_data`, `pilot_pipeline`, `robots_gate`, `sample_audit`, `site_memory`, `sitemap_intake`, `source_discovery`, `source_files`, `target_progress`, `tls`, `tuik_sdmx`. Kayda eklenmeleri için rol, kalıcı çıktı ve yedek yol modül sahibinin onayıyla yazılmalı; bu belge uydurmaz.

## Aynı işi yapan kod

Birebir aynı gövdeli işlevler (AST karşılaştırması):

- `arastirma_yurutucu._sha`, `iklim_et0.sha256_file`, `istasyon_noaa.sha256_file`
- `iklim_katmani.sha256_file`, `su_toprak.sha256_file`

Öneri: dört modüldeki `sha256_file` tek yardımcıya taşınabilir; çalışan kod gerekçesiz yeniden yazılmadı.

## Otomatik çalıştırıcısı olmayan modüller

Sunucu döngüsü, GitHub iş akışı, betik ya da başka bir modül tarafından çağrılmayanlar. Bir kısmı elle çalıştırılan komut satırı araçlarıdır (`python -m app.…`); bir kısmı kayıtta `pilot-arşivi` durumundadır. Silinmedi.

| Modül | Kayıt | Komut satırı | Görev |
|---|---|---|---|
| `agtech_ip` | yok | yok | Patent ve açık kaynak takibi. Anahtar isteyen servis çağrılmaz. Yayın yok. |
| `api` | yok | yok | — |
| `article_pilot` | yok | var | Deterministic research dossier draft; not an autonomous editorial writer. |
| `cause_evidence` | yok | var | İlk parti (10 grup) kanıt kayıtları. |
| `cli` | yok | var | — |
| `continuous` | pilot-arşivi | var | Persistent, review-gated learning loop. Never deploys or executes generated code. |
| `don_takvimi` | yok | var | Türkiye don takvimi (Karaoğlu 2014, 81 il istasyonu, 1978–2012) ve ekim tarihiyle karşılaştırma. |
| `evidence_pilot` | yok | var | Bounded scholarly evidence dossiers. Abstracts are not full text or verified claims. |
| `fulltext_pilot` | yok | var | Open access JATS structure screening; no claim verification or publication. |
| `hazine_store` | yok | var | Ortak hazine için tablo başına Parquet deposu (ARSIV_DEPOLAMA §4 A, editör kararı §6). |
| `il_urun` | yok | var | 81 il ürün listesi: TAGEM–DSİ 2017 rehberi (ürün, ETc, Kc) + TÜİK MEDAS il ekim alanı. |
| `istasyon_meteostat` | yok | var | Meteostat günlük istasyon dosyası. Lisans sayfası CC BY 4.0 (2026-12-09). |
| `istasyon_noaa` | yok | var | İstasyon ölçümü: NOAA Global Hourly (ISD) saatlik kayıtlarından günlük sıcaklık ve yağış, AgERA5 ile karşılaşt |
| `live_pilot` | yok | var | Bounded read-only pilot: official public data and public site snapshot; no publishing. |
| `mgm_istasyon` | yok | yok | MGM istasyon listesi ve günlük dosya yükleyici. Veri bu depoda yok. |
| `multilingual_pilot` | yok | var | Bounded multilingual scholarly discovery via Crossref; not a general web crawler. |
| `news_pilot` | yok | var | Read-only RSS discovery pilot; no credentials or publishing. |
| `pilot_health` | yok | var | Consolidated readiness report and persistent versioned discovery metadata. |
| `pilot_outputs` | yok | var | Render and archive pilot evidence without marking editorial checks complete. |
| `quality_pilot` | yok | var | Fail-closed audit of pilot artifacts. No claim verification or publication. |
| `staging` | yok | yok | Verisi henüz olmayan resmî kaynaklar için DuckDB staging tabloları (`config/staging_tablolari.json`). |
| `su_toprak` | yok | var | Su ve toprak katmanı (Aşama 1'in devamı): il × yıl (ya da ülke × yıl) su ve toprak göstergeleri. |
| `yem_eksik` | yok | var | Türkiye yem besin değeri eksikleri: Türkiye ölçümleri uluslararası referans tablolarla değerlendirilir. |
| `zirai_don` | yok | var | 2025 zirai don (Karar 10396) için olayla uyumlu kanıt adayları (K2). |

## MODULES.md ile kod

Metin eşleşmesi (ad geçiyor mu); açıklamanın doğruluğunu denetlemez.

MODULES.md'de adı hiç geçmeyen 25 app modülü: `article_pilot`, `benchmark_pilot`, `cli`, `comparison.draft_issues`, `continuous`, `core`, `discovery_pilot`, `engine_evolution`, `engine_readiness`, `evidence_pilot`, `extended_discovery`, `fairs`, `fulltext_pilot`, `integration`, `live_pilot`, `memory_restore`, `multilingual_pilot`, `news_pilot`, `pilot_health`, `pilot_outputs`, `pilot_pipeline`, `quality_pilot`, `visual_intelligence`, `web_pilot`, `workflow`.

Tablo satır adı app, scripts ya da config altında aynı adla bulunmayan 10 kayıt (belge başlığı, eski ad ya da başka yerdeki dosya olabilir; silinmedi): `Eksikler panosu`, `Yayın onay kapısı`, `akademik_paket`, `era5_land_saatlik`, `faostat_toplu`, `iklim_chirps`, `il_urun_pazar`, `kullanim_miktarlari`, `medas_arsiv`, `pilot_30_gun`.

## Ölçülmüş kaynak tüketimi

| Bileşen | Ölçüm |
|---|---|
| `consistency` | 22,1 sn, en yüksek bellek 1.364 MB (`consistency.run`, data e60dbeb kopyası, 305.119 eşleşme) |
| `agroengine_hesap` | çağrı başına 17 ms (`calculate`, 20 çağrı ortalaması); 81 il × 36 ürün matrisi 28,5 sn |
| `source_intake` | 52 sn (GitHub, source-intake 48707878959 adımı) |
| `comparison.match` | 545 sn ortak adımın parçası (GitHub 'Dünya–Türkiye eşleştirme ve eksik tespiti'; match, events, faostat, gaps, indicators, science, recommend, knowledge birlikte) |
| `review_queue` | 11 sn (GitHub 'İnceleme kuyruğu önizlemesi') |
| scripts/backup_verify.py (yedek doğrulama) | 0,8 sn, en yüksek bellek 209 MB (3 veritabanı, 32 tablo, 1.155.516 satır) |
| Sunucu (4 GB / 4 CPU) | döngü sonrası kullanılabilir bellek 3.037 / 3.915 MB, yük 0,09 (server-status.json, 20261211T041951Z) |
| Sunucu döngüsü adım süreleri | kaydedilmiyor: cycle.sh yalnız 'ok/FAIL ad' yazıyor; süre kaydı dondurma (14 Aralık 13.50 TSİ) sonrasına öneri |

En yüksek ölçülen bellek 1.364 MB (`consistency`); 4 GB sunucu sınırının altında. Ölçülmeyen motorlar için değer yazılmadı.
