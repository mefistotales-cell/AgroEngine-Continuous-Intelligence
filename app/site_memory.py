"""Read-only site inventory and conservative duplicate/series suggestions."""
import json, re, sqlite3, unicodedata, hashlib
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl, urlencode
from datetime import date
from contextlib import closing
from app.category_map import CATEGORIES
BASE='https://www.cukurovadefteri.com'
def tokens(s):
    s=unicodedata.normalize('NFKC',s.casefold()).replace('ı','i').replace('\u0307','')
    return set(re.findall(r'\w+',s))
def canonical(s):
    p=urlsplit(s)
    return p.hostname.lower()+p.path.rstrip('/')+'?'+urlencode(sorted((k,v) for k,v in parse_qsl(p.query) if not k.startswith('utm_') and k not in {'fbclid','gclid'})) if p.hostname else s

def similarity(a,b):
    x,y=tokens(a),tokens(b)
    exact=len(x&y)/max(1,len(x|y))
    def grams(words):
        return {w[i:i+3] for w in words if len(w)>=3 for i in range(len(w)-2)}
    gx,gy=grams(x),grams(y)
    fuzzy=2*len(gx&gy)/max(1,len(gx)+len(gy))
    # Only a review signal; never automatically delete an article.
    return max(exact,0.85*fuzzy)

def read_inventory(path):
    d=json.loads(Path(path).read_text())
    rows=d['yazilar']; seen=set()
    for r in rows:
        if not re.fullmatch(r'[a-z0-9-]+',r['id']) or r['id'] in seen: raise ValueError('Geçersiz veya çift kimlik')
        seen.add(r['id'])
    return rows

def archive(path,db_path):
    rows=read_inventory(path)
    with closing(sqlite3.connect(db_path)) as c, c:
        c.execute('CREATE TABLE IF NOT EXISTS site_versions(id TEXT, digest TEXT, payload TEXT, recorded TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(id,digest))')
        for r in rows:
            payload=json.dumps(r,ensure_ascii=False,sort_keys=True)
            c.execute('INSERT OR IGNORE INTO site_versions(id,digest,payload) VALUES(?,?,?)',(r['id'],hashlib.sha256(payload.encode()).hexdigest(),payload))
    return len(rows)

def inspect(candidate,rows):
    # None: kural tutmadı, kategoriyi editör seçecek (category_map.classify). Bilinmeyen kategori yine reddedilir.
    if candidate['kategori'] is not None and candidate['kategori'] not in CATEGORIES: raise ValueError('Mevcut olmayan kategori')
    date.fromisoformat(candidate['tarih'])
    links={canonical(x['url']) for x in candidate.get('kaynaklar',[]) if x.get('url')}
    matches=[]; related=[]
    for r in rows:
        score=similarity(candidate['baslik'],r['baslik'])
        shared=links & {canonical(x['url']) for x in r.get('kaynaklar',[]) if x.get('url')}
        # Shared source alone is a review signal, not proof of identical events.
        if r['id']==candidate['id'] or score>=.72 or shared: matches.append({'id':r['id'],'score':score,'shared_source':bool(shared)})
        if score>=.15 or shared: related.append({'id':r['id'],'url':BASE+'/yazi/'+r['id']+'.html','title':r['baslik'],'date':r['tarih'],'score':score})
    return {'status':'review_duplicate' if matches else 'draft_review','matches':matches,'related':sorted(related,key=lambda x:x['score'],reverse=True)[:12]}
