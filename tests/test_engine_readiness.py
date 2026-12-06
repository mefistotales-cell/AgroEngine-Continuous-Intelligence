import pytest
from app.engine_readiness import save,report
def test_evidence(tmp_path):
    p=tmp_path/"registry.db"
    args=(p,"test","sdk","success","https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/actions/runs/123","No live provider")
    save(*args);save(*args)
    r=report(p)
    assert len(r["evidence"])==1 and not r["production_approved"]
def test_invalid(tmp_path):
    with pytest.raises(ValueError):save(tmp_path/"db","test","sdk","success","https://example.org","fixture")
