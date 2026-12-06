# AgroEngine — Continuous Intelligence

## Amaç
Dünya ve Türkiye tarım/hayvancılık haberlerini sunmak; dünyadaki uygulamaları Türkiye ile karşılaştırmak; Türkiye'deki eksikleri görünür kılmak ve uygulanabilir, kanıta dayalı öneriler geliştirmek. Her modül bu amaca hangi adımda katkı verdiğini MODULES.md'de belirtir.

V9 karşılaştırma planı: [ROADMAP](ROADMAP.md) · [MODULES](MODULES.md).

Çukurova Defteri için bağımsız, birikimli ve sürekli gelişen küresel tarım ve hayvancılık araştırma motoru.

## Durum
V7 çekirdeği ve araştırma pilotu geliştirilmiştir. Son doğrulanmış çekirdek sonucu 72 testtir; bu dalın yeni testleri ayrıca CI tarafından doğrulanır. Bu depo canlı Cloudflare dağıtımı değildir.

## Değişmez mimari
- Temporal, LangGraph, Firecrawl, Agent-Reach, Last30days, Playwright, LiteLLM ve mevcut araştırma motorları korunur; üretim entegrasyonları ayrı ayrı doğrulanır.
- PostgreSQL, DuckDB, Qdrant, Polars ve R2 hedef veri altyapısıdır; yerel MVP SQLite kullanır.
- ABD, Güney Amerika, Avrupa öncelikli küresel ve çok dilli kaynak keşfi; tarım, hayvancılık, gübre, yem, zirai ilaç sektörü, kredi, pazar, üretim, tüketim, teknoloji ve makineler.
- Kalıcı araştırma hafızası, kaynak çeşitliliği, editör geri bildirimi, mükerrer olay denetimi, seri yazılar, Türkiye karşılaştırması, ekonomik analiz ve kanıta dayalı politika seçenekleri.
- Yeni kaynak ve yazılım güncellemeleri önce denetim ve testten geçer. Canlı site kodu kendiliğinden değiştirilmez.

## Site entegrasyonu
Canlı yayın deposu `mefistotales-cell/tarimdapusula-brecete` bağımsız kalır. `yayin/YAYIN.md` yetkili yayın sözleşmesidir. Envanter `yayin/site/haber/icerik.json`; yeni yazılar mevcut `yayin/araclar/yazi-ekle.mjs` üzerinden, denetim ve editör onayıyla eklenir. Mevcut kategori ve adresler korunur. Wix kullanılmaz. Otomatik yayın varsayılan olarak kapalıdır.

## Kaynak paket
`AgroEngine_Continuous_Intelligence_v7.zip` (45 dosya); 35 test bilgisi eski paket raporuna aittir; güncel sonuçlar GitHub Actions kayıtlarındadır. Harici motorlar, Docker ve canlı Cloudflare kurulumu ayrıca doğrulanacaktır.

## Geliştirme kuralı
V7 temeli üzerine sürümlü geliştirme yapılır; hafıza, eski içerikler ve çalışan özellikler korunur. Gizli anahtarlar depoya konmaz.

## Kaynak okuyucusu
86 kayıtlı kaynak için RSS/Atom keşfi ve tarih doğrulamalı intake pilotu `python -m app.source_intake pilot-output`. Site kategorileri `app/category_map.py` ile eşleştirilir. Kaynak adresleri çalıştırma raporunda kaydedilir; başarısız bağlantılar ve robots kısıtları atlanmaz. Sitemap üzerinden haber tarihi doğrulama, model sentezi ve yayın deposuna PR açma henüz uygulanmamıştır.
