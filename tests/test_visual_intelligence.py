import pytest
from app.visual_intelligence import photo, chart, farm_margin, savings, percent_change, plan

def test_margin():
    assert farm_margin(100,18,15)["margin"]=="300"
    assert farm_margin(100,12,15)["margin"]=="-300"
    with pytest.raises(ValueError): farm_margin(-1,12,15)
def test_savings():
    assert savings(100,10,8,50)["net_savings"]=="150"
    assert percent_change(100,125)==25
    with pytest.raises(ValueError): percent_change(0,125)
def test_image():
    x=dict(kind="illustration",digest="a",alt="Tarla",caption="Örnek",generator="model")
    assert not photo(x)["publishable"]
    with pytest.raises(ValueError): photo(x,["a"])
    with pytest.raises(ValueError): photo(dict(x,kind="documentary",source="http://example.org",author="A",license="CC BY",location="TR",captured="2026-01-01",rights_evidence="https://example.org"))
def test_chart():
    a=dict(label="Ocak",value=10,unit="TL",source="https://example.org",date="2026-01-01")
    b=dict(a,label="Şubat",value=20,date="2026-02-01")
    assert chart([a,b],"Fiyat","TL")["accessible_table"]
    with pytest.raises(ValueError): chart([a,dict(b,unit="USD")],"Fiyat","TL")
    with pytest.raises(ValueError): chart([b,a],"Fiyat","TL")
def test_plan():
    p=plan("Hayvancılık",["Giriş","Veri"],True)
    assert [i["type"] for i in p["items"]]==["documentary_photo","chart","calculator"]
    assert not p["publishable"]
