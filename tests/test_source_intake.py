from app.source_intake import parse_feed,Links,allowed
from app.category_map import category,TOPIC_ROUTES,CATEGORIES,LABEL_TOPICS
from app.research_network import TOPICS
def test_rss():
    s={"name":"Fixture","region":"Türkiye","language":"tr","topics":["policy"]}
    raw=b'<rss><channel><item><title>Ciftciye destek</title><link>https://example.org/a</link><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
    r=parse_feed(raw,s,"2026-12-06")
    assert len(r)==1 and r[0]["suggested_category"]=="destekler-ve-mevzuat" and not r[0]["publishable"]
def test_atom():
    s={"name":"Fixture","region":"ABD","language":"en","topics":["production"]}
    raw=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Farm</title><link href="https://example.org/a"/><published>2026-12-06T10:00:00Z</published></entry><entry><title>Undated</title></entry></feed>'
    assert len(parse_feed(raw,s,"2026-12-06"))==1
def test_mapping():
    assert set(TOPICS)==set(TOPIC_ROUTES)
    assert all(category(t,"Türkiye") in CATEGORIES for t in LABEL_TOPICS)
    assert category("production","ABD")=="dunyadan"
def test_discovery_and_security():
    p=Links();p.feed('<link rel="alternate" type="application/rss+xml" href="/feed">')
    assert p.feeds==["/feed"]
    assert not allowed("https://other.example/feed",{"example.org"})

def test_saved_feed_skips_discovery(monkeypatch):
    from app import source_intake as s
    calls=[]
    url="https://example.org/feed"
    raw=b'<rss><channel><item><title>Farm</title><link>https://example.org/a</link><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
    def fetch(u,hosts):
        calls.append(u)
        return raw,u
    monkeypatch.setattr(s,"fetch",fetch)
    result=s.read_source({"name":"Fixture","homepage":"https://example.org/","feed_url":url,"topics":["production"],"language":"tr","region":"Türkiye"},"2026-12-06")
    assert result["status"]=="ok" and calls==[url]
