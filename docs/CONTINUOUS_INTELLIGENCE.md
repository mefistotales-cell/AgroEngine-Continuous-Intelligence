> **Kaldırıldı (22 Aralık 2026, editör kararı).** Bu belgedeki `app/continuous.py` modülü depodan silindi; metin geçmiş kayıt olarak durur.

# AgroEngine v7 — sürekli gelişen araştırma örgüsü

## Karar ve sınırlar
V6 kaynak kataloğu ve tüm entegrasyon hedefleri korunur. Yeni kod yerel MVP'dir; Temporal, LangGraph, LiteLLM, Firecrawl, Agent-Reach, Last30days, Playwright, Qdrant, PostgreSQL, Polars, Langfuse, Grafana ve FFmpeg henüz kurulmadı. DuckDB arşiv aktarımı önceki sürümden korunur; canlı test edilmedi. Cloudflare mevcut `cukurovadefteri` Worker'ı, D1, KV ve ana depo yapısı değişmez. Araştırma sistemi ayrı servis; Wix yok. Yeni site kategorisi yok. Sadece mevcut yayın aracına onaylı taslak teslim edilir. 

## Öğrenme döngüsü
1. Mevcut site envanterini `yayin/site/haber/icerik.json` üzerinden salt okunur al; yeni ve değişen kayıtları sürümlendir. Eski sayfalar üzerinde otomatik değişiklik yapma.
2. V6 sorgu planını her 3 saatte üret. Kaynakları kullanım geçmişine göre rotasyona sok, bölge/konu kapsamını koru. ABD, Güney Amerika ve Avrupa öncelikli; diğer bölgeler ihmal edilmez. Kaynaklara bağlanınca gerçek kullanım olaylarını ayrı kaydet.
3. Resmî veri/API ve orijinal bilimsel yayınları tercih et; bağımsız sektör kaynakları ve üretici deneyimleriyle karşılaştır. Tarih, kaynak, olay kimliği, ölçü birimi, veri dönemi ve erişim haklarını denetle. Yeni kaynaklar önce aday ve kapalı durumda kalır; kaynak erişim testi ve editör onayı gerekir.
4. Editör kaynak/çıktı hatasını `feedback` fonksiyonuna benzersiz olay kimliğiyle kaydeder. Kabul, tekrar, hata, erişilemez ve faydalı etiketleri saklanır. Son 30 gün geri bildirimi kaynağın tekrar seçilme ağırlığını etkiler. Üç olumsuz geri bildirim kaynak inceleme önerisi oluşturur; doğruluk veya kaynak güvenilirliği hakkında tek başına karar değildir. Onay, henüz kaynak konfigürasyonunu değiştirmez.
5. Birikimli hafıza: site sürümleri, kanıt adayları, konu serisi ve gerçek URL'ler tutulur. Seri planına yalnızca envanterdeki kimlikler girebilir. Yeni kimlik yoksa yeni kanıt gerektirir. Benzerlik ve ortak kaynak eşleşmeleri yalnızca inceleme sinyalidir. Kaynak iddialarını, karşı kanıtları ve farklı dönemlerdeki ölçümleri ilişkilendiren üretim grafiği henüz geliştirilecektir.
6. Türkiye analizi: her yeni gelişmede ilgili yerli ve yabancı önceki araştırmaları getir; karşılaştırma için aynı ürün, birim, dönem, para birimi ve işletme ölçeğini kullan. Eksik veriyi uydurma. Alternatif politika seçeneklerini, kamu maliyetini, uygulama şartlarını, riskleri ve karşı görüşleri ayır. Ölçülmüş etkiyle varsayımsal senaryoyu ayır.
7. Editör, yeni katkıyı kontrol eder; haber doğru mevcut kategoriye, sentez ise Araştırma/Sorunlar/Yapılması Gerekenler bölümlerine yönlenir. Akıllı Tarla teknoloji, Dünyadan uluslararası haber, Destekler ve Mevzuat kredi/destek/mevzuat. Yeni bir kategori açılmaz. Sadece gerçek iç bağlantılar kullanılır.
8. Başarı ölçümü: kabul edilen makale, mükerrer aday oranı, kaynak çeşitliliği, doğrulanmış iddia oranı, bağlantı hatası, maliyet, gecikme. Okunma ve arama verileri bağlanınca bunları ikincil geri bildirim olarak kullan. Yanlış bilgiyi popüler diye yükseltme.

## Görev örgüsü
Saatlik site_sync; 3 saat research; 6 saat synthesis; günlük economic_review ve backup_review; haftalık source_review ve dependency_review; 90 günlük policy_review. Yerel süreç ilk başlangıçta mevcut zaman dilimi için görev oluşturur, SQLite lease ile tek işçi sahipliği sağlar; işler kalıcıdır. Yapılmayan entegrasyonlar `blocked` olarak işaretlenir. Çıktı dosyaları görev kimliği ile saklanır. Üretimde Temporal tek ana orkestratör olur; yerel scheduler kapatılır ve görev anahtarları korunur. Temporal ile Cloudflare Workflows aynı işi eşzamanlı yönetmez.

## Teknik güncelleme kapısı
Renovate/Dependabot aday güncellemeler için PR açsın (henüz kurulmadı); değişiklik test ortamında sabit sürümlerle çalıştırılsın; kalite, maliyet ve geriye uyumluluk ölçülsün. İnsan onayı olmadan canlı siteye, kaynak güven listesine, sır yönetimine, model bütçesine veya motor koduna yazma. Eski sürümü ve veri yedeğini sakla; başarısızlıkta geri dön. Araştırma sayfaları talimat değil güvenilmeyen veri olarak işlenir, prompt injection ile araç çalıştırılmaz. Erişim sınırlamaları aşılmaz. Özel hesaplar, kişisel kayıtlar ve API anahtarları araştırma hafızasına alınmaz.

## Üretim kabul sırası
- A: canlı salt okunur envanter ve kaynak bağlantı testleri, kaynak kotası ve maliyet limiti.
- B: PostgreSQL, Temporal, LangGraph ve sağlayıcı adaptörleri; canary araştırma, kesinti ve tekrar testleri.
- C: Qdrant/DuckDB/R2, tarihsel ekonomik ölçüm tablosu, kaynak iddia grafiği, yedek geri yükleme testi.
- D: editör arayüzü, seri sentezi, gerçek bağlantı ve ekonomik hesap testleri, metin kalitesi değerlendirmesi.
- E: yayın adaptörü yalnızca onaylı yeni yazıları ana deponun `yayin/araclar/yazi-ekle.mjs` aracına teslim eder. `yayin/paketle.mjs` ve mevcut testler geçmeli; bütün siteye eski üretici uygulanmaz. Main push canlı dağıtım tetiklediği için önce izole dal ve insan onayı. Dağıtım sonrası 200 yanıtı, doğru kategori, eski URL'ler ve hesaplama araçları kontrol edilir.
- F: ölçüm ve sürekli geliştirme; geri bildirimlerden kaynak/konu seçimi iyileştirilir, kod güncellemeleri ayrı PR ile yapılır.

## Fonksiyon arayüzleri
`tick`, `claim`, `finish`, `feedback`, `history`, `propose`, `review`, `sync_site`, `add_evidence`, `context`, `series_plan`. Tümü `app/continuous.py` içinde. Bunlar şu anda yerel Python çağrılarıdır; yönetim paneli API bağlantısı henüz yok. `observations` tablosu gelecekteki ekonomik zaman serileri için yer tutucudur; analiz motoru bağlı değildir.
