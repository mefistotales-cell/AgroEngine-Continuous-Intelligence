"""Source-bound indicator observations, append-only storage and strict comparison."""
from app.consistency import open_archive_db
import json
import hashlib
from collections import Counter
from urllib.parse import urlsplit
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

# Sürümlü, tekil kayıt: kimlik gözlemin tamamının özetidir. Aynı gözlem bir daha eklenmez; değer, kaynak ya da
# yöntem değişirse yeni satır olur, eskisi silinmez. recorded_at ilk görüldüğü andır (data dalında kalıcı).
DDL="CREATE TABLE IF NOT EXISTS indicator_observations (identity VARCHAR PRIMARY KEY, metric VARCHAR, region VARCHAR, period VARCHAR, payload JSON, recorded_at TIMESTAMP DEFAULT current_timestamp)"

def store(path,rows):
    observations=[validate(r) for r in rows]
    with open_archive_db(str(path)) as db:
        db.execute(DDL)
        db.execute("BEGIN")
        try:
            for row in observations:
                payload=json.dumps(row,sort_keys=True,ensure_ascii=False)
                identity=hashlib.sha256(payload.encode()).hexdigest()
                db.execute("INSERT OR IGNORE INTO indicator_observations (identity,metric,region,period,payload) VALUES (?,?,?,?,?)",[identity,row["metric"],row["region"],row["period"],payload])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        return db.execute("SELECT count(*) FROM indicator_observations").fetchone()[0]

def read(path):
    with open_archive_db(str(path),read_only=True) as db:
        if "indicator_observations" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        return [json.loads(r[0]) for r in db.execute("SELECT payload FROM indicator_observations ORDER BY identity").fetchall()]

def run(archive,paths,output=None):
    """Gözlem dosyalarını (elle doğrulanmış + FAOSTAT) arşive yazar ve özet raporu döndürür.

    Bulunmayan dosya atlanır ve raporda görünür. Geçersiz tek bir gözlem bütün yazımı durdurur (sessiz eksik yok).
    Gözlem yoksa arşive dokunulmaz ve durum "empty" olur; boş veri "değişiklik yok" diye raporlanmaz.
    """
    from app.comparison.gaps import load_observations
    present=[str(p) for p in paths if Path(p).exists()]
    observations,_=load_observations(present)
    before=len(read(archive)) if Path(archive).exists() else 0
    total=store(archive,observations) if observations else before
    report={"status":"ok" if observations else "empty","files":present,"missing_files":[str(p) for p in paths if str(p) not in present],
            "input":len(observations),"new":total-before,"stored_total":total,
            "by_source":dict(sorted(Counter(urlsplit(o["source"]).hostname for o in observations).items())),
            "publish_enabled":False}
    if output:
        Path(output).mkdir(parents=True,exist_ok=True)
        (Path(output)/"indicator-store.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False))
    return report

def main(argv=None):
    import argparse
    parser=argparse.ArgumentParser(description="Gösterge gözlemlerini sürümlü olarak arşive yaz (yayın yok)")
    parser.add_argument("archive",help="DuckDB arşivi (ör. pilot-output/research.duckdb)")
    parser.add_argument("--observations",nargs="+",required=True,help="Gözlem dosyaları (JSON)")
    parser.add_argument("--output",help="indicator-store.json raporunun yazılacağı klasör")
    args=parser.parse_args(argv)
    return run(args.archive,args.observations,args.output)

if __name__=="__main__":
    main()
