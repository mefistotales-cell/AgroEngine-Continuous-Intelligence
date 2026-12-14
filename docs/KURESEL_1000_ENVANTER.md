# Küresel 1.000 kaynak envanteri (Aşama 1)

Bu belge `scripts/kuresel_1000_envanter.py` ile üretilir; elle düzenlenmez. Türkiye kaynakları (Türkiye 250, 754 ziraat odası) bu hedefin dışındadır.

Sunucu bilgisi: arşivdeki son sunucu turu (`server_source_status`) ve bilgi hazinesi beslemesi.

## Toplam

| Hedef | Listede | Okunuyor | Kayıtlı, okunamıyor | Yalnız yapılandırmada | Eksik | Hazineyi besliyor |
|---|---|---|---|---|---|---|
| 1000 | 1113 | 641 | 136 | 49 | 287 | 127 |

- **Okunuyor:** kayıtta, etkin ve sunucunun son turunda `ok`; ya da kayıtta olmasa da açık veri kanalı (`open_data_records`) bu adla kayıt üretiyor.
- **Kayıtlı, okunamıyor:** kayıtta ama kapalı ya da son turda `ok` değil.
- **Yalnız yapılandırmada:** kayıtta yok; maliyet, iklim, hayvancılık vb. bir yapılandırmada geçiyor.
- **Hazineyi besliyor:** bilgi hazinesinde (`knowledge_entries`) bu alan adından kayıt ya da `open_data_records` içinde bu kaynak adıyla kayıt var.
- Hedef listesinde olmayan mevcut uluslararası kayıt kaynakları da sayılır; kategorileri kayıttaki `kind` alanından türetilmiştir (tür: `mevcut_kayit`).

## Kategoriler

| Kategori | Hedef | Listede | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik | Besliyor |
|---|---|---|---|---|---|---|---|
| Uluslararası kurumlar | 40 | 60 | 8 | 19 | 7 | 26 | 2 |
| Ulusal tarım kurumları | 100 | 55 | 24 | 12 | 5 | 14 | 11 |
| Üniversiteler | 150 | 234 | 232 | 0 | 0 | 2 | 3 |
| Araştırma enstitüleri | 100 | 177 | 130 | 10 | 5 | 32 | 30 |
| Bilimsel dergiler ve yayın platformları | 150 | 172 | 150 | 3 | 8 | 11 | 3 |
| Ekonomi ve piyasa kaynakları | 60 | 57 | 6 | 6 | 1 | 44 | 6 |
| İklim, toprak ve su | 60 | 97 | 6 | 20 | 7 | 64 | 5 |
| Hayvancılık ve yem | 60 | 55 | 10 | 1 | 3 | 41 | 5 |
| Tarım teknolojileri | 80 | 49 | 6 | 9 | 1 | 33 | 4 |
| Patent ve Ar-Ge | 40 | 24 | 0 | 9 | 5 | 10 | 0 |
| Üretici kuruluşları | 60 | 42 | 9 | 23 | 2 | 8 | 0 |
| Haber ve sektörel yayınlar | 100 | 91 | 60 | 24 | 5 | 2 | 58 |

## Kaynak türüne göre (kurum, veri seti ve kanal ayrı sayılır)

| Tür | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik |
|---|---|---|---|---|
| dergi | 150 | 0 | 0 | 0 |
| firma | 0 | 0 | 0 | 4 |
| haber | 10 | 17 | 5 | 3 |
| kanal | 1 | 1 | 2 | 7 |
| kurum | 358 | 54 | 23 | 114 |
| mevcut_kayit | 104 | 33 | 0 | 0 |
| platform | 0 | 4 | 8 | 18 |
| savunuculuk | 17 | 19 | 3 | 13 |
| veri_seti | 1 | 8 | 8 | 128 |

## Yapılandırma dosyaları

| Dosya | Kaynak/öğe | Farklı alan adı |
|---|---|---|
| `config/global_sources.json` | 915 | 346 |
| `config/source_inventory.json` | 75 | 54 |
| `config/source_candidates.json` | 264 | 263 |
| `config/kaynak_adaylari.json` | 83 | 57 |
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
| WFP | kurum | wfp.org | kayıtlı, okunamıyor | WFP |
| WTO | kurum | wto.org | yalnız yapılandırmada | `source_candidates` |
| UNCTAD | kurum | unctad.org | kayıtlı, okunamıyor | UNCTAD |
| OECD | kurum | oecd.org | yalnız yapılandırmada | `source_candidates` |
| IMF | kurum | imf.org | eksik |  |
| UNDP | kurum | undp.org | eksik |  |
| UNEP | kurum | unep.org | kayıtlı, okunamıyor | UNEP |
| UNIDO | kurum | unido.org | eksik |  |
| International Trade Centre | kurum | intracen.org | kayıtlı, okunamıyor | International Trade Centre |
| UN Comtrade | veri_seti | comtradeplus.un.org | yalnız yapılandırmada | `source_candidates` |
| ILOSTAT | veri_seti | ilostat.ilo.org | eksik |  |
| UN Statistics | veri_seti | unstats.un.org | eksik |  |
| Global Environment Facility | kurum | thegef.org | kayıtlı, okunamıyor | Global Environment Facility |
| Green Climate Fund | kurum | greenclimate.fund | kayıtlı, okunamıyor | Green Climate Fund |
| African Development Bank | kurum | afdb.org | yalnız yapılandırmada | `source_candidates` |
| Asian Development Bank | kurum | adb.org | kayıtlı, okunamıyor | Asian Development Bank |
| Inter-American Development Bank | kurum | iadb.org | eksik |  |
| European Investment Bank | kurum | eib.org | eksik |  |
| EBRD | kurum | ebrd.com | eksik |  |
| International Grains Council | kurum | igc.int | yalnız yapılandırmada | `source_candidates` |
| International Sugar Organization | kurum | isosugar.org | eksik |  |
| International Coffee Organization | kurum | ico.org | okunuyor | International Coffee Organization |
| International Cotton Advisory Committee | kurum | icac.org | okunuyor | International Cotton Advisory Committee |
| International Olive Council | kurum | internationaloliveoil.org | okunuyor | International Olive Council |
| International Organisation of Vine and Wine | kurum | oiv.int | eksik |  |
| IICA | kurum | iica.int | yalnız yapılandırmada | `source_candidates` |
| AU-IBAR | kurum | au-ibar.org | eksik |  |
| RCMRD | kurum | rcmrd.org | eksik |  |
| CILSS | kurum | cilss.int | okunuyor | CILSS, AGRHYMET |
| AGRHYMET | kurum | agrhymet.cilss.int | kayıtlı, okunamıyor | AGRHYMET |
| ICPAC | kurum | icpac.net | eksik |  |
| UPOV | kurum | upov.int | eksik |  |
| Community Plant Variety Office | kurum | cpvo.europa.eu | kayıtlı, okunamıyor | Community Plant Variety Office |
| OECD Seed Schemes | veri_seti | oecd.org/en/topics/seeds.html | eksik |  |
| EPPO Global Database | veri_seti | gd.eppo.int | eksik |  |
| IPPC | kurum | ippc.int | okunuyor | IPPC |
| FAO Desert Locust Information Service | veri_seti | doğrulanmadı | eksik |  |
| EFSA Plant Health | kurum | efsa.europa.eu/en/topics/topic/plant-health | eksik |  |
| Codex Alimentarius | kurum | doğrulanmadı | eksik |  |
| EFSA | kurum | efsa.europa.eu | kayıtlı, okunamıyor | EFSA |
| FAO INFOODS | veri_seti | fao.org/infoods | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| RASFF | veri_seti | webgate.ec.europa.eu/rasff-window | eksik |  |
| FAO Food Loss and Waste Database | veri_seti | fao.org/platform-food-loss-waste | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| IEA | kurum | iea.org | eksik |  |
| IRENA | kurum | irena.org | eksik |  |
| Global Methane Initiative | kurum | globalmethane.org | eksik |  |
| European Environment Agency | kurum | eea.europa.eu | okunuyor | European Environment Agency |
| IEA Bioenergy | kurum | ieabioenergy.com | okunuyor | IEA Bioenergy |
| International Maritime Organization | kurum | imo.org | eksik |  |
| Food and Agriculture Organization of the United Nations | kurum | doğrulanmadı | okunuyor | Food and Agriculture Organization of the United Nations |
| CIHEAM | kurum | ciheam.org | kayıtlı, okunamıyor | CIHEAM |
| UNCCD | kurum | unccd.int | kayıtlı, okunamıyor | UNCCD |
| APAARI | kurum | apaari.org | kayıtlı, okunamıyor | APAARI |
| Union for the Mediterranean | kurum | ufmsecretariat.org | kayıtlı, okunamıyor | Union for the Mediterranean |
| GAFSP | kurum | gafspfund.org | kayıtlı, okunamıyor | GAFSP |
| ReliefWeb | platform | reliefweb.int | kayıtlı, okunamıyor | ReliefWeb |
| ECOWAS | kurum | ecowas.int | kayıtlı, okunamıyor | ECOWAS |
| ASEAN | kurum | asean.org | kayıtlı, okunamıyor | ASEAN |
| Commonwealth Secretariat | kurum | thecommonwealth.org | kayıtlı, okunamıyor | Commonwealth Secretariat |

## Ulusal tarım kurumları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| USDA National Agricultural Library | kurum | nal.usda.gov | eksik |  |
| USDA Ag Data Commons | veri_seti | agdatacommons.nal.usda.gov | eksik |  |
| USDA NIFA | kurum | nifa.usda.gov | yalnız yapılandırmada | `source_candidates` |
| SARE | kurum | sare.org | kayıtlı, okunamıyor | SARE |
| Cooperative Extension | platform | extension.org | eksik |  |
| Agricultural Marketing Resource Center | kurum | agmrc.org | eksik |  |
| USDA Risk Management Agency | kurum | rma.usda.gov | kayıtlı, okunamıyor | USDA Risk Management Agency |
| USDA NRCS | kurum | nrcs.usda.gov | eksik |  |
| GRDC | kurum | grdc.com.au | yalnız yapılandırmada | `source_candidates` |
| AgriFutures Australia | kurum | agrifutures.com.au | yalnız yapılandırmada | `source_candidates` |
| Cotton Research and Development Corporation | kurum | crdc.com.au | eksik |  |
| Hort Innovation | kurum | horticulture.com.au | eksik |  |
| Agriculture Victoria | kurum | agriculture.vic.gov.au | kayıtlı, okunamıyor | Agriculture Victoria |
| Queensland Department of Primary Industries | kurum | dpi.qld.gov.au | kayıtlı, okunamıyor | Queensland Department of Primary Industries |
| NSW Department of Primary Industries and Regional Development | kurum | dpi.nsw.gov.au | okunuyor | NSW Department of Primary Industries and Regional Development |
| New Zealand Ministry for Primary Industries | kurum | mpi.govt.nz | yalnız yapılandırmada | `source_candidates` |
| Stats NZ | veri_seti | stats.govt.nz | eksik |  |
| SENASA Argentina | kurum | argentina.gob.ar/senasa | yalnız yapılandırmada | `source_candidates` |
| SENASA Peru | kurum | doğrulanmadı | eksik |  |
| SAG Chile | kurum | sag.gob.cl | kayıtlı, okunamıyor | SAG Chile |
| USDA APHIS | kurum | aphis.usda.gov | eksik |  |
| FDA Food | kurum | fda.gov/food | eksik |  |
| USDA FSIS | kurum | fsis.usda.gov | eksik |  |
| US EIA | kurum | eia.gov | eksik |  |
| NREL | kurum | nrel.gov | eksik |  |
| Ministry of Agriculture, Natural Resources and Environment | kurum | doğrulanmadı | okunuyor | Ministry of Agriculture, Natural Resources and Environment |
| Agricultural Research Service | kurum | doğrulanmadı | okunuyor | Agricultural Research Service |
| United States Department of Agriculture | kurum | doğrulanmadı | okunuyor | United States Department of Agriculture |
| Agriculture and Agri-Food Canada (CA) | kurum | doğrulanmadı | okunuyor | Agriculture and Agri-Food Canada (CA) |
| Fisheries and Oceans Canada | kurum | doğrulanmadı | okunuyor | Fisheries and Oceans Canada |
| Ministry of Agriculture and Rural Affairs | kurum | doğrulanmadı | okunuyor | Ministry of Agriculture and Rural Affairs |
| Swedish Veterinary Agency | kurum | doğrulanmadı | okunuyor | Swedish Veterinary Agency |
| Japan Fisheries Research and Education Agency | kurum | doğrulanmadı | okunuyor | Japan Fisheries Research and Education Agency |
| USDA AMS | mevcut_kayit | ams.usda.gov | okunuyor | USDA AMS (besliyor: 10 bilgi, 0 açık veri) |
| USDA ERS | mevcut_kayit | ers.usda.gov | okunuyor | USDA ERS |
| USDA NASS | mevcut_kayit | nass.usda.gov | okunuyor | USDA NASS (besliyor: 3 bilgi, 0 açık veri) |
| USDA FAS | mevcut_kayit | fas.usda.gov | kayıtlı, okunamıyor | USDA FAS |
| Statistics Canada | mevcut_kayit | statcan.gc.ca | okunuyor | Statistics Canada |
| Agriculture and Agri-Food Canada | mevcut_kayit | agriculture.canada.ca | okunuyor | Agriculture and Agri-Food Canada |
| CONAB | mevcut_kayit | gov.br | kayıtlı, okunamıyor | CONAB |
| IBGE | mevcut_kayit | ibge.gov.br | kayıtlı, okunamıyor | IBGE |
| ODEPA Chile | mevcut_kayit | odepa.gob.cl | kayıtlı, okunamıyor | ODEPA Chile (besliyor: 10 bilgi, 0 açık veri) |
| Eurostat | mevcut_kayit | ec.europa.eu | okunuyor | Eurostat (besliyor: 56 bilgi, 0 açık veri) |
| Çin Tarım Bakanlığı | mevcut_kayit | english.moa.gov.cn | kayıtlı, okunamıyor | Çin Tarım Bakanlığı |
| Çin İstatistik Bürosu | mevcut_kayit | stats.gov.cn | kayıtlı, okunamıyor | Çin İstatistik Bürosu |
| MAFF Japan | mevcut_kayit | maff.go.jp | okunuyor | MAFF Japan (besliyor: 30 bilgi, 0 açık veri) |
| FAOSTAT | mevcut_kayit | fao.org | okunuyor | FAOSTAT (besliyor: 982 bilgi, 0 açık veri) |
| AMIS | mevcut_kayit | amis-outlook.org | kayıtlı, okunamıyor | AMIS |
| World Bank | mevcut_kayit | worldbank.org | okunuyor | World Bank (besliyor: 21 bilgi, 0 açık veri) |
| IPCC | mevcut_kayit | ipcc.ch | okunuyor | IPCC (besliyor: 4 bilgi, 0 açık veri) |
| Copernicus | mevcut_kayit | eu-space.europa.eu | okunuyor | Copernicus |
| USDA ARS | mevcut_kayit | ars.usda.gov | okunuyor | USDA ARS |
| DEFRA Farming Blog | mevcut_kayit | defrafarming.blog.gov.uk | okunuyor | DEFRA Farming Blog (besliyor: 11 bilgi, 0 açık veri) |
| GOV.UK DEFRA | mevcut_kayit | gov.uk | okunuyor | GOV.UK DEFRA (besliyor: 11 bilgi, 0 açık veri) |
| Rural News NZ | mevcut_kayit | ruralnewsgroup.co.nz | okunuyor | Rural News NZ (besliyor: 65 bilgi, 0 açık veri) |

## Üniversiteler

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| Cornell University | kurum | cornell.edu | okunuyor | Cornell University |
| University of California, Davis | kurum | ucdavis.edu | okunuyor | University of California, Davis |
| Purdue University | kurum | purdue.edu | okunuyor | Purdue University |
| Texas A&M University | kurum | tamu.edu | okunuyor | Texas A&M University |
| Kansas State University | kurum | k-state.edu | okunuyor | Kansas State University |
| Michigan State University | kurum | msu.edu | okunuyor | Michigan State University |
| Ohio State University | kurum | osu.edu | okunuyor | Ohio State University |
| University of Minnesota | kurum | umn.edu | okunuyor | University of Minnesota, Center for Farm Financial Management (besliyor: 2 bilgi, 0 açık veri) |
| North Dakota State University | kurum | ndsu.edu | okunuyor | North Dakota State University |
| South Dakota State University | kurum | sdstate.edu | okunuyor | South Dakota State University |
| Oklahoma State University | kurum | okstate.edu | okunuyor | Oklahoma State University |
| Colorado State University | kurum | colostate.edu | okunuyor | Colorado State University |
| Pennsylvania State University | kurum | psu.edu | okunuyor | Pennsylvania State University |
| University of Georgia | kurum | uga.edu | okunuyor | University of Georgia |
| University of Arkansas | kurum | uark.edu | okunuyor | University of Arkansas |
| Mississippi State University | kurum | msstate.edu | okunuyor | Mississippi State University |
| Auburn University | kurum | auburn.edu | okunuyor | Auburn University |
| Clemson University | kurum | clemson.edu | okunuyor | Clemson University |
| Louisiana State University | kurum | lsu.edu | okunuyor | Louisiana State University |
| Washington State University | kurum | wsu.edu | okunuyor | Washington State University |
| Oregon State University | kurum | oregonstate.edu | okunuyor | Oregon State University |
| University of Idaho | kurum | uidaho.edu | okunuyor | University of Idaho |
| Utah State University | kurum | usu.edu | okunuyor | Utah State University |
| University of Missouri | kurum | missouri.edu | okunuyor | University of Missouri |
| University of Kentucky | kurum | uky.edu | okunuyor | University of Kentucky |
| University of Hohenheim | kurum | uni-hohenheim.de | okunuyor | University of Hohenheim |
| University of Bonn | kurum | uni-bonn.de | okunuyor | University of Bonn |
| University of Göttingen | kurum | uni-goettingen.de | okunuyor | University of Göttingen |
| Technical University of Munich | kurum | tum.de | okunuyor | Technical University of Munich |
| Swedish University of Agricultural Sciences | kurum | slu.se | okunuyor | Swedish University of Agricultural Sciences (besliyor: 2 bilgi, 0 açık veri) |
| University of Copenhagen | kurum | ku.dk | okunuyor | University of Copenhagen |
| Aarhus University | kurum | au.dk | okunuyor | Aarhus University |
| University of Helsinki | kurum | helsinki.fi | okunuyor | University of Helsinki |
| University of Reading | kurum | reading.ac.uk | okunuyor | University of Reading |
| Harper Adams University | kurum | harper-adams.ac.uk | okunuyor | Harper Adams University |
| University of Nottingham | kurum | nottingham.ac.uk | okunuyor | University of Nottingham |
| University of Edinburgh | kurum | ed.ac.uk | okunuyor | University of Edinburgh |
| University of Bologna | kurum | unibo.it | okunuyor | University of Bologna |
| University of Padua | kurum | unipd.it | okunuyor | University of Padua (besliyor: 2 bilgi, 0 açık veri) |
| University of Milan | kurum | unimi.it | okunuyor | University of Milan |
| University of Turin | kurum | unito.it | okunuyor | University of Turin |
| University of Córdoba | kurum | uco.es | okunuyor | University of Córdoba |
| Universitat Politècnica de València | kurum | upv.es | okunuyor | Universitat Politècnica de València |
| University of Lleida | kurum | udl.cat | okunuyor | University of Lleida |
| AgroParisTech | kurum | agroparistech.fr | okunuyor | AgroParisTech |
| Czech University of Life Sciences Prague | kurum | czu.cz | okunuyor | Czech University of Life Sciences Prague |
| Warsaw University of Life Sciences | kurum | sggw.edu.pl | okunuyor | Warsaw University of Life Sciences |
| Hungarian University of Agriculture and Life Sciences | kurum | uni-mate.hu | okunuyor | Hungarian University of Agriculture and Life Sciences |
| BOKU University Vienna | kurum | boku.ac.at | okunuyor | BOKU University Vienna |
| ETH Zürich | kurum | ethz.ch | okunuyor | ETH Zürich |
| China Agricultural University | kurum | cau.edu.cn | okunuyor | China Agricultural University |
| Nanjing Agricultural University | kurum | njau.edu.cn | okunuyor | Nanjing Agricultural University |
| Zhejiang University | kurum | zju.edu.cn | okunuyor | Zhejiang University |
| Huazhong Agricultural University | kurum | hzau.edu.cn | okunuyor | Huazhong Agricultural University |
| University of Tokyo | kurum | u-tokyo.ac.jp | okunuyor | University of Tokyo |
| Kyoto University | kurum | kyoto-u.ac.jp | okunuyor | Kyoto University |
| Hokkaido University | kurum | hokudai.ac.jp | okunuyor | Hokkaido University |
| Seoul National University | kurum | snu.ac.kr | okunuyor | Seoul National University |
| Punjab Agricultural University | kurum | pau.edu | okunuyor | Punjab Agricultural University |
| Tamil Nadu Agricultural University | kurum | tnau.ac.in | okunuyor | Tamil Nadu Agricultural University |
| University of Agriculture Faisalabad | kurum | uaf.edu.pk | okunuyor | University of Agriculture Faisalabad |
| Kasetsart University | kurum | ku.ac.th | okunuyor | Kasetsart University |
| Universiti Putra Malaysia | kurum | upm.edu.my | okunuyor | Universiti Putra Malaysia |
| University of Queensland | kurum | uq.edu.au | okunuyor | University of Queensland |
| University of Adelaide | kurum | adelaide.edu.au | okunuyor | University of Adelaide |
| University of Melbourne | kurum | unimelb.edu.au | okunuyor | University of Melbourne |
| University of Western Australia | kurum | uwa.edu.au | okunuyor | University of Western Australia |
| University of Sydney | kurum | sydney.edu.au | okunuyor | University of Sydney |
| Lincoln University | kurum | lincoln.ac.nz | okunuyor | Lincoln University |
| Massey University | kurum | massey.ac.nz | okunuyor | Massey University |
| Sultan Qaboos University | kurum | squ.edu.om | okunuyor | Sultan Qaboos University |
| King Abdullah University of Science and Technology | kurum | kaust.edu.sa | okunuyor | King Abdullah University of Science and Technology |
| King Saud University | kurum | ksu.edu.sa | okunuyor | King Saud University |
| United Arab Emirates University | kurum | uaeu.ac.ae | okunuyor | United Arab Emirates University |
| University of Pretoria | kurum | up.ac.za | okunuyor | University of Pretoria |
| Stellenbosch University | kurum | sun.ac.za | okunuyor | Stellenbosch University |
| University of Nairobi | kurum | uonbi.ac.ke | okunuyor | University of Nairobi |
| University of São Paulo ESALQ | kurum | esalq.usp.br | eksik |  |
| Federal University of Viçosa | kurum | ufv.br | okunuyor | Federal University of Viçosa |
| University of Campinas | kurum | unicamp.br | okunuyor | University of Campinas |
| Federal University of Lavras | kurum | ufla.br | okunuyor | Federal University of Lavras |
| Universidad de Buenos Aires | kurum | uba.ar | okunuyor | Universidad de Buenos Aires |
| Universidad Nacional de Córdoba | kurum | unc.edu.ar | okunuyor | Universidad Nacional de Córdoba |
| Universidad de Chile | kurum | uchile.cl | okunuyor | Universidad de Chile |
| Universidad Nacional Agraria La Molina | kurum | lamolina.edu.pe | okunuyor | Universidad Nacional Agraria La Molina |
| Universidad Nacional de Colombia | kurum | unal.edu.co | okunuyor | Universidad Nacional de Colombia |
| Universidad Autónoma Chapingo | kurum | chapingo.mx | okunuyor | Universidad Autónoma Chapingo |
| UC IPM | kurum | ipm.ucanr.edu | eksik |  |
| Universitat Autònoma de Barcelona | kurum | doğrulanmadı | okunuyor | Universitat Autònoma de Barcelona |
| Universitat de Barcelona | kurum | doğrulanmadı | okunuyor | Universitat de Barcelona |
| Universidad Complutense de Madrid | kurum | doğrulanmadı | okunuyor | Universidad Complutense de Madrid |
| University of Naples Federico II | kurum | doğrulanmadı | okunuyor | University of Naples Federico II |
| University of Palermo | kurum | doğrulanmadı | okunuyor | University of Palermo |
| Sapienza University of Rome | kurum | doğrulanmadı | okunuyor | Sapienza University of Rome |
| Université de Montpellier | kurum | doğrulanmadı | okunuyor | Université de Montpellier |
| Université Paris-Saclay | kurum | doğrulanmadı | okunuyor | Université Paris-Saclay |
| Sorbonne Université | kurum | doğrulanmadı | okunuyor | Sorbonne Université |
| Agricultural University of Athens | kurum | doğrulanmadı | okunuyor | Agricultural University of Athens |
| Aristotle University of Thessaloniki | kurum | doğrulanmadı | okunuyor | Aristotle University of Thessaloniki |
| University of Thessaly | kurum | doğrulanmadı | okunuyor | University of Thessaly |
| University of Lisbon | kurum | doğrulanmadı | okunuyor | University of Lisbon |
| Universidade do Porto | kurum | doğrulanmadı | okunuyor | Universidade do Porto |
| University of Coimbra | kurum | doğrulanmadı | okunuyor | University of Coimbra |
| Hebrew University of Jerusalem | kurum | doğrulanmadı | okunuyor | Hebrew University of Jerusalem |
| Tel Aviv University | kurum | doğrulanmadı | okunuyor | Tel Aviv University |
| Ben-Gurion University of the Negev | kurum | doğrulanmadı | okunuyor | Ben-Gurion University of the Negev |
| Cairo University | kurum | doğrulanmadı | okunuyor | Cairo University |
| Al-Azhar University | kurum | doğrulanmadı | okunuyor | Al-Azhar University |
| Alexandria University | kurum | doğrulanmadı | okunuyor | Alexandria University |
| Sidi Mohamed Ben Abdellah University | kurum | doğrulanmadı | okunuyor | Sidi Mohamed Ben Abdellah University |
| Université Mohammed VI Polytechnique | kurum | doğrulanmadı | okunuyor | Université Mohammed VI Polytechnique |
| Mohammed V University | kurum | doğrulanmadı | okunuyor | Mohammed V University |
| University of Carthage | kurum | doğrulanmadı | okunuyor | University of Carthage |
| Tunis El Manar University | kurum | doğrulanmadı | okunuyor | Tunis El Manar University |
| University of Sfax | kurum | doğrulanmadı | okunuyor | University of Sfax |
| University Ferhat Abbas of Setif | kurum | doğrulanmadı | okunuyor | University Ferhat Abbas of Setif |
| University Frères Mentouri Constantine 1 | kurum | doğrulanmadı | okunuyor | University Frères Mentouri Constantine 1 |
| University of Blida | kurum | doğrulanmadı | okunuyor | University of Blida |
| Lebanese University | kurum | doğrulanmadı | okunuyor | Lebanese University |
| American University of Beirut | kurum | doğrulanmadı | okunuyor | American University of Beirut |
| Beirut Arab University | kurum | doğrulanmadı | okunuyor | Beirut Arab University |
| Cyprus University of Technology | kurum | doğrulanmadı | okunuyor | Cyprus University of Technology |
| University of Nicosia | kurum | doğrulanmadı | okunuyor | University of Nicosia |
| University of Zagreb | kurum | doğrulanmadı | okunuyor | University of Zagreb |
| University of Osijek | kurum | doğrulanmadı | okunuyor | University of Osijek |
| University of Split | kurum | doğrulanmadı | okunuyor | University of Split |
| University of Florida | kurum | doğrulanmadı | okunuyor | University of Florida |
| Harvard University | kurum | doğrulanmadı | okunuyor | Harvard University |
| North Carolina State University | kurum | doğrulanmadı | okunuyor | North Carolina State University |
| Universidade de São Paulo | kurum | doğrulanmadı | okunuyor | Universidade de São Paulo |
| Universidade Estadual Paulista (Unesp) | kurum | doğrulanmadı | okunuyor | Universidade Estadual Paulista (Unesp) |
| Universidade Federal do Paraná | kurum | doğrulanmadı | okunuyor | Universidade Federal do Paraná |
| Universidad Nacional de La Plata | kurum | doğrulanmadı | okunuyor | Universidad Nacional de La Plata |
| National University of Mar del Plata | kurum | doğrulanmadı | okunuyor | National University of Mar del Plata |
| Universidad Nacional del Litoral | kurum | doğrulanmadı | okunuyor | Universidad Nacional del Litoral |
| University of Guelph | kurum | doğrulanmadı | okunuyor | University of Guelph |
| University of British Columbia | kurum | doğrulanmadı | okunuyor | University of British Columbia |
| University of Alberta | kurum | doğrulanmadı | okunuyor | University of Alberta |
| UNSW Sydney | kurum | doğrulanmadı | okunuyor | UNSW Sydney |
| Australian National University | kurum | doğrulanmadı | okunuyor | Australian National University |
| University of Tasmania | kurum | doğrulanmadı | okunuyor | University of Tasmania |
| University of Auckland | kurum | doğrulanmadı | okunuyor | University of Auckland |
| University of Otago | kurum | doğrulanmadı | okunuyor | University of Otago |
| University of Canterbury | kurum | doğrulanmadı | okunuyor | University of Canterbury |
| Wageningen University & Research | kurum | doğrulanmadı | okunuyor | Wageningen University & Research |
| Utrecht University | kurum | doğrulanmadı | okunuyor | Utrecht University |
| University of Groningen | kurum | doğrulanmadı | okunuyor | University of Groningen |
| Ludwig-Maximilians-Universität München | kurum | doğrulanmadı | okunuyor | Ludwig-Maximilians-Universität München |
| Freie Universität Berlin | kurum | doğrulanmadı | okunuyor | Freie Universität Berlin |
| Justus-Liebig-Universität Gießen | kurum | doğrulanmadı | okunuyor | Justus-Liebig-Universität Gießen |
| National University of Life and Environmental Sciences of Ukraine | kurum | doğrulanmadı | okunuyor | National University of Life and Environmental Sciences of Ukraine |
| Vinnytsia National Agrarian University | kurum | doğrulanmadı | okunuyor | Vinnytsia National Agrarian University |
| Poltava State Agrarian University | kurum | doğrulanmadı | okunuyor | Poltava State Agrarian University |
| Lomonosov Moscow State University | kurum | doğrulanmadı | okunuyor | Lomonosov Moscow State University |
| Russian State Agrarian University - Moscow Timiryazev Agricultural Academy | kurum | doğrulanmadı | okunuyor | Russian State Agrarian University - Moscow Timiryazev Agricultural Academy |
| Peoples' Friendship University of Russia | kurum | doğrulanmadı | okunuyor | Peoples' Friendship University of Russia |
| Banaras Hindu University | kurum | doğrulanmadı | okunuyor | Banaras Hindu University |
| University of Chinese Academy of Sciences | kurum | doğrulanmadı | okunuyor | University of Chinese Academy of Sciences |
| Northwest A&F University | kurum | doğrulanmadı | okunuyor | Northwest A&F University |
| South China Agricultural University | kurum | doğrulanmadı | okunuyor | South China Agricultural University |
| Chiang Mai University | kurum | doğrulanmadı | okunuyor | Chiang Mai University |
| Chulalongkorn University | kurum | doğrulanmadı | okunuyor | Chulalongkorn University |
| Mahidol University | kurum | doğrulanmadı | okunuyor | Mahidol University |
| Can Tho University | kurum | doğrulanmadı | okunuyor | Can Tho University |
| Vietnam National University Ho Chi Minh City | kurum | doğrulanmadı | okunuyor | Vietnam National University Ho Chi Minh City |
| Vietnam National University of Agriculture | kurum | doğrulanmadı | okunuyor | Vietnam National University of Agriculture |
| IPB University | kurum | doğrulanmadı | okunuyor | IPB University |
| University of Mataram | kurum | doğrulanmadı | okunuyor | University of Mataram |
| University of Brawijaya | kurum | doğrulanmadı | okunuyor | University of Brawijaya |
| Al-Farabi Kazakh National University | kurum | doğrulanmadı | okunuyor | Al-Farabi Kazakh National University |
| Kazakh National Agrarian Research University | kurum | doğrulanmadı | okunuyor | Kazakh National Agrarian Research University |
| S.Seifullin Kazakh Agro Technical University | kurum | doğrulanmadı | okunuyor | S.Seifullin Kazakh Agro Technical University |
| Ferghana State University | kurum | doğrulanmadı | okunuyor | Ferghana State University |
| Tashkent State Agrarian University | kurum | doğrulanmadı | okunuyor | Tashkent State Agrarian University |
| National University of Uzbekistan | kurum | doğrulanmadı | okunuyor | National University of Uzbekistan |
| Islamic Azad University | kurum | doğrulanmadı | okunuyor | Islamic Azad University |
| University of Tehran | kurum | doğrulanmadı | okunuyor | University of Tehran |
| Tarbiat Modares University | kurum | doğrulanmadı | okunuyor | Tarbiat Modares University |
| University of Jordan | kurum | doğrulanmadı | okunuyor | University of Jordan |
| Jordan University of Science and Technology | kurum | doğrulanmadı | okunuyor | Jordan University of Science and Technology |
| Applied Science Private University | kurum | doğrulanmadı | okunuyor | Applied Science Private University |
| Islamia University of Bahawalpur | kurum | doğrulanmadı | okunuyor | Islamia University of Bahawalpur |
| Government College University, Faisalabad | kurum | doğrulanmadı | okunuyor | Government College University, Faisalabad |
| University of the Punjab | kurum | doğrulanmadı | okunuyor | University of the Punjab |
| Universidad Nacional Autónoma de México | kurum | doğrulanmadı | okunuyor | Universidad Nacional Autónoma de México |
| Instituto Politécnico Nacional | kurum | doğrulanmadı | okunuyor | Instituto Politécnico Nacional |
| Colegio de Postgraduados | kurum | doğrulanmadı | okunuyor | Colegio de Postgraduados |
| Universidad de Concepción | kurum | doğrulanmadı | okunuyor | Universidad de Concepción |
| Pontificia Universidad Católica de Chile | kurum | doğrulanmadı | okunuyor | Pontificia Universidad Católica de Chile |
| Universidad Austral de Chile | kurum | doğrulanmadı | okunuyor | Universidad Austral de Chile |
| University of KwaZulu-Natal | kurum | doğrulanmadı | okunuyor | University of KwaZulu-Natal |
| University of the Free State | kurum | doğrulanmadı | okunuyor | University of the Free State |
| North-West University | kurum | doğrulanmadı | okunuyor | North-West University |
| Ghent University | kurum | doğrulanmadı | okunuyor | Ghent University |
| KU Leuven | kurum | doğrulanmadı | okunuyor | KU Leuven |
| University of Liège | kurum | doğrulanmadı | okunuyor | University of Liège |
| Poznań University of Life Sciences | kurum | doğrulanmadı | okunuyor | Poznań University of Life Sciences |
| University of Silesia in Katowice | kurum | doğrulanmadı | okunuyor | University of Silesia in Katowice |
| University of Agriculture in Krakow | kurum | doğrulanmadı | okunuyor | University of Agriculture in Krakow |
| Univesity of Life Science "King Mihai I" from Timisoara | kurum | doğrulanmadı | okunuyor | Univesity of Life Science "King Mihai I" from Timisoara |
| University of Agricultural Sciences and Veterinary Medicine of Cluj-Napoca | kurum | doğrulanmadı | okunuyor | University of Agricultural Sciences and Veterinary Medicine of Cluj-Napoca |
| University of Agronomic Sciences and Veterinary Medicine of Bucharest | kurum | doğrulanmadı | okunuyor | University of Agronomic Sciences and Veterinary Medicine of Bucharest |
| University of Debrecen | kurum | doğrulanmadı | okunuyor | University of Debrecen |
| Eötvös Loránd University | kurum | doğrulanmadı | okunuyor | Eötvös Loránd University |
| University of Veterinary Medicine | kurum | doğrulanmadı | okunuyor | University of Veterinary Medicine |
| University of Vienna | kurum | doğrulanmadı | okunuyor | University of Vienna |
| University of Veterinary Medicine Vienna | kurum | doğrulanmadı | okunuyor | University of Veterinary Medicine Vienna |
| Universität Innsbruck | kurum | doğrulanmadı | okunuyor | Universität Innsbruck |
| University of Oxford | kurum | doğrulanmadı | okunuyor | University of Oxford |
| University of Cambridge | kurum | doğrulanmadı | okunuyor | University of Cambridge |
| University of Exeter | kurum | doğrulanmadı | okunuyor | University of Exeter |
| Technical University of Denmark | kurum | doğrulanmadı | okunuyor | Technical University of Denmark |
| University of Southern Denmark | kurum | doğrulanmadı | okunuyor | University of Southern Denmark |
| Aalborg University | kurum | doğrulanmadı | okunuyor | Aalborg University |
| Lund University | kurum | doğrulanmadı | okunuyor | Lund University |
| Uppsala University | kurum | doğrulanmadı | okunuyor | Uppsala University |
| University of Gothenburg | kurum | doğrulanmadı | okunuyor | University of Gothenburg |
| University College Dublin | kurum | doğrulanmadı | okunuyor | University College Dublin |
| University College Cork | kurum | doğrulanmadı | okunuyor | University College Cork |
| Ollscoil na Gaillimhe – University of Galway | kurum | doğrulanmadı | okunuyor | Ollscoil na Gaillimhe – University of Galway |
| Jomo Kenyatta University of Agriculture and Technology | kurum | doğrulanmadı | okunuyor | Jomo Kenyatta University of Agriculture and Technology |
| Egerton University | kurum | doğrulanmadı | okunuyor | Egerton University |
| Kenyatta University | kurum | doğrulanmadı | okunuyor | Kenyatta University |
| Addis Ababa University | kurum | doğrulanmadı | okunuyor | Addis Ababa University |
| Bahir Dar University | kurum | doğrulanmadı | okunuyor | Bahir Dar University |
| University of Ibadan | kurum | doğrulanmadı | okunuyor | University of Ibadan |
| University of Nigeria | kurum | doğrulanmadı | okunuyor | University of Nigeria |
| Ahmadu Bello University | kurum | doğrulanmadı | okunuyor | Ahmadu Bello University |
| Kyushu University | kurum | doğrulanmadı | okunuyor | Kyushu University |
| Tohoku University | kurum | doğrulanmadı | okunuyor | Tohoku University |
| Kagoshima University | kurum | doğrulanmadı | okunuyor | Kagoshima University |
| Kyungpook National University | kurum | doğrulanmadı | okunuyor | Kyungpook National University |
| Gyeongsang National University | kurum | doğrulanmadı | okunuyor | Gyeongsang National University |
| Chungnam National University | kurum | doğrulanmadı | okunuyor | Chungnam National University |

## Araştırma enstitüleri

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IRRI | kurum | irri.org | okunuyor | IRRI |
| ICRISAT | kurum | icrisat.org | okunuyor | ICRISAT |
| IITA | kurum | iita.org | okunuyor | IITA, IITA haberleri |
| AfricaRice | kurum | africarice.org | okunuyor | AfricaRice |
| Alliance of Bioversity International and CIAT | kurum | alliancebioversityciat.org | yalnız yapılandırmada | `source_candidates` |
| World Vegetable Center | kurum | worldveg.org | kayıtlı, okunamıyor | World Vegetable Center |
| CABI | kurum | cabi.org | okunuyor | CABI |
| CABI Digital Library | platform | cabidigitallibrary.org | eksik |  |
| icipe | kurum | icipe.org | okunuyor | icipe |
| CIRAD | kurum | cirad.fr | okunuyor | CIRAD |
| CATIE | kurum | catie.ac.cr | okunuyor | CATIE |
| SEARCA | kurum | searca.org | yalnız yapılandırmada | `source_candidates` |
| ICIMOD | kurum | icimod.org | okunuyor | ICIMOD |
| IIASA | kurum | iiasa.ac.at | okunuyor | IIASA |
| Joint Research Centre | kurum | joint-research-centre.ec.europa.eu | eksik |  |
| Agroscope | kurum | agroscope.admin.ch | okunuyor | Agroscope |
| FiBL | kurum | fibl.org | okunuyor | FiBL |
| Julius Kühn Institute | kurum | julius-kuehn.de | yalnız yapılandırmada | `source_candidates` |
| Thünen Institute | kurum | thuenen.de | okunuyor | Thünen Institute |
| SEGES Innovation | kurum | segesinnovation.dk | yalnız yapılandırmada | `source_candidates` |
| SRUC | kurum | sruc.ac.uk | okunuyor | SRUC |
| James Hutton Institute | kurum | hutton.ac.uk | okunuyor | James Hutton Institute |
| AgriFood Lithuania | kurum | agrifood.lt | eksik |  |
| CREA | kurum | crea.gov.it | okunuyor | CREA |
| INIA-CSIC | kurum | inia.es | eksik |  |
| IRTA | kurum | irta.cat | okunuyor | IRTA |
| ACTA | kurum | acta.asso.fr | eksik |  |
| ARVALIS | kurum | arvalis.fr | yalnız yapılandırmada | `source_candidates` |
| Terres Inovia | kurum | terresinovia.fr | okunuyor | Terres Inovia |
| Chinese Academy of Agricultural Sciences | kurum | caas.cn | okunuyor | Chinese Academy of Agricultural Sciences |
| Chinese Academy of Sciences | kurum | cas.cn | okunuyor | Chinese Academy of Sciences |
| NARO | kurum | naro.go.jp | okunuyor | NARO |
| Rural Development Administration Korea | kurum | rda.go.kr | okunuyor | Rural Development Administration Korea |
| Indian Agricultural Research Institute | kurum | iari.res.in | okunuyor | Indian Agricultural Research Institute |
| National Dairy Research Institute | kurum | ndri.res.in | okunuyor | National Dairy Research Institute |
| Bangladesh Agricultural Research Institute | kurum | bari.gov.bd | okunuyor | Bangladesh Agricultural Research Institute |
| Bangladesh Rice Research Institute | kurum | brri.gov.bd | okunuyor | Bangladesh Rice Research Institute |
| Pakistan Agricultural Research Council | kurum | parc.gov.pk | okunuyor | Pakistan Agricultural Research Council |
| MARDI | kurum | mardi.gov.my | okunuyor | MARDI |
| Philippine Rice Research Institute | kurum | philrice.gov.ph | okunuyor | Philippine Rice Research Institute |
| Vietnam Academy of Agricultural Sciences | kurum | vaas.vn | kayıtlı, okunamıyor | Vietnam Academy of Agricultural Sciences |
| BRIN | kurum | brin.go.id | okunuyor | BRIN |
| KALRO | kurum | kalro.org | okunuyor | KALRO |
| Agricultural Research Council South Africa | kurum | arc.agric.za | okunuyor | Agricultural Research Council South Africa |
| Ethiopian Institute of Agricultural Research | kurum | eiar.gov.et | okunuyor | Ethiopian Institute of Agricultural Research |
| Ghana CSIR | kurum | csir.org.gh | eksik |  |
| Senegal ISRA | kurum | isra.sn | kayıtlı, okunamıyor | Senegal ISRA |
| INRA Maroc | kurum | inra.org.ma | okunuyor | INRA Maroc |
| Egypt Agricultural Research Center | kurum | arc.sci.eg | okunuyor | Egypt Agricultural Research Center |
| Tunisia IRESA | kurum | iresa.agrinet.tn | eksik |  |
| National Agricultural Research Center Jordan | kurum | narc.gov.jo | okunuyor | National Agricultural Research Center Jordan |
| AREEO Iran | kurum | areo.ir | okunuyor | AREEO Iran |
| INIFAP | kurum | gob.mx/inifap | okunuyor | INIFAP |
| AGROSAVIA | kurum | agrosavia.co | okunuyor | AGROSAVIA |
| INIAP Ecuador | kurum | iniap.gob.ec | eksik |  |
| INIA Peru | kurum | gob.pe/inia | eksik |  |
| IPTA Paraguay | kurum | doğrulanmadı | eksik |  |
| INIA Venezuela | kurum | doğrulanmadı | eksik |  |
| Genesys PGR | veri_seti | genesys-pgr.org | eksik |  |
| GRIN-Global | veri_seti | grin-global.org | eksik |  |
| USDA National Plant Germplasm System | veri_seti | npgsweb.ars-grin.gov | eksik |  |
| Crop Trust | kurum | croptrust.org | okunuyor | Crop Trust |
| EURISCO | veri_seti | doğrulanmadı | eksik |  |
| FAO WIEWS | veri_seti | fao.org/wiews | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| Ensembl Plants | veri_seti | doğrulanmadı | eksik |  |
| Gramene | veri_seti | gramene.org | eksik |  |
| MaizeGDB | veri_seti | maizegdb.org | eksik |  |
| GrainGenes | veri_seti | doğrulanmadı | eksik |  |
| SoyBase | veri_seti | soybase.org | eksik |  |
| Rice SNP-Seek | veri_seti | snp-seek.irri.org | eksik |  |
| TAIR | veri_seti | arabidopsis.org | eksik |  |
| Sol Genomics Network | veri_seti | solgenomics.net | eksik |  |
| CABI PlantwisePlus Knowledge Bank | veri_seti | plantwiseplusknowledgebank.org | eksik |  |
| GBIF | veri_seti | gbif.org | eksik |  |
| iNaturalist | veri_seti | inaturalist.org | eksik |  |
| PlantVillage | platform | plantvillage.psu.edu | eksik |  |
| PlantDoc | veri_seti | doğrulanmadı | eksik |  |
| EuroFIR | veri_seti | eurofir.org | eksik |  |
| Open Food Facts | veri_seti | openfoodfacts.org | eksik |  |
| Global Research Alliance on Agricultural Greenhouse Gases | kurum | globalresearchalliance.org | eksik |  |
| Consejo Superior de Investigaciones Científicas | kurum | doğrulanmadı | okunuyor | Consejo Superior de Investigaciones Científicas |
| National Research Council | kurum | doğrulanmadı | okunuyor | National Research Council |
| Centre National de la Recherche Scientifique | kurum | doğrulanmadı | okunuyor | Centre National de la Recherche Scientifique |
| Institut National de Recherche pour l'Agriculture, l'Alimentation et l'Environnement | kurum | doğrulanmadı | okunuyor | Institut National de Recherche pour l'Agriculture, l'Alimentation et l'Environnement |
| Hellenic Agricultural Organization - DIMITRA | kurum | doğrulanmadı | okunuyor | Hellenic Agricultural Organization - DIMITRA |
| Laboratório Associado TERRA | kurum | doğrulanmadı | okunuyor | Laboratório Associado TERRA |
| Agricultural Research Organization | kurum | doğrulanmadı | okunuyor | Agricultural Research Organization |
| Migal - Galilee Technology Center | kurum | doğrulanmadı | okunuyor | Migal - Galilee Technology Center |
| National Research Centre | kurum | doğrulanmadı | okunuyor | National Research Centre |
| Centre National pour la Recherche Scientifique et Technique (CNRST) | kurum | doğrulanmadı | okunuyor | Centre National pour la Recherche Scientifique et Technique (CNRST) |
| Center of Biotechnogy of Borj Cédria | kurum | doğrulanmadı | okunuyor | Center of Biotechnogy of Borj Cédria |
| Centre of Biotechnology of Sfax | kurum | doğrulanmadı | okunuyor | Centre of Biotechnology of Sfax |
| CRSTRA | kurum | doğrulanmadı | okunuyor | CRSTRA |
| International Center for Agricultural Research in the Dry Areas | kurum | doğrulanmadı | okunuyor | International Center for Agricultural Research in the Dry Areas |
| Lebanese Agricultural Research Institute | kurum | doğrulanmadı | okunuyor | Lebanese Agricultural Research Institute |
| Agricultural Research Institute | kurum | doğrulanmadı | okunuyor | Agricultural Research Institute |
| Institute of Agriculture and Tourism | kurum | doğrulanmadı | okunuyor | Institute of Agriculture and Tourism |
| Embrapa (BR) | kurum | doğrulanmadı | okunuyor | Embrapa (BR) |
| Consejo Nacional de Investigaciones Científicas y Técnicas | kurum | doğrulanmadı | okunuyor | Consejo Nacional de Investigaciones Científicas y Técnicas |
| National Agricultural Technology Institute | kurum | doğrulanmadı | okunuyor | National Agricultural Technology Institute |
| Commonwealth Scientific and Industrial Research Organisation | kurum | doğrulanmadı | okunuyor | Commonwealth Scientific and Industrial Research Organisation |
| AgResearch | kurum | doğrulanmadı | okunuyor | AgResearch |
| Plant & Food Research | kurum | doğrulanmadı | okunuyor | Plant & Food Research |
| Leibniz Centre for Agricultural Landscape Research | kurum | doğrulanmadı | okunuyor | Leibniz Centre for Agricultural Landscape Research |
| National Academy of Sciences of Ukraine | kurum | doğrulanmadı | okunuyor | National Academy of Sciences of Ukraine |
| National Academy of Agrarian Sciences of Ukraine | kurum | doğrulanmadı | okunuyor | National Academy of Agrarian Sciences of Ukraine |
| Russian Academy of Sciences | kurum | doğrulanmadı | okunuyor | Russian Academy of Sciences |
| Siberian Branch of the Russian Academy of Sciences | kurum | doğrulanmadı | okunuyor | Siberian Branch of the Russian Academy of Sciences |
| Indian Council of Agricultural Research | kurum | doğrulanmadı | okunuyor | Indian Council of Agricultural Research |
| Sam Higginbottom Institute of Agriculture | kurum | doğrulanmadı | okunuyor | Sam Higginbottom Institute of Agriculture |
| Chinese Academy of Fishery Sciences | kurum | doğrulanmadı | okunuyor | Chinese Academy of Fishery Sciences |
| National Science and Technology Development Agency | kurum | doğrulanmadı | okunuyor | National Science and Technology Development Agency |
| National Center for Genetic Engineering and Biotechnology | kurum | doğrulanmadı | okunuyor | National Center for Genetic Engineering and Biotechnology |
| Vietnam Academy of Science and Technology | kurum | doğrulanmadı | okunuyor | Vietnam Academy of Science and Technology |
| National Center for Biotechnology | kurum | doğrulanmadı | okunuyor | National Center for Biotechnology |
| Kazakh Scientific Research Veterinary Institute | kurum | doğrulanmadı | okunuyor | Kazakh Scientific Research Veterinary Institute |
| Academy of Sciences Republic of Uzbekistan | kurum | doğrulanmadı | okunuyor | Academy of Sciences Republic of Uzbekistan |
| Yunusov Institute of the Chemistry of Plant Substances | kurum | doğrulanmadı | okunuyor | Yunusov Institute of the Chemistry of Plant Substances |
| Research Institute of Food Science and Technology | kurum | doğrulanmadı | okunuyor | Research Institute of Food Science and Technology |
| Ayub Agriculture Research Institute | kurum | doğrulanmadı | okunuyor | Ayub Agriculture Research Institute |
| Centro Internacional de Mejoramiento de Maíz Y Trigo | kurum | doğrulanmadı | okunuyor | Centro Internacional de Mejoramiento de Maíz Y Trigo |
| Instituto de Investigaciones Agropecuarias | kurum | doğrulanmadı | okunuyor | Instituto de Investigaciones Agropecuarias |
| Instituut voor Landbouw en Visserijonderzoek | kurum | doğrulanmadı | okunuyor | Instituut voor Landbouw en Visserijonderzoek |
| Polish Academy of Sciences | kurum | doğrulanmadı | okunuyor | Polish Academy of Sciences |
| Instytut Ogrodnictwa – Państwowy Instytut Badawczy | kurum | doğrulanmadı | okunuyor | Instytut Ogrodnictwa – Państwowy Instytut Badawczy |
| National Institute of Research and Development for Biological Sciences | kurum | doğrulanmadı | okunuyor | National Institute of Research and Development for Biological Sciences |
| HUN-REN Centre for Agricultural Research | kurum | doğrulanmadı | okunuyor | HUN-REN Centre for Agricultural Research |
| Austrian Academy of Sciences | kurum | doğrulanmadı | okunuyor | Austrian Academy of Sciences |
| Rothamsted Research (GB) | kurum | doğrulanmadı | okunuyor | Rothamsted Research (GB) |
| Teagasc - The Irish Agriculture and Food Development Authority | kurum | doğrulanmadı | okunuyor | Teagasc - The Irish Agriculture and Food Development Authority |
| Moorepark Food Research Centre | kurum | doğrulanmadı | okunuyor | Moorepark Food Research Centre |
| International Livestock Research Institute | kurum | doğrulanmadı | okunuyor | International Livestock Research Institute |
| Oromia Agricultural Research Institute | kurum | doğrulanmadı | okunuyor | Oromia Agricultural Research Institute |
| National Institute of Crop Science | kurum | doğrulanmadı | okunuyor | National Institute of Crop Science |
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
| Volcani Institute | mevcut_kayit | agri.gov.il | okunuyor | Volcani Institute (besliyor: 13 bilgi, 0 açık veri) |
| JIRCAS | mevcut_kayit | jircas.go.jp | okunuyor | JIRCAS |
| NDDB | mevcut_kayit | nddb.coop | okunuyor | NDDB |
| MPOB | mevcut_kayit | mpob.gov.my | okunuyor | MPOB (besliyor: 11 bilgi, 0 açık veri) |
| Beef Central | mevcut_kayit | beefcentral.com | okunuyor | Beef Central (besliyor: 51 bilgi, 0 açık veri) |

## Bilimsel dergiler ve yayın platformları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| PubMed | platform | pubmed.ncbi.nlm.nih.gov | eksik |  |
| Europe PMC | platform | europepmc.org | yalnız yapılandırmada | `source_candidates` |
| DOAJ | platform | doaj.org | kayıtlı, okunamıyor | DOAJ (besliyor: 2 bilgi, 0 açık veri) |
| CORE | platform | core.ac.uk | yalnız yapılandırmada | `source_candidates` |
| BASE | platform | base-search.net | eksik |  |
| Semantic Scholar | platform | semanticscholar.org | yalnız yapılandırmada | `agtech`, `engines` |
| OpenAIRE | platform | explore.openaire.eu | yalnız yapılandırmada | `source_candidates` |
| Zenodo | platform | zenodo.org | yalnız yapılandırmada | `agtech`, `source_candidates` |
| Figshare | platform | figshare.com | eksik |  |
| Dryad | platform | datadryad.org | eksik |  |
| DataCite | platform | datacite.org | kayıtlı, okunamıyor | DataCite |
| Unpaywall | platform | unpaywall.org | eksik |  |
| Harvard Dataverse | platform | dataverse.harvard.edu | eksik |  |
| OSF | platform | osf.io | yalnız yapılandırmada | `agtech` |
| bioRxiv | platform | biorxiv.org | yalnız yapılandırmada | `source_candidates` |
| arXiv | platform | arxiv.org | eksik |  |
| Research Square | platform | researchsquare.com | kayıtlı, okunamıyor | Research Square |
| RePEc | platform | repec.org | eksik |  |
| AgEcon Search | platform | ageconsearch.umn.edu | yalnız yapılandırmada | `source_candidates` |
| NAL AGRICOLA | platform | doğrulanmadı | eksik |  |
| NCBI BioProject | veri_seti | ncbi.nlm.nih.gov/bioproject | eksik |  (besliyor: 4 bilgi, 0 açık veri) |
| NCBI Sequence Read Archive | veri_seti | ncbi.nlm.nih.gov/sra | eksik |  (besliyor: 4 bilgi, 0 açık veri) |
| Field Crops Research | dergi | doğrulanmadı | okunuyor | Field Crops Research |
| European Journal of Agronomy | dergi | doğrulanmadı | okunuyor | European Journal of Agronomy |
| Agronomy Journal | dergi | doğrulanmadı | okunuyor | Agronomy Journal |
| Crop Science | dergi | doğrulanmadı | okunuyor | Crop Science |
| Agricultural Systems | dergi | doğrulanmadı | okunuyor | Agricultural Systems |
| Agricultural and Forest Meteorology | dergi | doğrulanmadı | okunuyor | Agricultural and Forest Meteorology |
| Agricultural Water Management | dergi | doğrulanmadı | okunuyor | Agricultural Water Management |
| Plant and Soil | dergi | doğrulanmadı | okunuyor | Plant and Soil |
| Scientia Horticulturae | dergi | doğrulanmadı | okunuyor | Scientia Horticulturae |
| Precision Agriculture | dergi | doğrulanmadı | okunuyor | Precision Agriculture |
| Computers and Electronics in Agriculture | dergi | doğrulanmadı | okunuyor | Computers and Electronics in Agriculture |
| Biosystems Engineering | dergi | doğrulanmadı | okunuyor | Biosystems Engineering |
| Plant Physiology | dergi | doğrulanmadı | okunuyor | Plant Physiology |
| The Plant Journal | dergi | doğrulanmadı | okunuyor | The Plant Journal |
| Frontiers in Plant Science | dergi | doğrulanmadı | okunuyor | Frontiers in Plant Science |
| Plant Disease | dergi | doğrulanmadı | okunuyor | Plant Disease |
| Crop Protection | dergi | doğrulanmadı | okunuyor | Crop Protection |
| Pest Management Science | dergi | doğrulanmadı | okunuyor | Pest Management Science |
| Journal of Dairy Science | dergi | doğrulanmadı | okunuyor | Journal of Dairy Science |
| Animal | dergi | doğrulanmadı | okunuyor | Animal |
| Animal Feed Science and Technology | dergi | doğrulanmadı | okunuyor | Animal Feed Science and Technology |
| Livestock Science | dergi | doğrulanmadı | okunuyor | Livestock Science |
| Journal of Animal Science | dergi | doğrulanmadı | okunuyor | Journal of Animal Science |
| Poultry Science | dergi | doğrulanmadı | okunuyor | Poultry Science |
| British Poultry Science | dergi | doğrulanmadı | okunuyor | British Poultry Science |
| Small Ruminant Research | dergi | doğrulanmadı | okunuyor | Small Ruminant Research |
| Veterinary Research | dergi | doğrulanmadı | okunuyor | Veterinary Research |
| Preventive Veterinary Medicine | dergi | doğrulanmadı | okunuyor | Preventive Veterinary Medicine |
| Animal Nutrition | dergi | doğrulanmadı | okunuyor | Animal Nutrition |
| Journal of Animal Physiology and Animal Nutrition | dergi | doğrulanmadı | okunuyor | Journal of Animal Physiology and Animal Nutrition |
| Agricultural Economics | dergi | doğrulanmadı | okunuyor | Agricultural Economics |
| American Journal of Agricultural Economics | dergi | doğrulanmadı | okunuyor | American Journal of Agricultural Economics |
| European Review of Agricultural Economics | dergi | doğrulanmadı | okunuyor | European Review of Agricultural Economics |
| Food Policy | dergi | doğrulanmadı | okunuyor | Food Policy |
| Global Food Security | dergi | doğrulanmadı | okunuyor | Global Food Security |
| Food Security | dergi | doğrulanmadı | okunuyor | Food Security |
| Journal of Rural Studies | dergi | doğrulanmadı | okunuyor | Journal of Rural Studies |
| Agricultural Finance Review | dergi | doğrulanmadı | okunuyor | Agricultural Finance Review |
| Resources, Conservation and Recycling | dergi | doğrulanmadı | okunuyor | Resources, Conservation and Recycling |
| Journal of Cleaner Production | dergi | doğrulanmadı | okunuyor | Journal of Cleaner Production |
| Sustainable Production and Consumption | dergi | doğrulanmadı | okunuyor | Sustainable Production and Consumption |
| Food Chemistry | dergi | doğrulanmadı | okunuyor | Food Chemistry |
| Plants | dergi | doğrulanmadı | okunuyor | Plants |
| Foods | dergi | doğrulanmadı | okunuyor | Foods |
| Agronomy | dergi | doğrulanmadı | okunuyor | Agronomy |
| Animals | dergi | doğrulanmadı | okunuyor | Animals |
| Agriculture | dergi | doğrulanmadı | okunuyor | Agriculture |
| BMC Plant Biology | dergi | doğrulanmadı | okunuyor | BMC Plant Biology |
| Food Research International | dergi | doğrulanmadı | okunuyor | Food Research International |
| Food Bioscience | dergi | doğrulanmadı | okunuyor | Food Bioscience |
| Journal of Agricultural and Food Chemistry | dergi | doğrulanmadı | okunuyor | Journal of Agricultural and Food Chemistry |
| LWT | dergi | doğrulanmadı | okunuyor | LWT |
| Horticulturae | dergi | doğrulanmadı | okunuyor | Horticulturae |
| Forests | dergi | doğrulanmadı | okunuyor | Forests |
| Ecology and Evolution | dergi | doğrulanmadı | okunuyor | Ecology and Evolution |
| Plant Physiology and Biochemistry | dergi | doğrulanmadı | okunuyor | Plant Physiology and Biochemistry |
| Industrial Crops and Products | dergi | doğrulanmadı | okunuyor | Industrial Crops and Products |
| Food Chemistry X | dergi | doğrulanmadı | okunuyor | Food Chemistry X |
| Food Hydrocolloids | dergi | doğrulanmadı | okunuyor | Food Hydrocolloids |
| Insects | dergi | doğrulanmadı | okunuyor | Insects |
| Journal of Food Composition and Analysis | dergi | doğrulanmadı | okunuyor | Journal of Food Composition and Analysis |
| Smart Agricultural Technology | dergi | doğrulanmadı | okunuyor | Smart Agricultural Technology |
| Aquaculture | dergi | doğrulanmadı | okunuyor | Aquaculture |
| Applied Food Research | dergi | doğrulanmadı | okunuyor | Applied Food Research |
| Journal of Agriculture and Food Research | dergi | doğrulanmadı | okunuyor | Journal of Agriculture and Food Research |
| Food Science & Nutrition | dergi | doğrulanmadı | okunuyor | Food Science & Nutrition |
| Frontiers in Sustainable Food Systems | dergi | doğrulanmadı | okunuyor | Frontiers in Sustainable Food Systems |
| Journal of Food Measurement & Characterization | dergi | doğrulanmadı | okunuyor | Journal of Food Measurement & Characterization |
| CATENA | dergi | doğrulanmadı | okunuyor | CATENA |
| Applied Soil Ecology | dergi | doğrulanmadı | okunuyor | Applied Soil Ecology |
| New Phytologist | dergi | doğrulanmadı | okunuyor | New Phytologist |
| Veterinary Sciences | dergi | doğrulanmadı | okunuyor | Veterinary Sciences |
| Forest Ecology and Management | dergi | doğrulanmadı | okunuyor | Forest Ecology and Management |
| Journal of Food Science | dergi | doğrulanmadı | okunuyor | Journal of Food Science |
| Journal of soil science and plant nutrition | dergi | doğrulanmadı | okunuyor | Journal of soil science and plant nutrition |
| Postharvest Biology and Technology | dergi | doğrulanmadı | okunuyor | Postharvest Biology and Technology |
| Journal of the Science of Food and Agriculture | dergi | doğrulanmadı | okunuyor | Journal of the Science of Food and Agriculture |
| Plant Cell & Environment | dergi | doğrulanmadı | okunuyor | Plant Cell & Environment |
| Physiologia Plantarum | dergi | doğrulanmadı | okunuyor | Physiologia Plantarum |
| Aquaculture Reports | dergi | doğrulanmadı | okunuyor | Aquaculture Reports |
| Diversity | dergi | doğrulanmadı | okunuyor | Diversity |
| Agriculture Ecosystems & Environment | dergi | doğrulanmadı | okunuyor | Agriculture Ecosystems & Environment |
| Plant Biotechnology Journal | dergi | doğrulanmadı | okunuyor | Plant Biotechnology Journal |
| Journal of Fungi | dergi | doğrulanmadı | okunuyor | Journal of Fungi |
| Food Control | dergi | doğrulanmadı | okunuyor | Food Control |
| Aquaculture International | dergi | doğrulanmadı | okunuyor | Aquaculture International |
| Fishes | dergi | doğrulanmadı | okunuyor | Fishes |
| Tropical Animal Health and Production | dergi | doğrulanmadı | okunuyor | Tropical Animal Health and Production |
| Soil and Tillage Research | dergi | doğrulanmadı | okunuyor | Soil and Tillage Research |
| South African Journal of Botany | dergi | doğrulanmadı | okunuyor | South African Journal of Botany |
| Pesticide Biochemistry and Physiology | dergi | doğrulanmadı | okunuyor | Pesticide Biochemistry and Physiology |
| Applied Fruit Science | dergi | doğrulanmadı | okunuyor | Applied Fruit Science |
| Fermentation | dergi | doğrulanmadı | okunuyor | Fermentation |
| Land Degradation and Development | dergi | doğrulanmadı | okunuyor | Land Degradation and Development |
| International Journal of Food Science & Technology | dergi | doğrulanmadı | okunuyor | International Journal of Food Science & Technology |
| Geoderma | dergi | doğrulanmadı | okunuyor | Geoderma |
| EFSA Journal | dergi | doğrulanmadı | okunuyor | EFSA Journal |
| Plant Stress | dergi | doğrulanmadı | okunuyor | Plant Stress |
| Plant Science | dergi | doğrulanmadı | okunuyor | Plant Science |
| Vegetos | dergi | doğrulanmadı | okunuyor | Vegetos |
| Physiological and Molecular Plant Pathology | dergi | doğrulanmadı | okunuyor | Physiological and Molecular Plant Pathology |
| Global Change Biology | dergi | doğrulanmadı | okunuyor | Global Change Biology |
| International Journal of Food Microbiology | dergi | doğrulanmadı | okunuyor | International Journal of Food Microbiology |
| Journal of Experimental Botany | dergi | doğrulanmadı | okunuyor | Journal of Experimental Botany |
| Innovative Food Science & Emerging Technologies | dergi | doğrulanmadı | okunuyor | Innovative Food Science & Emerging Technologies |
| AgriEngineering | dergi | doğrulanmadı | okunuyor | AgriEngineering |
| Journal of Economic Entomology | dergi | doğrulanmadı | okunuyor | Journal of Economic Entomology |
| Journal of Integrative Agriculture | dergi | doğrulanmadı | okunuyor | Journal of Integrative Agriculture |
| ACS Food Science & Technology | dergi | doğrulanmadı | okunuyor | ACS Food Science & Technology |
| Journal of Plant Growth Regulation | dergi | doğrulanmadı | okunuyor | Journal of Plant Growth Regulation |
| Food and Bioprocess Technology | dergi | doğrulanmadı | okunuyor | Food and Bioprocess Technology |
| Journal of Stored Products Research | dergi | doğrulanmadı | okunuyor | Journal of Stored Products Research |
| Genetic Resources and Crop Evolution | dergi | doğrulanmadı | okunuyor | Genetic Resources and Crop Evolution |
| Veterinary Medicine and Science | dergi | doğrulanmadı | okunuyor | Veterinary Medicine and Science |
| Theriogenology | dergi | doğrulanmadı | okunuyor | Theriogenology |
| Horticulture Research | dergi | doğrulanmadı | okunuyor | Horticulture Research |
| Veterinary Microbiology | dergi | doğrulanmadı | okunuyor | Veterinary Microbiology |
| Biocatalysis and Agricultural Biotechnology | dergi | doğrulanmadı | okunuyor | Biocatalysis and Agricultural Biotechnology |
| Journal of Plant Diseases and Protection | dergi | doğrulanmadı | okunuyor | Journal of Plant Diseases and Protection |
| Annals of Botany | dergi | doğrulanmadı | okunuyor | Annals of Botany |
| Theoretical and Applied Genetics | dergi | doğrulanmadı | okunuyor | Theoretical and Applied Genetics |
| Agroforestry Systems | dergi | doğrulanmadı | okunuyor | Agroforestry Systems |
| Journal of Food Engineering | dergi | doğrulanmadı | okunuyor | Journal of Food Engineering |
| Future Foods | dergi | doğrulanmadı | okunuyor | Future Foods |
| Journal of Food Science and Technology | dergi | doğrulanmadı | okunuyor | Journal of Food Science and Technology |
| Plant Cell Reports | dergi | doğrulanmadı | okunuyor | Plant Cell Reports |
| Fisheries Research | dergi | doğrulanmadı | okunuyor | Fisheries Research |
| Soil Biology and Biochemistry | dergi | doğrulanmadı | okunuyor | Soil Biology and Biochemistry |
| Applied Animal Behaviour Science | dergi | doğrulanmadı | okunuyor | Applied Animal Behaviour Science |
| Journal of Plant Pathology | dergi | doğrulanmadı | okunuyor | Journal of Plant Pathology |
| Plant Health Progress | dergi | doğrulanmadı | okunuyor | Plant Health Progress |
| Food Chemistry Advances | dergi | doğrulanmadı | okunuyor | Food Chemistry Advances |
| European Food Research and Technology | dergi | doğrulanmadı | okunuyor | European Food Research and Technology |
| The Plant Cell | dergi | doğrulanmadı | okunuyor | The Plant Cell |
| Current Research in Food Science | dergi | doğrulanmadı | okunuyor | Current Research in Food Science |
| Journal of Applied Phycology | dergi | doğrulanmadı | okunuyor | Journal of Applied Phycology |
| Agrosystems Geosciences & Environment | dergi | doğrulanmadı | okunuyor | Agrosystems Geosciences & Environment |
| International Dairy Journal | dergi | doğrulanmadı | okunuyor | International Dairy Journal |
| Journal of Food Process Engineering | dergi | doğrulanmadı | okunuyor | Journal of Food Process Engineering |
| Discover Agriculture | dergi | doğrulanmadı | okunuyor | Discover Agriculture |
| Journal of Integrative Plant Biology | dergi | doğrulanmadı | okunuyor | Journal of Integrative Plant Biology |
| Planta | dergi | doğrulanmadı | okunuyor | Planta |
| Journal of Plant Nutrition | dergi | doğrulanmadı | okunuyor | Journal of Plant Nutrition |
| Molecular Plant | dergi | doğrulanmadı | okunuyor | Molecular Plant |
| Plant Communications | dergi | doğrulanmadı | okunuyor | Plant Communications |
| Journal of Plant Ecology | dergi | doğrulanmadı | okunuyor | Journal of Plant Ecology |
| Food Microbiology | dergi | doğrulanmadı | okunuyor | Food Microbiology |
| Journal of Cereal Science | dergi | doğrulanmadı | okunuyor | Journal of Cereal Science |
| Journal of Phytopathology | dergi | doğrulanmadı | okunuyor | Journal of Phytopathology |
| ACS Agricultural Science & Technology | dergi | doğrulanmadı | okunuyor | ACS Agricultural Science & Technology |

## Ekonomi ve piyasa kaynakları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| agri benchmark | kurum | agribenchmark.org | okunuyor | agri benchmark |
| IFCN Dairy Research Network | kurum | ifcndairy.org | okunuyor | IFCN Dairy Research Network |
| EU FADN/FSDN | veri_seti | agriculture.ec.europa.eu/data-and-analysis/farm-structures-and-economics/fsdn_en | eksik |  |
| USDA Commodity Costs and Returns | veri_seti | ers.usda.gov/data-products/commodity-costs-and-returns | eksik |  |
| USDA ARMS | veri_seti | ers.usda.gov/data-products/arms-farm-financial-and-crop-production-practices | eksik |  |
| USDA Agricultural Baseline | veri_seti | doğrulanmadı | eksik |  |
| FINBIN | veri_seti | finbin.umn.edu | eksik |  |
| Center for Farm Financial Management | kurum | cffm.umn.edu | kayıtlı, okunamıyor | Center for Farm Financial Management |
| UC Davis Cost Studies | veri_seti | coststudies.ucdavis.edu | eksik |  |
| Purdue Center for Commercial Agriculture | kurum | doğrulanmadı | eksik |  |
| Kansas State AgManager | kurum | agmanager.info | kayıtlı, okunamıyor | Kansas State AgManager |
| FAPRI Missouri | kurum | fapri.missouri.edu | eksik |  |
| OECD-FAO Agricultural Outlook | veri_seti | agri-outlook.org | eksik |  |
| GTAP | veri_seti | gtap.agecon.purdue.edu | eksik |  |
| Farm Credit Canada | kurum | fcc-fac.ca | yalnız yapılandırmada | `source_candidates` |
| World Bank Commodity Markets | veri_seti | worldbank.org/en/research/commodity-markets | eksik |  (besliyor: 21 bilgi, 0 açık veri) |
| IMF Primary Commodity Prices | veri_seti | imf.org/en/research/commodity-prices | eksik |  |
| USDA PSD | veri_seti | apps.fas.usda.gov/psdonline | okunuyor | `source_inventory` (besliyor: 0 bilgi, 3773 açık veri) |
| USDA GATS | veri_seti | apps.fas.usda.gov/gats | eksik |  |
| Eurostat COMEXT | veri_seti | doğrulanmadı | eksik |  |
| ITC Trade Map | veri_seti | trademap.org | eksik |  |
| WTO Stats | veri_seti | stats.wto.org | eksik |  |
| CME Group | kurum | cmegroup.com | eksik |  |
| Euronext | kurum | euronext.com | eksik |  |
| B3 Brasil | kurum | b3.com.br | eksik |  |
| Dalian Commodity Exchange | kurum | doğrulanmadı | eksik |  |
| Zhengzhou Commodity Exchange | kurum | doğrulanmadı | eksik |  |
| NCDEX | kurum | ncdex.com | eksik |  |
| JSE Commodity Derivatives | kurum | jse.co.za | eksik |  |
| Global Dairy Trade | veri_seti | globaldairytrade.info | kayıtlı, okunamıyor | Global Dairy Trade |
| EU Milk Market Observatory | veri_seti | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/milk_en | eksik |  |
| EU Meat Market Observatory | veri_seti | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/meat_en | eksik |  |
| EU Crops Market Observatory | veri_seti | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/crops_en | eksik |  |
| EU Sugar Market Observatory | veri_seti | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/sugar_en | eksik |  |
| EU Fertiliser Market Observatory | veri_seti | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/fertilisers_en | eksik |  |
| FEWS NET | kurum | fews.net | eksik |  |
| WFP VAM | veri_seti | dataviz.vam.wfp.org | eksik |  |
| FAO GIEWS | veri_seti | fao.org/giews | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| FAO FPMA | veri_seti | fao.org/giews/food-prices | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| UNCTADstat | veri_seti | unctadstat.unctad.org | eksik |  |
| World Bank Logistics Performance Index | veri_seti | lpi.worldbank.org | eksik |  |
| FAO tarımsal depolama yayınları | veri_seti | doğrulanmadı | eksik |  |
| USDA Grain Transportation Report | veri_seti | doğrulanmadı | eksik |  |
| IARW | savunuculuk | doğrulanmadı | eksik |  |
| Global Cold Chain Alliance | savunuculuk | gcca.org | okunuyor | Global Cold Chain Alliance |
| International Institute of Refrigeration | kurum | iifiir.org | kayıtlı, okunamıyor | International Institute of Refrigeration |
| IAOM | savunuculuk | iaom.org | okunuyor | IAOM |
| GEAPS | savunuculuk | geaps.com | okunuyor | GEAPS |
| Avrupa Komisyonu Tarım-Gıda Veri Portalı | veri_seti | agridata.ec.europa.eu | kayıtlı, okunamıyor | EU Agri-food Data |
| Iowa State Ag Decision Maker | veri_seti | extension.iastate.edu/agdm | eksik |  (besliyor: 17 bilgi, 0 açık veri) |
| University of Nebraska Crop Budgets | veri_seti | doğrulanmadı | eksik |  |
| North Dakota State Crop Budgets | veri_seti | doğrulanmadı | eksik |  |
| University of Illinois Farmdoc | kurum | farmdoc.illinois.edu | eksik |  |
| Teagasc National Farm Survey | veri_seti | doğrulanmadı | eksik |  |
| DairyNZ Economic Survey | veri_seti | doğrulanmadı | eksik |  |
| ABARES Farm Surveys | veri_seti | agriculture.gov.au/abares | kayıtlı, okunamıyor | ABARES (besliyor: 10 bilgi, 0 açık veri) |
| CONAB üretim maliyetleri | veri_seti | conab.gov.br | eksik |  |

## İklim, toprak ve su

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IFDC | kurum | ifdc.org | kayıtlı, okunamıyor | IFDC |
| Fertilizers Europe | savunuculuk | fertilizerseurope.com | okunuyor | Fertilizers Europe |
| The Fertilizer Institute | savunuculuk | tfi.org | okunuyor | The Fertilizer Institute |
| IFA veri platformları | veri_seti | ifastat.org | eksik |  |
| USGS Mineral Commodity Summaries | veri_seti | doğrulanmadı | eksik |  |
| British Geological Survey | kurum | bgs.ac.uk | okunuyor | British Geological Survey |
| IPNI arşivi | kurum | doğrulanmadı | eksik |  |
| Yara agronomi yayınları | firma | yara.com | eksik |  |
| ICL Growing Solutions | firma | icl-growingsolutions.com | eksik |  |
| Nutrien agronomi | firma | nutrien.com | eksik |  |
| Mosaic agronomi | firma | cropnutrition.com | eksik |  |
| ISRIC | kurum | isric.org | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| SoilGrids | veri_seti | soilgrids.org | eksik |  |
| WoSIS | veri_seti | isric.org/explore/wosis | eksik |  |
| Global Soil Partnership | kurum | fao.org/global-soil-partnership | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| HWSD | veri_seti | gaez.fao.org | eksik |  |
| ESDAC | kurum | esdac.jrc.ec.europa.eu | kayıtlı, okunamıyor | ESDAC |
| LUCAS Soil | veri_seti | esdac.jrc.ec.europa.eu/projects/lucas | eksik |  |
| GlobalSoilMap | veri_seti | doğrulanmadı | eksik |  |
| OpenLandMap | veri_seti | openlandmap.org | eksik |  |
| USDA Web Soil Survey | veri_seti | websoilsurvey.nrcs.usda.gov | eksik |  |
| National Cooperative Soil Survey | veri_seti | nrcs.usda.gov/resources/guides-and-instructions/national-cooperative-soil-survey-ncss | eksik |  |
| ASRIS | veri_seti | doğrulanmadı | eksik |  |
| WMO | kurum | wmo.int | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| ECMWF | kurum | ecmwf.int | kayıtlı, okunamıyor | ECMWF |
| Copernicus Climate Data Store | kanal | cds.climate.copernicus.eu | yalnız yapılandırmada | `iklim_ham_veri`, `source_inventory` |
| ERA5 | veri_seti | cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels | eksik |  |
| ERA5-Land | veri_seti | cds.climate.copernicus.eu/datasets/reanalysis-era5-land | eksik |  |
| AgERA5 | veri_seti | cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators | yalnız yapılandırmada | `source_inventory` |
| NASA POWER | veri_seti | power.larc.nasa.gov | yalnız yapılandırmada | `source_inventory` |
| NASA Earthdata | kanal | earthdata.nasa.gov | yalnız yapılandırmada | `source_inventory` |
| NASA Giovanni | kanal | giovanni.gsfc.nasa.gov | eksik |  |
| NOAA NCEI | kurum | ncei.noaa.gov | kayıtlı, okunamıyor | NOAA NCEI |
| GHCN-Daily | veri_seti | ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily | eksik |  |
| CHIRPS | veri_seti | chc.ucsb.edu | kayıtlı, okunamıyor | Climate Hazards Center (CHIRPS) |
| CHIRTS | veri_seti | doğrulanmadı | eksik |  |
| GPM IMERG | veri_seti | gpm.nasa.gov | kayıtlı, okunamıyor | NASA GPM (IMERG) |
| GPCC | veri_seti | doğrulanmadı | eksik |  |
| Berkeley Earth | veri_seti | berkeleyearth.org | kayıtlı, okunamıyor | Berkeley Earth |
| CRU TS | veri_seti | doğrulanmadı | eksik |  |
| TerraClimate | veri_seti | climatologylab.org | eksik |  |
| WorldClim | veri_seti | worldclim.org | eksik |  |
| CHELSA | veri_seti | chelsa-climate.org | eksik |  |
| CMIP6 | veri_seti | wcrp-cmip.org | eksik |  |
| CORDEX | veri_seti | cordex.org | kayıtlı, okunamıyor | CORDEX |
| ECA&D | veri_seti | doğrulanmadı | eksik |  |
| E-OBS | veri_seti | surfobs.climate.copernicus.eu | eksik |  |
| JMA | kurum | doğrulanmadı | eksik |  |
| Australian Bureau of Meteorology | kurum | doğrulanmadı | eksik |  |
| DWD Climate Data Center | kurum | doğrulanmadı | eksik |  |
| UK Met Office | kurum | metoffice.gov.uk | eksik |  |
| FAO AQUASTAT | veri_seti | fao.org/aquastat | yalnız yapılandırmada | `source_inventory` (besliyor: 982 bilgi, 0 açık veri) |
| FAO WaPOR | veri_seti | fao.org/in-action/remote-sensing-for-water-productivity | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| FAO CROPWAT | veri_seti | doğrulanmadı | eksik |  |
| FAO AquaCrop | veri_seti | fao.org/aquacrop | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| WRI Aqueduct | veri_seti | wri.org/aqueduct | eksik |  |
| Global Water Partnership | kurum | gwp.org | eksik |  |
| ICID | kurum | icid.org | eksik |  |
| UNESCO WWAP | kurum | doğrulanmadı | eksik |  |
| Global Runoff Data Centre | veri_seti | doğrulanmadı | eksik |  |
| HydroSHEDS | veri_seti | hydrosheds.org | eksik |  |
| HydroBASINS | veri_seti | doğrulanmadı | eksik |  |
| GRACE ve GRACE-FO | veri_seti | gracefo.jpl.nasa.gov | eksik |  |
| IGRAC | kurum | un-igrac.org | okunuyor | IGRAC |
| Copernicus Data Space Ecosystem | kanal | dataspace.copernicus.eu | okunuyor | Copernicus Data Space Ecosystem |
| Sentinel-1 | veri_seti | doğrulanmadı | eksik |  |
| Sentinel-2 | veri_seti | doğrulanmadı | eksik |  |
| Sentinel-3 | veri_seti | doğrulanmadı | eksik |  |
| Landsat | veri_seti | doğrulanmadı | eksik |  |
| USGS EarthExplorer | kanal | doğrulanmadı | eksik |  |
| MODIS | veri_seti | doğrulanmadı | eksik |  |
| VIIRS | veri_seti | ncc.nesdis.noaa.gov/VIIRS | eksik |  |
| SMAP | veri_seti | smap.jpl.nasa.gov | eksik |  |
| ESA WorldCover | veri_seti | esa-worldcover.org | eksik |  |
| Dynamic World | veri_seti | dynamicworld.app | eksik |  |
| GEOGLAM | kurum | doğrulanmadı | eksik |  |
| GEOGLAM Crop Monitor | veri_seti | cropmonitor.org | eksik |  |
| JRC MARS | veri_seti | joint-research-centre.ec.europa.eu/monitoring-agricultural-resources-mars_en | eksik |  |
| Digital Earth Africa | kanal | digitalearthafrica.org | kayıtlı, okunamıyor | Digital Earth Africa |
| Microsoft Planetary Computer | kanal | planetarycomputer.microsoft.com | eksik |  |
| Source Cooperative | kanal | source.coop | eksik |  |
| IPCC Emission Factor Database | veri_seti | ipcc-nggip.iges.or.jp/EFDB | eksik |  |
| EDGAR | veri_seti | edgar.jrc.ec.europa.eu | eksik |  |
| Global Carbon Project | veri_seti | doğrulanmadı | eksik |  |
| International Biochar Initiative | kurum | biochar-international.org | eksik |  |
| Copernicus İklim Değişikliği Servisi (C3S) | kurum | climate.copernicus.eu | kayıtlı, okunamıyor | Copernicus İklim Değişikliği Servisi (C3S) |
| Carbon Brief | haber | carbonbrief.org | kayıtlı, okunamıyor | Carbon Brief |
| Climate Home News | haber | climatechangenews.com | kayıtlı, okunamıyor | Climate Home News |
| SIWI | kurum | siwi.org | kayıtlı, okunamıyor | SIWI |
| USDA Climate Hubs | kurum | climatehubs.usda.gov | kayıtlı, okunamıyor | USDA Climate Hubs |
| Climate Policy Initiative | kurum | climatepolicyinitiative.org | kayıtlı, okunamıyor | Climate Policy Initiative |
| EUMETSAT | kurum | eumetsat.int | kayıtlı, okunamıyor | EUMETSAT |
| Water Footprint Network | kurum | waterfootprint.org | kayıtlı, okunamıyor | Water Footprint Network |
| 4 per 1000 Initiative | kurum | 4p1000.org | kayıtlı, okunamıyor | 4 per 1000 Initiative |
| NOAA Climate.gov | kurum | climate.gov | okunuyor | NOAA Climate |
| International Water Management Institute | kurum | iwmi.org | kayıtlı, okunamıyor | IWMI (besliyor: 17 bilgi, 0 açık veri) |
| Drought.gov | kurum | drought.gov | kayıtlı, okunamıyor | Drought.gov |

## Hayvancılık ve yem

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| WOAH | kurum | woah.org | yalnız yapılandırmada | `source_candidates`, `source_inventory` |
| WAHIS | veri_seti | wahis.woah.org | eksik |  |
| FAO EMPRES-i+ | veri_seti | empres-i.apps.fao.org | eksik |  |
| FAO DAD-IS | veri_seti | fao.org/dad-is | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| ICAR | kurum | icar.org | okunuyor | ICAR |
| Interbull | kurum | interbull.org | eksik |  |
| International Dairy Federation | kurum | fil-idf.org | yalnız yapılandırmada | `source_candidates` |
| ADSA | kurum | adsa.org | eksik |  |
| ASAS | kurum | asas.org | eksik |  |
| EAAP | kurum | eaap.org | okunuyor | EAAP |
| International Egg Commission | savunuculuk | doğrulanmadı | eksik |  |
| International Poultry Council | savunuculuk | doğrulanmadı | eksik |  |
| International Meat Secretariat | savunuculuk | meat-ims.org | eksik |  |
| NAHMS | veri_seti | doğrulanmadı | eksik |  |
| NAHLN | kurum | doğrulanmadı | eksik |  |
| EFSA Animal Health and Welfare | kurum | efsa.europa.eu/en/topics/topic/animal-health | eksik |  |
| Dairy Cattle Reproduction Council | kurum | dcrcouncil.org | okunuyor | Dairy Cattle Reproduction Council |
| National Mastitis Council | kurum | nmconline.org | okunuyor | National Mastitis Council |
| Feedtables (INRAE-CIRAD-AFZ) | veri_seti | feedtables.com | eksik |  |
| NASEM hayvan besleme | kurum | nationalacademies.org | eksik |  |
| FEDNA | veri_seti | fundacionfedna.org | eksik |  |
| CVB Feed Tables | veri_seti | doğrulanmadı | eksik |  |
| NorFor | veri_seti | norfor.info | eksik |  |
| CNCPS | veri_seti | doğrulanmadı | eksik |  |
| IFIF | savunuculuk | ifif.org | yalnız yapılandırmada | `source_candidates` |
| FEFAC | savunuculuk | fefac.eu | okunuyor | FEFAC |
| AFIA | savunuculuk | afia.org | eksik |  |
| USDA FoodData Central | veri_seti | fdc.nal.usda.gov | eksik |  |
| MycoKey | veri_seti | mycokey.eu | eksik |  |
| FAO FishStat | veri_seti | fao.org/fishery/en/fishstat | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| FAO Fisheries and Aquaculture | kurum | fao.org/fishery | eksik |  (besliyor: 982 bilgi, 0 açık veri) |
| EUMOFA | veri_seti | eumofa.eu | eksik |  |
| Global Seafood Alliance | savunuculuk | globalseafood.org | okunuyor | Global Seafood Alliance |
| Aquaculture Stewardship Council | kurum | asc-aqua.org | eksik |  |
| World Aquaculture Society | kurum | was.org | eksik |  |
| NOAA Fisheries | kurum | fisheries.noaa.gov | kayıtlı, okunamıyor | NOAA Fisheries |
| Apimondia | kurum | apimondia.org | okunuyor | Apimondia |
| COLOSS | kurum | coloss.org | eksik |  |
| Bee Informed Partnership | kurum | beeinformed.org | eksik |  |
| IPIFF | savunuculuk | ipiff.org | okunuyor | IPIFF |
| International Society for Mushroom Science | kurum | isms.biz | eksik |  |
| AHDB | kurum | ahdb.org.uk | okunuyor | AHDB (besliyor: 33 bilgi, 0 açık veri) |
| World Poultry Science Association | kurum | wpsa.com | okunuyor | WPSA (besliyor: 5 bilgi, 0 açık veri) |
| University of Wisconsin Dairy Research | kurum | doğrulanmadı | eksik |  |
| Cornell PRO-DAIRY | kurum | doğrulanmadı | eksik |  |
| Penn State Dairy Extension | kurum | extension.psu.edu/animals-and-livestock/dairy | eksik |  |
| University of Minnesota Dairy Extension | kurum | doğrulanmadı | eksik |  |
| University of Florida Animal Sciences | kurum | animal.ifas.ufl.edu | eksik |  |
| UC Davis Animal Science | kurum | animalscience.ucdavis.edu | eksik |  |
| Kansas State Animal Sciences | kurum | asi.k-state.edu | eksik |  |
| Texas A&M Animal Science | kurum | animalscience.tamu.edu | eksik |  |
| Wageningen Livestock Research | kurum | doğrulanmadı | eksik |  |
| INRAE Animal Nutrition | kurum | doğrulanmadı | eksik |  |
| Friedrich-Loeffler-Institut | kurum | fli.de | eksik |  |
| FAO yem araştırmaları | kurum | doğrulanmadı | eksik |  |

## Tarım teknolojileri

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| IEEE RAS | kurum | ieee-ras.org | kayıtlı, okunamıyor | IEEE RAS |
| IEEE Xplore | platform | ieeexplore.ieee.org | eksik |  |
| ASABE | kurum | asabe.org | eksik |  |
| EurAgEng | kurum | eurageng.eu | okunuyor | EurAgEng |
| CEMA | savunuculuk | cema-agri.org | okunuyor | CEMA |
| AEF | kurum | aef-online.org | eksik |  |
| ISO tarım makineleri standartları | veri_seti | iso.org/committee/46448.html | eksik |  |
| OGC | kurum | ogc.org | kayıtlı, okunamıyor | OGC |
| AgGateway | kurum | aggateway.org | yalnız yapılandırmada | `source_candidates` |
| AgStack | kurum | agstack.org | okunuyor | AgStack |
| farmOS | kurum | farmos.org | eksik |  |
| OpenTEAM | kurum | openteam.community | eksik |  |
| OpenAg Data Alliance | kurum | openag.io | eksik |  |
| ROS | kurum | ros.org | eksik |  |
| ROS Agriculture | kurum | rosagriculture.org | eksik |  |
| AgOpenGPS | kurum | doğrulanmadı | eksik |  |
| FIRA | kurum | doğrulanmadı | eksik |  |
| World Agri-Tech Innovation Summit | kurum | worldagritechusa.com | eksik |  |
| Agritechnica | kurum | agritechnica.com | eksik |  |
| SIMA | kurum | doğrulanmadı | eksik |  |
| Institute of Food Technologists | kurum | ift.org | kayıtlı, okunamıyor | Institute of Food Technologists |
| Robohub | haber | robohub.org | kayıtlı, okunamıyor | Robohub |
| IEEE Spectrum | haber | spectrum.ieee.org | kayıtlı, okunamıyor | IEEE Spectrum |
| GPS World | haber | gpsworld.com | kayıtlı, okunamıyor | GPS World |
| Geospatial World | haber | geospatialworld.net | kayıtlı, okunamıyor | Geospatial World |
| DroneLife | haber | dronelife.com | kayıtlı, okunamıyor | DroneLife |
| Commercial UAV News | haber | commercialuavnews.com | kayıtlı, okunamıyor | Commercial UAV News |
| Hortidaily | haber | hortidaily.com | okunuyor | HortiDaily (besliyor: 176 bilgi, 0 açık veri) |
| Fraunhofer | kurum | fraunhofer.de | eksik |  (besliyor: 2 bilgi, 0 açık veri) |
| MIT Open Agriculture arşivi | kurum | doğrulanmadı | eksik |  |
| Lincoln Agri-Robotics | kurum | doğrulanmadı | eksik |  |
| UC Davis Smart Farm | kurum | doğrulanmadı | eksik |  |
| Cornell Digital Agriculture | kurum | cida.cornell.edu | eksik |  |
| University of Sydney Australian Centre for Robotics | kurum | doğrulanmadı | eksik |  |
| Carnegie Mellon Robotics Institute | kurum | ri.cmu.edu | eksik |  |
| University of Illinois Center for Digital Agriculture | kurum | digitalag.illinois.edu | eksik |  |
| University of Nebraska Agricultural Technology | kurum | doğrulanmadı | eksik |  |
| Purdue Agricultural and Biological Engineering | kurum | engineering.purdue.edu/abe | eksik |  |
| OpenDroneMap | platform | opendronemap.org | eksik |  |
| OpenET | veri_seti | openetdata.org | eksik |  |
| QGIS | platform | qgis.org | eksik |  |
| FIWARE | platform | fiware.org | eksik |  |
| FarmBot | platform | farm.bot | eksik |  |
| Open Food Network | platform | openfoodnetwork.org | eksik |  |
| GitHub açık kaynak tarım projeleri | kanal | doğrulanmadı | eksik |  |
| Precision Farming Dealer | haber | precisionfarmingdealer.com | eksik |  |
| AgriFoodTech araştırma ağları | kurum | doğrulanmadı | eksik |  |
| Farm Progress teknoloji yayınları | haber | farmprogress.com | okunuyor | Farm Progress (besliyor: 154 bilgi, 0 açık veri) |
| DLG Innovation Awards | kurum | dlg.org | okunuyor | DLG (besliyor: 10 bilgi, 0 açık veri) |

## Patent ve Ar-Ge

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| WIPO PATENTSCOPE | veri_seti | patentscope.wipo.int | yalnız yapılandırmada | `agtech` |
| Espacenet | veri_seti | worldwide.espacenet.com | yalnız yapılandırmada | `agtech` |
| EPO Open Patent Services | kanal | epo.org/en/searching-for-patents/data/web-services/ops | eksik |  |
| USPTO Open Data Portal | kanal | data.uspto.gov | eksik |  |
| Google Patents | veri_seti | patents.google.com | yalnız yapılandırmada | `agtech` |
| The Lens | veri_seti | lens.org | eksik |  |
| CORDIS | veri_seti | cordis.europa.eu | yalnız yapılandırmada | `source_inventory` |
| Horizon Europe proje sonuçları | veri_seti | doğrulanmadı | eksik |  |
| EIP-AGRI | kurum | doğrulanmadı | eksik |  |
| EU CAP Network | kurum | eu-cap-network.ec.europa.eu | yalnız yapılandırmada | `source_candidates` |
| USDA NIFA proje arşivleri | veri_seti | portal.nifa.usda.gov | eksik |  |
| NSF Award Search | veri_seti | nsf.gov/awardsearch | kayıtlı, okunamıyor | NSF Award Search |
| UKRI Gateway to Research | veri_seti | gtr.ukri.org | eksik |  |
| CGIAR proje veri tabanları | veri_seti | doğrulanmadı | eksik |  |
| Eureka Network | kurum | eurekanetwork.org | eksik |  |
| Enterprise Europe Network | kurum | een.ec.europa.eu | eksik |  |
| Avrupa Patent Ofisi (EPO) | kurum | epo.org | kayıtlı, okunamıyor | Avrupa Patent Ofisi (EPO) |
| European Research Council | kurum | erc.europa.eu | kayıtlı, okunamıyor | European Research Council |
| UKRI | kurum | ukri.org | kayıtlı, okunamıyor | UKRI haberleri |
| Innovate UK Business Connect | kurum | iuk-business-connect.org.uk | kayıtlı, okunamıyor | Innovate UK Business Connect |
| Gates Foundation Agricultural Development | kurum | gatesfoundation.org | kayıtlı, okunamıyor | Gates Foundation |
| IDRC | kurum | idrc-crdi.ca | kayıtlı, okunamıyor | IDRC |
| Wine Australia R&D | kurum | wineaustralia.com | kayıtlı, okunamıyor | Wine Australia |
| USPTO | kurum | uspto.gov | kayıtlı, okunamıyor | USPTO |

## Üretici kuruluşları

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| International Seed Federation | savunuculuk | worldseed.org | kayıtlı, okunamıyor | International Seed Federation |
| IRAC | savunuculuk | irac-online.org | okunuyor | IRAC |
| FRAC | savunuculuk | frac.info | eksik |  |
| HRAC | savunuculuk | hracglobal.com | eksik |  |
| Global Food Safety Initiative | savunuculuk | mygfsi.com | kayıtlı, okunamıyor | Global Food Safety Initiative |
| FoodDrinkEurope | savunuculuk | fooddrinkeurope.eu | okunuyor | FoodDrinkEurope |
| European Biogas Association | savunuculuk | europeanbiogas.eu | okunuyor | European Biogas Association |
| World Farmers' Organisation | savunuculuk | wfo-oma.org | kayıtlı, okunamıyor | World Farmers' Organisation |
| Copa-Cogeca | savunuculuk | copa-cogeca.eu | eksik |  |
| American Farm Bureau Federation | savunuculuk | fb.org | kayıtlı, okunamıyor | American Farm Bureau Federation |
| National Farmers Union UK | savunuculuk | nfuonline.com | yalnız yapılandırmada | `source_candidates` |
| National Farmers' Federation Australia | savunuculuk | nff.org.au | okunuyor | National Farmers' Federation Australia |
| Canadian Federation of Agriculture | savunuculuk | cfa-fca.ca | okunuyor | Canadian Federation of Agriculture |
| Irish Farmers' Association | savunuculuk | ifa.ie | okunuyor | Irish Farmers' Association |
| Deutscher Bauernverband | savunuculuk | bauernverband.de | eksik |  |
| FNSEA | savunuculuk | fnsea.fr | eksik |  |
| ASAJA | savunuculuk | asaja.com | okunuyor | ASAJA |
| Coldiretti | savunuculuk | coldiretti.it | yalnız yapılandırmada | `source_candidates` |
| Federated Farmers New Zealand | savunuculuk | fedfarm.org.nz | eksik |  |
| National Corn Growers Association | savunuculuk | ncga.com | eksik |  |
| American Soybean Association | savunuculuk | soygrowers.com | kayıtlı, okunamıyor | American Soybean Association |
| US Wheat Associates | savunuculuk | uswheat.org | okunuyor | US Wheat Associates |
| US Grains Council | savunuculuk | grains.org | kayıtlı, okunamıyor | US Grains Council |
| National Cattlemen's Beef Association | savunuculuk | ncba.org | eksik |  |
| CropLife International | savunuculuk | croplife.org | kayıtlı, okunamıyor | CropLife International |
| CropLife Europe | savunuculuk | croplifeeurope.eu | kayıtlı, okunamıyor | CropLife Europe |
| National Pork Producers Council | savunuculuk | nppc.org | kayıtlı, okunamıyor | National Pork Producers Council |
| National Milk Producers Federation | savunuculuk | nmpf.org | kayıtlı, okunamıyor | National Milk Producers Federation |
| Grain Farmers of Ontario | savunuculuk | gfo.ca | kayıtlı, okunamıyor | Grain Farmers of Ontario |
| Rainforest Alliance | savunuculuk | rainforest-alliance.org | kayıtlı, okunamıyor | Rainforest Alliance |
| Irish Creamery Milk Suppliers Association | savunuculuk | icmsa.ie | kayıtlı, okunamıyor | Irish Creamery Milk Suppliers Association |
| National Association of Wheat Growers | savunuculuk | wheatworld.org | kayıtlı, okunamıyor | National Association of Wheat Growers |
| La Via Campesina | savunuculuk | viacampesina.org | kayıtlı, okunamıyor | La Via Campesina |
| Coninagro | savunuculuk | coninagro.org.ar | kayıtlı, okunamıyor | Coninagro |
| National Farmers Union (ABD) | savunuculuk | nfu.org | kayıtlı, okunamıyor | National Farmers Union (ABD) |
| European Dairy Association | savunuculuk | eda.euromilk.org | kayıtlı, okunamıyor | European Dairy Association |
| U.S. Cattlemen's Association | savunuculuk | uscattlemen.org | kayıtlı, okunamıyor | U.S. Cattlemen's Association |
| Agbiz South Africa | mevcut_kayit | agbiz.co.za | kayıtlı, okunamıyor | Agbiz South Africa |
| DairyNZ | mevcut_kayit | dairynz.co.nz | kayıtlı, okunamıyor | DairyNZ |
| Dairy Australia | mevcut_kayit | dairyaustralia.com.au | kayıtlı, okunamıyor | Dairy Australia |
| Meat & Livestock Australia | mevcut_kayit | mla.com.au | kayıtlı, okunamıyor | Meat & Livestock Australia |
| IFA | mevcut_kayit | fertilizer.org | okunuyor | IFA |

## Haber ve sektörel yayınlar

| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |
|---|---|---|---|---|
| Feed Strategy | haber | feedstrategy.com | kayıtlı, okunamıyor | Feed Strategy |
| FeedNavigator | haber | feednavigator.com | yalnız yapılandırmada | `source_candidates` |
| Feed & Additive Magazine | haber | feedandadditive.com | okunuyor | Feed & Additive Magazine |
| Food Tank | haber | foodtank.com | okunuyor | Food Tank |
| Civil Eats | haber | civileats.com | kayıtlı, okunamıyor | Civil Eats |
| FoodNavigator | haber | foodnavigator.com | kayıtlı, okunamıyor | FoodNavigator |
| Food Dive | haber | fooddive.com | eksik |  |
| The Dairy Site | haber | thedairysite.com | okunuyor | The Dairy Site |
| The Poultry Site | haber | thepoultrysite.com | okunuyor | The Poultry Site |
| The Pig Site | haber | thepigsite.com | okunuyor | The Pig Site |
| The Cattle Site | haber | thecattlesite.com | okunuyor | The Cattle Site |
| Pig Progress | haber | pigprogress.net | yalnız yapılandırmada | `source_candidates` |
| Poultry World | haber | poultryworld.net | yalnız yapılandırmada | `source_candidates` |
| Dairy Reporter | haber | dairyreporter.com | yalnız yapılandırmada | `source_candidates` |
| Dairy News | haber | dairynews.today | kayıtlı, okunamıyor | Dairy News |
| Grain Central | haber | graincentral.com | kayıtlı, okunamıyor | Grain Central |
| World Grain | haber | world-grain.com | eksik |  |
| Milling and Grain | haber | millingandgrain.com | okunuyor | Milling and Grain |
| Potato News Today | haber | potatonewstoday.com | okunuyor | Potato News Today |
| PotatoPro | haber | potatopro.com | kayıtlı, okunamıyor | PotatoPro |
| Fruit Growers News | haber | fruitgrowersnews.com | kayıtlı, okunamıyor | Fruit Growers News |
| Growing Produce | haber | growingproduce.com | kayıtlı, okunamıyor | Growing Produce |
| Vegetable Growers News | haber | vegetablegrowersnews.com | kayıtlı, okunamıyor | Vegetable Growers News |
| Agri-TechE | haber | agri-tech-e.co.uk | yalnız yapılandırmada | `source_candidates` |
| Successful Farming | mevcut_kayit | agriculture.com | kayıtlı, okunamıyor | Successful Farming |
| AgWeb | mevcut_kayit | agweb.com | kayıtlı, okunamıyor | AgWeb (besliyor: 3 bilgi, 0 açık veri) |
| Agri-Pulse | mevcut_kayit | agri-pulse.com | okunuyor | Agri-Pulse (besliyor: 35 bilgi, 0 açık veri) |
| Feedstuffs | mevcut_kayit | feedstuffs.com | okunuyor | Feedstuffs (besliyor: 77 bilgi, 0 açık veri) |
| WATT Poultry | mevcut_kayit | wattagnet.com | okunuyor | WATT Poultry (besliyor: 10 bilgi, 0 açık veri) |
| AgFunderNews | mevcut_kayit | agfundernews.com | kayıtlı, okunamıyor | AgFunderNews (besliyor: 47 bilgi, 0 açık veri) |
| The Packer | mevcut_kayit | thepacker.com | okunuyor | The Packer (besliyor: 4 bilgi, 0 açık veri) |
| Western Producer | mevcut_kayit | producer.com | kayıtlı, okunamıyor | Western Producer |
| RealAgriculture | mevcut_kayit | realagriculture.com | kayıtlı, okunamıyor | RealAgriculture (besliyor: 81 bilgi, 0 açık veri) |
| Globo Rural | mevcut_kayit | globorural.globo.com | kayıtlı, okunamıyor | Globo Rural (besliyor: 127 bilgi, 0 açık veri) |
| Canal Rural | mevcut_kayit | canalrural.com.br | okunuyor | Canal Rural (besliyor: 172 bilgi, 0 açık veri) |
| Notícias Agrícolas | mevcut_kayit | noticiasagricolas.com.br | kayıtlı, okunamıyor | Notícias Agrícolas |
| Infocampo | mevcut_kayit | infocampo.com.ar | okunuyor | Infocampo (besliyor: 178 bilgi, 0 açık veri) |
| Agrofy News | mevcut_kayit | news.agrofy.com.ar | okunuyor | Agrofy News (besliyor: 89 bilgi, 0 açık veri) |
| Farmers Weekly | mevcut_kayit | fwi.co.uk | kayıtlı, okunamıyor | Farmers Weekly |
| Agriland | mevcut_kayit | agriland.ie | okunuyor | Agriland (besliyor: 163 bilgi, 0 açık veri) |
| Dairy Global | mevcut_kayit | foodagribusiness.world | kayıtlı, okunamıyor | Dairy Global (besliyor: 7 bilgi, 0 açık veri) |
| All About Feed | mevcut_kayit | foodagribusiness.world | kayıtlı, okunamıyor | All About Feed (besliyor: 7 bilgi, 0 açık veri) |
| Future Farming | mevcut_kayit | futurefarming.com | okunuyor | Future Farming (besliyor: 36 bilgi, 0 açık veri) |
| Profi | mevcut_kayit | profi.co.uk | okunuyor | Profi (besliyor: 21 bilgi, 0 açık veri) |
| Agrarheute | mevcut_kayit | agrarheute.com | okunuyor | Agrarheute (besliyor: 113 bilgi, 0 açık veri) |
| Réussir | mevcut_kayit | reussir.fr | okunuyor | Réussir (besliyor: 146 bilgi, 0 açık veri) |
| Terre-net | mevcut_kayit | terre-net.fr | okunuyor | Terre-net (besliyor: 74 bilgi, 0 açık veri) |
| Nieuwe Oogst | mevcut_kayit | nieuweoogst.nl | okunuyor | Nieuwe Oogst (besliyor: 103 bilgi, 0 açık veri) |
| Agrodigital | mevcut_kayit | agrodigital.com | okunuyor | Agrodigital (besliyor: 11 bilgi, 0 açık veri) |
| Agronotizie | mevcut_kayit | agronotizie.imagelinenetwork.com | kayıtlı, okunamıyor | Agronotizie |
| The Hindu BusinessLine | mevcut_kayit | thehindubusinessline.com | okunuyor | The Hindu BusinessLine (besliyor: 653 bilgi, 0 açık veri) |
| Farmers Weekly South Africa | mevcut_kayit | farmersweekly.co.za | okunuyor | Farmers Weekly South Africa (besliyor: 54 bilgi, 0 açık veri) |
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
| Hortgro | mevcut_kayit | hortgro.co.za | okunuyor | Hortgro (besliyor: 11 bilgi, 0 açık veri) |
| Feedipedia | mevcut_kayit | feedipedia.org | okunuyor | Feedipedia (besliyor: 1 bilgi, 0 açık veri) |
| Dairy Herd | mevcut_kayit | dairyherd.com | okunuyor | Dairy Herd (besliyor: 6 bilgi, 0 açık veri) |
| Beef Magazine | mevcut_kayit | beefmagazine.com | okunuyor | Beef Magazine (besliyor: 77 bilgi, 0 açık veri) |
| Drovers | mevcut_kayit | drovers.com | okunuyor | Drovers (besliyor: 12 bilgi, 0 açık veri) |
| Brownfield Ag News | mevcut_kayit | brownfieldagnews.com | okunuyor | Brownfield Ag News |
| High Plains Journal | mevcut_kayit | hpj.com | okunuyor | High Plains Journal (besliyor: 53 bilgi, 0 açık veri) |
| Morning Ag Clips | mevcut_kayit | morningagclips.com | kayıtlı, okunamıyor | Morning Ag Clips (besliyor: 150 bilgi, 0 açık veri) |
| Boerderij | mevcut_kayit | boerderij.nl | okunuyor | Boerderij (besliyor: 121 bilgi, 0 açık veri) |
| agrarzeitung | mevcut_kayit | agrarzeitung.de | okunuyor | agrarzeitung (besliyor: 126 bilgi, 0 açık veri) |
| La France Agricole | mevcut_kayit | lafranceagricole.fr | okunuyor | La France Agricole (besliyor: 47 bilgi, 0 açık veri) |
| Web-agri | mevcut_kayit | web-agri.fr | okunuyor | Web-agri (besliyor: 53 bilgi, 0 açık veri) |
| Agri Mutuel | mevcut_kayit | agri-mutuel.com | okunuyor | Agri Mutuel (besliyor: 61 bilgi, 0 açık veri) |
| Agroinformación | mevcut_kayit | agroinformacion.com | okunuyor | Agroinformación (besliyor: 50 bilgi, 0 açık veri) |
| Agronews Castilla y León | mevcut_kayit | agronewscastillayleon.com | kayıtlı, okunamıyor | Agronews Castilla y León (besliyor: 10 bilgi, 0 açık veri) |
| Agropopular | mevcut_kayit | agropopular.com | okunuyor | Agropopular (besliyor: 46 bilgi, 0 açık veri) |
| Interempresas Agricultura | mevcut_kayit | interempresas.net | okunuyor | Interempresas Agricultura (besliyor: 6 bilgi, 0 açık veri) |
| Valencia Fruits | mevcut_kayit | valenciafruits.com | kayıtlı, okunamıyor | Valencia Fruits (besliyor: 37 bilgi, 0 açık veri) |
| Terra e Vita | mevcut_kayit | terraevita.edagricole.it | okunuyor | Terra e Vita (besliyor: 60 bilgi, 0 açık veri) |
| Ruminantia | mevcut_kayit | ruminantia.it | okunuyor | Ruminantia (besliyor: 46 bilgi, 0 açık veri) |
| Vida Rural | mevcut_kayit | vidarural.pt | okunuyor | Vida Rural (besliyor: 38 bilgi, 0 açık veri) |
| Agronews GR | mevcut_kayit | agronews.gr | okunuyor | Agronews GR (besliyor: 139 bilgi, 0 açık veri) |
| Top Agrar Polska | mevcut_kayit | topagrar.pl | okunuyor | Top Agrar Polska (besliyor: 123 bilgi, 0 açık veri) |
| Agropolska | mevcut_kayit | agropolska.pl | okunuyor | Agropolska (besliyor: 59 bilgi, 0 açık veri) |
| Agrolink | mevcut_kayit | agrolink.com.br | okunuyor | Agrolink (besliyor: 277 bilgi, 0 açık veri) |
| BeefPoint | mevcut_kayit | beefpoint.com.br | okunuyor | BeefPoint (besliyor: 23 bilgi, 0 açık veri) |
| Bichos de Campo | mevcut_kayit | bichosdecampo.com | okunuyor | Bichos de Campo (besliyor: 91 bilgi, 0 açık veri) |
| Clarín Rural | mevcut_kayit | clarin.com | okunuyor | Clarín Rural (besliyor: 4 bilgi, 0 açık veri) |
| Agroinvestor | mevcut_kayit | agroinvestor.ru | okunuyor | Agroinvestor (besliyor: 8 bilgi, 0 açık veri) |
