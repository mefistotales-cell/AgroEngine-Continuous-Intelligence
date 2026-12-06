# AgroEngine Master Orchestrator — V7
Ortak kontrol katmanı: 23 aşamalı kalıcı görev grafiği; ön koşullar tamamlanmadan sonraki aşama kapanmaz. Başarısız/engelli görevler ve eksikler raporlanır. Grafik, görsel, hesaplama ve politika adımları ancak gerekçeli olarak uygulanamaz işaretlenebilir. Yayın, onay ve canlı kontrol zorunlu adımlardır.

## Çapraz sistem denetimi
- Kapsam matrisi: sektör × ülke × dil × zaman; eksik hücreler ayrı raporlanır.
- Motor kayıtları, sürümler, görev-adaptör eşleşmesi, sağlık ve son çalışma tarihi tek envanterde tutulmalıdır.
- Her veri ve görselin kaynak/izin bilgisi, her hesaplamanın formülü ve birimi, her haberin eski arşivle ilişkisi denetlenir.
- Engine Evolution ve Visual Intelligence aynı çatıya bağlanır; haftalık yeni motor araştırması, güvenlik, lisans, karşılaştırma, onay, geri dönüş.
- Günlük başarısız görev raporu, haftalık kapsam ve kaynak raporu, aylık kalite/maliyet raporu; görevler kalıcı hafıza ile tekrar ele alınır.
- Cloudflare mevcut yayın sözleşmesi, site kategorileri ve eski içerikler korunur. Wix yok.

## Mevcut sınır
Bu modül görev durumları ve ön koşulları tutan yerel SQLite çekirdeğidir; henüz Temporal/LangGraph veya sürekli zamanlayıcıya bağlanmadı. Durum kaydı gerçek motor çalıştırma veya doğrulanmış kanıt değildir. Actor alanı kimlik doğrulaması değildir; üretimde yetkilendirilmiş adaptörler ve editör onayı gerekir. Gerçek yayın yetkisi verilmez. Tüm konuların eksiksiz taranması garanti edilemez; kapsama boşlukları görünür olmalıdır.
