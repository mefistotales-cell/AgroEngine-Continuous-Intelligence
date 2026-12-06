from app import multilingual_pilot as m
def test_language_not_inferred(monkeypatch):
    monkeypatch.setattr(m,"fetch_json",lambda *a:{"message":{"items":[{"DOI":"10.1/A","title":["Farm"],"language":"en"},{"DOI":"10.1/B","title":["Unknown"]}]}})
    r=m.discover("tr","tarım")
    assert r[0]["language_match"] is False
    assert r[1]["language_match"] is None
    assert all(not x["publishable"] for x in r)
