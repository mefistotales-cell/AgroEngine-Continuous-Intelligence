from app.comparison.draft_issues import fingerprint, plan, render


def doc(gap="g1", fact="Türkiye 3219.9 kg/ha", status="editor_review"):
    brief = {"gap_id": gap, "category": "sorunlar", "confidence": "orta", "facts": [{"text": fact}],
             "recommendation": {"what": "x"}, "required_sources": ["https://a.example/1"], "seo_phrase": "buğday verimi",
             "outline": ["A"]}
    return {"brief": brief, "draft": {"status": status, "seo_title": "Buğday verimi neden geride?", "draft": "## A\nMetin [1].",
                                      "sources": ["https://a.example/1"], "checks": "geçti", "publishable": False}}


def test_render_marks_unpublished_and_lists_sources():
    title, body, key = render(doc())
    assert title == "Taslak: Buğday verimi neden geride?" and "yayımlanmadı" in body
    assert f"gap=g1 key={key} " in body and "1. https://a.example/1" in body


def test_plan_creates_once_and_replaces_on_new_evidence():
    first = plan([doc()], [])
    assert [a[0] for a in first] == ["create"]
    existing = [{"number": 7, "state": "open", "body": first[0][2]}]
    assert plan([doc()], existing) == []  # aynı girdi: dokunma
    assert plan([doc()], [dict(existing[0], state="closed")]) == []  # editör kapattıysa yeniden açma
    changed = plan([doc(fact="Türkiye 3300 kg/ha")], existing)
    assert changed[0] == ("close", 7) and changed[1][0] == "create"
    assert fingerprint(doc()["brief"]) != fingerprint(doc(fact="yeni")["brief"])


def test_blocked_or_rejected_drafts_not_shown():
    assert plan([doc(status="blocked"), doc(status="rejected")], []) == []


def test_review_shown_in_issue():
    d = doc()
    d["draft"]["independent_review"] = {"verdict": "düzeltilmeli", "issues": ["Kaynaksız iddia"], "writer": "claude", "reviewer": "groq"}
    body = render(d)[1]
    assert "Bağımsız denetim:** düzeltilmeli (claude yazdı, groq denetledi)" in body and "- Kaynaksız iddia" in body
