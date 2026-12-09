# Amaç
Çukurova Defteri bir haber sitesi değil, **tarımsal araştırma ve karar destek platformudur**. Her öneri altı soruyu cevaplar: Türkiye'de neden uygulanmıyor? Çiftçiye ne kazandırabilir? Yatırım maliyeti nedir? Hangi kurumlar sorumluluk almalı? Çukurova'da nasıl denenebilir? Başarısız olma ihtimali nedir?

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
