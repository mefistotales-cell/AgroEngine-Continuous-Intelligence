import pytest
from app.category_map import classify_topic, TOPIC_ROUTES
from app.source_intake import parse_feed

@pytest.mark.parametrize("title,summary,expected",[
    ("Gübre fiyatları","", "inputs"),
    ("Dairy cattle health","", "livestock"),
    ("Precision agriculture","New sensor technology","technology"),
    ("Fertilizante","", "inputs"),
    ("Futtermittel","", "feed"),
    ("Élevage","", "livestock"),
    ("Harvest news","Export markets","trade"),
    ("Haber","Yeni traktör","machinery"),
])
def test_topic(title,summary,expected):
    result=classify_topic(title,summary,["policy"])
    assert result["topic"]==expected
    assert result["topic_reason"]!=["publisher_fallback"]
    assert result["topic_review_required"] is True

def test_fallback():
    assert classify_topic("Unknown headline","",["invalid","science"])["topic"]=="science"
    assert classify_topic("Unknown headline","",[])["topic"] in TOPIC_ROUTES

def test_feed_topic_from_article_not_publisher():
    raw=b'<rss><channel><item><title>Fertilizer report</title><link>https://example.org/a</link><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
    source={"name":"Fixture","region":"ABD","language":"en","topics":["policy"]}
    item=parse_feed(raw,source,"2026-12-06")[0]
    assert item["topic"]=="inputs"
    assert item["suggested_category"]=="dunyadan"
    assert item["publishable"] is False
