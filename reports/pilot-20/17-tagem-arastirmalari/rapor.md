# Pilot 17 — TAGEM araştırmaları

**Soru:** TAGEM ve bağlı araştırma enstitülerinin bilimsel yayınları hangi ürün ve konularda yoğunlaşıyor; açık erişim, lisans ve Türkiye için öncelikli araştırma açıkları neler?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `pilot20-tagem-20261213T181142Z-0b7edf3c` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | bilim (tamam), teknoloji (tamam) |
| Kaynak | 3 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 7585 |
| Veri | bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | soru kapsamında ekonomi motoru yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 13, düzey {'B2': 7, 'B3': 6} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 7 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 1 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 7.4 sn / 191.6 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# TAGEM ve bağlı araştırma enstitülerinin bilimsel yayınları hangi ürün ve konularda yoğunlaşıyor; açık erişim, lisans ve Türkiye için öncelikli araştırma açıkları neler?

Görev: `pilot20-tagem-20261213T181142Z-0b7edf3c` · iç analiz, yayın yok · 2026-12-13T18:11:42Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 7233 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 19 ms |  |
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
| bilim | tamam | 8 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 11 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Eksik bilgiler (1)

- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok

## Bilimsel kanıt

Eşleşen kayıt 13; düzey {'B2': 7, 'B3': 6}; bulgu metni okunmamış 13. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, local_prices, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Kaynaklar

- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; `kaynak: openalex_tr_arama`) — toplam 40 yayın seçildi; özeti olan 26, sayısal bulgu çıkan **7**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review** (2026, Computers and Electronics in Agriculture; lisans: cc-by) — https://doi.org/10.1016/j.compag.2025.111378
  - ekonomik: “The estimated cost of surveying a hectare with PSS oscillates between 15.5€/ha and 130€/ha, according to research data, whereas our company survey resulted in an interval between 142 and 362€/ha.”

- **Multivariate analysis of wild Prunus × keredjensis (Browicz) A.E.Murray based on morphological and pomological characterizations** (2026, Scientific Reports; lisans: cc-by-nc-nd) — https://doi.org/10.1038/s41598-025-34349-w
  - anlamlilik: “One-way analysis of variance (ANOVA) revealed highly significant differences among accessions (p < 0.05), with coefficients of variation (CV) ranging from 10.28% (exocarp thickness) to 291.36% (petal apex notching).”
  - anlamlilik: “Multiple regression analysis (MRA) identified kernel length (β = 0.49, p < 0.001), kernel width (β = 0.31, p < 0.001), and stigma length (β = 0.22, p < 0.001) as the most influential predictors of kernel weight.”

- **Path and Correlation Analysis of Yield Its Components in Dry Pea (Pisum sativum L.) Lines Eastern Mediterranean, Türkiye** (2026, Black Sea Journal of Agriculture; lisans: belirtilmemiş) — https://doi.org/10.47115/bsagriculture.1763403
  - girdiler: “According to the results of the path analysis in the study, the highest negative and direct effect on yield was found to be through 100-seed weight (-0.217), while the highest positive and direct effect was through plant height (+0.063).”
  - anlamlilik: “The interaction effect between year and genotype (Variety*Year) was found to be statistically non-significant (P=0.9993), indicating that genotype responses were consistent across years.”

- **Genomic Characterisation and In Vivo Therapeutic Evaluation of the Novel Phage Lp ACM616_1 Targeting Lactococcus petauri** (2026, Journal of Fish Diseases; lisans: belirtilmemiş) — https://doi.org/10.1111/jfd.70124
  - verim: “In contrast, oral delivery via feed was found to be ineffective, yielding a survival rate of 42%.”
  - girdiler: “In contrast, oral delivery via feed was found to be ineffective, yielding a survival rate of 42%.”

- **Emergence of Severe Stemphylium Leaf Blight on Leek (Allium porrum) During Seed Production in Türkiye** (2026, Journal of Phytopathology; lisans: belirtilmemiş) — https://doi.org/10.1111/jph.70248
  - verim: “The disease occurred in early summer 2025 during the second year of a biennial seed production cycle, where incidence reached 50%–75%.”
  - girdiler: “The disease occurred in early summer 2025 during the second year of a biennial seed production cycle, where incidence reached 50%–75%.”
  - girdiler: “The extended cultivation period characteristic of seed production (12–18 months) likely served as a key epidemiological driver, enabling pathogen overwintering and extensive inoculum accumulation, in contrast to the shorter cropping period of annual vegetable production systems.”

- **The Selection of Superior Late‐Leafing Walnut (Juglans regia L.) Trees Among Seedling‐Originated Genotypes With Morphological and Pomological Evaluations** (2026, New Zealand Journal of Crop and Horticultural Science; lisans: belirtilmemiş) — https://doi.org/10.1002/nzc2.70102
  - girdiler: “This study was conducted to identify and characterize superior late‐leafing genotypes among 240 seedling‐originated walnut trees.”

- **Morphological characterization of Calotropis procera (Aiton) W.T. Aiton, a neglected medicinal plant** (2026, PLoS ONE; lisans: cc-by) — https://doi.org/10.1371/journal.pone.0341425
  - girdiler: “Notably, accessions such as 'Dargas-10' (100-seed weight: 2.40 g), 'Rask-8' (seed hair length: 30.19 mm), and 'Pishin-8,' distinguished by its exceptional leaf dimensions (mature leaf width: 139.20 mm), were identified as potential candidates for breeding.”
  - girdiler: “The remarkable leaf size of 'Pishin-8' suggests a high level of photosynthetic efficiency, which could enhance biomass production, further contributing to the ecological and agronomic value of this accession due to its exceptional seed characteristics.”
  - anlamlilik: “Multiple regression analysis revealed a strong positive correlation between fruit weight and fruit length (β = 0.73, p ≤ 0.00).”
  - anlamlilik: “A trade-off was observed between flower number and fruit weight (β = -0.32, p ≤ 0.00).”

## TAGEM yayın analizi (OpenAlex künyesi, `scripts/tob_openalex.py` → `config/tob_openalex.json`)

TAGEM grubundaki 10 OpenAlex kurumunun benzersiz yayını: **3455** (Bakanlık ve bağlı kuruluşların tümü: 7585). Künye sayımıdır; bulgu metni okunmadı.

| Kurum | OpenAlex | Künyede yayın |
|---|---|---|
| Tarımsal Araştırmalar ve Politikalar Genel Müdürlüğü | I4210105427 | 691 |
| Plant Protection Central Research Institute | I4405262793 | 544 |
| Su Ürünleri Merkez Araştırma Enstitüsü | I4405255127 | 527 |
| Black Sea Agricultural Research Institute | I4405253952 | 459 |
| Atatürk Bahçe Kültürleri Merkez Araştırma Enstitüsü | I4405272623 | 339 |
| Aegean Agricultural Research Institute | I4405263252 | 295 |
| Alata Bahçe Kültürleri̇ Araştirma Ensti̇tüsü Müdürlüğü | I4405257798 | 279 |
| Doğu Akdeniz Geçit Kuşağı Tarımsal Araştırma Enstitüsü | I4405258191 | 226 |
| Gıda ve Yem Kontrol Merkez Araştırma Enstitüsü Müdürlüğü | I4405290913 | 135 |
| Koyunculuk Araştırma Enstitüsü Müdürlüğü | I4405259273 | 135 |

Ana konu (OpenAlex birincil konu), ilk 15:

| Konu | Yayın |
|---|---|
| Plant Pathogens and Fungal Diseases | 99 |
| Genetics and Plant Breeding | 96 |
| Plant Physiology and Cultivation Studies | 90 |
| Wheat and Barley Genetics and Pathology | 84 |
| Marine and fisheries research | 83 |
| Genetic diversity and population structure | 77 |
| Plant Virus Research Studies | 76 |
| Aquaculture Nutrition and Growth | 75 |
| Genetic and phenotypic traits in livestock | 72 |
| Hemiptera Insect Studies | 64 |
| Insect Pest Control Strategies | 63 |
| Postharvest Quality and Shelf Life Management | 62 |
| Irrigation Practices and Water Management | 61 |
| Nematode management and characterization studies | 52 |
| Fish Biology and Ecology Studies | 47 |

Beş yıllık dönem:

| Dönem | Yayın |
|---|---|
| 1980-1984 | 2 |
| 1985-1989 | 1 |
| 1990-1994 | 6 |
| 1995-1999 | 10 |
| 2000-2004 | 41 |
| 2005-2009 | 137 |
| 2010-2014 | 302 |
| 2015-2019 | 832 |
| 2020-2024 | 1405 |
| 2025-2029 | 716 |

Erişim ve lisans:

| Durum | Yayın |
|---|---|
| CC lisanslı | 1321 |
| açık erişim, CC dışı/lisans belirtilmemiş (yalnız bilgi) | 1319 |
| kapalı (yalnız künye ve özet) | 815 |

Açık PDF adresi olan: 2182. Bunlar sunucuda `tob_belge` kuyruğundadır (CC önce, döngü başına 4 belge).

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Gam Arabik Uygulamasının ‘Owari Satsuma’ Mandarin Çeşidinin Soğukta Muhafazası Üzerine Etkisi | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğ | cc-by | https://doi.org/10.18016/ksutarimdoga.vi.1722368 |
| 2026 | Field-level evaluation of honey bee exposure and risk from pesticides used in maize production | Environmental Monitoring and Assessment | cc-by | https://doi.org/10.1007/s10661-026-15482-z |
| 2026 | Fusarium culmorum ve Fusarium graminearum başak yanıklığı hastalıklarına karşı Türkiye’de tescil edilmiş bazı arpa (Hordeum vulgare L.) çeşi | Bitki Koruma Bülteni | belirtilmemiş | https://doi.org/10.16955/bitkorb.1619789 |
| 2026 | Artificial intelligence-based modeling for accurate leaf area estimation in olive (Olea europaea L.) cultivars | PLoS ONE | cc-by | https://doi.org/10.1371/journal.pone.0339865 |
| 2026 | Genetic structure, species boundaries, and evidence of hybridization in Turkish brown trout populations | Hydrobiologia | cc-by | https://doi.org/10.1007/s10750-025-06101-y |
| 2026 | Mass multiplication of Funneliformis mosseae and Acaulospora laevis using oilseed agro-industrial meals with cereal hosts | 3 Biotech | belirtilmemiş | https://doi.org/10.1007/s13205-025-04680-0 |
| 2026 | Accuracies and costs of prediction and mapping soil properties using proximal sensors: A systematic review | Computers and Electronics in Agriculture | cc-by | https://doi.org/10.1016/j.compag.2025.111378 |
| 2026 | Unveiling the antimicrobial potential of essential oils from medicinal and aromatic plants against foodborne pathogens | Pamukkale University Journal of Engineering Scienc | cc-by-nc | https://doi.org/10.65206/pajes.84738 |
| 2026 | Analyzing Mediterranean fruit fly Ceratitis capitata (Wiedemann) (Diptera: Tephrididae) dispersal from South to Northward in Türkiye | Phytoparasitica | cc-by | https://doi.org/10.1007/s12600-025-01350-y |
| 2026 | Morpho-pomological, chemical, and nutritional characterizations of fig (Ficus carica L.) genotypes under semi-arid conditions in Western Ind | Cogent Food & Agriculture | cc-by | https://doi.org/10.1080/23311932.2025.2610022 |
