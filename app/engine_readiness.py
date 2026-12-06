"""Read-only engine test evidence ledger; never grants production approval."""
import json,sqlite3,re
from pathlib import Path
from urllib.parse import urlsplit
LEVELS={"configuration","sdk","fixture","live_read"}
def save(path,engine,level,status,run_url,limitations):
    if level not in LEVELS or status not in {"success","failure","pending"}:raise ValueError("Invalid test status")
    u=urlsplit(run_url)
    if u.scheme!="https" or u.netloc!="github.com" or not re.fullmatch(r"/mefistotales-cell/AgroEngine-Continuous-Intelligence/actions/runs/[0-9]+",u.path):raise ValueError("Expected project CI evidence URL")
    if not engine.strip() or not limitations.strip():raise ValueError("Engine and limitations required")
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS engine_test_evidence(engine TEXT, level TEXT, status TEXT, run_url TEXT, limitations TEXT, PRIMARY KEY(engine,level,run_url))")
        db.execute("INSERT OR IGNORE INTO engine_test_evidence VALUES(?,?,?,?,?)",(engine,level,status,run_url,limitations))
def report(path):
    with sqlite3.connect(path) as db:
        db.row_factory=sqlite3.Row
        db.execute("CREATE TABLE IF NOT EXISTS engine_test_evidence(engine TEXT, level TEXT, status TEXT, run_url TEXT, limitations TEXT, PRIMARY KEY(engine,level,run_url))")
        rows=[dict(r) for r in db.execute("SELECT * FROM engine_test_evidence ORDER BY engine,level,run_url")]
    return {"evidence":rows,"production_approved":False,"automatic_install":False,"publish_enabled":False}
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    records=json.loads((Path(__file__).resolve().parents[1]/"config"/"engine_test_evidence.json").read_text())
    for r in records:save(p/"pilot.sqlite3",**r)
    result=report(p/"pilot.sqlite3")
    (p/"engine-readiness.json").write_text(json.dumps(result,indent=2))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
