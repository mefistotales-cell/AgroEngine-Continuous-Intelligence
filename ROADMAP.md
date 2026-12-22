# Amaç
**Sistemin amacı (22 Aralık 2026): [docs/AMAC.md](docs/AMAC.md).** Türkiye tarım ve hayvancılıkta dünyanın neresinde, neden ilerisinde değil ve ne yapılırsa ilerler?

Çukurova Defteri bir haber sitesi değil, **tarımsal araştırma ve karar destek platformudur**. Her öneri altı soruyu cevaplar: Hangi sorunu, hangi nedeni çözüyor? Türkiye'de neden uygulanmıyor? Çiftçiye ne kazandırabilir? Hangi kurumlar sorumluluk almalı? Türkiye'nin hangi bölgesinde, nasıl denenebilir? Başarısız olma ihtimali nedir?

Dünya ve Türkiye tarım/hayvancılık haberlerini sunmak; dünyadaki uygulamaları Türkiye ile karşılaştırmak; Türkiye'deki eksikleri görünür kılmak ve uygulanabilir, kanıta dayalı öneriler geliştirmek. Her modül bu amaca hangi adımda katkı verdiğini MODULES.md'de belirtir.

**Uzun vadeli yön:** `VISION_AND_TARGETS.md` (Vizyon ve stratejik hedefler 2027–2029, 7 Aralık 2026) ve teknik karşılığı `MASTER_INFRASTRUCTURE_ROADMAP.md`. Hedeflerin günlük ölçümü: `docs/TARGET_TRACKING.md` (data dalında `archive/TARGET_PROGRESS.md`). Yol haritasındaki her adım bu hedeflere hangi ölçülebilir katkıyı verdiğini belirtir; hedefler gerekçesiz değiştirilmez, gerçekleşmeyen iş tamamlanmış gösterilmez.

# V9 — Dünya–Türkiye karşılaştırma katmanı
Mevcut modüller korunur. Her adım ayrı küçük PR, test ve editör denetimi gerektirir.

| PR | Kapsam | Durum |
|---|---|---|
| A | Aynı konu ve ürün/hayvan üzerinden Türkiye eşleştirmesi; site arşivi, Türkiye kaynakları, önceki yazılar | Birleştirildi (#11) |
| B | config/indicators.json; birim, Türkiye/dünya kaynakları, sıklık; data dalında dönem/kaynak/yöntem; policy.compare ile uyumsuz ölçüleri reddet | Tamamlandı (data dalı yazımı ilk main çalışmasında doğrulanır) |
| C | Uygulama yokluğu, karşılaştırılabilir gösterge farkı, veri boşluğu; kanıt, güven, üretici grubu, Çukurova önceliği | Tamamlandı |
| D | Sorumlu, maliyet aralığı, policy.scenario düşük/orta/yüksek, risk, karşı görüş, pilot ve başarı ölçütü; varsayım etiketi | Tamamlandı |
| E | model_draft: karşılaştırma, eksik, öneri, Türkçe SEO başlığı; editör kapısı; altı karar sorusu | Tamamlandı |
| F | Kuyruk: Türkiye karşılığı, eksik, öneri potansiyeli; katkı önceliği | Tamamlandı |
| G | data dalında tekil eksik kaydı, yeni kanıtla güncelleme, çözüldüyse kapatma; haftalık en çok kanıtlı 10 eksik issue | Tamamlandı |

## Yazı türleri
- Dünyadan: dünya haberi + Türkiye'de durum ne?
- Sorunlar: Türkiye sorunu + dünyada nasıl çözüldü?
- Yapılması gerekenler: eksik → öneri → pilot planı.
- Araştırma: konu dizisi (pestisit, girdi maliyeti, sulama).

## Doğruluk kapıları
Kaynaklı sayı; aynı birim/dönem/yöntem yoksa karşılaştırılamaz. Her öneride iki bağımsız kaynak alan adı; tek alan adı zayıf kanıt. Eşleşme bulunmaması Türkiye'de uygulamanın bulunmadığını kanıtlamaz. Uçtan uca test: dünya haberi → Türkiye eşleşmesi → eksik → öneri → taslak → editör onayında durma. Otomatik yayın kapalı.

# V10 — Motorlu mimari (V9 üzerine)
Hedef çatı ve teknoloji yerleşimi: `docs/ARCHITECTURE_V10.md`. Sıra: A (çalışan sistem: mevcut parçaların bağlanması ve main üzerinde doğrulama) → B (ücretsiz API ve kütüphanelerle güçlendirme) → C (sunucu gerektiren ölçekleme). Her aşama bir önceki gerçek verilerle doğrulanmadan başlamaz. İstisna: B, 7 Aralık'ta editör kararıyla kapı ölçümünden önce başlatıldı (bilimsel keşif çalışıyor; Trafilatura bağlandı).

## Hibrit çalışma (7 Aralık 2026)
Yapay zekâ olmadan veri toplama ve analiz sürer; model isteyen analizler kalıcı kuyrukta bekler ve sağlayıcı dönünce tamamlanır (`docs/ANALYSIS_QUEUE.md`). AGROVOC (kavram sınıflandırma) ve Docling (PDF tablo çıkarımı, 3 günde bir) bağlandı. V10-C başladı (7 Aralık, editör kararı): SearXNG (yalnızca sunucu içi) ve Türkiye karşılığı araması, Scrapy kurulumu (`docs/SERVER_SERVICES.md`). Sıradaki: Scrapy ile okunamayan kaynakların sistematik taranması. Restic (sunucu arşivi yedeği) editör kararıyla proje sonuna ertelendi (7 Aralık); yedek GitHub'da kalır: `data` dalı ve haftalık şifreli GitHub Releases yedeği (`backup.yml`).

## V10 tamamlanma şartı: motorlar arası uyum (7 Aralık 2026)
Motorların tek başına çalışması yeterli değildir; birbirlerinin ürettiği bilgiyi kullanmaları ve ortak bilgi hazinesini büyütmeleri V10'un zorunlu parçasıdır (ayrı sürüm yok). Denetim: `MOTOR_INTEGRATION_AUDIT.md` (2 kritik, 4 yüksek, 7 orta, 3 düşük kopukluk). Kapatma sırası 14 Aralık pilot değerlendirmesinden sonra, her biri ayrı PR ve gerçek veri testiyle: sunucu çıktılarının tek hazineye bağlanması → editör düzeltmesinin geri dönmesi → ortak kanıt sözleşmesi → Docling doğrulamasının gösterge kaydına işlenmesi → bilgi hazinesinin tüm motorlara açılması → run_ledger üzerinden motor kaydı ve katkı ölçümü. Yeni Event Bus kurulmaz; DuckDB ve kalıcı kuyruk kullanılır.

## Editör kararları (7 Aralık 2026)
- **D1:** SEO motoru kaldırılmaz; taslak issue'larına bağlanır (başlık, meta açıklaması, anahtar kelime, arama niyeti, ilgili içerik). Canlı siteye yazılmaz.
- **D3:** 14 Aralık pilot değerlendirmesinden sonra sunucu birincil araştırma merkezi olur; GitHub kontrollü yedek kalır; aynı kaynaklar iki kez okunmaz.
- **O2:** Üretim maliyeti kurum arşivlerinden otomatik keşfedilir (`docs/COST_DISCOVERY.md`); bilimsel ve ekonomik motor öneri kartında ortak kanıtı kullanır.
- **O2 genişletme:** 81 il müdürlüğü (sırayla), TEPGE ürün raporları, DergiPark (OpenAlex), TZOB HTML, TZYMB, istatistik.tarimorman, Kalkınma Kütüphanesi; TAMSİS giriş istediği için okunmaz. Güncel/tarihsel ayrımı ve erişim/çıkarım başarısı ayrı ölçülür. Ürün sözlüğüne nohut, mercimek, kuru fasulye, kuru soğan, yaş çay, fındık, kayısı, şeker pancarı ve yulaf eklendi (AGROVOC karşılıkları bir sonraki `agrovoc_build` çalışmasında).

# Neden araştırması (8 Aralık 2026)
Sıçrama gruplarının kaynaklı açıklaması. Bağlayıcı kararlar `docs/NEDEN_PLANI.md` bölüm 9. Çalışma notu: `docs/NEDEN_ARASTIRMASI.md`. Sıralama girdisi: `docs/neden/55_yaygin_gruplar_siralama.csv`.

| Dilim | Kapsam | Durum |
|---|---|---|
| N1 | Kaynak kataloğu, şema, elle erişim komutu | katalog var |
| N2 | Olay kümesi ve hazine içi gözlem (`cause.duckdb`) | gözlem var; neden cümlesi yok |
| N3 | İlk parti kanıt kayıtları | 10 grup; açıklandı yok |
| N4 | İklim özeti (MGM, NASA POWER) ve ayrı iş akışı | yok |
| N5 | Aday kaynak ve alıntı | yok |
| N6 | neden-incelemesi raporu | yok |
| N7 | Sonraki partiler | yok |

# İklim katmanı, sonraki dilim (9 Aralık 2026)

Kod ve belge var; tam dönem verisi bu ortamda üretilmedi.

- ERA5-Land toprak nemi ve sıcaklığı: indirme ve il toplama kodu, elle başlayan iş akışı. 2015–2025 indirilmedi (CDS anahtarı bu ortamda yok).
- AgERA5 ET₀ 1981–2014: mevcut yıl betiği bu yılları kabul eder; ayrı elle iş akışı. SPEI için gerekli arşiv henüz yok.
- ETc, SPI, SPEI ve toprak su dengesi fonksiyon olarak durur. Ekim katmanı 81 il adıyladır (`docs/EKIM_DIKIM_TAKVIMI.md`). Pencereler ay aralığı olduğu için il ETc dizisi yazılmaz. 30 yıllık seri tamam değil.
- MGM dilekçesi taslak. Gönderilmedi. Ham dosya izinsiz depoya girmez.
- Açık istasyon alternatifi olarak Meteostat kapsam sayımı alındı. OGIMET ve OSCAR otomatik erişime kapalı. CLIMWAT Windows kurulum paketidir (`docs/CLIMWAT.md`).

# Tarımsal teknoloji katmanı (9 Aralık 2026)

Karar destek katmanı. Hedefler gerekçesiz tamamlanmış sayılmaz. Ayrıntı ve sayım `docs/agtech/BRIEF_KARSILASTIRMA.md`.

| Parça | Durum |
|---|---|
| 35 alan listesi ve kayıt şeması | var; 20 protokol kaydı, ölçülmüş ekonomi alanı 0 |
| TRL ve 100 puan | kural var; bilinen TRL 0, tam puanlı kayıt 0 |
| Ekonomi matrisi | NBD, İVO, geri ödeme, başabaş ve 3x3 iskelet var; bağımsız saha sonucu yok |
| 81 il ön eleme | 1620 satır; uygunluk hükmü yok, eksik boyutlar bilinmiyor |
| 20 pilot ve 10 proje fişi | protokol var; bütçe ve hibe uygunluğu bilinmiyor |
| 300 kaynak, 500 doğrulanmış konu, 1000 teknoloji kaydı | tutmadı |

# Hayvancılık araştırma sistemi
Birinci dilim bu depoda: dört arşiv, soru-kanıt katmanı, iki pilot. Ayrıntı `docs/HAYVANCILIK.md`. Proje hedefi 500 konu, 300 nitelikli kaynak, 20 pilot. Birinci dilim hedefi doldurmuş sayılmaz.

| Dilim | Kapsam | Durum |
|---|---|---|
| 1 | TÜİK, FAOSTAT, USK, TÜRKİYEM-BİR. Soru, köken, çelişki, belirsizlik, kök neden, parite ve litre maliyeti. İki pilot. | bu PR |
| 2 | Türkiye kurum arşivi: Hayvancılık GM, TAGEM, TEPGE, Gıda ve Kontrol, ESK, TİGEM, TKDK, Ulusal Kırmızı Et Konseyi, SETBİR, ASÜD, BESD-BİR, YUM-BİR, TAB, damızlık birlikleri, Lalahan, Şap Enstitüsü, veteriner kontrol ve su ürünleri enstitüleri, TVHB, ticaret borsaları | sonraki |
| 3 | Dünya kurumları: WOAH, ILRI, OECD, ICAR, Feedipedia, IFCN, IDF, Agri Benchmark, WorldFish, USDA, Eurostat, EFSA, Wageningen, INRAE, Teagasc, AHDB, Embrapa ve listedeki diğerleri | sonraki |
| 4 | Dergi künyesi: OpenAlex, Crossref, PubMed, AGRIS, Europe PMC, DOAJ. Yöntem, sonuç, örneklem, ekonomik etki, sınır | sonraki |
| 5 | 2000'den bugüne 81 il, ilçe varsa ilçe. Sayı, verim, fiyat, ticaret, kayıp, hastalık, mera, destek | sonraki |
| 6 | Besleme standartları: NASEM, INRAE, Feedipedia, CVB, DLG. Kuru madde, enerji, protein kaydı | sonraki |
| 7 | Hayvancılık teknolojisi #238 agtech protokolüne bağlanır (pilot 13 akıllı yemleme, 14 robotik sağım, 15 sıcak stres). Ayrı TRL motoru açılmaz. Biyogaz ve ahır yatırımı sonraki kayıt | sonraki |
| 8 | Kalan 18 pilot. Sığır ithalatı, Brezilya eti, Yeni Zelanda merası, Hollanda verimi, İrlanda, buzağı kaybı, küçük işletme, alternatif yem, sıcak stres, küçükbaş, kooperatif, robot, gübre, kanatlı FCR, bal, hastalık, destek, ölçülmüş model | sonraki |

Diller: TR, EN, DE, FR, ES, PT, ZH, JA. Birinci dilimde FAOSTAT İngilizce alan adı ve Türkçe kayıt yan yana durur. Diğer diller sonraki dilimdedir. Her dilde de kaynak zorunludur.

# Sunucu ilkesi: toplama sunucuda, yayın GitHub'da (13 Aralık 2026)

Ayrıntı `docs/SUNUCU_ILKESI.md`.

| Parça | Durum |
|---|---|
| Kaynak okuma | sunucuda; GitHub yalnız işler ve yayınlar (acil yedek: sunucu 24 saat sessizse) |
| Açık veri (PSD, FAOSTAT, Eurostat), teknoloji taraması, kaynak keşfi, derin araştırma | sunucu döngüsüne eklendi; sunucuya dağıtım editör onayıyla |
| GitHub'daki eş toplayıcıların kapatılması | 14 Aralık 2026 13.50 TSİ dondurması sonrası; yama hazır (`docs/dondurma-sonrasi/`) |
| Patent kanalları | okuyucu hazır, kapalı; editör lisans onayı ve sunucu anahtarı bekliyor |
| Erişilemeyen 35 kaynak | TMO açıldı; 33'ü sunucu onarım keşfinde, 2'si robots yasağı (`docs/KAYNAK_ONARIM.md`) |
| Kalıcı öğrenme hafızası | yürütücü deneyimi okuyor ve yazıyor; sunucuda derin araştırmayla |
| İklim ve toplu arşivler, PDF tabloları | GitHub'da; sunucuda bellek ölçümü sonrası karar |

# V7: teknoloji, hayvancılık, patent ve üretim ekonomisi (13 Aralık 2026)

Ölçüm ve kalan iş `docs/V7_DENETIM.md` (`python scripts/v7_denetim.py --arsiv archive/research.duckdb --md docs/V7_DENETIM.md`). Hedef kaynak sayısı değil, okunan ve hazineyi besleyen kaynaktır.

| Parça | Durum |
|---|---|
| Dört alan envanteri (kayıtlı / okunan / besleyen ayrı) | var; okunan teknoloji 6/80, hayvancılık 10/60, patent 0/40, ekonomi 6/60 |
| Talimat kaynaklarının eşlenmesi, mükerrersiz ekleme | var; 145 kaynağın hepsi bir listede, 42 yeni hedef |
| Kanıt eşlemesi B0–B5 | var; mevcut B0–B6 ve doğrulama durumuna bağlı |
| Teknoloji, patent, maliyet ve hayvancılık kayıt standartları | var (kod + test); gerçek kayıt girişi sonraki iş |
| 23 ürün maliyet listesi | 13 ürün motorda; 10 ürünün anahtarı ve AGROVOC terimi tanımlı, kavramı sunucu doğrulaması getirir; il bazında kaynaklı kullanım miktarı bekliyor. Makine, hasat, nakliye, depolama `karlilik(degisken_ek)` ile kaynaklı girilir |
| 20 pilot araştırma | 20/20 pilot soruya bağlı; her V7 sorusu yürütücüde baştan sona çalışır |
| Derin araştırma haftalık programı | `app.derin_arastirma` sunucu döngüsünde (iş akışı dosyası değil); sunucuya dağıtım editör onayı ve süren döngü bitince |
| Patent ve Ar-Ge okuyucuları | okuyucu `app.patent_kanallari` hazır ve kapalı; lisans doğrulaması ve anahtar bekliyor |
| TOB/TAGEM derin erişim | envanter (81 il + kurumlar), sunucu erişim ölçümü, erişim hafızası ve PDF kuyruğu hazır (`app.tob_envanter`); ilk sunucu ölçümü dağıtım sonrası; aşama 2 belge işleme (`app.tob_belge`, Docling + Türkçe alan çıkarımı) hazır, sunucuda Docling kurulumu editör onayı bekliyor |
| 24 saatlik sunucu testi | beş motor depodaki fiyat, ekim ve yem kaydını birbirine devreder; kilit ve eşzamanlılık ölçülür. Sunucu koşusu bu PR birleşmeden başlamaz |

# Salt okunur MZA köprüsü (17 Aralık 2026)

Haber odası canlı arşivi kilitlemeden okur. Anlık görüntü, `127.0.0.1:8788` üzerindeki salt okunur API ve editörün açtığı Cloudflare tüneli ayrıdır. API kodu `MZA-Research-Core` içindedir. Tünel girişi doğrulanmadan kurulum bitmez; izinli hedef yalnız `http://127.0.0.1:8788` ve `http_status:404`. `8765` ve `8888` tünele açılmaz. Sunucu parmak izi sırrı yoksa veya uyuşmazsa bootstrap durur. `publish_enabled` false, `PUBLISH_BRIDGE` off. Ayrıntı `docs/MZA_SALT_OKUMA_KOPRUSU.md`. Sunucuya kurulum bu sürüm deploy edildikten ve editör onayından sonra `bridge-setup` ile yapılır.
