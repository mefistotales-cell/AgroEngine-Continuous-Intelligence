import pytest
from app.research_network import plan,registry,intake,TOPICS,REGIONS

def test_catalog():
    r=registry(); assert len(r)>=75; assert len({x['name'] for x in r})==len(r)
    assert set(x['region'] for x in r)==set(REGIONS)
def test_coverage():
    p=plan('2026-12-06'); assert {(x['region'],x['topic']) for x in p if x['kind']=='discovery'}=={(r,t) for r in REGIONS for t in TOPICS}
def test_languages():
    p=plan('2026-12-06'); assert {'pt','es','de','fr','tr','zh','ja'}<={x['language'] for x in p}
def test_rotation():
    a=plan('2026-12-06',topics=['market'],regions=['ABD']); b=plan('2026-12-06',topics=['market'],regions=['ABD'],history={x['source']:100 for x in a if x['source']}); assert [x['source'] for x in a]!=[x['source'] for x in b]
def test_dates():
    assert all(x['since']=='2026-11-07' for x in plan('2026-12-06'))
def test_intake():
    x=dict(url='https://example.org/a',publisher='Example',title='Test',published='2026-12-01',region='ABD',topic='feed'); assert not intake(x,'2026-12-06')['publishable']
    with pytest.raises(ValueError): intake(dict(x,published='2026-10-01'),'2026-12-06')
def test_no_implicit_publish():
    import json
    from app.research_network import ROOT
    assert json.loads((ROOT/"config/research.json").read_text())["publish_enabled"] is False
    for s in registry():
        if s["enabled"]:
            assert s["status"]=="ok" and (s.get("feed_url") or s.get("sitemap_url") or s.get("sitemap_urls") or s.get("api") or s.get("liste_url"))
        else:
            assert s["status"]=="manual_review"
    assert not intake(dict(url="https://example.org/a",publisher="Example",title="Test",published="2026-12-01",region="ABD",topic="feed"),"2026-12-06")["publishable"]


def test_every_registered_language_has_search_terms():
    from app.research_network import TERMS, TOPICS, registry
    for s in registry():
        assert s["language"] in TERMS and len(TERMS[s["language"]]) == len(TOPICS), s["name"]
