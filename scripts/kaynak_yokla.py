"""Geçici ölçüm 4: yeni toplayıcıyı gerçek ağda dener; kayıtları günlüğe sıkıştırıp yazar (açık veri)."""
import sys,json,gzip,base64,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"kod")
from app import open_data as od, ticaret_aynasi as ta
def getir(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":od.AGENT}),timeout=60).read()
def psd():
    return [r for r in od.parse_psd(getir(od.PSD_URL),"2026-12-23") if r["measure"] in("Production","Area Harvested") and r["period"]>="2003"],[]
def comext_hepsi():
    o,h=[],[]
    for k,(ad,kod) in ta.URUNLER.items():
        try: o.append([k,ta.comext(getir,(2024,2025),kod)])
        except Exception as e: h.append(ad+" "+repr(e)[:60])
    return o,h
def tic(): return ta.topla(getir,2026,"2026-12-23",konular=["wheat","orange","apple","hazelnut_shelled","tomato","raisin"])
isler={"PSD":psd,"COMEXT":comext_hepsi,"TICARET":tic}
def kos(x):
    b=time.time(); v,h=isler[x](); return x,round(time.time()-b),v,h
with ThreadPoolExecutor(3) as p:
    for f in [p.submit(kos,x) for x in isler]:
        x,s,v,h=f.result(); print("OLC",x,s,"sn",len(v),h)
        b=base64.b64encode(gzip.compress(json.dumps(v).encode())).decode()
        for i in range(0,len(b),3000): print("VERI",x,b[i:i+3000])
