import json

from app import source_discovery as sd

RSS = b'<?xml version="1.0"?><rss version="2.0"><channel><title>x</title><item><title>Wheat news</title><link>https://ex.org/a</link><pubDate>Mon, 07 Dec 2026 08:00:00 GMT</pubDate></item></channel></rss>'
SRC = {"name": "Ex", "homepage": "https://ex.org/", "region": "Avrupa", "language": "en", "kind": "media", "topics": ["crops"]}


def fake(pages):
    def f(url, hosts):
        assert sd.allowed(url, hosts), url
        if url not in pages:
            raise ValueError("HTTP 404")
        return pages[url], url
    return f


def test_verifies_feed_from_common_path_after_homepage_without_link():
    pages = {"https://ex.org/robots.txt": b"User-agent: *\nAllow: /", "https://ex.org/": b"<html></html>", "https://ex.org/feed": RSS}
    r = sd.verify(SRC, fake(pages))
    assert r["status"] == "verified" and r["feed_url"] == "https://ex.org/feed" and r["items"] == 1


def test_homepage_link_alternate_preferred():
    home = b'<link rel="alternate" type="application/rss+xml" href="/news.xml">'
    pages = {"https://ex.org/robots.txt": b"", "https://ex.org/": home, "https://ex.org/news.xml": RSS}
    assert sd.verify(SRC, fake(pages))["feed_url"] == "https://ex.org/news.xml"


def test_robots_disallow_and_missing_robots_fail():
    pages = {"https://ex.org/robots.txt": b"User-agent: *\nDisallow: /", "https://ex.org/feed": RSS}
    assert "yasaklıyor" in sd.verify(SRC, fake(pages))["reason"]
    assert sd.verify(SRC, fake({}))["status"] == "failed"


def test_html_or_empty_feed_not_verified():
    pages = {"https://ex.org/robots.txt": b"", "https://ex.org/": b"<html/>", "https://ex.org/feed": b"<html>not a feed</html>",
             "https://ex.org/rss": b'<rss><channel><title>t</title></channel></rss>'}
    r = sd.verify(SRC, fake(pages))
    assert r["status"] == "failed" and "bulunamadı" in r["reason"]


def test_pool_dedupes_and_skips_active(tmp_path):
    reg = [dict(SRC, status="ok", feed_url="https://ex.org/feed", enabled=True),
           dict(SRC, name="Off", homepage="https://off.org/", status="manual_review", feed_url=None, enabled=False)]
    cands = {"candidates": [dict(SRC, name="Dup", homepage="https://www.ex.org/"), dict(SRC, name="New", homepage="https://new.org/"),
                            dict(SRC, name="New2", homepage="https://new.org/")]}
    (tmp_path / "r.json").write_text(json.dumps(reg))
    (tmp_path / "c.json").write_text(json.dumps(cands))
    rows, active = sd.pool(tmp_path / "c.json", tmp_path / "r.json")
    assert [r["name"] for r in rows] == ["Off", "New"] and active == 1


def test_candidate_pool_is_large_and_unique():
    data = json.load(open("config/source_candidates.json"))["candidates"]
    homes = [c["homepage"] for c in data]
    assert len(data) >= 250 and len(homes) == len(set(homes))
    assert len({c["language"] for c in data}) >= 15 and all(h.startswith("https://") for h in homes)


def test_feed_dates_compare_chronologically():
    raw = b"""<rss><channel>
    <item><title>A</title><link>https://ex.org/a</link><pubDate>Wed, 02 Dec 2026 08:00:00 GMT</pubDate></item>
    <item><title>B</title><link>https://ex.org/b</link><pubDate>Mon, 07 Dec 2026 08:00:00 GMT</pubDate></item>
    </channel></rss>"""
    assert sd.feed_stats(raw) == (2, "2026-12-07T08:00:00Z")


def test_feed_dates_offsets_and_invalid():
    raw = b"""<feed xmlns="http://www.w3.org/2005/Atom">
    <entry><title>A</title><link href="https://ex.org/a"/><updated>2026-12-07T10:00:00+03:00</updated></entry>
    <entry><title>B</title><link href="https://ex.org/b"/><updated>2026-12-07T08:00:00Z</updated></entry>
    <entry><title>C</title><link href="https://ex.org/c"/><updated>invalid</updated></entry>
    </feed>"""
    assert sd.feed_stats(raw) == (3, "2026-12-07T08:00:00Z")
    assert sd.parse_feed_date("2026-12-07T09:00:00") is None
    assert sd.parse_feed_date("") is None
