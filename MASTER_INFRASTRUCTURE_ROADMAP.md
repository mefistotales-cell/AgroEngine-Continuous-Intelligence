# AgroEngine — Teknik altyapı ana planı 2027–2029

## Mimari
Kaynaklar → keşif ve veri toplama → bilimsel/ekonomik çıkarım → kalite ve kanıt doğrulama → ortak Knowledge Core → ilişkilendirme, karşılaştırma, simülasyon, AI, risk ve çözüm → Çukurova Defteri, asistan, API ve raporlar. Mevcut V10 hibrit mimari ve tek yazar kuralı korunur.

## Yazılım seçenekleri
| Katman | Mevcut veya geliştirilmekte | Öncelikli seçenekler | İhtiyaca bağlı seçenekler |
|---|---|---|---|
| Veri toplama | SearXNG, Scrapy, Trafilatura | HTTPX, Feedparser, BeautifulSoup | Crawl4AI, Playwright |
| Belge ve bilim | Docling, OpenAlex, Crossref | PyMuPDF, pdfplumber, PaddleOCR, AGRIS | Semantic Scholar, Unpaywall, Europe PMC |
| Bilgi hazinesi | DuckDB, SQLite, AGROVOC | Parquet, PyArrow, NetworkX, RDFLib | PostgreSQL, pgvector, Apache Jena, MinIO |
| Ekonomi | Mevcut hesaplama motoru | NumPy, SciPy, Polars, Statsmodels, Pint, OR-Tools | Scikit-learn, Pyomo, Prophet, XGBoost, SymPy |
| Coğrafya | Mevcut veri adaptörleri | GeoPandas, Open-Meteo, NASA POWER, SoilGrids | PostGIS, QGIS, Rasterio, GDAL, Sentinel/Copernicus, AquaCrop, APSIM, DSSAT |
| AI | Mevcut AI Router | Sentence Transformers, ONNX Runtime, spaCy, RAG, Ragas | Ollama, llama.cpp, Transformers, LangGraph |
| Yönetim | Ubuntu, Docker Compose, systemd, GitHub Actions, FastAPI, UFW, Fail2ban, pytest | Restic, Trivy | Redis, Dagster, Prometheus, Grafana, OpenTelemetry, Great Expectations |

Kurulum durumu ve lisanslar depoda doğrulanmalıdır. Alternatif araçların tamamını kurmak gerekmez.

## 60 hedef işlev
Mevcut 30 motorla eşleştir; yeni servis sayısı hedef değildir.


### Kaynak araştırma
1. Küresel kaynak keşfi
2. Türkiye kaynak keşfi
3. Alternatif kaynak
4. Kaynak sağlık
5. Çok dilli araştırma
6. Belge çıkarım
7. Otomatik güncelleme
8. Kaynak güvenilirliği

### Bilgi hazinesi
9. Kalıcı hafıza
10. Sınıflandırma
11. İlişkilendirme
12. Anlamsal arama
13. Bilgi grafiği
14. Sürümleme
15. Mükerrer önleme
16. Bilgi eksikliği
17. Güncellik
18. Geçmiş deneyim

### Bilim
19. Yayın keşfi
20. Kanıt doğrulama
21. Çelişki
22. Literatür sentezi
23. Disiplinler arası araştırma
24. Hipotez
25. Teknoloji değerlendirme
26. Deney ve pilot tasarımı

### Ekonomi
27. Üretim maliyeti
28. Kârlılık
29. Fizibilite
30. Pazar
31. Fiyat eğilimi
32. Girdi ekonomisi
33. Destekleme
34. Tedarik zinciri
35. Ekonomik risk
36. Senaryo ve simülasyon

### Tarımsal uzmanlık
37. Bitkisel üretim
38. Hayvancılık
39. Yem ekonomisi
40. Toprak
41. Su ve sulama
42. İklim
43. Uydu ve coğrafya
44. Üretim planlama

### Karar ve çözüm
45. Dünya–Türkiye karşılaştırma
46. Türkiye eksiklik tespiti
47. Kurumsal performans
48. Çözüm geliştirme
49. Türkiye uyarlama
50. Erken uyarı
51. Çok kriterli karar
52. Çözüm sonuç takibi

### Yönetim ve hizmet
53. Ana orchestrator
54. Görev ve kaynak optimizasyonu
55. AI yönlendirme
56. Kalite denetimi
57. Editör geri bildirimi
58. Uzman araştırma asistanı
59. Rapor ve yayın
60. Sürekli iyileştirme

## Sunucu kapasitesi
- Mevcut: 4 vCPU, 4 GB RAM, GPU yok; ağır işlemler sırayla.
- Gerektiğinde 2027: 8–16 vCPU, 16–32 GB RAM, 250–500 GB NVMe.
- Talep oluşursa 2028–2029: 16–32 çekirdek, 64–128 GB RAM, 1–4 TB NVMe; GPU yalnızca gerekirse.
Bunlar satın alma talimatı değil, ölçüme bağlı planlama seçenekleridir.

## Yapay zekâ katmanı

Modeller değişir, hazine kalıcıdır. AgroEngine doğrulanmış veriyi, kaynağını, sürümünü ve editör kararını saklar. MZA ve diğer istemciler aynı kayıtları okur. İlk yatırım arama ve kanıt kalitesine ayrılır.

**Başlangıç koşulu — 14 Aralık 2026 pilotu.** Önce mevcut pilotun kabul sonuçları kaydedilir. Aynı arşiv sürümünde, kararlı kayıt kimliğine göre benzersiz doğrulanmış kayıtlar sayılır. Adaylar, eski sürümler ve yalnızca künyesi bulunan yayınlar ayrı raporlanır. İlk arama denemesi bu sayım ve örnek kayıtlarla başlar.

### 1. Hibrit arama · Ocak–Mart 2027

Küçük, çok dilli bir gömme modeliyle kayıtlar vektöre çevrilir. Kelime araması ürün adlarını, sayıları ve birimleri yakalar. Anlam araması aynı konunun farklı dillerdeki ifadelerini bulur. İki sonuç listesi birleştirilir. Vektör, kayıt sürümü ve model sürümü mevcut DuckDB arşivinde ilişkilendirilir. 4 GB RAM’li, GPU’suz pilot sunucuda küçük partilerle tepe bellek, indeksleme süresi ve sorgu gecikmesi ölçülür.

Aynı indeks mükerrer adaylarını ve AGROVOC kavram eşleşmelerini önerir. Editör örnekleminde hem kaçan mükerrerler hem de yanlış birleştirmeler ölçülür. Hazinede kalan mükerrer bilgi oranı için vizyon hedefi %2’nin altıdır.

### 2. Kaynaklı cevap motoru · Haziran 2027 pilot hedefi

Soru için ilgili doğrulanmış kayıtlar getirilir. Mevcut model yönlendiricisi, kullanılabilirliği ve ücretsiz kotası doğrulanmış bir sağlayıcıyı seçer. Groq ve Mistral ilk adaylardır. Her olgusal cümlede kayıt kimliği, sürümü ve özgün kaynak bulunur. Sayısal değer, birim, bölge ve dönem kayıttan birlikte alınır. Yanıtı oluşturan yazılım bu alanları yerleştirir. Başka bir bölge veya döneme ait değer sorunun yanıtı olarak sunulamaz.

Kanıt yetersizse yanıt “Bilmiyorum; bu soru için doğrulanmış kaynak yok” olur. Model hizmeti kullanılamazsa arama çalışmaya devam eder ve kaynaklı kayıtlar ilgi sırasıyla gösterilir. İkinci yarıdaki RAG asistanı bu pilotun değerlendirmesini ve kapsamını genişletir.

### 3. Editör kararlarıyla dar görev modelleri · 2027 ikinci yarısı

Birkaç bin kullanılabilir örnek biriktiğinde görev başına örnek sayısı, karar gerekçesi ve sınıf dengesi incelenir. `editor_correction` düzeltmeleri ile `recommendation_outcome` sonuçları köken ve lisans bilgileriyle eşleştirilir. İlk görevler konu ilgisini ayırma, maliyet tablolarından kalem çıkarma, Türkiye’ye uyarlanabilirliği puanlama ve Türkçe tarım terimlerini eşleştirmedir. Ayrı tutulan değerlendirme örneklerinde doğruluk, gecikme ve maliyet mevcut yöntemle karşılaştırılır. Ölçülen kazanım görev bazında devreye alma kararını belirler.

### 4. Yerel model · 2028, talebe bağlı

Kurumsal talep, kullanım hacmi veya veri yerelliği gereksinimi ölçüldüğünde daha büyük bir sunucuda yerel çıkarım değerlendirilir. Veri yerelliği gereken kullanımda arama, çıkarım ve günlüklerin tamamı incelenir. Model sağlayıcısı değiştiğinde kayıt kimlikleri, editör kararları ve kaynak bağlantıları kullanılmaya devam eder.

### Sürüm kabulü, lisans ve bütçe

- Model çıktısı hazineye yalnızca **aday** statüsünde girer. Doğrulama, kanıt ve editör kararıyla kaydedilir.
- Mevcut altın set her sürümde çalışır. Kaynaklı yanıtlar için sete beklenen kayıt kimliği, kanıtsız soru ve dönem/birim uyuşmazlığı örnekleri eklenir. Doğru kaynağa bağlanan iddialar, kanıt yokken doğru çekimserlik ve kayıtla birebir eşleşen sayılar ayrı raporlanır. Kaynaksız veya uydurulmuş sayı hedefi sıfırdır.
- Ticari kullanım için model kodu, ağırlıklar ve eğitim verisinin lisansı ayrı kaydedilir. Apache-2.0 ve MIT tercih edilir. Her veri kümesinin kullanım ve atıf koşulları eğitimden önce kontrol edilir.
- Denemeler ücretsiz kaynaklarla başlar. GPU eğitimi ve yerel sunucu için maliyet ölçülür. Ücretli işlem ayrıca onay gerektirir.

## Uygulama takvimi
| Dönem | Görevler |
|---|---|
| Aralık 2026 | #110/#113 testleri, erişim sorunları, ortak hazine, Restic ve geri yükleme, kaynak sağlık hafızası |
| Ocak 2027 | PyMuPDF/pdfplumber, PaddleOCR, Parquet/PyArrow, AGRIS/Unpaywall, bölgesel maliyet |
| Şubat–Mart | NetworkX/RDFLib, anlamsal arama, bilgi eksikliği, bilimsel çelişki, araştırma hafızası |
| Nisan–Haziran | SciPy/Statsmodels, OR-Tools/Pyomo, GeoPandas, iklim/toprak, ekonomik senaryolar, Haziran kaynaklı cevap pilotu |
| Temmuz–Aralık | RAG asistanı, cevap değerlendirmesi, erken uyarı, sorun atlası, API prototipi |
| 2028–2029 | Gerektiğinde PostgreSQL/pgvector, çok kullanıcılı hizmet, çok dilli araştırma, coğrafi analiz, kurumsal karar desteği |

## Uygulama talimatı
Mevcut motorları hedef işlevlerle eşleştir. Her motorun girdi, çıktı, bağımlılık, kaynak tüketimi ve bilgi katkısını kaydet. SOFTWARE_REGISTRY.json, ENGINE_TARGETS.json, ENGINE_DEPENDENCIES.json, SERVER_CAPACITY_PLAN.md, KNOWLEDGE_ARCHITECTURE.md, INSTALLATION_QUEUE.json ve INFRASTRUCTURE_PROGRESS.md oluştur. Kurulu, aktif, test, planlanan ve gereksiz durumlarını ayır. Önce mevcut ekonomik araştırma, kaynak erişimi, bilimsel veri, ortak hazine ve yedekleme eksiklerini gider. Ayrı PR, gerçek veri testi ve regresyon kontrolü olmadan birleştirme. 14 Aralık pilotunu koru. Ücretli hizmet veya sunucu satın alma; canlı site, Cloudflare ve diğer projelere yazma. Haftalık katkı, büyüme, erişim ve kapasite raporu üret. Yazılım lisanslarını ve uyumluluğu doğrula. Yeni altyapıyı ölçülebilir darboğaza bağla.
