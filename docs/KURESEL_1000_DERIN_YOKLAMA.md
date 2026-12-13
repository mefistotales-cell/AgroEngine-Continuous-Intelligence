# Küresel 1000: okunmayan kaynakların derin yoklaması (13 Aralık 2026)

Bu belge Aşama 4 çalışmasının kaydıdır. `docs/KURESEL_1000_ENVANTER.md`'de okunmuyor görünen 354 hedef kaynak (157'sinin adresi yoktu) tek tek yoklandı. Yöntem:

1. Adresi olmayan kaynaklara kurumun resmî alan adı ya da veri setinin resmî sayfası yazıldı; erişim denemesinde sunucusu yanıt veren adresler `config/kuresel_1000.json`'a işlendi (105 adres). Veri setlerinde (ERA5, Sentinel, HydroBASINS vb.) üst kurumun alan adı yazılmadı; böylece kurumun haber akışı veri setini okunuyor göstermez.
2. Her adres için sırayla: üretim okuyucusu (`source_intake.read_once`: sayfa içi akış bağlantısı, haber site haritası), yaygın akış yolları (`/feed/`, `/rss.xml`, `/en/rss.xml`, `/news/rss.xml` vb. 21 yol; her biri ayrıca robots.txt ile denetlendi) ve WordPress yazı API'si (`/wp-json/wp/v2/posts`) denendi.
3. Bulunan her yol ikinci kez üretim okuyucusuyla okundu ve en yeni öğesinin tarihi kontrol edildi; bir yıldan eski, tarihsiz ya da tarihi güvenilmez akışlar eklenmedi.
4. Tarayıcı taklidi, kimlik bilgisi, ücretli katman ya da engel aşma yoktur. 403, 429 ve robots yasağı olduğu gibi raporlandı. Ajan adı üretimdekiyle aynıdır.

## Sonuç

- Kayda eklenen: 42 kaynak: 41 akış, wp-json ya da haber site haritası (Copernicus C3S ve Avrupa Patent Ofisi hedef listesine yeni kurum olarak eklendi) ve 1 NSF API kanalı. Ayrıntı ve kanıt her kaydın `access_note` alanındadır.
- Yeni API kanalı: `nsf_odul` (NSF Award Search; anahtarsız). Patent ve Ar-Ge kategorisinin ilk okunan kaynağı. Ödül fonlanan projedir; sonuç ya da çalışan teknoloji kanıtı değildir.
- UKRI Gateway to Research API'si (`gtr.ukri.org/gtr/api`; robots `/api` ve `/gtr-api`'yi yasaklar, `/gtr/api` serbest) editör isteğiyle ayrıca denendi: erişilebilir, ancak proje kayıtlarının tek tarihi toplu yükleme günü (3 Eylül 2026), başlangıç tarihi boş. Tarihli liste kurulamadığından kanal yazılmadı.
- Patent veri tabanları okunmaz: EPO OPS ve USPTO Open Data Portal anahtar ister (anahtar istenmez, kaydedilmez); The Lens robots.txt ile yapay zekâ ajanlarını yasaklar; Espacenet HTTP 403; Google Patents HTTP 503; WIPO PATENTSCOPE arama yolları robots ile yasak.
- AB piyasa gözlemevleri (süt, et, ürün, şeker, gübre) sayfaları HTTP 429/404 verdi; aynı fiyat serileri AB Tarım-Gıda Veri Portalı API'sinden `app.open_data piyasa` adımıyla (cuma) okunuyor (#412).

## Okunamayanlar ve nedeni

### Makine okunur tarihli liste yok (RSS/Atom, haber site haritası, wp-json yok) (160)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| ADSA | hayvancilik_yem | adsa.org |  |
| AEF | tarim_teknolojisi | aef-online.org |  |
| AFIA | hayvancilik_yem | afia.org |  |
| ASABE | tarim_teknolojisi | asabe.org |  |
| ASAS | hayvancilik_yem | asas.org |  |
| AgEcon Search | dergi | ageconsearch.umn.edu |  |
| AgGateway | tarim_teknolojisi | aggateway.org |  |
| AgriFutures Australia | ulusal_tarim_kurumu | agrifutures.com.au |  |
| Agricultural Marketing Resource Center | ulusal_tarim_kurumu | agmrc.org |  |
| Agritechnica | tarim_teknolojisi | agritechnica.com |  |
| American Farm Bureau Federation | uretici_kurulusu | fb.org |  |
| Asian Development Bank | uluslararasi_kurum | adb.org |  |
| Avrupa Komisyonu Tarım-Gıda Veri Portalı | ekonomi_piyasa | agridata.ec.europa.eu |  |
| B3 Brasil | ekonomi_piyasa | b3.com.br |  |
| CHELSA | iklim_toprak_su | chelsa-climate.org |  |
| CORDIS | patent_arge | cordis.europa.eu |  |
| CORE | dergi | core.ac.uk |  |
| Coldiretti | uretici_kurulusu | coldiretti.it |  |
| Community Plant Variety Office | uluslararasi_kurum | cpvo.europa.eu |  |
| Copa-Cogeca | uretici_kurulusu | copa-cogeca.eu |  |
| Copernicus Climate Data Store | iklim_toprak_su | cds.climate.copernicus.eu |  |
| Dairy Reporter | haber_sektorel | dairyreporter.com |  |
| Deutscher Bauernverband | uretici_kurulusu | bauernverband.de |  |
| Dryad | dergi | datadryad.org |  |
| Dynamic World | iklim_toprak_su | dynamicworld.app |  |
| E-OBS | iklim_toprak_su | surfobs.climate.copernicus.eu |  |
| EBRD | uluslararasi_kurum | ebrd.com |  |
| EDGAR | iklim_toprak_su | edgar.jrc.ec.europa.eu |  |
| EPPO Global Database | uluslararasi_kurum | gd.eppo.int |  |
| ESA WorldCover | iklim_toprak_su | esa-worldcover.org |  |
| European Investment Bank | uluslararasi_kurum | eib.org |  |
| FAO AQUASTAT | iklim_toprak_su | fao.org/aquastat |  |
| FAO AquaCrop | iklim_toprak_su | fao.org/aquacrop |  |
| FAO DAD-IS | hayvancilik_yem | fao.org/dad-is |  |
| FAO EMPRES-i+ | hayvancilik_yem | empres-i.apps.fao.org |  |
| FAO FPMA | ekonomi_piyasa | fao.org/giews/food-prices |  |
| FAO FishStat | hayvancilik_yem | fao.org/fishery/en/fishstat |  |
| FAO Fisheries and Aquaculture | hayvancilik_yem | fao.org/fishery |  |
| FAO Food Loss and Waste Database | uluslararasi_kurum | fao.org/platform-food-loss-waste |  |
| FAO GIEWS | ekonomi_piyasa | fao.org/giews |  |
| FAO INFOODS | uluslararasi_kurum | fao.org/infoods |  |
| FAO WIEWS | arastirma_enstitusu | fao.org/wiews |  |
| FAO WaPOR | iklim_toprak_su | fao.org/in-action/remote-sensing-for-water-productivity |  |
| FEWS NET | ekonomi_piyasa | fews.net |  |
| FINBIN | ekonomi_piyasa | finbin.umn.edu |  |
| Farm Credit Canada | ekonomi_piyasa | fcc-fac.ca |  |
| Federated Farmers New Zealand | uretici_kurulusu | fedfarm.org.nz |  |
| Figshare | dergi | figshare.com |  |
| GEOGLAM Crop Monitor | iklim_toprak_su | cropmonitor.org |  |
| GRACE ve GRACE-FO | iklim_toprak_su | gracefo.jpl.nasa.gov |  |
| GRIN-Global | arastirma_enstitusu | grin-global.org |  |
| GTAP | ekonomi_piyasa | gtap.agecon.purdue.edu |  |
| Ghana CSIR | arastirma_enstitusu | csir.org.gh |  |
| Global Dairy Trade | ekonomi_piyasa | globaldairytrade.info |  |
| Global Methane Initiative | uluslararasi_kurum | globalmethane.org |  |
| Global Research Alliance on Agricultural Greenhouse Gases | arastirma_enstitusu | globalresearchalliance.org |  |
| Global Soil Partnership | iklim_toprak_su | fao.org/global-soil-partnership |  |
| Google Patents | patent_arge | patents.google.com |  |
| Gramene | arastirma_enstitusu | gramene.org |  |
| Green Climate Fund | uluslararasi_kurum | greenclimate.fund |  |
| HRAC | uretici_kurulusu | hracglobal.com |  |
| HWSD | iklim_toprak_su | gaez.fao.org |  |
| Harvard Dataverse | dergi | dataverse.harvard.edu |  |
| Horizon Europe proje sonuçları | patent_arge | cordis.europa.eu |  |
| Hort Innovation | ulusal_tarim_kurumu | horticulture.com.au |  |
| HydroBASINS | iklim_toprak_su | hydrosheds.org |  |
| HydroSHEDS | iklim_toprak_su | hydrosheds.org |  |
| ICID | iklim_toprak_su | icid.org |  |
| ICPAC | uluslararasi_kurum | icpac.net |  |
| IEEE Xplore | tarim_teknolojisi | ieeexplore.ieee.org |  |
| IFA veri platformları | iklim_toprak_su | ifastat.org |  |
| IFIF | hayvancilik_yem | ifif.org |  |
| ISRIC | iklim_toprak_su | isric.org |  |
| Institute of Food Technologists | tarim_teknolojisi | ift.org |  |
| Inter-American Development Bank | uluslararasi_kurum | iadb.org |  |
| Interbull | hayvancilik_yem | interbull.org |  |
| International Grains Council | uluslararasi_kurum | igc.int |  |
| International Maritime Organization | uluslararasi_kurum | imo.org |  |
| International Society for Mushroom Science | hayvancilik_yem | isms.biz |  |
| International Sugar Organization | uluslararasi_kurum | isosugar.org |  |
| Microsoft Planetary Computer | iklim_toprak_su | planetarycomputer.microsoft.com |  |
| MycoKey | hayvancilik_yem | mycokey.eu |  |
| NASA Giovanni | iklim_toprak_su | giovanni.gsfc.nasa.gov |  |
| NASA POWER | iklim_toprak_su | power.larc.nasa.gov |  |
| NCBI BioProject | dergi | ncbi.nlm.nih.gov/bioproject |  |
| NCBI Sequence Read Archive | dergi | ncbi.nlm.nih.gov/sra |  |
| NCDEX | ekonomi_piyasa | ncdex.com |  |
| NOAA Fisheries | hayvancilik_yem | fisheries.noaa.gov |  |
| National Cattlemen's Beef Association | uretici_kurulusu | ncba.org |  |
| National Corn Growers Association | uretici_kurulusu | ncga.com |  |
| National Farmers Union UK | uretici_kurulusu | nfuonline.com |  |
| New Zealand Ministry for Primary Industries | ulusal_tarim_kurumu | mpi.govt.nz |  |
| NorFor | hayvancilik_yem | norfor.info |  |
| Nutrien agronomi | iklim_toprak_su | nutrien.com |  |
| OSF | dergi | osf.io |  |
| OpenAIRE | dergi | explore.openaire.eu |  |
| OpenAg Data Alliance | tarim_teknolojisi | openag.io |  |
| OpenLandMap | iklim_toprak_su | openlandmap.org |  |
| OpenTEAM | tarim_teknolojisi | openteam.community |  |
| PlantVillage | arastirma_enstitusu | plantvillage.psu.edu |  |
| PubMed | dergi | pubmed.ncbi.nlm.nih.gov |  |
| RASFF | uluslararasi_kurum | webgate.ec.europa.eu/rasff-window |  |
| RCMRD | uluslararasi_kurum | rcmrd.org |  |
| ROS | tarim_teknolojisi | ros.org |  |
| ROS Agriculture | tarim_teknolojisi | rosagriculture.org |  |
| Rice SNP-Seek | arastirma_enstitusu | snp-seek.irri.org |  |
| SEARCA | arastirma_enstitusu | searca.org |  |
| SMAP | iklim_toprak_su | smap.jpl.nasa.gov |  |
| Semantic Scholar | dergi | semanticscholar.org |  |
| Sentinel-1 | iklim_toprak_su | sentinels.copernicus.eu |  |
| Sentinel-2 | iklim_toprak_su | sentinels.copernicus.eu |  |
| Sentinel-3 | iklim_toprak_su | sentinels.copernicus.eu |  |
| SoilGrids | iklim_toprak_su | soilgrids.org |  |
| Source Cooperative | iklim_toprak_su | source.coop |  |
| Stats NZ | ulusal_tarim_kurumu | stats.govt.nz |  |
| TerraClimate | iklim_toprak_su | climatologylab.org |  |
| The Lens | patent_arge | lens.org |  |
| Tunisia IRESA | arastirma_enstitusu | iresa.agrinet.tn |  |
| UC IPM | universite | ipm.ucanr.edu |  |
| UK Met Office | iklim_toprak_su | metoffice.gov.uk |  |
| UKRI Gateway to Research | patent_arge | gtr.ukri.org |  |
| UN Statistics | uluslararasi_kurum | unstats.un.org |  |
| UNCTAD | uluslararasi_kurum | unctad.org |  |
| UNEP | uluslararasi_kurum | unep.org |  |
| UPOV | uluslararasi_kurum | upov.int |  |
| US EIA | ulusal_tarim_kurumu | eia.gov |  |
| USDA ARMS | ekonomi_piyasa | ers.usda.gov/data-products/arms-farm-financial-and-crop-production-practices |  |
| USDA Ag Data Commons | ulusal_tarim_kurumu | agdatacommons.nal.usda.gov |  |
| USDA Commodity Costs and Returns | ekonomi_piyasa | ers.usda.gov/data-products/commodity-costs-and-returns |  |
| USDA FoodData Central | hayvancilik_yem | fdc.nal.usda.gov |  |
| USDA GATS | ekonomi_piyasa | apps.fas.usda.gov/gats |  |
| USDA NIFA proje arşivleri | patent_arge | portal.nifa.usda.gov |  |
| USDA National Agricultural Library | ulusal_tarim_kurumu | nal.usda.gov |  |
| USDA National Plant Germplasm System | arastirma_enstitusu | npgsweb.ars-grin.gov |  |
| USDA PSD | ekonomi_piyasa | apps.fas.usda.gov/psdonline |  |
| USDA Web Soil Survey | iklim_toprak_su | websoilsurvey.nrcs.usda.gov |  |
| USPTO Open Data Portal | patent_arge | data.uspto.gov |  |
| Unpaywall | dergi | unpaywall.org |  |
| VIIRS | iklim_toprak_su | ncc.nesdis.noaa.gov/VIIRS |  |
| WAHIS | hayvancilik_yem | wahis.woah.org |  |
| WFP | uluslararasi_kurum | wfp.org |  |
| WFP VAM | ekonomi_piyasa | dataviz.vam.wfp.org |  |
| WIPO PATENTSCOPE | patent_arge | patentscope.wipo.int |  |
| WMO | iklim_toprak_su | wmo.int |  |
| WOAH | hayvancilik_yem | woah.org |  |
| WRI Aqueduct | iklim_toprak_su | wri.org/aqueduct |  |
| WTO | uluslararasi_kurum | wto.org |  |
| WTO Stats | ekonomi_piyasa | stats.wto.org |  |
| WoSIS | iklim_toprak_su | isric.org/explore/wosis |  |
| World Agri-Tech Innovation Summit | tarim_teknolojisi | worldagritechusa.com |  |
| World Aquaculture Society | hayvancilik_yem | was.org |  |
| World Bank Commodity Markets | ekonomi_piyasa | worldbank.org/en/research/commodity-markets |  |
| World Bank Logistics Performance Index | ekonomi_piyasa | lpi.worldbank.org |  |
| World Grain | haber_sektorel | world-grain.com |  |
| WorldClim | iklim_toprak_su | worldclim.org |  |
| Yara agronomi yayınları | iklim_toprak_su | yara.com |  |
| Zenodo | dergi | zenodo.org |  |
| arXiv | dergi | arxiv.org |  |
| farmOS | tarim_teknolojisi | farmos.org |  |
| iNaturalist | arastirma_enstitusu | inaturalist.org |  |

### robots.txt yasak ya da okunamıyor (47)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| ARVALIS | arastirma_enstitusu | arvalis.fr | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| ASRIS | iklim_toprak_su | asris.csiro.au | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| AU-IBAR | uluslararasi_kurum | au-ibar.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| AgOpenGPS | tarim_teknolojisi | agopengps.discourse.group | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| Australian Bureau of Meteorology | iklim_toprak_su | bom.gov.au | robots disallows homepage: robots.txt yerine HTML sayfası (engel/giriş sayfası) |
| BASE | dergi | base-search.net | robots disallows homepage: robots.txt yerine HTML sayfası (engel/giriş sayfası) |
| COLOSS | hayvancilik_yem | coloss.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| CVB Feed Tables | hayvancilik_yem | cvbdiervoeding.nl | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| DWD Climate Data Center | iklim_toprak_su | dwd.de | robots disallows homepage: robots.txt okundu |
| Dalian Commodity Exchange | ekonomi_piyasa | dce.com.cn | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| ECA&D | iklim_toprak_su | ecad.eu | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| FRAC | uretici_kurulusu | frac.info | robots disallows homepage: erişilemez (bağlantı yok: SSLError: [SSL: TLSV1_ALERT |
| GPCC | iklim_toprak_su | dwd.de/EN/ourservices/gpcc | robots disallows homepage: robots.txt okundu |
| Genesys PGR | arastirma_enstitusu | genesys-pgr.org | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| Global Carbon Project | iklim_toprak_su | globalcarbonproject.org | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| GlobalSoilMap | iklim_toprak_su | globalsoilmap.net | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| GrainGenes | arastirma_enstitusu | wheat.pw.usda.gov | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| IFDC | iklim_toprak_su | ifdc.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| INIA Peru | arastirma_enstitusu | gob.pe/inia | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| INIA Venezuela | arastirma_enstitusu | inia.gob.ve | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| INIA-CSIC | arastirma_enstitusu | inia.es | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| INIAP Ecuador | arastirma_enstitusu | iniap.gob.ec | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| IPNI arşivi | iklim_toprak_su | ipni.net | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| IPTA Paraguay | arastirma_enstitusu | ipta.gov.py | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| International Organisation of Vine and Wine | uluslararasi_kurum | oiv.int | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| International Poultry Council | hayvancilik_yem | internationalpoultrycouncil.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| JMA | iklim_toprak_su | jma.go.jp | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| Julius Kühn Institute | arastirma_enstitusu | julius-kuehn.de | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| Landsat | iklim_toprak_su | usgs.gov/landsat-missions | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| MODIS | iklim_toprak_su | modis.gsfc.nasa.gov | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| NAHLN | hayvancilik_yem | aphis.usda.gov/labs/nahln | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| NAHMS | hayvancilik_yem | aphis.usda.gov/livestock-poultry-disease/nahms | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| NREL | ulusal_tarim_kurumu | nrel.gov | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| Purdue Center for Commercial Agriculture | ekonomi_piyasa | ag.purdue.edu/commercialag | robots disallows homepage: erişilemez (bağlantı yok: RemoteDisconnected: Remote  |
| RePEc | dergi | repec.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetError: [Errn |
| SEGES Innovation | arastirma_enstitusu | segesinnovation.dk | robots disallows homepage: robots.txt okundu |
| SENASA Peru | ulusal_tarim_kurumu | gob.pe/senasa | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| SIMA | tarim_teknolojisi | simaonline.com | robots disallows homepage: erişilemez (HTTP Error 522) |
| Sol Genomics Network | arastirma_enstitusu | solgenomics.net | robots disallows homepage: erişilemez (bağlantı yok: TimeoutError: The read oper |
| USDA APHIS | ulusal_tarim_kurumu | aphis.usda.gov | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| USDA FSIS | ulusal_tarim_kurumu | fsis.usda.gov | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| USDA Grain Transportation Report | ekonomi_piyasa | ams.usda.gov/services/transportation-analysis/gtr | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificationError: [ |
| USDA NIFA | ulusal_tarim_kurumu | nifa.usda.gov | robots disallows homepage: erişilemez (bağlantı yok: TimeoutError: The read oper |
| USGS EarthExplorer | iklim_toprak_su | earthexplorer.usgs.gov | robots disallows homepage: erişilemez (HTTP Error 500) |
| USGS Mineral Commodity Summaries | iklim_toprak_su | usgs.gov/centers/national-minerals-information-center | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| University of São Paulo ESALQ | universite | esalq.usp.br | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |
| Zhengzhou Commodity Exchange | ekonomi_piyasa | czce.com.cn | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel connection  |

### HTTP 403: sunucu otomatik istemciyi reddediyor (aşılmadı) (44)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| African Development Bank | uluslararasi_kurum | afdb.org | HTTP Error 403: Forbidden |
| Agri-TechE | haber_sektorel | agri-tech-e.co.uk | HTTP Error 403: Forbidden |
| Agriculture Victoria | ulusal_tarim_kurumu | agriculture.vic.gov.au | HTTP Error 403: Forbidden |
| Alliance of Bioversity International and CIAT | arastirma_enstitusu | alliancebioversityciat.org | HTTP Error 403: Forbidden |
| CABI Digital Library | arastirma_enstitusu | cabidigitallibrary.org | HTTP Error 403: Forbidden |
| CABI PlantwisePlus Knowledge Bank | arastirma_enstitusu | plantwiseplusknowledgebank.org | HTTP Error 403: Forbidden |
| CME Group | ekonomi_piyasa | cmegroup.com | HTTP Error 403: Forbidden |
| CMIP6 | iklim_toprak_su | wcrp-cmip.org | HTTP Error 403: Forbidden |
| Cooperative Extension | ulusal_tarim_kurumu | extension.org | HTTP Error 403: Forbidden |
| Espacenet | patent_arge | worldwide.espacenet.com | HTTP Error 403: Forbidden |
| Eureka Network | patent_arge | eurekanetwork.org | HTTP Error 403: Forbidden |
| Europe PMC | dergi | europepmc.org | HTTP Error 403: Forbidden |
| FNSEA | uretici_kurulusu | fnsea.fr | HTTP Error 403: Forbidden |
| Food Dive | haber_sektorel | fooddive.com | HTTP Error 403: Forbidden |
| GBIF | arastirma_enstitusu | gbif.org | HTTP Error 403: Forbidden |
| GRDC | ulusal_tarim_kurumu | grdc.com.au | HTTP Error 403: Forbidden |
| ICL Growing Solutions | iklim_toprak_su | icl-growingsolutions.com | HTTP Error 403: Forbidden |
| IEA | uluslararasi_kurum | iea.org | HTTP Error 403: Forbidden |
| IFAD | uluslararasi_kurum | ifad.org | HTTP Error 403: Forbidden |
| ILOSTAT | uluslararasi_kurum | ilostat.ilo.org | HTTP Error 403: Forbidden |
| IMF | uluslararasi_kurum | imf.org | HTTP Error 403: Forbidden |
| IMF Primary Commodity Prices | ekonomi_piyasa | imf.org/en/research/commodity-prices | HTTP Error 403: Forbidden |
| IPCC Emission Factor Database | iklim_toprak_su | ipcc-nggip.iges.or.jp/EFDB | HTTP Error 403: Forbidden |
| IRENA | uluslararasi_kurum | irena.org | HTTP Error 403: Forbidden |
| ISO tarım makineleri standartları | tarim_teknolojisi | iso.org/committee/46448.html | HTTP Error 403: Forbidden |
| ITC Trade Map | ekonomi_piyasa | trademap.org | HTTP Error 403: Forbidden |
| International Biochar Initiative | iklim_toprak_su | biochar-international.org | HTTP Error 403: Forbidden |
| International Dairy Federation | hayvancilik_yem | fil-idf.org | HTTP Error 403: Forbidden |
| JSE Commodity Derivatives | ekonomi_piyasa | jse.co.za | HTTP Error 403: Forbidden |
| MaizeGDB | arastirma_enstitusu | maizegdb.org | HTTP Error 403: Forbidden |
| NASA Earthdata | iklim_toprak_su | earthdata.nasa.gov | HTTP Error 403: Forbidden |
| NASEM hayvan besleme | hayvancilik_yem | nationalacademies.org | HTTP Error 403: Forbidden |
| National Cooperative Soil Survey | iklim_toprak_su | nrcs.usda.gov/resources/guides-and-instructions/national-cooperative-soil-survey-ncss | HTTP Error 403: Forbidden |
| OECD | uluslararasi_kurum | oecd.org | HTTP Error 403: Forbidden |
| OECD Seed Schemes | uluslararasi_kurum | oecd.org/en/topics/seeds.html | HTTP Error 403: Forbidden |
| OECD-FAO Agricultural Outlook | ekonomi_piyasa | agri-outlook.org | HTTP Error 403: Forbidden |
| PlantDoc | arastirma_enstitusu | github.com/pratikkayal/PlantDoc-Dataset | HTTP Error 403: Forbidden |
| Queensland Department of Primary Industries | ulusal_tarim_kurumu | dpi.qld.gov.au | HTTP Error 403: Forbidden |
| TAIR | arastirma_enstitusu | arabidopsis.org | HTTP Error 403: Forbidden |
| UC Davis Cost Studies | ekonomi_piyasa | coststudies.ucdavis.edu | HTTP Error 403: Forbidden |
| UNDP | uluslararasi_kurum | undp.org | HTTP Error 403: Forbidden |
| UNIDO | uluslararasi_kurum | unido.org | HTTP Error 403: Forbidden |
| USDA NRCS | ulusal_tarim_kurumu | nrcs.usda.gov | HTTP Error 403: Forbidden |
| bioRxiv | dergi | biorxiv.org | HTTP Error 403: Forbidden |

### Başka alan adına yönleniyor (onaysız yayıncı) (16)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| Bee Informed Partnership | hayvancilik_yem | beeinformed.org | Redirect outside approved publisher: https://web.archive.org/web/20240101080040/ |
| CNCPS | hayvancilik_yem | cncps.cornell.edu | Redirect outside approved publisher: https://blogs.cornell.edu/cncps/ |
| CRU TS | iklim_toprak_su | crudata.uea.ac.uk | Redirect outside approved publisher: https://www.uea.ac.uk/web/groups-and-centre |
| Codex Alimentarius | uluslararasi_kurum | fao.org/fao-who-codexalimentarius | Redirect outside approved publisher: https://codex.fao.org/ |
| EUMOFA | hayvancilik_yem | eumofa.eu | Redirect outside approved publisher: https://fishery-aquaculture-market-observat |
| Ensembl Plants | arastirma_enstitusu | plants.ensembl.org | Redirect outside approved publisher: https://www.ensembl.org/ |
| FeedNavigator | haber_sektorel | feednavigator.com | Redirect outside approved publisher: https://www.agnavigator.com/ |
| GEOGLAM | iklim_toprak_su | earthobservations.org/geoglam | Redirect outside approved publisher: https://geoglam.org/ |
| Global Runoff Data Centre | iklim_toprak_su | bafg.de/GRDC | Redirect outside approved publisher: https://grdc.bafg.de/ |
| Global Water Partnership | iklim_toprak_su | gwp.org | Redirect outside approved publisher: https://gwpo-gwp.org/ |
| International Egg Commission | hayvancilik_yem | internationalegg.com | Redirect outside approved publisher: https://www.worldeggorganisation.com/ |
| NAL AGRICOLA | dergi | agricola.nal.usda.gov | Redirect outside approved publisher: https://www.nal.usda.gov/agricola |
| Open Food Facts | arastirma_enstitusu | openfoodfacts.org | Redirect outside approved publisher: https://world.openfoodfacts.org/ |
| Pig Progress | haber_sektorel | pigprogress.net | Redirect outside approved publisher: https://www.foodagribusiness.world/pigs |
| Poultry World | haber_sektorel | poultryworld.net | Redirect outside approved publisher: https://www.foodagribusiness.world/poultry |
| UN Comtrade | uluslararasi_kurum | comtradeplus.un.org | Redirect outside approved publisher: https://comtrade.un.org/ |

### Akış bulundu, eklenmedi (ölü ya da güvenilmez) (17)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| AgriFood Lithuania | arastirma_enstitusu | agrifood.lt | akış (/feed/) çalışıyor, başlıklar Litvanca; sınıflandırıcı ve araştırma ağı terimlerinde Litvanca yok, doğru işlenemez |
| ACTA | arastirma_enstitusu | acta.asso.fr | akış ikinci okumada HTTP 415 |
| Aquaculture Stewardship Council | hayvancilik_yem | asc-aqua.org | akış ikinci okumada HTTP 415 |
| Cotton Research and Development Corporation | ulusal_tarim_kurumu | crdc.com.au | akış ikinci okumada HTTP 415 |
| EIP-AGRI | patent_arge | eu-cap-network.ec.europa.eu | 2023'ten beri EU CAP Network içinde; ayrı akışı yok |
| EU CAP Network | patent_arge | eu-cap-network.ec.europa.eu | /rss.xml_en akışı tanımlı ama boş (öğe yok) |
| Enterprise Europe Network | patent_arge | een.ec.europa.eu | akışın en yeni öğesi Eylül 2022 |
| Euronext | ekonomi_piyasa | euronext.com | akış tarih biçimi (10/12/2026) gün/ay belirsiz; okuyucu tarihi çözmüyor |
| FAPRI Missouri | ekonomi_piyasa | fapri.missouri.edu | akışın en yeni öğesi Kasım 2025 |
| FEDNA | hayvancilik_yem | fundacionfedna.org | akışın en yeni öğesi Kasım 2010 |
| Feedtables (INRAE-CIRAD-AFZ) | hayvancilik_yem | feedtables.com | akışın en yeni öğesi Ağustos 2015 |
| IICA | uluslararasi_kurum | iica.int | wp-json'un en yeni yazısı Ekim 2019 (site artık WordPress yazısı yayımlamıyor) |
| International Meat Secretariat | hayvancilik_yem | meat-ims.org | akışın en yeni öğesi Temmuz 2024 |
| Mosaic agronomi | iklim_toprak_su | cropnutrition.com | akışta tarihli öğe yok |
| SoyBase | arastirma_enstitusu | soybase.org | akışta gelecek tarihli öğeler (2027); tarih güvenilmez |
| UNCTADstat | ekonomi_piyasa | unctadstat.unctad.org | akışın en yeni öğesi Ekim 2024 |
| Vietnam Academy of Agricultural Sciences | arastirma_enstitusu | vaas.vn | akış ikinci okumada HTTP 415 |

### Üst kurumun genel akışı (bu kaynağa özgü değil, sayılmadı) (13)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| AgERA5 | iklim_toprak_su | climate.copernicus.eu | https://climate.copernicus.eu/rss.xml |
| CGIAR proje veri tabanları | patent_arge | cgiar.org | https://cgiar.org/rss.xml |
| CHIRTS | iklim_toprak_su | chc.ucsb.edu/data/chirts | https://chc.ucsb.edu/feed/ |
| EFSA Animal Health and Welfare | hayvancilik_yem | efsa.europa.eu/en/topics/topic/animal-health | https://efsa.europa.eu/news/feed/ |
| EFSA Plant Health | uluslararasi_kurum | efsa.europa.eu/en/topics/topic/plant-health | https://efsa.europa.eu/news/feed/ |
| EPO Open Patent Services | patent_arge | epo.org/en/searching-for-patents/data/web-services/ops | https://epo.org/rss.xml |
| ERA5 | iklim_toprak_su | climate.copernicus.eu | https://climate.copernicus.eu/rss.xml |
| ERA5-Land | iklim_toprak_su | climate.copernicus.eu | https://climate.copernicus.eu/rss.xml |
| EuroFIR | arastirma_enstitusu | eurofir.org | bulunan yol (/not-a-member-yet/feed/) bir sayfanın yorum akışı; kurum haber akışı değil |
| GHCN-Daily | iklim_toprak_su | ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily | https://ncei.noaa.gov/feed/ |
| IARW | ekonomi_piyasa | gcca.org | https://www.gcca.org/feed/ |
| LUCAS Soil | iklim_toprak_su | esdac.jrc.ec.europa.eu/projects/lucas | https://esdac.jrc.ec.europa.eu/rss.xml |
| SENASA Argentina | ulusal_tarim_kurumu | argentina.gob.ar/senasa | https://argentina.gob.ar/rss.xml |

### HTTP 429: hız sınırı (yeniden denendi, aşılmadı) (8)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| EU Crops Market Observatory | ekonomi_piyasa | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/crops_en |  |
| EU FADN/FSDN | ekonomi_piyasa | agriculture.ec.europa.eu/data-and-analysis/farm-structures-and-economics/fsdn_en |  |
| EU Fertiliser Market Observatory | ekonomi_piyasa | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/fertilisers_en | HTTP Error 429: Too Many Requests |
| EU Meat Market Observatory | ekonomi_piyasa | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/meat_en | HTTP Error 429: Too Many Requests |
| EU Milk Market Observatory | ekonomi_piyasa | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/milk_en |  |
| EU Sugar Market Observatory | ekonomi_piyasa | agriculture.ec.europa.eu/data-and-analysis/markets/overviews/market-observatories/sugar_en |  |
| JRC MARS | iklim_toprak_su | joint-research-centre.ec.europa.eu/monitoring-agricultural-resources-mars_en |  |
| Joint Research Centre | arastirma_enstitusu | joint-research-centre.ec.europa.eu |  |

### Adres yolu bulunamadı (404) (6)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| Eurostat COMEXT | ekonomi_piyasa | ec.europa.eu/eurostat/comext | HTTP Error 404: Not Found |
| FAO CROPWAT | iklim_toprak_su | fao.org/land-water/databases-and-software/cropwat | HTTP Error 404: Not Found |
| FAO Desert Locust Information Service | uluslararasi_kurum | fao.org/locusts | HTTP Error 404: Not Found |
| FAO tarımsal depolama yayınları | ekonomi_piyasa | fao.org/inpho | HTTP Error 404: Not Found |
| FDA Food | ulusal_tarim_kurumu | fda.gov/food | HTTP Error 404: Not Found |
| USDA Agricultural Baseline | ekonomi_piyasa | ers.usda.gov/topics/farm-economy/agricultural-baseline-projections | HTTP Error 404: Not Found |

### Bağlantı/diğer hata (3)

| Kaynak | Kategori | Adres | Not |
|---|---|---|---|
| EURISCO | arastirma_enstitusu | eurisco.ipk-gatersleben.de | HTTP Error 302: The HTTP server returned a redirect error that would lead to an  |
| FIRA | tarim_teknolojisi | fira-usa.com | <urlopen error [Errno 104] Connection reset by peer> |
| UNESCO WWAP | iklim_toprak_su | unesco.org/en/wwap | Remote end closed connection without response |

## İkinci tur (13 Aralık 2026, editör isteği: "okuyamadığını tekrar denedin mi, çare aradın mı")

İlk turda okunamayan kaynaklara üç ek çare uygulandı:

1. **OpenAlex kurum kanalı** (`openalex_kurum`, üniversitelerde kullanılan yol): akış ve liste sayfası olmayan 70 kurum OpenAlex'te arandı; OpenAlex kaydının ana sayfası hedef listesindeki alan adıyla eşleşen ve son 30 günde tarım alanında makalesi olan 7 kurum eklendi: WFP, Asian Development Bank, Vietnam Academy of Agricultural Sciences, Agriculture Victoria, Queensland DPI, IFDC, NOAA Fisheries. USDA APHIS eklenmedi: OpenAlex kaydı yalnız bir alt birim (National Wildlife Research Center).
2. **Liste sayfası okuyucusu** (`liste_url` + `liste_deseni`, `app.liste_okuyucu`): akışı olmayan 149 kaynağın ana sayfasındaki haber/basın listesi bağlantılarından makale yolu deseni çıkarıldı ve liste okuyucusuyla (açık yayın tarihi zorunlu; tarih tahmin edilmez) denendi. 15 eşleşme elle incelendi; 7'si eklendi: UNCTAD, UNEP, Green Climate Fund (üçü agri_only), Global Dairy Trade, CPVO, Institute of Food Technologists, American Farm Bureau Federation. Reddedilenler: WFP, NCDEX, Deutscher Bauernverband, Agritechnica (desen makale değil bölüm/ifşa/fuar sayfası), GHCN-Daily, EFSA hayvan sağlığı, EPO OPS (üst kurumun listesi; kurum zaten akışla okunuyor), Euronext (tarımla ilgisi yok denecek kadar az).
3. **robots nedenleri ayrıştırıldı:** ilk turda "robots.txt yasak ya da okunamıyor" görünen 47 adresin yalnız 5'ünde gerçek yasak ya da robots yerine engel sayfası var (base-search.net, bom.gov.au, dwd.de, dwd.de/EN/ourservices/gpcc, segesinnovation.dk). Kalan 42 adreste robots.txt'ye bu bulut makinesinden ulaşılamadı (vekil sunucu 502, SSL sertifika doğrulama, bağlantı sıfırlama, zaman aşımı). RFC 9309 gereği erişilemeyen robots "tümü yasak" sayılır; bu bir yasak değil, bu makinenin ağ sorunudur. Bu kaynaklar ve 403 verenlerin bir kısmı sunucudan açılabilir: sunucudaki kaynak keşfi (`app.kaynak_kesfi`) ile ayrı PR'da denenecek.

Bulut makinesinden ulaşılamayanlar: ag.purdue.edu/commercialag, agopengps.discourse.group, ams.usda.gov/services/transportation-analysis/gtr, aphis.usda.gov, aphis.usda.gov/labs/nahln, aphis.usda.gov/livestock-poultry-disease/nahms, arvalis.fr, asris.csiro.au, au-ibar.org, coloss.org, cvbdiervoeding.nl, czce.com.cn, dce.com.cn, earthexplorer.usgs.gov, ecad.eu, esalq.usp.br, frac.info, fsis.usda.gov, genesys-pgr.org, globalcarbonproject.org, globalsoilmap.net, gob.pe/inia, gob.pe/senasa, ifdc.org, inia.es, inia.gob.ve, iniap.gob.ec, internationalpoultrycouncil.org, ipni.net, ipta.gov.py, jma.go.jp, julius-kuehn.de, modis.gsfc.nasa.gov, nifa.usda.gov, nrel.gov, oiv.int, repec.org, simaonline.com, solgenomics.net, usgs.gov/centers/national-minerals-information-center, usgs.gov/landsat-missions, wheat.pw.usda.gov.

## Üçüncü tur: zayıf kategorilere yeni adaylar (13 Aralık 2026)

Editör notu: Ar-Ge, tarım teknolojisi, üretici kuruluşları, iklim-toprak-su ve uluslararası kurumlar zayıf kaldı. Talimat listesindeki bu kategorilerin adaylarının çoğu veri setidir (haber yayımlamaz); bu yüzden her kategoriye gerçek yayın yapan 166 yeni aday kurum eklenip aynı yöntemle (üretim okuyucusu, robots izinli 21 akış yolu, wp-json) yoklandı.

- Kayda eklenen: 39 kaynak (akış ya da wp-json; en yeni öğesi bir yıldan yeni). Genel kaynaklarda `agri_only`; savunuculuk/sektör kuruluşları ve vakıflar `access_note`'ta işaretli.
- Hedef listesine bağlanan: 42 kaynak (39 yeni kayıt ve kayıtta zaten okunan 3 kaynak: Hortidaily, NOAA Climate.gov, IWMI). Kayıtta zaten okunan ama kendi okuma programı olan (ör. 4 saatte bir okunan haber siteleri) 9 kaynak listeye bağlanmadı, programları değişmesin diye: Future Farming, The Robot Report, Greenhouse Grower, Farm Progress, Agriland, EIT Food, IPCC, FARA, ICARDA.
- İlk elemede eklenmeyenler (akış bulundu ama): Euroseeds (en yeni 2022), IUCN (2022), Drought.gov (2021), CABI (Ekim 2025), National Farmers Union ABD (Haziran 2025), European Dairy Association ve GFAR (tarihsiz), LTO Nederland ve Ulster Farmers' Union (HTTP 415), USPTO (tarih biçimi "Sat, 12/12/2026 - 09:47"), U.S. Cattlemen's Association (HTTP 429). Bunlar aşağıdaki düzeltme turunda yeniden ele alındı.

### Düzeltme turu (13 Aralık 2026)

| Kaynak | Sorun | Yapılan | Sonuç |
|---|---|---|---|
| USPTO | Tarih ABD ay/gün sırasıyla ("Sat, 12/12/2026 - 09:47") | Kayda isteğe bağlı `tarih_sirasi: "ay_gun"` alanı eklendi; yalnız beyan eden kaynakta uygulanır, haftanın günü tarihle denetlenir, uyuşmazsa öğe atılır (tahmin yok) | Eklendi (agri_only): 30 öğe okunuyor, şu an tarım terimli başlık yok |
| Euronext | Tarih biçimi sanılmıştı | Liste okuyucu tarihleri doğru çözüyor; öğeler genel finans haberi | Eklenmedi (tarım öğesi yok) |
| U.S. Cattlemen's Association | HTTP 429 | 20 sn aralıklı tek yeniden deneme | Eklendi: akış okunuyor (en yeni 2026-12-08) |
| Drought.gov | Akış 2021'de kalmış | Liste sayfası (/news) | Eklendi: 4 öğe, 2 tarım terimli |
| National Farmers Union (ABD) | Akış Haziran 2025'te kalmış | Liste sayfası (/nfu-news/) | Eklendi: 8 öğe, 7 tarım terimli |
| European Dairy Association | Akış tarihsiz | Liste sayfası (/news-events/news/) | Eklendi: 1 öğe |
| AHDB | Kayıtta kapalıydı (akış sonunda NUL dolgusu) | #325 sonrası yeniden doğrulandı | Açıldı: 3 öğe, en yeni 2026-12-08 |
| IUCN | Akış 2022'de kalmış | Liste sayfası (/blog) | Eklenmedi: makalelerde yalnız güncellenme zamanı (og:updated_time) var, açık yayın tarihi yok |
| Euroseeds | Akış 2022 | Liste sayfası (/news) | Eklenmedi: liste sayfasında tarihli haber yok |
| GFAR | Akış tarihsiz | Liste sayfası arandı | Eklenmedi: haber listesi bulunamadı |
| Dairy Australia | sitemap'te tarihli haber yok | Liste sayfası; adreste tarih var (/news-repository/2026/10/15/...) | Eklenmedi: en yeni haber 30 günlük pencerenin dışında |
| CABI, MLA | Akış bayat / akış yok | Liste sayfası | Eklenmedi: ana sayfa HTTP 403 (engel aşılmaz) |
| ACTA, ASC, CRDC, Ulster Farmers' Union, VAAS | HTTP 415 | 20 sn aralıklı yeniden deneme + WordPress API | Eklenmedi: akış yine 415, API 401/403/404 (engel aşılmaz) |
| LTO Nederland | HTTP 415 | WordPress API | API açık (en yeni 2026-12-11) ama dil Felemenkçe; terim sözlüğünde `nl` yok, eklenmedi |

### Okuma yolu bulunamayan yeni adaylar

| Aday | Kategori | Adres | Not |
|---|---|---|---|
| AARDO | uluslararasi_kurum | aardo.org | no_feed_discovered |
| ACIAR | patent_arge | aciar.gov.au | HTTP Error 403: Forbidden |
| AEM | tarim_teknolojisi | aem.org | no_feed_discovered |
| AGCO haberleri | tarim_teknolojisi | agcocorp.com | sitemap_no_dated_news |
| ARPA-E | patent_arge | arpa-e.energy.gov | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificati |
| AVEC (Avrupa kanatlı) | uretici_kurulusu | avec-poultry.eu | no_feed_discovered |
| Agri SA | uretici_kurulusu | agrisa.co.za | Redirect outside approved publisher: https://www.agrisa.org.za/ |
| Agri-EPI Centre | patent_arge | agri-epicentre.com | robots disallows homepage: erişilemez (bağlantı yok: SSLError: [SSL: T |
| Agri-TechE | tarim_teknolojisi | agri-tech-e.co.uk | HTTP Error 403: Forbidden |
| AgriFutures Australia | patent_arge | agrifutures.com.au | sitemap_no_dated_news |
| AgriTech Tomorrow | tarim_teknolojisi | agritechtomorrow.com | no_feed_discovered |
| Agrimachinery Nordic | tarim_teknolojisi | agrimachinery.nu | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel c |
| Agritech Insider | tarim_teknolojisi | agritechinsider.com | no_feed_discovered |
| Bioversity International | uluslararasi_kurum | alliancebioversityciat.org | HTTP Error 403: Forbidden |
| CBD | uluslararasi_kurum | cbd.int | no_feed_discovered |
| CGIAR Climate | iklim_toprak_su | ccafs.cgiar.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetEr |
| CLAAS haberleri | tarim_teknolojisi | claas.com | no_feed_discovered |
| CNA Brasil | uretici_kurulusu | cnabrasil.org.br | sitemap_no_dated_news |
| CNH haberleri | tarim_teknolojisi | cnh.com | no_feed_discovered |
| COAG | uretici_kurulusu | coag.org | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificati |
| Coldiretti | uretici_kurulusu | coldiretti.it | no_feed_discovered |
| Confagricoltura | uretici_kurulusu | confagricoltura.it | sitemap_no_dated_news |
| Copa-Cogeca | uretici_kurulusu | copa-cogeca.eu | no_feed_discovered |
| Copernicus Atmosphere Monitoring Service | iklim_toprak_su | atmosphere.copernicus.eu | no_feed_discovered |
| Copernicus Emergency Management Service | iklim_toprak_su | emergency.copernicus.eu | no_feed_discovered |
| Copernicus Land Monitoring Service | iklim_toprak_su | land.copernicus.eu | robots disallows homepage: erişilemez (HTTP Error 503) |
| Cotton Australia | uretici_kurulusu | cottonaustralia.com.au | no_feed_discovered |
| Dairy Australia R&D | patent_arge | dairyaustralia.com.au | sitemap_no_dated_news |
| Dairy Farmers of Canada | uretici_kurulusu | dairyfarmers.ca | Redirect outside approved publisher: https://dairyfarmersofcanada.ca/e |
| DeLaval haberleri | tarim_teknolojisi | delaval.com | sitemap_no_dated_news |
| EC Research and Innovation | patent_arge | research-and-innovation.ec.europa.eu | sitemap_no_dated_news |
| ESA Observing the Earth | iklim_toprak_su | esa.int | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetEr |
| EUIPO | patent_arge | euipo.europa.eu | HTTP Error 403: Forbidden |
| European Drought Observatory | iklim_toprak_su | drought.emergency.copernicus.eu | no_feed_discovered |
| European Milk Board | uretici_kurulusu | europeanmilkboard.org | no_feed_discovered |
| European Society for Soil Conservation | iklim_toprak_su | soilconservation.eu | no_feed_discovered |
| FAO | uluslararasi_kurum | fao.org | no_feed_discovered |
| FFAR benzeri: Agriculture and Food Research Initiative | patent_arge | nifa.usda.gov/grants/programs/agriculture-food-research-initiative-afri | robots disallows homepage: erişilemez (bağlantı yok: TimeoutError: The |
| FNSEA | uretici_kurulusu | fnsea.fr | HTTP Error 403: Forbidden |
| Fairtrade International | uretici_kurulusu | fairtrade.net | no_feed_discovered |
| Farm Equipment | tarim_teknolojisi | farm-equipment.com | sitemap_no_dated_news |
| Farmers' Union of Wales | uretici_kurulusu | fuw.org.uk | no_feed_discovered |
| Federated Farmers | uretici_kurulusu | fedfarm.org.nz | no_feed_discovered |
| Foundation for Food & Agriculture Research | patent_arge | foundationfar.org | sitemap_no_dated_news |
| Freshfel Europe | uretici_kurulusu | freshfel.org | robots disallows homepage: erişilemez (bağlantı yok: ConnectionResetEr |
| GRDC | patent_arge | grdc.com.au | HTTP Error 403: Forbidden |
| Global Ag Tech Initiative | tarim_teknolojisi | globalagtechinitiative.com | no_feed_discovered |
| Global Network Against Food Crises | uluslararasi_kurum | fightfoodcrises.net | HTTP Error 403: Forbidden |
| Global Soil Biodiversity Initiative | iklim_toprak_su | globalsoilbiodiversity.org | sitemap_no_dated_news |
| GrainGrowers | uretici_kurulusu | graingrowers.com.au | no_feed_discovered |
| Horizon Results Platform | patent_arge | ec.europa.eu/info/funding-tenders/opportunities/portal | no_feed_discovered |
| Hort Innovation | patent_arge | horticulture.com.au | sitemap_no_dated_news |
| IAEA gıda ve tarım | uluslararasi_kurum | iaea.org | HTTP Error 403: Forbidden |
| ICIMOD | iklim_toprak_su | icimod.org | HTTP Error 403: Forbidden |
| IFOAM Organics Europe | uretici_kurulusu | organicseurope.bio | HTTP Error 403: Forbidden |
| IFOAM Organics International | uretici_kurulusu | ifoam.bio | no_feed_discovered |
| IP Australia | patent_arge | ipaustralia.gov.au | robots disallows homepage: erişilemez (bağlantı yok: SSLCertVerificati |
| IPC (Integrated Food Security Phase Classification) | uluslararasi_kurum | ipcinfo.org | robots disallows homepage: erişilemez (bağlantı yok: SSLError: [SSL: S |
| IPCC | iklim_toprak_su | ipcc.ch | HTTP Error 403: Forbidden |
| International Water Association | iklim_toprak_su | iwa-network.org | no_feed_discovered |
| International Water Resources Association | iklim_toprak_su | iwra.org | sitemap_no_dated_news |
| Islamic Development Bank | uluslararasi_kurum | isdb.org | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel c |
| John Deere haberleri | tarim_teknolojisi | deere.com | sitemap_no_dated_news |
| Kenya National Farmers Federation | uretici_kurulusu | kenaff.org | no_feed_discovered |
| Kubota haberleri | tarim_teknolojisi | kubota.com | no_feed_discovered |
| Lely haberleri | tarim_teknolojisi | lely.com | sitemap_no_dated_news |
| Meat & Livestock Australia R&D | patent_arge | mla.com.au | HTTP Error 403: Forbidden |
| Met Office haberleri | iklim_toprak_su | metoffice.gov.uk | sitemap_no_dated_news |
| NASA Earth Observatory | iklim_toprak_su | earthobservatory.nasa.gov | Redirect outside approved publisher: https://science.nasa.gov/earth/ea |
| NASA Earthdata haberleri | iklim_toprak_su | earthdata.nasa.gov | HTTP Error 403: Forbidden |
| NASA GISS | iklim_toprak_su | giss.nasa.gov | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel c |
| NFU (İngiltere) | uretici_kurulusu | nfuonline.com | no_feed_discovered |
| NFU Scotland | uretici_kurulusu | nfus.org.uk | no_feed_discovered |
| National Cattlemen's Beef Association | uretici_kurulusu | ncba.org | no_feed_discovered |
| National Corn Growers Association | uretici_kurulusu | ncga.com | sitemap_no_dated_news |
| National Drought Mitigation Center | iklim_toprak_su | drought.unl.edu | no_feed_discovered |
| Netafim | tarim_teknolojisi | netafim.com | sitemap_no_dated_news |
| OECD Agriculture | uluslararasi_kurum | oecd.org/agriculture | HTTP Error 403: Forbidden |
| OIRSA | uluslararasi_kurum | oirsa.org | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel c |
| Pan-African Farmers Organization | uretici_kurulusu | pafo-africa.org | sitemap_no_dated_news |
| Precision Farming Dealer | tarim_teknolojisi | precisionfarmingdealer.com | sitemap_no_dated_news |
| PrecisionAg | tarim_teknolojisi | precisionag.com | Redirect outside approved publisher: https://www.globalagtechinitiativ |
| SADC | uluslararasi_kurum | sadc.int | no_feed_discovered |
| Sociedad Rural Argentina | uretici_kurulusu | sra.org.ar | Redirect outside approved publisher: https://www.sra.ar:443/ |
| Soil Health Institute | iklim_toprak_su | soilhealthinstitute.org | HTTP Error 403: Forbidden |
| Soil Science Society of America | iklim_toprak_su | soils.org | no_feed_discovered |
| Sugar Research Australia | patent_arge | sugarresearch.com.au | HTTP Error 403: Forbidden |
| The Nature Conservancy | iklim_toprak_su | nature.org | sitemap_no_dated_news |
| Trimble Agriculture | tarim_teknolojisi | ag.trimble.com | robots disallows homepage: erişilemez (bağlantı yok: SSLError: [SSL: S |
| UN Environment Management Group | uluslararasi_kurum | unemg.org | sitemap_no_dated_news |
| UN News (iklim ve çevre) | uluslararasi_kurum | news.un.org | sitemap_no_dated_news |
| UN-Water | uluslararasi_kurum | unwater.org | HTTP Error 403: Forbidden |
| UNFCCC | iklim_toprak_su | unfccc.int | no_feed_discovered |
| United Fresh Produce Association | uretici_kurulusu | unitedfresh.org | Redirect outside approved publisher: https://www.freshproduce.com:443/ |
| VDMA Landtechnik | tarim_teknolojisi | vdma.org | Redirect outside approved publisher: https://www.vdma.eu/ |
| Vertical Farming World | tarim_teknolojisi | verticalfarmingworld.com | robots disallows homepage: erişilemez (bağlantı yok: OSError: Tunnel c |
| WHO gıda güvenliği | uluslararasi_kurum | who.int | no_feed_discovered |
| WIPO | patent_arge | wipo.int | no_feed_discovered |
| WIPO GREEN | patent_arge | wipo.int/green | Redirect outside approved publisher: https://www3.wipo.int/wipogreen/e |
| World Organisation for Animal Health haberleri | uluslararasi_kurum | woah.org | sitemap_no_dated_news |
| World Overview of Conservation Approaches (WOCAT) | iklim_toprak_su | wocat.net | no_feed_discovered |
| World Resources Institute | iklim_toprak_su | wri.org | sitemap_no_dated_news |
| iGrow News | tarim_teknolojisi | igrownews.com | HTTP Error 403: Forbidden |
