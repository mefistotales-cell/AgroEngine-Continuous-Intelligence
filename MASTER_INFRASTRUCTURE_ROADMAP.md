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

## Yapay zekâ katmanı (editör kararı, 8 Aralık 2026)
İlke: Sıfırdan model eğitilmez. Yapay zekâ, ortak bilgi hazinesinin üstünde çalışan, kaynak gösteren ve kanıt yoksa cevap vermeyen bir katmandır. Model değiştirilebilir; değer hazinede ve editör kararlarındadır. Her aşama bir öncekinin ölçülen sonucuna bağlıdır.

| Aşama | Dönem | Kapsam | Başarı ölçütü | Bağımlılık |
|---|---|---|---|---|
| 1. Yapay zekâsız akıllı arama | Ocak–Mart 2027 | Küçük çok dilli anlam (embedding) modeli, CPU (ONNX Runtime); anlam + kelime araması birlikte; vektörler DuckDB'de; mükerrer yakalama ve AGROVOC kavram bağlama | Mükerrer oranı <%2; altın sette doğru kaydı ilk 5'te bulma | Doğrulanmış kayıt sayımı, 14 Aralık pilotu |
| 2. Kaynaklı cevap motoru | Haziran 2027 | Soru → hazineden kayıtlar → mevcut AI Router yalnızca bu kayıtlarla cevap yazar; her cümlede kayıt kimliği ve kaynak; sayılar kayıttan kopyalanır, modele ürettirilmez; kanıt yoksa "kaynak yok". Yapay zekâ erişilemezse sıralı kanıt listesi döner. | Kaynak gösterme doğruluğu ≥%98; uydurma sayı 0; kanıtsız soruda ret | Aşama 1 |
| 3. Bize özel küçük modeller | 2027 ikinci yarı | Editör kararlarından (`editor_correction`, `recommendation_outcome`) eğitilen dar görev modelleri: ilgi sınıflama, maliyet kalemi çıkarımı, Türkiye'ye uyarlanabilirlik puanı, Türkçe tarım terimleri | Altın sette büyük modelle eşit ya da daha iyi; daha düşük maliyet ve süre | Birkaç bin etiketli örnek |
| 4. Kendi sunucumuzda model | 2028, ihtiyaç olursa | Yerel model (Ollama / llama.cpp); veri dışarı çıkmaz, sağlayıcı bağımlılığı kalkar | Gerçek kullanım ve kurumsal talep ölçümü | Sunucu kapasite planı |

Değişmez kurallar:
- Yapay zekânın ürettiği hiçbir şey hazineye "doğrulandı" olarak girmez; durum `aday` olur (ortak kanıt sözleşmesi).
- Kaynaksız sayı olmaz; uydurma sayı oranı hedefi 0.
- Her sürüm `config/golden_set.json` ile ölçülür: kaynak doğruluğu, kanıtsız soruda ret, sayı doğruluğu. Ölçülmeyen sürüm devreye alınmaz.
- Model ve eğitim verisi lisansı kayıt altındadır; ticari hizmet hedefi nedeniyle açık lisanslı (Apache-2.0, MIT gibi) modeller tercih edilir.
- Eğitim için ücretli GPU gerekirse önce editör onayı alınır; varsayılan ücretsiz seçeneklerdir.
- Yapay zekânın kalitesi hazinenin kalitesini aşamaz: önce doğrulanmış kayıt sayımı ve pilot, sonra aşama 1.

## Sunucu kapasitesi
- Mevcut: 4 vCPU, 4 GB RAM, GPU yok; ağır işlemler sırayla.
- Gerektiğinde 2027: 8–16 vCPU, 16–32 GB RAM, 250–500 GB NVMe.
- Talep oluşursa 2028–2029: 16–32 çekirdek, 64–128 GB RAM, 1–4 TB NVMe; GPU yalnızca gerekirse.
Bunlar satın alma talimatı değil, ölçüme bağlı planlama seçenekleridir.

## Uygulama takvimi
| Dönem | Görevler |
|---|---|
| Aralık 2026 | #110/#113 testleri, erişim sorunları, ortak hazine, Restic ve geri yükleme, kaynak sağlık hafızası |
| Ocak 2027 | PyMuPDF/pdfplumber, PaddleOCR, Parquet/PyArrow, AGRIS/Unpaywall, bölgesel maliyet |
| Şubat–Mart | NetworkX/RDFLib, anlamsal arama, bilgi eksikliği, bilimsel çelişki, araştırma hafızası |
| Nisan–Haziran | SciPy/Statsmodels, OR-Tools/Pyomo, GeoPandas, iklim/toprak, ekonomik senaryolar |
| Temmuz–Aralık | RAG asistanı (Yapay zekâ katmanı aşama 2–3), cevap değerlendirmesi, erken uyarı, sorun atlası, API prototipi |
| 2028–2029 | Gerektiğinde PostgreSQL/pgvector, çok kullanıcılı hizmet, çok dilli araştırma, coğrafi analiz, kurumsal karar desteği |

## Uygulama talimatı
Mevcut motorları hedef işlevlerle eşleştir. Her motorun girdi, çıktı, bağımlılık, kaynak tüketimi ve bilgi katkısını kaydet. SOFTWARE_REGISTRY.json, ENGINE_TARGETS.json, ENGINE_DEPENDENCIES.json, SERVER_CAPACITY_PLAN.md, KNOWLEDGE_ARCHITECTURE.md, INSTALLATION_QUEUE.json ve INFRASTRUCTURE_PROGRESS.md oluştur. Kurulu, aktif, test, planlanan ve gereksiz durumlarını ayır. Önce mevcut ekonomik araştırma, kaynak erişimi, bilimsel veri, ortak hazine ve yedekleme eksiklerini gider. Ayrı PR, gerçek veri testi ve regresyon kontrolü olmadan birleştirme. 14 Aralık pilotunu koru. Ücretli hizmet veya sunucu satın alma; canlı site, Cloudflare ve diğer projelere yazma. Haftalık katkı, büyüme, erişim ve kapasite raporu üret. Yazılım lisanslarını ve uyumluluğu doğrula. Yeni altyapıyı ölçülebilir darboğaza bağla.
