import json
from app.integration import build_plan,inspect_site,visual_preview,status
def test_shared_plan(tmp_path):
    db=tmp_path/"db"
    p=build_plan(db,"r","Süt","2026-12-06")
    assert p["coverage_planned"]==p["coverage_expected"]
    assert p["workflow"]["states"]["source_discovery"]=="blocked"
    assert not p["workflow"]["publication_ready"]
    f=tmp_path/"site.json";f.write_text(json.dumps({"yazilar":[{"id":"old","baslik":"Süt","tarih":"2026-01-01","kategori":"arastirma"}]}))
    assert inspect_site(db,"r",f)==1
    s=status(db,"r")
    assert s["workflow"]["states"]["site_inventory"]=="done"
    assert not s["publish_enabled"]
    assert not any(s["approved_routes"].values())
def test_preview():
    v=visual_preview("Hayvancılık",["Süt"],margin={"quantity":100,"price":19,"unit_cost":16})
    assert v["margin"]["margin"]=="300"
    assert not v["publishable"]
