# Pilot 16 — Patent fırsatları

**Soru:** Dünya tarım patentleri ve Ar-Ge projelerinden Türkiye için hangi yeni araştırma konuları çıkarılabilir (patent hakkı ihlali önerisi olmadan)?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-patent-arge-konulari-20261213T181139Z-afa6e510` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | bilim (tamam), teknoloji (tamam) |
| Kaynak | 3 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 179 |
| Veri | bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | soru kapsamında ekonomi motoru yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 8, düzey {'B2': 5, 'B3': 3} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 14 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 3 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 1.9 sn / 176.1 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Dünya tarım patentleri ve Ar-Ge projelerinden Türkiye için hangi yeni araştırma konuları çıkarılabilir (patent hakkı ihlali önerisi olmadan)?

Görev: `v7-patent-arge-konulari-20261213T181139Z-afa6e510` · iç analiz, yayın yok · 2026-12-13T18:11:39Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 1791 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 16 ms |  |
| 6 | Kaynak doğrulama | tamam | 0 ms |  |
| 7 | Bilimsel kanıt | tamam | 0 ms |  |
| 8 | Türkiye uyarlaması | tamam | 0 ms |  |
| 9 | Ekonomik hesap | tamam | 0 ms |  |
| 10 | Alternatif çözümler | tamam | 0 ms |  |
| 11 | Rapor ve grafik | bu belge | — |  |
| 12 | Belirsizlik ve saha ihtiyacı | tamam | 0 ms |  |
| 13 | Kalıcı hafıza adayları | tamam | 0 ms |  |

## Motorlar

| Motor | Durum | Süre | Eksik | Uyarı |
|---|---|---|---|---|
| bilim | tamam | 6 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 10 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Eksik bilgiler (3)

- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- patent veri tabanı erişimi (API ve lisans doğrulaması bekliyor): bu konu için uzman motor ya da veri yok
- TÜRKPATENT tarım sınıfı sayıları: bu konu için uzman motor ya da veri yok

## Bilimsel kanıt

Eşleşen kayıt 8; düzey {'B2': 5, 'B3': 3}; bulgu metni okunmamış 8. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- patent ailesi analizi: 0 kayıt; yapılmadı: okunmuş bulgu yok
- AB proje sonuçları: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 36, sayısal bulgu çıkan **14**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye** (2026, Irrigation and Drainage; lisans: cc-by) — https://doi.org/10.1002/ird.70110
  - verim: “The yields varied substantially, ranging between 14.1–27.6 t/ha in 2014 and 6.1–40.4 t/ha in 2015.”
  - ekonomik: “RW1 achieved the highest crop water productivity (24.0 and 23.0 kg/m 3, respectively), while RW1 and RW2 provided the greatest economic returns.”
  - ekonomik: “For sustainable and profitable rainfed farming, a plastic‐covered ridge‐furrow system with 1.2‐ 1.7‐m ridges and 0.3 m furrows is recommended as the most suitable method for the region.”
  - uygulanabilirlik: “For sustainable and profitable rainfed farming, a plastic‐covered ridge‐furrow system with 1.2‐ 1.7‐m ridges and 0.3 m furrows is recommended as the most suitable method for the region.”

- **Effectiveness of adult beekeeping training program: A case study in Türkiye** (2026, Heliyon; lisans: cc-by) — https://doi.org/10.1016/j.heliyon.2026.e44640
  - anlamlilik: “The findings indicate that the average knowledge score of adult beekeepers prior to the training was approximately 68.87, which increased by 18.6% to around 87.45 following the training (p < 0.05).”

- **Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Lands: A Case Study of t** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805
  - ekonomik: “The irrigated area expanded from 688 to 967 ha, and the Cost Recovery Ratio (CRR) increased from 113% to 298%.”
  - ekonomik: “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”
  - girdiler: “Although income per irrigated area declined slightly, income per unit volume of supplied irrigation water improved from 0.41 to 0.53 US$ m⁻³.”

- **Artificial intelligence in soil salinity monitoring and management: Current practices and future directions** (2026, Agronomy Journal; lisans: belirtilmemiş) — https://doi.org/10.1002/agj2.70441
  - verim: “Furthermore, AI‐integrated irrigation systems can reduce water use by up to 30% while increasing crop yields.”

- **Land Consolidation Effects on Irrigation Water Use Efficiency, Management and Economic Performance in a Collective Irrigation Agency: A Case Study From Türkiye** (2026, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70160
  - ekonomik: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”
  - girdiler: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”

- **Factors influencing producers' decisions to increase medicinal and aromatic plant production areas: The case of Denizli province** (2026, Tarım Ekonomisi Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.24181/tarekoder.1863221
  - ekonomik: “In case of any decrease in input costs, producers aged 70 years and over are less likely to increase their production areas than producers aged 20-40 years, and producers with non-agricultural income are less likely to increase their production areas than those without.”
  - ekonomik: “Increase in medical and aromatic plants sales prices Producers aged 70 and over are less likely to increase their production areas than producers aged 20-40, and producers with non-agricultural income are less likely to increase their production areas than those without.”

- **Patates Üretiminde Sertifikalı Tohum Kullanımını Etkileyen Faktörler ve Politika Tercihlerinin Analizi** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1947964
  - girdiler: “Bulgulara göre, sertifikalı tohum kullanan üreticilerin %76.74’ünün her yıl, %11.63’ünün ise iki yılda bir sertifikalı tohum kullanmayı tercih ettiği belirlenmiştir.”
  - girdiler: “Sertifikalı tohum kullanmayan üreticilerin %37.88’inin bu tohumu kullanmayı hiç tercih etmediği, hem sertifikalı hem de sertifikasız tohum kullanan üreticilerin yaklaşık yarısının 2–3 yılda bir sertifikalı tohum kullanımını tercih ettiği görülmüştür.”

- **Long-Term Evaluation of Irrigation Water Use and Agricultural Water Productivity in a Municipality-Operated Open-Canal Scheme: Evidence from Kütahya, Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i11.3195-3207.9094
  - ekonomik: “Scheme-level water economic productivity ranged from 0.30 to 1.45 US$ m⁻³.”
  - girdiler: “Official institutional records for the 2012–2025 period were used to analyse irrigated crop pattern, irrigation water diverted from the source into the irrigation network, crop-based irrigation water productivity, and water economic productivity.”

- **Professional Roles of Agrochemical Dealers in Pest Management: Implications for IPM Adoption in Southeastern Anatolia, Türkiye** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1880978
  - girdiler: “While making pesticide recommendations, 85% of dealers prioritize registered products specific to pests, and 86% follow label dosages.”

- **Amino Acid and Fatty Acid Profiles of Microalgae Cultivated in Aquaponics Remineralized Sludge Water** (2025, Aquaculture Studies; lisans: belirtilmemiş) — https://doi.org/10.4194/aquast2087
  - anlamlilik: “Among the 171 amino acid comparisons across different culture media, only five (aspartic acid, alanine, cysteine, phenylalanine, and isoleucine in Botryococcus braunii) exhibited statistically significant differences (P<0.05), suggesting that the overall amino acid composition remained relatively s…”

- **Evaluation of Irrigation Efficiency and Economic Performance: A Case Study of the Eskişehir Water User Association** (2025, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70008
  - ekonomik: “In terms of economic assessments, the return on investment ranged from 146% to 39%, the ratio of maintenance costs to revenue varied between 54% and 21%, and the water fee collection performance was recorded between 96% and 46%.”
  - ekonomik: “The annual total agricultural production value was calculated to be between 86,188 × 10 3 US$ and 46,187 × 10 3 US$.”
  - girdiler: “The findings indicate that the total volume of distributed irrigation water varied between 103 × 10 6 m 3 and 28 × 10 6 m 3 over the years.”
  - girdiler: “The amount of irrigation water per unit area ranged from 6207 to 1670 m 3 ha −1, whereas the annual water supply ratio fluctuated between 1.13 and 0.24.”

- **A Research on Satisfaction and Expectations of Sunflower Producers in Edirne Province Regarding Agricultural Extension and Advisory Services** (2025, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1649706
  - girdiler: “The findings reveal that only 35.8% of the producers benefit from professional agricultural advisory services, while the majority of them obtain free information from seed and pesticide dealers.”

- **A Survey on Irrigation Practices of Olive Growing Farmers in Akhisar and Saruhanli Districts of Manisa Province** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i12.4242-4251.8414
  - verim: “It has been determined that irrigation conditions have a positive effect on vegetative and generative development (about 90%) of olive trees, fruit set and size increase, awareness of farmers about the importance of irrigation has been raised (around 85%), and irrigation practices have increased th…”
  - ekonomik: “It has been determined that irrigation conditions have a positive effect on vegetative and generative development (about 90%) of olive trees, fruit set and size increase, awareness of farmers about the importance of irrigation has been raised (around 85%), and irrigation practices have increased th…”

- **The Effect of Sodic Water Type on the Chemical Properties of Calcareous Soil in Semi-Arid Irrigated Land** (2024, Soil Systems; lisans: cc-by) — https://doi.org/10.3390/soilsystems8010010
  - girdiler: “Irrigation water with two high sodium adsorption ratios (SAR = 20 and 40) and electrical conductivity (EC < 3 dS m−1) was prepared using NaCl and NaHCO3 salts.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **179** yayın; 2010 sonrası 169, açık erişim 147. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Factors influencing the adoption of information and communication technologies by farmers: the case of Yozgat province in Türkiye | Quality & Quantity | cc-by | https://doi.org/10.1007/s11135-026-02960-2 |
| 2026 | The relationship of digitalization, industrialization, financial freedom and institutional quality with economic complexity: A panel data an | Central Bank Review | cc-by-nc-nd | https://doi.org/10.1016/j.cbrev.2026.100241 |
| 2026 | Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye | Irrigation and Drainage | cc-by | https://doi.org/10.1002/ird.70110 |
| 2026 | Effectiveness of adult beekeeping training program: A case study in Türkiye | Heliyon | cc-by | https://doi.org/10.1016/j.heliyon.2026.e44640 |
| 2026 | Türkiye’de orman mühendisliği bölümlerindeki hukuk dersleri: durum analizi, kapsam ve boşluklar | Ormancılık Araştırma Dergisi | cc-by-nd | https://doi.org/10.17568/ogmoad.1762134 |
| 2026 | Performance assessment of the Devegeçidi irrigation scheme based on irrigation performance indicators under climatic variability (2019–2024) | International Journal of Agriculture Environment a | cc-by | https://doi.org/10.31015/jaefs.2026.1.22 |
| 2026 | Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Land | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805 |
| 2026 | Field Calibration of Flow over Tilting Weirs in Canals | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10615 |
| 2026 | Artificial intelligence in soil salinity monitoring and management: Current practices and future directions | Agronomy Journal | belirtilmemiş | https://doi.org/10.1002/agj2.70441 |
| 2026 | Assessment of spatiotemporal trends in groundwater depth and salinity through GIS‐based geostatistical analysis: The case of Aksu Irrigation | River | cc-by | https://doi.org/10.1002/rvr2.70052 |
