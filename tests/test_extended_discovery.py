from app import extended_discovery as e
def test_paper(monkeypatch):
    monkeypatch.setattr(e,"fetch",lambda *a:{"resultList":{"result":[{"id":"1","source":"MED","title":"Research","abstractText":"text"}]}})
    r=e.europe_pmc("farm")
    assert len(r)==1 and r[0]["abstract_available"] and not r[0]["publishable"]
def test_engine(monkeypatch):
    monkeypatch.setattr(e,"fetch",lambda *a:{"items":[{"full_name":"example/research","html_url":"https://github.com/example/research","license":None}]})
    r=e.github_candidates("research","2026-12-06")
    assert len(r)==1 and r[0]["license"] is None and not r[0]["install"]
