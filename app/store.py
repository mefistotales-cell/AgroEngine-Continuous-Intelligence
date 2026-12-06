import os, json
from pathlib import Path
from contextlib import contextmanager
import duckdb
@contextmanager
def database():
    path=Path(os.getenv('RESEARCH_DB','data/research.duckdb')); path.parent.mkdir(parents=True,exist_ok=True)
    con=duckdb.connect(str(path))
    try:
        con.execute('CREATE TABLE IF NOT EXISTS research(id VARCHAR PRIMARY KEY, payload JSON, created_at TIMESTAMP DEFAULT current_timestamp)')
        yield con
    finally: con.close()
def save(item):
    with database() as c:
        c.execute('INSERT INTO research(id,payload) VALUES (?,?) ON CONFLICT DO NOTHING',[item['id'],json.dumps(item,ensure_ascii=False)])
def recent():
    with database() as c:
        return [json.loads(r[0]) for r in c.execute('SELECT payload FROM research ORDER BY created_at DESC LIMIT 100').fetchall()]
