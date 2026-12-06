# AgroEngine v7 — Continuous Intelligence

Çukurova Defteri için bağımsız, birikimli ve sürekli gelişen küresel tarım ve hayvancılık araştırma motoru.

## Durum
Bu depo v7 ana geliştirme çatısıdır. 45 dosyalık v7 kaynak paketinin aktarımı henüz tamamlanmamıştır; canlı motor veya Cloudflare dağıtımı değildir.

## Değişmez mimari
- Temporal, LangGraph, Firecrawl, Agent-Reach, Last30days, Playwright, LiteLLM ve mevcut araştırma motorları korunur; üretim entegrasyonları ayrı ayrı doğrulanır.
- PostgreSQL, DuckDB, Qdrant, Polars ve R2 hedef veri altyapısıdır; yerel MVP SQLite kullanır.
- ABD, Güney Amerika, Avrupa öncelikli küresel ve çok dilli kaynak keşfi; tarım, hayvancılık, gübre, yem, zirai ilaç sektörü, kredi, pazar, üretim, tüketim, teknoloji ve makineler.
- Kalıcı araştırma hafızası, kaynak çeşitliliği, editör geri bildirimi, mükerrer olay denetimi, seri yazılar, Türkiye karşılaştırması, ekonomik analiz ve kanıta dayalı politika seçenekleri.
- Yeni kaynak ve yazılım güncellemeleri önce denetim ve testten geçer. Canlı site kodu kendiliğinden değiştirilmez.

## Site entegrasyonu
Canlı yayın deposu `mefistotales-cell/tarimdapusula-brecete` bağımsız kalır. `yayin/YAYIN.md` yetkili yayın sözleşmesidir. Envanter `yayin/site/haber/icerik.json`; yeni yazılar mevcut `yayin/araclar/yazi-ekle.mjs` üzerinden, denetim ve editör onayıyla eklenir. Mevcut kategori ve adresler korunur. Wix kullanılmaz. Otomatik yayın varsayılan olarak kapalıdır.

## Kaynak paket
`AgroEngine_Continuous_Intelligence_v7.zip` (45 dosya); paketin yerel test raporunda 35 başarılı test kayıtlıdır. Harici motorlar, Docker ve canlı Cloudflare kurulumu ayrıca doğrulanacaktır.

## Geliştirme kuralı
V7 temeli üzerine sürümlü geliştirme yapılır; hafıza, eski içerikler ve çalışan özellikler korunur. Gizli anahtarlar depoya konmaz.
