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


def test_ay_gun_tarihi_yalniz_beyanla_ve_tahminsiz():
    # USPTO rss.xml: 'Sat, 12/12/2026 - 09:47' (ABD ay/gün sırası); kaynak beyan etmeden çözülmez
    assert si.ay_gun_tarihi("Sat, 12/12/2026 - 09:47") == "2026-12-12"
    assert si.ay_gun_tarihi("Thu, 12/10/2026 - 14:09") == "2026-12-10"
    assert si.ay_gun_tarihi("03/04/2026") == "2026-03-04"
    assert si.date_info(si.ay_gun_tarihi("Fri, 12/11/2026 - 06:37")) == ("2026-12-11", "orta")
    # RFC 822 ya da ISO tarih olduğu gibi geçer
    assert si.ay_gun_tarihi("Sat, 12 Dec 26 09:47:00 -0500") == "Sat, 12 Dec 26 09:47:00 -0500"
    with pytest.raises(ValueError):  # 13. ay yok: gün/ay sanılıp çevrilmez
        si.ay_gun_tarihi("13/12/2026")
    with pytest.raises(ValueError):  # 12 Aralık 2026 cumartesidir; yazılı gün uyuşmazsa tarih tahmin edilmez
        si.ay_gun_tarihi("Mon, 12/12/2026 - 09:47")
    with pytest.raises(ValueError):  # beyan yoksa bu biçim çözülmez
        si.date_info("Sat, 12/12/2026 - 09:47")


def test_build_item_ay_gun_beyani():
    src = {"name": "USPTO", "region": "ABD", "language": "en", "topics": ["technology"], "tarih_sirasi": "ay_gun"}
    oge = si.build_item(src, "2026-12-13", "https://www.uspto.gov/x", "Plant patents for crop varieties",
                        "Fri, 12/11/2026 - 06:37", "")
    assert oge["published"] == "2026-12-11" and oge["date_confidence"] == "orta"
    with pytest.raises(ValueError):
        si.build_item({**src, "tarih_sirasi": None}, "2026-12-13", "https://www.uspto.gov/x",
                      "Plant patents for crop varieties", "Fri, 12/11/2026 - 06:37", "")
