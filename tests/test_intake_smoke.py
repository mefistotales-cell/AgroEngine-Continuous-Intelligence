"""Ağsız duman testi: PR kontrolünde canlı kaynak okumak yerine sabit bir RSS örneği ayrıştırılır ve sınıflandırılır."""
from pathlib import Path

from app.source_intake import parse_feed

FEED = Path(__file__).parent / "fixtures/intake/sample_feed.xml"
SOURCE = {"name": "Örnek Kaynak", "region": "Türkiye", "language": "tr", "topics": ["policy"]}


def test_fixture_feed_parses_and_classifies():
    items = parse_feed(FEED.read_bytes(), SOURCE, "2026-12-08")
    assert [i["url"] for i in items] == ["https://www.example.gov.tr/haber/1", "https://www.example.gov.tr/haber/2"]
    cats = {i["url"][-1]: i["suggested_category"] for i in items}
    assert cats == {"1": "hava-ve-iklim", "2": "destekler-ve-mevzuat"}
    assert all(i["publisher"] == "Örnek Kaynak" and i["category_review_required"] for i in items)
