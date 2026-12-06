"""Read-only RSS discovery pilot; no credentials or publishing."""
import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from app.site_memory import canonical, inspect, read_inventory
from app.research_network import intake
FEEDS=[("FAO","https://www.fao.org/feeds/fao-newsroom-rss","Dünya"),("USDA NASS","https://www.nass.usda.gov/rss/news.xml","ABD"),("USDA NASS Reports","https://www.nass.usda.gov/rss/reports.xml","ABD")]
def parse(raw,name,region,day):
    root=ET.fromstring(raw); out=[]
    for e in root.findall(".//item")[:30]:
        try:
            stamp=parsedate_to_datetime(e.findtext("pubDate","")).date().isoformat()
            item=dict(title=e.findtext("title",""),url=e.findtext("link",""),published=stamp,publisher=name,region=region,topic="production")
            out.append(intake(item,day))
        except (ValueError,TypeError,AttributeError):continue
    return out
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True);day=datetime.now(timezone.utc).date().isoformat()
    inventory=p/"inventory.json"; rows=read_inventory(inventory) if inventory.exists() else None
    result={"date":day,"sources":[],"candidates":[],"publish_enabled":False,"inventory_available":rows is not None}
    seen=set()
    for name,url,region in FEEDS:
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"AgroEngine research pilot/1.0"})
            with urllib.request.urlopen(req,timeout=20) as r:raw=r.read(2_000_001)
            if len(raw)>2_000_000:raise ValueError("Feed too large")
            items=parse(raw,name,region,day)
            result["sources"].append(dict(name=name,url=url,status="ok",recent=len(items)))
            for item in items:
                key=canonical(item["url"])
                if key in seen:continue
                seen.add(key)
                candidate=dict(id="pilot-"+str(len(seen)),kategori="dunyadan",tarih=item["published"],baslik=item["title"],kaynaklar=[{"url":item["url"]}])
                result["candidates"].append({**item,"site_review":inspect(candidate,rows) if rows is not None else None})
        except Exception as e:result["sources"].append(dict(name=name,url=url,status="failed",error=str(e)[:200]))
    (p/"news-report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({"sources":result["sources"],"unique_candidates":len(result["candidates"]),"publish_enabled":False},ensure_ascii=False))
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
