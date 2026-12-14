# V7 Continuous Learning Core (CLC) — Aşama 1 envanteri

Tarih: 13 Aralık 2026 · Taban: `main` `9402ecd` · Yayın kapalı (`publish_enabled: false`) · Dondurma: 14 Aralık 2026 13.50 TSİ'ye kadar iş akışı ve sunucu değişikliği yok.

Bu belge V7 CLC talimatının 1. aşamasıdır: mevcut mimari, motorlar, bilgi hazineleri, iş akışları ve açık PR'ların envanteri; CLC'nin 12 işlevinin mevcut karşılıkları ve gerçek boşluklar. **Kod değişikliği yoktur.** Modül sayımları `docs/MOTOR_ENVANTERI.md`'den (`scripts/motor_envanteri.py`, 11 Aralık) alınmıştır; ikinci bir envanter üretilmedi.

## 1. İlke

CLC yeni bir motor ya da servis değildir. Mevcut modülleri ortak bir öğrenme döngüsüne bağlayan ince bir koordinasyon katmanıdır:

Keşfet → Oku → Ayrıştır → Doğrula → Karşılaştır → İşle → Kaydet → Analiz et → Eksikleri belirle → Yeniden araştır → Öğren.

Mevcut çalışan modül yeniden yazılmaz. Aynı işi yapan ikinci motor kurulmaz. Her aşama ayrı dal ve PR'dır.

## 2. Ölçülen durum

| Ölçü | Değer | Kaynak |
|---|---|---|
| app modülü | 119 (`app/` ve `app/comparison/`) | MOTOR_ENVANTERI |
| Motor kaydında (`config/engines.json`) | 33 motor: 29 aktif, 3 pilot arşivi, 1 kurulu değil | engines.json |
| Sunucu döngüsünde doğrudan çağrılan | 18 | MOTOR_ENVANTERI |
| Hiçbir otomatik çalıştırıcıya ulaşmayan modül | 24 | MOTOR_ENVANTERI |
| GitHub iş akışı | 32 | `.github/workflows/` |
| Bilgi hazinesi eksik envanteri | 10 hazine, 93 eksik (64 başlanmadı, 28 kısmi, 1 sürüyor) + 7 saha kanıt talebi | `config/bilgi_hazinesi_eksikleri.json` |
| Ortak hazine | `research.duckdb` (data dalı) + tablo başına Parquet deposu | `hazine_store`, ARSIV_DEPOLAMA |
| Araştırma yürütücüsü pilotu | 7 soru, 13 adım, hepsi tamam; brüt marj 0/7 | PR #366, ARASTIRMA_YURUTUCU |

## 3. CLC'nin 12 işlevi: mevcut karşılık ve boşluk

| # | CLC işlevi | Mevcut karşılık (kullanılacak) | Gerçek boşluk |
|---|---|---|---|
| 1 | Knowledge Gap Engine | `knowledge.inventory/queue/research_requests` (93 eksik, P0–P3 öncelik, eksikten bilim talebi); `comparison.gaps` (Türkiye eksikleri); `arastirma_yurutucu.adim_eksikler` (soru başına eksik) | Eksik envanteri elle tutuluyor. Veriden otomatik kapsam ölçümü yok (19 kategori × güncellik, doğrulanmış kayıt, çelişki). 81 il kapsam haritası yok. Araştırma pilotlarında çıkan eksikler envantere bağlanmıyor. |
| 2 | Discovery Engine | `source_discovery`, `cost_discovery`, `agtech_discovery`, `multilingual_pilot` (Crossref), `turkey_search` (SearXNG, sunucu), `sitemap_intake`, `source_intake`, `robots_gate` | Aşama 4 (`cozum_kesfi`, bkz. `docs/COZUM_KESFI.md`): sorundan çözüme keşif; 6 dil, 5 sağlayıcı (OpenAlex, Europe PMC, Crossref, DOAJ, Semantic Scholar); robots kapısı ve hız sınırlarıyla; denenen kaynaklar kuyruğa ve deneyim belleğine yazılıyor. Kalan: tablo ve PDF açık kopyaları okunmuyor; SciELO/HAL/DergiPark/AGRIS araması editör kanalında. |
| 3 | Research Engine | `arastirma_yurutucu` (13 adım), `science_fulltext`, `comparison.science`, `cause_evidence` | Eksikten üretilen görevi yürütücüye bağlayan yol yok (sorular elle yazılıyor). |
| 4 | Verification Engine | `consistency` (A1 doğrulama fabrikası), `cross_verify`, ortak kanıt sözleşmesi (`engine_registry.evidence_contract`), kanıt düzeyleri | Bağımsızlık denetimi `corroboration` içinde "iddia edilmez" düzeyinde; yeterli. Boşluk yok, bağlantı gerekiyor. |
| 5 | Contradiction Engine | `cross_verify` (çelişki tespiti), `research_synthesis`, hazine üretimindeki çelişki kararları (KZ/KT/KK) | Merkezi çelişki kuyruğu yok; çelişkiler modül başına dağınık. |
| 6 | Knowledge Update Engine | `knowledge` (sürümlü, silinmeyen, içerik özeti), `research_memory` (`intake_versions`), `hazine_store`, geri çekme (`hazine_geri_cekme.json`) | ~~V7 §9 alanlarından `valid_from/valid_until`, `next_review_at`, `confidence_score`, `previous_version_id` yok. Yeniden gözden geçirme takvimi yok.~~ **Aşama 3:** `knowledge.surumler()` / `gozden_gecirilecekler()` (türetilmiş, şema değişmedi). `confidence_score` kaynak taşımıyorsa boş. |
| 7 | Learning Memory Engine | `run_ledger` (çalışma özeti, kaynak devre kesici), `kusur_kaydi` (`defect_log`), `analysis_queue` (deneme sayısı, geri çekilme süresi), `research_memory` | ~~Araştırma yürütücüsünün `kayit.json` deneyimi kalıcı değil. Yöntem/kaynak başarı oranı ve "başarısız yöntemi tekrarlama" denetimi yok.~~ **Aşama 3:** `arastirma_kuyrugu` `kosular` + `deneyim` tabloları; `plan` kaçınılacak kaynakları verir. ~~Yürütücü raporu deneyimi henüz okumuyor.~~ **13 Aralık 2026:** `arastir(..., kuyruk=)` önce önceki deneyimi okur (`deneyim`: eksik başına kaçınılacak kaynaklar), sonra koşuyu yazar (`deneyim_kaydi`); sunucuda `derin_arastirma --kuyruk` her gün kullanır. |
| 8 | Economic Engine | `agroengine_hesap` (dekar başına maliyet = Σ fiyat × miktar), `economics` (NBD, İVO, geri ödeme, Monte Carlo), `feasibility`, `arastirma_yurutucu.adim_ekonomi` (eksik veride hesap yok) | Eksik maliyet kalemi araştırma kuyruğuna otomatik gitmiyor. |
| 9 | Turkey Adaptation Engine | `research_synthesis.turkey_screen`, `turkey_search`, `comparison.decision` (altı soru), `agtech_turkiye` | Uygulanabilirlik, ekonomik fayda ve kanıt düzeyi ayrı puanlanmıyor (tek "missing" listesi). |
| 10 | Hypothesis Engine | Kısmi: `comparison.recommend` (eksikten öneri kartı), `comparison.draft` | Yok: eksik, çelişki ve verim açığından araştırma sorusu üreten bir adım yok. |
| 11 | Quality Engine | `quality_pilot`, `engine_readiness`, `scripts/provider_eval.py` (YZ kalite), `consistency` denetimleri, `kusur_kaydi` | Motor başına görev başarı oranı tek yerde ölçülmüyor. |
| 12 | Master Orchestrator | `master_orchestrator` (kalıcı, kilitli editoryal görev çizelgesi; `BEGIN IMMEDIATE`), `arastirma_yurutucu.grafa_isle`, `analysis_queue` (pending / done / needs_editor / obsolete, geri çekilme) | V7 §16 durumlarının (Researching, Verifying, Conflict, Retry…) karşılığı yok. Araştırma görevi kuyruğu yok; `analysis_queue` yalnız model gerektiren işler içindir. |

Ek işlevler:

| V7 bölümü | Mevcut | Boşluk |
|---|---|---|
| §10 İlişki grafiği | `integration`, `agtech_evidence` (kısmi bağlar); hazine tabloları ürün/il anahtarlı | Ürün–bölge–iklim–toprak–su–maliyet bağları sorgulanabilir tek bir katmanda yok |
| §12 Motor değerlendirme | `model_router` (sağlayıcı sırası, kota), `engine_evolution` (inceleme kapılı kayıt), `provider_eval` | Görev türüne göre motor seçimi yok |
| §21 Yedekleme | `backup.yml` (haftalık, bağımsız yedek ve geri yükleme sınaması, `scripts/backup_verify.py`), PILOT_GERI_YUKLEME_SINAMASI | Üç veritabanının hepsi yedekte değil: PR #346 dondurma sonrasını bekliyor |
| §17 Sürekli çalışma | 32 iş akışı, sunucu döngüsü (18 adım), `server-sync` | 15 dk / saatlik / 3 saatlik CLC döngüleri yok; dondurma sonrası ve editör onayıyla |

## 4. Açık PR'lar ve çakışma riski

| PR | Konu | CLC ile çakışma |
|---|---|---|
| #365 | TAGEM ve AQUASTAT ayıklayıcıları, SPB standart kayıtları | Yok; CLC bu veriyi okur |
| #366 | Araştırma yürütücüsü ↔ SPB/AQUASTAT, pilot | Aynı dosya (`arastirma_yurutucu.py`). CLC araştırma bağı #366 birleştikten sonra |
| #359 | FAOSTAT geçersiz sayıları reddet | Yok |
| #357, #346, #310, #304 | Dondurma sonrası iş akışları (FAOSTAT haftalık, yedek, DeepSeek, NASA POWER) | İş akışı dosyaları: CLC dondurma bitene kadar iş akışına dokunmaz; #346 CLC'nin yedek kabul kriteri için ön koşul |

## 5. Kısıtlar (değişmez)

- Dondurma 14 Aralık 2026 13.50 TSİ'ye kadar: iş akışı, sunucu ve zamanlanmış görev değişikliği yok; ücretli iş akışı yok.
- Yayın kapalı, Wix yok, canlı siteye yazma yok.
- Tek yazar kuralı: hazineye yalnız toplayıcı iş akışları yazar. CLC aday üretir, doğrudan yazmaz.
- 4 GB RAM / 4 CPU tek sunucu; yeni servis veya veritabanı yok (DuckDB, SQLite, Parquet).
- Sunucuya bu oturumdan erişim yok. Sunucu ölçümü, 72 saatlik pilot ve systemd işleri erişim gerektirir; yapılamayan test başarılı işaretlenmez.

## 6. Aşama planı ve kabul ölçütleri

| Aşama | Kapsam (mevcut modüllere bağlanarak) | Ölçülebilir kabul |
|---|---|---|
| 1 | Bu envanter | 12 işlevin her biri için mevcut modül ve boşluk; açık PR çakışma listesi |
| 2 | Bilgi eksikliği → araştırma görevi kuyruğu: `knowledge.queue` + yürütücü eksikleri → tekil görev kaydı (V7 §5 alanları), öncelik puanı, tekrar engeli, bekleme süreli yeniden deneme; V7 §16 durumları | Eksikten görev üretilir; aynı eksik ikinci görev açmaz; başarısız görev süresi dolmadan denenmez; yeniden başlatmada görev kaldığı yerden sürer (test) |
| 3 | Araştırma deneyimi hafızası ve bilgi sürümleme: yürütücü `kayit.json` → kalıcı deneyim kaydı; `knowledge` kayıtlarına V7 §9 eksik alanları (geriye uyumlu) | Başarısız yöntem/kaynak hafızaya yazılır ve planlamada kullanılır; aynı bilgi yeni sürüm açmaz, değişen bilgi açar (test) |
| 4 | Çok dilli keşif ve belge işleme bağı | Görev başına denenmiş kaynak ve dil kaydı |
| 5 | Doğrulama ve çelişki kuyruğu | Çelişki ayrı kuyruğa gider, silinmez (test) |
| 6 | Ekonomi ve Türkiye uyarlaması | Eksik veride kesin sonuç yok; eksik kalem göreve döner |
| 7 | Araştırma sorusu üretimi | Eksik, çelişki ve verim açığından gerekçeli soru; hipotez kanıt sayılmaz |
| 8 | Motor performansına göre yönlendirme | Görev türü başına başarı oranı |
| 9 | V7 §22 pilotları (7 konu) ve regresyon | Gerçek veriyle 7 pilot |
| 10 | Kesintisiz çalışma, yedek, üretim hazırlığı | Dondurma sonrası, editör onayıyla; 72 saat (sunucu erişimi gerekir) |

V7 §22 pilot konularının mevcut soru setine karşılığı: süt maliyeti (prototip b) ve Çukurova mısır (prototip a) var. Buğday maliyeti ve dünya karşılaştırması, alternatif yem, zirai don riski, akıllı sulama yatırım getirisi ve verim açığı Aşama 9'da eklenecek.
