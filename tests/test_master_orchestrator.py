import pytest
from app.master_orchestrator import start,record,report,GRAPH

def test_missing_and_gates(tmp_path):
    p=tmp_path/"db";start(p,"a","Süt");start(p,"a","Süt")
    assert set(report(p,"a")["ready"])=={"coverage","site_inventory"}
    with pytest.raises(ValueError):record(p,"a","publication","done","url","editor")
    with pytest.raises(ValueError):record(p,"a","coverage","not_applicable","none","editor")
    record(p,"a","coverage","failed","timeout","worker")
    assert report(p,"a")["blocked"]==["coverage"]
    record(p,"a","coverage","done","coverage report","worker")
    assert "source_discovery" in report(p,"a")["ready"]
def test_full_graph(tmp_path):
    p=tmp_path/"db";start(p,"a","Yem")
    for step in GRAPH:
        record(p,"a",step,"not_applicable" if step=="charts" else "done","fixture only","test")
    assert report(p,"a")["complete"]
def test_persistence_and_identity(tmp_path):
    p=tmp_path/"db";start(p,"a","Tarım")
    record(p,"a","site_inventory","done","fixture","test")
    assert report(p,"a")["states"]["site_inventory"]=="done"
    with pytest.raises(ValueError):start(p,"a","Başka")
    with pytest.raises(ValueError):record(p,"a","site_inventory","done","again","test")
