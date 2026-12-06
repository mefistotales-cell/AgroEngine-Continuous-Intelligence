import json, pytest
from app.continuous import *
def test_tick(tmp_path):
 p=tmp_path/'db';assert tick(p,100)==len(SCHEDULE);assert tick(p,100)==0
 j=claim(p,100,10); assert j['attempt']==1; j2=claim(p,111,10);assert j2['id']==j['id'];assert j2['attempt']==2
 with pytest.raises(ValueError):finish(p,j,'done')
 finish(p,j2,'done')
def test_feedback(tmp_path):
 p=tmp_path/'db'
 for i in range(3):feedback(p,'USDA AMS','duplicate','editor review',str(i))
 feedback(p,'USDA AMS','duplicate','same event','2'); assert history(p)['USDA AMS']==3
 x=propose(p)[0];assert x['requires_human'];review(p,digest(x),'approved','check feed');
 with pytest.raises(ValueError):review(p,digest(x),'approved','again')
def test_site_series(tmp_path):
 p=tmp_path/'db'; f=tmp_path/'inventory.json'; f.write_text(json.dumps({'yazilar':[{'id':'old','baslik':'Süt yem maliyeti','tarih':'2026-09-01','kategori':'arastirma'},{'id':'new','baslik':'Süt yem maliyeti değişti','tarih':'2026-12-01','kategori':'arastirma'}]}));assert sync_site(p,f)==2
 a=series_plan(p,'milk','Süt',['old']);assert a['new_ids']==['old']; b=series_plan(p,'milk','Süt',['new']);assert b['article_ids']==['old','new']; assert series_plan(p,'milk','Süt',['new'])['requires_new_evidence']
 with pytest.raises(ValueError):series_plan(p,'milk','Süt',['unknown'])
 assert context(p,{'id':'old','baslik':'Süt yem maliyeti','tarih':'2026-09-01','kategori':'arastirma'})['status']=='review_duplicate'
def test_evidence(tmp_path):
 p=tmp_path/'db'; x=dict(url='https://example.org/a?utm_source=test',publisher='Example',title='Test',published='2026-12-01',region='ABD',topic='feed');a=add_evidence(p,x,'2026-12-06');assert a==add_evidence(p,dict(x,url='https://example.org/a'),'2026-12-06')
def test_blocked(tmp_path):
 p=tmp_path/'db';o=tmp_path/'out';r=run_once(p,o);assert r['state']=='blocked';assert len(list(o.glob('*.json')))==1
