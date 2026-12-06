"""Open access JATS structure screening; no claim verification or publication."""
import json,re,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from app.extended_discovery import fetch

def screen(raw):
    if len(raw)>5_000_000 or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():raise ValueError("Unsupported XML")
    root=ET.fromstring(raw)
    sections=[]
    for node in root.findall(".//body//sec"):
        title=" ".join("".join(node.find("title").itertext()).split()) if node.find("title") is not None else ""
        if title:sections.append(title[:180])
    words=len(" ".join(root.find("body").itertext()).split()) if root.find("body") is not None else 0
    if not words:raise ValueError("Full text body missing")
    return {"body_words":words,"sections":sections[:60],"tables":len(root.findall(".//table-wrap")),"figures":len(root.findall(".//fig")),"methods_section":any(re.search("method|material",s,re.I) for s in sections),"results_section":any(re.search("result|finding",s,re.I) for s in sections),"limitations_section":any(re.search("limitation",s,re.I) for s in sections),"claims_verified":False,"publishable":False}

def retrieve(pmcid):
    if not re.fullmatch(r"PMC[0-9]{1,12}",pmcid):raise ValueError("Invalid PMCID")
    url="https://www.ebi.ac.uk/europepmc/webservices/rest/"+pmcid+"/fullTextXML"
    req=urllib.request.Request(url,headers={"User-Agent":"AgroEngine research pilot/1.0"})
    with urllib.request.urlopen(req,timeout=20) as r:raw=r.read(5_000_001)
    return {"pmcid":pmcid,"source":url,**screen(raw)}

def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    report={"publish_enabled":False,"topics":{}}
    for topic,q in [("dairy","dairy cattle feed efficiency"),("fertilizer","precision nitrogen fertilization crop yield"),("irrigation","drip irrigation water use efficiency crop yield")]:
        records=[];errors=[]
        try:
            data=fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":q+" AND OPEN_ACCESS:Y AND IN_PMC:Y","format":"json","pageSize":5,"resultType":"core"})
            ids=list(dict.fromkeys(r["pmcid"] for r in data.get("resultList",{}).get("result",[]) if r.get("pmcid")))[:2]
            for ident in ids:
                try:records.append(retrieve(ident))
                except Exception as e:errors.append({"id":ident,"error":str(e)[:180]})
        except Exception as e:errors.append({"error":str(e)[:180]})
        report["topics"][topic]={"records":records,"errors":errors,"status":"ok" if records and not errors else ("partial" if records else "failed")}
    (p/"fulltext-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:{"status":v["status"],"records":len(v["records"]),"errors":v["errors"]} for k,v in report["topics"].items()}))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
