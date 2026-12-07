import pytest
import json
from app.comparison.indicators import catalog,compare,store,read,run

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

def test_run_stores_versions_from_files(tmp_path):
    db=tmp_path/"research.duckdb"
    curated=tmp_path/"curated.json"
    curated.write_text(json.dumps({"observations":[obs()],"known_data_gaps":[]}))
    faostat=tmp_path/"faostat.json"
    faostat.write_text(json.dumps({"status":"ok","observations":[obs("France",value=500,source="https://www.fao.org/faostat/")]}))
    missing=tmp_path/"absent.json"
    report=run(db,[curated,faostat,missing],tmp_path)
    assert (report["status"],report["input"],report["new"],report["stored_total"])==("ok",2,2,2)
    assert report["missing_files"]==[str(missing)]
    assert report["by_source"]=={"example.org":1,"www.fao.org":1}
    assert report["publish_enabled"] is False
    assert json.loads((tmp_path/"indicator-store.json").read_text())["stored_total"]==2
    # Aynı dosyalar yeniden: yeni satır yok. Değer değişirse yeni sürüm eklenir, eskisi kalır.
    assert run(db,[curated,faostat])["new"]==0
    curated.write_text(json.dumps({"observations":[obs(value=410)]}))
    again=run(db,[curated])
    assert (again["new"],again["stored_total"])==(1,3)
    assert sorted(r["value"] for r in read(db) if r["region"]=="Türkiye")==["400","410"]

def test_run_empty_does_not_touch_archive_and_invalid_stops(tmp_path):
    db=tmp_path/"research.duckdb"
    assert run(db,[tmp_path/"none.json"])["status"]=="empty"
    assert not db.exists()
    bad=tmp_path/"bad.json"
    bad.write_text(json.dumps([obs(source="http://insecure.example.org")]))
    with pytest.raises(ValueError):
        run(db,[bad])
