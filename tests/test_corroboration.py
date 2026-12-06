from app.corroboration import compare
def item(url,publisher,day="2026-12-06",topic="inputs",title="Gübre fiyatları yükseldi"):
    return dict(url=url,publisher=publisher,published=day,topic=topic,title=title)
def test_possible_match_never_verified():
    rows=compare([item("https://a.example/a","A"),item("https://b.example/b","B")])
    assert len(rows[0]["possible_matches"])==1
    assert not rows[0]["independently_verified"] and not rows[0]["publishable"]
def test_exclusions():
    rows=compare([item("https://a.example/a","A"),item("https://www.a.example/b","B"),item("https://b.example/b","A"),item("https://c.example/c","C",day="2026-11-01"),item("https://d.example/d","D",topic="feed")])
    assert not rows[0]["possible_matches"]
def test_no_match():
    rows=compare([item("https://a.example/a","A"),item("https://b.example/b","B",title="Ayçiçeği hasadı başladı")])
    assert rows[0]["status"]=="no_match_in_sample"
