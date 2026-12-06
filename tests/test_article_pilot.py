from app.article_pilot import build
def test_draft():
    base={"sources":{"worldbank_fertilizer":{"status":"ok","url":"https://example.org/data","observations":[{"year":"2024","value":10}]}}}
    draft,report=build(base,{"candidates":[{"title":"News","url":"https://example.org/news"}]},{},{})
    assert "10.00 kg/ha" in draft and "https://example.org/data" in draft
    assert len(report["claims"])==1 and not report["publishable"]
def test_missing():
    draft,report=build({"sources":{}},{},{},{})
    assert not report["claims"] and not report["editorial_verified"]
