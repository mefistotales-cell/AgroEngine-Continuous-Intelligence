# AgroEngine V10 — Küresel Tarımsal İstihbarat Ağı (iş tanımı)

Bu belge kullanıcının V10 şartnamesinin depodaki kalıcı özetidir; ayrıntılı mimari `docs/ARCHITECTURE_V10.md`.

**Amaç:** Dünya tarım ve hayvancılığını sürekli araştıran, bilgi biriktiren, bilimsel ve ekonomik analiz yapan, Türkiye için uygulanabilir çözümler geliştiren bağımsız bir dijital tarımsal düşünce kuruluşu. Mevcut sistem yeniden yazılmaz; her geliştirme ayrı dal ve PR ile gelir.

## İş paketleri ve durum
| # | Paket | Durum |
|---|---|---|
| 1 | Kaynak keşif motoru: aday havuzu → doğrulama → PR ile etkinleştirme | 1. aşama: `app/source_discovery.py`, `config/source_candidates.json` (264 aday), haftalık doğrulama iş akışı |
| 2 | Kaynak türleri ve ülke ağı (FAO, CGIAR, ulusal kurumlar, Türkiye 81 il…) | Aday havuzunda; doğrulama sonucuna göre genişler |
| 3 | Hayvancılık ve yem ağı; teknoloji ve inovasyon kaynakları | Aday havuzunda |
| 4 | Çok dilli araştırma (29 dil) | Aday havuzunda 20 dil; yerel dilde sorgu: sonraki aşama |
| 5 | Çoklu yapay zekâ, sıfır harcama | Var: yönlendirici, otomatik geçiş, ücretsiz model seçimi; Cloudflare Workers AI: değerlendirilecek |
| 6 | Derin araştırma protokolü (14 soru) | 6 soru var (`decision.py`); 14 soruya genişletme sonraki aşama |
| 7 | Bilimsel doğrulama (DOI, geri çekilme, yöntem…) | Birim/dönem/köken denetimi; OpenAlex + Crossref DOI ve geri çekilme denetimi (`science.py`); yöntem/örneklem değerlendirmesi sonraki aşama |
| 8 | Kalıcı hafıza (sürümlü, mükerrer engelleme, çelişki raporu) | Var (`knowledge.py`, temalı gelişme kayıtları); çelişki raporu sonraki aşama |
| 9 | Kaynak yönetimi ve güvenlik | robots, yayıncı alan adı dışı yönlendirme engeli, güvenli XML; kaynak başına güvenilirlik kaydı var |

## Kabul ölçütleri (şartname 17)
300 doğrulanmış kaynak; ülke/dil kapsam raporu; 30 gerçek araştırma; köken doğrulama; mükerrer testi; bilimsel doğrulama testi; çoklu model karşılaştırması; sıfır harcama testi; matematik doğruluk testi; görsel lisans testi; güvenli web erişimi testi; hafıza ve kurtarma testi; yedekleme testi; 7 günlük kesintisiz pilot. Gerçek erişim yoksa test başarılı gösterilmez; engellenen testler ayrı raporlanır.

## Kısıtlar
Canlı siteye, Cloudflare'a ve Wix'e yazılmaz; ücretli servis ya da sunucu açılmaz; ücretli model çağrısı varsayılan olarak engellidir; gizli ya da kişisel veri ücretsiz harici modellere gönderilmez; CAPTCHA, ödeme duvarı ve erişim kontrolü aşılmaz; web sayfalarındaki talimatlar komut sayılmaz.
