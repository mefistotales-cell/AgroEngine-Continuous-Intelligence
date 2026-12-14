# Yanlış pozitif ve yanlış negatif çözümlemesi

Kör örneklem: 79 yayın, 50 cümle. Etiketleyen Claude; uzman değil. Bir yayın (y21-39, özetsiz) belirlenemediği için etiketsiz bırakıldı.

## Yayın düzeyi (B grubu)

Karışıklık: doğru pozitif 33, yanlış pozitif 5, yanlış negatif 12, doğru negatif 29. A grubunda aynı.

Yanlış pozitifler (B ilgili saydı, etiket ilgisiz):
- y24-87: Intercropping ajowan (Trachyspermum ammi L.) and Securigera (Securigera securidaca L.) enhances soil quality, biodiversity, and land use eff
- y24-12: Organomineral ve kimyasal gübre ile farklı fosfor uygulamalarının silaj mısırın verimi ve fosfor kullanım etkinliği üzerine etkileri
- y25-37: Biyokömür
- y27-29: Obezitede Probiyotiklerin Glukoz ve Lipid Metabolizması Üzerine Etkisi
- y29-79: Physiologie de la production de colostrum chez la truie

Yanlış negatifler (B eledi ya da belirsiz bıraktı, etiket ilgili):
- y21-12 (dışlandı, konu ya da çözüm terimi yok): Sebze Tarımında Allelopati: Yabancı Ot, Nematod ve Zararlı Yönetimi İçin Bir Araç
- y21-31 (dışlandı, konu ya da çözüm terimi yok): ALELOPATIA: DEFINIÇÕES, ASPECTOS QUIÍMICOS E APLICAÇÕES NO CONTROLE DE PLANTAS DANINHAS
- y21-22 (dışlandı, konu ya da çözüm terimi yok): Alelopatia.
- y23-35 (dışlandı, konu ya da çözüm terimi yok): Efeito do composto orgânico e compactação do solo no milho e nutrientes do solo
- y23-7 (dışlandı, konu ya da çözüm terimi yok): The Effects of Soil Compaction and Different Tillage Systems on the Bulk Density and Moisture Content of Soil and the Yields of Winter Oilse
- y25-31 (dışlandı, konu ya da çözüm terimi yok): Influencia del biocarbón aplicado al suelo sobre atributos de rendimiento y calidad de avena forrajera
- y28-6 (dışlandı, konu ya da çözüm terimi yok): Contribution of Precision Livestock Farming Systems to the Improvement of Welfare Status and Productivity of Dairy Animals
- y28-50 (dışlandı, konu ya da çözüm terimi yok): Yapay Zeka Teknolojilerinin Hayvancılıkta Kullanımı
- y29-18 (dışlandı, konu ya da çözüm terimi yok): The Influence of Milk Yield, Milk Fat, Milk Protein and Solids-Not-Fat in Dairy Cows during Early and Peak Lactation Periods on the Concepti
- y30-56 (belirsiz, tarım bağlamı terimi yok): Predicting sensitivity of recently harvested tomatoes and tomato sepals to future fungal infections.
- y30-7 (belirsiz, tarım bağlamı terimi yok): Early detection of pear black spot disease using hyperspectral imaging combined with CNN-Transformer model
- y30-9 (belirsiz, tarım bağlamı terimi yok): Early detection of the fungal disease "apple scab" using SWIR hyperspectral imaging

Nedenler:
- Portekizce ve Türkçe allelopati derlemeleri ile sıkışma çalışmaları, görev ayarındaki çözüm terimleri dar olduğu için elendi ("alelopatia" konu terimi var, ama "sinyal/iletişim" gibi çözüm terimi yok). Bu, öğrenme kaydının değil **görev tanımının** hatasıdır.
- Hiperspektral görevde elma ve armut yayınları "belirsiz" kaldı, çünkü ortak tarım bağlamında ürün adları yok (D17 adayı).

## Derslerin yayın kararını değiştirdiği yayınlar (tüm 709 aday)

- Görev 22: Raumluftbelastung durch flüchtige organische Verbindungen (VOCs) und gesundheitliche Beschwerden — A: belirsiz, B: dışlandı (dışlama terimi: patıent)
- Görev 22: Flüchtige organische Verbindungen in COPD — A: belirsiz, B: dışlandı (dışlama terimi: patient)
- Görev 27: Obsesif Kompulsif Bozukluk ve	Bağırsak Mikrobiyotası — A: ilgili, B: dışlandı (dışlama terimi: patient)
- Görev 27: Research Progress of Gut Microbiota in Immunity and Breast Cancer — A: belirsiz, B: dışlandı (dışlama terimi: cancer)

Dördü de konu dışı (tıp ya da iç ortam havası). Dersler hiçbir ilgili yayını yanlış elemedi. Not: biri "patıent" biçiminde eşleşti; küçük harfe çevirmede Türkçe I→ı dönüşümü İngilizce sözcüğe uygulanıyor. Eşleşme yine doğru sonuç verdi.

## Cümle düzeyi

| | Doğru pozitif | Yanlış pozitif | Yanlış negatif |
|---|---|---|---|
| A (K1) | 4 | 2 | 8 |
| B (K2) | 2 | 1 | 10 |

B'nin yanlış negatifleri:
- c21-44-2: birim=True, karşılaştırma=True, cümlede konu terimi=False, A kararı=False — Sorghum root water extract had a significant effect on CAT activity in giant foxtail, with an increase of 98.82% under the S3 treatment compared with the SCK at 40 d.
- c23-6-1: birim=True, karşılaştırma=True, cümlede konu terimi=False, A kararı=False — Shoot biomass of peas grown in heterogeneous soil at 1.55 g cm−3 increased by 65% when compared to homogenous soil, whereas barley and Arabidopsis shoot biomass did not differ significantly between an
- c24-22-0: birim=False, karşılaştırma=True, cümlede konu terimi=True, A kararı=True — La bioinoculación permitió disminuir la RF, a la mitad (12 g/unidad experimental) de la dosis más adecuada, sin afectar estadísticamente la media de las variables analizadas, igualmente, los contenido
- c24-5-0: birim=True, karşılaştırma=True, cümlede konu terimi=False, A kararı=False — The results revealed that, combined inoculation of onion with VAM and PSB significantly increased all the examined parameters during the study as compared to control as well as to their individual ino
- c24-13-0: birim=True, karşılaştırma=False, cümlede konu terimi=True, A kararı=False — Al comparar los resultados se encontraron diferencias estadísticas significativas en el porcentaje de fósforo soluble, el método A presentó mejores resultados con un porcentaje de 73,8% frente a 62% c
- c26-2-1: birim=True, karşılaştırma=False, cümlede konu terimi=True, A kararı=False — At 30 °C, grain starch content decreased by 2.27% in ZY 309 and 2.70% in JH 5, lipid content decreased by 11.37% and 10.61%, respectively, whereas protein content increased by 11.46% and 9.92%, and co
- c28-74-0: birim=True, karşılaştırma=False, cümlede konu terimi=False, A kararı=False — Reported direct recognition accuracies range from 91.25% to 98.92%, but heterogeneous labels and predominantly internal validation prevent statistical pooling or claims of commercial generalisability.
- c29-11-0: birim=False, karşılaştırma=True, cümlede konu terimi=True, A kararı=True — Early lactation as compared to mid lactating cows were found to have significantly higher (P<0.05) blood serum concentrations of NEFA, BHB and AST and lower blood serum concentrations of glucose (P<0.
- c30-3-0: birim=False, karşılaştırma=True, cümlede konu terimi=False, A kararı=False — The proposed methodology allows the detection of affected trees three months before the appearance of visual symptoms, obtaining a precision higher than 0.9 with Random Forest and Support Vector Machi
- c30-1-0: birim=True, karşılaştırma=True, cümlede konu terimi=False, A kararı=False — Using VI data as features for machine learning improved overall classification performance by 26-37% as compared to the direct use of raw data.

- A'nın bulup B'nin kaçırdığı 2 doğru bulgu (c24-22-0, c29-11-0) D08 birim şartıyla elendi: "12 g/birim" ve "P<0.05" birim sayılmıyor.
- Kalan yanlış negatiflerin çoğunda cümlede konu terimi yok (D10 adayı) ya da karşılaştırma sözcüğü yok ("frente a", "range from").

Yanlış pozitif: c23-51-1 (sıkışma deneyinde, sıkışmasız koşulda ara ekim karşılaştırması). Bulgu, sorunun etkisini değil başka bir faktörü ölçüyor.

## Ders adaylarının izole ölçümü (kalıcılaştırılmadı)

| Kural seti | Bulgu cümlesi | Kesinlik | Duyarlılık |
|---|---|---|---|
| K2 (B, bugünkü etkin dersler) | 23 | %66,7 | %16,7 |
| K2 + D10 adayı (cümle bağlamı: yayın ilgiliyse cümlede konu terimi aranmaz) | 43 | %55,6 | %41,7 |
| K2 + D12 adayı (kat/oran/P değeri birim sayılır) | 34 | %80,0 | %33,3 |
| K2 + D10 + D12 | 56 | %63,6 | %58,3 |
| K2 + D10 + D12 + D13 adayı (karşılaştırmasız eşik 'higher than N' bulgu değil) | 53 | %63,6 | %58,3 |

**Uyarı:** D12 ve D13 bu örneklemin hatalarından türetildi. Bu tablo sınav kanıtı değildir. Adaylar yeni ve ayrı bir örneklemde doğrulanmadan etkinleştirilmemelidir. Olumlu örnek sayısı küçük (12).
