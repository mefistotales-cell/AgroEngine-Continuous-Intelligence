from app import discovery_pilot as d
def test_photo_candidates(monkeypatch):
    monkeypatch.setattr(d,"fetch_json",lambda *a:{"results":[{"id":"a","title":"Farm","foreign_landing_url":"https://example.org/a","license":"by","url":"https://example.org/a.jpg"},{"id":"b"}]})
    rows=d.photos("farm")
    assert len(rows)==1 and rows[0]["publishable"] is False
    assert rows[0]["status"]=="rights_and_context_review"
def test_paper_candidates(monkeypatch):
    monkeypatch.setattr(d,"fetch_json",lambda *a:{"message":{"items":[{"DOI":"10.1234/example","title":["Farm economics"]},{"title":["Missing DOI"]}]}})
    rows=d.papers("farm")
    assert len(rows)==1 and not rows[0]["publishable"]
