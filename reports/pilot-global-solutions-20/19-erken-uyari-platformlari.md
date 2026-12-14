# 19 — Tarımsal bilgi ve erken uyarı platformları

**Durum:** kısmi (saha/meta-analiz düzeyinde bulgu 0 (<3)) · tarama 2026-12-13T21:26:00Z

> Kanıt yalnız “bulgu” sınıfındaki cümledir (sayı + etki + karşılaştırma, soruyla ilişkili). DOI kanıt sayılmaz. Özet ve tam metin ayrı gösterilir. Alıntılar doğrulanmamış adaydır; hazineye yazılmadı. Maliyet hesabı yapılmadı.

**Soru:** Hastalık, iklim ve üretim erken uyarı ile karar destek platformları nerede kullanılıyor ve sahada ne kadar doğru?

## 1. Dünyada hangi sorun yaşanıyor?

Kuraklık, don, sıcak dalgası, hastalık ve zararlı salgınları çiftçiye geç ulaşan uyarılar nedeniyle büyük kayıplara yol açıyor. Bir derlemeye göre kamu müdahalesi çoğu zaman geç ve etkisiz kalıyor (10.13140/rg.2.2.16628.30082).

## 2. Sorunun bilimsel nedenleri

Uyarı sistemleri çoğunlukla meteorolojik veriden yola çıkıyor ama ürün, evre ve yerel koşulla bağlantı zayıf. Model doğruluğu laboratuvar veri setinde yüksek, sahada düşük: 2026 tarihli iki çalışma 'algoritma doğruluğundan saha hazırlığına' geçişi ana sorun olarak tanımlıyor (10.3390/insects17101009, 10.3389/fpls.2026.1899310).

## 3. Hangi ülkeler çözüm geliştirmiş?

OpenAlex'te konu sorgusunun (İngilizce, 2010+) yazar ülkesi dağılımı — yayın sayısı, çözüm başarısı değil:

United States 1649, India 1349, China 1226, United Kingdom 947, Italy 572, Germany 520, South Africa 492, France 464, Australia 441, Netherlands 419, Spain 383, Nigeria 376

Türkiye adresli yayın: 196.

## 4. Hangi kurumlar araştırma yürütmüş?

CGIAR 213, Wageningen University & Research 191, Institut National de Recherche pour l'Agriculture, l'Alimentation et l'Environnement 144, Chinese Academy of Sciences 140, Centre National de la Recherche Scientifique 138, State Council of the People's Republic of China 135, University of London 130, Helmholtz Association of German Research Centres 118, Ministry of Agriculture and Rural Affairs 115, Indian Council of Agricultural Research 113, University of KwaZulu-Natal 98, United Nations 97

## 5. Hangi teknolojiler denenmiş?

Tarımsal kuraklık erken uyarı sistemleri: FEWS NET (30 yılı aşkın; 10.1175/bams-d-17-0233.1), Güney Afrika ADEWS 2023/24 ani kuraklığını izledi (10.1016/j.envdev.2025.101253), Afganistan AF-DEWS (IWMI; 10.5337/2023.223), TAMSAT-ALERT (10.1002/met.2149). Hastalık tahmin ve karar destek: Brezilya Santa Catarina elma hastalıkları uyarı sistemi (10.22491/rac.2019.v32n1.12), yaban mersini antraknozu karar destek sisteminin iki sezonluk saha doğrulaması (10.1094/pdis-09-20-1961-re), buğday yanıklığı (wheat blast) için hava tahmini tabanlı uyarı (10.1016/j.cliser.2025.100589). Uzaktan algılamalı zararlı izleme: Çin'de pas ve çekirge enfeksiyon alanı tahmini R² > 0,87 (10.1109/jstars.2020.3013340, model). Bu bir uyum ölçüsüdür, sahadaki kayıp azalması değildir. Hıyarda havadaki patojen aerosolünün partikül sensörüyle tahmini (10.3390/plants15162510, sera).

İlgili yayınların çalışma türü: belirsiz 46, model/benzetim 19, derleme 10, saha denemesi 2, laboratuvar 2, sistematik derleme 1, sera/saksı 1, anket/gözlem 1.

## 6. Gerçek saha sonuçları

### Saha denemesi ve meta-analiz düzeyi (özet)

- Bu düzeyde bulgu yok.

### Diğer düzeyler (sera, laboratuvar, model; özet)

- “Under climate change emission scenarios SSP245/SSP585, future potato yield reduction rates in northern China remain relatively stable compared to current climate condition except a 20% decrease in yield reduction rate in the northern agro-pastoral ecotone under the SSP585 scenario during 20712100.” — model/benzetim; birim: 20% — https://doi.org/10.1016/j.agwat.2026.110302
- “Experiments show that the hybrid CBAM + ResNet50 + SMO model achieves 99.6% accuracy for crop disease classification on a three-class configuration of the PlantVillage dataset and maintains consistently higher accuracy than strong baseline in a 38-class setting, with statistically significant resul…” — belirsiz; birim: 98.88%, 99.6% — https://doi.org/10.1038/s41598-026-49002-3

### Tam metinden

- Tam metinden bulgu çıkmadı.

## 7. Başarısız ya da etkisiz yöntemler

- Özetlerde etkisiz/başarısız sonuç cümlesi bulunmadı (bu, başarısızlık olmadığı anlamına gelmez).

Yaban mersini çalışmasında modelin önerileri standart programa eşit etkili hastalık kontrolü sağladı, bazı durumlarda daha az ilaçlamayla. Bu bir başarı; ama üstünlük değil eşdeğerlik (10.1094/pdis-09-20-1961-re). Derin öğrenme modellerinin %99,6 gibi doğrulukları PlantVillage gibi laboratuvar veri setlerinde ölçülüyor (10.1038/s41598-026-49002-3). Saha performansı genellikle raporlanmıyor; bu yüzden üretici ve model iddiaları ayrı tutuldu. Kuzey Çin patates modelinde kuraklık indeksleri verim kaybını sınırlı açıkladı: RMI için R² 0,48, SPI için 0,09 (10.1016/j.agwat.2026.110302). Bu taramada, uyarı sisteminin çiftçi kararını ve kaybı ölçülü biçimde değiştirdiğini gösteren saha çalışması bulunamadı; bu en önemli boşluk.

## 8. Türkiye'de benzer araştırma var mı?

- Three-dimensional copula framework for early warning of agricultural droughts using meteorological drought and vegetation health conditions (2024) https://doi.org/10.1080/02626667.2024.2326187

## 9. Türkiye'nin hangi bölgelerine uygulanabilir? (öneri — kanıtla kesinleşmedi)

Türkiye'de meteorolojik ve hidrolojik kuraklık verisiyle tarımsal kuraklık erken uyarısı için kopula çerçevesi geliştirilmiş (10.1080/02626667.2024.2326187). OpenAlex'te 196 Türkiye adresli yayın var. İç Anadolu (kuraklık), Malatya-Niğde (don), Ege ve Akdeniz (hastalık: elma karalekesi, zeytin halkalı leke) ilk pilotlar olabilir. Uyarının üreticiye ulaşma ve uygulanma oranı ölçülmeli. Öneridir.

## 10. Hangi yeni araştırmalar yapılmalı?

- Türkiye'de bir uyarı sisteminin (ör. don ya da hastalık) çiftçi kararını ve kaybı ne kadar değiştirdiğinin saha ölçümü.
- Laboratuvar doğruluğu yüksek hastalık modellerinin Türkiye sahasında bağımsız doğrulaması.
- Kuraklık indekslerinin ürün verim kaybını açıklama gücünün Türkiye için karşılaştırılması.

## 11. AgroEngine hangi yetenekleri kazanmalı?

- Uyarı kaynağı, model doğruluğu ve saha doğrulaması durumunu ayrı alanlarda tutan uyarı kaydı.
- Don, sıcak stres, kuraklık ve hastalık uyarılarını tek katmanda birleştirme; her uyarıda kaynak ve belirsizlik.

## Kaynakça (ilgili, kanıt düzeyine göre)

1. From detection accuracy to safety assurance in intelligent plant health early warning systems. (2026) — saha denemesi — https://doi.org/10.3389/fpls.2026.1899310
2. Multimodal Deep Learning and Foundation Models for Early Detection and Forecasting of Plant Diseases. (2026) — sistematik derleme — https://doi.org/10.3390/plants15172564
3. Validation of a Decision Support System for Blueberry Anthracnose and Fungicide Sensitivity of <i>Colletotrichum gloeosporioides</i> Isolates (2021) — saha denemesi — https://doi.org/10.1094/pdis-09-20-1961-re
4. Beyond Algorithmic Accuracy: Field Readiness, Ecological Intelligence and Real-World Validation of Artificial Intelligence for Insect Pest Management. (2026) — laboratuvar — https://doi.org/10.3390/insects17101009
5. Early Warning of Cucumber Angular Leaf Spot by Estimating Airborne Pathogen Aerosols with Particulate Matter Sensors. (2026) — sera/saksı — https://doi.org/10.3390/plants15162510
6. ARTIFICIAL INTELLIGENCE FOR PLANT DISEASE DETECTION, MONITORING, AND FORECASTING: ADVANCES, CHALLENGES, AND FUTURE GAPS (2026) — laboratuvar — https://doi.org/10.47820/recima21.v7i6.7842
7. Integrating drought indices and machine learning approaches to predict rainfed potato yield in North China (2026) — model/benzetim — https://doi.org/10.1016/j.agwat.2026.110302
8. Automatic System for Crop Pest and Disease Dynamic Monitoring and Early Forecasting (2020) — model/benzetim — https://doi.org/10.1109/jstars.2020.3013340
9. AI-Based Early Warning System for Disease Forecasting in Integrated Aquaculture–Agriculture Systems (2026) — model/benzetim — https://aasrresearch.com/index.php/NJSARI/article/view/204
10. Climate-Driven Pest and Disease Emergence in Cropping Systems: Risks, Early Warning and Resilient Crop Protection (2026) — derleme — https://doi.org/10.9734/bpi/bsrdi/v2/8015
11. DAPR-AM-Net: an end-to-end smart farming system powered by dual-attention progressive refinement and adaptive MixUp for explainable tomato leaf disease classification and forecasting. (2026) — model/benzetim — https://doi.org/10.1186/s13007-026-01556-z
12. A Digital Decision Support Framework Integrating SARIMA and Intelligent Algorithms for Proactive Phytopathogen Forecasting: A Case Study on Late Blight (2026) — model/benzetim — https://doi.org/10.14569/ijacsa.2026.01710115
13. Artificial Intelligence and Predictive Modeling for Plant Disease Forecasting: Concepts and Techniques (2026) — model/benzetim — https://doi.org/10.5281/zenodo.23392786
14. FitoView: A Decision Support Application Integrating Weather Forecasts and CNNs for Plant Disease Classification and Severity Assessment - Case Study on Cercospora Leaf Spot in Chili Pepper (2026) — model/benzetim — https://doi.org/10.21203/rs.3.rs-10449818/v1
15. Agrometeorological hazards associated with crop yield variability and severe losses in Sub-Saharan Africa (2026) — model/benzetim — https://doi.org/10.1088/1748-9326/ae3dff
16. A Review on Drought Disasters of Winter Wheat in China (2026) — derleme — https://doi.org/10.11898/1001-7313.20260101
17. Coupled drought–land use dynamics and agricultural resilience in mainland Southeast Asia (2026) — derleme — https://doi.org/10.1088/1748-9326/aea91b
18. Integrating disaster risk reduction and early warning systems into agricultural systems and the role of crop model prediction (2026) — model/benzetim — https://doi.org/10.1016/b978-0-443-41741-2.00018-1
19. Climate change and poultry production in Africa: a systematic scoping review of climate resilience and adaptation strategies. (2026) — derleme — https://doi.org/10.1016/j.psj.2026.107634
20. Progress in green control of maize ear rot and its toxin contamination. (2026) — derleme — https://doi.org/10.1080/21501203.2026.2688589
21. Current Status and Trends of Application Scenarios and Industrial Development in the Agricultural Low-Altitude Economy (2025) — model/benzetim — https://doi.org/10.12133/j.smartag.sa202507014
22. On the methods for impact-based early warning of agricultural drought (2025) — derleme — https://doi.org/10.1360/tb-2024-1242
23. The 2023/24 summer drought tracked by the Agricultural Drought Early Warning System (ADEWS) for South Africa (2025) — model/benzetim — https://doi.org/10.1016/j.envdev.2025.101253
24. Three-dimensional copula framework for early warning of agricultural droughts using meteorological drought and vegetation health conditions (2024) — model/benzetim — https://doi.org/10.1080/02626667.2024.2326187
25. Afghanistan Drought Early Warning Decision Support (AF-DEWS) Tool (2023) — derleme — https://doi.org/10.5337/2023.223

## Sayılar, motorlar, erişim

- Ham sonuç 304 · tekil aday 164 · ilgili 82 · belirsiz (tarım bağlamı yok) 18 · dışlanan 94
- Özeti olan ilgili yayın 75 · bulgu cümlesi: özet 2, tam metin 0
- Tam metin: denenen 2, okunan 2 — 10.3389/fpls.2026.1899310: okundu; 10.3390/plants15172564: okundu
- Dışlanan örnekleri: Akıllı Tarım Uygulamaları için Yapay Zekâ Destekli Dijital İzleme ve Karar Destek Modeli [konu ya da çözüm terimi yok]; Sepsis Erken Tespiti için Açıklanabilir Makine Öğrenmesi Tabanlı Klinik Karar Destek Sistemi: SepsisRisk [dışlama terimi: patient]; Tütün kullanımının farmakoterapiye etkileri: Klinik karar destek sistemi ile entegre yenilikçi bir yaklaşım [dışlama terimi: hasta]; Vague Set–Driven Decision Support System for Early Warning of Water Quality Deterioration in Aquaculture [konu ya da çözüm terimi yok]; Orman Yangınlarının Yönetimi: Karar Destek Sistemleri, Operasyonel Yönetim ve Tahmin Modelleri [konu ya da çözüm terimi yok]
- Motorlar: app.cozum_kesfi.kesfet (OpenAlex, Crossref, DOAJ, Semantic Scholar; 8 dil), Europe PMC araması (İngilizce) ve tam metin API'si, OpenAlex kurum/ülke gruplaması, pdfplumber; ilgi ve kanıt denetimi scripts/global_cozumler20.py.
- Süre 208.8 sn · süreç bellek tepesi 218.0 MB
- Erişilemeyen: semanticscholar/en: HTTP 429: 2 yeniden denemeden sonra sürdü; semanticscholar/en: HTTP 429: 2 yeniden denemeden sonra sürdü; semanticscholar/en: HTTP 429: 2 yeniden denemeden sonra sürdü. SciELO arama: search.scielo.org: robots.txt yasaklıyor; HAL arama: api.archives-ouvertes.fr/search: robots.txt yasaklıyor; Zenodo API: zenodo.org/api: robots.txt yasaklıyor (OAI yalnız toplu hasat); DergiPark arama: dergipark.org.tr/search: robots.txt yasaklıyor; AGRIS arama: agris.fao.org/search: robots izinli, sunucu bot doğrulaması istiyor (HTTP 403)

## Güvenilirlik

Bulgular özet düzeyinde otomatik seçildi; kaynağında okunmadan kullanılmamalıdır.
