import hashlib, json
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
CONFIG=json.loads((Path(__file__).resolve().parents[1]/'config/research.json').read_text())
def normalize(item):
    for key in ('title','url','category','region','published','summary'):
        if not isinstance(item.get(key),str) or not item[key].strip(): raise ValueError('Eksik alan: '+key)
    u=urlsplit(item['url'])
    if u.scheme!='https' or not u.hostname or u.username or u.password: raise ValueError('HTTPS kaynak gerekli')
    if item['category'] not in CONFIG['categories'] or item['region'] not in CONFIG['regions']: raise ValueError('Kategori veya bölge geçersiz')
    if date.fromisoformat(item['published'])>date.today(): raise ValueError('Gelecek tarih')
    clean={k:item[k].strip() for k in ('title','url','category','region','published','summary')}
    clean['id']=hashlib.sha256(clean['url'].encode()).hexdigest()
    clean['status']='draft'
    clean['demo']=bool(item.get('demo',False))
    return clean

def score(values):
    total=0
    for k,w in CONFIG['weights'].items():
        v=values.get(k,0)
        if type(v) not in (float,int) or not 0<=v<=5: raise ValueError('Puan 0–5 olmalı')
        total+=v*w/5
    return round(total,2)
