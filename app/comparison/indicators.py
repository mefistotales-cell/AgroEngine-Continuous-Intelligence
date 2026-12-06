"""Source-bound indicator observations, append-only storage and strict comparison."""
import json
import hashlib
from contextlib import closing
from pathlib import Path
import duckdb
from app import policy

CATALOG=Path(__file__).resolve().parents[2]/"config/indicators.json"

def catalog():
    return {r["id"]:r for r in json.loads(CATALOG.read_text())["indicators"]}

def validate(row):
    value=policy.observation(row)
    spec=catalog().get(value["metric"])
    if not spec:
        raise ValueError("Unknown indicator")
    for key in ("subject","source_record","period"):
        if not isinstance(value.get(key),str) or not value[key].strip():
            raise ValueError("Missing "+key)
    return value

def compare(world,turkey):
    world,turkey=validate(world),validate(turkey)
    result=policy.compare(world,turkey)
    if world["subject"]!=turkey["subject"]:
        result={"status":"incomparable","differences":sorted(set(result.get("differences",[])+["subject"])),"world":world,"turkey":turkey}
    if result["status"]=="incomparable":
        result["label"]="karşılaştırılamaz"
    return result

def store(path,rows):
    observations=[validate(r) for r in rows]
    with closing(duckdb.connect(str(path))) as db:
        db.execute("CREATE TABLE IF NOT EXISTS indicator_observations (identity VARCHAR PRIMARY KEY, metric VARCHAR, region VARCHAR, period VARCHAR, payload JSON)")
        db.execute("BEGIN")
        try:
            for row in observations:
                payload=json.dumps(row,sort_keys=True,ensure_ascii=False)
                identity=hashlib.sha256(payload.encode()).hexdigest()
                db.execute("INSERT OR IGNORE INTO indicator_observations VALUES (?,?,?,?,?)",[identity,row["metric"],row["region"],row["period"],payload])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        return db.execute("SELECT count(*) FROM indicator_observations").fetchone()[0]

def read(path):
    with closing(duckdb.connect(str(path),read_only=True)) as db:
        if "indicator_observations" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        return [json.loads(r[0]) for r in db.execute("SELECT payload FROM indicator_observations ORDER BY identity").fetchall()]
