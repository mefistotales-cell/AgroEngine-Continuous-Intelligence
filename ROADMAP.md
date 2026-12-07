# Amaç
Çukurova Defteri bir haber sitesi değil, **tarımsal araştırma ve karar destek platformudur**. Her öneri altı soruyu cevaplar: Türkiye'de neden uygulanmıyor? Çiftçiye ne kazandırabilir? Yatırım maliyeti nedir? Hangi kurumlar sorumluluk almalı? Çukurova'da nasıl denenebilir? Başarısız olma ihtimali nedir?

Dünya ve Türkiye tarım/hayvancılık haberlerini sunmak; dünyadaki uygulamaları Türkiye ile karşılaştırmak; Türkiye'deki eksikleri görünür kılmak ve uygulanabilir, kanıta dayalı öneriler geliştirmek. Her modül bu amaca hangi adımda katkı verdiğini MODULES.md'de belirtir.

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
