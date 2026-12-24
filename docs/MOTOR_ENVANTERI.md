# Motor envanteri (V2 §12, 11 Aralık 2026)

Bu belge `scripts/motor_envanteri.py` ile üretilir. Yeni bir kayıt sistemi kurulmadı: mevcut motor kaydı `config/engines.json` genişletildi (`module_layers`) ve kodun statik denetimi (`app.engine_registry.code_audit`) eklendi. Denetim salt okurdur, üretim döngüsünden çağrılmaz.

Katman ataması bir öneridir; editör onayı bekliyor. Katmanlar yeni servis ya da mikroservis demek değildir: mevcut modüller yalnız sınıflanır (4 GB RAM / 4 CPU tek sunucu korunur).

## Özet (ölçülen)

| Ölçü | Değer |
|---|---|
| app modülü | 227 |
| Motor kaydında olan | 28 (kayıtta 31 motor) |
| Sunucu döngüsünde doğrudan çağrılan | 69 |
| Sunucuda yüklü (doğrudan ya da içe aktarılarak) | 181 |
| GitHub iş akışında yüklü | 123 |
| Hiçbir otomatik çalıştırıcıya ulaşmayan | 23 |
| Birebir aynı gövdeli işlev grubu | 4 |
| Kayıt ile kod çelişkisi | 0 |

## Katman dağılımı

| Katman | Modül |
|---|---|
| Kaynak keşfi | 22 |
| Veri toplama | 30 |
| Veri temizleme ve doğrulama | 24 |
| Ortak bilgi hazinesi | 21 |
| Uzman araştırma motorları | 39 |
| Ortak orchestrator | 34 |
| Yapay zekâ analiz katmanı | 23 |
| Türkiye uyarlama katmanı | 7 |
| Ekonomik hesaplama | 4 |
| Raporlama ve görselleştirme | 20 |
| Saha doğrulaması ve geri bildirim | 3 |

## Modüller (katmana göre)

Sütunlar kodda yazandan çıkarılır. *Yer*: sunucu döngüsü, GitHub iş akışı ya da betik (içe aktarma dahil). *Girdi*: kodda adı geçen config dosyaları ve veritabanları. *Ağ*: kodda yazılı alan adları. *Hata*: geniş `except` sayısı (statik ipucu; kayıttaki yedek yol ayrı sütunda). *Kaynak*: yalnız ölçülmüş değer.

### Kaynak keşfi

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_discovery` | yok | sunucu GitHub betik | (adım dışı çağrı) | — | dis_kaynak_erisim, robots_gate, yanit | api.openalex.org | — | 0 | kayıtta yok | ölçülmedi | OpenAlex bibliyografik keşfi. Tam metin ve sağlayıcı siteleri indirilmez. |
| `cost_discovery` | aktif | sunucu GitHub betik | — | cost_sources.json, knowledge_entries.json, research.duckdb | comparison.match, comparison.science, consistency, dis_kaynak_erisim, knowledge … | api.openalex.org | COST_ARCHIVE, COST_CHUNK_PAGES, COST_DISCOVERY_BUDGET_S | 15 | Erişilemeyen kaynak editör issue'sunda; süre bütçesi dolarsa kalan belgeler sonraki çalışmada | ölçülmedi | Üretim maliyeti keşfi (yapay zekâ kullanmaz, yayın yok). |
| `crossref_oneki` | yok | sunucu | — | — | dis_kaynak_erisim | doi.org | — | 0 | kayıtta yok | ölçülmedi | Crossref REST API ile DOI önekine göre yayın üstverisi (ASABE: 10.13031). |
| `csiro_dap` | yok | sunucu | — | — | dis_kaynak_erisim | doi.org | — | 0 | kayıtta yok | ölçülmedi | CSIRO Data Access Portal (data.csiro.au) belgelenmiş REST API'si üzerinden veri koleksiyonu üstverisi. |
| `data_gov_au` | yok | sunucu | — | — | dis_kaynak_erisim | — | — | 0 | kayıtta yok | ölçülmedi | data.gov.au (CKAN) veri seti üstverisi. |
| `datacite_osf` | yok | sunucu | — | — | dis_kaynak_erisim, robots_gate | doi.org | — | 0 | kayıtta yok | ölçülmedi | DataCite REST API üzerinden OSF kayıtlarının üstverisi (DOI öneki 10.17605). |
| `dis_kaynak_erisim` | yok | sunucu GitHub betik | — | dis_kaynak_erisim.json | robots_gate, source_intake, tls | api.core.ac.uk, api.openalex.org, api.springernature.com … | — | 2 | kayıtta yok | ölçülmedi | Dış kaynak erişimi: ücretsiz, yasal ve robots.txt'ye uyan yollar (14 Aralık 2026). |
| `discovery_pilot` | yok | sunucu GitHub betik | — | — | — | api.crossref.org, api.openverse.org, doi.org | — | 1 | kayıtta yok | ölçülmedi | Public photo and scholarly metadata discovery; no downloads or publication. |
| `ek_kanallar` | yok | sunucu | (adım dışı çağrı) | research.duckdb | cozum_kesfi, crossref_oneki, csiro_dap, data_gov_au, datacite_osf … | doi.org | — | 1 | kayıtta yok | ölçülmedi | Ek araştırma kanalları: cevapsız kalan soruları haftada bir sekiz açık katalogda arar (yalnız üstveri, yapay z |
| `erisim_denetimi` | yok | otomatik çalıştırıcı yok | — | — | research_network, robots_gate, source_intake, tls, yanit | — | — | 3 | kayıtta yok | ölçülmedi | Erişim denetimi (V7 CLC Aşama 4.1): her kaynağı katman katman dener, başarısızlığın nerede olduğunu ayırır. |
| `extended_discovery` | yok | otomatik çalıştırıcı yok | — | — | — | api.github.com, europepmc.org, www.ebi.ac.uk | — | 1 | kayıtta yok | ölçülmedi | Read-only public scholarly and software discovery. Candidates are never installed or published. |
| `gbif_veri` | yok | sunucu | — | — | dis_kaynak_erisim | doi.org, www.gbif.org | — | 0 | kayıtta yok | ölçülmedi | GBIF (api.gbif.org) veri seti üstverisi ve sayımlar. |
| `hedef_tazeleme` | yok | sunucu betik | hedef_tazeleme | — | cost_discovery, kaynak_kesfi, robots_gate | www.tobb.org.tr, www.tzob.org.tr | — | 2 | kayıtta yok | ölçülmedi | Haftalık hedef tazeleme (editör isteği, 13 Aralık 2026): hedef listelerinin resmî kaynaklarını haftada bir yen |
| `kaynak_kesfi` | yok | sunucu GitHub betik | kaynak_kesfi, kuresel_kesif, onarim_adaylari, onarim_kesfi | kaynak_adaylari.json, kuresel_kesif.json | consistency, liste_okuyucu, research_network, robots_gate, source_intake … | — | — | 6 | kayıtta yok | ölçülmedi | Sunucuda kaynak keşfi (hedef 150/168): akışı bulunamayan kaynakların haber listesi adaylarını ölçer. |
| `multilingual_pilot` | yok | sunucu GitHub betik | — | — | dis_kaynak_erisim, discovery_pilot, robots_gate, yanit | api.crossref.org, api.openalex.org, api.semanticscholar.org … | — | 1 | kayıtta yok | ölçülmedi | Bounded multilingual scholarly discovery via Crossref; not a general web crawler. |
| `oft_arama` | yok | sunucu | — | — | dis_kaynak_erisim | www.farmtrials.com.au | — | 0 | kayıtta yok | ölçülmedi | Online Farm Trials (farmtrials.com.au) arama sayfalarından deneme üstverisi. |
| `openaire_arama` | yok | sunucu | — | — | dis_kaynak_erisim | doi.org | — | 0 | kayıtta yok | ölçülmedi | OpenAIRE eski arama ucu (api.openaire.eu/search/publications) yayın üstverisi ve sayım. |
| `rda_kayitlari` | yok | sunucu | — | — | dis_kaynak_erisim | — | — | 0 | kayıtta yok | ölçülmedi | Research Data Australia (researchdata.edu.au) kayıt üstverisi: /api/registry/records. |
| `sitemap_intake` | yok | sunucu GitHub betik | — | — | category_map, konu_kapisi, research_network | www.google.com | — | 1 | kayıtta yok | ölçülmedi | Bounded discovery of dated news entries in publisher-declared sitemaps. |
| `source_discovery` | yok | sunucu GitHub | (adım dışı çağrı) | global_sources.json, source_candidates.json | robots_gate, source_intake, yanit | — | — | 3 | kayıtta yok | ölçülmedi | Kaynak keşif ve doğrulama motoru (V10 Global Source Discovery Engine, 1. aşama). |
| `tob_belge` | yok | sunucu GitHub betik | tob_belge | — | comparison.science, comparison.science_fulltext, dis_kaynak_erisim, kaynak_kesfi, pdf_tables … | api.openalex.org, doi.org, openalex.org | — | 6 | kayıtta yok | ölçülmedi | TOB/TAGEM belge işleme (aşama 2): keşfedilen PDF'ler Docling ile okunur, Türkçe kural tabanlı alan çıkarımı ya |
| `tob_envanter` | yok | sunucu GitHub betik | tob_erisim | il_merkezleri.json, tob_kurumlari.json | kaynak_kesfi, robots_gate, source_intake, yanit | — | — | 3 | kayıtta yok | ölçülmedi | Tarım ve Orman Bakanlığı ve TAGEM kurumsal kaynak ağı: envanter, sunucuda erişim ölçümü ve erişim hafızası. |

### Veri toplama

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agris_kanali` | yok | sunucu | — | — | robots_gate, source_intake, tls | agris.fao.org | — | 2 | kayıtta yok | ölçülmedi | FAO AGRIS izinli kanalı (V7 CLC Aşama 4.1): arama yerine site haritası + kayıt sayfası. |
| `agris_pilot` | yok | sunucu | agris | agris_pilot.json, research.duckdb | agris_kanali, consistency | — | — | 2 | kayıtta yok | ölçülmedi | AGRIS haftalık pilotu: seçilmiş sağlayıcıların yeni ve güncellenen künyeleri → bilimsel araştırma kuyruğu. |
| `alt_sistem_onarim` | yok | otomatik çalıştırıcı yok | — | global_sources.json | — | openalex.org | — | 0 | kayıtta yok | ölçülmedi | Alt-sistem kaynak onarımı: otomatik teşhis, güvenli Seviye-1/2 onarım ve Seviye-3 onarım kuyruğu. |
| `api_kanallari` | yok | sunucu GitHub betik | — | — | — | api.nsf.gov, api.openalex.org, search.worldbank.org … | — | 0 | kayıtta yok | ölçülmedi | Resmî JSON API kanalları: RSS'i olmayan kurumların tarihli yayın listesi (Hedef 150/168, 13 Aralık 2026). |
| `comparison.faostat` | aktif | sunucu GitHub | faostat | — | yanit | bulks-faostat.fao.org, fenixservices.fao.org, www.fao.org | — | 2 | API → toplu dosya → 'unavailable' (boş veri 'eksik yok' sayılmaz) | ölçülmedi | FAOSTAT'tan karşılaştırılabilir gösterge gözlemleri (salt okunur). |
| `content_intake` | aktif | sunucu GitHub betik | content_intake | — | research_network, robots_gate, source_intake | — | — | 1 | HTML yolu yetersizse Trafilatura; ikisi de olmazsa kayıt 'failed' | ölçülmedi | Read-only bounded article screening. No paywall bypass or automatic evidence approval. |
| `cost_open_sources` | yok | sunucu GitHub betik | — | cost_open_sources.json, schemas/cost_open_sources.schema.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Açık ara kaynaklardan üretim maliyeti değerleri (Aşama 1): yalnız belgede literal yazan değerler. |
| `document_pages` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Read selected local PDFs one page at a time; use OCR only for empty pages. |
| `erisim_onarim` | yok | sunucu GitHub betik | — | research.duckdb | consistency, run_ledger | — | AGROENGINE_ARSIV | 1 | kayıtta yok | ölçülmedi | Erişim onarımı (V7 CLC Aşama 4.1): bir kaynak düştüğünde bilgi akışı kopmasın. |
| `fulltext_pilot` | yok | otomatik çalıştırıcı yok | — | — | extended_discovery | www.ebi.ac.uk | — | 2 | kayıtta yok | ölçülmedi | Open access JATS structure screening; no claim verification or publication. |
| `hayvancilik_hazine` | yok | sunucu GitHub betik | — | — | consistency, hayvancilik, kayit | — | — | 4 | kayıtta yok | ölçülmedi | Offline livestock archive import. Existing archive only; no publishing. |
| `istasyon_meteostat` | yok | otomatik çalıştırıcı yok | — | — | robots_gate | meteostat.net | — | 0 | kayıtta yok | ölçülmedi | Meteostat günlük istasyon dosyası. Lisans sayfası CC BY 4.0 (2026-12-09). |
| `istasyon_noaa` | yok | otomatik çalıştırıcı yok | — | il_merkezleri.json | — | noaa-global-hourly-pds.s3.amazonaws.com, registry.opendata.aws, www.ncei.noaa.gov | — | 0 | kayıtta yok | ölçülmedi | İstasyon ölçümü: NOAA Global Hourly (ISD) saatlik kayıtlarından günlük sıcaklık ve yağış, AgERA5 ile karşılaşt |
| `kaynak_nobeti` | yok | sunucu GitHub betik | kaynak_nobeti | — | liste_okuyucu | doi.org, openalex.org | — | 0 | kayıtta yok | ölçülmedi | Kaynak nöbeti: hangi kaynak gerçekten okundu, hangisi okunup bilgi vermiyor, yeni bilgi gelince hangi motor ça |
| `liste_okuyucu` | yok | sunucu GitHub betik | — | — | yanit | — | — | 1 | kayıtta yok | ölçülmedi | Liste sayfası okuyucusu (hedef 150/168): akışı ve haber site haritası olmayan yayıncılar için. |
| `mgm_istasyon` | yok | otomatik çalıştırıcı yok | — | iklim_ham_veri.json | — | — | — | 0 | kayıtta yok | ölçülmedi | MGM istasyon listesi ve günlük dosya yükleyici. Veri bu depoda yok. |
| `official_tables` | yok | sunucu GitHub betik | — | official_tables.json, research.duckdb, tuik.duckdb | consistency, pdf_tables, robots_gate, tls, tuik_sdmx | biruni.tuik.gov.tr, veriportali.tuik.gov.tr | GH_TOKEN, GITHUB_REPOSITORY | 2 | kayıtta yok | ölçülmedi | Resmî istatistik tablolarının (TÜİK veri portalı Excel dosyaları) içe aktarımı: değişiklik kontrollü, kaynaklı |
| `open_data` | yok | sunucu GitHub | acik_veri, piyasa, uyari | kuresel_1000.json | consistency, cost_discovery, kaynak_kesfi, pdf_tables, robots_gate … | api.tech.ec.europa.eu, apps.fas.usda.gov, bulks-faostat.fao.org … | GH_TOKEN, GITHUB_REPOSITORY | 7 | kayıtta yok | ölçülmedi | Açık resmî toplu kaynaklar (salt okur): USDA PSD, Eurostat apro_cpsh1 (geo=TR), FAOSTAT toplu dosya denetimi. |
| `pdf_tables` | aktif | sunucu GitHub betik | — | indicator_observations.json, pdf_sources.json | comparison.indicators, consistency, source_files | api.github.com | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 3 | Okunamayan rapor denetim issue'sunda; diğer raporlar sürer | ölçülmedi | Resmi PDF raporlarından tablo çıkarımı (Docling; yapay zekâ modeli çağırmaz, yayın yok). |
| `robots_gate` | yok | sunucu GitHub betik | — | — | — | — | — | 1 | kayıtta yok | ölçülmedi | Tek robots.txt kapısı (RFC 9309). Bütün toplayıcılar buradan geçer; dağınık robots kodu yoktur. |
| `soru_talimati` | yok | sunucu GitHub betik | (adım dışı çağrı) | sebep_sonuc.json, soru_talimati.json, research.duckdb | arastirma_dersleri, bulgu_kapisi, cozum_kesfi, knowledge, konu_kapisi … | doi.org | SORU_KOTASI | 0 | kayıtta yok | ölçülmedi | 5.000 soruluk araştırma talimatı (editör isteği, 22 Aralık 2026): geniş soru listesi, toplu arama ve hazineye  |
| `source_files` | yok | sunucu GitHub betik | — | — | consistency, tls | — | — | 0 | kayıtta yok | ölçülmedi | Resmî veri dosyaları için değişiklik kontrollü indirme ve yerel arşiv (salt okur kaynaklardan). |
| `source_intake` | aktif | sunucu GitHub betik | source_intake | — | api_kanallari, category_map, dis_kaynak_erisim, erisim_onarim, kaynak_nobeti … | raw.githubusercontent.com, www.fao.org, www.nass.usda.gov … | GITHUB_ACTIONS | 5 | Başarısız kaynak atlanır; devre kesici run_ledger'da | 52 sn (GitHub, source-intake 48707878959 adımı) | Bounded RSS/Atom discovery for registered public publishers. |
| `ticaret_aynasi` | yok | sunucu GitHub betik | — | — | — | comtradeapi.un.org, ec.europa.eu | — | 2 | kayıtta yok | ölçülmedi | Dış ticaret aynası: Türkiye'nin bildirdiği ihracat ile alıcının gümrüğünde kaydedilen ithalat (miktar, ton). |
| `tls` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | TLS bağlamı: sistem kökleri + eksik zincir gönderen resmî siteler için ara sertifika paketi (certs/intermediat |
| `tuik_sdmx` | yok | sunucu GitHub betik | tuik_sdmx | tuik_sdmx.json, research.duckdb, tuik.duckdb | consistency, tls | giris.tuik.gov.tr, nsiws.tuik.gov.tr | — | 5 | kayıtta yok | ölçülmedi | TÜİK resmî SDMX servisi toplayıcısı (sunucuda; kullanıcının kendi API anahtarıyla, salt okur). |
| `tum_kaynaklar` | yok | otomatik çalıştırıcı yok | — | — | alt_sistem_onarim, category_map, knowledge | — | — | 0 | kayıtta yok | ölçülmedi | Birleşik tüm tarım kaynakları tarama, sıkı veri sınırı ve öğrenme hattı köprüsü. |
| `veri_tazele` | yok | sunucu betik | (adım dışı çağrı) | veri_takvimi.json | yanit | — | — | 0 | kayıtta yok | ölçülmedi | Donmayan veri: depoyla gelen veri dosyalarını sunucuda tazeler, geciken veriyi bekçiye bildirir. |
| `web_pilot` | yok | otomatik çalıştırıcı yok | — | — | — | www.fao.org, www.nass.usda.gov, www.worldbank.org | — | 1 | kayıtta yok | ölçülmedi | Bounded read-only inspection of explicitly approved public institutional pages. |
| `yanit` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Dış kaynaktan gelen cevabı güvenle okur (23 Aralık 2026, yerel prova bulgusu). |

### Veri temizleme ve doğrulama

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_evidence` | yok | sunucu betik | — | — | comparison.gaps | doi.org | — | 0 | kayıtta yok | ölçülmedi | İnceleme kayıtlarının olgunluk, bağımsız kanıt ve aile kimliği kontrolleri. |
| `alan_siniflama` | yok | sunucu betik | — | alanlar.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Alan sınıflama: sisteme giren her bilgi hangi alana ait? Envanter ve talep masası aynı sınıfı kullanır. |
| `arastirma_dersleri` | yok | sunucu GitHub betik | — | arastirma_dersleri.json | cozum_kesfi | — | — | 0 | kayıtta yok | ölçülmedi | Araştırma ders kaydı — bütün araştırma motorlarının ortak kuralları. |
| `azalma_kapisi` | yok | GitHub | — | arsiv_azalma_izni.json | consistency, hazine_store | — | — | 0 | kayıtta yok | ölçülmedi | Kayıt azalması kapısı: önceki hazinedeki kaydı taşımayan arşiv `data` dalına yazılmaz. |
| `bilgi_bekcisi` | yok | sunucu | bilgi_bekcisi | — | ai_kopru, bulgu_kapisi, consistency, hafiza_raporu, knowledge … | — | — | 0 | kayıtta yok | ölçülmedi | Bilgi bekçisi: hafızadaki bilginin kendisini izler; kalite düşerse görür, güvenli olanı onarır, kalanı editöre |
| `bulgu_kapisi` | yok | sunucu GitHub betik | — | bulgu_sinavi.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Bulgu kapısı: bir cümle hafızaya bulgu olarak girmeden önce geçtiği tek süzgeç. |
| `category_map` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Single site category contract; topic routes are reviewable suggestions. |
| `comparison.events` | aktif | sunucu GitHub | events | research.duckdb | analysis_queue, comparison.gaps, comparison.match, model_router, site_memory | — | — | 0 | Model yoksa birleştirme yapılmaz; çift kuyrukta bekler | ölçülmedi | Çok dilli olay tekilleştirme: farklı dillerde ve 1–3 gün arayla yayımlanan aynı gelişmeyi birleştirir. |
| `comparison.evidence_kinds` | yok | sunucu GitHub betik | — | — | comparison.decision | — | — | 0 | kayıtta yok | ölçülmedi | Kanıtı dört kategoride ayırır: olay, bilimsel, ekonomik, Türkiye. |
| `comparison.indicators` | aktif | sunucu GitHub betik | indicators | indicators.json, research.duckdb | comparison.gaps, consistency, policy | — | — | 1 | Dosya yoksa atlanır; geçersiz gözlem yazımı durdurur | ölçülmedi | Source-bound indicator observations, append-only storage and strict comparison. |
| `comparison.match` | aktif | sunucu GitHub betik | match | agrovoc_concepts.json | category_map, consistency, site_memory | — | — | 0 | AGROVOC dosyası yoksa elle yazılmış adlar | 545 sn ortak adımın parçası (GitHub 'Dünya–Türkiye eşleştirme ve eksik tespiti'; match, events, faostat, gaps, indicators, science, recommend, knowledge birlikte) | Conservative topic + product matching over supplied evidence; no absence claims. |
| `consistency` | yok | sunucu GitHub betik | — | consistency_checks.json, official_tables.json, consistency.duckdb, research.duckdb | official_tables, pdf_tables | — | GITHUB_REPOSITORY, GITHUB_TOKEN | 16 | kayıtta yok | 22,1 sn, en yüksek bellek 1.364 MB (`consistency.run`, data e60dbeb kopyası, 305.119 eşleşme) | Doğrulama fabrikası A1: "kaynakla eşleşti ve tutarlı" (editör kararı, 8 Aralık 2026). |
| `corroboration` | aktif | sunucu GitHub | corroboration | — | site_memory | — | — | 0 | Yok; boş liste | ölçülmedi | Find possible cross-publisher corroboration, never assert independent verification. |
| `cross_verify` | yok | sunucu GitHub betik | — | cross_verify.json, source_provenance.json, research.duckdb, tuik.duckdb | consistency, official_tables, ticaret_aynasi | — | — | 1 | kayıtta yok | ölçülmedi | Çapraz doğrulama: aynı değeri birbirinden farklı yayıncılarda bulan kayıt 'doğrulandı' olur. |
| `hazine_duzen` | yok | sunucu GitHub betik | hazine_duzen | — | arastirma_dersleri, db_kilit, knowledge | — | — | 2 | kayıtta yok | ölçülmedi | Bilgi hazinesini tek tek tarar, beş motordan birine yazar, ilgisizi karantinaya alır. |
| `hazine_temizligi` | yok | sunucu GitHub | — | — | consistency, knowledge, konu_kapisi | — | — | 3 | kayıtta yok | ölçülmedi | Hazine temizliği: bilgi olmayan satır kalıcı hazinede birikmesin. |
| `image_check` | aktif | sunucu GitHub | — | — | — | api.openverse.org, creativecommons.org | — | 1 | Uyarıyla atlanır | ölçülmedi | Openverse görsel adayları: lisans ve bağlam doğrulaması. İndirme ve yayın yok. |
| `kayit` | yok | sunucu GitHub betik | — | tuik.duckdb | comparison.gaps, cross_verify, official_tables | — | — | 0 | kayıtta yok | ölçülmedi | Kayıt tanımı (docs/KAYIT_TANIMI.md; editör kararı 9 Aralık 2026). Yapay zekâ kullanmaz, yayın yok, hazineye ya |
| `konu_kapisi` | yok | sunucu GitHub betik | — | global_sources.json, konu_sinavi.json, sebep_sonuc.json | category_map, knowledge, uygulanabilirlik | — | — | 0 | kayıtta yok | ölçülmedi | Konu kapısı: tarım, hayvancılık, su ürünleri ve gıdayla ilgisi olmayan yayın hafızaya araştırma diye girmesin. |
| `kunye_okuyucu` | yok | sunucu | kunye_okuyucu | research.duckdb | bulgu_kapisi, cozum_kesfi, knowledge, konu_kapisi, multilingual_pilot | api.openalex.org, doi.org | — | 0 | kayıtta yok | ölçülmedi | Künye okuyucu: hafızada yalnız künyesi duran yayının özetini OpenAlex'ten okur, bulgusunu yazar; geri çekilen  |
| `kusur_kaydi` | aktif | sunucu GitHub betik | — | kusurlar.json, research.duckdb | — | — | — | 0 | Hata özete yazılır; çalışma özeti düşmez | ölçülmedi | Kusur ve doğrulama hazinesi (V4 §18): yeni veritabanı yok, research.duckdb içinde ekleme-yalnız `defect_log`. |
| `sekil_verisi` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Vektörel bilimsel grafiklerden veri okuma (acil düzeltme 4, 14 Aralık 2026). |
| `sinif_normal` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Türkçe/İngilizce metin normalizasyonu ve sözlük eşleştirme (ortak sınıflandırma hizmeti için). |
| `staging` | yok | otomatik çalıştırıcı yok | — | staging_tablolari.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Verisi henüz olmayan resmî kaynaklar için DuckDB staging tabloları (`config/staging_tablolari.json`). |

### Ortak bilgi hazinesi

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_records` | yok | sunucu GitHub betik | — | agtech.json | agtech_catalog, comparison.decision, comparison.gaps | — | — | 0 | kayıtta yok | ölçülmedi | Teknoloji kayıt şeması. Eksik ölçüler 'bilinmiyor' kalır; sayı uydurulmaz. |
| `analysis_queue` | aktif | sunucu GitHub betik | analysis_queue | research.duckdb | consistency | — | — | 1 | — | ölçülmedi | Bekleyen analiz kuyruğu (hibrit sistem): yapay zekâ olmadan veri toplama sürer, model isteyen işler bekler. |
| `calisma_kaydi` | yok | sunucu GitHub | — | — | consistency | — | — | 1 | kayıtta yok | ölçülmedi | Kayıpsız çalışma kaydı: her sunucu çalışmasının kaydı, hazineye yazıldığı görülene kadar sunucuda bekler. |
| `cause_evidence` | yok | sunucu | — | cause_sources.json, cause.duckdb, research.duckdb | cause_groups, cause_sources, consistency, tls | — | — | 1 | kayıtta yok | ölçülmedi | İlk parti (10 grup) kanıt kayıtları. |
| `cause_sources` | yok | sunucu | — | cause_sources.json | robots_gate, tls | — | — | 1 | kayıtta yok | ölçülmedi | Neden kaynak kataloğu. |
| `comparison.store` | yok | GitHub | — | research.duckdb | consistency | — | — | 1 | kayıtta yok | ölçülmedi | Türkiye–dünya karşılaştırmalarının kalıcı tablosu (ortak bilgi hazinesi). |
| `dongu_hafizasi` | yok | sunucu | dongu_hafizasi | research.duckdb | consistency, toplama_paketi | — | — | 2 | kayıtta yok | ölçülmedi | Döngü hafızası: sunucunun kendi çalışma kayıtları bir döngüden ötekine kaybolmaz. |
| `durum_bekcisi` | yok | sunucu | durum_bekcisi | tuik.duckdb | consistency | — | — | 2 | kayıtta yok | ölçülmedi | Durum dosyası bekçisi: motorların kalıcı hafıza dosyası bozulduysa döngü başında fark eder ve son sağlam kopya |
| `engine_registry` | yok | sunucu GitHub betik | — | engines.json | — | — | — | 2 | kayıtta yok | ölçülmedi | Motor kaydı, motor başına hazine katkısı ve ortak kanıt sözleşmesi uyumu (run_ledger bunu çağırır). |
| `hafiza` | yok | sunucu betik | — | agrovoc_hafiza.json | knowledge | — | — | 0 | kayıtta yok | ölçülmedi | Hafıza: bilgi hazinesindeki her kaydı serbest metinle çağırma (unutmayan sistem). |
| `hayvancilik` | aktif | sunucu GitHub betik | — | — | hayvancilik_akil, hayvancilik_hesap | www.fao.org | — | 0 | Kayıt yoksa pilot veri_yok döner, sayı üretilmez | ölçülmedi | Hayvancılık kayıtları. Dört arşivin türetilmiş satırları ve erişim notu. |
| `hazine_store` | yok | GitHub | — | ARŞİV.duckdb, HEDEF.duckdb | azalma_kapisi, consistency, hayvancilik_hazine, hazine_temizligi | — | — | 5 | kayıtta yok | ölçülmedi | Ortak hazine için tablo başına Parquet deposu (ARSIV_DEPOLAMA §4 A, editör kararı §6). |
| `knowledge` | aktif | sunucu GitHub betik | (adım dışı çağrı), knowledge, ogren_uret | bilgi_hazinesi_eksikleri.json, knowledge_entries.json, research.duckdb | agtech, agtech_discovery, agtech_turkiye, bulgu_kapisi, category_map … | doi.org | — | 2 | Kaynaksız kayıt reddedilir | ölçülmedi | Kalıcı bilgi birikimi: araştırma her çalışmada sıfırdan başlamasın. |
| `memory_restore` | yok | GitHub | — | research.duckdb | — | api.github.com | GH_TOKEN, GITHUB_REF_NAME, GITHUB_REPOSITORY | 0 | kayıtta yok | ölçülmedi | Restore a bounded DuckDB archive from successful same-branch CI runs. |
| `mza_snapshot` | yok | otomatik çalıştırıcı yok | — | — | consistency | — | — | 0 | kayıtta yok | ölçülmedi | Publish a validated closed archive copy for the separate MZA read service. |
| `ogrenme_defteri` | yok | sunucu betik | — | — | cozum_kesfi, hipotez_kesfi, hipotez_motoru, saha_denemesi, varsayim | — | — | 0 | kayıtta yok | ölçülmedi | Öğrenme defteri: sistemin denediği her şeyin biriken hafızası. Yeni iş taramadan değil buradan başlar (yapay z |
| `research_memory` | aktif | sunucu GitHub | research_memory | research.duckdb | consistency, site_memory | — | — | 1 | Arşiv geri yüklenemezse sürüm geçmişinden (memory_restore) | ölçülmedi | Versioned research intake archive; no automatic publication. |
| `run_ledger` | aktif | sunucu GitHub betik | run_ledger | research.duckdb | consistency, engine_registry, erisim_onarim, kusur_kaydi, research_network … | — | GITHUB_ACTIONS, GITHUB_RUN_ID | 3 | — | ölçülmedi | Her çalışma için tek özet kayıt (run ledger) ve kaynak devre kesici. |
| `server_sync` | aktif | sunucu GitHub | (adım dışı çağrı) | baseline.duckdb, research.duckdb | calisma_kaydi, consistency, research_memory, site_memory, toplama_paketi … | nsiws.tuik.gov.tr | — | 4 | Paket yoksa bildirim; sağlık denetimi sessizliği bildirir | ölçülmedi | Sunucu ↔ ortak bilgi hazinesi (tek yazar kuralı). Yapay zekâ kullanmaz, yayın yok. |
| `store` | yok | otomatik çalıştırıcı yok | — | research.duckdb | consistency | — | — | 0 | kayıtta yok | ölçülmedi | — |
| `toplama_paketi` | yok | sunucu GitHub betik | outbox_ack | — | consistency, hayvancilik_hazine | — | — | 2 | kayıtta yok | ölçülmedi | Dağıtık bilgi toplama: sunucu toplar, GitHub işler (V7 dağıtık toplama talimatı, 13 Aralık 2026). |

### Uzman araştırma motorları

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `acik_kaynak` | yok | sunucu betik | — | — | content_intake, hipotez_motoru, robots_gate, source_intake, turkey_search … | — | — | 1 | kayıtta yok | ölçülmedi | Açık dünya taraması: bir düşünceyi bugün yapan var mı, zincirin hangi halkasını yapıyor? Yalnız makalelere değ |
| `agtech` | yok | sunucu GitHub betik | (adım dışı çağrı) | il_merkezleri.json | agtech_discovery, agtech_records, agtech_turkiye, comparison.gaps, economics … | — | — | 0 | kayıtta yok | ölçülmedi | Tarımsal teknoloji araştırma katmanı. Çıktılar editör incelemesine gider. |
| `agtech_catalog` | yok | sunucu GitHub betik | (adım dışı çağrı) | — | agtech, agtech_discovery, agtech_watch | — | — | 0 | kayıtta yok | ölçülmedi | Kanıt inceleme kuyruğu ve izleme raporları. |
| `agtech_ip` | yok | sunucu betik | — | — | agtech_discovery, agtech_evidence, agtech_records, comparison.gaps, robots_gate … | doi.org | — | 0 | kayıtta yok | ölçülmedi | Patent ve açık kaynak takibi. Anahtar isteyen servis çağrılmaz. Yayın yok. |
| `agtech_watch` | yok | sunucu GitHub betik | — | — | agtech_records | — | — | 0 | kayıtta yok | ölçülmedi | Dokuz dil izleme ve dönem raporu. Haber, patent ve çalışma sürümü ayrı durur. |
| `art_arda_yil` | yok | sunucu betik | — | dusunme_yollari.json | hipotez_kesfi, kesif_motoru | — | — | 0 | kayıtta yok | ölçülmedi | Art arda gelen kötü yıl: ikinci kurak ya da sıcak yıl, tek başına gelen kötü yıldan daha mı ağırdır? Yapay zek |
| `bes_soru` | yok | otomatik çalıştırıcı yok | — | — | agtech_records, agtech_turkiye | — | — | 0 | kayıtta yok | ölçülmedi | Beş soruluk teknoloji zinciri. Kaynaklı alan yazılır; yoksa kanıt gerekli. |
| `birlesim_elegi` | yok | sunucu betik | — | gelecek_evreni.json | uygulanabilirlik | — | — | 0 | kayıtta yok | ölçülmedi | Birleşim eleği: milyonlarca ürün × iş × iş × sorun birleşimini yapay zekâsız tarar, hiç birlikte denenmemiş um |
| `bulgu_dogrulama` | yok | sunucu | (adım dışı çağrı) | research.duckdb, tuik.duckdb | consistency, kesif_motoru, knowledge, veri_tazele | doi.org | — | 0 | kayıtta yok | ölçülmedi | Bulgu doğrulama: sistemin veriden çıkardığı her bulgu, onu bulan motordan ayrı dört sınavdan geçer (yapay zekâ |
| `cause_groups` | yok | sunucu | — | cause.duckdb, consistency.duckdb | consistency, official_tables | — | — | 0 | kayıtta yok | ölçülmedi | 55 yaygın grubun kümesi ve hazine içi betimlemesi. |
| `comparison.science` | aktif | sunucu GitHub betik | science | bilim_tam_metin.json, research.duckdb | analysis_queue, arastirma_dersleri, comparison.gaps, consistency, dis_kaynak_erisim … | api.crossref.org, api.openalex.org, doi.org | — | 8 | Model yoksa başlık sorgusu; ilgi denetimi yoksa yayın eklenmez, kuyrukta bekler | ölçülmedi | Bilimsel doğrulama motoru (V10 paket 7, 1. aşama): dünya gelişmelerini hakemli yayınlarla ilişkilendirir. |
| `comparison.science_fulltext` | yok | sunucu GitHub betik | (adım dışı çağrı), science_fulltext | bilim_tam_metin.json, research.duckdb | arastirma_dersleri, consistency, knowledge, pdf_tables, robots_gate … | doi.org, europepmc.org | — | 5 | kayıtta yok | ölçülmedi | Bilimsel tam metin kanıt katmanı: Docling ile yöntem, koşul, sonuç ve sınırlılık çıkarımı (yapay zekâ yok, yay |
| `cozum_kesfi` | yok | sunucu GitHub betik | kuyruk_kesfi | kesif_terimleri.json, knowledge_entries.json | arastirma_dersleri, arastirma_kuyrugu, bulgu_kapisi, content_intake, multilingual_pilot | agris.fao.org, dergipark.org.tr, hal.science … | — | 1 | kayıtta yok | ölçülmedi | Sorundan çözüme çok dilli keşif (V7 CLC Aşama 4): bir tarım/hayvancılık sorunu için o an dünyadaki bilgiye ula |
| `document_search` | yok | otomatik çalıştırıcı yok | — | indicator_observations.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Build a read-only search index for MZA from AgroEngine's research outputs. |
| `don_takvimi` | yok | otomatik çalıştırıcı yok | — | — | ekim_dikim | agrometeorologia.it | — | 0 | kayıtta yok | ölçülmedi | Türkiye don takvimi (Karaoğlu 2014, 81 il istasyonu, 1978–2012) ve ekim tarihiyle karşılaştırma. |
| `ekim_dikim` | yok | GitHub | — | il_merkezleri.json | iklim_gostergeler | — | — | 0 | kayıtta yok | ölçülmedi | Kaynaklı ekim ve dikim takvimi. Kayıtlar 81 il adıyla durur. |
| `fairs` | yok | sunucu GitHub betik | — | fairs.json | category_map | — | — | 0 | kayıtta yok | ölçülmedi | Tarım fuarları: haber tespiti ve yaklaşan fuar takvimi. Yayın yoktur. |
| `hayvancilik_akil` | yok | sunucu GitHub betik | — | — | hayvancilik_hesap | — | — | 0 | kayıtta yok | ölçülmedi | Soru, alt soru, kanıt. Aynı köken bağımsız sayılmaz. Çelişki ve belirsizlik açık yazılır. |
| `hipotez_kesfi` | yok | sunucu betik | (adım dışı çağrı) | kesif_hipotezleri.json | art_arda_yil, kesif_motoru, konu_kesfi, ogrenme_defteri, soru_talimati … | — | — | 0 | kayıtta yok | ölçülmedi | Hipotez keşfi: keşfedilen konulardan ve eldeki veriden sınanabilir hipotez kurar, kaliteden geçirir, sırayla s |
| `iklim_et0` | yok | GitHub | — | il_merkezleri.json | — | doi.org | — | 0 | kayıtta yok | ölçülmedi | AgERA5 v2 FAO-56 referans evapotranspirasyon (ET₀): 81 il, 2015–2025, aylık ve yıllık toplamlar. |
| `iklim_gostergeler` | yok | sunucu GitHub betik | — | — | — | doi.org, www.droughtmanagement.info, www.fao.org | — | 0 | kayıtta yok | ölçülmedi | Türetilmiş iklim göstergeleri. Kaynaksız il sayısı üretmez. |
| `iklim_katmani` | yok | GitHub betik | — | consistency_checks.json, il_merkezleri.json, source_inventory.json | robots_gate | cds.climate.copernicus.eu, doi.org | CDSAPI_KEY, CDSAPI_URL | 1 | kayıtta yok | ölçülmedi | İklim katmanı (Aşama 2): 81 il × 2015–2025 günlük tarımsal iklim serisi; model/yeniden analiz türevi veridir,  |
| `iklim_thi` | yok | betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Sıcaklık-nem indeksi (THI), 81 il, aylık yaklaşım, 2015–2025. |
| `kesif_motoru` | yok | sunucu betik | (adım dışı çağrı) | — | arastirma_kuyrugu, consistency, knowledge, veri_tazele | data.tuik.gov.tr, power.larc.nasa.gov, www.chc.ucsb.edu | — | 0 | kayıtta yok | ölçülmedi | Keşif motoru: eldeki veriden, talimat beklemeden ilişki arar, sınar ve yeni araştırma sorusu üretir. |
| `konu_kesfi` | yok | sunucu betik | — | kesif_alanlari.json | knowledge | — | — | 0 | kayıtta yok | ölçülmedi | Konu keşfi: hafızadaki yayınlardan, 12 araştırma alanında kaynaklı ve tekrarsız araştırma konusu çıkarır. |
| `neden_motoru` | yok | sunucu | (adım dışı çağrı) | cause.duckdb, consistency.duckdb | cause_evidence, cause_groups, cause_sources, knowledge, resmi_kanit | — | — | 0 | kayıtta yok | ölçülmedi | Neden motoru: TÜİK verisindeki 55 toplu değişimi betimler ve kaynaklı kanıtı değerlendirir (haftada bir; ağ yo |
| `ongoru_defteri` | yok | sunucu | (adım dışı çağrı) | research.duckdb, tuik.duckdb | kesif_motoru, knowledge, veri_tazele | power.larc.nasa.gov | — | 0 | kayıtta yok | ölçülmedi | Öngörü defteri: motorun bulgusu, resmî veri yayımlanmadan yazılan ve tarihi dondurulan tahminle sınanır (editö |
| `research_network` | yok | sunucu GitHub betik | — | global_sources.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Deterministic, read-only planning and evidence intake; no implicit web or publish calls. |
| `research_synthesis` | yok | sunucu GitHub betik | — | — | visual_intelligence | — | — | 0 | kayıtta yok | ölçülmedi | Conservative comparison of structured, human-reviewed research observations. |
| `resmi_kanit` | yok | sunucu | (adım dışı çağrı) | cause_evidence.json | cause_evidence, cause_groups, robots_gate, source_files, source_intake … | — | — | 2 | kayıtta yok | ölçülmedi | Resmî belge okuyucu: nedeni bilinmeyen toplu değişimler için kanıtı sunucu kendisi arar (haftada bir; yapay ze |
| `saha_denemesi` | yok | sunucu betik | — | saha_denemeleri.json, sorunlar.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Saha denemesi: sistemin önerisi tarlada işe yarıyor mu? (editör isteği, 23 Aralık 2026) |
| `senaryo_sinama` | yok | sunucu betik | — | — | hipotez_kesfi, hipotez_motoru, kesif_motoru, ogrenme_defteri, varsayim | — | — | 0 | kayıtta yok | ölçülmedi | Senaryonun kayıt sınavı: iklim ve verim iddiası, tarlaya çıkmadan 81 ilin 2004'ten beri kayıtlarıyla sınanır ( |
| `su_toprak` | yok | sunucu GitHub | — | su_toprak.json | — | openknowledge.fao.org | — | 0 | kayıtta yok | ölçülmedi | Su ve toprak katmanı (Aşama 1'in devamı): il × yıl (ya da ülke × yıl) su ve toprak göstergeleri. |
| `uygulanabilirlik` | yok | sunucu GitHub betik | — | cross_verify.json, sebep_sonuc.json | bulgu_kapisi, comparison.draft, consistency, cozum_kesfi, multilingual_pilot … | apps.fas.usda.gov, comtradeplus.un.org, data.tuik.gov.tr … | — | 2 | kayıtta yok | ölçülmedi | Uygulanabilirlik araştırması: yöntem başka nerede işe yaradı, Türkiye'de nerede uygulanabilir? |
| `varsayim` | yok | sunucu betik | (adım dışı çağrı) | — | ai_kopru, analysis_queue, kesif_motoru, knowledge, yenilik_takibi | — | — | 0 | kayıtta yok | ölçülmedi | Varsayım motoru: fikri yapay zekâ verir, kanıtı veri motoru arar, sonuç yapay zekâya geri döner. |
| `yarinin_yeri` | yok | sunucu betik | — | — | consistency, hipotez_kesfi | — | — | 0 | kayıtta yok | ölçülmedi | Yarının yeri: bir ilin iklimi nereye gidiyor, o iklimi bugün hangi iller yaşıyor ve bu benzerlik geçmişte ürün |
| `yem_besin` | yok | sunucu GitHub | — | — | hayvancilik_hesap | dergipark.org.tr | — | 0 | kayıtta yok | ölçülmedi | Yem besin değerleri (kaynaklı) ve besin başına maliyet örnek hesabı. |
| `yem_eksik` | yok | sunucu GitHub | — | — | yem_besin | — | — | 0 | kayıtta yok | ölçülmedi | Türkiye yem besin değeri eksikleri: Türkiye ölçümleri uluslararası referans tablolarla değerlendirilir. |
| `zirai_don` | yok | otomatik çalıştırıcı yok | — | — | consistency | — | — | 0 | kayıtta yok | ölçülmedi | 2025 zirai don (Karar 10396) için olayla uyumlu kanıt adayları (K2). |

### Ortak orchestrator

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agroengine_orchestrator` | yok | sunucu GitHub | agroengine_orchestrator | hazine_sinif.json | hazine_duzen, motor_devir, motor_hatti, ortak_sinif | — | — | 3 | kayıtta yok | ölçülmedi | AgroEngine Orchestrator: beş motorun işbirliği. |
| `api` | yok | otomatik çalıştırıcı yok | — | — | core, panel_backend, panel_besleme, panel_cf_access, panel_rbac … | panel.alan | — | 0 | kayıtta yok | ölçülmedi | — |
| `arastirma_gundemi` | yok | sunucu GitHub betik | — | arastirma_gundemi.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Araştırma gündemi (config/arastirma_gundemi.json) → görev kuyruğu seçicisi. |
| `arastirma_kuyrugu` | yok | sunucu GitHub betik | kuyruk_uret | bilgi_hazinesi_eksikleri.json, sorunlar.json, research.duckdb | arastirma_gundemi, knowledge | — | BULUNAN_SORUNLAR | 1 | kayıtta yok | ölçülmedi | Araştırma görev kuyruğu (V7 CLC Aşama 2): bilgi eksikliği → tekil, öncelikli, kilitli araştırma görevi. |
| `arastirma_yurutucu` | yok | sunucu GitHub betik | — | agrovoc_concepts.json, arastirma_dersleri.json, research.duckdb | agroengine_hesap, arastirma_dersleri, arastirma_kuyrugu, comparison.science_fulltext, consistency … | biruni.tuik.gov.tr, cordis.europa.eu, data.apps.fao.org … | — | 4 | kayıtta yok | ölçülmedi | Ortak orchestrator'ın araştırma yürütücüsü (V2 §15): tek bir araştırma sorusundan 13 adım. |
| `cli` | yok | otomatik çalıştırıcı yok | — | — | core, store | — | — | 0 | kayıtta yok | ölçülmedi | — |
| `core` | yok | otomatik çalıştırıcı yok | — | research.json | — | — | — | 0 | kayıtta yok | ölçülmedi | — |
| `db_kilit` | yok | sunucu GitHub betik | — | — | consistency | — | — | 1 | kayıtta yok | ölçülmedi | Veritabanı kilit ölçümü ve tek yazıcı. |
| `derin_arastirma` | yok | sunucu | derin_arastirma | v7_gelistirme.json, research.duckdb | arastirma_yurutucu | — | — | 1 | kayıtta yok | ölçülmedi | V7 §26 derin araştırma programı: haftanın gününe göre araştırma sorularını mevcut yürütücüyle çalıştırır. |
| `eksik_dedektoru` | yok | GitHub | — | HAZINE.duckdb | arastirma_kuyrugu, kayit_kimligi, ortak_sinif | — | — | 2 | kayıtta yok | ölçülmedi | KRO 1. parça: alan bazlı eksik bilgi dedektörü (Knowledge Recovery & Research Orchestrator). |
| `engine_readiness` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Read-only engine test evidence ledger; never grants production approval. |
| `eszaman_olcu` | yok | sunucu GitHub | — | — | stres_yurutucu | — | — | 0 | kayıtta yok | ölçülmedi | Eşzamanlılık ölçümü: zaman ağırlıklı ortalama, tepe, boş slot ve kuyruk beklemesi. |
| `github_watch` | yok | sunucu | (adım dışı çağrı), github_watch | — | oz_onarim, schedule_limits, sistem_denetci | api.github.com | — | 4 | kayıtta yok | ölçülmedi | GitHub zamanlanmış iş bekçisi (sunucuda, döngü sonunda). |
| `kayit_kimligi` | yok | sunucu GitHub betik | — | sinif_sozlugu.json | ortak_sinif | — | — | 1 | kayıtta yok | ölçülmedi | Kayıt kimliği, sürüm 2: üç olayın ayrı kimlik ve ilişki kuralları (issue #511). |
| `master_orchestrator` | pilot-arşivi | sunucu GitHub betik | — | — | — | — | — | 1 | Ana zincir GitHub Actions + systemd ile yönetilir | ölçülmedi | Persistent, fail-closed editorial task graph. No live engine execution or publishing. |
| `motor_bekcisi` | yok | sunucu | motor_bekcisi | kusurlar.json, veri_takvimi.json, baseline.duckdb | ai_kopru, analysis_queue, consistency, dongu_hafizasi, hazine_temizligi … | — | — | 1 | kayıtta yok | ölçülmedi | Motor bekçisi: sistem kendi kusurunu her döngüde kendisi arar, güvenli olanı onarır, kalanını raporlar. |
| `motor_devir` | yok | sunucu GitHub | — | — | agroengine_orchestrator, db_kilit, eszaman_olcu, hazine_duzen | — | — | 0 | kayıtta yok | ölçülmedi | Beş motorun gerçek veri devri. |
| `motor_hatti` | yok | sunucu GitHub | — | — | hazine_duzen | — | — | 1 | kayıtta yok | ölçülmedi | Beş motorun kuyruğu: her kayıt tek tek, sınırlı eşzamanlılık, açık devir sözleşmesi. |
| `motor_zarfi` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Ortak motor zarfı. Ölçülmeyen alan null kalır; başarı kanıtsız yazılmaz. |
| `mza_core` | yok | otomatik çalıştırıcı yok | — | — | engine_registry, master_orchestrator | — | — | 0 | kayıtta yok | ölçülmedi | Read-only MZA supervisor foundation; reuses the existing task graph. |
| `mza_tasks` | yok | otomatik çalıştırıcı yok | — | — | master_orchestrator, mza_core | — | — | 0 | kayıtta yok | ölçülmedi | MZA research requests: durable proposal registry using existing orchestration graph. |
| `ortak_sinif` | yok | sunucu GitHub betik | — | sinif_sozlugu.json | db_kilit, hazine_duzen, kayit_kimligi, model_router, sinif_normal | — | — | 4 | kayıtta yok | ölçülmedi | Orchestrator ortak sınıflandırma hizmeti. Yeni bir uzman motor değildir. |
| `oz_onarim` | yok | sunucu betik | (adım dışı çağrı), oz_onarim | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Kendi kendini düzeltme: teşhis ve devre kesici (editör onayı, 21 Aralık 2026). |
| `patent_kanallari` | yok | sunucu | patent_kanallari | patent_kanallari.json | agtech_ip, agtech_records, robots_gate, source_intake | data.epo.org, data.uspto.gov, worldwide.espacenet.com … | — | 3 | kayıtta yok | ölçülmedi | Patent veri tabanı kanalları (V7 §14): lisans kapılı okuyucu, yalnız sunucuda. |
| `schedule_limits` | yok | sunucu betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Çalışma düzeni eşikleri tek yerde (sunucu döngüsü ve GitHub iş akışları). |
| `sinav_100` | yok | sunucu GitHub | — | — | sinav_kanit | — | — | 0 | kayıtta yok | ölçülmedi | 100 görev sınav kaydı. Puan yazmaz. |
| `sinav_kabul` | yok | sunucu GitHub | — | h.duckdb, research.duckdb | agtech_discovery, comparison.faostat, comparison.gaps, economics, engine_registry … | api.crossref.org, api.openalex.org, creativecommons.org | — | 3 | kayıtta yok | ölçülmedi | 100 görev kabul koşusu. Her görev çalışır. Çalışmayan başarı yazılmaz. |
| `sinav_kanit` | yok | sunucu GitHub | — | — | comparison.science_fulltext, cozum_kesfi, multilingual_pilot | api.example.org | — | 2 | kayıtta yok | ölçülmedi | 100 görev kataloğunun yerel kanıt ölçümü. Puan yazmaz. |
| `sistem_denetci` | yok | sunucu | — | research.json, research.duckdb | consistency, oz_onarim | — | — | 1 | kayıtta yok | ölçülmedi | AgroEngine Üst-Denetçi (Supervisor) katmanı. |
| `stres_olcu` | yok | sunucu GitHub | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Stres görevi ölçümü: motor sayımı, durum sınıfı ve boş kalmayan kimlik alanları. |
| `stres_yurutucu` | yok | sunucu GitHub | — | stres_testi.json, research.duckdb | arastirma_gundemi, arastirma_kuyrugu, consistency, eszaman_olcu, feasibility … | — | DEEPSEEK_API_KEY, MODEL_USAGE_DB | 5 | kayıtta yok | ölçülmedi | 24 saatlik sunucu testi yürütücüsü (V7, 14 Aralık 2026). Yayın yok, hazineye yazmaz. |
| `v7_dogrulama` | yok | sunucu | v7_dogrulama | agrovoc_concepts.json, v7_gelistirme.json | dis_kaynak_erisim, yanit | api.openalex.org | — | 2 | kayıtta yok | ölçülmedi | V7 sunucu doğrulaması: bulut oturumundan erişilemeyen dış kayıtları sunucuda ölçer (salt okur). |
| `vps_pr_test` | yok | GitHub | — | — | agtech_records, arastirma_yurutucu, db_kilit, ekim_dikim, eksik_dedektoru … | ornek.example | HAZINE_JSONL_DIZIN, HAZINE_JSONL_HATA, HAZINE_KOPYA | 4 | kayıtta yok | ölçülmedi | #502 için yalıtılmış VPS sınavı. Üretim dizinine yazmaz. Sayı uydurmaz. |
| `workflow` | yok | otomatik çalıştırıcı yok | — | research.duckdb | consistency, core | — | — | 2 | kayıtta yok | ölçülmedi | — |

### Yapay zekâ analiz katmanı

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `ai_kopru` | yok | sunucu GitHub betik | — | ai_paylari.json | model_draft, model_router | — | — | 1 | kayıtta yok | ölçülmedi | Motorlarla yapay zekâ arasındaki tek kapı: kim ne kadar sordu, cevabın kaçı işe yaradı, hangi hatadan ders çık |
| `arastirma_havuzu` | yok | sunucu betik | arastirma_havuzu | arastirma_havuzu.json, research.duckdb | ai_kopru, analysis_queue, arastirma_dersleri, arastirma_kuyrugu, bulgu_kapisi … | doi.org | — | 0 | kayıtta yok | ölçülmedi | Araştırma havuzu: yapay zekâ konu ister, motorlar yayın toplar, yapay zekâ okuyup nedenleriyle Türkiye için ön |
| `comparison.draft` | aktif | sunucu GitHub betik | (adım dışı çağrı) | research.duckdb | ai_kopru, analysis_queue, comparison.decision, comparison.draft_issues, comparison.evidence_kinds … | — | DRAFT_TIME_BUDGET_S | 1 | Model yoksa kuyrukta bekler | ölçülmedi | V9 PR E — Karşılaştırma, eksik ve öneri kartından Türkçe makale taslağı. |
| `cozum_uretici` | yok | sunucu betik | (adım dışı çağrı) | sorunlar.json, targets.json | ai_kopru, analysis_queue, arastirma_kuyrugu, comparison.draft, duzeltme_istegi … | — | — | 0 | kayıtta yok | ölçülmedi | Çözüm üretici: çiftçi sorununun nedenlerini ve çözümlerini üretir, bilmediğini yeniden araştırtır. |
| `deneme_masasi` | yok | sunucu betik | (adım dışı çağrı) | saha_denemeleri.json | ai_kopru, analysis_queue, comparison.draft, cozum_kesfi, hipotez_motoru … | doi.org | — | 0 | kayıtta yok | ölçülmedi | Deneme masası: sistemin kendi hipotezinden, tarlada uygulanacak küçük deneme çıkarır. |
| `duzeltme_istegi` | yok | sunucu betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Panelde "Düzeltme iste" denen otomatik yazı, editörün gerekçesiyle yeniden yazılır. |
| `editor_hafizasi` | yok | sunucu betik | — | — | yazi_suzgeci | — | — | 0 | kayıtta yok | ölçülmedi | Editör hafızası: paneldeki onay, düzeltme ve ret kararlarından öğrenir; aynı uyarı sonraki yazılarda yeniden g |
| `gelecek_motoru` | yok | sunucu betik | gelecek_motoru | gelecek_evreni.json, tuik.duckdb | ai_kopru, analysis_queue, birlesim_elegi, cozum_kesfi, deneme_masasi … | doi.org | — | 0 | kayıtta yok | ölçülmedi | Gelecek motoru: tarımın 5, 10 ve 20 yıl sonra nereye evrilebileceğini, o gün ne isteneceğini ve bugünden neyin |
| `hipotez_motoru` | yok | sunucu betik | hipotez_motoru | hipotez_evreni.json | acik_kaynak, ai_kopru, analysis_queue, arastirma_havuzu, birlesim_elegi … | — | — | 0 | kayıtta yok | ölçülmedi | Hipotez motoru: sistemin ana işi. Yapay zekâ her şeyden yeniden yeniden hipotez kurar; motor boşluğu bulur ve  |
| `kaynak_eslesme` | yok | sunucu betik | — | — | comparison.draft, cozum_kesfi, uygulanabilirlik, yenilik_takibi | — | — | 0 | kayıtta yok | ölçülmedi | Kaynak eşleşmesi: cümledeki sonuç, anılan kaynakta gerçekten o üründe ve o uygulamada mı ölçülmüş (kod denetle |
| `makale` | yok | sunucu betik | — | — | ai_kopru, analysis_queue, comparison.draft, cozum_kesfi, kaynak_eslesme … | — | — | 0 | kayıtta yok | ölçülmedi | Yazı ustası: bulgulardan akıcı Türkçe anlatı (yazar → kod süzgeci → denetçi → düzeltme). |
| `model_draft` | yok | sunucu GitHub betik | — | — | category_map, model_router | api.anthropic.com, api.deepseek.com, api.groq.com … | ANTHROPIC_API_KEY, ANTHROPIC_MODEL, DEEPSEEK_API_KEY | 2 | kayıtta yok | ölçülmedi | Opt-in model draft generation from reviewed evidence; never publishes. |
| `model_router` | aktif | sunucu GitHub betik | — | — | consistency, model_draft | — | MODEL_BREAKER_H, MODEL_KAPALI, MODEL_RETRY_WAIT_S | 0 | Sıradaki sağlayıcı; hepsi düşerse kuyruk | ölçülmedi | Model yönlendirici (LiteLLM benzeri, bağımlılıksız): sağlayıcı sırası, otomatik geçiş, günlük kota. |
| `mza_reasoning` | yok | otomatik çalıştırıcı yok | — | — | model_router | — | — | 0 | kayıtta yok | ölçülmedi | Bounded, evidence-linked synthesis using the existing model router. |
| `panel_besleme` | yok | otomatik çalıştırıcı yok | — | targets.json | arastirma_kuyrugu, comparison.draft, consistency, hafiza_raporu, makale … | — | PANEL_OTOMATIK_BESLEME | 2 | kayıtta yok | ölçülmedi | Son halka: yapay zekânın yazdığı ve denetimden geçen yazılar panelin onay kuyruğuna kendiliğinden düşer. |
| `policy` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Evidence-first analysis scaffold; no external AI calls or publication. |
| `sorun_avcisi` | yok | sunucu betik | (adım dışı çağrı) | — | ai_kopru, analysis_queue, arastirma_kuyrugu, consistency, cozum_kesfi | — | — | 0 | kayıtta yok | ölçülmedi | Sorun avcısı: Türkiye tarım ve hayvancılık haberlerinden yeni çiftçi sorunlarını bulur, araştırma listesine ek |
| `talep_masasi` | yok | sunucu betik | (adım dışı çağrı) | alanlar.json, arastirma_havuzu.json | ai_kopru, alan_siniflama, analysis_queue, arastirma_havuzu, arastirma_kuyrugu … | — | — | 0 | kayıtta yok | ölçülmedi | Talep masası: yapay zekâ bütün tabloya bakar, neyin eksik olduğunu bulur ve motorlardan iş ister. |
| `yazi_kurallari` | yok | sunucu betik | — | — | comparison.draft, cozum_kesfi, yazi_suzgeci | — | — | 0 | kayıtta yok | ölçülmedi | Yazı kuralları: editörün 44 yazılık incelemesinde yinelenen kusurlar, kod denetimi olarak. |
| `yazi_masasi` | yok | sunucu betik | (adım dışı çağrı) | — | ai_kopru, analysis_queue, cozum_kesfi, deneme_masasi, duzeltme_istegi … | doi.org | — | 1 | kayıtta yok | ölçülmedi | Yazı masası: hazinedeki araştırmalardan yayımlanabilir, bilimsel Türkçe makale. |
| `yazi_suzgeci` | yok | sunucu GitHub betik | — | ulkeler.json, yazi_suzgeci.json | comparison.draft, cozum_kesfi, uygulanabilirlik | — | — | 0 | kayıtta yok | ölçülmedi | Yazı süzgeci: panel kuyruğundaki son yazılarda yinelenen yapısal hatalar, kod denetimi olarak (editör, 23 Aral |
| `yazi_yamasi` | yok | sunucu betik | — | — | comparison.draft, cozum_kesfi, yenilik_takibi | — | — | 0 | kayıtta yok | ölçülmedi | Yazı yaması: geri dönen yazı baştan yazılmaz, yalnız kusurlu cümleleri düzelir (editör, 24 Aralık 2026). |
| `yenilik_takibi` | yok | sunucu betik | (adım dışı çağrı) | — | agtech_records, ai_kopru, analysis_queue, comparison.draft, hafiza … | api.openalex.org, doi.org | — | 1 | kayıtta yok | ölçülmedi | Yenilik takibi: bilgi hazinesindeki araştırmalardan yenilik (teknoloji/uygulama) kaydı. |

### Türkiye uyarlama katmanı

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agtech_turkiye` | yok | sunucu GitHub betik | — | scenario_assumptions.json, teknoloji_eksik.json, research.duckdb | agtech, agtech_discovery, agtech_records, comparison.science, comparison.science_fulltext … | api.openalex.org, doi.org | — | 2 | kayıtta yok | ölçülmedi | Türkiye teknoloji eksikleri araştırma modülü (yayın yok; yatırım tavsiyesi verilmez). |
| `comparison.gaps` | aktif | sunucu GitHub betik | gaps | gap_status.json, indicators.json | comparison.indicators, comparison.match, site_memory | — | — | 0 | Olay kararı yoksa olaylar ayrı kalır | ölçülmedi | V9 PR C — Türkiye eksik tespiti. Kanıt toplar, hüküm vermez; yayın yoktur. |
| `comparison.queue_context` | yok | sunucu GitHub betik | — | — | comparison.gaps, comparison.match | — | — | 0 | kayıtta yok | ölçülmedi | V9 PR F — İnceleme kuyruğuna karar destek bağlamı: Türkiye karşılığı, ilgili eksik, öneri potansiyeli. |
| `il_urun` | yok | otomatik çalıştırıcı yok | — | rehber_medas_eslesme.json | ekim_dikim | — | — | 0 | kayıtta yok | ölçülmedi | 81 il ürün listesi: TAGEM–DSİ 2017 rehberi (ürün, ETc, Kc) + TÜİK MEDAS il ekim alanı. |
| `target_progress` | yok | GitHub | — | cross_verify.json, official_tables.json, targets.json, research.duckdb, tuik.duckdb | consistency, cost_discovery, cross_verify, engine_registry, kayit … | — | — | 3 | kayıtta yok | ölçülmedi | Vizyon hedeflerinin günlük ölçümü (VISION_AND_TARGETS.md, config/targets.json). |
| `tarimsal_destek` | yok | sunucu GitHub betik | — | tarimsal_destekler.json, tepge_raporlari.json | — | — | — | 1 | kayıtta yok | ölçülmedi | Bitkisel üretim destek tutarları (TL/da), birincil kaynaktan: 8859 sayılı Karar ve değişiklikleri (Resmî Gazet |
| `turkey_search` | aktif | sunucu betik | turkey_search | turkey_search_engines.json, turkey_search_filters.json, research.duckdb | comparison.draft, comparison.gaps, consistency, multilingual_pilot, oz_onarim | doi.org | SEARXNG_URL | 5 | SearXNG yoksa adım atlanır ya da 'unavailable' (degraded). Engelli motora istek yok; aday azsa akademik API yedek | ölçülmedi | Türkiye karşılığı araması (V10-C, sunucu): SearXNG ile Türkçe meta arama. Yapay zekâ kullanmaz, yayın yok. |

### Ekonomik hesaplama

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `agroengine_hesap` | yok | sunucu GitHub betik | — | agroengine_donusumler.json, agrovoc_concepts.json | comparison.gaps, cost_open_sources, official_tables, tarimsal_destek | — | — | 4 | kayıtta yok | çağrı başına 17 ms (`calculate`, 20 çağrı ortalaması); 81 il × 36 ürün matrisi 28,5 sn | AgroEngine hesabı: dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı). |
| `economics` | yok | sunucu GitHub betik | — | — | comparison.gaps | — | — | 0 | kayıtta yok | ölçülmedi | Ekonomik analiz motoru: yatırım maliyeti, NBD (NPV), İVO (IRR), geri ödeme ve Monte Carlo belirsizlik analizi. |
| `feasibility` | yok | sunucu GitHub betik | — | scenario_assumptions.json, research.duckdb | comparison.science_fulltext, consistency, cost_discovery, economics | — | — | 0 | kayıtta yok | ölçülmedi | Ekonomik fizibilite çalışmaları: hesaplama, kalıcı kayıt ve maliyet verisiyle bağlantı. |
| `hayvancilik_hesap` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Hayvancılık hesapları. Kaynaksız katsayı koymaz. |

### Raporlama ve görselleştirme

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `auto_inventory` | yok | sunucu | auto_inventory | global_sources.json, schemas/auto_inventory.schema.json, research.duckdb, tuik.duckdb | alan_siniflama, consistency, source_inventory | — | — | 1 | kayıtta yok | ölçülmedi | Otonom giren-bilgi ve kaynak envanteri katmanı. |
| `comparison.decision` | yok | sunucu GitHub betik | — | — | comparison.gaps, economics | — | — | 0 | kayıtta yok | ölçülmedi | Karar destek: her öneri altı soruya cevap verir. Cevap kanıtla gelir; kanıt yoksa "kanıt gerekli" yazılır. |
| `comparison.draft_issues` | yok | sunucu GitHub betik | — | — | comparison.evidence_kinds, comparison.weekly_gaps | — | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 0 | kayıtta yok | ölçülmedi | Editör onayı bekleyen taslakları GitHub issue'su olarak sunar; yayın yapmaz. |
| `comparison.recommend` | aktif | sunucu GitHub betik | recommend | pilot_targets.json, scenario_assumptions.json, research.duckdb | comparison.decision, comparison.gaps, knowledge, policy | — | — | 0 | Kaynaklı varsayım yoksa senaryo 'belirlenmedi' | ölçülmedi | V9 PR D — Eksiklerden öneri kartları. Taslaktır; editör tamamlar ve onaylar. Yayın yoktur. |
| `comparison.weekly_gaps` | yok | sunucu GitHub betik | — | — | comparison.gaps, review_queue | — | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 0 | kayıtta yok | ölçülmedi | V9 PR G — Haftalık "Türkiye eksikler raporu" issue'su. Yayın yoktur. |
| `gun_izleme` | yok | sunucu | — | — | motor_sayim | — | — | 0 | kayıtta yok | ölçülmedi | Son 24 saatin birlikte izlenmesi: denetim, veri tutarlılığı ve panel kuyruğu aynı pencerede (editör isteği, 23 |
| `hafiza_raporu` | yok | sunucu | (adım dışı çağrı) | — | consistency, yanit | — | — | 0 | kayıtta yok | ölçülmedi | Hafıza raporu: sistem gerçekten yeni bilgi üretiyor mu? (editör isteği, 22 Aralık 2026) |
| `motor_sayim` | yok | sunucu | motor_sayim | — | stres_yurutucu | — | — | 0 | kayıtta yok | ölçülmedi | Döngü adımlarından 23 motorun sayımı. Ölçülmeyen çıktı `olculemedi` kalır. |
| `mza_read_api` | yok | otomatik çalıştırıcı yok | — | — | consistency, engine_registry, knowledge | — | MZA_ARCHIVE_SNAPSHOT, MZA_READ_TOKEN | 0 | kayıtta yok | ölçülmedi | Independent hardened read-only API for MZA. |
| `olgunluk` | yok | sunucu | olgunluk | saha_denemeleri.json | consistency, gun_izleme, motor_sayim, saha_denemesi, server_sync | — | — | 0 | kayıtta yok | ölçülmedi | Olgunluk karnesi: çalışan prototip ürün olmaya ne kadar yakın? (editör isteği, 23 Aralık 2026) |
| `panel_backend` | yok | otomatik çalıştırıcı yok | — | global_sources.json, research.duckdb | auto_inventory, consistency, engine_registry, knowledge, motor_sayim … | — | AGROENGINE_ARCHIVE_DIR, AGROENGINE_AUTO_INVENTORY, AGROENGINE_GLOBAL_SOURCES | 1 | kayıtta yok | ölçülmedi | Salt okunur AgroEngine panel arka ucu (Bölüm 2). |
| `panel_cf_access` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 1 | kayıtta yok | ölçülmedi | Cloudflare Access parolasız yönetici girişi (isteğe bağlı, PANEL_CF_ACCESS_ENABLED=1). |
| `panel_rbac` | yok | otomatik çalıştırıcı yok | — | — | — | — | — | 1 | kayıtta yok | ölçülmedi | AgroEngine Panel RBAC, 9 durumlu içerik iş akışı, onay kuyruğu ve değiştirilemez denetim kaydı. |
| `research_scoring` | aktif | sunucu GitHub betik | research_scoring | research.json | category_map, research_network | — | — | 0 | Yok | ölçülmedi | Transparent editorial triage, not verified economic impact or publication approval. |
| `review_queue` | aktif | sunucu GitHub betik | — | research.duckdb | category_map, comparison.queue_context, consistency, fairs, research_scoring … | api.github.com | GH_TOKEN, GITHUB_EVENT_NAME, GITHUB_REF | 0 | Issue yazılamazsa arşiv korunur | 11 sn (GitHub 'İnceleme kuyruğu önizlemesi') | Daily editorial queue. No publication. Durable history is written by persist-memory. |
| `seo_preview` | aktif | sunucu GitHub betik | — | agrovoc_concepts.json | category_map, comparison.match, site_memory | — | — | 0 | Yok (çıktısı kullanılmıyor: denetim D1) | ölçülmedi | Editorial metadata preview, not publication or search ranking assurance. |
| `site_memory` | yok | sunucu GitHub betik | — | — | category_map | www.cukurovadefteri.com | — | 0 | kayıtta yok | ölçülmedi | Read-only site inventory and conservative duplicate/series suggestions. |
| `source_inventory` | yok | sunucu | — | global_sources.json | — | — | — | 0 | kayıtta yok | ölçülmedi | Kaynak sınıflandırma envanteri (salt okunur). |
| `visual_intelligence` | yok | sunucu GitHub betik | — | — | — | — | — | 0 | kayıtta yok | ölçülmedi | Editorial visual plans and deterministic calculations; no downloading or publishing. |
| `yayin_koprusu` | yok | otomatik çalıştırıcı yok | — | — | comparison.draft, panel_rbac, yazi_suzgeci | api.github.com | — | 0 | kayıtta yok | ölçülmedi | Yayın köprüsü: panelde onaylanan yazıyı site deposuna TASLAK istek olarak gönderir (editör kararı, 23 Aralık 2 |

### Saha doğrulaması ve geri bildirim

| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `benchmark_pilot` | yok | otomatik çalıştırıcı yok | — | — | web_pilot | — | — | 1 | kayıtta yok | ölçülmedi | Repeatable local extraction benchmark; never grants engine approval. |
| `comparison.editor_feedback` | aktif | sunucu GitHub betik | — | — | knowledge, review_queue | — | GH_TOKEN, GITHUB_REPOSITORY | 0 | Okunamazsa uyarı; çalışma sürer | ölçülmedi | Editör geri bildirimi: taslak issue'larındaki onay, düzeltme ve ret yorumları kalıcı hafızaya döner. |
| `sample_audit` | yok | GitHub | — | indicators.json, research.duckdb | comparison.gaps, consistency, cross_verify | api.crossref.org, api.github.com, archive.org | GITHUB_REPOSITORY, GITHUB_TOKEN | 1 | kayıtta yok | ölçülmedi | Editör örneklem denetimi (bilimsel doğruluk ölçümü). |

## Kayıt ile kod karşılaştırması

- Çelişki yok.
- Bilgi: seo_preview: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: pdf_tables: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: cost_discovery: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: editor_feedback: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: image_check: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: review_queue: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)
- Bilgi: hayvancilik: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)

Çalıştığı hâlde motor kaydında olmayan 74 modül: `agris_pilot`, `agroengine_orchestrator`, `agtech`, `agtech_catalog`, `agtech_discovery`, `arastirma_havuzu`, `arastirma_kuyrugu`, `auto_inventory`, `bilgi_bekcisi`, `bulgu_dogrulama`, `category_map`, `comparison.draft_issues`, `comparison.science_fulltext`, `comparison.store`, `comparison.weekly_gaps`, `consistency`, `cozum_kesfi`, `cozum_uretici`, `cross_verify`, `deneme_masasi`, `derin_arastirma`, `dongu_hafizasi`, `durum_bekcisi`, `ek_kanallar`, `erisim_onarim`, `feasibility`, `gelecek_motoru`, `github_watch`, `hafiza_raporu`, `hayvancilik_hazine`, `hazine_duzen`, `hazine_store`, `hedef_tazeleme`, `hipotez_kesfi`, `hipotez_motoru`, `iklim_et0`, `iklim_katmani`, `kaynak_kesfi`, `kaynak_nobeti`, `kesif_motoru`, `kunye_okuyucu`, `memory_restore`, `model_draft`, `motor_bekcisi`, `motor_sayim`, `neden_motoru`, `official_tables`, `olgunluk`, `ongoru_defteri`, `open_data`, `oz_onarim`, `patent_kanallari`, `resmi_kanit`, `robots_gate`, `sample_audit`, `site_memory`, `sitemap_intake`, `soru_talimati`, `sorun_avcisi`, `source_discovery`, `source_files`, `talep_masasi`, `target_progress`, `tls`, `tob_belge`, `tob_envanter`, `toplama_paketi`, `tuik_sdmx`, `v7_dogrulama`, `varsayim`, `veri_tazele`, `vps_pr_test`, `yazi_masasi`, `yenilik_takibi`. Kayda eklenmeleri için rol, kalıcı çıktı ve yedek yol modül sahibinin onayıyla yazılmalı; bu belge uydurmaz.

## Aynı işi yapan kod

Birebir aynı gövdeli işlevler (AST karşılaştırması):

- `arastirma_yurutucu._sha`, `iklim_et0.sha256_file`, `istasyon_noaa.sha256_file`
- `crossref_oneki._istemci`, `csiro_dap._istemci`, `data_gov_au._istemci`, `gbif_veri._istemci`, `oft_arama._istemci`, `openaire_arama._istemci`, `rda_kayitlari._istemci`
- `csiro_dap._duz`, `data_gov_au._duz`, `gbif_veri._duz`, `openaire_arama._duz`, `rda_kayitlari._duz`
- `iklim_katmani.sha256_file`, `su_toprak.sha256_file`

Öneri: dört modüldeki `sha256_file` tek yardımcıya taşınabilir; çalışan kod gerekçesiz yeniden yazılmadı.

## Otomatik çalıştırıcısı olmayan modüller

Sunucu döngüsü, GitHub iş akışı, betik ya da başka bir modül tarafından çağrılmayanlar. Bir kısmı elle çalıştırılan komut satırı araçlarıdır (`python -m app.…`); bir kısmı kayıtta `pilot-arşivi` durumundadır. Silinmedi.

| Modül | Kayıt | Komut satırı | Görev |
|---|---|---|---|
| `api` | yok | yok | — |
| `benchmark_pilot` | yok | var | Repeatable local extraction benchmark; never grants engine approval. |
| `bes_soru` | yok | var | Beş soruluk teknoloji zinciri. Kaynaklı alan yazılır; yoksa kanıt gerekli. |
| `cli` | yok | var | — |
| `document_pages` | yok | var | Read selected local PDFs one page at a time; use OCR only for empty pages. |
| `document_search` | yok | var | Build a read-only search index for MZA from AgroEngine's research outputs. |
| `don_takvimi` | yok | var | Türkiye don takvimi (Karaoğlu 2014, 81 il istasyonu, 1978–2012) ve ekim tarihiyle karşılaştırma. |
| `engine_readiness` | yok | var | Read-only engine test evidence ledger; never grants production approval. |
| `erisim_denetimi` | yok | var | Erişim denetimi (V7 CLC Aşama 4.1): her kaynağı katman katman dener, başarısızlığın nerede olduğunu ayırır. |
| `fulltext_pilot` | yok | var | Open access JATS structure screening; no claim verification or publication. |
| `il_urun` | yok | var | 81 il ürün listesi: TAGEM–DSİ 2017 rehberi (ürün, ETc, Kc) + TÜİK MEDAS il ekim alanı. |
| `istasyon_meteostat` | yok | var | Meteostat günlük istasyon dosyası. Lisans sayfası CC BY 4.0 (2026-12-09). |
| `istasyon_noaa` | yok | var | İstasyon ölçümü: NOAA Global Hourly (ISD) saatlik kayıtlarından günlük sıcaklık ve yağış, AgERA5 ile karşılaşt |
| `mgm_istasyon` | yok | yok | MGM istasyon listesi ve günlük dosya yükleyici. Veri bu depoda yok. |
| `motor_zarfi` | yok | yok | Ortak motor zarfı. Ölçülmeyen alan null kalır; başarı kanıtsız yazılmaz. |
| `mza_read_api` | yok | yok | Independent hardened read-only API for MZA. |
| `mza_reasoning` | yok | yok | Bounded, evidence-linked synthesis using the existing model router. |
| `mza_snapshot` | yok | var | Publish a validated closed archive copy for the separate MZA read service. |
| `mza_tasks` | yok | yok | MZA research requests: durable proposal registry using existing orchestration graph. |
| `staging` | yok | yok | Verisi henüz olmayan resmî kaynaklar için DuckDB staging tabloları (`config/staging_tablolari.json`). |
| `tum_kaynaklar` | yok | yok | Birleşik tüm tarım kaynakları tarama, sıkı veri sınırı ve öğrenme hattı köprüsü. |
| `yayin_koprusu` | yok | var | Yayın köprüsü: panelde onaylanan yazıyı site deposuna TASLAK istek olarak gönderir (editör kararı, 23 Aralık 2 |
| `zirai_don` | yok | var | 2025 zirai don (Karar 10396) için olayla uyumlu kanıt adayları (K2). |

## MODULES.md ile kod

Metin eşleşmesi (ad geçiyor mu); açıklamanın doğruluğunu denetlemez.

MODULES.md'de adı hiç geçmeyen 12 app modülü: `document_pages`, `document_search`, `eksik_dedektoru`, `kayit_kimligi`, `mza_core`, `mza_reasoning`, `mza_snapshot`, `mza_tasks`, `ortak_sinif`, `sekil_verisi`, `sinav_kanit`, `sinif_normal`.

Tablo satır adı app modülü olmayan ve scripts, config, docs, tests, datasets altında hiçbir dosya adında geçmeyen 5 kayıt (belge başlığı, eski ad ya da başka yerdeki dosya olabilir; silinmedi): `Eksikler panosu`, `Yayın onay kapısı`, `era5_land_saatlik`, `iklim_chirps`, `server_sync tablo aktarımı`.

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
