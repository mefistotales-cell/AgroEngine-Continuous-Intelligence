"""Review-gated engine registry. No automatic installation or generated code execution."""
import json, math, sqlite3
from pathlib import Path
from contextlib import contextmanager

WEIGHTS={"accuracy":25,"depth":20,"diversity":15,"freshness":10,"multilingual":10,"cost":10,"speed":5,"compatibility":5}
@contextmanager
def db(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(path,timeout=20)
    c.row_factory=sqlite3.Row
    try:
        c.execute("PRAGMA foreign_keys=ON")
        c.executescript("""CREATE TABLE IF NOT EXISTS engines(id TEXT PRIMARY KEY, capability TEXT NOT NULL, url TEXT NOT NULL, version TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'candidate');
        CREATE TABLE IF NOT EXISTS benchmarks(engine TEXT REFERENCES engines(id), suite TEXT, context TEXT, score REAL, evidence TEXT, PRIMARY KEY(engine,suite,context));
        CREATE TABLE IF NOT EXISTS approvals(engine TEXT PRIMARY KEY REFERENCES engines(id), security INTEGER, license INTEGER, compatibility INTEGER, note TEXT);
        CREATE TABLE IF NOT EXISTS routes(capability TEXT, context TEXT, engine TEXT REFERENCES engines(id), PRIMARY KEY(capability,context));""")
        yield c
        c.commit()
    except:
        c.rollback()
        raise
    finally:
        c.close()

def register(path,id,capability,url,version):
    from urllib.parse import urlsplit
    u=urlsplit(url)
    if not all(isinstance(s,str) and s.strip() for s in (id,capability,url,version)) or u.scheme!='https' or not u.hostname or u.username or u.password:
        raise ValueError("Invalid engine metadata")
    with db(path) as c:
        c.execute("INSERT INTO engines(id,capability,url,version) VALUES(?,?,?,?)",(id,capability,url,version))

def score(metrics):
    if set(metrics)!=set(WEIGHTS): raise ValueError("All metrics required")
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=100 for v in metrics.values()): raise ValueError("Metrics must be 0..100")
    return round(sum(metrics[k]*w/100 for k,w in WEIGHTS.items()),2)

def benchmark(path,engine,suite,context,metrics,evidence):
    if not all(isinstance(s,str) and s.strip() for s in (suite,context,evidence)): raise ValueError("Evidence and suite required")
    value=score(metrics)
    with db(path) as c:
        c.execute("INSERT INTO benchmarks VALUES(?,?,?,?,?)",(engine,suite,context,value,json.dumps({"metrics":metrics,"evidence":evidence})))
    return value

def approve(path,engine,*,security,license,compatibility,note):
    if not all(v is True for v in (security,license,compatibility)) or not note.strip(): raise ValueError("All review gates required")
    with db(path) as c:
        if not c.execute("SELECT 1 FROM benchmarks WHERE engine=?",(engine,)).fetchone(): raise ValueError("Benchmark required")
        if not c.execute("UPDATE engines SET state='approved' WHERE id=? AND state='candidate'",(engine,)).rowcount: raise ValueError("Not a candidate")
        c.execute("INSERT INTO approvals VALUES(?,?,?,?,?)",(engine,1,1,1,note))

def promote(path,engine,suite,context,min_gain=5):
    if type(min_gain) not in (int,float) or not math.isfinite(min_gain) or min_gain<0: raise ValueError("Invalid gain")
    with db(path) as c:
        c.execute("BEGIN IMMEDIATE")
        row=c.execute("SELECT e.capability,b.score FROM engines e JOIN benchmarks b ON e.id=b.engine WHERE e.id=? AND e.state='approved' AND b.suite=? AND b.context=?",(engine,suite,context)).fetchone()
        if not row: raise ValueError("Approved benchmark required")
        cap=row["capability"]
        old=c.execute("SELECT engine FROM routes WHERE capability=? AND context=?",(cap,context)).fetchone()
        if old and old[0]!=engine:
            prior=c.execute("SELECT score FROM benchmarks WHERE engine=? AND suite=? AND context=?",(old[0],suite,context)).fetchone()
            if not prior or row["score"]<prior[0]+min_gain: raise ValueError("Comparable improvement required")
        c.execute("INSERT OR REPLACE INTO routes VALUES(?,?,?)",(cap,context,engine))

def route(path,capability,context,suite,unavailable=()):
    with db(path) as c:
        rows=c.execute("""SELECT e.id,b.score,CASE WHEN r.engine=e.id THEN 1 ELSE 0 END preferred FROM engines e JOIN benchmarks b ON b.engine=e.id LEFT JOIN routes r ON r.capability=e.capability AND r.context=b.context WHERE e.state='approved' AND e.capability=? AND b.context=? AND b.suite=? ORDER BY preferred DESC,b.score DESC,e.id""",(capability,context,suite)).fetchall()
    return [r["id"] for r in rows if r["id"] not in unavailable]

def rollback(path,engine,suite,context,note):
    if not note.strip(): raise ValueError("Rollback reason required")
    with db(path) as c:
        row=c.execute("SELECT e.capability FROM engines e JOIN benchmarks b ON b.engine=e.id WHERE e.id=? AND e.state='approved' AND b.suite=? AND b.context=?",(engine,suite,context)).fetchone()
        if not row: raise ValueError("Approved fallback required")
        c.execute("INSERT OR REPLACE INTO routes VALUES(?,?,?)",(row[0],context,engine))
