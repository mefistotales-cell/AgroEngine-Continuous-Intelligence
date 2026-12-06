"""Fail-closed audit of pilot artifacts. No claim verification or publication."""
import json,math
from pathlib import Path

def audit(base,article,news,discovery,fulltext):
    checks=[]
    def check(name,ok,detail):checks.append({"name":name,"status":"pass" if ok else "blocked","detail":detail})
    sources=base.get("sources",{})
    claims=article.get("claims",[])
    matched=0
    for c in claims:
        s=sources.get(c.get("indicator"),{})
        if s.get("status")!="ok" or s.get("url")!=c.get("source"):continue
        try:
            val=float(c["value"])
            if math.isfinite(val) and any(str(r["year"])==str(c["year"]) and float(r["value"])==val for r in s.get("observations",[])):matched+=1
        except (ValueError,TypeError,KeyError,OverflowError):continue
    check("numeric_provenance",bool(claims) and matched==len(claims),f"{matched}/{len(claims)} observations matched; provider accuracy not independently verified")
    candidates=news.get("candidates",[])
    check("news_review",False,f"{len(candidates)} candidates; independent event confirmation required")
    photos=discovery.get("sources",{}).get("openverse",{}).get("candidates",[])
    check("photo_rights",False,f"{len(photos)} candidates; license and event context require review")
    records=[r for t in fulltext.get("topics",{}).values() for r in t.get("records",[])]
    check("scientific_claims",False,f"{len(records)} full text structures; effect extraction and expert verification required")
    check("local_applicability",False,"Local evidence and comparison required")
    check("editorial_approval",False,"Authenticated approval not connected")
    check("publication_disabled",article.get("publishable") is False,"Pilot must not publish")
    return {"checks":checks,"matched_observations":matched,"publishable":False,"production_ready":False}

def run(output):
    p=Path(output)
    def load(name):return json.loads((p/(name+".json")).read_text())
    r=audit(load("report"),load("article-report"),load("news-report"),load("discovery-report"),load("fulltext-report"))
    (p/"quality-report.json").write_text(json.dumps(r,ensure_ascii=False,indent=2))
    print(json.dumps(r,ensure_ascii=False));return r
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
