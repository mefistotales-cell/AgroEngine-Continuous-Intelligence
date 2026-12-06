from app import evidence_pilot as e
def test_screening(monkeypatch):
    row={"id":"123","source":"MED","doi":"10.1/example","title":"<b>Farm</b>","abstractText":"Yield rose 10%."}
    monkeypatch.setattr(e,"fetch",lambda *a:{"resultList":{"result":[row,row,{"id":"2","title":"No abstract"}]}})
    d=e.dossier("farm")
    assert d["distinct_records"]==1
    assert d["entries"][0]["numeric_evidence_present"]
    assert not d["entries"][0]["claims_verified"]
    assert not d["publishable"]
