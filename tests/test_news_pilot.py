from app.news_pilot import parse
def test_feed():
    raw=b'<rss><channel><item><title>Example</title><link>https://example.org/news</link><pubDate>Sun, 06 Dec 2026 12:00:00 GMT</pubDate></item></channel></rss>'
    items=parse(raw,"Example","ABD","2026-12-06")
    assert len(items)==1 and not items[0]["publishable"]
    assert not parse(raw,"Example","ABD","2027-02-01")
