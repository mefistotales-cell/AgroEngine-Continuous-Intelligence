"""Bounded read-only pilot: official public data and public site snapshot; no publishing."""
import json, urllib.request, urllib.parse, csv, io, time
from pathlib import Path
from datetime import datetime, timezone
from app.integration import build_plan,inspect_site,visual_preview,status
SOURCES={
 "worldbank_fertilizer":"https://api.worldbank.org/v2/country/TUR/indicator/AG.CON.FERT.ZS?format=json&per_page=10",
 "worldbank_agriculture":"https://api.worldbank.org/v2/country/TUR/indicator/NV.AGR.TOTL.ZS?format=json&per_page=10",
 "site_inventory":"https://www.cukurovadefteri.com/haber/icerik.json",
}
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"AgroEngine-read-only-pilot/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=20) as r:
        raw=r.read(8_000_001)
        if len(raw)>8_000_000:raise ValueError("Response too large")
        return json.loads(raw),r.status
def run(output):
    root=Path(output);root.mkdir(parents=True,exist_ok=True)
    db=root/"pilot.sqlite3";day=datetime.now(timezone.utc).date().isoformat();rid="pilot-"+day
    p=build_plan(db,rid,"Tarım ekonomisi ve gübre",day)
    report={"date":day,"planned_queries":len(p["queries"]),"coverage_planned":p["coverage_planned"],"sources":{},"publish_enabled":False}
    for name,url in SOURCES.items():
        try:
            data,http=fetch(url)
            if name=="site_inventory":
                f=root/"inventory.json";f.write_text(json.dumps(data,ensure_ascii=False))
                count=inspect_site(db,rid,f);result={"articles":count}
            else:
                rows=[r for r in data[1] if r["value"] is not None]
                if not rows:raise ValueError("No observations")
                result={"observations":[{"year":r["date"],"value":r["value"],"indicator":r["indicator"]["value"]} for r in rows]}
            report["sources"][name]={"status":"ok","http":http,"url":url,**result}
        except Exception as e:report["sources"][name]={"status":"failed","url":url,"error":str(e)[:300]}
    report["preview"]=visual_preview("Hayvancılık",["Temsili hesap"],margin={"quantity":100,"price":19,"unit_cost":16})
    report["system"]=status(db,rid)
    (root/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
