from app.research_scoring import rank, technical_notice

WEIGHTS=dict(turkey_fit=30,cost_reduction=20,farmer_benefit=20,evidence=10,innovation=5,content_value=15)

def candidate(n, **kw):
    return dict(dict(url=f"https://example.org/{n}",title="Farm input prices",topic="market",topic_reason=["price"],region="Avrupa",published="2026-12-06",suggested_category="dunyadan"),**kw)

def test_age_and_comparability():
    rows=rank([candidate(1),candidate(2,published="2026-11-28"),candidate(3,topic_reason=["publisher_fallback"])],[],[],WEIGHTS,"2026-12-06")
    scores={r["url"]:r["priority_points"] for r in rows}
    assert scores["https://example.org/1"]>scores["https://example.org/2"]
    assert scores["https://example.org/1"]>scores["https://example.org/3"]

def test_notice_score_zero():
    for title in ("Tatbikat Hk.","Test takvimi","Duyuru","Bakım çalışması"):
        item=candidate(1,title=title)
        assert technical_notice(item)
        assert rank([item],[],[],WEIGHTS,"2026-12-06")[0]["priority_points"]==0
