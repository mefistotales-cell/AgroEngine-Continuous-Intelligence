# Pilot 05 — Buğday maliyeti

**Soru:** Türkiye'de buğday üretim maliyeti ve kârlılığı, karşılaştırılabilir üretim koşullarındaki ülkelerle (ABD, Fransa, Almanya, Polonya, Avustralya, Kanada) nasıl kıyaslanır?

| Alan | Değer |
|---|---|
| Başarı durumu | **tamamlandı** |
| Görev | `v7-bugday-dunya-maliyet-20261213T180602Z-c62ee90f` |
| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |
| Motorlar | uretim (tamam), ekonomi (tamam), pazar (tamam), bilim (tamam), teknoloji (tamam) |
| Kaynak | 8 izlenebilir kaynak (adres + SHA-256), 0 DOI; Bakanlık/TAGEM künye eşleşmesi 285 |
| Veri | uretim, ekonomi, pazar, bilim, teknoloji motorlarından bulgu |
| Ekonomik hesap | yayınlanmış kaynaklı değer: 6 yayın, 2020 sonrası 3 (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: yapılmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok |
| Bilimsel kanıt | hazine: eşleşen kayıt 3, düzey {'B2': 2, 'B3': 1} (kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış); OpenAlex özetlerinden sayısal bulgu çıkan yayın: 14 |
| Türkiye uyarlaması | öneri: local_pilot_and_expert_review_required; eksik etkenler: climate, soil, water, farm_scale, infrastructure, regulation, animal_welfare_or_crop_health |
| Eksikler | 19 (ayrıntı aşağıda) |
| İşlenen PDF | 0 (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |
| Süre / RAM | 3.6 sn / 172.5 MB (en yüksek, alt süreç) |
| Yayın | yok (iç analiz; publish_enabled false) |

---
# Türkiye'de buğday üretim maliyeti ve kârlılığı, karşılaştırılabilir üretim koşullarındaki ülkelerle (ABD, Fransa, Almanya, Polonya, Avustralya, Kanada) nasıl kıyaslanır?

Görev: `v7-bugday-dunya-maliyet-20261213T180602Z-c62ee90f` · iç analiz, yayın yok · 2026-12-13T18:06:02Z

## Adımlar

| # | Adım | Durum | Süre | Not |
|---|---|---|---|---|
| 1 | Sorunun çerçevesi | tamam | 1 ms |  |
| 2 | Ürün ve coğrafya eşleştirme | tamam | 3 ms |  |
| 3 | Ortak hazine taraması | tamam | 2003 ms |  |
| 4 | Eksik bilgiler | tamam | 0 ms |  |
| 5 | Uzman motorlar | tamam | 1473 ms |  |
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
| uretim | tamam | 1282 ms | 0 | MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir. |
| ekonomi | tamam | 168 ms | 14 | AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.; Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz. |
| pazar | tamam | 8 ms | 2 | İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.; TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir. |
| bilim | tamam | 5 ms | 0 | DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez. |
| teknoloji | tamam | 9 ms | 1 | Pilot tasarımları gerçekleşmiş saha denemesi değildir.; CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir. |

## Üretim (TÜİK MEDAS)

| İl | Ürün | Yıl | Üretim (ton) | Verim |
|---|---|---|---|---|
| Konya | wheat | 2025 | 1.071.929 | Buğday. Durum Buğdayı Hariç: 263 Kg/Dekar |
| Adana | wheat | 2025 | 299.468 | Buğday. Durum Buğdayı Hariç: 248 Kg/Dekar |

## Pazar (borsa bültenleri)

- Adana / wheat: işlem görmüş fiyat 3; hal bülteninde yok; Ekmeklik Buğday (1.Sınıf) 16.75–16.75 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (2.Sınıf) 16.5–16.5 TL (birim: kanit_gerekli, 2026-12-09); Ekmeklik Buğday (3.Sınıf) 15.75–15.75 TL (birim: kanit_gerekli, 2026-12-09)
- Konya / wheat: işlem görmüş fiyat 0; hal bülteninde yok

## Eksik bilgiler (19)

- ekonomi / wheat / Konya: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Konya: Kira: fiyat başka bir ile ait
- ekonomi / wheat / Adana: Gübre: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Mazot: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İlaç: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Tohum: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: İşçilik: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Sulama: kullanım miktarı kaynağı bulunamadı
- ekonomi / wheat / Adana: Kira: fiyat başka bir ile ait
- pazar / wheat / Konya: işlem görmüş borsa fiyatı yok
- pazar / wheat: TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok
- teknoloji / Türkiye: eşleşen pilot/proje tasarımı yok
- dünya maliyet kaynaklarının (USDA, agri benchmark, FADN) aynı kalem tanımına eşlenmesi: bu konu için uzman motor ya da veri yok
- kuru ve sulu koşul ayrımıyla ülke örnekleri: bu konu için uzman motor ya da veri yok

## Ekonomi

Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg üretici fiyatıyla verilir; maliyet içermez, marj değildir.

- **Konya/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok
- **Adana/wheat**: marj hesaplanmadı — Maliyet hesaplanamadı: 7 kalemden 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok

## Destek (ayrı gelir kalemi; maliyetten düşülmez)

Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir sayılmaz ve toplanmaz.

| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |
|---|---|---|---|---|
| Konya | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Konya | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Konya | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |
| Adana | wheat (Buğday) | 2025 | 317.2 | planli_uretim: 317.2, yeralti_su_kisiti: 341.6, sertifikali_tohum: 122 |
| Adana | wheat (Buğday) | 2026 | 477.1 | planli_uretim: 477.1, yeralti_su_kisiti: 513.8, sertifikali_tohum: 205.52 |
| Adana | wheat (Buğday) | 2027 | 574.6 | planli_uretim: 574.6, yeralti_su_kisiti: 618.8, sertifikali_tohum: 247.52 |

## Bilimsel kanıt

Eşleşen kayıt 3; düzey {'B2': 2, 'B3': 1}; bulgu metni okunmamış 3. Sonuç: kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış. Bağımsızlık: denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı).

## Türkiye uyarlaması

Eksik etkenler: climate, soil, water, farm_scale, infrastructure, regulation, animal_welfare_or_crop_health. 'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir.

## Belirsizlikler ve saha kanıtı ihtiyacı

- AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.
- CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz başlıklar (ör. arkeoloji) eşleşebilir.
- DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz.
- MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir.
- Pilot tasarımları gerçekleşmiş saha denemesi değildir.
- TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir.
- İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.
- **Saha:** Konya/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Adana/wheat: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)
- **Saha:** Bilimsel kayıtların tam metin incelemesi ve uzman etiketi
- **Saha:** İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)

## Alternatifler

- azaltılmış toprak işleme: 0 kayıt; yapılmadı: okunmuş bulgu yok
- değişken oranlı gübreleme: 0 kayıt; yapılmadı: okunmuş bulgu yok

## Kaynaklar

- TÜİK MEDAS bitkisel üretim il tablosu (resmi_istatistik) — https://biruni.tuik.gov.tr/medas/ · sha256 1c027e7d81aa · izlenebilir
- AgroEngine girdi fiyatları (kaynakli_fiyat) — config/agroengine_girdi_fiyatlari.json · sha256 71232246d3fd · izlenebilir
- İl × ürün pazar matrisi (turetilmis_kapsam) — datasets/pazar/il_urun_pazar_matrisi.csv · sha256 356b01b237ee · izlenebilir
- Adana Ticaret Borsası (borsa_bulteni, 2026-12-09) — https://adanatb.org.tr/wp-content/uploads/2026/12/09122026.pdf · sha256 d820a61c4bb8 · izlenebilir
- TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2) (resmi_istatistik, 2024-01–2026-10) — https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019 · sha256 9a06048d5795 · izlenebilir
- Eksik araştırma kayıtları (#289, Europe PMC künye) (bilimsel_kunye) — datasets/bilim/eksik_arastirma.json · sha256 cee25862ec31 · izlenebilir
- AgTech pilot tasarımları (tasarim_gerceklesmemis) — datasets/agtech/projects.json · sha256 ecdc440cec0c · izlenebilir
- CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından) (proje_kaydi, 2014-2027) — https://cordis.europa.eu/ · sha256 b8ead6d65cd0 · izlenebilir

*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*

## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)

Konuya uyan **6** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz.

- **İklim Değişikliği Boyutunda Tarımsal Üreticilerin Net Karı Yüksek Ürünlere Yönlendirilmesi; Şakayık (Paeonia) Bitkisi Örneği** (2026, Tarım Ekonomisi Araştırmaları Dergisi; lisans: belirtilmemiş) — https://doi.org/10.61513/tead.1797137
  - “İncelenen işletmelerde arpanın dekara net getirisi 828 TL, çerezlik ayçiçeğinin dekara net getirisi 2.364 TL, dane mısırın dekara net getirisi 5.498 TL, ekmeklik buğdayın dekara net getirisi 1.583 TL, fasulyenin (kuru) dekara net getirisi 8.203TL, şeker pancarının dekara net getirisi 9.465 TL olduğu”
  - “2 yaşında bir şakayık bahçesinin dekara net getirisinin 466.104 TL, 5 yıllık bir şakayık bahçesinin dekara net getirisinin 1.641.080 TL, 7 yıllık bir şakayık bahçesinin dekara net getirisinin 1.976.474 TL, 10 yıllık şakayık bahçesinin dekara net getirisinin 2.323.078 TL olduğu tespit edilmiştir.”

- **Evaluation of the Profitability and Competitiveness of Strategic Products with the Policy Analysis Matrix: The Case of Tekirdağ, Türkiye** (2025, Sustainability; lisans: cc-by) — https://doi.org/10.3390/su17115112
  - “The findings reveal positive private profitability for wheat (354.86 USD/ha) and sunflower (240.82 USD/ha), with higher social profitability (431.78 USD/ha for wheat, 641.39 USD/ha for sunflower) indicating inherent efficiency.”

- **Calculation of wheat production costs in Lalapaşa district, Edirne province** (2023, Probe - Fishery Science & Aquaculture; lisans: cc-by-nc) — https://doi.org/10.18686/fsa.v5i1.1807
  - “According to the results obtained from the research, the average production costs of wheat yield groups were calculated as 1018.92 TL, 1441.42 TL, and 2276.42 TL, respectively.”

- **Çanakkale‘de Tarımsal Faaliyet Gösteren İşletmelerin Üretim Tercihlerinin Ürün Maliyetleriyle Değerlendirilmesi** (2019, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v7i11.1990-2000.2985
  - “Ürün maliyetlerine bakıldığında ise domates 0,52 TL/ kg, çeltik 1,56 TL/kg, tane mısır 1,16 TL/kg, silajlık mısır 0,14 TL/kg, buğday 0,69 TL/kg ve ayçiçeği 1,44 TL/kg bulunmuştur.”

- **The effect of changes in opportunity costs and prices of some agricultural products such as sugar beet, corn,wheat etc. used for bioethanol production on the co** (2017, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.289048
  - “Research findings showed that production cost per litre bioethanol produced from sugar beet molasses, corn, wheat and corn-wheat mixture were 2.50 TL, 2.84 TL, 2.95 and 2.84 TL, respectively.”

- **The ProducTion FuncTions oF WheaT ProducTion in Turkey** (2012, Bulgarian Portal for Open Science; lisans: cc-by-nc-sa) — https://openalex.org/W2187500977
  - “For the average research provinces, it has been proved that gross production value of the wheat varies between 533.83€ - 1192.45€ ha-1 and gross profit varies between 205.43€-826.95€ ha-1.”

## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)

Künye eşleşmelerinden en yeni 40 yayın seçildi; özeti olan 34, sayısal bulgu çıkan **14**. Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister.

- **Field scale evaluation of agronomic and malting quality traits in hybrid barley** (2026, BMC Plant Biology; lisans: cc-by-nc-nd) — https://doi.org/10.1186/s12870-026-08703-7
  - verim: “As average, they had improvements of 7.5 and 4.5% for grain yield and 3.2 and 0.8% for malt extract percentage.”
  - girdiler: “Seeds of ten F1 hybrids were produced by hand-pollination of malting barley cultivars Zeynelağa, Aydanhanım, Efes-3, Tokak 157/37 and Harrington.”

- **Genetic basis and multi-environment GGE-biplot evaluation of common bunt resistance in Turkish bread wheat landraces** (2026, Cereal Research Communications; lisans: cc-by) — https://doi.org/10.1007/s42976-026-00783-3
  - uygulanabilirlik: “Marker-assisted selection, particularly pyramiding Bt8 and Bt1 0, is recommended to accelerate the development of durable resistance.”

- **Kahramanmaraş Ekolojisinde İleri Kademe Buğday Genotiplerinin Verim ve Verim Unsurlarının Çok Değişkenli İstatistiksel Yöntemlerle (PCA) İncelenmesi** (2026, Euroasia Journal of Mathematics Engineering Natural and Medical Sciences; lisans: cc-by-nc) — https://doi.org/10.5281/zenodo.20666835
  - verim: “Çalışma sonucunda incelenen genotiplerin bitki boyu 83.00-107.66 cm, başak uzunluğu 8.12-12.66 cm, başakçık sayısı 16.20-22.40 adet, başakta tane sayısı 26.80-66.40 adet, başakta tane ağırlığı 1.07-2.78 g ve ortalama tane verimi 395.36-598.90 kg/da arasında değişim göstermiştir.”

- **Türkiye, İran ve Afganistan Kökenli Yerel Buğday Genotiplerinin Farklı Agroekolojik Koşullardaki Tane Verimleri ve Kışa Dayanıklılık Dercelerinin Belirlenmesi** (2026, DergiPark; lisans: belirtilmemiş) — https://openalex.org/W7168067748
  - verim: “It was determined that 40% of the Afghan landraces were in "Group 1" (High Yield / Broad Adaptation), exhibiting high phenotypic plasticity, while the Iranian materials showed more specific adaptation to the Erzurum location.”

- **Prevalence of Septoria Leaf Blotch (Zymoseptoria tritici (Desm.) Quaedvlieg & Crous) in Some Provinces of the Marmara Region of Türkiye and Evaluation of Commer** (2026, Akademik Ziraat Dergisi; lisans: belirtilmemiş) — https://doi.org/10.29278/azd.1875994
  - girdiler: “Resistance assays were performed under both controlled greenhouse conditions at the seedling stage in 2017 and artificially inoculated field conditions at the adult plant stage in 2018.”
  - girdiler: “In greenhouse assays, the positive controls and the vast majority of commercial cultivars (14 out of 18) were highly susceptible, with only a single genotype, 'Tahirova-2000', exhibiting a distinct resistant reaction at the seedling stage.”
  - girdiler: “The disparity between seedling and adult plant reactions, particularly in 'Tahirova-2000', suggests stage-specific resistance or pathogen adaptation.”

- **Agronomic Characteristics and Cold Tolerance of Some Wheat Genotypes Under Different Ecological Locations** (2026, Ekin Journal of Crop Breeding and Genetics; lisans: belirtilmemiş) — https://openalex.org/W7172367341
  - anlamlilik: “The results revealed significant (P< 0.01) genotypic differences for all parameters.”

- **The use of principal component analysis (PCA) in the selection of bread wheat (Triticum aestivum L.) genotypes under kahramanmaraş conditions** (2026, International Journal of Agriculture and Food Science; lisans: belirtilmemiş) — https://doi.org/10.33545/2664844x.2026.v8.i8e.1791
  - verim: “The First Principal Component (F1), explaining 46.97% of the variance, was defined as the "Spike Yield Components", whereas the Second Principal Component (F2), explaining 24.38%, was designated as the "Total Yield and Vegetative Growth" axis.”

- **Optimization of Vermicompost Rates based on the Nitrogen and Phosphorus Requirements of Bread Wheat (Triticum aestivum L.) in Northwestern Amhara, Ethiopia** (2026, Journal of Sustainable Technology in Agriculture; lisans: cc-by-nc-nd) — https://doi.org/10.65287/josta.202607.2e88
  - verim: “The highest biomass (6,859.6 kg ha-1) and grain yield (4,125.5 kg ha-1) were obtained with 9 t ha-1 VC plus 50% NP.”
  - uygulanabilirlik: “The experiment used a randomized complete block design with five VC rates (0, 3, 6, 9, and 12 t ha-1) and three NP levels (0, 50%, and 100% of the recommended rate).”

- **Multi-year and multi-environment performance and yield stability of advanced bread wheat lines in the Black Sea Region of Türkiye** (2026, Research Square; lisans: cc-by) — https://doi.org/10.21203/rs.3.rs-11245661/v1
  - anlamlilik: “Excluding the two unreplicated preliminary environments produced significant concordance between seven-site-year and five-replicated-site-year genotype rankings (Spearman ρ = 0.705, p < 0.001), with Line-4 remaining first.”

- **The Effect of Marker-Assisted Selection and Speed Breeding Unit Integration on Shortening the Transfer Time of The Lr24 Gene to Wheat** (2026, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.2034225
  - girdiler: “No significant difference was found between combinations in seed-setting success (P = 0.66).”
  - anlamlilik: “No significant difference was found between combinations in seed-setting success (P = 0.66).”

- **Altındane × Sunco ve Pandas × Sunco Yazlık Ekmeklik Buğday Melezlerinde Anter Kültürü Yanıtı ve Doubled Haploid Hat Geliştirme Potansiyeli** (2026, ANADOLU JOURNAL OF AGRICULTURAL SCIENCES; lisans: belirtilmemiş) — https://doi.org/10.7161/omuanajas.2025345
  - girdiler: “Kolşisin uygulanan haploid bitkilerden altısı fertilite kazanarak gelişimini tamamlamış ve toplam 56 tohum oluşturmuştur.”

- **Evaluation of Grain Yield and Some Quality Traits of Advanced Barley Lines Under Rainfed Conditions in Kahramanmaraş** (2026, Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi; lisans: belirtilmemiş) — https://doi.org/10.18016/ksutarimdoga.vi.1912930
  - verim: “According to the research results, significant differences were observed between years in terms of grain yield, with an average grain yield of 5720 kg ha-1 in the 2022-23 crop year and 4280 kg ha-1 in the 2023-24 crop year.”
  - verim: “Among the genotypes, the highest grain yield was determined in the FNL-M7-6 (6020 kg ha-1), FNL-M7-2 (5860 kg ha-1), and FNL-M7-7 (5770 kg ha-1) genotypes, while the lowest yield was obtained in the Akhisar-98 (3480 kg ha-1) variety.”

- **Sulamalı Buğday Üretiminde Sulama Yönetimi Yoluyla Enerji Verimliliğinin İyileştirilmesi ve Çevresel Etkinin Azaltılması** (2025, Turkish Journal of Agriculture - Food Science and Technology; lisans: cc-by-nc) — https://doi.org/10.24925/turjaf.v13i1.194-203.7231
  - verim: “Çalışmadan elde edilen sonuçlara göre, en yüksek dane verimi (7918 kg ha- 1) ve enerji çıktısı (285857 MJ ha-1) TTS uygulamasında elde edilirken, en iyi enerji üretkenliği (0,935 kg MJ-1) ile enerji verimliliği oranı (12,46) ve en düşük çevre kirliliği (2272 kgCO2 eşd ha-1) KTS-3 rejimi altında ger…”

- **Evaluating the role of post-harvest glyphosate application in enhancing weed control in winter wheat** (2025, PeerJ; lisans: cc-by) — https://doi.org/10.7717/peerj.19177
  - girdiler: “The herbicide regime included post-harvest glyphosate potassium salt (PHG) applied at 2.646 kg ai ha-1 and No PHG.”

## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)

Bakanlık ve bağlı kuruluş künye listesinde (7585 benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) başlık ya da konu eşleşmesi: **285** yayın; 2010 sonrası 270, açık erişim 218. Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.

En yeni 10 yayın:

| Yıl | Başlık | Dergi | Lisans | Bağlantı |
|---|---|---|---|---|
| 2026 | Fusarium culmorum ve Fusarium graminearum başak yanıklığı hastalıklarına karşı Türkiye’de tescil edilmiş bazı arpa (Hordeum vulgare L.) çeşi | Bitki Koruma Bülteni | belirtilmemiş | https://doi.org/10.16955/bitkorb.1619789 |
| 2026 | Drift and Carry-Over Effects of ALS/AHAS-Inhibiting Wheat Herbicides On Cumin (Cuminum cyminum L.) Under Field Conditions in Türkiye | Journal of Plant Diseases and Protection | belirtilmemiş | https://doi.org/10.1007/s10343-025-01281-y |
| 2026 | Speculative Bubbles in Regional Wheat Markets: Evidence from Türkiye | Tarım Bilimleri Dergisi | cc-by | https://doi.org/10.15832/ankutbd.1774473 |
| 2026 | Escalating Threat of Wheat Stripe Rust Under Climate Change: Pathogen Evolution, Resistance Durability, and Future Management | Plants | cc-by | https://doi.org/10.3390/plants15071073 |
| 2026 | Field scale evaluation of agronomic and malting quality traits in hybrid barley | BMC Plant Biology | cc-by-nc-nd | https://doi.org/10.1186/s12870-026-08703-7 |
| 2026 | Genetic basis and multi-environment GGE-biplot evaluation of common bunt resistance in Turkish bread wheat landraces | Cereal Research Communications | cc-by | https://doi.org/10.1007/s42976-026-00783-3 |
| 2026 | Conservation Tillage under Variable Rainfall: Effects on Wheat Yield and Quality | Research in Agricultural Sciences | cc-by-nc | https://doi.org/10.17097/agricultureatauni.1858322 |
| 2026 | Phenotypic and SSR-Based Dissection of Stem Rust Resistance In Bread and Durum Wheat Varieties | Research Square | cc-by | https://doi.org/10.21203/rs.3.rs-9608194/v1 |
| 2026 | Preliminary Trial Studies Using Chlorophyll Meter (SPAD) For Monitoring Stripe Rust Disease in Winter Wheat Under Greenhouse Conditions | Erciyes Üniversitesi Fen Bilimleri Enstitüsü Fen B | belirtilmemiş | https://doi.org/10.65520/erciyesfen.1898035 |
| 2026 | Kahramanmaraş Ekolojisinde İleri Kademe Buğday Genotiplerinin Verim ve Verim Unsurlarının Çok Değişkenli İstatistiksel Yöntemlerle (PCA) İnc | Euroasia Journal of Mathematics Engineering Natura | cc-by-nc | https://doi.org/10.5281/zenodo.20666835 |
