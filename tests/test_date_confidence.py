import pytest

from app import source_intake as si


def test_aware_dates_become_utc_day_with_high_confidence():
    assert si.date_info("2026-12-08T01:30:00+03:00") == ("2026-12-07", "yüksek")
    assert si.date_info("Tue, 08 Dec 2026 01:30:00 +0300") == ("2026-12-07", "yüksek")
    assert si.date_info("2026-12-07T08:00:00Z") == ("2026-12-07", "yüksek")


def test_naive_or_date_only_is_medium():
    assert si.date_info("2026-12-07T23:00:00") == ("2026-12-07", "orta")
    assert si.date_info("2026-12-07") == ("2026-12-07", "orta")


def test_missing_or_bad_date_rejected():
    for bad in ("", "yarın", None):
        with pytest.raises((ValueError, TypeError)):
            si.date_info(bad)


def test_night_item_from_turkey_not_dropped_as_future():
    raw = b"""<rss><channel><item><title>Bugday hasadi basladi</title><link>https://ex.org/a</link>
    <pubDate>Tue, 08 Dec 2026 01:30:00 +0300</pubDate></item></channel></rss>"""
    src = {"name": "Örnek", "region": "Türkiye", "language": "tr", "topics": ["crops"]}
    items = si.parse_feed(raw, src, "2026-12-07")
    assert len(items) == 1 and items[0]["published"] == "2026-12-07" and items[0]["date_confidence"] == "yüksek"


def test_date_confidence_does_not_create_new_version(tmp_path):
    pytest.importorskip("duckdb")
    from app import research_memory as rm
    item = {"url": "https://ex.org/a", "title": "T", "published": "2026-12-07"}
    rm.store(tmp_path / "db.duckdb", [item], "2026-12-07")
    r = rm.store(tmp_path / "db.duckdb", [item | {"date_confidence": "yüksek"}], "2026-12-08")
    assert r["versions"] == 1
