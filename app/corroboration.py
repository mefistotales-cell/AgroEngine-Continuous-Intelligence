"""Find possible cross-publisher corroboration, never assert independent verification."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
from app.site_memory import similarity,canonical

def publisher_domain(url):
    return (urlsplit(url).hostname or "").lower().removeprefix("www.")

def compare(items):
    result=[]
    for i,a in enumerate(items):
        matches=[]
        for j,b in enumerate(items):
            if i==j or a["publisher"]==b["publisher"]:continue
            da,db=publisher_domain(a["url"]),publisher_domain(b["url"])
            if not da or not db or da==db or da.endswith("."+db) or db.endswith("."+da):continue
            if canonical(a["url"])==canonical(b["url"]) or a["topic"]!=b["topic"]:continue
            if abs((date.fromisoformat(a["published"])-date.fromisoformat(b["published"])).days)>7:continue
            score=similarity(a["title"],b["title"])
            if score>=0.45:matches.append({"url":b["url"],"publisher":b["publisher"],"title":b["title"],"similarity":round(score,3)})
        matches.sort(key=lambda x:(-x["similarity"],x["url"]))
        result.append({"url":a["url"],"publisher":a["publisher"],"possible_matches":matches[:5],"status":"review_possible_match" if matches else "no_match_in_sample","independently_verified":False,"publishable":False})
    return result

def run(output):
    p=Path(output);data=json.loads((p/"source-intake.json").read_text())
    records=compare(data["candidates"][:500])
    report={"screened":len(records),"with_possible_matches":sum(bool(r["possible_matches"]) for r in records),"records":records,"limitations":["Title similarity only","Shared wire services and ownership not checked","No cross-language semantic verification","No claim-level verification"],"publish_enabled":False}
    (p/"corroboration-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="records"}))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
