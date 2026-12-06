from app.model_draft import generate
def test_headlines_blocked():
    assert generate({"sources":[{"url":"https://example.org"}]})["status"]=="blocked"
def test_mock_model():
    evidence={"review_status":"reviewed","category":"arastirma","sources":[{"url":"https://example.org/a","excerpt":"Synthetic reviewed fixture."}]}
    r=generate(evidence,lambda p:"Örnek taslak [1]")
    assert r["status"]=="editor_review" and not r["publishable"]
    assert r["sources"]==["https://example.org/a"]
