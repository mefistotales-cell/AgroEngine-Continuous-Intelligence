# AgroEngine v6 — Küresel derin araştırma örgüsü

## Yetki ve mimari
Cloudflare web sitesi mevcut `mefistotales-cell/tarimdapusula-brecete` deposunun `main/yayin` yolundan dağıtılır. AgroEngine ayrı süreçtir; canlı siteye doğrudan yazmaz. Wix yok. Mevcut bütün motorlar korunur; henüz kurulmamış motorlar aşağıdaki entegrasyon sözleşmesidir, çalışıyor sayılmaz.

| Motor | İşlev |
|---|---|
| Temporal | Tek kalıcı orkestratör, idempotent iş kimliği, yeniden deneme ve süre sınırı |
| LangGraph | Araştırma grafiği, kanıt toplama, karşı kanıt, editör kapısı |
| Firecrawl | İzinli web arama ve metin çıkarma |
| Agent-Reach | Kamuya açık sosyal kaynak keşfi, doğrulanmamış ipuçları |
| Last30days | Son 30 gün trend keşfi |
| Playwright | İzinli dinamik sayfalarda son seçenek; erişim engelleri aşılmaz |
| Resmî API/RSS | Öncelikli nicel kaynaklar, bilimsel metadata |
| LiteLLM, Langfuse | Model yönlendirme, harcama sınırı, izleme; gizli anahtarlar loglanmaz |
| PostgreSQL, DuckDB, Polars | İş akışı, tarihli sayısal veriler, hesaplama |
| Qdrant | Çok dilli anlamsal aday araması |
| Cloudflare R2 | Yalnızca saklama hakkı olan kanıt dosyaları |
| Grafana/OpenTelemetry | Gecikme, kapsama, hata, harcama |
| FFmpeg, RedditVideoMakerBot | Onaylı özgün içerikten video taslağı; telif kontrolü |

Mevcut Turkey Benchmark, Policy Lab, Market Intelligence, Synthesis, Columnist, Solution, Site Memory ve Editorial Auditor görevleri kaldırılmaz. Cloudflare Workflows kullanılacaksa yalnızca arayüz/iletim; Temporal ile aynı işi ikinci kez zamanlamaz.

## Uzman tarama
14 çekirdek konu: bitkisel üretim, hayvancılık (süt, et, kanatlı, küçükbaş), yem, girdiler (gübre, bitki koruma sektör/mevzuat), finans, pazar, alet-makine, teknoloji, üretim, tüketim, dış ticaret, ekonomi, politika, bilim. Her konu alt dallara ayrılır: su, enerji, sera, depolama, soğuk zincir, kooperatif, tarım sigortası, lojistik, fiyat farkları, kalite, çiftçi gelirleri. Kimyasal ürünlere ilişkin içerik sektör, çevre, sağlık, mevzuat ve ekonomik analizle sınırlıdır; tehlikeli uygulama veya temin yönergesi üretilmez.

Öncelik ABD, Güney Amerika, Avrupa ve Türkiye; diğer kıtalar ve Kanada ihmal edilmez. Katalogdan seçim ile açık keşif sorguları paralel. Sorgular yerel dilde; sonuçların kaynak dili korunur. Günlük pencere 24 saat, haftalık 7 gün, trend 30 gün; bilimsel bağlam 1–5 yıl, eski veri güncel haber diye sunulmaz. Pencere dışı kaynaklar bağlam olarak etiketlenir. Yayın tarihi, olay tarihi, veri dönemi ve erişim zamanı ayrıdır.

## Kaynak kalitesi ve çeşitlilik
Aday kaynaklara otomatik güvenilmez. İlk bağlanışta sahiplik, editoryal şeffaflık, kaynak türü, güncellik, kullanım koşulları, robots.txt, API kotası, lisans kontrol edilir. RSS/API doğrulanmadan açılmaz. Kurum verisi, hakemli çalışma, sektör medyası, şirket duyurusu, çiftçi anlatısı ayrı etiketlenir. Basın bülteni kopyaları bağımsız kanıt sayılmaz. Aynı sahiplik grubunun farklı alan adları tek köken olarak sayılır. Haftalık kaynak keşfi; başarısız kaynak için geri çekilme ve alternatif. Kaynak çeşitliliği için hedef en az 3 bağımsız yayıncı/konu (bulunabiliyorsa), tek sahiplik grubuna günlük seçimin %20'sinden fazla ayrılmaması; resmi istatistik istisnası gerekçelendirilir. Bunlar üretim hedefleri, mevcut kodun tamamlanmış kabiliyetleri değildir.

## Derin araştırma grafiği
1. Site arşivini salt okunur al, yedek repo JSON ile kıyasla, son tarama işaretini kaydet.
2. Bölge-konu-zaman matrisi; öncelik güncel ve eksik hücreler. Sorgu planı üret, bütçe kapsamında kuyrukla.
3. Resmi veri ve RSS; arama/çıkarma; dinamik sayfalar gerektiğinde; sosyal ipuçlarından birincil kaynak bul. Erişilemeyen sayfayı raporla; ödeme duvarı veya giriş engeli aşılmaz.
4. Kaynak doğrulaması: tarih, olay, ülke, ürün, yöntem, orijinal belge, bağımsız karşı kanıt. Sayılar birim/para/dönem ve kapsamla kayıtlı. Reklam ve yorum ayrı.
5. Olay kimliği: konu+varlık+yer+olay zamanı; URL, içerik izi ve çok dilli anlamsal yakınlık. Kesin eşleşmede ekleme yok; şüphelide editör incelemesi. Eşzamanlı yayın öncesi en güncel main ile tekrar kontrol.
6. Kapsama açığını doldur; iki araştırma turu sonrası yeni kanıt üretmiyorsa dur. Sınırlar: iş başına önerilen 30 dk, 3 tur, 40 belge; toplam API bütçesi operatör tarafından belirlenir. Kalite kotası dolmazsa eksik raporu ver, uydurma yok.
7. Doğrulanmış yeni haberi mevcut kategoriye hazırlayıp onaya gönder. Yayınlanan gerçek URL kaydedilir. Sonra ilgili geçmiş araştırmalarla sentez, Türkiye karşılaştırması, ekonomik senaryo, alternatif politika seçenekleri, köşe yazısı ve öneri oluştur.

## Birikimli hafıza ve seri yayın
Önerilen kalıcı şema: source, source_owner, document, document_version, event, evidence, claim, observation(metric,unit,currency,period, geography, methodology), article, article_link, series, series_episode, policy_version, run, coverage, audit. Belge ve iddia kökeni saklanır; tam metin yalnızca lisans izin verirse. Günlük, haftalık, aylık, 90 günlük, yıllık karşılaştırma. Benzerlik adayları Qdrant, tarihsel ölçümler DuckDB, ilişki ve sürüm kayıtları PostgreSQL. Yeni veri önceki değerlendirmeyi değiştirdiğinde önceki sürüm silinmez; düzeltme önerisi hazırlanır. Seri numarası, önceki yazılar, sonraki araştırma sorusu, gerçek site URL'leri kullanılır. Katma değer yoksa yeni köşe yazısı yok. Politika yazısı farklı seçenekler, kanıt, maliyet, fayda, risk ve karşı görüşleri tarafsız biçimde ayırır.

## Site yayın kapısı
Gerçek kategoriler: dunyadan, teknoloji (Akıllı Tarla), arastirma, sorunlar, yapilmasi-gerekenler, destekler-ve-mevzuat, hava-ve-iklim, muhasebe-ve-vergi, b-recete. Son Dakika ana sayfa akışıdır, yeni kategori değildir. Kaynak haber önce; araştırma/sentez sonra. Köşe yazısı sorunlar veya niteliğine göre arastirma; öneri/politika yapilmasi-gerekenler. Mevcut `yayin/YAYIN.md` her zaman üstündür. `yazi-ekle.mjs` yalnızca yeni yazı ekler; `paketle.mjs` ve mevcut Node testleri geçmeden dağıtım yok. Yeni yazılarda gerçek iç bağlantılar kullanılmadan önce HTML üreticisinin bunu desteklediği test edilir. Eski sayfaya ters bağlantı ancak izinli küçük değişiklikle; toplu yeniden üretim yok. Main push otomatik canlı dağıtım olduğundan ayrı dal, diff, editör onayı ve canlı doğrulama zorunlu. Cloudflare D1/KV, URL, menü, hesaplama, fiyat araçları ve diğer sitelerin ortak servisleri korunur. Önceki otomasyonlar ile görev sahipliği çakışması giderilmeden zamanlama etkinleşmez.

## Geliştirme kabul sırası
A: yerel planlayıcı + tarih filtresi + eski testler (tamam). B: gerçek kaynak bağlantıları, içerik çıkarma, sahiplik ve lisans denetimi. C: Temporal/LangGraph, bütçe ve tekrar deneme. D: kalıcı ekonomik gözlem ve seri ilişkileri, çapraz dil olay eşleştirme. E: gerçek site kopyasında dry-run, mevcut yazı ve araçların regresyon testi. F: onaylı tek yazı, dağıtım ve geri alma provası. G: kademeli zamanlama ve kalite ölçümü. B–G bu pakette çalıştırılmadı.

## Başlangıç referansları
https://www.firecrawl.dev/blog/mastering-firecrawl-search-endpoint
https://github.com/firecrawl/firecrawl
https://www.fao.org/faostat/en/
https://agridata.ec.europa.eu/
https://www.agriculture.com/news
https://www.farmjournal.com/brands/agweb/
