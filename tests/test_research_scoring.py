import pytest
from app.research_scoring import rank
W={"turkey_fit":25,"cost_reduction":25,"farmer_benefit":20,"evidence":15,"innovation":10,"content_value":5}
def item(url,region="Türkiye",duplicate=False):
    return dict(url=url,title="Test",topic="inputs",suggested_category="arastirma",region=region,published="2026-12-06",site_review={"status":"review_duplicate" if duplicate else "draft_review"})
def test_no_invented_benefits():
    r=rank([item("https://a.example/a")],[],[],W,"2026-12-06")[0]
    assert r["criteria"]["cost_reduction"] is None
    assert r["criteria"]["farmer_benefit"] is None
    assert r["priority_points"]==30 and not r["publishable"]
def test_duplicate_held():
    a=item("https://a.example/a",duplicate=True)
    b=item("https://b.example/b",region="ABD")
    r=rank([a,b],[],[],W,"2026-12-06")
    assert r[-1]["status"]=="hold_duplicate"
def test_readability_not_verification():
    a=item("https://a.example/a")
    r=rank([a],[{"url":a["url"],"status":"ok"}],[{"url":a["url"],"possible_matches":[{}]}],W,"2026-12-06")[0]
    assert r["priority_points"]==37.5 and r["possible_corroboration"] and not r["publishable"]
def test_weights():
    with pytest.raises(ValueError):rank([],[],[],{}, "2026-12-06")
