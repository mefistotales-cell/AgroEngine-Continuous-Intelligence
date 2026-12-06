"""Transparent editorial triage, not verified economic impact or publication approval."""
import json, re
from app.category_map import normalize
from pathlib import Path
from datetime import date
from app.research_network import ROOT

def technical_notice(item):
    title=item.get("title","")
    return bool(re.search(r"\b(?:tatbikat\w*|test takvim\w*|duyuru\w*|bakim calisma\w*|entegre test\w*|gecis provas\w*|canliya gecis\w*|planli kesinti\w*|sistem guncelleme\w*)\b",normalize(title)) or re.search(r"\bhk\.",title,re.I))

def comparison_fit(item):
    if item["region"]=="Türkiye":return 100
    # Only evidence from article topic classification, not publisher fallback.
    if not item.get("topic_reason") or "publisher_fallback" in item["topic_reason"]:return None
    return 65 if item["topic"] in ("inputs","feed","economics","policy","technology","machinery","trade","market","production") else None

def rank(candidates,content,corroboration,weights,day):
    if set(weights)!={"turkey_fit","cost_reduction","farmer_benefit","evidence","innovation","content_value"} or sum(weights.values())!=100 or any(type(w) not in (int,float) or w<0 for w in weights.values()):
        raise ValueError("Invalid scoring weights")
    read={r["url"]:r for r in content}
    matches={r["url"]:r for r in corroboration}
    rows=[]
    for item in candidates:
        url=item["url"]; topic=item["topic"]
        duplicate=(item.get("site_review") or {}).get("status")=="review_duplicate"
        readable=read.get(url,{}).get("status")=="ok"
        possible=bool(matches.get(url,{}).get("possible_matches"))
        age=(date.fromisoformat(day)-date.fromisoformat(item["published"])).days
        scores={"turkey_fit":comparison_fit(item),
                "cost_reduction":None,"farmer_benefit":None,
                "evidence":50 if readable else 0,
                "innovation":None,
                "content_value":max(0,100-3*max(age,0))}
        points=round(sum(weights[k]*v/100 for k,v in scores.items() if v is not None),2)
        notice=technical_notice(item)
        points=0 if notice else round(points*(0.45 if age>7 else 1),2)
        rows.append({"published":item["published"],"technical_notice":notice,"url":url,"title":item["title"],"topic":topic,"category":item["suggested_category"],
                     "priority_points":points,"maximum_assessed_points":sum(weights[k] for k,v in scores.items() if v is not None),
                     "criteria":scores,"unassessed":[k for k,v in scores.items() if v is None],
                     "possible_corroboration":possible,"readable":readable,"duplicate_review":duplicate,
                     "status":"hold_duplicate" if duplicate else "editorial_triage","publishable":False})
    return sorted(rows,key=lambda r:(r["technical_notice"],r["duplicate_review"],-r["priority_points"],-date.fromisoformat(r["published"]).toordinal(),r["url"]))

def run(output):
    p=Path(output)
    data=json.loads((p/"source-intake.json").read_text())
    content=json.loads((p/"content-report.json").read_text())
    corroboration=json.loads((p/"corroboration-report.json").read_text())
    weights=json.loads((ROOT/"config/research.json").read_text())["weights"]
    rows=rank(data["candidates"],content["records"],corroboration["records"],weights,data["date"])
    result={"weights":weights,"ranked":rows,"count":len(rows),"limitations":["Partial triage score; unknown criteria are not assessed","Readability is not claim verification","No economic benefit or innovation inferred"],"publish_enabled":False}
    (p/"research-scoring.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({"ranked":len(rows),"duplicates_held":sum(r["duplicate_review"] for r in rows),"publish_enabled":False}))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
