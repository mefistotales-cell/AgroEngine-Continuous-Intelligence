from app.research_synthesis import compare,turkey_screen,economic_scenario
def row(**kw):
    return dict(dict(outcome="yield",unit="percent",population="maize",intervention="A",comparator="B",duration="season",effect_measure="relative change",source="https://example.org/study",study_id="a",effect=10,ci_low=5,ci_high=15,review_status="reviewed"),**kw)
def test_conflicting():
    r=compare([row(),row(study_id="b",effect=-10,ci_low=-15,ci_high=-5),row(study_id="c",unit="kg"),row(study_id="d",review_status="pending")])
    assert len(r["groups"])==2 and r["groups"][0]["conflicting_directions"]
    assert len(r["rejected"])==1 and not r["publishable"]
def test_duplicate_and_invalid():
    r=compare([row(),row(),row(study_id="b",ci_low=20)])
    assert len(r["rejected"])==2
    assert r["groups"][0]["pooled_effect"] is None
def test_local_scenario():
    r=turkey_screen({"water":"constraint"})
    assert "water" in r["constraints"] and "local_prices" in r["missing"]
    assert economic_scenario(100,10,8,50)["net_savings"]=="150"
