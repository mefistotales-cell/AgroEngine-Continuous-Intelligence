"""Geçici ölçüm 3: USDA'nın Türkiye ürünleri, Comext hataları, Comtrade toplu istek. Yalnız okur."""
import json,time,io,csv,zipfile,urllib.request,urllib.error,collections
from concurrent.futures import ThreadPoolExecutor
def ham(u,t=50):
    b=time.time()
    try: d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"AgroEngineResearch"}),timeout=t).read(); return d,round(time.time()-b,1),None
    except urllib.error.HTTPError as e: return b"",round(time.time()-b,1),f"{e.code} {e.read()[:150]}"
    except Exception as e: return b"",round(time.time()-b,1),str(e)[:100]
def psd():
    d,s,h=ham("https://apps.fas.usda.gov/psdonline/downloads/psd_alldata_csv.zip"); g={}
    z=zipfile.ZipFile(io.BytesIO(d))
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]),encoding="utf-8",errors="replace")):
        if r["Country_Code"]=="TU" and r["Attribute_Description"] in("Production","Area Harvested","Area Planted","Exports","Fresh Dom. Consumption") and float(r["Value"] or 0):
            k=(r["Commodity_Code"],r["Commodity_Description"]); a=r["Attribute_Description"]
            if int(r["Market_Year"])>=g.get((k,a),(0,))[0]: g[k,a]=(int(r["Market_Year"]),r["Value"],r["Unit_Description"])
    return ["OLC PSD %s %s"%(k,v) for k,v in sorted(g.items())]
C="https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?freq=A&reporter=EU27_2020&partner=TR&flow=1&indicators=QUANTITY_IN_100KG"
def comext():
    o=[]
    for q in ("&product=080550&time=2024","&product=080550&time=2024","&product=08055010&product=08055090&time=2024","&product=070960&time=2023&time=2024&time=2025","&product=080521&product=070200&product=080550&time=2024&time=2025","&product=080810&time=2024&time=2025"):
        d,s,h=ham(C+q); j=json.loads(d) if d else {}
        o.append("OLC COMEXT %s %ss %s %s %s"%(q,s,h,j.get("value"),{k:v["category"]["index"] for k,v in (j.get("dimension") or {}).items() if k in("product","time")}))
    return o
def comtrade():
    o=[]; B="https://comtradeapi.un.org/public/v1/preview/C/A/HS?"
    for q in ("period=2025&reporterCode=792&cmdCode=080222,080550,070200&flowCode=X","period=2025&partnerCode=792&cmdCode=080222,080550,070200,080620&flowCode=M","period=2024&reporterCode=792&cmdCode=080540,080929,080420&flowCode=X","period=2024&partnerCode=792&cmdCode=080540,080929,080420,071340&flowCode=M"):
        d,s,h=ham(B+q); j=json.loads(d) if d else {}; rs=j.get("data") or []
        o.append("OLC COMTRADE %s %ss %s satır=%d %s dünya=%s"%(q,s,h,len(rs),dict(collections.Counter(r["cmdCode"] for r in rs)),[(r["cmdCode"],r["netWgt"]) for r in rs if r["partnerCode"]==0]))
        time.sleep(1)
    return o
with ThreadPoolExecutor(3) as p:
    for f in [p.submit(x) for x in (psd,comext,comtrade)]:
        try: print("\n".join(f.result()),flush=True)
        except Exception as e: print("OLC HATA",repr(e)[:200])
