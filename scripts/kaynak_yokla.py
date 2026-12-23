"""Geçici ölçüm: Türkiye için TÜİK'ten bağımsız sayı veren açık kaynaklar erişilebiliyor mu? Yalnız okur."""
import json,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
K={
"comtrade_ayna_findik":"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&partnerCode=792&cmdCode=080222&flowCode=M",
"comtrade_ayna_limon":"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&partnerCode=792&cmdCode=080550&flowCode=M",
"comtrade_tr_bugday":"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2024&reporterCode=792&cmdCode=1001&flowCode=M",
"eurostat_comext_tr":"https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?freq=A&reporter=EU27_2020&partner=TR&product=0805&flow=1&time=2024",
"oecd_outlook":"https://sdmx.oecd.org/public/rest/dataflow/OECD.TAD.ATM/all/latest?detail=allstubs",
"amis":"https://app.amis-outlook.org/",
"jrc_mars":"https://agri4cast.jrc.ec.europa.eu/DataPortal/Index.aspx",
"jrc_asap":"https://agricultural-production-hotspots.ec.europa.eu/download.php",
"igc":"https://www.igc.int/en/default.aspx",
"icac":"https://icac.org/",
"oiv":"https://www.oiv.int/what-we-do/statistics",
"ioc_zeytin":"https://www.internationaloliveoil.org/what-we-do/economic-affairs-promotion-unit/",
"inc_kuruyemis":"https://inc.nutfruit.org/",
"tmo":"https://www.tmo.gov.tr/",
"uhk":"https://uhk.org.tr/",
"usk_sut":"https://ulusalsutkonseyi.org.tr/",
"worldbank":"https://api.worldbank.org/v2/country/TUR/indicator/AG.YLD.CREL.KG?format=json&per_page=5",
"faostat_api":"https://bulks-faostat.fao.org/production/datasets_E.json",
"usda_psd":"https://apps.fas.usda.gov/psdonline/app/index.html",
"tim_ihracat":"https://tim.org.tr/tr/ihracat-rakamlari",
"nasa_harvest":"https://nasaharvest.org/",
"worldcereal":"https://esa-worldcereal.org/en",
}
def oku(x):
    ad,u=x
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"AgroEngine","Accept":"*/*"}),timeout=25); b=r.read(400000)
        n=""
        if "comtrade" in ad:
            d=json.loads(b).get("data") or []; n=f"{len(d)} satır; dünya/ilk: "+str([(i.get('reporterCode'),i.get('netWgt'),i.get('primaryValue')) for i in d[:4]])
        elif "comext" in ad or ad=="worldbank": n=b[:260].decode("utf8","replace")
        return ad,r.status,len(b),n
    except Exception as e: return ad,"HATA",0,f"{type(e).__name__} {getattr(e,'code','')} {str(e)[:90]}"
for s in ThreadPoolExecutor(4).map(oku,K.items()): print("YOKLA",*s,sep=" | ")
