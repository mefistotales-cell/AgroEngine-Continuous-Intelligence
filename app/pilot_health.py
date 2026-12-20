"""Consolidated readiness report and persistent versioned discovery metadata."""
from app.consistency import open_archive_db
import json,hashlib
from pathlib import Path
import duckdb

def run(output):
    p=Path(output)
    base=json.loads((p/"report.json").read_text())
    news=json.loads((p/"news-report.json").read_text())
    outputs=json.loads((p/"outputs-report.json").read_text())
    discovery=json.loads((p/"discovery-report.json").read_text())
    if (p/"extended-discovery.json").exists():
        extended=json.loads((p/"extended-discovery.json").read_text())
        discovery["sources"].update(extended["sources"])
    checks={}
    for name,s in base["sources"].items():checks[name]={"status":s["status"],"count":s.get("articles",len(s.get("observations",[])))}
    for s in news["sources"]:checks["rss:"+s["name"]]={"status":s["status"],"count":s.get("recent",0)}
    with open_archive_db(str(p/"research.duckdb")) as db:
        db.execute("CREATE TABLE IF NOT EXISTS discovery_versions(provider VARCHAR, identity VARCHAR, digest VARCHAR, payload JSON, PRIMARY KEY(provider,identity,digest))")
        for provider,s in discovery["sources"].items():
            checks[provider]={"status":s["status"],"count":s.get("count",0)}
            for item in s.get("candidates",[]):
                identity=item.get("id") or item.get("doi")
                if not identity:continue
                payload=json.dumps(item,sort_keys=True,ensure_ascii=False)
                db.execute("INSERT OR IGNORE INTO discovery_versions VALUES (?,?,?,?)",[provider,identity,hashlib.sha256(payload.encode()).hexdigest(),payload])
        counts=dict(db.execute("SELECT provider,count(*) FROM discovery_versions GROUP BY provider").fetchall())
    checks["archive"]={"status":"ok","count":outputs["archived_news_versions"]}
    checks["charts"]={"status":"ok" if outputs["charts"] else "empty","count":len(outputs["charts"])}
    blocked=["deep_web_crawl","llm_synthesis","photo_rights_review","full_text_review","continuous_server","editorial_approval","publication"]
    result={"checks":checks,"archived_discovery_versions":counts,"failed":[k for k,v in checks.items() if v["status"]!="ok"],"blocked":blocked,"publish_enabled":False,"production_ready":False}
    (p/"health-report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False));return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
