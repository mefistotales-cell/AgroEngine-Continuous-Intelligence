from app.quality_pilot import audit
def test_provenance():
    b={"sources":{"x":{"status":"ok","url":"https://example.org","observations":[{"year":"2024","value":10}]}}}
    a={"claims":[{"indicator":"x","source":"https://example.org","year":"2024","value":10}],"publishable":False}
    r=audit(b,a,{},{},{})
    assert r["matched_observations"]==1 and not r["publishable"]
    a["claims"][0]["value"]=11
    assert audit(b,a,{},{},{})["checks"][0]["status"]=="blocked"
def test_empty():
    r=audit({},{"publishable":True},{},{},{})
    assert not r["publishable"] and all(x["status"]=="blocked" for x in r["checks"])
