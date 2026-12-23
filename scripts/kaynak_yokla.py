"""Geçici ölçüm: Türkiye'nin bildirdiği ihracat ile alıcıların bildirdiği ithalat (miktar). Yalnız okur."""
import json,time,urllib.request,urllib.error,collections
from concurrent.futures import ThreadPoolExecutor
AB=[40,56,100,191,196,203,208,233,246,251,276,300,348,372,380,428,440,442,470,528,616,620,642,703,705,724,752]
U={"findik_ic":"080222","limon":"080550","mandalina":"080521","portakal":"080510","domates":"070200","kuru_uzum":"080620","kuru_kayisi":"081310","elma":"080810","uzum":"080610","biber":"070960"}
YIL=(2023,2024)
def al(u,n=6):
    for i in range(n):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"AgroEngineResearch"}),timeout=40))
        except urllib.error.HTTPError as e:
            if e.code!=429: return {"hata":f"{e.code} {e.read()[:120]}"}
            c429.append(1); time.sleep(3+2*i)
        except Exception as e: h=str(e)[:80]; time.sleep(2)
    return {"hata":"bitti"}
c429=[]
def rob(h):
    try: return urllib.request.urlopen(urllib.request.Request(h+"/robots.txt",headers={"User-Agent":"AgroEngineResearch"}),timeout=20).read()[:300]
    except Exception as e: return str(e)[:80]
print("OLC robots",rob("https://comtradeapi.un.org"),rob("https://ec.europa.eu"))
B="https://comtradeapi.un.org/public/v1/preview/C/A/HS?"
def comext(x):
    ad,k,y=x
    d=al(f"https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?freq=A&reporter=EU27_2020&partner=TR&product={k}&flow=1&indicators=QUANTITY_IN_100KG&time={y}")
    return (ad,y),(list((d.get("value") or {}).values()) or [None])[0],d.get("hata") or str(d.get("error"))[:100]
t0=time.time(); cx={k:(v,h) for k,v,h in ThreadPoolExecutor(3).map(comext,[(a,k,y) for a,k in U.items() for y in YIL])}
for y in YIL:
  for ad,k in U.items():
    t=al(B+f"period={y}&reporterCode=792&cmdCode={k}&flowCode=X"); time.sleep(.6)
    m=al(B+f"period={y}&partnerCode=792&cmdCode={k}&flowCode=M"); time.sleep(.6)
    tr,mr=t.get("data") or [],m.get("data") or []
    if ad=="limon" and y==2024: print("OLC ornek",json.dumps(tr[:1])[:1500]); print("OLC ek",collections.Counter((r.get('partner2Code'),r.get('motCode'),r.get('customsCode')) for r in tr+mr).most_common(5))
    f=lambda rs:[r for r in rs if r.get('partner2Code') in (0,None) and r.get('motCode') in (0,None) and r.get('customsCode') in ('C00',None)]
    T_={r['partnerCode']:r.get('netWgt') or 0 for r in f(tr)}; M_={r['reporterCode']:r.get('netWgt') or 0 for r in f(mr)}
    ortak=[c for c in M_ if c in T_ and c]
    kap=sum(T_[c] for c in ortak); top=T_.get(0) or sum(v for c,v in T_.items() if c)
    est=sum(1 for r in f(mr) if r.get('isNetWgtEstimated'))
    ab=sum(T_.get(c,0) for c in AB); c=cx[(ad,y)][0]
    print("OLC",y,ad,"TRtoplam",round(top/1e3),"ortak ülke",len(ortak),"TR(ortak)",round(kap/1e3),"alıcı(ortak)",round(sum(M_[c] for c in ortak)/1e3),"oran",round(sum(M_[c] for c in ortak)/kap,3) if kap else None,"| AB TR",round(ab/1e3),"AB comext",round(c/10) if c else cx[(ad,y)],"oran",round(c*100/ab,3) if c and ab else None,"tahmini",est,len(tr),len(mr),t.get("hata"),m.get("hata"),flush=True)
print("OLC sure",round(time.time()-t0),"429:",len(c429))
