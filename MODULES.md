# Modüllerin proje amacına katkısı

| Modül | Katkı |
|---|---|
| research_network / source_intake / sitemap_intake | Dünya ve Türkiye kaynaklarını bulma, tarihli aday toplama |
| category_map | Konu ve site kategorisi eşleştirmesi |
| site_memory / research_memory | Önceki yazılar, mükerrer kontrolü ve araştırma hafızası |
| content_intake / corroboration | İçerik erişimi ve olası bağımsız kanıt arama; doğrulama iddiası değil. V10 B: `<article>`/`<main>` etiketi olmayan sayfalarda Trafilatura yedeği; hangi yolun kullanıldığı kayıtta (`extractor`) |
| research_scoring / review_queue | Editör önceliği ve günlük inceleme |
| policy | Sayısal kıyas ve senaryolar; V9 entegrasyonu PR B/D |
| model_draft / seo_preview | Taslak ve SEO; V9 entegrasyonu PR E. PR kontrollerinde model anahtarı verilmez (günlük ücretsiz kota main ve sunucuya kalır) ; D1: taslak issue'larında SEO önerisi (başlık uzunluğu, meta açıklaması, anahtar kelimeler AGROVOC Türkçe adlarıyla, arama niyeti, sitedeki ilgili yazılar); yapay zekâsız, siteye yazılmaz |
| knowledge | Kalıcı bilgi hazinesi (`knowledge_entries`): gelişmeler, eksikler (AGROVOC kimlikleriyle), öneri ve editör kararları, kaynak güvenilirliği, elle girilen kayıtlar; bilimsel motorun bağladığı yayınlar `research` künyesi olarak (bulgu okunmadı, kesin bilgi sayılmaz); taslak ve öneri motorları okur |
| engine_registry | Motor kaydı (`config/engines.json`: görev, girdi, kalıcı çıktı, bağımlılık, yedek yol, çalıştığı yer, kurulu olmayan teknolojiler ve eşikleri); `run_ledger`'da motor başına hazine katkısı ve kayıp, ortak kanıt sözleşmesi uyumu (`docs/EVIDENCE_CONTRACT.md`) |
| analysis_queue | Hibrit çalışma: model isteyen analizler (olay eşleştirme, bilimsel sorgu ve ilgi denetimi, taslak ve bağımsız denetim) kota ya da sağlayıcı hatasında kalıcı kuyrukta bekler, sonraki çalışmada önce denenir; tamamlanan sonuç saklanır, girdi değişmedikçe model yeniden çağrılmaz; uzun bekleyenler sistem sağlığı issue'sunda görünür |
| comparison.match | PR A: aynı konu ve ürün/hayvan için Türkiye karşılığı arama. V10 B: ürün adları AGROVOC (FAO) kavramlarının 7 dildeki adlarıyla genişletilir (`config/agrovoc_concepts.json`, `scripts/agrovoc_build.py`); raporda AGROVOC kimliği (`agrovoc`) |
| comparison.indicators | PR B: gösterge kataloğu, katı karşılaştırma, sürümlü gözlem kaydı; elle doğrulanmış ve FAOSTAT gözlemleri her çalışmada data dalı arşivine (`indicator_observations`) eklenir, eski sürümler silinmez |
| pdf_tables | V10 B: resmi PDF raporlarından Docling ile tablo çıkarımı (3 günde bir, yapay zekâsız); elle girilmiş gözlemleri doğrular, uyuşmayan ve yeni değerleri editöre sunar; sonuçlar hazinede (`indicator_verifications`) ve gösterge eksiklerinde (`pdf_check`, uyuşmazlıkta zayıf kanıt; arşivdeki değer düzeltmeleri) (`docs/PDF_TABLES.md`) |
| server_sync | Tek bilgi hazinesi: sunucu paketi (son çalışmalar, Türkiye karşılığı adayları, kaynak ölçüsü) GitHub'da yalnızca okunarak `data` dalına birleştirilir; sunucu hazineyi her döngüde `data` dalından tazeler; adaylar eksiklere kanıt olmadan eklenir; sağlık denetimi sunucuyu izler; paket gzip ile aktarılır, boyut sınırı (30 MB sıkıştırılmış) ve sunucudaki boyutla eşitlik denetlenir |
| turkey_search | V10-C (sunucu): SearXNG ile Türkçe arama; "Türkiye karşılığı bulunamadı" denen gelişmeler için olası karşılık adayları (kanıt değil, editör inceler) (`docs/SERVER_SERVICES.md`) ; sorgular gelişmeye özgü terimlerle (kısaltmalar, teknik sözlük); son 72 saatte aranan eksikler yeniden aranmaz |
| cost_discovery | Üretim maliyeti keşfi (3 günde bir, yapay zekâsız): kurum arşivlerinden rapor bağlantılarını bulur, PDF/CSV tablolarından ürün bazında maliyet kalemlerini birimiyle çıkarır (destek ve parite ayrı), hazinede `cost_observations` (aday), editör issue'su; öneri kartlarında `economics_evidence` (onaylı maliyet + güncel/tarihsel ayrı adaylar + bilimsel künyeler). Kaynaklar: TEPGE (durum-tahmin, ürün raporları), 81 il müdürlüğü (sırayla), DergiPark (OpenAlex ile), TZOB HTML adaptörü, TZYMB, istatistik.tarimorman, Kalkınma Kütüphanesi, USDA ERS, AB; TAMSİS giriş istediği için okunmaz. Erişim ve çıkarım başarısı ayrı ölçülür (`docs/COST_DISCOVERY.md`). Çukurova illeri (Adana, Mersin, Hatay) her çalışmada; TEPGE piyasa raporlarında ürün bazında "maliyet tablosu yok" kaydı; birlik/oda açıklamaları (resmî değil); TÜİK Tarım-GFE yalnız endeks; editör issue'sunda hazır `production_cost` JSON satırı; PDF tabloları ve maliyet keşfi ayrı işler, persist kısmi sonucu yazar |
| cost_source_catalog | Türkiye ekonomik veri bankası için maliyet kaynak kataloğu (`config/cost_source_catalog.json`, `docs/COST_SOURCE_CATALOG.md`): TEPGE, il müdürlükleri, Bakanlık maliyet çalışmaları, birlikler, borsalar, ziraat odaları, akademik; il kırılımı, erişim, motordaki durum; değer içermez (test), doğrulanmayan adres yazılmaz; rol: asıl kaynak / ara kaynak (resmî il çizelgesinin yerine geçmez, il kapsamına sayılmaz) / bağlam |
| comparison.faostat | FAOSTAT'tan Türkiye ve Akdeniz ülkeleri verim gözlemleri (dönüştürmeden); erişilemezse "unavailable" |
| comparison.gaps | PR C: eksik tespiti (practice_absent, indicator_behind, data_missing); kanıt, güven, Çukurova önceliği; tekil eksik kaydı; salt okunur, yayın yok ; eksiklerde AGROVOC kimlikleri |
| comparison.decision | Karar destek: altı soru (neden uygulanmıyor, çiftçi kazancı, yatırım ve geri ödeme, sorumlu kurumlar, Çukurova pilotu, belirsizlik düzeyi); kanıtsız soruya "kanıt gerekli"; sayısal olasılık uydurmaz |
| comparison.draft | PR E: hazır öneri kartından yazı brifi (bölüm planı, Türkçe SEO ifadesi, izinli olgular); editörün incelediği alıntılarla model taslağı; kaynaksız sayı, eksik bölüm, SEO ve yabancı alfabe karakteri (Çince, Kiril, Arap vb.; kaynak alıntısında aynen geçen hariç) denetimi; Türkiye bölge değerlendirmesi yalnızca kaynak varsa atıfla yapılır, yoksa "kaynak bulunamadı" yazılır (atıfsız bölge değerlendirmesi reddedilir; bölge adı geçen her cümlede ayrı [n] atfı aranır, bölümde tek atıf yetmez; 8 Aralık 2026 editör kararı); yayın yok ; editör `düzelt` kararı brife girer, taslak yeniden yazılır ve yeni issue olarak sunulur (eski issue kapanır) |
| comparison.queue_context | PR F: kuyrukta Türkiye karşılığı, ilgili eksik, öneri potansiyeli; kuyruk sonunda eksikler ve altı sorunun cevap durumu |
| comparison.weekly_gaps | PR G: kalıcı eksik kaydından (data dalı) haftalık "Türkiye eksikler raporu" issue'su; editör kapatmaları config/gap_status.json |
| comparison.recommend | PR D: eksikten öneri kartı (ne, kim, kaynaklı senaryo düşük/orta/yüksek, risk listesi, pilot, başarı ölçütü); zayıf kanıtta öneri yok; sayı uydurmaz; yayın yok ; geçmiş editör kararı (onay/ret, gerekçe) karta eklenir |
| Eksikler panosu | PR G ile tamamlandı: data dalındaki kalıcı eksik kaydı ve haftalık "Türkiye eksikler raporu" issue'su (comparison.weekly_gaps) |
| Yayın onay kapısı | Editör onayı olmadan yayın yok |

Motorlar arası veri akışı, kopukluklar ve öncelikler: `MOTOR_INTEGRATION_AUDIT.md` (7 Aralık 2026). Belgelerde barındırma sağlayıcısının adı yerine "sunucu" yazılır. Pilot sırasında birleşen değişikliklerin etkisi: `docs/PILOT_IMPACT.md`.

Bu belge işlevsel ana modül gruplarını listeler; bütün dosyaların tam envanteri değildir. Yeni modül eklendiğinde katkısı ve doğrulama durumu kaydedilir.


Dal kuralları: `docs/BRANCHING.md` (kalıcı dallar yalnızca `main` ve `data`; pilot iş akışları `main` üzerinde çalışır).

Yapay zekâ ajanlarının çalışma kuralları: `AGENTS.md`. Depo koruma kuralları: `.github/rulesets/`.

`scripts/main_guard.py` + `.github/workflows/main-guard.yml`: main/data için yumuşak koruma (uyarı issue’su).

`scripts/health_check.py` + `.github/workflows/health-check.yml`: 6 saatte bir kesintisiz çalışma denetimi; üst üste başarısız kaynak okuma, eski başarılı çalışma veya güncellenmeyen araştırma hafızasında "Sistem sağlığı uyarısı" issue'su; sorun geçince kapanır.
`tests/test_end_to_end.py`: FAOSTAT kaydından haftalık rapora kadar uçtan uca, ağsız entegrasyon testi.

`app/model_router.py`: Model yönlendirici; sağlayıcı sırası, hata/kota durumunda otomatik geçiş, günlük kota ve kullanım kaydı (`model_usage`).
`app/knowledge.py`: Kalıcı bilgi birikimi (9 tür, sürümlü, kaynak zorunlu); eksik, öneri, editör onayı ve kaynak güvenilirliği otomatik, teknoloji/politika/araştırma/maliyet/yatırım `config/knowledge_entries.json` ile. Taslak brifine `prior_knowledge` verir. Ayrıntı: `docs/KNOWLEDGE.md`.

`docs/ARCHITECTURE_V10.md`: V10 hedef mimarisi; motorlar, bugünkü modül karşılıkları, teknoloji yerleşimi ve aşama kapıları.

`app/source_discovery.py` + `.github/workflows/source-discovery.yml`: Kaynak keşif ve doğrulama (aday havuzu `config/source_candidates.json` ve kapalı kayıtlar; robots + RSS/Atom doğrulaması, kapsam raporu). Etkinleştirme yalnızca PR ile. V10 iş tanımı: `docs/V10_SPEC.md`.

`app/run_ledger.py`: Her çalışmanın tek satırlık özeti (`run_ledger` tablosu, data dalında kalıcı) ve kaynak devre kesici (3 çalışma üst üste başarısız kaynak "degraded").

`app/comparison/science.py`: Bilimsel doğrulama motoru; dünya gelişmeleri için model destekli İngilizce sorgu, OpenAlex araması, Crossref DOI ve geri çekilme denetimi; bulunan yayınlar eksiğe bağımsız bilimsel kaynak olarak eklenir (güven en çok "orta").
`app/comparison/events.py`: Çok dilli olay tekilleştirme; kural tabanlı aday çiftler (±3 gün, ortak ürün + ülke/kurum ya da başlık benzerliği), "aynı gelişme mi" kararı model yönlendiricisinden tek toplu çağrıyla; hata olursa birleştirme yapılmaz. Onaylı çiftler `gaps.practice_gaps` içinde gelişmeleri birleştirir.

Bağımsız taslak denetimi (`app/comparison/draft.py: independent_review`): taslağı yazan sağlayıcı dışındaki bir model, her iddiayı kanıta karşı denetler; sonuç ("uygun" / "düzeltilmeli" + sorunlar) taslak issue’sunda gösterilir, taslağı engellemez.

`.github/workflows/backup.yml` + `scripts/backup_verify.py`: Bağımsız yedek; data dalı arşivi haftalık GitHub Releases’a (ayrı depolama, son 8 yedek) yüklenir, indirilir, sha256 ve tablo sayılarıyla geri yükleme doğrulanır. Sunucuya geçince Restic ile ek şifreli yedek eklenecek. Şifreleme: `BACKUP_PASSPHRASE` sırrı varsa yalnızca AES-256 (gpg) şifreli paket yüklenir; geri yükleme testi paketin şifreli olduğunu ve parolayla açıldığını doğrular. Parola yalnızca GitHub Secrets'ta ve editörün kendi kasasında tutulur; kaybolursa yedek açılamaz.

`scripts/server/bootstrap.sh` + `.github/workflows/server-bootstrap.yml`: Ubuntu 24.04 sunucu kurulumu, yalnızca elle (check → harden → disable-password). Güncellemeler ve otomatik güvenlik güncellemesi, 2 GB swap, ufw (SSH portu önce açılır; 80, 443), fail2ban, Docker. Bağlantı yalnızca GitHub Secrets'taki anahtarla; şifre kapatma EVET onayı ister ve anahtarla yeniden bağlanarak doğrulanır.
`app/economics.py`: Ekonomik analiz motoru; NBD, İVO, geri ödeme, Monte Carlo ve duyarlılık; girdiler kaynaklı ve "ölçülmüş/varsayım" işaretli; `decision.py` altı soruda kullanır. Ayrıntı: `docs/ECONOMICS.md`.

`config/scenario_assumptions.json` → `economics`: ilk kaynaklı ekonomik vaka (mısırda damla sulama, eksik 6eb8f8b6d6911011); şema `economics` alanını doğrular.

`app/comparison/evidence_kinds.py`: Kanıtı dört kategoriye ayırır (olay, bilimsel, ekonomik, Türkiye); taslak brifinde `evidence_kinds` ve taslak issue'sunda "Kanıt kategorileri" bölümü. Boş kategori "kanıt gerekli" yazılır; bilimsel yayın olayı doğrulamış sayılmaz.

`app/model_router.py`: varsayılan sıra groq → gemini → openrouter → sambanova → claude (bütçeli). Ollama varsayılan sıradan çıkarıldı (bulut kredisi 402, 4 GB sunucuda yerel model yok); `MODEL_ORDER`/`MODEL_PROVIDER` ile seçilebilir.

`app/image_check.py`: Openverse görsel adayları için lisans (cc0/pdm/by/by-sa, ayrıntı kaydıyla çapraz denetim, atıf) ve bağlam doğrulaması; uygun adaylar taslak issue'sunda atıfla listelenir. İndirme ve yayın yok.

`config/golden_set.json` + `scripts/golden_eval.py`: Altın değerlendirme seti; konu sınıflandırma (20), tarım süzgeci (12) ve taslak denetimi (10) örnekleriyle regresyon ölçümü, eşik altı test kırmızı. Şema: `config/schemas/golden_set.schema.json`.

`app/comparison/editor_feedback.py`: Taslak issue'larındaki editör kararları (onay / düzelt / ret; yalnızca güvenilir yazarlar) okunur ve kalıcı hafızaya `recommendation_outcome` ve `editor_correction` olarak işlenir; sonraki taslaklar bu geçmişi görür. Yalnızca okuma (iş izni `issues: read`).

`ZERO_SPEND` (`app/model_router.py`) + `scripts/spend_audit.py` + `health-check.yml` `spend` işi: Sıfır harcama varsayılan açık: yazma ve sınıflandırma yalnızca ücretsiz modellerle; Claude yalnızca son bağımsız denetçi (yönetici rolü, günlük bütçe), Ollama bulut çağrılmaz, OpenRouter'da yalnızca ücretsiz model; arşivdeki `model_usage` her saat denetlenir, ücretlendirilebilir çağrı işi kırmızı yapar. Ayrıntı: `docs/ZERO_SPEND.md`.

`docs/PUBLISH_BRIDGE.md`: Cloudflare yayın köprüsünün sözleşmesi (yalnızca tasarım, kod yok). Açılma şartları: 7 günlük pilot, en az 5 editör onaylı taslak, yeşil harcama ve altın set denetimi, editörün açık kararı. AgroEngine yalnızca site deposuna draft PR açar; Cloudflare anahtarı tutmaz.

Tarih güveni (`app/source_intake.date_info`): saat dilimli yayın tarihi UTC gününe çevrilir ve `date_confidence: yüksek` alır; saat dilimsiz ya da yalnızca gün olan tarih `orta`. Türkiye'de gece 00–03 arası yayınlanan haberler artık 'gelecek tarihli' sayılıp atılmaz. Tarih güveni içerik sürümü sayılmaz (`research_memory.DERIVED`).

Model döndürme (`app/model_draft._rotate`): Groq, Gemini ve OpenRouter'da günlük kotası dolan, isteği büyük bulan ya da geçersiz JSON veren model çalışma boyunca atlanır ve aynı sağlayıcının sıradaki modeli denenir; Groq'ta dakikalık çıktı sınırına uyulur. Varsayılan sıra groq → openrouter; Claude yalnızca `CLAUDE_REVIEW=1` ile son denetimde. Gemini ve SambaNova geçici olarak devre dışı.

`scripts/provider_eval.py` + `provider-check.yml` `eval` işi: Yapay zekâ görev başarısı testi. Her sağlayıcı/model için Türkçe taslak, uzun metinde bilgi bulma (~25 bin karakter), bilimsel yayın seçimi, sayıları değiştirmeden özetleme; JSON oranı, ortalama süre, hata türü (günlük kota, dakikalık sınır, istek büyük, geçersiz JSON, ödeme) ve yönlendiricinin otomatik geçişi ölçülür. Ücretlendirilebilir sağlayıcılar denenmez. Sonuç iş özetinde ve `provider-eval` artefaktında.

Mistral (`app/model_draft.mistral`): ücretsiz Experiment planı, OpenAI uyumlu uç nokta; modeller sırayla denenir (`MISTRAL_PREFERRED`), varsayılan sırada Groq'tan sonra. Anahtar: `MISTRAL_API_KEY`.

İstikrar testi: `provider-check.yml` artık her gün (bağlantı + görev başarısı; zamanlanmış çalışmada sağlayıcı başına 2 model). Sonuçlar 90 gün saklanan `provider-eval-<run_id>` artefaktlarında; üretimdeki başarı oranı pilot raporunda `model_usage` üzerinden izlenir.

`scripts/server/cycle.sh` + `deploy/systemd/agroengine-cycle.{service,timer}` + `server-bootstrap.yml` `deploy`/`status`: Sunucuda 4 saatte bir araştırma döngüsü (okuma, hafıza, karşılaştırma, eksikler, bilim, öneri, bilgi, çalışma kaydı). Yetkisiz `agroengine` kullanıcısı, salt okunur sistem, yalnızca `/var/lib/agroengine` yazılabilir; yapay zekâ anahtarı yok, taslak/yayın yok, GitHub'a yazma yok. Kod commit'e sabitlenir; servis başlangıcı `service-start`, her döngü `heartbeat.json` ve `uptime.log` ile kaydedilir.

`scripts/pilot_report.py`: 14 Aralık pilot raporu; arşivden (run_ledger, model_usage, knowledge_entries, intake_versions) ölçülen değerler, altın set sonucu ve yayın köprüsü şartları. Kesintisiz çalışma `--uptime-start` (sunucuda servis başlangıcı) verilirse ondan, verilmezse `server_runs`'taki ilk kayıttan "tahmini başlangıç" etiketiyle hesaplanır; kayıt yoksa "ölçülmedi". Rapora `scripts/uptime_report.py` çıktısı eklenir. İş akışı: `.github/workflows/pilot-report.yml` (her gün 07:13 TSİ ve elle); rapor iş özetinde ve `pilot-report` artefaktında. Sunucuda servis başlayınca depo değişkeni `SERVER_SERVICE_START` girilir.

`scripts/uptime_report.py`: sunucu kesintisiz çalışma raporu (salt okunur): `server_runs` ve `server-status.json`'dan pencere başı, son döngü, döngü/başarısız sayısı, en uzun boşluk, geçerli pencere (boşluklar ≤ 5 sa ve hepsi ok olan en uzun dilim; her başarılı döngü önceki aralığı doğrular, bölümün ilk döngüsü 4 sa sayılır), 72 sa ara hedef ve 168 sa pilot hedefi (evet/hayır/ölçülmedi). GitHub tarafı (zamanlanmış ve `workflow_dispatch` çalışma sayısı, bekçinin başlattıkları) ayrı bölümde; sunucu penceresine karışmaz.

`app/schedule_limits.py`: çalışma düzeni eşikleri tek yerde: döngü 4 sa, kabul edilen boşluk 5 sa, sağlık kontrolü sessizlik sınırı 9 sa, bekçi iş akışı sınırları; `scripts/health_check.py`, `app/github_watch.py` ve `scripts/uptime_report.py` buradan okur.

`app/github_watch.py`: GitHub zamanlayıcı bekçisi (sunucuda, döngü sonunda; sunucu `status` adımı bekçi zamanlayıcısını, son sonucunu ve tetikleme anahtarının yalnızca var/yok bilgisini gösterir): son zamanlanmış kaynak okuma, eşitleme ve sağlık kontrolü çalışmalarının yaşı; gecikme kalp atışına ve `server-status.json`'a, oradan sağlık kontrolüne (`docs/SERVER_SERVICES.md`). Tazelik tüm olaylardaki son başarılı çalışmadan (kaynak okumada hafıza commit'inden) ölçülür; anahtar varsa gecikmiş iş akışı yalnızca saatlik zamanlayıcıdan (`--kick`, flock kilidi) `workflow_dispatch` ile başlatılır (iş akışı başına en çok 2 saatte bir).

`app/sample_audit.py`: Editör örneklem denetimi: haftalık 20 kayıtlık tabakalı örnek issue olarak; kapanan issue'daki Doğru/Yanlış kararları `audit_results`'a; doğruluk oranı hedef takibinde (≥%98).

`app/comparison/store.py`: Türkiye–dünya karşılaştırmalarının sürümlü kalıcı tablosu (`comparisons`): eksik kaydındaki her karşılaştırma değiştiğinde yeni sürüm, geçmiş silinmez; server-sync içinde.

`app/consistency.py`: Doğrulama fabrikası A1 "kaynakla eşleşti ve tutarlı": resmî dosyadan birebir okunan değerler (bugün TÜİK MEDAS il tabloları) iç tutarlılık testlerinden geçer: türetme ve birim bütünlüğü (MEDAS verimi üretim/alandan türetildiği için bağımsız doğrulama değil; dekar–hektar, ton–kg ve yuvarlama/aktarım hatasını sınıflar), il toplamı ≈ TÜİK ulusal tablosu (MEDAS'ta Türkiye satırı yok; ürün kapsamı eşlemesi `national_groups`; yalnız 81 il tamken uygulanır), yıldan yıla sıçrama (işaretlenir, sayılmaz). A1 hedefi kapsamdır: 81 il × 23 ürün grubu (editör onaylı liste; elma, nohut, mercimek dahil) × 2015–2025 hücre kapsamı, il ve ürün yüzdesi; kayıt sayısı bilgi amaçlı. Kalanlar `tutarlilik-incelemesi` editör issue'suna; `consistency_checks` tablosu her çalışmada yeniden hesaplanır; eşikler `config/consistency_checks.json`; server-sync içinde.

`app/cross_verify.py`: Çapraz doğrulama (doğrulama fabrikası A2): en az iki farklı KÖKENDE (config/source_provenance.json; FAO ve Eurostat ulusal kurumdan derler, TEPGE Türkiye'de TÜİK kökenli) uyuşan değer `doğrulandı`; `aktarım tutarlılığı` yalnız aynı köken ve grupta başka köken yokken (doğrulanmış sayısına girmez); bağımsız köken (USDA FAS) toleransın dışındaysa `çelişkili` (köken çifti, sapma, tolerans kayda yazılır). USDA verimi yalnız hasat alanı verimiyle kıyaslanır (FAOSTAT QCL element 5412). Hasat alanı serisi yoksa ekilen alanla kıyaslanmaz: `karşılaştırılamaz (tanım farkı)`, doğrulanmış sayılmaz. USDA PSD ve Eurostat kayıtları (`open_data_records`) dahil; tolerans varsayılan %1, USDA %5 (config/cross_verify.json); tablo her çalışmada yeniden hesaplanır; `cross_verifications` tablosu, server-sync içinde (`docs/TARGET_TRACKING.md`); yıllık hasat ürünlerinde pazarlama yılı hasat yılına eşlenir (`docs/QUALITY_GATES.md`).


`app/feasibility.py`: Ekonomik fizibilite çalışmaları: senaryo varsayımlarındaki vakalar `economics.analyze` ile çözülüp `feasibility_studies`'e sürümlü; girdiler hazinedeki maliyet verisiyle eşlenir (onaylı = kullanılabilir, aday = onay bekleyen); server-sync içinde.

`app/target_progress.py`: Vizyon hedeflerinin günlük ölçümü (`config/targets.json`): doğrulama fabrikası (8 Aralık 2026): A2 doğrulandı (bağımsız iki köken; 7 Ocak 2027 hedefi 300, toleranslar raporda), A1 kaynakla eşleşti ve tutarlı (hedef kapsam: 81 il × 23 ürün (editör onaylı) × 2015–2025 hücre, il ve ürün yüzdesi; kayıt sayısı bilgi amaçlı), aktarım tutarlılığı yalnız bağımsız köken yokken (hiçbir hedefe sayılmaz); bağımsız köken tolerans dışındaysa çelişkili; tanım farkı doğrulanmış sayılmaz; üç ayrı sayı; A1 editör incelemesindekiler ayrı satır; B türü taslaklar için son 7 günde editör onaylı taslak (haftalık kalite hedefi 10–20); aday/künye/doğrulandı/editör onaylı ayrı sayım; doğrulanmış benzersiz kayıt, aktif kaynak, yayın, maliyet ürün/il (güncel ürün aday/onaylı ayrı, yalnız tarihsel ayrı; fiyat/verim/destek/endeks maliyet sayılmaz), döngü başarısı, sözleşme, dönem-birim, mükerrer oranı; server-sync içinde data dalına (`docs/TARGET_TRACKING.md`).

`app/comparison/match.py` ürün sözlüğü: maliyet kaynaklarındaki 9 ürün eklendi (nohut, mercimek, kuru fasulye, kuru soğan, yaş çay, fındık, kayısı, şeker pancarı, yulaf); belirsiz sözcükler (dere anlamında "çay", "Fındıklı", taze fasulye) testle dışlanır.

`.github/workflows/source-intake.yml` PR kontrolü (`intake`): ağsız; şema, kategori sınıflandırıcı, kaynak/içerik okuma testleri ve sabit RSS ile duman testi (`tests/test_intake_smoke.py`, `tests/test_workflows.py`). Canlı okuma ve hazine yazımı yalnız push/schedule/workflow_dispatch'te; main push'u yalnız kaynak okumayı etkileyen dosyalarla tetiklenir.
`.github/workflows/main-guard.yml` (`scripts/main_guard.py`): yumuşak koruma denetimi; her olay ve commit kendi eşzamanlılık grubunda (denetimler birbirini iptal etmez), dal silme yalnız `main`/`data` için denetlenir, aynı tür uyarıya çift issue açılmaz (`docs/BRANCHING.md`).

`app/source_files.py`: resmî veri dosyalarında değişiklik kontrolü: koşullu istek (ETag / Last-Modified) ve SHA-256; değişmeyen dosya yeniden indirilip işlenmez, kayıtlar hazinede `source_files` tablosunda, dosyalar yerel arşivde (önbellek klasörü, özet adıyla; sunucuda kalıcı). `pdf_tables` kullanır (`--archive`, `--cache`, `--force`). TÜİK veri portalı ve SDMX servisi oturum istediği için kapalı (`config/cross_verify.json`); çapraz doğrulama izinli resmî alternatiflerle sürer: TEPGE piyasa raporlarındaki TÜİK kaynaklı verim tabloları (buğday, mısır, pamuk, soya, ayçiçeği, arpa) ve FAOSTAT 2019–2024.

`app/official_tables.py`: resmî istatistik tablolarının (editörün TÜİK veri portalından indirdiği Excel) içe aktarımı: `config/official_tables.json`'a yalnız sayı + atıf (ham dosya depoda değil), dosya SHA-256'sıyla değişiklik kontrolü (aynı dosya yeniden yazılmaz, aynı tablonun yeni sürümü eskisinin yerine geçer), tablo/satır/sütun yeri, tablonun kaynak notu; geçici (*) yıllar karşılaştırmaya girmez. İlk içe aktarım: TD 6.1_2/3/4 (tahıllar ve diğer bitkisel ürünler, sebzeler, meyveler; 2001–2025), 569 gözlem (üretim ve ekilen alan). FAOSTAT Türkiye üretim miktarı (`faostat-production.json`) ile birlikte gösterge hazinesine; çapraz doğrulamada aktarım tutarlılığı.
`app/tuik_sdmx.py`: TÜİK resmî SDMX servisi toplayıcısı (sunucuda, kullanıcının API anahtarıyla, salt okur; `config/tuik_sdmx.json`): tarımsal girdi fiyat endeksi, tarım işçisi ücretleri (faaliyete ve ile göre), tarım ürünleri üretici fiyatları, süt ürünleri. Değişmeyen akış (SHA-256) yeniden ayrıştırılmaz; ham yanıt sunucuda yerel arşivde (`/var/lib/agroengine/tuik/files`). Sunucu paketiyle GitHub'a, server-sync ile hazinede `tuik_observations` ve `tuik_flows` tablolarına (toplu birleştirme: geçici tablo + UPDATE/INSERT; 178 bin gözlemde satır satır yöntem 10 dakika sınırını aşmıştı). Bitkisel üretim akışı serviste henüz yok.

`app/robots_gate.py`: tek robots.txt kapısı (RFC 9309): 2xx kurallar, 4xx tümü serbest, 5xx/erişilemez tümü yasak, robots.txt yerine HTML sayfası tümü yasak; data.tuik.gov.tr ⇄ veriportali.tuik.gov.tr eşlemesi. source_intake, content_intake, source_discovery, cost_discovery ve comparison/tuik buradan geçer.

`app/tls.py` + `certs/intermediates.pem`: sistem kökleri + eksik zincir gönderen resmî siteler (TMO, TZOB, TOBB) için ara sertifikalar (sunucudan AIA ile alındı, sistem kökleriyle doğrulandı, SHA-256 testte denetlenir). Kısmi zincir kabul edilmez; doğrulamayı kapatan ayar depoda yasaktır (test).

`app/open_data.py` + `.github/workflows/open-data.yml`: açık resmî toplu kaynaklar (anahtarsız, salt okur): USDA PSD (Türkiye; alan, üretim, verim ve arz-talep; USDA'nın kendi tahmini, bağımsız yayıncı), Eurostat apro_cpsh1 (geo=TR), FAOSTAT toplu dosyası için haftalık HEAD. Takvim: FAO haftalık, PSD günlük, Eurostat aylık. robots kapısı, TLS, değişiklik kontrolü (`source_files.head/fetch`). Kayıtlar `open_data_records`, her çalışma `source_yield` tablosunda; son 7 günün kaynak başına yeni kayıt raporu iş özetinde; 2 gündür başarılı okuma olmayan kaynak için `veri-kaynagi-sessiz` issue (kaynak dönünce kapanır).

`app/official_tables.py` (MEDAS): TÜİK MEDAS il tabloları (Adana, Hatay, Mersin; 2004–2025; tahıllar ve diğer bitkisel ürünler, sebzeler, meyveler): ekilen/hasat alanı, üretim, verim, meyve veren/vermeyen ağaç, toplu meyvelik alanı. `import-medas` ile `datasets/official/medas_il.csv.gz` (27.348 değer, belirlenimci gzip) ve `config/medas_files.json` (dosya özeti, il, yıl); değişmeyen dosya yeniden yazılmaz. Ürün anahtarı yalnız tam adla (silaj, yeşilot, hasıl ayrı kalır). 81 il tahıl hasat alanı ve verimi (`config/cross_verify.json` → `medas_harvest`: buğday=ekmeklik+durum, arpa, mısır, çeltik) ulusal toplam olarak türetilir; köken TÜİK, seri TÜİK MEDAS. Sebze hasat alanı ve sebze verimi yoktur, türetilmez. server-sync `store-medas` ile hazinede `regional_statistics`; ardından çapraz doğrulama USDA hasat alanını yalnız bu seri ile kıyaslar. MEDAS'a otomatik bağlanılmaz: biruni.tuik.gov.tr robots.txt 503 (RFC 9309: tümü yasak) ve uygulama etkileşimli; editör indirir.

`.github/workflows/medas-monthly.yml`: her ayın 2'sinde MEDAS il tablolarının indirilmesi için `medas-aylik` etiketli issue (son içe aktarma tarihi, robots durumu, indirilecek tablolar); ay içinde kapatılan issue yeniden açılmaz.

TÜİK kararı (8 Aralık 2026): erişilebilen bütün TÜİK yolları kullanılır: SDMX servisi (`app/tuik_sdmx.py`; yapılandırılan akışlar + tarımla ilgili bütün erişilebilir akışların otomatik keşfi), portal tabloları ve MEDAS il tabloları (`app/official_tables.py`). Eski `app/comparison/tuik.py` kaldırıldı (`docs/QUALITY_GATES.md`).
