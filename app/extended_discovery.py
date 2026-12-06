"""Read-only public scholarly and software discovery. Candidates are never installed or published."""
import json,urllib.request,urllib.parse
from pathlib import Path
from datetime import datetime,timezone,timedelta

def fetch(base,params):
    url=base+"?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"AgroEngine public research pilot/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as r:
        raw=r.read(4_000_001)
        if len(raw)>4_000_000:raise ValueError("Response too large")
        return json.loads(raw)

def europe_pmc(query):
    data=fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":query+" AND OPEN_ACCESS:Y","format":"json","pageSize":12,"resultType":"core"})
    result=[]
    for r in data.get("resultList",{}).get("result",[]):
        if not r.get("id") or not r.get("title"):continue
        result.append({"id":r["id"],"title":r["title"],"doi":r.get("doi"),"source":"https://europepmc.org/article/"+r.get("source","MED")+"/"+r["id"],"year":r.get("pubYear"),"abstract_available":bool(r.get("abstractText")),"status":"scientific_review_required","publishable":False})
    return result

def github_candidates(query,day):
    since=(datetime.fromisoformat(day)-timedelta(days=90)).date().isoformat()
    data=fetch("https://api.github.com/search/repositories",{"q":query+" pushed:>="+since+" archived:false","sort":"updated","per_page":10})
    result=[]
    for r in data.get("items",[]):
        if not r.get("full_name") or not r.get("html_url"):continue
        result.append({"id":r["full_name"],"source":r["html_url"],"license":(r.get("license") or {}).get("spdx_id"),"updated":r.get("pushed_at"),"stars":r.get("stargazers_count"),"status":"candidate_security_license_benchmark_required","install":False,"publishable":False})
    return result

def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True);day=datetime.now(timezone.utc).date().isoformat()
    tasks=[("europe_pmc",lambda:europe_pmc("dairy cattle feed efficiency")),("github_crawl",lambda:github_candidates("web crawling research in:name,description",day)),("github_visual",lambda:github_candidates("image search research in:name,description",day))]
    report={"date":day,"sources":{},"publish_enabled":False,"automatic_install":False}
    for name,fn in tasks:
        try:
            rows=fn();report["sources"][name]={"status":"ok","count":len(rows),"candidates":rows}
        except Exception as e:report["sources"][name]={"status":"failed","count":0,"error":str(e)[:250]}
    (p/"extended-discovery.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:{a:b for a,b in v.items() if a!="candidates"} for k,v in report["sources"].items()},ensure_ascii=False))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
