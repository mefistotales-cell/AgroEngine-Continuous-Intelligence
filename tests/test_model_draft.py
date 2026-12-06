from app.model_draft import generate
def test_headlines_blocked():
    assert generate({"sources":[{"url":"https://example.org"}]})["status"]=="blocked"
def test_mock_model():
    evidence={"review_status":"reviewed","category":"arastirma","sources":[{"url":"https://example.org/a","excerpt":"Synthetic reviewed fixture."}]}
    r=generate(evidence,lambda p:'{"seo_title":"Tarımda yeni araştırma","draft":"Örnek taslak [1]"}')
    assert r["status"]=="editor_review" and not r["publishable"]
    assert r["seo_title"]=="Tarımda yeni araştırma"
    assert r["sources"]==["https://example.org/a"]


def test_provider_selection_and_gemini_request(monkeypatch):
    import json as _json
    from app import model_draft as md
    for k in ("MODEL_PROVIDER", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GEMINI_MODEL"):
        monkeypatch.delenv(k, raising=False)
    assert md.default_provider() is md.claude
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    assert md.default_provider() is md.gemini
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert md.default_provider() is md.claude
    monkeypatch.setenv("MODEL_PROVIDER", "gemini")
    assert md.default_provider() is md.gemini
    monkeypatch.setenv("MODEL_PROVIDER", "openai")
    import pytest
    with pytest.raises(RuntimeError):
        md.default_provider()
    # Model adı tanımlı değilse çağrı yapılmaz
    with pytest.raises(RuntimeError):
        md.gemini({"x": 1})
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    seen = {}

    def fake_post(url, body, headers):
        seen.update(url=url, body=body, headers=headers)
        return {"candidates": [{"content": {"parts": [{"text": _json.dumps({"seo_title": "T", "draft": "D"})}]}}]}

    monkeypatch.setattr(md, "_post", fake_post)
    out = md.gemini({"category": "sorunlar"})
    assert _json.loads(out)["draft"] == "D"
    assert seen["url"].endswith("/models/gemini-test:generateContent") and seen["headers"] == {"x-goog-api-key": "test-key"}
    assert seen["body"]["systemInstruction"]["parts"][0]["text"] == md.SYSTEM
    assert "test-key" not in seen["url"]


def test_network_error_becomes_blocked_not_crash(monkeypatch):
    import urllib.request
    import pytest
    from app import model_draft as md

    def boom(*a, **k):
        raise OSError("down")

    monkeypatch.setattr(urllib.request, "urlopen", boom)
    with pytest.raises(RuntimeError):
        md._post("https://example.invalid", {}, {})
