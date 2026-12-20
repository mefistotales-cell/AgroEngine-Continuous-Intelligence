from app.consistency import open_archive_db
import json, sqlite3, os, secrets
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
from app.core import normalize, score

def now(): return datetime.now(timezone.utc).isoformat()
@contextmanager
def db():
    p=Path(os.getenv('WORKFLOW_DB','data/workflow.sqlite3')); p.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(p,timeout=15); c.row_factory=sqlite3.Row
    try:
        c.executescript('''CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY,payload TEXT NOT NULL,status TEXT NOT NULL,updated TEXT NOT NULL); CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY,id TEXT,action TEXT,at TEXT);''')
        yield c; c.commit()
    except: c.rollback(); raise
    finally: c.close()
def ingest(item):
    r=normalize(item); r['score']=score(item.get('ratings',{})); r['evidence']=[]; r['editor_note']=''; r['status']='draft'
    with db() as c:
        cur=c.execute('INSERT OR IGNORE INTO records VALUES(?,?,?,?)',(r['id'],json.dumps(r,ensure_ascii=False),'draft',now()))
        if cur.rowcount: c.execute('INSERT INTO audit(id,action,at) VALUES(?,?,?)',(r['id'],'ingest',now()))
        return json.loads(c.execute('SELECT payload FROM records WHERE id=?',(r['id'],)).fetchone()[0])
def records():
    with db() as c: return [json.loads(r[0]) for r in c.execute('SELECT payload FROM records ORDER BY updated DESC LIMIT 500')]
def transition(id,action,note='',evidence=None):
    with db() as c:
        c.execute('BEGIN IMMEDIATE'); row=c.execute('SELECT payload,status FROM records WHERE id=?',(id,)).fetchone()
        if not row: raise KeyError(id)
        r=json.loads(row[0]); status=row[1]
        target={('draft','review'):'review',('review','approve'):'approved',('review','reject'):'rejected',('rejected','revise'):'draft'}.get((status,action))
        if not target: raise ValueError('Geçersiz durum geçişi')
        if action=='approve':
            from urllib.parse import urlsplit
            if r['demo']: raise ValueError('Demo kayıt onaylanamaz')
            evidence=evidence or []
            if not isinstance(evidence,list) or any(not isinstance(x,str) or urlsplit(x).scheme!='https' or not urlsplit(x).hostname or urlsplit(x).username or urlsplit(x).password for x in evidence): raise ValueError('HTTPS kanıt bağlantıları gerekli')
            if len({urlsplit(x).hostname.lower() for x in evidence})<2 or not note.strip(): raise ValueError('İki farklı kaynak alan adı ve editör notu gerekli')
            r['evidence']=evidence
        r['status']=target; r['editor_note']=note
        c.execute('UPDATE records SET payload=?,status=?,updated=? WHERE id=?',(json.dumps(r,ensure_ascii=False),target,now(),id)); c.execute('INSERT INTO audit(id,action,at) VALUES(?,?,?)',(id,action,now()))
        return r
def audit():
    with db() as c: return [dict(r) for r in c.execute('SELECT * FROM audit ORDER BY seq DESC LIMIT 500')]
def export_archive():
    import duckdb
    p=Path(os.getenv('RESEARCH_DB','data/research.duckdb')); p.parent.mkdir(parents=True,exist_ok=True)
    with db() as s:
        rows=s.execute('SELECT id,payload,status,updated FROM records').fetchall()
        with open_archive_db(str(p)) as c:
            c.execute('CREATE TABLE IF NOT EXISTS editorial_archive(id VARCHAR PRIMARY KEY,payload JSON,status VARCHAR,updated VARCHAR)')
            c.execute('BEGIN')
            try:
                for r in rows: c.execute('INSERT OR REPLACE INTO editorial_archive VALUES (?,?,?,?)',list(r))
                c.execute('COMMIT')
            except: c.execute('ROLLBACK'); raise
    return len(rows)
