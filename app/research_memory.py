"""Versioned research intake archive; no automatic publication."""
from app.consistency import open_archive_db
import json,hashlib
from pathlib import Path
from contextlib import closing
import duckdb
from app.site_memory import canonical

DERIVED={"site_review","date_confidence","okuyan_ortam"}  # okuyan_ortam: dağıtık toplamada hangi ortamın okuduğu (içerik değil)

def digest(payload):
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def store(db_path, candidates, day):
    with open_archive_db(str(db_path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE, PRIMARY KEY(identity,digest))")
        db.execute("CREATE TABLE IF NOT EXISTS intake_sightings (identity VARCHAR, digest VARCHAR, observed DATE, PRIMARY KEY(identity,digest,observed))")
        db.execute("BEGIN TRANSACTION")
        try:
            for item in candidates:
                identity=canonical(item["url"])
                # Editorial triage is dynamic and is not a source-content revision.
                payload=json.dumps({k:v for k,v in item.items() if k!="site_review"},ensure_ascii=False,sort_keys=True)
                # Türetilmiş üst veri (tarih güveni) içerik sürümü sayılmaz: eklenmesi eski kayıtları yeniden sürümlemez.
                h=digest(json.dumps({k:v for k,v in item.items() if k not in DERIVED},ensure_ascii=False,sort_keys=True))
                db.execute("INSERT OR IGNORE INTO intake_versions VALUES (?,?,?,?)",[identity,h,payload,day])
                db.execute("INSERT OR IGNORE INTO intake_sightings VALUES (?,?,?)",[identity,h,day])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        return {"unique_articles":db.execute("SELECT count(DISTINCT identity) FROM intake_versions").fetchone()[0],
                "versions":db.execute("SELECT count(*) FROM intake_versions").fetchone()[0],
                "daily_sightings":db.execute("SELECT count(*) FROM intake_sightings").fetchone()[0],
                "publish_enabled":False}

def run(output):
    p=Path(output)
    data=json.loads((p/"source-intake.json").read_text())
    result=store(p/"research.duckdb",data["candidates"],data["date"])
    result["persistence_scope"]="local database; CI artifact unless explicitly restored"
    (p/"memory-report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
