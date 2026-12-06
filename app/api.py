import os, secrets
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import HTMLResponse
from app.core import CONFIG
from app.workflow import ingest, records, transition, audit, export_archive
app=FastAPI(title='Çukurova Defteri Research Pro',version='0.2',docs_url=None,redoc_url=None)
def auth(x_admin_token: str = Header(default='')):
    token=os.getenv('ADMIN_TOKEN','')
    if len(token)<24 or not secrets.compare_digest(token,x_admin_token): raise HTTPException(401,'Yönetici anahtarı gerekli')
@app.get('/',response_class=HTMLResponse)
def home(): return Path(__file__).with_name('dashboard.html').read_text()
@app.get('/health')
def health(): return {'status':'ok','publish_enabled':False,'mode':'editorial'}
@app.get('/categories',dependencies=[Depends(auth)])
def categories(): return CONFIG['categories']
@app.get('/drafts',dependencies=[Depends(auth)])
def drafts(): return records()
@app.post('/drafts',dependencies=[Depends(auth)])
def create(item:dict):
    try: return ingest(item)
    except (ValueError,TypeError,AttributeError) as e: raise HTTPException(422,str(e))
@app.post('/drafts/{id}/transition',dependencies=[Depends(auth)])
def change(id:str,item:dict):
    try: return transition(id,item['action'],item.get('note',''),item.get('evidence'))
    except KeyError: raise HTTPException(404,'Kayıt veya işlem bulunamadı')
    except (ValueError,TypeError,AttributeError) as e: raise HTTPException(422,str(e))
@app.get('/audit',dependencies=[Depends(auth)])
def history(): return audit()
@app.post('/archive',dependencies=[Depends(auth)])
def archive():
    try: return {'archived':export_archive()}
    except ImportError: raise HTTPException(503,'DuckDB kurulu değil')

@app.post('/drafts/{id}/analysis',dependencies=[Depends(auth)])
def analyze(id:str,item:dict):
    from app.policy import build
    from app.workflow import db
    import json
    with db() as c:
        row=c.execute('SELECT payload FROM records WHERE id=?',(id,)).fetchone()
    if not row: raise HTTPException(404,'Kayıt bulunamadı')
    try: return build(json.loads(row[0]),item.get('observations'),item.get('scenarios'))
    except (ValueError,TypeError,KeyError,AttributeError) as e: raise HTTPException(422,str(e))
