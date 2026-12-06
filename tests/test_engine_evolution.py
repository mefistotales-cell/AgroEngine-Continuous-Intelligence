import pytest
from app.engine_evolution import register, benchmark, approve, promote, route, rollback, score, WEIGHTS

def metrics(v): return {k:v for k in WEIGHTS}
def test_score():
    assert score(metrics(80))==80
    with pytest.raises(ValueError): score({"accuracy":100})
    with pytest.raises(ValueError): score(metrics(float("nan")))
def test_gates(tmp_path):
    p=tmp_path/"db"; register(p,"a","search","https://example.org/a","1")
    with pytest.raises(ValueError): approve(p,"a",security=True,license=True,compatibility=True,note="review")
    benchmark(p,"a","suite","tr",metrics(70),"fixture")
    with pytest.raises(ValueError): approve(p,"a",security=False,license=True,compatibility=True,note="review")
    assert route(p,"search","tr","suite")==[]
def test_upgrade_and_fallback(tmp_path):
    p=tmp_path/"db"
    for id,v in [("a",70),("b",90),("c",91)]:
        register(p,id,"search","https://example.org/"+id,"1")
        benchmark(p,id,"suite","tr",metrics(v),"fixture")
        approve(p,id,security=True,license=True,compatibility=True,note="review")
    promote(p,"a","suite","tr")
    promote(p,"b","suite","tr")
    assert route(p,"search","tr","suite")[0]=="b"
    with pytest.raises(ValueError): promote(p,"c","suite","tr")
    assert "b" not in route(p,"search","tr","suite",["b"])
    assert route(p,"search","pt","suite")==[]
    rollback(p,"a","suite","tr","regression")
    assert route(p,"search","tr","suite")[0]=="a"
