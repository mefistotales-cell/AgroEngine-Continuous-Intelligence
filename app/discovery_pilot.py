"""Public photo and scholarly metadata discovery; no downloads or publication."""
import json, urllib.request, urllib.parse
from pathlib import Path

def fetch_json(base,params):
    url=base+"?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"AgroEngine read-only research pilot/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=25) as r:
        raw=r.read(4_000_001)
        if len(raw)>4_000_000:raise ValueError("Response too large")
        return json.loads(raw)

def photos(query):
    data=fetch_json("https://api.openverse.org/v1/images/",{"q":query,"page_size":8,"license":"cc0,pdm,by,by-sa"})
    result=[]
    for r in data.get("results",[]):
        if not all(r.get(k) for k in ("id","foreign_landing_url","license","url")):continue
        result.append({"id":r["id"],"title":r.get("title"),"source":r["foreign_landing_url"],"image_url":r["url"],"creator":r.get("creator"),"license":r["license"],"license_url":r.get("license_url"),"status":"rights_and_context_review","publishable":False})
    return result

def papers(query):
    data=fetch_json("https://api.crossref.org/works",{"query.bibliographic":query,"rows":8,"filter":"from-pub-date:2024-01-01,type:journal-article","sort":"relevance"})
    result=[]
    for r in data["message"]["items"]:
        if not r.get("DOI") or not r.get("title"):continue
        result.append({"doi":r["DOI"],"title":r["title"][0],"source":"https://doi.org/"+r["DOI"],"published":r.get("published",{}).get("date-parts"),"journal":r.get("container-title",[]),"status":"metadata_only_full_text_review","publishable":False})
    return result

def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    report={"publication_enabled":False,"sources":{}}
    for name,fn,q in [("openverse",photos,"agriculture dairy cattle farm"),("crossref",papers,"dairy cattle feed efficiency farm economics")]:
        try:
            rows=fn(q);report["sources"][name]={"status":"ok","query":q,"count":len(rows),"candidates":rows}
        except Exception as e:report["sources"][name]={"status":"failed","query":q,"error":str(e)[:250]}
    (p/"discovery-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:{a:b for a,b in v.items() if a!="candidates"} for k,v in report["sources"].items()},ensure_ascii=False))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
