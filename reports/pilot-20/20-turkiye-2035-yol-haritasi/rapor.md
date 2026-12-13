# Pilot 20 — Türkiye 2035 yol haritası

**Soru:** Türkiye'de hangi tarımsal teknolojiler yerli olarak geliştirilebilir; araştırma açığı, sanayi altyapısı ve üretici talebi nerede örtüşüyor?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-turkiye-teknoloji-20261213T181151Z-71175e6b` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | bilim (tamam), teknoloji (tamam) |
| Kaynak | 3 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 233 |
| Veri | bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | soru kapsamında ekonomi motoru yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 11, düzey {'B2': 4, 'B3': 7} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 16 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 2 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 2.7 sn / 172.2 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de hangi tarımsal teknolojiler yerli olarak geliştirilebilir; araştırma açığı, sanayi altyapısı ve üretici talebi nerede örtüşüyor?

Görev: `v7-turkiye-teknoloji-20261213T181151Z-71175e6b` · iç analiz, yayın yok · 2026-12-13T18:11:51Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2562 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 17 ms |  |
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
| bilim | tamam | 7 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 10 ms | 0 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Eksik bilgiler (2)

- yerli sanayi kapasitesi envanteri: bu konu için uzman motor ya da veri yok
- Türkiye patent ve proje sayıları: bu konu için uzman motor ya da veri yok

## Bilimsel kanıt

Eşleşen kayıt 11; düzey {'B2': 4, 'B3': 7}; bulgu metni okunmamış 11. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- hassas tarım bileşenleri: 0 kayıt; yapılmadı: okunmuş bulgu yok
- sera otomasyonu: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 36, sayısal bulgu çıkan **16**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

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

- **Effects of Microchip Technology and Different Sperm Preparation Methods on In vitro Fertilization and Blastocyst Rates in Bovine Embryo Production** (2026, Livestock Studies; lisans: cc-by-nc-sa) — https://doi.org/10.46897/livestockstudies.1916562
  - anlamlilik: “The results showed that cleavage rates at 24-48 hours for the Microchip, Brackett & Oliphant, Percoll Gradient, and Swim-Up methods were 57.7%, 35.5%, 23.4%, and 17.1%, respectively, with statistically significant differences among groups (p < 0.05).”
  - anlamlilik: “On day 7 of culture, blastocyst development rates were determined to be 41.02% for the Microchip method, 22.6% for BO washing, 14.3% for the Percoll Gradient, and 15.9% for the Swim-Up method, with statistically significant differences among the groups (p < 0.05).”

- **Land Consolidation Effects on Irrigation Water Use Efficiency, Management and Economic Performance in a Collective Irrigation Agency: A Case Study From Türkiye** (2026, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70160
  - ekonomik: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”
  - girdiler: “The delivered water per unit of irrigated area ranged from 3394 to 4310 m 3 ha −1, while the highest observed economic water productivity values in the post‐LCP period reached US$0.59 m −3 for income per unit of irrigation water delivered into the network and US$0.26 m −3 for income per unit of cro…”

- **Factors influencing producers' decisions to increase medicinal and aromatic plant production areas: The case of Denizli province** (2026, Tarım Ekonomisi Dergisi; lisans: cc-by-nc-nd) — https://doi.org/10.24181/tarekoder.1863221
  - ekonomik: “In case of any decrease in input costs, producers aged 70 years and over are less likely to increase their production areas than producers aged 20-40 years, and producers with non-agricultural income are less likely to increase their production areas than those without.”
  - ekonomik: “Increase in medical and aromatic plants sales prices Producers aged 70 and over are less likely to increase their production areas than producers aged 20-40, and producers with non-agricultural income are less likely to increase their production areas than those without.”

- **Patates Üretiminde Sertifikalı Tohum Kullanımını Etkileyen Faktörler ve Politika Tercihlerinin Analizi** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1947964
  - girdiler: “Bulgulara göre, sertifikalı tohum kullanan üreticilerin %76.74’ünün her yıl, %11.63’ünün ise iki yılda bir sertifikalı tohum kullanmayı tercih ettiği belirlenmiştir.”
  - girdiler: “Sertifikalı tohum kullanmayan üreticilerin %37.88’inin bu tohumu kullanmayı hiç tercih etmediği, hem sertifikalı hem de sertifikasız tohum kullanan üreticilerin yaklaşık yarısının 2–3 yılda bir sertifikalı tohum kullanımını tercih ettiği görülmüştür.”

- **Important Post‐Harvest Characteristics of Some Kiwifruits Dried Using Innovative Technology** (2026, Food Science & Nutrition; lisans: cc-by) — https://doi.org/10.1002/fsn3.72128
  - ekonomik: “In addition, not only small fruits (under 80-90 g) but also normal-sized fruits can be sold at higher prices and provide more profit to their growers if they are dried in addition to fresh consumption.”

- **Long-Term Evaluation of Irrigation Water Use and Agricultural Water Productivity in a Municipality-Operated Open-Canal Scheme: Evidence from Kütahya, Türkiye** (2026, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v14i11.3195-3207.9094
  - ekonomik: “Scheme-level water economic productivity ranged from 0.30 to 1.45 US$ m⁻³.”
  - girdiler: “Official institutional records for the 2012–2025 period were used to analyse irrigated crop pattern, irrigation water diverted from the source into the irrigation network, crop-based irrigation water productivity, and water economic productivity.”

- **Professional Roles of Agrochemical Dealers in Pest Management: Implications for IPM Adoption in Southeastern Anatolia, Türkiye** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1880978
  - girdiler: “While making pesticide recommendations, 85% of dealers prioritize registered products specific to pests, and 86% follow label dosages.”

- **Replication package for "Smart but not yet wise? A three-pillar regional assessment of farm digitalisation in Europe"** (2026, Zenodo (CERN European Organization for Nuclear Research); lisans: cc-by) — https://doi.org/10.5281/zenodo.24108054
  - ekonomik: “It also corrects how suppressed Eurostat cells are handled (treated as missing instead of zero) and how the regional economic accounts of Mazowieckie are used (Eurostat reports them under PL92, with zeros for PL91), which changes some results of version 1.0.0, and adds the script that draws the gra…”

- **Tipleri ve Teknolojik Düzeyleri Farklı Seraların Karşılaştırmalı Yatırım Analizi** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i5.1099-1108.7486
  - ekonomik: “Anket yoluyla elde edilen verilerde; net kar domates üretilen plastik sera işletmelerinde 9.814,15 TL/da, topraksız sera işletmelerinde 109.532,91 TL/da, biber üretilen plastik sera işletmelerinde 5.522,14 TL/da, hıyar üretilen cam sera işletmelerinde 10.460,53 TL/ da belirlenmiştir.”
  - ekonomik: “Benzer şekilde fayda masraf oranı topraksız domates seralarında 2,05 ve plastik domates seralarında 1,13 hesaplanmıştır.”

- **Amino Acid and Fatty Acid Profiles of Microalgae Cultivated in Aquaponics Remineralized Sludge Water** (2025, Aquaculture Studies; lisans: belirtilmemiş) — https://doi.org/10.4194/aquast2087
  - anlamlilik: “Among the 171 amino acid comparisons across different culture media, only five (aspartic acid, alanine, cysteine, phenylalanine, and isoleucine in Botryococcus braunii) exhibited statistically significant differences (P<0.05), suggesting that the overall amino acid composition remained relatively s…”

- **Evaluation of Irrigation Efficiency and Economic Performance: A Case Study of the Eskişehir Water User Association** (2025, Irrigation and Drainage; lisans: belirtilmemiş) — https://doi.org/10.1002/ird.70008
  - ekonomik: “In terms of economic assessments, the return on investment ranged from 146% to 39%, the ratio of maintenance costs to revenue varied between 54% and 21%, and the water fee collection performance was recorded between 96% and 46%.”
  - ekonomik: “The annual total agricultural production value was calculated to be between 86,188 × 10 3 US$ and 46,187 × 10 3 US$.”
  - girdiler: “The findings indicate that the total volume of distributed irrigation water varied between 103 × 10 6 m 3 and 28 × 10 6 m 3 over the years.”
  - girdiler: “The amount of irrigation water per unit area ranged from 6207 to 1670 m 3 ha −1, whereas the annual water supply ratio fluctuated between 1.13 and 0.24.”

- **A Research on Satisfaction and Expectations of Sunflower Producers in Edirne Province Regarding Agricultural Extension and Advisory Services** (2025, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1649706
  - girdiler: “The findings reveal that only 35.8% of the producers benefit from professional agricultural advisory services, while the majority of them obtain free information from seed and pesticide dealers.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **233** yayın; 2010 sonrası 223, açık erişim 189. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Factors influencing the adoption of information and communication technologies by farmers: the case of Yozgat province in Türkiye | Quality & Quantity | cc-by | https://doi.org/10.1007/s11135-026-02960-2 |
| 2026 | The relationship of digitalization, industrialization, financial freedom and institutional quality with economic complexity: A panel data an | Central Bank Review | cc-by-nc-nd | https://doi.org/10.1016/j.cbrev.2026.100241 |
| 2026 | Effect of Ridge Width in Plastic‐Covered Rainwater Harvesting System on Watermelon Yield and Profitability in Northern Türkiye | Irrigation and Drainage | cc-by | https://doi.org/10.1002/ird.70110 |
| 2026 | Advances in Ozone Oxidation Technology: Mechanisms, Applications, and Challenges in Postharvest Fruit Preservation | Comprehensive Reviews in Food Science and Food Saf | belirtilmemiş | https://doi.org/10.1111/1541-4337.70437 |
| 2026 | Effectiveness of adult beekeeping training program: A case study in Türkiye | Heliyon | cc-by | https://doi.org/10.1016/j.heliyon.2026.e44640 |
| 2026 | Türkiye’de orman mühendisliği bölümlerindeki hukuk dersleri: durum analizi, kapsam ve boşluklar | Ormancılık Araştırma Dergisi | cc-by-nd | https://doi.org/10.17568/ogmoad.1762134 |
| 2026 | Performance assessment of the Devegeçidi irrigation scheme based on irrigation performance indicators under climatic variability (2019–2024) | International Journal of Agriculture Environment a | cc-by | https://doi.org/10.31015/jaefs.2026.1.22 |
| 2026 | Performance Evaluation of Irrigation Efficiency, Managerial Effectiveness, and Water Economic Productivity in Consolidated Agricultural Land | Turkish Journal of Agriculture - Food Science and  | cc-by-nc | https://doi.org/10.24925/turjaf.v14i5.1366-1376.8805 |
| 2026 | Field Calibration of Flow over Tilting Weirs in Canals | Journal of Irrigation and Drainage Engineering | belirtilmemiş | https://doi.org/10.1061/jidedh.ireng-10615 |
| 2026 | Artificial intelligence in soil salinity monitoring and management: Current practices and future directions | Agronomy Journal | belirtilmemiş | https://doi.org/10.1002/agj2.70441 |

## Yol haritası için kanıt envanteri (öteki 19 pilot)

Bu bölüm yol haritası önerisi değildir; 19 pilotun kanıt ve eksik durumunu sayar. Hedef, takvim ya da yatırım tutarı kaynaksız yazılmaz.

| # | Pilot | Durum | Özetten bulgulu yayın | Maliyet yayını (2020+) | Eksik |
|---|---|---|---|---|---|
| 1 | Süt maliyeti | tamamlandı | 11 | 12 (10) | 12 |
| 2 | Besi yem dönüşümü | tamamlandı | 18 | 7 (1) | 12 |
| 3 | Yerli soya alternatifleri | tamamlandı | 24 | 1 (1) | 11 |
| 4 | Küçükbaş mera ekonomisi | tamamlandı | 14 | 9 (8) | 8 |
| 5 | Buğday maliyeti | tamamlandı | 14 | 6 (3) | 19 |
| 6 | Çukurova mısır | tamamlandı | 11 | 10 (8) | 18 |
| 7 | Narenciye kârlılığı | tamamlandı | 10 | 2 (1) | 21 |
| 8 | Ayçiçeği | tamamlandı | 21 | 7 (5) | 41 |
| 9 | Akıllı sulama | tamamlandı | 16 | 10 (9) | 27 |
| 10 | 81 il kuraklık | tamamlandı | 9 | 0 (0) | 93 |
| 11 | Zirai don | tamamlandı | 7 | 0 (0) | 12 |
| 12 | Toprak organik madde | tamamlandı | 12 | 0 (0) | 1 |
| 13 | AI hastalık teşhisi | tamamlandı | 7 | 0 (0) | 3 |
| 14 | Tarım robotları | tamamlandı | 3 | 2 (2) | 30 |
| 15 | Uydu/dron hassas tarım | tamamlandı | 9 | 3 (3) | 15 |
| 16 | Patent fırsatları | tamamlandı | 14 | 0 (0) | 3 |
| 17 | TAGEM araştırmaları | tamamlandı | 7 | 0 (0) | 1 |
| 18 | AB/Türkiye destekleri | tamamlandı | 7 | 1 (1) | 58 |
| 19 | Hasat sonrası kayıp | tamamlandı | 16 | 23 (18) | 9 |

Ortak eksik konuları:

| Konu | Eksik |
|---|---|
| ekonomi | 179 |
| su | 103 |
| yem | 28 |
| pazar | 27 |
| don | 16 |
| teknoloji | 11 |
| uretim | 6 |
| thi | 3 |
| il düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor) | 1 |
| veteriner ve hayvan sağlığı maliyeti | 1 |
| il düzeyi çiğ süt fiyatı (TÜİK serisi Türkiye geneli) | 1 |
| besi işletmesi gider kalemleri (veteriner, işçilik, amortisman) kaynaklı kayıt | 1 |
| besi süresi ve başlangıç ağırlığına göre işletme örnekleri | 1 |
| hayvan sağlığı ve besleme sonucu uzman doğrulaması (veteriner/zootekni) | 1 |
| yerli küspe tedarik sürekliliği ve mevsimsel bulunabilirlik | 1 |
| yem mevzuatı uygunluğu | 1 |
| dünya maliyet kaynaklarının (USDA, agri benchmark, FADN) aynı kalem tanımına eşlenmesi | 1 |
| kuru ve sulu koşul ayrımıyla ülke örnekleri | 1 |
| depolama kapasitesi ve maliyeti | 1 |
| ihracat ve pazarlama kanalı | 1 |
| çok yıllık kuruluş maliyeti | 1 |
| Türkiye saha görüntü veri seti | 1 |
| ilaç kullanımına etki ölçümü | 1 |
| robotların Türkiye fiyatı ve servis ağı | 1 |
| küçük işletmede işçilik süresi kaydı | 1 |
| teknoloji yatırımı için Türkiye teklif fiyatları | 1 |
| kooperatif ortak kullanım örnekleri | 1 |
| patent veri tabanı erişimi (API ve lisans doğrulaması bekliyor) | 1 |
| TÜRKPATENT tarım sınıfı sayıları | 1 |
