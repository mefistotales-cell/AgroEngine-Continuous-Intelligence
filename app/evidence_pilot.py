"""Bounded scholarly evidence dossiers. Abstracts are not full text or verified claims."""
import json, re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from app.extended_discovery import fetch

class Plain(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.parts=[]
    def handle_data(self,data):self.parts.append(data)
def clean(s):
    p=Plain();p.feed(s or "");return re.sub(r"\s+"," ", " ".join(p.parts)).strip()
def dossier(query):
    data=fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":query+" AND OPEN_ACCESS:Y","format":"json","pageSize":12,"resultType":"core"})
    entries=[];seen=set()
    for row in data.get("resultList",{}).get("result",[]):
        abstract=clean(row.get("abstractText"));title=clean(row.get("title"))
        ident=row.get("doi") or (str(row.get("source","MED"))+":"+str(row.get("id","")))
        if not abstract or not title or not row.get("id") or ident in seen:continue
        seen.add(ident)
        # Store metadata and coverage rather than republishing the abstract.
        entries.append({"id":ident,"title":title,"year":row.get("pubYear"),"source":"https://europepmc.org/article/"+row.get("source","MED")+"/"+row["id"],"doi":row.get("doi"),"abstract_words":len(abstract.split()),"numeric_evidence_present":bool(re.search(r"\d+(?:[.,]\d+)?\s*(?:%|kg|g/day|litre|L/day)",abstract,re.I)),"full_text_verified":False,"claims_verified":False,"publishable":False})
    return {"query":query,"entries":entries,"distinct_records":len(entries),"status":"abstract_screening_only","independent_confirmation":False,"publishable":False}
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    result={"publish_enabled":False,"dossiers":{}}
    for key,q in [("dairy","dairy cattle feed efficiency"),("fertilizer","precision nitrogen fertilization crop yield"),("irrigation","drip irrigation water use efficiency crop yield")]:
        try:result["dossiers"][key]={"status":"ok",**{"dossier":dossier(q)}}
        except Exception as e:result["dossiers"][key]={"status":"failed","error":str(e)[:250]}
    (p/"evidence-report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({k:{"status":v["status"],"records":v.get("dossier",{}).get("distinct_records",0)} for k,v in result["dossiers"].items()}))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
