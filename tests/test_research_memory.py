from app.research_memory import store

def test_repeated_intake(tmp_path):
    db=tmp_path/"research.duckdb"
    item={"url":"https://example.org/a","title":"Test"}
    store(db,[item],"2026-12-05")
    r=store(db,[item,item],"2026-12-06")
    assert r["unique_articles"]==1
    assert r["versions"]==1
    assert r["daily_sightings"]==2
    assert not r["publish_enabled"]

def test_revision(tmp_path):
    db=tmp_path/"research.duckdb"
    item={"url":"https://example.org/a","title":"First"}
    store(db,[item],"2026-12-05")
    r=store(db,[{**item,"title":"Updated"}],"2026-12-06")
    assert r["unique_articles"]==1 and r["versions"]==2

def test_editorial_review_is_not_revision(tmp_path):
    db=tmp_path/"research.duckdb"
    item={"url":"https://example.org/a","title":"Test"}
    store(db,[{**item,"site_review":{"status":"draft_review"}}],"2026-12-05")
    r=store(db,[{**item,"site_review":{"status":"review_duplicate"}}],"2026-12-06")
    assert r["versions"]==1
