# 05 — Yabancı otların robotik kontrolü

**Durum:** kısmi (saha/meta-analiz düzeyinde bulgu 1 (<3)) · tarama 2026-12-13T21:16:27Z

> Kanıt yalnız “bulgu” sınıfındaki cümledir (sayı + etki + karşılaştırma, soruyla ilişkili). DOI kanıt sayılmaz. Özet ve tam metin ayrı gösterilir. Alıntılar doğrulanmamış adaydır; hazineye yazılmadı. Maliyet hesabı yapılmadı.

**Soru:** Görüntü işleme, mekanik temizleme ve otonom yabancı ot kontrol sistemleri sahada ne başarı gösterdi?

## 1. Dünyada hangi sorun yaşanıyor?

Herbisit direnci, ilaç kalıntısı kısıtları ve işgücü azlığı yabancı ot kontrolünü zorlaştırıyor. Robotik ve görüntü tabanlı sistemler ilacı yalnız ota uygulamayı ya da mekanik/ısıl yolla ilaçsız kontrolü hedefliyor.

## 2. Sorunun bilimsel nedenleri

Yabancı otlar ürünle su, ışık ve besin için yarışır; tek etken maddeye dayalı kontrol direnç seçer. Ot-ürün ayrımını sahada doğru yapmak (ışık, gölge, örtüşen yapraklar) teknik darboğazdır.

## 3. Hangi ülkeler çözüm geliştirmiş?

OpenAlex'te konu sorgusunun (İngilizce, 2010+) yazar ülkesi dağılımı — yayın sayısı, çözüm başarısı değil:

China 1878, United States 1429, India 1356, United Kingdom 502, Germany 454, Italy 402, Australia 386, Spain 342, France 337, Canada 314, Malaysia 229, Turkey 227

Türkiye adresli yayın: 227.

## 4. Hangi kurumlar araştırma yürütmüş?

State Council of the People's Republic of China 196, Ministry of Agriculture and Rural Affairs 172, China Agricultural University 167, Jiangsu University 158, Institut National de Recherche pour l'Agriculture, l'Alimentation et l'Environnement 120, Wageningen University & Research 117, Indian Council of Agricultural Research 113, Centre National de la Recherche Scientifique 98, Consejo Superior de Investigaciones Científicas 96, University of Florida 91, Chinese Academy of Sciences 86, United States Department of Agriculture 80

## 5. Hangi teknolojiler denenmiş?

Derin öğrenme ile ot tespiti, noktasal püskürtme, mekanik çapa robotları, lazer ve alevle yakma. Türkiye'de hassas ilaçlama robotu prototipi geleneksel uygulamaya göre %55,22 daha az ilaç kullandı (1,6 m² test alanı; 10.15832/tbd.33629 — prototip). İran'da alevle yakmada 3 gün sonraki ot kontrolü 1 gün sonrakinden yüksek bulundu (10.7726/ajast.2014.1003, saha). İkinci turda 52 yeni ilgili yayın eklendi (toplam 92). Yeni yayınların çoğu görüntü tanıma modeli (YOLO türevleri; doğrulama setinde mAP50 %73 gibi değerler, 10.21203/rs.3.rs-11177082/v1). Bunlar model başarısıdır, tarladaki ot kontrol başarısı değildir.

İlgili yayınların çalışma türü: belirsiz 47, saha denemesi 27, derleme 8, model/benzetim 6, sistematik derleme 4.

## 6. Gerçek saha sonuçları

### Saha denemesi ve meta-analiz düzeyi (özet)

- “Compared with the original model, YOLO-GFD increased [mAP@… metriği: e-posta maskesi hatasıyla silindi] by 10.61 percentage points, reduced floating-point operations by 0.6 percentage points, and achieved an average precision of 95.77%.” — saha denemesi; birim: 95.77%; ülke: CN; süre: — — https://doi.org/10.3390/agriculture16111237

### Diğer düzeyler (sera, laboratuvar, model; özet)

- “On the validation set, HMTS-YOLO achieved a Precision of 72.736%, Recall of 68.988%, mAP50 of 73.129%, and mAP50-95 of 35.177%, representing improvements of 3.619, 2.665, 4.341, and 4.514 percentage points, respectively, over the baseline.” — model/benzetim; birim: 35.177%, 68.988%, 72.736%, 73.129% — https://doi.org/10.21203/rs.3.rs-11177082/v1
- “Furthermore, tracking performance was evaluated using the LettuceMOT dataset and the self-collected WeedsMOT dataset, demonstrating improvements in Higher-Order Tracking Accuracy (HOTA) accuracy of 12.01% and 8.75% when compared to the ByteTrack and DeepOCSORT algorithms.” — model/benzetim; birim: 12.01%, 8.75% — https://doi.org/10.1016/j.atech.2025.100883

### Tam metinden

- Tam metinden bulgu çıkmadı.

## 7. Başarısız ya da etkisiz yöntemler

- “Integrating all these components together enabled real-time weed management approaches, enhancing the precision and efficiency of herbicide application Independent paired t -tests reveal that there is no significant difference in computational time between lab and field testing.” — https://doi.org/10.1016/j.atech.2024.100678
- “There was no significant difference between herbicide applications and mechanical hoeing for seed yields except for increasing seed yield of P64H34 by Bonaflan WG in 2015.” — https://doi.org/10.33462/jotaf.1102589
- “However, there were no significant differences in most cases.” — https://doi.org/10.3390/agronomy11102084
- “Field performance of the developed system equipped with the quadratic DM-HSI SD classifier indicated no significant difference between variable rate (VR) and uniform application (UA) in terms of mean percentage area coverage (PAC) for the targeted goldenrod spots in both fields.” — https://doi.org/10.1016/j.compag.2019.03.023
- “Without the string trimmer, Tertill was ineffective.” — https://doi.org/10.3390/agronomy12081754
- “Tertill did not significantly reduce monocot weed density but did reduce dicot weed density.” — https://doi.org/10.3390/agronomy12081754
- “The evaluated herbicides did not affect the number of stems per meter and length of the largest stem.” — https://doi.org/10.14393/bj-v34n2a2018-38261
- “Linuron and clomazone did not produce phytotoxicity, did not affect levels of soluble solids, and did not reduce total or "special" tuber yield, and were thus considered more selective for this potato cultivar.” — https://doi.org/10.14393/bj-v34n2a2018-38261

Değişken oranlı püskürtme sisteminin sahada sabit orana göre anlamlı fark yaratmadığı (10.1016/j.compag.2019.03.023) ve ayçiçeğinde mekanik çapa ile herbisit arasında tohum veriminde fark çıkmadığı (10.33462/jotaf.1102589) bildirildi. Mekanik çapanın verimi düşürmeden herbisitin yerini alabileceğini, değişken oranlının ise her koşulda kazanç sağlamadığını gösteriyor. İkinci tur başarısızlıkları: ev bahçesi robotu Tertill, misinalı tırpan olmadan etkisiz kaldı (10.3390/agronomy12081754). Hiperspektral sınıflandırıcılı değişken oranlı uygulama sahada sabit oranlı uygulamadan anlamlı farklı çıkmadı (10.1016/j.compag.2019.03.023). Türkiye'de ayçiçeğinde herbisit ile mekanik çapa arasında tohum veriminde genellikle fark bulunmadı (10.33462/jotaf.1102589). Robotik ot kontrolünün saha düzeyinde ölçülmüş kanıtı hâlâ zayıf; görev bu yüzden kısmi kalabilir.

## 8. Türkiye'de benzer araştırma var mı?

- Yabancı Ot Tespitinde Görüntü İşleme Tabanlı Yaklaşımlar (2023) https://doi.org/10.59287/mgy.1000
- Current Approach in Weed Control: Robotics (2021) https://dergipark.org.tr/tr/pub/tjws/issue/67412/905348
- Görüntü İşleme Tabanlı Hassas İlaçlama Robotu (2014) https://doi.org/10.15832/tbd.33629

## 9. Türkiye'nin hangi bölgelerine uygulanabilir? (öneri — kanıtla kesinleşmedi)

Trakya ayçiçeği, Çukurova pamuk ve mısır, Konya şeker pancarı (sıra arası geniş ürünler robotik çapaya uygun). Öneridir.

## 10. Hangi yeni araştırmalar yapılmalı?

- Türkiye ürün ve yabancı ot türleri için açık etiketli görüntü veri seti.
- Robotik çapanın sıra üzeri ot kontrolündeki etkinliğinin çok lokasyonlu ölçümü.
- Noktasal püskürtmede ilaç tasarrufu ile kontrol başarısının birlikte ölçülmesi.

## 11. AgroEngine hangi yetenekleri kazanmalı?

- Prototip, saha ve ticari aşamayı ayıran teknoloji olgunluk etiketi.
- Teknoloji değerlendirmelerinde 'laboratuvar doğruluğu' ile 'tarla başarısı'nı ayrı alanlarda tutmak.

## Kaynakça (ilgili, kanıt düzeyine göre)

1. Research on Field Weed Detection Methods for Sweet Corn Seedlings and Laser Weed Control Experiments (2026) — saha denemesi — https://doi.org/10.3390/agriculture16111237
2. Design, Development and Evaluation of Targeted Discrete-Flame Weeding for Inter-row Weed Control Using Machine Vision (2014) — saha denemesi — https://doi.org/10.7726/ajast.2014.1003
3. Dye-based field evaluation of an integrated high-precision smart sprayer for weed control in vegetables (2026) — saha denemesi — https://doi.org/10.1007/s11119-026-10425-7
4. Multi-Speed Field Evaluation of a Semi-Autonomous Precision Sprayer for Weed Control in Vegetable Crops (2026) — saha denemesi — https://doi.org/10.48550/arxiv.2610.24893
5. From Precision Mechanization to Smart Automation in Onion and Welsh Onion Production (2026) — saha denemesi — https://doi.org/10.3390/agronomy16202000
6. Vision-Based Robotic System for Selective Weed Detection and Control in Precision Agriculture (2026) — saha denemesi — https://doi.org/10.3390/agriculture16070810
7. Research on base detection method for an intra-row weeding robot in goji berry plantations. (2026) — saha denemesi — https://doi.org/10.3389/frai.2026.1769703
8. Design and experiment of a vision recognition system for maize seedling rows based on SegFormer. (2026) — saha denemesi — https://doi.org/10.3389/fpls.2026.2005451
9. A Comprehensive Review of Plant Root-Stem Detection Methods. (2026) — sistematik derleme — https://doi.org/10.3390/s26227101
10. Evaluation of Integrated Weed Management Practices in Field Crops (2026) — saha denemesi — https://doi.org/10.66572/ajoams.2026.v5.i12.18332
11. Field Validation of a Laser-Based Robotic System for Autonomous Weed Control in Organic Farming (2026) — saha denemesi — https://doi.org/10.3390/agriengineering8040133
12. Effects of mechanical weeding with lightweight autonomous field robots on soil biological indicators (2026) — saha denemesi — https://doi.org/10.5194/egusphere-egu26-18561
13. Publications on the Efficacy of Electrical Weeding (2026) — saha denemesi — https://doi.org/10.1079/9781836992288.0009
14. Innovations in Robots for Weed and Pest Control: A Systematic Review of Cutting-Edge Research (2026) — sistematik derleme — https://doi.org/10.3390/make8020051
15. Integrating global and visual crop-relative guidance for agricultural robots: a review. (2026) — saha denemesi — https://doi.org/10.3389/fpls.2026.2022000
16. Development and Preliminary Evaluation of a Machine Vision‐Guided Smart Sprayer Prototype Toward Precision Vegetable Weeding (2025) — saha denemesi — https://doi.org/10.1002/rob.70132
17. Technology-driven approaches to intelligent mechanical weed control: a systematic review for sustainable weed management (2025) — sistematik derleme — https://doi.org/10.3389/fpls.2025.1734507
18. Precision robotic spot-spraying: Reducing herbicide use and enhancing environmental outcomes in sugarcane (2025) — saha denemesi — https://doi.org/10.1016/j.compag.2025.110365
19. Technical study on the efficiency and models of weed control methods using unmanned ground vehicles: A review (2025) — sistematik derleme — https://doi.org/10.1016/j.aiia.2025.05.003
20. Development and evaluation of a machine vision and deep learning-based smart sprayer system for site-specific weed management in row crops: An edge computing approach (2024) — saha denemesi — https://doi.org/10.1016/j.jafr.2024.101331
21. Development of software interface for AI-driven weed control in robotic vehicles, with time-based evaluation in indoor and field settings (2024) — saha denemesi — https://doi.org/10.1016/j.atech.2024.100678
22. Development of an Autonomous Weed-Weeding Robot Utilizing Edge-AI and Multispectral Computer Vision for Row-Crop Farming (2024) — saha denemesi — https://doi.org/10.68099/asnj.2024.79
23. Agronomic Comparisons of Herbicides with Different Active Ingredients and Mechanical Hoeing for Weed Control in Oleic and Linoleic Type Sunflower (Helianthus annuus L.) Hybrids (2023) — saha denemesi — https://doi.org/10.33462/jotaf.1102589
24. Deep Neural Networks for Weed Detections Towards Precision Weeding (2022) — saha denemesi — https://doi.org/10.13031/aim.202200845
25. Sensor-Based Intrarow Mechanical Weed Control in Sugar Beets with Motorized Finger Weeders (2021) — saha denemesi — https://doi.org/10.3390/agronomy11081517

## Sayılar, motorlar, erişim

- Ham sonuç 297 · tekil aday 128 · ilgili 92 · belirsiz (tarım bağlamı yok) 6 · dışlanan 47
- Özeti olan ilgili yayın 86 · bulgu cümlesi: özet 3, tam metin 0
- Tam metin: denenen 2, okunan 2 — 10.3389/frai.2026.1769703: okundu; 10.3389/fpls.2026.2005451: okundu
- Dışlanan örnekleri: Inteligencia artificial y visión por computador en el agro [dışlama terimi: hasta]; Artificial intelligence, robotics, and internet of things in Indian agriculture: current advances, challenges, and future perspectives. [konu ya da çözüm terimi yok]; YOLO-Based Vision Perception and Automation for Agricultural Robots: A Comprehensive Survey of Algorithms, Applications, and Deployment. [konu ya da çözüm terimi yok]; A Review of Key Technologies for Mountainous Characteristic Agricultural Robots Based on Embodied Intelligence. [konu ya da çözüm terimi yok]; Harnessing Multisensory Perception for the Tomato Agrifood Chain. [konu ya da çözüm terimi yok]
- Motorlar: app.cozum_kesfi.kesfet (OpenAlex, Crossref, DOAJ, Semantic Scholar; 8 dil), Europe PMC araması (İngilizce) ve tam metin API'si, OpenAlex kurum/ülke gruplaması, pdfplumber; ilgi ve kanıt denetimi scripts/global_cozumler20.py.
- Süre 229.2 sn · süreç bellek tepesi 29.5 MB
- Erişilemeyen: semanticscholar/en: HTTP 429: 2 yeniden denemeden sonra sürdü; semanticscholar/en: HTTP 429: 2 yeniden denemeden sonra sürdü. SciELO arama: search.scielo.org: robots.txt yasaklıyor; HAL arama: api.archives-ouvertes.fr/search: robots.txt yasaklıyor; Zenodo API: zenodo.org/api: robots.txt yasaklıyor (OAI yalnız toplu hasat); DergiPark arama: dergipark.org.tr/search: robots.txt yasaklıyor; AGRIS arama: agris.fao.org/search: robots izinli, sunucu bot doğrulaması istiyor (HTTP 403)

## Güvenilirlik

Bulgular özet düzeyinde otomatik seçildi; kaynağında okunmadan kullanılmamalıdır.
