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
