"""Persistent, review-gated learning loop. Never deploys or executes generated code."""
import argparse, hashlib, json, sqlite3, os, time
from pathlib import Path
from datetime import datetime, timezone, timedelta
from contextlib import contextmanager
from zoneinfo import ZoneInfo
from app.research_network import plan, registry, intake
from app.site_memory import archive, read_inventory, inspect, canonical

SCHEDULE={'site_sync':3600,'research':10800,'synthesis':21600,'source_review':604800,'economic_review':86400,'policy_review':7776000,'backup_review':86400,'dependency_review':604800}
@contextmanager
def db(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(path,timeout=20); c.row_factory=sqlite3.Row
    try:
        c.executescript('''CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,kind TEXT,payload TEXT,state TEXT,created INTEGER,lease INTEGER DEFAULT 0,attempt INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS feedback(id TEXT PRIMARY KEY,source TEXT,outcome TEXT,note TEXT,created INTEGER);
        CREATE TABLE IF NOT EXISTS proposals(id TEXT PRIMARY KEY,payload TEXT,state TEXT DEFAULT 'pending',note TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY,payload TEXT,created INTEGER);
        CREATE TABLE IF NOT EXISTS site(id TEXT PRIMARY KEY,payload TEXT);
        CREATE TABLE IF NOT EXISTS series(id TEXT PRIMARY KEY,payload TEXT);
        CREATE TABLE IF NOT EXISTS observations(id TEXT PRIMARY KEY,payload TEXT);''')
        yield c; c.commit()
    except: c.rollback(); raise
    finally: c.close()
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def dump(x): return json.dumps(x,ensure_ascii=False,sort_keys=True)
def tick(path,now=None):
    now=int(time.time() if now is None else now); n=0
    with db(path) as c:
        for kind,seconds in SCHEDULE.items():
            key=f'{kind}:{now//seconds}'; payload={'slot':now//seconds,'asof':datetime.fromtimestamp(now,ZoneInfo('Europe/Istanbul')).date().isoformat()}
            n+=c.execute('INSERT OR IGNORE INTO jobs(id,kind,payload,state,created) VALUES(?,?,?,?,?)',(key,kind,dump(payload),'queued',now)).rowcount
    return n
def claim(path,now=None,lease=600):
    now=int(time.time() if now is None else now)
    with db(path) as c:
        c.execute('BEGIN IMMEDIATE'); c.execute("UPDATE jobs SET state='failed' WHERE state='running' AND lease<=? AND attempt>=3",(now,))
        r=c.execute("SELECT * FROM jobs WHERE state='queued' OR (state='running' AND lease<=? AND attempt<3) ORDER BY created,id LIMIT 1",(now,)).fetchone()
        if not r:return None
        c.execute("UPDATE jobs SET state='running',lease=?,attempt=attempt+1 WHERE id=?",(now+lease,r['id']))
        return {**dict(r),'payload':json.loads(r['payload']),'attempt':r['attempt']+1,'lease':now+lease}
def finish(path,job,state):
    if state not in {'done','blocked','failed'}:raise ValueError('state')
    with db(path) as c:
        if not c.execute("UPDATE jobs SET state=? WHERE id=? AND state='running' AND attempt=? AND lease=?",(state,job['id'],job['attempt'],job['lease'])).rowcount:raise ValueError('Expired claim')
def feedback(path,source,outcome,note,event_id):
    if outcome not in {'accepted','duplicate','incorrect','unavailable','useful'} or not note.strip() or not source.strip() or not event_id.strip():raise ValueError('Invalid feedback')
    with db(path) as c:c.execute('INSERT OR IGNORE INTO feedback VALUES(?,?,?,?,?)',(event_id,source,outcome,note,int(time.time())))
def history(path):
    with db(path) as c:
        # Bounded rotation penalties; quality failures only generate review proposals.
        return {r[0]:min(100,r[1]) for r in c.execute('SELECT source,COUNT(*) FROM feedback WHERE created>=? GROUP BY source',(int(time.time())-30*86400,))}
def propose(path):
    out=[]
    with db(path) as c:
        for r in c.execute("SELECT source,COUNT(*) n FROM feedback WHERE outcome IN ('incorrect','unavailable','duplicate') AND created>=? GROUP BY source HAVING n>=3",(int(time.time())-30*86400,)):
            p={'source':r[0],'action':'review_source','negative_events':r[1],'requires_human':True}; key=digest(p)
            c.execute('INSERT OR IGNORE INTO proposals(id,payload) VALUES(?,?)',(key,dump(p)));out.append(p)
    return out
def review(path,id,decision,note):
    if decision not in {'approved','rejected'} or not note.strip():raise ValueError('Review required')
    with db(path) as c:
        if not c.execute("UPDATE proposals SET state=?,note=? WHERE id=? AND state='pending'",(decision,note,id)).rowcount:raise ValueError('Not pending')
def sync_site(path,inventory):
    rows=read_inventory(inventory); archive(inventory,path)
    with db(path) as c:
        c.execute('DELETE FROM site'); c.executemany('INSERT INTO site VALUES(?,?)',[(r['id'],dump(r)) for r in rows])
    return len(rows)
def add_evidence(path,item,asof):
    item=intake(item,asof); key=digest(canonical(item['url']))
    with db(path) as c:c.execute('INSERT OR IGNORE INTO evidence VALUES(?,?,?)',(key,dump(item),int(time.time())))
    return key
def context(path,candidate):
    with db(path) as c:rows=[json.loads(r[0]) for r in c.execute('SELECT payload FROM site')]
    return inspect(candidate,rows)
def series_plan(path,series_id,topic,article_ids):
    if not topic.strip() or not article_ids or len(set(article_ids))!=len(article_ids):raise ValueError('Invalid series')
    with db(path) as c:
        c.execute('BEGIN IMMEDIATE'); rows={r[0]:json.loads(r[1]) for r in c.execute('SELECT * FROM site')}
        if not set(article_ids)<=rows.keys():raise ValueError('Unknown site article')
        old=c.execute('SELECT payload FROM series WHERE id=?',(series_id,)).fetchone(); prior=json.loads(old[0]) if old else None
        ordered=list(dict.fromkeys((prior['article_ids'] if prior else [])+article_ids)); new=[x for x in ordered if not prior or x not in prior['article_ids']]
        p={'id':series_id,'topic':topic,'article_ids':ordered,'new_ids':new,'requires_new_evidence':not bool(new),'links':['https://www.cukurovadefteri.com/yazi/'+x+'.html' for x in ordered],'status':'draft_only'}
        c.execute('INSERT OR REPLACE INTO series VALUES(?,?)',(series_id,dump(p)));return p

def run_once(path,output,inventory=None):
    tick(path); job=claim(path)
    if not job:return None
    out=Path(output);out.mkdir(parents=True,exist_ok=True); kind=job['kind'];state='done'
    try:
        if kind=='research': result={'queries':plan(job['payload']['asof'],history=history(path)),'executed':False};state='blocked'
        elif kind=='site_sync' and inventory and Path(inventory).is_file():result={'indexed':sync_site(path,inventory)}
        elif kind=='source_review':result={'proposals':propose(path)}
        else:result={'reason':'Integration or input not configured','kind':kind};state='blocked'
        target=out/(job['id'].replace(':','-')+'.json');tmp=target.with_suffix('.tmp');tmp.write_text(dump(result));tmp.replace(target)
    except Exception:
        finish(path,job,'failed');raise
    finish(path,job,state);return {'job':job['id'],'state':state}

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',default='data/continuous.sqlite3');p.add_argument('--output',default='data/tasks');p.add_argument('--inventory');p.add_argument('--loop',action='store_true');a=p.parse_args()
    while True:
        try: print(dump(run_once(a.db,a.output,a.inventory)),flush=True)
        except Exception as e: print(dump({'error':type(e).__name__}),flush=True)
        if not a.loop:break
        time.sleep(60)
if __name__=='__main__':main()
