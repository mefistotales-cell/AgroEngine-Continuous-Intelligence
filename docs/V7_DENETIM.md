# AgroEngine V7 denetimi

Bu belge `scripts/v7_denetim.py` ile üretilir; elle düzenlenmez. Eşleme: `config/v7_gelistirme.json`.
Okuma ve besleme arşivdeki son sunucu turundan ölçüldü.

## 1. Dört alanın kaynak sayıları (Küresel 1000 kategorileri)

Kayıtlı kaynak (listede) ile gerçekten okunan ve bilgi hazinesini besleyen kaynak ayrı sayılır.

| Alan | Son bildirilen | V7 hedefi | Listede | Okunuyor | Kayıtlı, okunamıyor | Yalnız yapılandırma | Eksik | Hazineyi besliyor |
|---|---|---|---|---|---|---|---|---|
| Tarım teknolojileri | 5 | 80 | 49 | 6 | 9 | 1 | 33 | 4 |
| Hayvancılık ve yem | 8 | 60 | 55 | 10 | 1 | 3 | 41 | 5 |
| Patent ve Ar-Ge | 2 | 40 | 24 | 0 | 9 | 5 | 10 | 0 |
| Ekonomi ve piyasa | 8 | 60 | 57 | 6 | 6 | 1 | 44 | 6 |

Toplam: son bildirilen 23, V7 hedefi 240, okunan 22, besleyen 15.

## 2. Talimatta adı geçen kaynaklar

Başka kategoride (üniversite, araştırma enstitüsü, haber) zaten kayıtlı kaynak yeniden açılmaz; bulunduğu kategoride sayılır.

| Alan | Talimat | Başka kategoride | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik | Besliyor |
|---|---|---|---|---|---|---|---|
| Tarım teknolojileri | 48 | 10 | 12 | 4 | 2 | 30 | 6 |
| Hayvancılık ve yem | 51 | 12 | 12 | 5 | 4 | 30 | 5 |
| Patent ve Ar-Ge | 20 | 4 | 2 | 2 | 5 | 11 | 0 |
| Ekonomi ve piyasa | 26 | 3 | 5 | 3 | 1 | 17 | 5 |

### Tarım teknolojileri

| Kaynak | Yer | Kategori | Durum | Besliyor |
|---|---|---|---|---|
| ASABE | küresel 1000 | tarim_teknolojisi | eksik | — |
| IEEE Xplore | küresel 1000 | tarim_teknolojisi | eksik | — |
| IEEE RAS | küresel 1000 | tarim_teknolojisi | kayitli_okunamiyor | — |
| EurAgEng | küresel 1000 | tarim_teknolojisi | okunuyor | — |
| Wageningen University & Research | küresel 1000 | universite | okunuyor | — |
| Fraunhofer | küresel 1000 | tarim_teknolojisi | eksik | evet |
| Agroscope | küresel 1000 | arastirma_enstitusu | okunuyor | — |
| NARO | küresel 1000 | arastirma_enstitusu | okunuyor | — |
| CSIRO | kayıt (hedef listesi dışı) | arastirma_enstitusu | kayitli_okunamiyor | — |
| USDA ARS | kayıt (hedef listesi dışı) | ulusal_tarim_kurumu | okunuyor | — |
| MIT Open Agriculture arşivi | küresel 1000 | tarim_teknolojisi | eksik | — |
| Lincoln Agri-Robotics | küresel 1000 | tarim_teknolojisi | eksik | — |
| Harper Adams University | küresel 1000 | universite | okunuyor | — |
| UC Davis Smart Farm | küresel 1000 | tarim_teknolojisi | eksik | — |
| Cornell Digital Agriculture | küresel 1000 | tarim_teknolojisi | eksik | — |
| University of Sydney Australian Centre for Robotics | küresel 1000 | tarim_teknolojisi | eksik | — |
| Carnegie Mellon Robotics Institute | küresel 1000 | tarim_teknolojisi | eksik | — |
| University of Illinois Center for Digital Agriculture | küresel 1000 | tarim_teknolojisi | eksik | — |
| University of Nebraska Agricultural Technology | küresel 1000 | tarim_teknolojisi | eksik | — |
| Purdue Agricultural and Biological Engineering | küresel 1000 | tarim_teknolojisi | eksik | — |
| AgStack | küresel 1000 | tarim_teknolojisi | okunuyor | — |
| farmOS | küresel 1000 | tarim_teknolojisi | eksik | — |
| OpenTEAM | küresel 1000 | tarim_teknolojisi | eksik | — |
| AgOpenGPS | küresel 1000 | tarim_teknolojisi | eksik | — |
| ROS Agriculture | küresel 1000 | tarim_teknolojisi | eksik | — |
| OpenDroneMap | küresel 1000 | tarim_teknolojisi | eksik | — |
| OpenET | küresel 1000 | tarim_teknolojisi | eksik | — |
| QGIS | küresel 1000 | tarim_teknolojisi | eksik | — |
| OGC | küresel 1000 | tarim_teknolojisi | kayitli_okunamiyor | — |
| FIWARE | küresel 1000 | tarim_teknolojisi | eksik | — |
| OpenAg Data Alliance | küresel 1000 | tarim_teknolojisi | eksik | — |
| FarmBot | küresel 1000 | tarim_teknolojisi | eksik | — |
| Open Food Network | küresel 1000 | tarim_teknolojisi | eksik | — |
| GitHub açık kaynak tarım projeleri | küresel 1000 | tarim_teknolojisi | eksik | — |
| Future Farming | kayıt (hedef listesi dışı) | haber_sektorel | okunuyor | evet |
| Precision Farming Dealer | küresel 1000 | tarim_teknolojisi | eksik | — |
| AgFunderNews | kayıt (hedef listesi dışı) | haber_sektorel | kayitli_okunamiyor | evet |
| FIRA | küresel 1000 | tarim_teknolojisi | eksik | — |
| Agritechnica | küresel 1000 | tarim_teknolojisi | eksik | — |
| World Agri-Tech Innovation Summit | küresel 1000 | tarim_teknolojisi | eksik | — |
| CEMA | küresel 1000 | tarim_teknolojisi | okunuyor | — |
| AEF | küresel 1000 | tarim_teknolojisi | eksik | — |
| AgGateway | küresel 1000 | tarim_teknolojisi | yalniz_yapilandirma | — |
| EIT Food | kayıt (hedef listesi dışı) | haber_sektorel | okunuyor | evet |
| Agri-TechE | küresel 1000 | haber_sektorel | yalniz_yapilandirma | — |
| AgriFoodTech araştırma ağları | küresel 1000 | tarim_teknolojisi | eksik | — |
| Farm Progress teknoloji yayınları | küresel 1000 | tarim_teknolojisi | okunuyor | evet |
| DLG Innovation Awards | küresel 1000 | tarim_teknolojisi | okunuyor | evet |

### Hayvancılık ve yem

| Kaynak | Yer | Kategori | Durum | Besliyor |
|---|---|---|---|---|
| WOAH | küresel 1000 | hayvancilik_yem | yalniz_yapilandirma | — |
| FAO DAD-IS | küresel 1000 | hayvancilik_yem | eksik | evet |
| FAO EMPRES-i+ | küresel 1000 | hayvancilik_yem | eksik | — |
| ILRI | kayıt (hedef listesi dışı) | arastirma_enstitusu | okunuyor | evet |
| ICAR | küresel 1000 | hayvancilik_yem | okunuyor | — |
| Interbull | küresel 1000 | hayvancilik_yem | eksik | — |
| International Dairy Federation | küresel 1000 | hayvancilik_yem | yalniz_yapilandirma | — |
| International Meat Secretariat | küresel 1000 | hayvancilik_yem | eksik | — |
| International Poultry Council | küresel 1000 | hayvancilik_yem | eksik | — |
| International Egg Commission | küresel 1000 | hayvancilik_yem | eksik | — |
| EAAP | küresel 1000 | hayvancilik_yem | okunuyor | — |
| ADSA | küresel 1000 | hayvancilik_yem | eksik | — |
| ASAS | küresel 1000 | hayvancilik_yem | eksik | — |
| World Poultry Science Association | küresel 1000 | hayvancilik_yem | okunuyor | evet |
| EFSA Animal Health and Welfare | küresel 1000 | hayvancilik_yem | eksik | — |
| University of Wisconsin Dairy Research | küresel 1000 | hayvancilik_yem | eksik | — |
| Cornell PRO-DAIRY | küresel 1000 | hayvancilik_yem | eksik | — |
| Penn State Dairy Extension | küresel 1000 | hayvancilik_yem | eksik | — |
| University of Minnesota Dairy Extension | küresel 1000 | hayvancilik_yem | eksik | — |
| University of Florida Animal Sciences | küresel 1000 | hayvancilik_yem | eksik | — |
| UC Davis Animal Science | küresel 1000 | hayvancilik_yem | eksik | — |
| Kansas State Animal Sciences | küresel 1000 | hayvancilik_yem | eksik | — |
| Texas A&M Animal Science | küresel 1000 | hayvancilik_yem | eksik | — |
| University of Guelph | küresel 1000 | universite | okunuyor | — |
| University of Alberta | küresel 1000 | universite | okunuyor | — |
| Wageningen Livestock Research | küresel 1000 | hayvancilik_yem | eksik | — |
| Teagasc - The Irish Agriculture and Food Development Authority | küresel 1000 | arastirma_enstitusu | okunuyor | — |
| DairyNZ | kayıt (hedef listesi dışı) | uretici_kurulusu | kayitli_okunamiyor | — |
| Dairy Australia | kayıt (hedef listesi dışı) | uretici_kurulusu | kayitli_okunamiyor | — |
| Meat & Livestock Australia | kayıt (hedef listesi dışı) | uretici_kurulusu | kayitli_okunamiyor | — |
| National Dairy Research Institute | küresel 1000 | arastirma_enstitusu | okunuyor | — |
| INRAE Animal Nutrition | küresel 1000 | hayvancilik_yem | eksik | — |
| Friedrich-Loeffler-Institut | küresel 1000 | hayvancilik_yem | eksik | — |
| National Mastitis Council | küresel 1000 | hayvancilik_yem | okunuyor | — |
| Dairy Cattle Reproduction Council | küresel 1000 | hayvancilik_yem | okunuyor | — |
| Feedipedia | kayıt (hedef listesi dışı) | haber_sektorel | okunuyor | evet |
| Feedtables (INRAE-CIRAD-AFZ) | küresel 1000 | hayvancilik_yem | eksik | — |
| NASEM hayvan besleme | küresel 1000 | hayvancilik_yem | eksik | — |
| FEDNA | küresel 1000 | hayvancilik_yem | eksik | — |
| CVB Feed Tables | küresel 1000 | hayvancilik_yem | eksik | — |
| NorFor | küresel 1000 | hayvancilik_yem | eksik | — |
| CNCPS | küresel 1000 | hayvancilik_yem | eksik | — |
| USDA FoodData Central | küresel 1000 | hayvancilik_yem | eksik | — |
| FAO yem araştırmaları | küresel 1000 | hayvancilik_yem | eksik | — |
| IFIF | küresel 1000 | hayvancilik_yem | yalniz_yapilandirma | — |
| FEFAC | küresel 1000 | hayvancilik_yem | okunuyor | — |
| AFIA | küresel 1000 | hayvancilik_yem | eksik | — |
| Feed Strategy | küresel 1000 | haber_sektorel | kayitli_okunamiyor | — |
| FeedNavigator | küresel 1000 | haber_sektorel | yalniz_yapilandirma | — |
| All About Feed | kayıt (hedef listesi dışı) | haber_sektorel | kayitli_okunamiyor | evet |
| MycoKey | küresel 1000 | hayvancilik_yem | eksik | — |

### Patent ve Ar-Ge

| Kaynak | Yer | Kategori | Durum | Besliyor |
|---|---|---|---|---|
| WIPO PATENTSCOPE | küresel 1000 | patent_arge | yalniz_yapilandirma | — |
| Espacenet | küresel 1000 | patent_arge | yalniz_yapilandirma | — |
| EPO Open Patent Services | küresel 1000 | patent_arge | eksik | — |
| USPTO Open Data Portal | küresel 1000 | patent_arge | eksik | — |
| Google Patents | küresel 1000 | patent_arge | yalniz_yapilandirma | — |
| The Lens | küresel 1000 | patent_arge | eksik | — |
| TÜRKPATENT | Türkiye 250 | merkezi_kamu | okunuyor | — |
| CORDIS | küresel 1000 | patent_arge | yalniz_yapilandirma | — |
| Horizon Europe proje sonuçları | küresel 1000 | patent_arge | eksik | — |
| EU CAP Network | küresel 1000 | patent_arge | yalniz_yapilandirma | — |
| EIP-AGRI | küresel 1000 | patent_arge | eksik | — |
| NSF Award Search | küresel 1000 | patent_arge | kayitli_okunamiyor | — |
| USDA NIFA proje arşivleri | küresel 1000 | patent_arge | eksik | — |
| UKRI Gateway to Research | küresel 1000 | patent_arge | eksik | — |
| Eureka Network | küresel 1000 | patent_arge | eksik | — |
| CGIAR proje veri tabanları | küresel 1000 | patent_arge | eksik | — |
| TÜBİTAK | Türkiye 250 | merkezi_kamu | okunuyor | — |
| TAGEM | Türkiye 250 | merkezi_kamu | kayitli_okunamiyor | — |
| Joint Research Centre | küresel 1000 | arastirma_enstitusu | eksik | — |
| Enterprise Europe Network | küresel 1000 | patent_arge | eksik | — |

### Ekonomi ve piyasa

| Kaynak | Yer | Kategori | Durum | Besliyor |
|---|---|---|---|---|
| USDA Commodity Costs and Returns | küresel 1000 | ekonomi_piyasa | eksik | — |
| USDA ARMS | küresel 1000 | ekonomi_piyasa | eksik | — |
| USDA Agricultural Baseline | küresel 1000 | ekonomi_piyasa | eksik | — |
| agri benchmark | küresel 1000 | ekonomi_piyasa | okunuyor | — |
| IFCN Dairy Research Network | küresel 1000 | ekonomi_piyasa | okunuyor | — |
| EU FADN/FSDN | küresel 1000 | ekonomi_piyasa | eksik | — |
| UC Davis Cost Studies | küresel 1000 | ekonomi_piyasa | eksik | — |
| FINBIN | küresel 1000 | ekonomi_piyasa | eksik | — |
| Center for Farm Financial Management | küresel 1000 | ekonomi_piyasa | kayitli_okunamiyor | — |
| Purdue Center for Commercial Agriculture | küresel 1000 | ekonomi_piyasa | eksik | — |
| Kansas State AgManager | küresel 1000 | ekonomi_piyasa | kayitli_okunamiyor | — |
| Iowa State Ag Decision Maker | küresel 1000 | ekonomi_piyasa | eksik | evet |
| University of Nebraska Crop Budgets | küresel 1000 | ekonomi_piyasa | eksik | — |
| North Dakota State Crop Budgets | küresel 1000 | ekonomi_piyasa | eksik | — |
| University of Illinois Farmdoc | küresel 1000 | ekonomi_piyasa | eksik | — |
| Teagasc National Farm Survey | küresel 1000 | ekonomi_piyasa | eksik | — |
| AHDB | küresel 1000 | hayvancilik_yem | okunuyor | evet |
| DairyNZ Economic Survey | küresel 1000 | ekonomi_piyasa | eksik | — |
| ABARES Farm Surveys | küresel 1000 | ekonomi_piyasa | kayitli_okunamiyor | evet |
| Farm Credit Canada | küresel 1000 | ekonomi_piyasa | yalniz_yapilandirma | — |
| OECD-FAO Agricultural Outlook | küresel 1000 | ekonomi_piyasa | eksik | — |
| World Bank Commodity Markets | küresel 1000 | ekonomi_piyasa | eksik | evet |
| IMF Primary Commodity Prices | küresel 1000 | ekonomi_piyasa | eksik | — |
| CEPEA | kayıt (hedef listesi dışı) | arastirma_enstitusu | okunuyor | evet |
| CONAB üretim maliyetleri | küresel 1000 | ekonomi_piyasa | eksik | — |
| Agriculture and Agri-Food Canada | kayıt (hedef listesi dışı) | ulusal_tarim_kurumu | okunuyor | — |

Talimattaki hayvancılık dergileri: 14; dergi ağında 12; ağda olmayan: Journal of Dairy Research, Translational Animal Science.

## 3. Kanıt düzeyi eşlemesi (V7 B0-B5 → mevcut sınıflandırma)

Yeni sınıflandırma açılmadı. Kesin öneri için en az B4 gerekir.

| V7 | Tanım | Mevcut bilim düzeyi | Doğrulama durumu | Karşılık |
|---|---|---|---|---|
| B0 | Kaynak bulunamadı | — | — | Kayıt yazılmaz; karar destek sorusu 'kanıt gerekli' (app/comparison/decision.py) |
| B1 | Haber veya tanıtım | — | aday | Haber/aday kaydı; agtech talep sınıfı 'üretici beyanı'; hayvancılık K3 (yeniden yayımlama) |
| B2 | Bilimsel yayın künyesi | B0, B1 | künye | Bilimsel künye (tam metin okunmadı) |
| B3 | İncelenmiş bilimsel metin | B2, B3 | künye | Tam metinde özet ya da yöntem okundu (science_fulltext) |
| B4 | Kaynaklı nicel sonuç veya doğrulanmış saha denemesi | B4 | doğrulandı, editör onaylı | Tabloyla eşleşen sonuç (editör onaylı B4); PDF tablosuyla birebir eşleşme; agtech 'bağımsız saha sonucu'; hayvancılık K1 |
| B5 | Birden fazla bağımsız kanıtla desteklenen sonuç | B5, B6 | doğrulandı | Bağımsız araştırmalarla karşılaştırma (bilim B5; Türkiye saha kanıtı B6) ya da iki bağımsız ölçüm |

Eşleme sorunu: yok (her mevcut bilim düzeyi tek V7 düzeyine bağlı).

## 4. Teknoloji alanları ve kayıt standardı

Teknoloji alanı sayısı: 39 (V7 ile 36-39 eklendi).

| V7 konusu | Mevcut alan(lar) |
|---|---|
| Hassas tarım | Hassas tarım |
| Yapay zekâ destekli üretim | Yapay zekâ destekli tarım |
| Tarımsal robotlar | Tarımsal robotlar |
| Otonom tarım makineleri | Otonom traktörler |
| Uydu görüntüleme | Uydu ve uzaktan algılama |
| Bitki hastalıklarının görüntüyle teşhisi | Bitki hastalıklarının erken tespiti, Tarımsal görüntü işleme |
| Akıllı sulama | Akıllı sulama |
| Toprak ve bitki sensörleri | Toprak ve bitki sensörleri |
| Değişken oranlı gübreleme | Değişken oranlı gübreleme |
| Hassas ekim | Hassas ekim |
| Otomatik hasat | Otomatik hasat |
| Tarımsal IoT | IoT |
| Dijital ikizler | Tarımsal dijital ikizler |
| Sera otomasyonu | Akıllı sera |
| Otomatik sağım | Robotik sağım |
| Hassas hayvan besleme | Akıllı yemleme |
| Hayvan sağlık takip sistemleri | Hayvancılıkta erken hastalık tespiti, Hayvan takip sistemleri |
| Akıllı depolama | Soğuk zincir ve depolama |
| Tarımsal enerji teknolojileri | Tarımsal enerji, Agrivoltaik sistemler |
| Gıda işleme otomasyonu | Gıda işleme otomasyonu |
| Tarımsal karar destek yazılımları | Tarımsal karar destek yazılımları, Dijital tarım yönetimi |
| Düşük maliyetli teknoloji (KOBİ işletmeleri) | Düşük maliyetli açık kaynak donanım ve yazılım |

| Standart alanı | Kayıt alanı | Var |
|---|---|---|
| Teknoloji adı | `name` | evet |
| Geliştirici kurum | `developer` | evet |
| Çözdüğü tarımsal sorun | `problem` | evet |
| Kullanıldığı ürün veya hayvan türü | `species` | evet |
| Çalışma prensibi | `principle` | evet |
| Teknoloji olgunluk seviyesi (TRL) | `trl` | evet |
| Prototip durumu | `prototype_status` | evet |
| Saha denemesi | `field_trial` | evet |
| Ticari kullanım durumu | `commercial_use` | evet |
| Yatırım maliyeti | `capex` | evet |
| Yıllık işletme gideri | `opex` | evet |
| Bakım ve servis ihtiyacı | `maintenance` | evet |
| İşçilik tasarrufu | `labour_saving` | evet |
| Su tasarrufu | `water_saving` | evet |
| Enerji tasarrufu | `energy_saving` | evet |
| Gübre ve yem tasarrufu | `input_saving` | evet |
| Verim değişimi | `yield_gain` | evet |
| Yatırım geri dönüş süresi | `payback` | evet |
| Türkiye'de uygulanabilirlik | `turkey_fit` | evet |
| Kaynak ve kanıt seviyesi | `evidence_level` | evet |

Teknoloji senaryoları (`app.agtech.v7_scenarios`): mevcut, teknoloji, dusuk_yatirim, orta_yatirim, kooperatif, olumsuz_piyasa. Kanıtlanmış (bağımsız saha) ve varsayımsal tasarruf ayrı listelenir.

## 5. Patent kayıt standardı

Sınıflar: A01B, A01C, A01D, A01F, A01G, A01J, A01K, A23K, C05, G06V, G01N, G05D, B25J. Geniş sınıflar (G06V, G01N, G05D, B25J) yalnız tarım sözcüğüyle birlikte sayılır; aile tekrarları tek sayılır.

| Standart alanı | Kayıt alanı | Var |
|---|---|---|
| Patent numarası | `publication_number` | evet |
| Başvuru numarası | `application_number` | evet |
| Patent ailesi | `patent_family` | evet |
| Başvuru sahibi | `applicants` | evet |
| Buluş sahipleri | `inventors` | evet |
| Ülke | `country` | evet |
| Başvuru tarihi | `filing_date` | evet |
| Yayın tarihi | `publication_date` | evet |
| Hukuki durum | `legal_status` | evet |
| IPC ve CPC kodları | `ipc_cpc` | evet |
| Çözdüğü sorun | `problem` | evet |
| Teknik yenilik | `innovation` | evet |
| İlgili ürün veya hayvan | `subject` | evet |
| Bilimsel yayın bağlantısı | `publication_link` | evet |
| Prototip kanıtı | `prototype_evidence` | evet |
| Ticari kullanım kanıtı | `commercial_evidence` | evet |
| Türkiye ile ilişkisi | `turkey_link` | evet |
| Kaynak adresi | `source` | evet |

## 6. Ürün bazlı maliyet listesi (23 ürün) ve maliyet motoru

Maliyet motorunda 23 ürün anahtarı var. Mevcut kayıtlar silinmedi.

| Talimat ürünü | Motor anahtarı | Durum | Not |
|---|---|---|---|
| Buğday | wheat | motorda |  |
| Arpa | barley | motorda |  |
| Dane mısır | maize | motorda |  |
| Silajlık mısır | silage_maize | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Ayçiçeği | sunflower | motorda |  |
| Soya | soy | motorda |  |
| Pamuk | cotton | motorda |  |
| Şeker pancarı | sugar_beet | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Patates | potato | motorda |  |
| Kuru soğan | onion | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Domates | tomato | motorda |  |
| Biber | pepper | motorda |  |
| Salatalık | cucumber | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Portakal | citrus | motorda | narenciye grup anahtarı |
| Mandalina | citrus | motorda | narenciye grup anahtarı |
| Limon | citrus | motorda | narenciye grup anahtarı |
| Zeytin | olive | motorda |  |
| Elma | apple | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Kiraz | cherry | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Fındık | hazelnut | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Yonca | alfalfa | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Nohut | chickpea | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |
| Mercimek | lentil | EKSİK | AGROVOC kavramı scripts/agrovoc_build.py ile üretilince motora girer (sunucuda app.v7_dogrulama ölçer); kaynaklı kullanım miktarı ayrıca gerekli. |

Motorda olup talimat listesinde olmayan ürünler (korunur): avocado, banana, cattle, dairy, goat, grape, honey, peanut, poultry, rice, sheep, watermelon.

## 7. Üretim maliyeti kayıt standardı

Kârlılık ve başabaş: maliyet motorunun `karlilik` fonksiyonu (gelir, brüt/net kâr, birim maliyet, başabaş fiyatı ve verimi; destekli ve desteksiz ayrı; karışık yıl ya da endeksli fiyatta 'hesaplanmış senaryo'). Girdi miktarı olmadan tam maliyet yoktur.

| Kalem | Karşılık |
|---|---|
| Tohum miktarı ve fiyatı | bileşen: tohum |
| Fide miktarı ve fiyatı | bileşen: tohum (fide ayrı anahtar) |
| Gübre miktarı ve fiyatı | bileşen: gübre |
| Bitki koruma giderleri | bileşen: ilaç |
| Mazot tüketimi | bileşen: mazot |
| Elektrik tüketimi | bileşen: sulama (elektrik anahtarı) |
| Sulama suyu miktarı | bileşen: sulama |
| Sulama hizmet bedeli | bileşen: sulama (DSİ tarifesi) |
| İşçilik süresi ve ücreti | bileşen: işçilik |
| Makine kullanım gideri | karlilik(degisken_ek) |
| Arazi kirası | bileşen: kira |
| Hasat maliyeti | karlilik(degisken_ek) |
| Nakliye | karlilik(degisken_ek) |
| Depolama | karlilik(degisken_ek) |
| Sigorta | karlilik(sabit_ek) |
| Finansman gideri | karlilik(sabit_ek) |
| Amortisman | karlilik(sabit_ek) |
| Verim | karlilik(verim) |
| Satış fiyatı | karlilik(fiyat) |
| Destekleme tutarı | karlilik(destek) / tarimsal_destek |
| Yan ürün geliri | karlilik(yan_urun) |

## 8. Hayvancılık ekonomik performans göstergeleri

| Gösterge | Fonksiyon (`app.hayvancilik_hesap`) | Var |
|---|---|---|
| Litre başına süt maliyeti | `litre_basi_maliyet` | evet |
| Kilogram canlı ağırlık artışı maliyeti | `uretim_ekonomisi` | evet |
| Kilogram et üretim maliyeti | `uretim_ekonomisi` | evet |
| Yumurta başına maliyet | `uretim_ekonomisi` | evet |
| Hayvan başına günlük yem maliyeti | `gunluk_yem_maliyeti` | evet |
| Yem dönüşüm oranı | `yem_donusum_orani` | evet |
| Süt-yem paritesi | `sut_yem_paritesi` | evet |
| Et-yem paritesi | `et_yem_paritesi` | evet |
| İşçilik maliyeti | `uretim_ekonomisi` | evet |
| Veterinerlik giderleri | `uretim_ekonomisi` | evet |
| Enerji ve su maliyeti | `uretim_ekonomisi` | evet |
| Amortisman | `uretim_ekonomisi` | evet |
| Brüt kâr | `uretim_ekonomisi` | evet |
| Net kâr | `uretim_ekonomisi` | evet |
| Başabaş satış fiyatı | `uretim_ekonomisi` | evet |

## 9. Öncelikli pilot araştırmalar

| No | Başlık | Soru (`config/arastirma_sorulari.json`) | Durum | Not |
|---|---|---|---|---|
| 1 | Türkiye'de süt üretim maliyetinin azaltılması | prototip-b-sut-ekonomisi | soru tanımlı |  |
| 2 | İthal soya küspesine alternatif yerli yemler | v7-yerli-yem | soru tanımlı |  |
| 3 | Besi işletmelerinde ekonomik performans | v7-besi-ekonomisi | soru tanımlı |  |
| 4 | Sıcaklık stresinin süt verimine etkisi | prototip-b-sut-ekonomisi | soru tanımlı | THI motoru ve 'sıcak stresi azaltma' alternatifi |
| 5 | Hassas yemleme teknolojilerinin ekonomik karşılığı | v7-hassas-yemleme | soru tanımlı | agtech alan 25 + v7_scenarios; soru tanımı bekliyor |
| 6 | Hayvan hastalıklarının erken teşhis teknolojileri | v7-hayvan-hastalik-erken-teshis | soru tanımlı | agtech alan 27; WOAH/EMPRES kaynakları; soru tanımı bekliyor |
| 7 | Çukurova mısırında su ve gübre tasarrufu | prototip-a-cukurova-misir | soru tanımlı |  |
| 8 | Buğday üretiminde dünya maliyet karşılaştırması | v7-bugday-dunya-maliyet | soru tanımlı |  |
| 9 | Pamukta hassas tarım teknolojileri | v7-pamuk-hassas-tarim | soru tanımlı |  |
| 10 | Narenciye üretiminde kârlılığın artırılması | prototip-c-cukurova-narenciye | soru tanımlı |  |
| 11 | Akıllı sulamanın ekonomik geri dönüşü | prototip-a-cukurova-misir | soru tanımlı | damla sulama alternatifi; agtech alan 7 |
| 12 | Sera üretiminde enerji maliyetlerinin azaltılması | v7-sera-enerji | soru tanımlı |  |
| 13 | Küçük üreticilere uygun tarım robotları | v7-kucuk-uretici-robot | soru tanımlı | agtech alan 3 ve 35; soru tanımı bekliyor |
| 14 | Açık kaynak tarımsal otomasyon | v7-acik-kaynak-otomasyon | soru tanımlı | agtech alan 35; agtech_ip.github_search |
| 15 | Tarımsal sensörlerin yerli üretim olanakları | v7-yerli-sensor | soru tanımlı | agtech alan 8; soru tanımı bekliyor |
| 16 | Hayvancılıkta otomatik sağlık takibi | v7-hayvan-saglik-takibi | soru tanımlı | agtech alan 26, 27 |
| 17 | Yapay zekâ ile bitki hastalığı teşhisi | v7-yz-bitki-hastaligi | soru tanımlı | agtech alan 13, 5 |
| 18 | Tarımsal atıkların ekonomik değerlendirilmesi | v7-tarimsal-atik | soru tanımlı | agtech alan 23 |
| 19 | Türkiye'de geliştirilebilecek tarımsal teknolojiler | v7-turkiye-teknoloji | soru tanımlı | agtech_turkiye raporu |
| 20 | Dünya patentlerinden Türkiye için yeni Ar-Ge araştırma konuları | v7-patent-arge-konulari | soru tanımlı | agtech_ip.patent_record + aile_sayimi; patent kanalı canlı erişimi doğrulanmadı |

## 10. Derin araştırma programı

| Gün | Görev |
|---|---|
| pazartesi | Bilimsel yayın ve tam metin analizi |
| sali | Üniversite araştırmaları |
| carsamba | Hayvancılık, yem ve araştırma enstitüleri |
| persembe | Teknoloji, patent ve Ar-Ge |
| cuma | Üretim maliyetleri ve piyasa verileri |
| cumartesi | Türkiye-dünya karşılaştırması |
| pazar | Bilgi açığı, kalite ve araştırma sonuçları |

Mevcut haftalık kaynak okuma programı (config/kuresel_1000.json haftalik_program) değişmez. Bu tablo okuma değil, derin araştırma görevlerinin günüdür. Görevler derin_arastirma_gorevleri içinde; sunucu döngüsünde app.derin_arastirma günde en çok bir kez çalıştırır (iş akışı dosyası değişmez).

## 11. Kalan eksikler

- Tarım teknolojileri: okunan 6 / hedef 80 (listede 49, besleyen 4)
- Hayvancılık ve yem: okunan 10 / hedef 60 (listede 55, besleyen 5)
- Patent ve Ar-Ge: okunan 0 / hedef 40 (listede 24, besleyen 0)
- Ekonomi ve piyasa: okunan 6 / hedef 60 (listede 57, besleyen 6)
- Tarım teknolojileri: talimattaki 32 kaynağın okuyucusu yok: ASABE, IEEE Xplore, Fraunhofer, MIT Open Agriculture arşivi, Lincoln Agri-Robotics, UC Davis Smart Farm, Cornell Digital Agriculture, University of Sydney Australian Centre for Robotics, Carnegie Mellon Robotics Institute, University of Illinois Center for Digital Agriculture, University of Nebraska Agricultural Technology, Purdue Agricultural and Biological Engineering, farmOS, OpenTEAM, AgOpenGPS, ROS Agriculture, OpenDroneMap, OpenET, QGIS, FIWARE, OpenAg Data Alliance, FarmBot, Open Food Network, GitHub açık kaynak tarım projeleri, Precision Farming Dealer, FIRA, Agritechnica, World Agri-Tech Innovation Summit, AEF, AgGateway, Agri-TechE, AgriFoodTech araştırma ağları
- Hayvancılık ve yem: talimattaki 34 kaynağın okuyucusu yok: WOAH, FAO DAD-IS, FAO EMPRES-i+, Interbull, International Dairy Federation, International Meat Secretariat, International Poultry Council, International Egg Commission, ADSA, ASAS, EFSA Animal Health and Welfare, University of Wisconsin Dairy Research, Cornell PRO-DAIRY, Penn State Dairy Extension, University of Minnesota Dairy Extension, University of Florida Animal Sciences, UC Davis Animal Science, Kansas State Animal Sciences, Texas A&M Animal Science, Wageningen Livestock Research, INRAE Animal Nutrition, Friedrich-Loeffler-Institut, Feedtables (INRAE-CIRAD-AFZ), NASEM hayvan besleme, FEDNA, CVB Feed Tables, NorFor, CNCPS, USDA FoodData Central, FAO yem araştırmaları, IFIF, AFIA, FeedNavigator, MycoKey
- Patent ve Ar-Ge: talimattaki 16 kaynağın okuyucusu yok: WIPO PATENTSCOPE, Espacenet, EPO Open Patent Services, USPTO Open Data Portal, Google Patents, The Lens, CORDIS, Horizon Europe proje sonuçları, EU CAP Network, EIP-AGRI, USDA NIFA proje arşivleri, UKRI Gateway to Research, Eureka Network, CGIAR proje veri tabanları, Joint Research Centre, Enterprise Europe Network
- Ekonomi ve piyasa: talimattaki 18 kaynağın okuyucusu yok: USDA Commodity Costs and Returns, USDA ARMS, USDA Agricultural Baseline, EU FADN/FSDN, UC Davis Cost Studies, FINBIN, Purdue Center for Commercial Agriculture, Iowa State Ag Decision Maker, University of Nebraska Crop Budgets, North Dakota State Crop Budgets, University of Illinois Farmdoc, Teagasc National Farm Survey, DairyNZ Economic Survey, Farm Credit Canada, OECD-FAO Agricultural Outlook, World Bank Commodity Markets, IMF Primary Commodity Prices, CONAB üretim maliyetleri
- Talimat dergileri dergi ağında yok: Journal of Dairy Research, Translational Animal Science
- Maliyet motorunda olmayan talimat ürünleri: Silajlık mısır, Şeker pancarı, Kuru soğan, Salatalık, Elma, Kiraz, Fındık, Yonca, Nohut, Mercimek. Altyapı hazır: anahtar ve AGROVOC terimi tanımlı (scripts/agrovoc_build.py), sunucu app.v7_dogrulama ile kavramı haftalık ölçer; kavram dosyası yeniden üretilince motor ürünü tanır. Hesap için il bazında kaynaklı kullanım miktarı (gübre, tohum, mazot, ilaç, işçilik, sulama) gerekli; kaynaksız miktar girilmez.
- Derin araştırma programı sunucu döngüsüne (scripts/server/cycle.sh, app.derin_arastirma) bağlandı; sunucuya dağıtım editör onayı ve süren döngünün bitişini bekler.
- Patent kanalları (EPO OPS, Lens, USPTO ODP, PATENTSCOPE): okuyucu app.patent_kanallari hazır ve sunucu döngüsünde; kullanım koşulları editörce doğrulanıp anahtar sunucuya konana kadar kanallar kapalı (config/patent_kanallari.json). USPTO ve PATENTSCOPE için API adresi ve ayrıştırıcı koşul doğrulamasından sonra eklenir. Sorgu istemcisi (`sorgula`, EPO OPS ve Lens) 14 Aralık 2026'da eklendi; kanallar kapalı olduğu için istek göndermez. Aynı gün anahtarsız EPO açık kanalı (Linked Open Data + Publication Server) açıldı; gerçek erişimle 50 tarım patenti okundu.

## 12. Haftalık başarı göstergeleri

Haftalık raporda izlenecek göstergeler: Doğrulanmış teknoloji kaynağı; Doğrulanmış hayvancılık kaynağı; Patent ve Ar-Ge kaynağı; Ekonomik veri kaynağı; İşlenen bilimsel tam metin; Doğrulanmış nicel bulgu; Yeni maliyet kaydı; Eksik girdi miktarı tamamlanan ürün; Yeni patent ailesi; Doğrulanmış saha denemesi; Türkiye'ye uyarlanabilir teknoloji; Tamamlanan ekonomik analiz; Kapatılan bilgi açığı; Gerçek erişim başarı oranı; Veri aktarım hatası; Sunucu kaynak tüketimi; Başarılı ve başarısız testler.
