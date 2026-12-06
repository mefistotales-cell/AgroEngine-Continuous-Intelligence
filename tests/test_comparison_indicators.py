import pytest
from app.comparison.indicators import catalog,compare,store,read

def obs(region="Türkiye", **kw):
    return dict(dict(metric="crop_yield",unit="kg/da",region=region,period="2025",method="harvested area",source="https://example.org/series",source_record="table 1 row 2",subject="wheat",value=400),**kw)

def test_catalog():
    assert len(catalog())>=12
    assert all(r["turkey_sources"] and r["world_sources"] and r["frequency"] for r in catalog().values())

def test_comparable_and_incompatible():
    world=obs("France",value=500)
    assert compare(world,obs())["percent_difference"]=="-20.0"
    for k,v in [("unit","kg/ha"),("period","2024"),("method","planted area"),("subject","maize")]:
        result=compare(world,obs(**{k:v}))
        assert result["status"]=="incomparable" and k in result["differences"]
        assert "percent_difference" not in result

def test_persistent_and_no_fabrication(tmp_path):
    path=tmp_path/"indicators.duckdb"
    a=obs()
    assert store(path,[a,a])==1
    assert store(path,[obs(value=401)])==2
    assert len(read(path))==2
    with pytest.raises(ValueError):
        store(path,[obs(source="")])
    assert len(read(path))==2
