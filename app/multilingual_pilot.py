"""Bounded multilingual scholarly discovery via Crossref; not a general web crawler."""
import json
from pathlib import Path
from app.discovery_pilot import fetch_json
QUERIES={
"tr":"tarımsal üretim gübre maliyeti sulama verimliliği",
"pt":"pecuária leite eficiência alimentar custos produção",
"es":"agricultura eficiencia riego fertilización producción",
"de":"Landwirtschaft Präzisionslandwirtschaft Düngung Ertrag",
"fr":"agriculture élevage alimentation efficacité production",
"en":"precision agriculture crop yield farm economics",
}
def discover(language,query):
    data=fetch_json("https://api.crossref.org/works",{"query.bibliographic":query,"rows":5,"filter":"from-pub-date:2024-01-01,type:journal-article"})
    rows=[]
    for r in data["message"]["items"]:
        if not r.get("DOI") or not r.get("title"):continue
        actual=r.get("language")
        rows.append({"id":r["DOI"].lower(),"title":r["title"][0],"source":"https://doi.org/"+r["DOI"],"query_language":language,"reported_language":actual,"language_match":actual==language if actual else None,"published":r.get("published",{}).get("date-parts"),"status":"metadata_review_required","publishable":False})
    return rows
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True);report={"sources":{},"publish_enabled":False}
    for lang,q in QUERIES.items():
        try:
            rows=discover(lang,q)
            report["sources"]["crossref_"+lang]={"status":"ok","count":len(rows),"confirmed_language_matches":sum(r["language_match"] is True for r in rows),"candidates":rows}
        except Exception as e:report["sources"]["crossref_"+lang]={"status":"failed","count":0,"error":str(e)[:200]}
    (p/"multilingual-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:{a:b for a,b in v.items() if a!="candidates"} for k,v in report["sources"].items()},ensure_ascii=False))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
