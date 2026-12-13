# Küresel 1.000 kaynak envanteri (Aşama 1)

Bu belge `scripts/kuresel_1000_envanter.py` ile üretilir; elle düzenlenmez. Türkiye kaynakları (Türkiye 250, 754 ziraat odası) bu hedefin dışındadır.

Sunucu bilgisi: arşivdeki son sunucu turu (`server_source_status`) ve bilgi hazinesi beslemesi.

## Toplam

| Hedef | Listede | Okunuyor | Kayıtlı, okunamıyor | Yalnız yapılandırmada | Eksik | Hazineyi besliyor |
|---|---|---|---|---|---|---|
| 1000 | 711 | 110 | 37 | 83 | 481 | 110 |

- **Okunuyor:** kayıtta, etkin ve sunucunun son turunda `ok`; ya da kayıtta olmasa da açık veri kanalı (`open_data_records`) bu adla kayıt üretiyor.
- **Kayıtlı, okunamıyor:** kayıtta ama kapalı ya da son turda `ok` değil.
- **Yalnız yapılandırmada:** kayıtta yok; maliyet, iklim, hayvancılık vb. bir yapılandırmada geçiyor.
- **Hazineyi besliyor:** bilgi hazinesinde (`knowledge_entries`) bu alan adından kayıt ya da `open_data_records` içinde bu kaynak adıyla kayıt var.
- Hedef listesinde olmayan mevcut uluslararası kayıt kaynakları da sayılır; kategorileri kayıttaki `kind` alanından türetilmiştir (tür: `mevcut_kayit`).

## Kategoriler

| Kategori | Hedef | Listede | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik | Besliyor |
|---|---|---|---|---|---|---|---|
| Uluslararası kurumlar | 40 | 50 | 0 | 0 | 8 | 42 | 0 |
| Ulusal tarım kurumları | 100 | 50 | 16 | 9 | 4 | 21 | 12 |
| Üniversiteler | 150 | 88 | 0 | 0 | 9 | 79 | 3 |
| Araştırma enstitüleri | 100 | 124 | 36 | 8 | 25 | 55 | 30 |
| Bilimsel dergiler ve yayın platformları | 150 | 63 | 0 | 0 | 9 | 54 | 1 |
| Ekonomi ve piyasa kaynakları | 60 | 48 | 1 | 0 | 1 | 46 | 1 |
| İklim, toprak ve su | 60 | 85 | 0 | 0 | 5 | 80 | 0 |
| Hayvancılık ve yem | 60 | 41 | 0 | 0 | 4 | 37 | 0 |
| Tarım teknolojileri | 80 | 21 | 0 | 0 | 1 | 20 | 0 |
| Patent ve Ar-Ge | 40 | 16 | 0 | 0 | 5 | 11 | 0 |
| Üretici kuruluşları | 60 | 31 | 2 | 5 | 2 | 22 | 2 |
| Haber ve sektörel yayınlar | 100 | 94 | 55 | 15 | 10 | 14 | 61 |

## Kaynak türüne göre (kurum, veri seti ve kanal ayrı sayılır)

| Tür | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik |
|---|---|---|---|---|
| dergi | 0 | 0 | 0 | 41 |
| firma | 0 | 0 | 0 | 4 |
| haber | 0 | 0 | 10 | 14 |
| kanal | 0 | 0 | 0 | 10 |
| kurum | 0 | 0 | 52 | 235 |
| mevcut_kayit | 109 | 37 | 0 | 0 |
| platform | 0 | 0 | 9 | 15 |
| savunuculuk | 0 | 0 | 4 | 35 |
| veri_seti | 1 | 0 | 8 | 127 |

## Yapılandırma dosyaları

| Dosya | Kaynak/öğe | Farklı alan adı |
|---|---|---|
| `config/global_sources.json` | 270 | 195 |
| `config/source_inventory.json` | 75 | 54 |
| `config/source_candidates.json` | 264 | 263 |
| `config/kaynak_adaylari.json` | 77 | 51 |
| `config/agris_pilot.json` | 18 | 0 |
| `config/cost_source_catalog.json` | 13 | 11 |
| `config/cost_open_sources.json` | 39 | 15 |
| `config/bilim_tam_metin.json` | 1 | 1 |
| `config/iklim_ham_veri.json` | 4 | 5 |
| `config/hayvancilik.json` | 0 | 0 |
| `config/su_toprak.json` | 0 | 0 |
| `config/agtech.json` | 13 | 6 |
| `config/pdf_sources.json` | 7 | 1 |
| `config/official_tables.json` | 572 | 1 |
| `config/engines.json` | 44 | 0 |
| `config/bilgi_hazinesi_eksikleri.json` | 10 | 0 |

## Motorlar (`config/engines.json`)

Durumlar: aktif: 29, kurulu-değil: 1, pilot-arşivi: 3

| Motor | Durum | Görev |
|---|---|---|
| source_intake | aktif | Kaynak okuma (RSS/Atom, sitemap) |
| content_intake | aktif | Makale metni (HTML + Trafilatura) |
| corroboration | aktif | Olası bağımsız doğrulama (başlık benzerliği) |
| research_scoring | aktif | Editör önceliği |
| seo_preview | aktif | Başlık/açıklama önizlemesi |
| research_memory | aktif | Sürümlü haber hafızası |
| match | aktif | Dünya–Türkiye eşleştirme (AGROVOC ürün adlarıyla) |
| events | aktif | Diller arası aynı olay (model kararı) |
| faostat | aktif | FAOSTAT verim gözlemleri |
| gaps | aktif | Eksik tespiti |
| indicators | aktif | Sürümlü gösterge kaydı |
| pdf_tables | aktif | PDF tablo çıkarımı (Docling) ve doğrulama |
| cost_discovery | aktif | Üretim maliyeti keşfi (kurum arşivleri, ERS CSV, Docling) |
| science | aktif | Bilimsel yayın keşfi (OpenAlex, Crossref) |
| recommend | aktif | Öneri kartı ve senaryo |
| editor_feedback | aktif | Taslak issue'larındaki editör kararları |
| knowledge | aktif | Kalıcı bilgi hazinesi |
| draft | aktif | Taslak ve bağımsız denetim |
| image_check | aktif | Lisanslı görsel adayı (Openverse) |
| analysis_queue | aktif | Bekleyen analiz kuyruğu |
| model_router | aktif | Yapay zekâ sağlayıcı sırası, kota, geçiş |
| review_queue | aktif | Günlük editör kuyruğu |
| run_ledger | aktif | Çalışma özeti, motor katkısı, kanıt sözleşmesi uyumu |
| kusur_kaydi | aktif | Kusur ve doğrulama hazinesi (V4 §18): editör kaydı + otomatik adaylar, ekleme-yalnız geçmiş |
| server_sync | aktif | Sunucu paketini hazineye birleştirme |
| turkey_search | aktif | Olası Türkiye karşılığı (SearXNG) |
| searxng | aktif | Çok dilli meta arama (Docker, 127.0.0.1) |
| agrovoc | aktif | FAO tarım kavramları |
| scrapy | kurulu-değil | Sistematik tarama |
| master_orchestrator | pilot-arşivi | SQLite görev çekirdeği (V7) |
| engine_evolution | pilot-arşivi | Motor adayı karşılaştırma (V8) |
| hayvancilik | aktif | Hayvancılık kayıtları, soru-kanıt ve maliyet hesabı |
| continuous | pilot-arşivi | Yerel MVP görev/kanıt tabloları (V6) |

Kurulmamış (eşik dolunca değerlendirilecek):

- Crawl4AI / Playwright: RSS/HTTP ile alınamayan kritik kaynak oranı iki hafta %25'i aşarsa
- PaddleOCR: Taranmış (metinsiz) PDF kaynağı eklendiğinde
- Semantic Scholar: OpenAlex + Crossref makale ilişkisini karşılamazsa
- NetworkX: Eksik–yayın–öneri–karar ilişkileri knowledge_entries sorgularıyla izlenemez hâle gelirse
- PostgreSQL / pgvector: Birden çok yazar aynı hafızaya eşzamanlı yazmak zorunda kalırsa / çok dilli mükerrer yakalama yetersizse
- SciPy / OR-Tools: Ekonomik motor kaynaklı maliyet verisiyle çalışmaya başladığında
- Redis / LangGraph / Temporal: Akış GitHub Actions süre ya da zamanlama sınırlarını düzenli aşarsa
- MinIO: Belge arşivi data dalı (90 MB) sınırına yaklaşırsa
- ECharts: Editör paneli kurulduğunda
- Prometheus / Grafana: run_ledger ve sağlık issue'ları izlemeye yetmezse
- Restic: Proje sonuna ertelendi (editör kararı, 7 Aralık); yedek GitHub'da

## Uluslararası kurumlar

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IFAD | kurum | ifad.org | yalnız yapılandırmada | `source_candidates` |
| WFP | kurum | wfp.org | eksik |  |
| WTO | kurum | wto.org | yalnız yapılandırmada | `source_candidates` |
| UNCTAD | kurum | unctad.org | eksik |  |
| OECD | kurum | oecd.org | yalnız yapılandırmada | `source_candidates` |
| IMF | kurum | imf.org | eksik |  |
| UNDP | kurum | undp.org | eksik |  |
| UNEP | kurum | unep.org | eksik |  |
| UNIDO | kurum | unido.org | eksik |  |
| International Trade Centre | kurum | intracen.org | eksik |  |
| UN Comtrade | veri_seti | comtradeplus.un.org | yalnız yapılandırmada | `source_candidates` |
| ILOSTAT | veri_seti | ilostat.ilo.org | eksik |  |
| UN Statistics | veri_seti | unstats.un.org | eksik |  |
| Global Environment Facility | kurum | thegef.org | eksik |  |
| Green Climate Fund | kurum | greenclimate.fund | eksik |  |
| African Development Bank | kurum | afdb.org | yalnız yapılandırmada | `source_candidates` |
| Asian Development Bank | kurum | adb.org | eksik |  |
| Inter-American Development Bank | kurum | iadb.org | eksik |  |
| European Investment Bank | kurum | eib.org | eksik |  |
| EBRD | kurum | ebrd.com | eksik |  |
| International Grains Council | kurum | igc.int | yalnız yapılandırmada | `source_candidates` |
| International Sugar Organization | kurum | isosugar.org | eksik |  |
| International Coffee Organization | kurum | ico.org | eksik |  |
| International Cotton Advisory Committee | kurum | icac.org | eksik |  |
| International Olive Council | kurum | internationaloliveoil.org | eksik |  |
| International Organisation of Vine and Wine | kurum | oiv.int | eksik |  |
| IICA | kurum | iica.int | yalnız yapılandırmada | `source_candidates` |
| AU-IBAR | kurum | au-ibar.org | eksik |  |
| RCMRD | kurum | rcmrd.org | eksik |  |
| CILSS | kurum | cilss.int | eksik |  |
| AGRHYMET | kurum | doğrulanmadı | eksik |  |
| ICPAC | kurum | icpac.net | eksik |  |
| UPOV | kurum | upov.int | eksik |  |
| Community Plant Variety Office | kurum | cpvo.europa.eu | eksik |  |
| OECD Seed Schemes | veri_seti | doğrulanmadı | eksik |  |
| EPPO Global Database | veri_seti | gd.eppo.int | eksik |  |
| IPPC | kurum | ippc.int | eksik |  |
| FAO Desert Locust Information Service | veri_seti | doğrulanmadı | eksik |  |
| EFSA Plant Health | kurum | doğrulanmadı | eksik |  |
| Codex Alimentarius | kurum | doğrulanmadı | eksik |  |
| EFSA | kurum | efsa.europa.eu | yalnız yapılandırmada | `source_candidates` |
| FAO INFOODS | veri_seti | doğrulanmadı | eksik |  |
| RASFF | veri_seti | doğrulanmadı | eksik |  |
| FAO Food Loss and Waste Database | veri_seti | doğrulanmadı | eksik |  |
| IEA | kurum | iea.org | eksik |  |
| IRENA | kurum | irena.org | eksik |  |
| Global Methane Initiative | kurum | globalmethane.org | eksik |  |
| European Environment Agency | kurum | eea.europa.eu | eksik |  |
| IEA Bioenergy | kurum | ieabioenergy.com | eksik |  |
| International Maritime Organization | kurum | imo.org | eksik |  |

## Ulusal tarım kurumları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| USDA National Agricultural Library | kurum | nal.usda.gov | eksik |  |
| USDA Ag Data Commons | veri_seti | agdatacommons.nal.usda.gov | eksik |  |
| USDA NIFA | kurum | nifa.usda.gov | yalnız yapılandırmada | `source_candidates` |
| SARE | kurum | sare.org | eksik |  |
| Cooperative Extension | platform | extension.org | eksik |  |
| Agricultural Marketing Resource Center | kurum | agmrc.org | eksik |  |
| USDA Risk Management Agency | kurum | rma.usda.gov | eksik |  |
| USDA NRCS | kurum | nrcs.usda.gov | eksik |  |
| GRDC | kurum | grdc.com.au | yalnız yapılandırmada | `source_candidates` |
| AgriFutures Australia | kurum | agrifutures.com.au | yalnız yapılandırmada | `source_candidates` |
| Cotton Research and Development Corporation | kurum | crdc.com.au | eksik |  |
| Hort Innovation | kurum | horticulture.com.au | eksik |  |
| Agriculture Victoria | kurum | agriculture.vic.gov.au | eksik |  |
| Queensland Department of Primary Industries | kurum | doğrulanmadı | eksik |  |
| NSW Department of Primary Industries and Regional Development | kurum | doğrulanmadı | eksik |  |
| New Zealand Ministry for Primary Industries | kurum | mpi.govt.nz | yalnız yapılandırmada | `source_candidates` |
| Stats NZ | veri_seti | stats.govt.nz | eksik |  |
| SENASA Argentina | kurum | doğrulanmadı | eksik |  |
| SENASA Peru | kurum | doğrulanmadı | eksik |  |
| SAG Chile | kurum | sag.gob.cl | eksik |  |
| USDA APHIS | kurum | aphis.usda.gov | eksik |  |
| FDA Food | kurum | fda.gov/food | eksik |  |
| USDA FSIS | kurum | fsis.usda.gov | eksik |  |
| US EIA | kurum | eia.gov | eksik |  |
| NREL | kurum | nrel.gov | eksik |  |
| USDA AMS | mevcut_kayit | ams.usda.gov | okunuyor | USDA AMS (besliyor: 10 bilgi, 0 açık veri) |
| USDA ERS | mevcut_kayit | ers.usda.gov | okunuyor | USDA ERS |
| USDA NASS | mevcut_kayit | nass.usda.gov | okunuyor | USDA NASS (besliyor: 3 bilgi, 0 açık veri) |
| USDA FAS | mevcut_kayit | fas.usda.gov | kayıtlı, okunamıyor | USDA FAS |
| Statistics Canada | mevcut_kayit | statcan.gc.ca | okunuyor | Statistics Canada |
| Agriculture and Agri-Food Canada | mevcut_kayit | agriculture.canada.ca | okunuyor | Agriculture and Agri-Food Canada |
| CONAB | mevcut_kayit | gov.br | kayıtlı, okunamıyor | CONAB |
| IBGE | mevcut_kayit | ibge.gov.br | kayıtlı, okunamıyor | IBGE |
| ODEPA Chile | mevcut_kayit | odepa.gob.cl | kayıtlı, okunamıyor | ODEPA Chile (besliyor: 10 bilgi, 0 açık veri) |
| EU Agri-food Data | mevcut_kayit | agridata.ec.europa.eu | kayıtlı, okunamıyor | EU Agri-food Data |
| Eurostat | mevcut_kayit | ec.europa.eu | okunuyor | Eurostat (besliyor: 43 bilgi, 0 açık veri) |
| Çin Tarım Bakanlığı | mevcut_kayit | english.moa.gov.cn | kayıtlı, okunamıyor | Çin Tarım Bakanlığı |
| Çin İstatistik Bürosu | mevcut_kayit | stats.gov.cn | kayıtlı, okunamıyor | Çin İstatistik Bürosu |
| MAFF Japan | mevcut_kayit | maff.go.jp | okunuyor | MAFF Japan (besliyor: 30 bilgi, 0 açık veri) |
| ABARES | mevcut_kayit | agriculture.gov.au | kayıtlı, okunamıyor | ABARES (besliyor: 10 bilgi, 0 açık veri) |
| FAOSTAT | mevcut_kayit | fao.org | okunuyor | FAOSTAT (besliyor: 982 bilgi, 0 açık veri) |
| AMIS | mevcut_kayit | amis-outlook.org | kayıtlı, okunamıyor | AMIS |
| World Bank | mevcut_kayit | worldbank.org | okunuyor | World Bank (besliyor: 21 bilgi, 0 açık veri) |
| IPCC | mevcut_kayit | ipcc.ch | okunuyor | IPCC (besliyor: 4 bilgi, 0 açık veri) |
| Copernicus | mevcut_kayit | eu-space.europa.eu | okunuyor | Copernicus |
| USDA ARS | mevcut_kayit | ars.usda.gov | okunuyor | USDA ARS |
| NOAA Climate | mevcut_kayit | climate.gov | okunuyor | NOAA Climate |
| DEFRA Farming Blog | mevcut_kayit | defrafarming.blog.gov.uk | okunuyor | DEFRA Farming Blog (besliyor: 11 bilgi, 0 açık veri) |
| GOV.UK DEFRA | mevcut_kayit | gov.uk | okunuyor | GOV.UK DEFRA (besliyor: 11 bilgi, 0 açık veri) |
| Rural News NZ | mevcut_kayit | ruralnewsgroup.co.nz | okunuyor | Rural News NZ (besliyor: 65 bilgi, 0 açık veri) |

## Üniversiteler

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| Cornell University | kurum | cornell.edu | yalnız yapılandırmada | `source_candidates` |
| University of California, Davis | kurum | ucdavis.edu | eksik |  |
| Purdue University | kurum | purdue.edu | yalnız yapılandırmada | `source_candidates` |
| Texas A&M University | kurum | tamu.edu | yalnız yapılandırmada | `source_candidates` |
| Kansas State University | kurum | k-state.edu | yalnız yapılandırmada | `source_candidates` |
| Michigan State University | kurum | msu.edu | eksik |  |
| Ohio State University | kurum | osu.edu | eksik |  |
| University of Minnesota | kurum | umn.edu | yalnız yapılandırmada | `source_candidates` (besliyor: 2 bilgi, 0 açık veri) |
| North Dakota State University | kurum | ndsu.edu | eksik |  |
| South Dakota State University | kurum | sdstate.edu | eksik |  |
| Oklahoma State University | kurum | okstate.edu | eksik |  |
| Colorado State University | kurum | colostate.edu | eksik |  |
| Pennsylvania State University | kurum | psu.edu | yalnız yapılandırmada | `source_candidates` |
| University of Georgia | kurum | uga.edu | eksik |  |
| University of Arkansas | kurum | uark.edu | eksik |  |
| Mississippi State University | kurum | msstate.edu | eksik |  |
| Auburn University | kurum | auburn.edu | eksik |  |
| Clemson University | kurum | clemson.edu | eksik |  |
| Louisiana State University | kurum | lsu.edu | eksik |  |
| Washington State University | kurum | wsu.edu | eksik |  |
| Oregon State University | kurum | oregonstate.edu | eksik |  |
| University of Idaho | kurum | uidaho.edu | eksik |  |
| Utah State University | kurum | usu.edu | eksik |  |
| University of Missouri | kurum | missouri.edu | eksik |  |
| University of Kentucky | kurum | uky.edu | eksik |  |
| University of Hohenheim | kurum | uni-hohenheim.de | eksik |  |
| University of Bonn | kurum | uni-bonn.de | eksik |  |
| University of Göttingen | kurum | uni-goettingen.de | eksik |  |
| Technical University of Munich | kurum | tum.de | eksik |  |
| Swedish University of Agricultural Sciences | kurum | slu.se | yalnız yapılandırmada | `agris_pilot`, `source_candidates` (besliyor: 2 bilgi, 0 açık veri) |
| University of Copenhagen | kurum | ku.dk | eksik |  |
| Aarhus University | kurum | au.dk | eksik |  |
| University of Helsinki | kurum | helsinki.fi | eksik |  |
| University of Reading | kurum | reading.ac.uk | eksik |  |
| Harper Adams University | kurum | harper-adams.ac.uk | eksik |  |
| University of Nottingham | kurum | nottingham.ac.uk | eksik |  |
| University of Edinburgh | kurum | ed.ac.uk | eksik |  |
| University of Bologna | kurum | unibo.it | eksik |  |
| University of Padua | kurum | unipd.it | eksik |  (besliyor: 2 bilgi, 0 açık veri) |
| University of Milan | kurum | unimi.it | eksik |  |
| University of Turin | kurum | unito.it | eksik |  |
| University of Córdoba | kurum | uco.es | eksik |  |
| Universitat Politècnica de València | kurum | upv.es | eksik |  |
| University of Lleida | kurum | udl.cat | eksik |  |
| AgroParisTech | kurum | agroparistech.fr | eksik |  |
| Czech University of Life Sciences Prague | kurum | czu.cz | eksik |  |
| Warsaw University of Life Sciences | kurum | sggw.edu.pl | eksik |  |
| Hungarian University of Agriculture and Life Sciences | kurum | uni-mate.hu | eksik |  |
| BOKU University Vienna | kurum | boku.ac.at | eksik |  |
| ETH Zürich | kurum | ethz.ch | eksik |  |
| China Agricultural University | kurum | cau.edu.cn | yalnız yapılandırmada | `source_candidates` |
| Nanjing Agricultural University | kurum | njau.edu.cn | yalnız yapılandırmada | `source_candidates` |
| Zhejiang University | kurum | zju.edu.cn | eksik |  |
| Huazhong Agricultural University | kurum | hzau.edu.cn | eksik |  |
| University of Tokyo | kurum | u-tokyo.ac.jp | eksik |  |
| Kyoto University | kurum | kyoto-u.ac.jp | eksik |  |
| Hokkaido University | kurum | hokudai.ac.jp | eksik |  |
| Seoul National University | kurum | snu.ac.kr | eksik |  |
| Punjab Agricultural University | kurum | pau.edu | eksik |  |
| Tamil Nadu Agricultural University | kurum | tnau.ac.in | eksik |  |
| University of Agriculture Faisalabad | kurum | uaf.edu.pk | eksik |  |
| Kasetsart University | kurum | ku.ac.th | eksik |  |
| Universiti Putra Malaysia | kurum | upm.edu.my | eksik |  |
| University of Queensland | kurum | uq.edu.au | eksik |  |
| University of Adelaide | kurum | adelaide.edu.au | eksik |  |
| University of Melbourne | kurum | unimelb.edu.au | eksik |  |
| University of Western Australia | kurum | uwa.edu.au | eksik |  |
| University of Sydney | kurum | sydney.edu.au | eksik |  |
| Lincoln University | kurum | lincoln.ac.nz | eksik |  |
| Massey University | kurum | massey.ac.nz | eksik |  |
| Sultan Qaboos University | kurum | squ.edu.om | eksik |  |
| King Abdullah University of Science and Technology | kurum | kaust.edu.sa | eksik |  |
| King Saud University | kurum | ksu.edu.sa | eksik |  |
| United Arab Emirates University | kurum | uaeu.ac.ae | eksik |  |
| University of Pretoria | kurum | up.ac.za | eksik |  |
| Stellenbosch University | kurum | sun.ac.za | eksik |  |
| University of Nairobi | kurum | uonbi.ac.ke | eksik |  |
| University of São Paulo ESALQ | kurum | esalq.usp.br | eksik |  |
| Federal University of Viçosa | kurum | ufv.br | eksik |  |
| University of Campinas | kurum | unicamp.br | eksik |  |
| Federal University of Lavras | kurum | ufla.br | eksik |  |
| Universidad de Buenos Aires | kurum | uba.ar | eksik |  |
| Universidad Nacional de Córdoba | kurum | unc.edu.ar | eksik |  |
| Universidad de Chile | kurum | uchile.cl | eksik |  |
| Universidad Nacional Agraria La Molina | kurum | lamolina.edu.pe | eksik |  |
| Universidad Nacional de Colombia | kurum | unal.edu.co | eksik |  |
| Universidad Autónoma Chapingo | kurum | chapingo.mx | eksik |  |
| UC IPM | kurum | ipm.ucanr.edu | eksik |  |

## Araştırma enstitüleri

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IRRI | kurum | irri.org | yalnız yapılandırmada | `source_candidates` |
| ICRISAT | kurum | icrisat.org | yalnız yapılandırmada | `source_candidates` |
| IITA | kurum | iita.org | yalnız yapılandırmada | `source_candidates` |
| AfricaRice | kurum | africarice.org | eksik |  |
| Alliance of Bioversity International and CIAT | kurum | alliancebioversityciat.org | yalnız yapılandırmada | `source_candidates` |
| World Vegetable Center | kurum | worldveg.org | yalnız yapılandırmada | `source_candidates` |
| CABI | kurum | cabi.org | yalnız yapılandırmada | `source_candidates` |
| CABI Digital Library | platform | cabidigitallibrary.org | eksik |  |
| icipe | kurum | icipe.org | yalnız yapılandırmada | `source_candidates` |
| CIRAD | kurum | cirad.fr | yalnız yapılandırmada | `source_candidates` |
| CATIE | kurum | catie.ac.cr | eksik |  |
| SEARCA | kurum | searca.org | yalnız yapılandırmada | `source_candidates` |
| ICIMOD | kurum | icimod.org | eksik |  |
| IIASA | kurum | iiasa.ac.at | eksik |  |
| Joint Research Centre | kurum | joint-research-centre.ec.europa.eu | eksik |  |
| Agroscope | kurum | agroscope.admin.ch | eksik |  |
| FiBL | kurum | fibl.org | eksik |  |
| Julius Kühn Institute | kurum | julius-kuehn.de | yalnız yapılandırmada | `source_candidates` |
| Thünen Institute | kurum | thuenen.de | yalnız yapılandırmada | `source_candidates` |
| SEGES Innovation | kurum | segesinnovation.dk | yalnız yapılandırmada | `source_candidates` |
| SRUC | kurum | sruc.ac.uk | yalnız yapılandırmada | `source_candidates` |
| James Hutton Institute | kurum | hutton.ac.uk | eksik |  |
| AgriFood Lithuania | kurum | doğrulanmadı | eksik |  |
| CREA | kurum | crea.gov.it | yalnız yapılandırmada | `source_candidates` |
| INIA-CSIC | kurum | inia.es | eksik |  |
| IRTA | kurum | irta.cat | eksik |  |
| ACTA | kurum | acta.asso.fr | eksik |  |
| ARVALIS | kurum | arvalis.fr | yalnız yapılandırmada | `source_candidates` |
| Terres Inovia | kurum | terresinovia.fr | yalnız yapılandırmada | `source_candidates` |
| Chinese Academy of Agricultural Sciences | kurum | caas.cn | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| Chinese Academy of Sciences | kurum | cas.cn | eksik |  |
| NARO | kurum | naro.go.jp | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| Rural Development Administration Korea | kurum | rda.go.kr | yalnız yapılandırmada | `source_candidates` |
| Indian Agricultural Research Institute | kurum | iari.res.in | yalnız yapılandırmada | `source_candidates` |
| National Dairy Research Institute | kurum | ndri.res.in | eksik |  |
| Bangladesh Agricultural Research Institute | kurum | bari.gov.bd | eksik |  |
| Bangladesh Rice Research Institute | kurum | brri.gov.bd | eksik |  |
| Pakistan Agricultural Research Council | kurum | parc.gov.pk | eksik |  |
| MARDI | kurum | mardi.gov.my | yalnız yapılandırmada | `source_candidates` |
| Philippine Rice Research Institute | kurum | philrice.gov.ph | eksik |  |
| Vietnam Academy of Agricultural Sciences | kurum | doğrulanmadı | eksik |  |
| BRIN | kurum | brin.go.id | eksik |  |
| KALRO | kurum | kalro.org | yalnız yapılandırmada | `source_candidates` |
| Agricultural Research Council South Africa | kurum | arc.agric.za | yalnız yapılandırmada | `source_candidates` |
| Ethiopian Institute of Agricultural Research | kurum | doğrulanmadı | eksik |  |
| Ghana CSIR | kurum | csir.org.gh | eksik |  |
| Senegal ISRA | kurum | doğrulanmadı | eksik |  |
| INRA Maroc | kurum | inra.org.ma | yalnız yapılandırmada | `source_candidates` |
| Egypt Agricultural Research Center | kurum | doğrulanmadı | eksik |  |
| Tunisia IRESA | kurum | doğrulanmadı | eksik |  |
| National Agricultural Research Center Jordan | kurum | doğrulanmadı | eksik |  |
| AREEO Iran | kurum | doğrulanmadı | eksik |  |
| INIFAP | kurum | gob.mx/inifap | yalnız yapılandırmada | `source_candidates` |
| AGROSAVIA | kurum | agrosavia.co | eksik |  |
| INIAP Ecuador | kurum | iniap.gob.ec | eksik |  |
| INIA Peru | kurum | gob.pe/inia | eksik |  |
| IPTA Paraguay | kurum | doğrulanmadı | eksik |  |
| INIA Venezuela | kurum | doğrulanmadı | eksik |  |
| Genesys PGR | veri_seti | genesys-pgr.org | eksik |  |
| GRIN-Global | veri_seti | doğrulanmadı | eksik |  |
| USDA National Plant Germplasm System | veri_seti | doğrulanmadı | eksik |  |
| Crop Trust | kurum | croptrust.org | eksik |  |
| EURISCO | veri_seti | doğrulanmadı | eksik |  |
| FAO WIEWS | veri_seti | doğrulanmadı | eksik |  |
| Ensembl Plants | veri_seti | doğrulanmadı | eksik |  |
| Gramene | veri_seti | gramene.org | eksik |  |
| MaizeGDB | veri_seti | maizegdb.org | eksik |  |
| GrainGenes | veri_seti | doğrulanmadı | eksik |  |
| SoyBase | veri_seti | soybase.org | eksik |  |
| Rice SNP-Seek | veri_seti | doğrulanmadı | eksik |  |
| TAIR | veri_seti | arabidopsis.org | eksik |  |
| Sol Genomics Network | veri_seti | solgenomics.net | eksik |  |
| CABI PlantwisePlus Knowledge Bank | veri_seti | doğrulanmadı | eksik |  |
| GBIF | veri_seti | gbif.org | eksik |  |
| iNaturalist | veri_seti | inaturalist.org | eksik |  |
| PlantVillage | platform | doğrulanmadı | eksik |  |
| PlantDoc | veri_seti | doğrulanmadı | eksik |  |
| EuroFIR | veri_seti | eurofir.org | eksik |  |
| Open Food Facts | veri_seti | openfoodfacts.org | eksik |  |
| Global Research Alliance on Agricultural Greenhouse Gases | kurum | globalresearchalliance.org | eksik |  |
| Farmdoc | mevcut_kayit | farmdocdaily.illinois.edu | okunuyor | Farmdoc (besliyor: 24 bilgi, 0 açık veri) |
| Iowa State Extension | mevcut_kayit | extension.iastate.edu | okunuyor | Iowa State Extension (besliyor: 17 bilgi, 0 açık veri) |
| Embrapa | mevcut_kayit | embrapa.br | kayıtlı, okunamıyor | Embrapa |
| CEPEA | mevcut_kayit | cepea.org.br | okunuyor | CEPEA (besliyor: 30 bilgi, 0 açık veri) |
| INTA | mevcut_kayit | argentina.gob.ar | okunuyor | INTA |
| INIA Uruguay | mevcut_kayit | inia.uy | kayıtlı, okunamıyor | INIA Uruguay (besliyor: 8 bilgi, 0 açık veri) |
| Wageningen | mevcut_kayit | wur.nl | okunuyor | Wageningen (besliyor: 22 bilgi, 0 açık veri) |
| Teagasc | mevcut_kayit | teagasc.ie | okunuyor | Teagasc |
| INRAE | mevcut_kayit | inrae.fr | kayıtlı, okunamıyor | INRAE |
| ICAR India | mevcut_kayit | icar.org.in | okunuyor | ICAR India (besliyor: 9 bilgi, 0 açık veri) |
| ILRI | mevcut_kayit | ilri.org | okunuyor | ILRI (besliyor: 18 bilgi, 0 açık veri) |
| ICRAF | mevcut_kayit | worldagroforestry.org | kayıtlı, okunamıyor | ICRAF |
| CSIRO | mevcut_kayit | csiro.au | kayıtlı, okunamıyor | CSIRO |
| CGIAR | mevcut_kayit | cgiar.org | okunuyor | CGIAR (besliyor: 23 bilgi, 0 açık veri) |
| OpenAlex | mevcut_kayit | openalex.org | okunuyor | OpenAlex (besliyor: 21 bilgi, 0 açık veri) |
| Crossref | mevcut_kayit | crossref.org | okunuyor | Crossref (besliyor: 9 bilgi, 0 açık veri) |
| IFPRI | mevcut_kayit | ifpri.org | kayıtlı, okunamıyor | IFPRI |
| CIMMYT | mevcut_kayit | cimmyt.org | okunuyor | CIMMYT (besliyor: 34 bilgi, 0 açık veri) |
| ICARDA | mevcut_kayit | icarda.org | okunuyor | ICARDA |
| CIP | mevcut_kayit | cipotato.org | kayıtlı, okunamıyor | CIP (besliyor: 18 bilgi, 0 açık veri) |
| IWMI | mevcut_kayit | iwmi.org | kayıtlı, okunamıyor | IWMI (besliyor: 17 bilgi, 0 açık veri) |
| WorldFish | mevcut_kayit | worldfishcenter.org | okunuyor | WorldFish |
| ICBA | mevcut_kayit | biosaline.org | okunuyor | ICBA |
| ScienceDaily Agriculture | mevcut_kayit | sciencedaily.com | okunuyor | ScienceDaily Agriculture (besliyor: 28 bilgi, 0 açık veri) |
| UC ANR | mevcut_kayit | ucanr.edu | okunuyor | UC ANR (besliyor: 18 bilgi, 0 açık veri) |
| UNL CropWatch | mevcut_kayit | cropwatch.unl.edu | okunuyor | UNL CropWatch |
| UW Extension | mevcut_kayit | extension.wisc.edu | okunuyor | UW Extension (besliyor: 4 bilgi, 0 açık veri) |
| UF IFAS | mevcut_kayit | blogs.ifas.ufl.edu | okunuyor | UF IFAS (besliyor: 95 bilgi, 0 açık veri) |
| Rothamsted Research | mevcut_kayit | rothamsted.ac.uk | okunuyor | Rothamsted Research |
| John Innes Centre | mevcut_kayit | jic.ac.uk | okunuyor | John Innes Centre (besliyor: 12 bilgi, 0 açık veri) |
| LandbrugsAvisen | mevcut_kayit | landbrugsavisen.dk | okunuyor | LandbrugsAvisen (besliyor: 97 bilgi, 0 açık veri) |
| ATL | mevcut_kayit | atl.nu | okunuyor | ATL (besliyor: 48 bilgi, 0 açık veri) |
| NIBIO | mevcut_kayit | nibio.no | okunuyor | NIBIO (besliyor: 16 bilgi, 0 açık veri) |
| Luke | mevcut_kayit | luke.fi | okunuyor | Luke (besliyor: 2 bilgi, 0 açık veri) |
| INIA Chile | mevcut_kayit | inia.cl | okunuyor | INIA Chile (besliyor: 11 bilgi, 0 açık veri) |
| NAMC | mevcut_kayit | namc.co.za | okunuyor | NAMC (besliyor: 22 bilgi, 0 açık veri) |
| FARA | mevcut_kayit | faraafrica.org | okunuyor | FARA (besliyor: 6 bilgi, 0 açık veri) |
| AGRA | mevcut_kayit | agra.org | okunuyor | AGRA (besliyor: 8 bilgi, 0 açık veri) |
| AATF | mevcut_kayit | aatf-africa.org | okunuyor | AATF (besliyor: 50 bilgi, 0 açık veri) |
| Volcani Institute | mevcut_kayit | agri.gov.il | okunuyor | Volcani Institute (besliyor: 12 bilgi, 0 açık veri) |
| JIRCAS | mevcut_kayit | jircas.go.jp | okunuyor | JIRCAS |
| NDDB | mevcut_kayit | nddb.coop | okunuyor | NDDB |
| MPOB | mevcut_kayit | mpob.gov.my | okunuyor | MPOB (besliyor: 11 bilgi, 0 açık veri) |
| Beef Central | mevcut_kayit | beefcentral.com | okunuyor | Beef Central (besliyor: 51 bilgi, 0 açık veri) |

## Bilimsel dergiler ve yayın platformları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| PubMed | platform | pubmed.ncbi.nlm.nih.gov | eksik |  |
| Europe PMC | platform | europepmc.org | yalnız yapılandırmada | `source_candidates` |
| DOAJ | platform | doaj.org | yalnız yapılandırmada | `agtech`, `source_candidates` (besliyor: 2 bilgi, 0 açık veri) |
| CORE | platform | core.ac.uk | yalnız yapılandırmada | `source_candidates` |
| BASE | platform | base-search.net | eksik |  |
| Semantic Scholar | platform | semanticscholar.org | yalnız yapılandırmada | `agtech`, `engines` |
| OpenAIRE | platform | explore.openaire.eu | yalnız yapılandırmada | `source_candidates` |
| Zenodo | platform | zenodo.org | yalnız yapılandırmada | `agtech`, `source_candidates` |
| Figshare | platform | figshare.com | eksik |  |
| Dryad | platform | datadryad.org | eksik |  |
| DataCite | platform | datacite.org | eksik |  |
| Unpaywall | platform | unpaywall.org | eksik |  |
| Harvard Dataverse | platform | dataverse.harvard.edu | eksik |  |
| OSF | platform | osf.io | yalnız yapılandırmada | `agtech` |
| bioRxiv | platform | biorxiv.org | yalnız yapılandırmada | `source_candidates` |
| arXiv | platform | arxiv.org | eksik |  |
| Research Square | platform | researchsquare.com | eksik |  |
| RePEc | platform | repec.org | eksik |  |
| AgEcon Search | platform | ageconsearch.umn.edu | yalnız yapılandırmada | `source_candidates` |
| NAL AGRICOLA | platform | doğrulanmadı | eksik |  |
| NCBI BioProject | veri_seti | doğrulanmadı | eksik |  |
| NCBI Sequence Read Archive | veri_seti | doğrulanmadı | eksik |  |
| Field Crops Research | dergi | doğrulanmadı | eksik |  |
| European Journal of Agronomy | dergi | doğrulanmadı | eksik |  |
| Agronomy Journal | dergi | doğrulanmadı | eksik |  |
| Crop Science | dergi | doğrulanmadı | eksik |  |
| Agricultural Systems | dergi | doğrulanmadı | eksik |  |
| Agricultural and Forest Meteorology | dergi | doğrulanmadı | eksik |  |
| Agricultural Water Management | dergi | doğrulanmadı | eksik |  |
| Plant and Soil | dergi | doğrulanmadı | eksik |  |
| Scientia Horticulturae | dergi | doğrulanmadı | eksik |  |
| Precision Agriculture | dergi | doğrulanmadı | eksik |  |
| Computers and Electronics in Agriculture | dergi | doğrulanmadı | eksik |  |
| Biosystems Engineering | dergi | doğrulanmadı | eksik |  |
| Plant Physiology | dergi | doğrulanmadı | eksik |  |
| The Plant Journal | dergi | doğrulanmadı | eksik |  |
| Frontiers in Plant Science | dergi | doğrulanmadı | eksik |  |
| Plant Disease | dergi | doğrulanmadı | eksik |  |
| Crop Protection | dergi | doğrulanmadı | eksik |  |
| Pest Management Science | dergi | doğrulanmadı | eksik |  |
| Journal of Dairy Science | dergi | doğrulanmadı | eksik |  |
| Animal | dergi | doğrulanmadı | eksik |  |
| Animal Feed Science and Technology | dergi | doğrulanmadı | eksik |  |
| Livestock Science | dergi | doğrulanmadı | eksik |  |
| Journal of Animal Science | dergi | doğrulanmadı | eksik |  |
| Poultry Science | dergi | doğrulanmadı | eksik |  |
| British Poultry Science | dergi | doğrulanmadı | eksik |  |
| Small Ruminant Research | dergi | doğrulanmadı | eksik |  |
| Veterinary Research | dergi | doğrulanmadı | eksik |  |
| Preventive Veterinary Medicine | dergi | doğrulanmadı | eksik |  |
| Animal Nutrition | dergi | doğrulanmadı | eksik |  |
| Journal of Animal Physiology and Animal Nutrition | dergi | doğrulanmadı | eksik |  |
| Agricultural Economics | dergi | doğrulanmadı | eksik |  |
| American Journal of Agricultural Economics | dergi | doğrulanmadı | eksik |  |
| European Review of Agricultural Economics | dergi | doğrulanmadı | eksik |  |
| Food Policy | dergi | doğrulanmadı | eksik |  |
| Global Food Security | dergi | doğrulanmadı | eksik |  |
| Food Security | dergi | doğrulanmadı | eksik |  |
| Journal of Rural Studies | dergi | doğrulanmadı | eksik |  |
| Agricultural Finance Review | dergi | doğrulanmadı | eksik |  |
| Resources, Conservation and Recycling | dergi | doğrulanmadı | eksik |  |
| Journal of Cleaner Production | dergi | doğrulanmadı | eksik |  |
| Sustainable Production and Consumption | dergi | doğrulanmadı | eksik |  |

## Ekonomi ve piyasa kaynakları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| agri benchmark | kurum | agribenchmark.org | eksik |  |
| IFCN Dairy Research Network | kurum | ifcndairy.org | eksik |  |
| EU FADN/FSDN | veri_seti | doğrulanmadı | eksik |  |
| USDA Commodity Costs and Returns | veri_seti | doğrulanmadı | eksik |  |
| USDA ARMS | veri_seti | doğrulanmadı | eksik |  |
| USDA Agricultural Baseline | veri_seti | doğrulanmadı | eksik |  |
| FINBIN | veri_seti | finbin.umn.edu | eksik |  |
| Center for Farm Financial Management | kurum | cffm.umn.edu | eksik |  |
| UC Davis Cost Studies | veri_seti | coststudies.ucdavis.edu | eksik |  |
| Purdue Center for Commercial Agriculture | kurum | doğrulanmadı | eksik |  |
| Kansas State AgManager | kurum | agmanager.info | eksik |  |
| FAPRI Missouri | kurum | fapri.missouri.edu | eksik |  |
| OECD-FAO Agricultural Outlook | veri_seti | doğrulanmadı | eksik |  |
| GTAP | veri_seti | gtap.agecon.purdue.edu | eksik |  |
| Farm Credit Canada | kurum | fcc-fac.ca | yalnız yapılandırmada | `source_candidates` |
| World Bank Commodity Markets | veri_seti | doğrulanmadı | eksik |  |
| IMF Primary Commodity Prices | veri_seti | doğrulanmadı | eksik |  |
| USDA PSD | veri_seti | doğrulanmadı | okunuyor |  (besliyor: 0 bilgi, 3773 açık veri) |
| USDA GATS | veri_seti | doğrulanmadı | eksik |  |
| Eurostat COMEXT | veri_seti | doğrulanmadı | eksik |  |
| ITC Trade Map | veri_seti | doğrulanmadı | eksik |  |
| WTO Stats | veri_seti | doğrulanmadı | eksik |  |
| CME Group | kurum | cmegroup.com | eksik |  |
| Euronext | kurum | euronext.com | eksik |  |
| B3 Brasil | kurum | b3.com.br | eksik |  |
| Dalian Commodity Exchange | kurum | doğrulanmadı | eksik |  |
| Zhengzhou Commodity Exchange | kurum | doğrulanmadı | eksik |  |
| NCDEX | kurum | ncdex.com | eksik |  |
| JSE Commodity Derivatives | kurum | doğrulanmadı | eksik |  |
| Global Dairy Trade | veri_seti | globaldairytrade.info | eksik |  |
| EU Milk Market Observatory | veri_seti | doğrulanmadı | eksik |  |
| EU Meat Market Observatory | veri_seti | doğrulanmadı | eksik |  |
| EU Crops Market Observatory | veri_seti | doğrulanmadı | eksik |  |
| EU Sugar Market Observatory | veri_seti | doğrulanmadı | eksik |  |
| EU Fertiliser Market Observatory | veri_seti | doğrulanmadı | eksik |  |
| FEWS NET | kurum | fews.net | eksik |  |
| WFP VAM | veri_seti | doğrulanmadı | eksik |  |
| FAO GIEWS | veri_seti | doğrulanmadı | eksik |  |
| FAO FPMA | veri_seti | doğrulanmadı | eksik |  |
| UNCTADstat | veri_seti | doğrulanmadı | eksik |  |
| World Bank Logistics Performance Index | veri_seti | doğrulanmadı | eksik |  |
| FAO tarımsal depolama yayınları | veri_seti | doğrulanmadı | eksik |  |
| USDA Grain Transportation Report | veri_seti | doğrulanmadı | eksik |  |
| IARW | savunuculuk | doğrulanmadı | eksik |  |
| Global Cold Chain Alliance | savunuculuk | gcca.org | eksik |  |
| International Institute of Refrigeration | kurum | iifiir.org | eksik |  |
| IAOM | savunuculuk | iaom.org | eksik |  |
| GEAPS | savunuculuk | geaps.com | eksik |  |

## İklim, toprak ve su

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IFDC | kurum | ifdc.org | eksik |  |
| Fertilizers Europe | savunuculuk | fertilizerseurope.com | eksik |  |
| The Fertilizer Institute | savunuculuk | tfi.org | eksik |  |
| IFA veri platformları | veri_seti | doğrulanmadı | eksik |  |
| USGS Mineral Commodity Summaries | veri_seti | doğrulanmadı | eksik |  |
| British Geological Survey | kurum | bgs.ac.uk | eksik |  |
| IPNI arşivi | kurum | doğrulanmadı | eksik |  |
| Yara agronomi yayınları | firma | doğrulanmadı | eksik |  |
| ICL Growing Solutions | firma | doğrulanmadı | eksik |  |
| Nutrien agronomi | firma | doğrulanmadı | eksik |  |
| Mosaic agronomi | firma | doğrulanmadı | eksik |  |
| ISRIC | kurum | isric.org | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| SoilGrids | veri_seti | soilgrids.org | eksik |  |
| WoSIS | veri_seti | doğrulanmadı | eksik |  |
| Global Soil Partnership | kurum | doğrulanmadı | eksik |  |
| HWSD | veri_seti | doğrulanmadı | eksik |  |
| ESDAC | kurum | esdac.jrc.ec.europa.eu | eksik |  |
| LUCAS Soil | veri_seti | doğrulanmadı | eksik |  |
| GlobalSoilMap | veri_seti | doğrulanmadı | eksik |  |
| OpenLandMap | veri_seti | openlandmap.org | eksik |  |
| USDA Web Soil Survey | veri_seti | doğrulanmadı | eksik |  |
| National Cooperative Soil Survey | veri_seti | doğrulanmadı | eksik |  |
| ASRIS | veri_seti | doğrulanmadı | eksik |  |
| WMO | kurum | wmo.int | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| ECMWF | kurum | ecmwf.int | eksik |  |
| Copernicus Climate Data Store | kanal | doğrulanmadı | eksik |  |
| ERA5 | veri_seti | doğrulanmadı | eksik |  |
| ERA5-Land | veri_seti | doğrulanmadı | eksik |  |
| AgERA5 | veri_seti | doğrulanmadı | eksik |  |
| NASA POWER | veri_seti | power.larc.nasa.gov | yalnız yapılandırmada | `source_inventory` |
| NASA Earthdata | kanal | doğrulanmadı | eksik |  |
| NASA Giovanni | kanal | doğrulanmadı | eksik |  |
| NOAA NCEI | kurum | ncei.noaa.gov | eksik |  |
| GHCN-Daily | veri_seti | doğrulanmadı | eksik |  |
| CHIRPS | veri_seti | chc.ucsb.edu | yalnız yapılandırmada | `iklim_ham_veri`, `source_inventory` |
| CHIRTS | veri_seti | doğrulanmadı | eksik |  |
| GPM IMERG | veri_seti | doğrulanmadı | eksik |  |
| GPCC | veri_seti | doğrulanmadı | eksik |  |
| Berkeley Earth | veri_seti | doğrulanmadı | eksik |  |
| CRU TS | veri_seti | doğrulanmadı | eksik |  |
| TerraClimate | veri_seti | doğrulanmadı | eksik |  |
| WorldClim | veri_seti | doğrulanmadı | eksik |  |
| CHELSA | veri_seti | doğrulanmadı | eksik |  |
| CMIP6 | veri_seti | doğrulanmadı | eksik |  |
| CORDEX | veri_seti | doğrulanmadı | eksik |  |
| ECA&D | veri_seti | doğrulanmadı | eksik |  |
| E-OBS | veri_seti | doğrulanmadı | eksik |  |
| JMA | kurum | doğrulanmadı | eksik |  |
| Australian Bureau of Meteorology | kurum | doğrulanmadı | eksik |  |
| DWD Climate Data Center | kurum | doğrulanmadı | eksik |  |
| UK Met Office | kurum | doğrulanmadı | eksik |  |
| FAO AQUASTAT | veri_seti | doğrulanmadı | yalnız yapılandırmada | `source_inventory` |
| FAO WaPOR | veri_seti | doğrulanmadı | eksik |  |
| FAO CROPWAT | veri_seti | doğrulanmadı | eksik |  |
| FAO AquaCrop | veri_seti | doğrulanmadı | eksik |  |
| WRI Aqueduct | veri_seti | wri.org/aqueduct | eksik |  |
| Global Water Partnership | kurum | gwp.org | eksik |  |
| ICID | kurum | icid.org | eksik |  |
| UNESCO WWAP | kurum | doğrulanmadı | eksik |  |
| Global Runoff Data Centre | veri_seti | doğrulanmadı | eksik |  |
| HydroSHEDS | veri_seti | hydrosheds.org | eksik |  |
| HydroBASINS | veri_seti | doğrulanmadı | eksik |  |
| GRACE ve GRACE-FO | veri_seti | doğrulanmadı | eksik |  |
| IGRAC | kurum | un-igrac.org | eksik |  |
| Copernicus Data Space Ecosystem | kanal | dataspace.copernicus.eu | eksik |  |
| Sentinel-1 | veri_seti | doğrulanmadı | eksik |  |
| Sentinel-2 | veri_seti | doğrulanmadı | eksik |  |
| Sentinel-3 | veri_seti | doğrulanmadı | eksik |  |
| Landsat | veri_seti | doğrulanmadı | eksik |  |
| USGS EarthExplorer | kanal | doğrulanmadı | eksik |  |
| MODIS | veri_seti | doğrulanmadı | eksik |  |
| VIIRS | veri_seti | doğrulanmadı | eksik |  |
| SMAP | veri_seti | doğrulanmadı | eksik |  |
| ESA WorldCover | veri_seti | doğrulanmadı | eksik |  |
| Dynamic World | veri_seti | doğrulanmadı | eksik |  |
| GEOGLAM | kurum | doğrulanmadı | eksik |  |
| GEOGLAM Crop Monitor | veri_seti | cropmonitor.org | eksik |  |
| JRC MARS | veri_seti | doğrulanmadı | eksik |  |
| Digital Earth Africa | kanal | doğrulanmadı | eksik |  |
| Microsoft Planetary Computer | kanal | doğrulanmadı | eksik |  |
| Source Cooperative | kanal | doğrulanmadı | eksik |  |
| IPCC Emission Factor Database | veri_seti | doğrulanmadı | eksik |  |
| EDGAR | veri_seti | doğrulanmadı | eksik |  |
| Global Carbon Project | veri_seti | doğrulanmadı | eksik |  |
| International Biochar Initiative | kurum | biochar-international.org | eksik |  |

## Hayvancılık ve yem

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| WOAH | kurum | woah.org | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| WAHIS | veri_seti | doğrulanmadı | eksik |  |
| FAO EMPRES-i+ | veri_seti | doğrulanmadı | eksik |  |
| FAO DAD-IS | veri_seti | doğrulanmadı | eksik |  |
| ICAR | kurum | icar.org | eksik |  |
| Interbull | kurum | interbull.org | eksik |  |
| International Dairy Federation | kurum | fil-idf.org | yalnız yapılandırmada | `source_candidates` |
| ADSA | kurum | adsa.org | eksik |  |
| ASAS | kurum | asas.org | eksik |  |
| EAAP | kurum | eaap.org | eksik |  |
| International Egg Commission | savunuculuk | doğrulanmadı | eksik |  |
| International Poultry Council | savunuculuk | doğrulanmadı | eksik |  |
| International Meat Secretariat | savunuculuk | doğrulanmadı | eksik |  |
| NAHMS | veri_seti | doğrulanmadı | eksik |  |
| NAHLN | kurum | doğrulanmadı | eksik |  |
| EFSA Animal Health and Welfare | kurum | doğrulanmadı | eksik |  |
| Dairy Cattle Reproduction Council | kurum | dcrcouncil.org | eksik |  |
| National Mastitis Council | kurum | nmconline.org | eksik |  |
| Feedtables (INRAE-CIRAD-AFZ) | veri_seti | feedtables.com | eksik |  |
| NASEM hayvan besleme | kurum | nationalacademies.org | eksik |  |
| FEDNA | veri_seti | fundacionfedna.org | eksik |  |
| CVB Feed Tables | veri_seti | doğrulanmadı | eksik |  |
| NorFor | veri_seti | norfor.info | eksik |  |
| CNCPS | veri_seti | doğrulanmadı | eksik |  |
| IFIF | savunuculuk | ifif.org | yalnız yapılandırmada | `source_candidates` |
| FEFAC | savunuculuk | fefac.eu | yalnız yapılandırmada | `source_candidates` |
| AFIA | savunuculuk | afia.org | eksik |  |
| USDA FoodData Central | veri_seti | doğrulanmadı | eksik |  |
| MycoKey | veri_seti | doğrulanmadı | eksik |  |
| FAO FishStat | veri_seti | doğrulanmadı | eksik |  |
| FAO Fisheries and Aquaculture | kurum | doğrulanmadı | eksik |  |
| EUMOFA | veri_seti | eumofa.eu | eksik |  |
| Global Seafood Alliance | savunuculuk | globalseafood.org | eksik |  |
| Aquaculture Stewardship Council | kurum | asc-aqua.org | eksik |  |
| World Aquaculture Society | kurum | was.org | eksik |  |
| NOAA Fisheries | kurum | doğrulanmadı | eksik |  |
| Apimondia | kurum | apimondia.org | eksik |  |
| COLOSS | kurum | coloss.org | eksik |  |
| Bee Informed Partnership | kurum | beeinformed.org | eksik |  |
| IPIFF | savunuculuk | ipiff.org | eksik |  |
| International Society for Mushroom Science | kurum | doğrulanmadı | eksik |  |

## Tarım teknolojileri

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IEEE RAS | kurum | ieee-ras.org | eksik |  |
| IEEE Xplore | platform | doğrulanmadı | eksik |  |
| ASABE | kurum | asabe.org | eksik |  |
| EurAgEng | kurum | eurageng.eu | eksik |  |
| CEMA | savunuculuk | cema-agri.org | eksik |  |
| AEF | kurum | aef-online.org | eksik |  |
| ISO tarım makineleri standartları | veri_seti | doğrulanmadı | eksik |  |
| OGC | kurum | ogc.org | eksik |  |
| AgGateway | kurum | aggateway.org | yalnız yapılandırmada | `source_candidates` |
| AgStack | kurum | agstack.org | eksik |  |
| farmOS | kurum | farmos.org | eksik |  |
| OpenTEAM | kurum | openteam.community | eksik |  |
| OpenAg Data Alliance | kurum | doğrulanmadı | eksik |  |
| ROS | kurum | ros.org | eksik |  |
| ROS Agriculture | kurum | doğrulanmadı | eksik |  |
| AgOpenGPS | kurum | doğrulanmadı | eksik |  |
| FIRA | kurum | doğrulanmadı | eksik |  |
| World Agri-Tech Innovation Summit | kurum | doğrulanmadı | eksik |  |
| Agritechnica | kurum | doğrulanmadı | eksik |  |
| SIMA | kurum | doğrulanmadı | eksik |  |
| Institute of Food Technologists | kurum | ift.org | eksik |  |

## Patent ve Ar-Ge

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| WIPO PATENTSCOPE | veri_seti | patentscope.wipo.int | yalnız yapılandırmada | `agtech` |
| Espacenet | veri_seti | worldwide.espacenet.com | yalnız yapılandırmada | `agtech` |
| EPO Open Patent Services | kanal | doğrulanmadı | eksik |  |
| USPTO Open Data Portal | kanal | doğrulanmadı | eksik |  |
| Google Patents | veri_seti | patents.google.com | yalnız yapılandırmada | `agtech` |
| The Lens | veri_seti | lens.org | eksik |  |
| CORDIS | veri_seti | cordis.europa.eu | yalnız yapılandırmada | `source_inventory` |
| Horizon Europe proje sonuçları | veri_seti | doğrulanmadı | eksik |  |
| EIP-AGRI | kurum | doğrulanmadı | eksik |  |
| EU CAP Network | kurum | eu-cap-network.ec.europa.eu | yalnız yapılandırmada | `source_candidates` |
| USDA NIFA proje arşivleri | veri_seti | doğrulanmadı | eksik |  |
| NSF Award Search | veri_seti | doğrulanmadı | eksik |  |
| UKRI Gateway to Research | veri_seti | gtr.ukri.org | eksik |  |
| CGIAR proje veri tabanları | veri_seti | doğrulanmadı | eksik |  |
| Eureka Network | kurum | eurekanetwork.org | eksik |  |
| Enterprise Europe Network | kurum | een.ec.europa.eu | eksik |  |

## Üretici kuruluşları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| International Seed Federation | savunuculuk | worldseed.org | eksik |  |
| IRAC | savunuculuk | irac-online.org | eksik |  |
| FRAC | savunuculuk | frac.info | eksik |  |
| HRAC | savunuculuk | hracglobal.com | eksik |  |
| Global Food Safety Initiative | savunuculuk | mygfsi.com | eksik |  |
| FoodDrinkEurope | savunuculuk | fooddrinkeurope.eu | eksik |  |
| European Biogas Association | savunuculuk | europeanbiogas.eu | eksik |  |
| World Farmers' Organisation | savunuculuk | wfo-oma.org | eksik |  |
| Copa-Cogeca | savunuculuk | copa-cogeca.eu | eksik |  |
| American Farm Bureau Federation | savunuculuk | fb.org | eksik |  |
| National Farmers Union UK | savunuculuk | nfuonline.com | yalnız yapılandırmada | `source_candidates` |
| National Farmers' Federation Australia | savunuculuk | nff.org.au | eksik |  |
| Canadian Federation of Agriculture | savunuculuk | cfa-fca.ca | eksik |  |
| Irish Farmers' Association | savunuculuk | ifa.ie | eksik |  |
| Deutscher Bauernverband | savunuculuk | bauernverband.de | eksik |  |
| FNSEA | savunuculuk | fnsea.fr | eksik |  |
| ASAJA | savunuculuk | asaja.com | eksik |  |
| Coldiretti | savunuculuk | coldiretti.it | yalnız yapılandırmada | `source_candidates` |
| Federated Farmers New Zealand | savunuculuk | fedfarm.org.nz | eksik |  |
| National Corn Growers Association | savunuculuk | ncga.com | eksik |  |
| American Soybean Association | savunuculuk | soygrowers.com | eksik |  |
| US Wheat Associates | savunuculuk | uswheat.org | eksik |  |
| US Grains Council | savunuculuk | doğrulanmadı | eksik |  |
| National Cattlemen's Beef Association | savunuculuk | ncba.org | eksik |  |
| AHDB | mevcut_kayit | ahdb.org.uk | kayıtlı, okunamıyor | AHDB (besliyor: 32 bilgi, 0 açık veri) |
| DLG | mevcut_kayit | dlg.org | okunuyor | DLG (besliyor: 10 bilgi, 0 açık veri) |
| Agbiz South Africa | mevcut_kayit | agbiz.co.za | kayıtlı, okunamıyor | Agbiz South Africa |
| DairyNZ | mevcut_kayit | dairynz.co.nz | kayıtlı, okunamıyor | DairyNZ |
| Dairy Australia | mevcut_kayit | dairyaustralia.com.au | kayıtlı, okunamıyor | Dairy Australia |
| Meat & Livestock Australia | mevcut_kayit | mla.com.au | kayıtlı, okunamıyor | Meat & Livestock Australia |
| IFA | mevcut_kayit | fertilizer.org | okunuyor | IFA |

## Haber ve sektörel yayınlar

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| Feed Strategy | haber | feedstrategy.com | yalnız yapılandırmada | `source_candidates` |
| FeedNavigator | haber | feednavigator.com | yalnız yapılandırmada | `source_candidates` |
| Feed & Additive Magazine | haber | feedandadditive.com | eksik |  |
| Food Tank | haber | foodtank.com | eksik |  |
| Civil Eats | haber | civileats.com | eksik |  |
| FoodNavigator | haber | foodnavigator.com | eksik |  |
| Food Dive | haber | fooddive.com | eksik |  |
| The Dairy Site | haber | thedairysite.com | eksik |  |
| The Poultry Site | haber | thepoultrysite.com | yalnız yapılandırmada | `source_candidates` |
| The Pig Site | haber | thepigsite.com | yalnız yapılandırmada | `source_candidates` |
| The Cattle Site | haber | thecattlesite.com | yalnız yapılandırmada | `source_candidates` |
| Pig Progress | haber | pigprogress.net | yalnız yapılandırmada | `source_candidates` |
| Poultry World | haber | poultryworld.net | yalnız yapılandırmada | `source_candidates` |
| Dairy Reporter | haber | dairyreporter.com | yalnız yapılandırmada | `source_candidates` |
| Dairy News | haber | dairynews.today | eksik |  |
| Grain Central | haber | graincentral.com | yalnız yapılandırmada | `source_candidates` |
| World Grain | haber | world-grain.com | eksik |  |
| Milling and Grain | haber | millingandgrain.com | eksik |  |
| Potato News Today | haber | potatonewstoday.com | eksik |  |
| PotatoPro | haber | potatopro.com | eksik |  |
| Fruit Growers News | haber | fruitgrowersnews.com | eksik |  |
| Growing Produce | haber | growingproduce.com | eksik |  |
| Vegetable Growers News | haber | vegetablegrowersnews.com | eksik |  |
| Agri-TechE | haber | agri-tech-e.co.uk | yalnız yapılandırmada | `source_candidates` |
| Successful Farming | mevcut_kayit | agriculture.com | kayıtlı, okunamıyor | Successful Farming |
| AgWeb | mevcut_kayit | agweb.com | kayıtlı, okunamıyor | AgWeb (besliyor: 3 bilgi, 0 açık veri) |
| Farm Progress | mevcut_kayit | farmprogress.com | okunuyor | Farm Progress (besliyor: 154 bilgi, 0 açık veri) |
| Agri-Pulse | mevcut_kayit | agri-pulse.com | okunuyor | Agri-Pulse (besliyor: 34 bilgi, 0 açık veri) |
| Feedstuffs | mevcut_kayit | feedstuffs.com | okunuyor | Feedstuffs (besliyor: 77 bilgi, 0 açık veri) |
| WATT Poultry | mevcut_kayit | wattagnet.com | okunuyor | WATT Poultry (besliyor: 10 bilgi, 0 açık veri) |
| AgFunderNews | mevcut_kayit | agfundernews.com | kayıtlı, okunamıyor | AgFunderNews (besliyor: 47 bilgi, 0 açık veri) |
| The Packer | mevcut_kayit | thepacker.com | okunuyor | The Packer (besliyor: 4 bilgi, 0 açık veri) |
| Western Producer | mevcut_kayit | producer.com | kayıtlı, okunamıyor | Western Producer |
| RealAgriculture | mevcut_kayit | realagriculture.com | kayıtlı, okunamıyor | RealAgriculture (besliyor: 81 bilgi, 0 açık veri) |
| Globo Rural | mevcut_kayit | globorural.globo.com | kayıtlı, okunamıyor | Globo Rural (besliyor: 120 bilgi, 0 açık veri) |
| Canal Rural | mevcut_kayit | canalrural.com.br | okunuyor | Canal Rural (besliyor: 165 bilgi, 0 açık veri) |
| Notícias Agrícolas | mevcut_kayit | noticiasagricolas.com.br | kayıtlı, okunamıyor | Notícias Agrícolas |
| Infocampo | mevcut_kayit | infocampo.com.ar | okunuyor | Infocampo (besliyor: 174 bilgi, 0 açık veri) |
| Agrofy News | mevcut_kayit | news.agrofy.com.ar | okunuyor | Agrofy News (besliyor: 89 bilgi, 0 açık veri) |
| Farmers Weekly | mevcut_kayit | fwi.co.uk | kayıtlı, okunamıyor | Farmers Weekly |
| Agriland | mevcut_kayit | agriland.ie | okunuyor | Agriland (besliyor: 158 bilgi, 0 açık veri) |
| Dairy Global | mevcut_kayit | foodagribusiness.world | kayıtlı, okunamıyor | Dairy Global (besliyor: 5 bilgi, 0 açık veri) |
| All About Feed | mevcut_kayit | foodagribusiness.world | kayıtlı, okunamıyor | All About Feed (besliyor: 5 bilgi, 0 açık veri) |
| Future Farming | mevcut_kayit | futurefarming.com | okunuyor | Future Farming (besliyor: 36 bilgi, 0 açık veri) |
| Profi | mevcut_kayit | profi.co.uk | okunuyor | Profi (besliyor: 21 bilgi, 0 açık veri) |
| Agrarheute | mevcut_kayit | agrarheute.com | okunuyor | Agrarheute (besliyor: 112 bilgi, 0 açık veri) |
| Réussir | mevcut_kayit | reussir.fr | okunuyor | Réussir (besliyor: 144 bilgi, 0 açık veri) |
| Terre-net | mevcut_kayit | terre-net.fr | okunuyor | Terre-net (besliyor: 74 bilgi, 0 açık veri) |
| Nieuwe Oogst | mevcut_kayit | nieuweoogst.nl | okunuyor | Nieuwe Oogst (besliyor: 102 bilgi, 0 açık veri) |
| Agrodigital | mevcut_kayit | agrodigital.com | okunuyor | Agrodigital (besliyor: 10 bilgi, 0 açık veri) |
| Agronotizie | mevcut_kayit | agronotizie.imagelinenetwork.com | kayıtlı, okunamıyor | Agronotizie |
| The Hindu BusinessLine | mevcut_kayit | thehindubusinessline.com | okunuyor | The Hindu BusinessLine (besliyor: 623 bilgi, 0 açık veri) |
| Farmers Weekly South Africa | mevcut_kayit | farmersweekly.co.za | okunuyor | Farmers Weekly South Africa (besliyor: 53 bilgi, 0 açık veri) |
| Farmonline | mevcut_kayit | farmonline.com.au | okunuyor | Farmonline (besliyor: 50 bilgi, 0 açık veri) |
| Farmers Weekly NZ | mevcut_kayit | farmersweekly.co.nz | okunuyor | Farmers Weekly NZ (besliyor: 57 bilgi, 0 açık veri) |
| AgriBusiness Global | mevcut_kayit | agribusinessglobal.com | okunuyor | AgriBusiness Global (besliyor: 21 bilgi, 0 açık veri) |
| EIT Food | mevcut_kayit | eitfood.eu | okunuyor | EIT Food (besliyor: 7 bilgi, 0 açık veri) |
| The Robot Report | mevcut_kayit | therobotreport.com | okunuyor | The Robot Report |
| Vertical Farm Daily | mevcut_kayit | verticalfarmdaily.com | okunuyor | Vertical Farm Daily (besliyor: 69 bilgi, 0 açık veri) |
| Greenhouse Grower | mevcut_kayit | greenhousegrower.com | okunuyor | Greenhouse Grower |
| Urban Ag News | mevcut_kayit | urbanagnews.com | okunuyor | Urban Ag News |
| FreshPlaza | mevcut_kayit | freshplaza.com | okunuyor | FreshPlaza (besliyor: 164 bilgi, 0 açık veri) |
| Fruitnet | mevcut_kayit | fruitnet.com | kayıtlı, okunamıyor | Fruitnet (besliyor: 10 bilgi, 0 açık veri) |
| HortiDaily | mevcut_kayit | hortidaily.com | okunuyor | HortiDaily (besliyor: 176 bilgi, 0 açık veri) |
| Hortgro | mevcut_kayit | hortgro.co.za | okunuyor | Hortgro (besliyor: 11 bilgi, 0 açık veri) |
| Feedipedia | mevcut_kayit | feedipedia.org | okunuyor | Feedipedia (besliyor: 1 bilgi, 0 açık veri) |
| WPSA | mevcut_kayit | wpsa.com | okunuyor | WPSA (besliyor: 5 bilgi, 0 açık veri) |
| Dairy Herd | mevcut_kayit | dairyherd.com | okunuyor | Dairy Herd (besliyor: 6 bilgi, 0 açık veri) |
| Beef Magazine | mevcut_kayit | beefmagazine.com | okunuyor | Beef Magazine (besliyor: 77 bilgi, 0 açık veri) |
| Drovers | mevcut_kayit | drovers.com | okunuyor | Drovers (besliyor: 12 bilgi, 0 açık veri) |
| Brownfield Ag News | mevcut_kayit | brownfieldagnews.com | okunuyor | Brownfield Ag News |
| High Plains Journal | mevcut_kayit | hpj.com | okunuyor | High Plains Journal (besliyor: 53 bilgi, 0 açık veri) |
| Morning Ag Clips | mevcut_kayit | morningagclips.com | kayıtlı, okunamıyor | Morning Ag Clips (besliyor: 150 bilgi, 0 açık veri) |
| Boerderij | mevcut_kayit | boerderij.nl | okunuyor | Boerderij (besliyor: 118 bilgi, 0 açık veri) |
| agrarzeitung | mevcut_kayit | agrarzeitung.de | okunuyor | agrarzeitung (besliyor: 125 bilgi, 0 açık veri) |
| La France Agricole | mevcut_kayit | lafranceagricole.fr | okunuyor | La France Agricole (besliyor: 47 bilgi, 0 açık veri) |
| Web-agri | mevcut_kayit | web-agri.fr | okunuyor | Web-agri (besliyor: 53 bilgi, 0 açık veri) |
| Agri Mutuel | mevcut_kayit | agri-mutuel.com | okunuyor | Agri Mutuel (besliyor: 60 bilgi, 0 açık veri) |
| Agroinformación | mevcut_kayit | agroinformacion.com | okunuyor | Agroinformación (besliyor: 50 bilgi, 0 açık veri) |
| Agronews Castilla y León | mevcut_kayit | agronewscastillayleon.com | kayıtlı, okunamıyor | Agronews Castilla y León (besliyor: 10 bilgi, 0 açık veri) |
| Agropopular | mevcut_kayit | agropopular.com | okunuyor | Agropopular (besliyor: 46 bilgi, 0 açık veri) |
| Interempresas Agricultura | mevcut_kayit | interempresas.net | okunuyor | Interempresas Agricultura (besliyor: 6 bilgi, 0 açık veri) |
| Valencia Fruits | mevcut_kayit | valenciafruits.com | kayıtlı, okunamıyor | Valencia Fruits (besliyor: 37 bilgi, 0 açık veri) |
| Terra e Vita | mevcut_kayit | terraevita.edagricole.it | okunuyor | Terra e Vita (besliyor: 60 bilgi, 0 açık veri) |
| Ruminantia | mevcut_kayit | ruminantia.it | okunuyor | Ruminantia (besliyor: 46 bilgi, 0 açık veri) |
| Vida Rural | mevcut_kayit | vidarural.pt | okunuyor | Vida Rural (besliyor: 38 bilgi, 0 açık veri) |
| Agronews GR | mevcut_kayit | agronews.gr | okunuyor | Agronews GR (besliyor: 139 bilgi, 0 açık veri) |
| Top Agrar Polska | mevcut_kayit | topagrar.pl | okunuyor | Top Agrar Polska (besliyor: 121 bilgi, 0 açık veri) |
| Agropolska | mevcut_kayit | agropolska.pl | okunuyor | Agropolska (besliyor: 56 bilgi, 0 açık veri) |
| Agrolink | mevcut_kayit | agrolink.com.br | okunuyor | Agrolink (besliyor: 275 bilgi, 0 açık veri) |
| BeefPoint | mevcut_kayit | beefpoint.com.br | okunuyor | BeefPoint (besliyor: 23 bilgi, 0 açık veri) |
| Bichos de Campo | mevcut_kayit | bichosdecampo.com | okunuyor | Bichos de Campo (besliyor: 89 bilgi, 0 açık veri) |
| Clarín Rural | mevcut_kayit | clarin.com | okunuyor | Clarín Rural (besliyor: 2 bilgi, 0 açık veri) |
| Agroinvestor | mevcut_kayit | agroinvestor.ru | okunuyor | Agroinvestor (besliyor: 8 bilgi, 0 açık veri) |
