from app.review_queue import render, sync_issue, history, remember
from app.research_memory import store
from app.site_memory import canonical

def fixture():
    items=[dict(url="https://example.org/"+str(n),title="Tarım | haber "+str(n),publisher="Örnek",region="Türkiye" if n==1 else "Avrupa",published="2026-12-06",suggested_category="arastirma",category_reason=["region_fallback"],site_review={"status":"draft_review"}) for n in range(25)]
    items[0]["site_review"]={"status":"review_duplicate","matches":[{"id":"ornek-yazi"}]}
    intake={"candidates":items,"sources":[{"status":"ok"}],"registered_sources":2}
    scoring={"ranked":[{"url":i["url"],"priority_points":25-n,"duplicate_review":n==0} for n,i in enumerate(items)]}
    corroboration={"records":[{"url":items[0]["url"],"possible_matches":[{"publisher":"Diğer","url":"https://other.example/a"}],"independently_verified":False}]}
    return intake,scoring,corroboration

def test_table():
    body,ids=render(*fixture(),set(),"2026-12-06")
    assert len(ids)==20 and "Kaynak başlığı" in body and "https://www.cukurovadefteri.com/yazi/ornek-yazi.html" in body
    assert "doğrulanmadı" in body and "Toplam aday: 25" in body
    assert "https://example.org/19" in body and "https://example.org/24" not in body

def test_turkey_first():
    body,_=render(*fixture(),set(),"2026-12-06")
    assert body.index("## Türkiye")<body.index("## Dünyadan")
    assert "https://example.org/1)" in body.split("## Dünyadan")[0]

class Fake:
    def __init__(self):self.issues=[];self.created=0
    def ensure_label(self):pass
    def list_issues(self):return list(self.issues)
    def create(self,payload):
        self.created+=1
        r=dict(payload,number=self.created,state="open");self.issues.append(r);return r
    def update(self,number,payload):
        r=next(i for i in self.issues if i["number"]==number);r.update(payload);return r

def test_same_day_issue_and_close_previous():
    api=Fake()
    old=sync_issue(api,"2026-12-05","old")
    first=sync_issue(api,"2026-12-06","first")
    second=sync_issue(api,"2026-12-06","updated")
    assert first["number"]==second["number"] and api.created==2
    assert old["state"]=="closed" and second["body"]=="updated"
    assert second["title"]=="İnceleme kuyruğu — 06.12.2026"

def test_previous_day_excluded(tmp_path):
    db=tmp_path/"research.duckdb"
    store(db,[],"2026-12-05")
    identity=canonical("https://example.org/0?utm_source=a")
    remember(db,"2026-12-05",[identity])
    assert history(db,"2026-12-05")==set()
    _,ids=render(*fixture(),history(db,"2026-12-06"),"2026-12-06")
    assert identity not in ids and len(ids)==20

def test_empty():
    body,ids=render(*fixture(),{canonical(i["url"]) for i in fixture()[0]["candidates"]},"2026-12-06")
    assert "Bugün yeni aday yok" in body and not ids
