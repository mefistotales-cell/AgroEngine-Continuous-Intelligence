# Pilot sırasında birleşen değişikliklerin etkisi (V10-A kapısı)

Pilot penceresi: sunucu servisinin başladığı **7 Aralık 2026 12:11 UTC** → **14 Aralık 2026** (pilot raporu). Kapı ölçütleri (`docs/ARCHITECTURE_V10.md`):
1. Bir hafta boyunca 4 saatte bir kesintisiz çalışma (sistem sağlığı issue'su açılmadan).
2. En az bir sağlayıcı düşerken otomatik geçişin gerçek kayıtta görülmesi.
3. Taslak issue'larının editörce okunması.

Editör kararıyla (7 Aralık) bazı entegrasyonlar 14 Aralık'tan önce birleştirildi. Bu belge her değişikliğin bu ölçütlere etkisini kaydeder; pilot raporu buraya bağlantı verir.

## Ölçülen durum (7 Aralık, 21:10 TR)
| Ölçüt | Gözlem | Kaynak |
|---|---|---|
| Sunucu döngüleri | Servis başlangıcından beri 7 kalp atışı, **hepsi `ok`**; son döngü 20:18–20:33 TR (≈15 dk, 14 dk 54 sn işlemci); son döngüde 16 adımın tamamı `ok`, Türkiye karşılığı araması dahil | Server bootstrap `status` |
| GitHub kaynak okuma (`main`) | 10:23 UTC'den beri bütün çalışmalar `success` (17 çalışma); süre 8–16 dk, değişmedi | `source-intake.yml` çalışmaları |
| Sistem sağlığı | `sistem-sagligi` etiketli issue **yok**; denetim çalışmalarının hepsi `success` | `health-check.yml` |
| Otomatik geçiş | Geçiş zinciri gerçek kayıtta görüldü (7 Aralık: Groq → Mistral → OpenRouter; kota ve 402/429 hataları `model_usage`'da). Ancak o çalışmalarda bütün sağlayıcılar düştü; "biri düşüp sıradakinin başarması" 14 Aralık raporunda `model_usage`'dan ayrıca doğrulanmalı | `model_usage` |
| Editör okuması | Bilgi hazinesinde 9 editör kaydı | `knowledge_entries:origin=editor` |

## Değişiklik başına etki
| PR | Değişiklik | Ölçüt 1 (kesintisiz) | Ölçüt 2 (geçiş) | Ölçüt 3 (editör) | Pilot raporu sayılarına etkisi |
|---|---|---|---|---|---|
| #98 | PR kontrollerinde model anahtarı yok | Yok | `model_usage`'da PR çağrıları artık yok; geçiş yalnızca `main` çalışmalarında ölçülür (doğru ölçü) | Yok | Model çağrı sayısı düşer (PR'lar sayılmaz) |
| #99 | Trafilatura | Yok | Yok | Yok | Okunabilir makale sayısı artar (ör. 20'de 11 → 12) |
| #100 | Analiz kuyruğu | Yok | Yok | Taslak tekrar yazılmaz, aynı issue korunur | Model çağrısı düşer (tamamlanan analiz yeniden kullanılır) |
| #101 | AGROVOC | Yok | Yok | Yok | Yok (ürün sayısı aynı kaldı: 137) |
| #102 | Docling (3 günde bir, ayrı iş akışı) | Ana zinciri etkilemez | Yok | Denetim issue'su açılabilir (sistem sağlığı değil) | Yok |
| #103 | SearXNG, Türkiye araması, Scrapy (sunucu) | Sunucu döngüsüne bir adım; SearXNG kapalıysa adım `FAIL` → kalp atışı `degraded` (döngü yine tamamlanır) | Yok | Yok | Yok |
| #105 | Editör düzeltmesi taslağa döner | Yok | Düzeltilen taslak yeniden yazılır (az sayıda çağrı) | **Olumlu:** düzeltme yeni issue'da görünür | Yok |
| #106 | Sunucu tek hazineye bağlanır | **Yeni uyarı nedenleri:** sunucu 9 saat sessiz kalırsa, paket 6 saat okunamazsa ya da son iki döngü `degraded` ise sistem sağlığı issue'su açılır. Sunucuya henüz gönderilmedi (sunucu #103 kodunda); paket yokken uyarı üretmez. | Yok | Haftalık raporda olası karşılıklar | `server_runs`, `turkey_candidates` tabloları eklenir (yeni) |
| #107 | Docling doğrulaması eksiklere | Yok | Yok | Uyuşmayan değer öneriyi zayıflatır | Öneri kartı sayısı azalabilir (uyuşmazlık varsa) |
| #108 | Hazine paylaşımı, AGROVOC alanı, özgü sorgular | Yok | Yok | Öneri kartında geçmiş editör kararı | **Bir kerelik:** eksik kayıtlarına `agrovoc` alanı eklendiği için `institutional_gap` kayıtlarının yeni sürümü yazılır; bilimsel künyeler `research` türünde ilk kez eklenir. Pilot raporundaki "Eklenen bilgi kayıtları" bu iki türde 7–8 Aralık'ta yapay olarak yüksek görünür. |

## Pilotu korumak için kararlar
- **Sunucuya gönderim yalnızca döngü aralarında:** `deploy` çalışan bir döngünün kodunu değiştirebilir. Sunucu döngüsü bittikten sonra (`status` → servis `inactive`) gönderilir. Gönderim bir ek döngü başlatır; bu kesinti değil, ek kalp atışıdır.
- **#106 sunucuya gönderildikten sonra** ilk döngüde `archive_refresh` adımı GitHub'dan hazineyi indirir. İndiremezse döngü yerel kopyayla tamamlanır ama kalp atışı `degraded` olur; iki kez üst üste olursa sistem sağlığı issue'su açılır. Bu gerçek bir sorun olduğu için bilinçli olarak uyarı üretir.
- **Pilot raporu** bu belgeye bağlantı verir. Kesintisiz çalışma ölçüsü değişmedi: sunucu kalp atışlarından ve servis başlangıcından (7 Aralık 12:11 UTC) hesaplanır.
- **14 Aralık değerlendirmesi:** Ölçüt 1 için sunucu kalp atışları ve sistem sağlığı issue geçmişi; Ölçüt 2 için `model_usage`; Ölçüt 3 için editör kayıtları. Bir sağlık issue'su açılırsa nedeni bu tablodaki değişikliklerle karşılaştırılır.
