from app.source_intake import parse_feed,Links,allowed
from app.category_map import category,TOPIC_ROUTES,CATEGORIES,LABEL_TOPICS
from app.research_network import TOPICS
def test_rss():
    s={"name":"Fixture","region":"Türkiye","language":"tr","topics":["policy"]}
    raw=b'<rss><channel><item><title>Ciftciye destek</title><link>https://example.org/a</link><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
    r=parse_feed(raw,s,"2026-12-06")
    assert len(r)==1 and r[0]["suggested_category"]=="destekler-ve-mevzuat" and not r[0]["publishable"]
def test_feed_with_html_named_entities():
    """V4 §18: TÜSEDAD akışı "undefined entity" ile düşüyordu (RSS içinde HTML adlı varlıkları)."""
    s={"name":"Fixture","region":"Türkiye","language":"tr","topics":["policy"]}
    raw=b'<rss><channel><title>S&uuml;t&nbsp;haberleri</title><item><title>&Ccedil;ift&ccedil;iye s&uuml;t deste&#287;i &amp; yem</title><link>https://example.org/a</link><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
    r=parse_feed(raw,s,"2026-12-06")
    assert len(r)==1 and r[0]["title"]=="Çiftçiye süt desteği & yem"
def test_feed_with_trailing_nul_padding():
    """AHDB /rss gövdesinin sonunda 4784 NUL baytı vardı; XML ayrıştırıcı reddediyordu."""
    s={"name":"Fixture","region":"Avrupa","language":"en","topics":["livestock"]}
    raw=b'<rss><channel><item><title>Fertility events</title><link>https://example.org/a</link><pubDate>Sun, 06 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
    assert len(parse_feed(raw+b"\x00"*64,s,"2026-12-06"))==1
def test_unknown_entity_still_fails_and_dtd_stays_forbidden():
    import pytest
    from defusedxml import ElementTree as ET
    from defusedxml.common import DefusedXmlException
    s={"name":"Fixture","region":"Türkiye","language":"tr","topics":["policy"]}
    with pytest.raises(ET.ParseError):  # bilinmeyen ad uydurulmaz
        parse_feed(b'<rss><channel><item><title>&uydurma;</title></item></channel></rss>',s,"2026-12-06")
    bomb=b'<!DOCTYPE r [<!ENTITY a "aaaa">]><rss><channel><item><title>&a;</title></item></channel></rss>'
    with pytest.raises(DefusedXmlException):
        parse_feed(bomb,s,"2026-12-06")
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
    def fetch(u,hosts,truncate=False):
        calls.append(u)
        return raw,u
    monkeypatch.setattr(s,"fetch",fetch)
    result=s.read_source({"name":"Fixture","homepage":"https://example.org/","feed_url":url,"topics":["production"],"language":"tr","region":"Türkiye"},"2026-12-06")
    assert result["status"]=="ok" and calls==[url]


def test_agri_only_filter_keeps_only_agricultural_headlines():
    from app.source_intake import parse_feed
    rss=b"""<?xml version="1.0"?><rss version="2.0"><channel><title>AA</title>
    <item><title>TIGEM 375 reforme kucukbas satacak</title><link>https://www.aa.com.tr/tr/ekonomi/a/1</link><pubDate>Sun, 06 Dec 2026 09:13:51 +0300</pubDate></item>
    <item><title>Borsa gune yukselisle basladi</title><link>https://www.aa.com.tr/tr/ekonomi/b/2</link><pubDate>Sun, 06 Dec 2026 09:10:00 +0300</pubDate></item>
    <item><title>Misir'da secim sonuclari</title><link>https://www.aa.com.tr/tr/ekonomi/c/3</link><pubDate>Sun, 06 Dec 2026 09:00:00 +0300</pubDate></item>
    </channel></rss>"""
    source=dict(name="AA",region="Türkiye",language="tr",topics=["economics"],filter="agri_only")
    items=parse_feed(rss,source,"2026-12-06")
    assert [i["url"] for i in items]==["https://www.aa.com.tr/tr/ekonomi/a/1"]
    unfiltered=parse_feed(rss,{k:v for k,v in source.items() if k!="filter"},"2026-12-06")
    assert len(unfiltered)==3


def test_feed_body_gzip_bom_and_error_names_body_kind():
    """K-001: gzip gönderen sunucu ve baştaki BOM/boşluk ayrıştırılır; ayrıştırılamayan gövdenin türü hataya yazılır."""
    import gzip
    import pytest
    from app.source_intake import feed_root, body_kind
    rss=b'<rss><channel><item><title>A</title></item></channel></rss>'
    assert feed_root(gzip.compress(rss)).tag=="rss"
    assert feed_root(b"\xef\xbb\xbf\n  "+rss).tag=="rss"
    html=b"<!DOCTYPE html><html><head><title>x</title></head><body><p>a<br></body></html>"
    with pytest.raises(Exception, match="akış yerine HTML sayfası"):
        feed_root(html)
    assert body_kind(b"") == "boş gövde" and body_kind(b'{"a":1}') == "akış yerine JSON"
    bomb=gzip.compress(b"<rss>"+b" "*30_000_000+b"</rss>")
    with pytest.raises(ValueError, match="Response too large"):
        feed_root(bomb)


def test_failure_kinds_for_parse_html_and_size():
    from app.run_ledger import failure_kind
    assert failure_kind({"status": "failed", "error": "mismatched tag: line 93, column 2"}) == "ayristirma"
    assert failure_kind({"status": "failed", "error": "akış yerine HTML sayfası: mismatched tag: line 93"}) == "akis_html"
    assert failure_kind({"status": "failed", "error": "Response too large"}) == "yanit_cok_buyuk"


def test_robots_alias_host_is_approved_for_tuik(monkeypatch):
    """K-001: robots_gate data.tuik.gov.tr için veriportali.tuik.gov.tr/robots.txt ister; eş ad onaylı sayılmazsa
    istek gönderilmeden 'Unapproved publisher URL' ile reddediliyordu (50 çalışmanın 50'sinde)."""
    from app import robots_gate
    from app import source_intake as s
    robots_gate.clear()
    calls=[]
    def fetch(u,hosts,**kw):
        calls.append(u)
        assert s.allowed(u,hosts)  # gerçek fetch'in ilk denetimi
        return b"<html><head></head><body></body></html>",u
    def fetch_robots(u):
        calls.append(u)
        return b"User-agent: *\nDisallow: /gizli/\n",u
    monkeypatch.setattr(s,"fetch",fetch)
    monkeypatch.setattr(s,"fetch_robots",fetch_robots)
    r=s.read_source({"name":"TÜİK","homepage":"https://data.tuik.gov.tr/","topics":["production"],"language":"tr","region":"Türkiye"},"2026-12-11")
    assert calls[0]=="https://veriportali.tuik.gov.tr/robots.txt"
    assert r["status"]!="robots_unavailable_or_disallowed" and "Unapproved" not in str(r.get("error",""))
    robots_gate.clear()


def test_turkce_tarih_tcmb_atom():
    from app.source_intake import date_info, turkce_tarih
    assert date_info("11 Ara 2026 10:00:00") == ("2026-12-11", "orta")      # saat dilimi yok: güven orta
    assert date_info("3 Şub 2026") == ("2026-02-03", "orta")
    assert date_info("5 AĞUSTOS 2026") == ("2026-08-05", "orta") and date_info("1 EKİM 2026")[0] == "2026-10-01"
    assert date_info("Thu, 11 Dec 2026 10:00:00 +0300") == ("2026-12-11", "yüksek")  # RFC 822 yolu değişmedi
    assert turkce_tarih("31 Şub 2026") is None and turkce_tarih("11 Kış 2026") is None


def test_tcmb_atom_akisi_http_baglantisi_kendi_alaninda_yukseltilir():
    raw = """<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><title type="text"><![CDATA[Piyasa Katılımcıları Anketi (Aralık 2026)]]></title>
<link rel="alternate" type="text/html" href="http://www.tcmb.gov.tr/wps/wcm/connect/tr/anket"></link>
<published>11 Ara 2026 10:00:00</published></entry>
<entry><title>Başka alan adındaki tarım haberi</title><link href="http://baska.example.org/haber"/>
<published>11 Ara 2026 10:00:00</published></entry></feed>""".encode()
    src = {"name": "TCMB", "region": "Türkiye", "language": "tr", "homepage": "https://tcmb.gov.tr/", "topics": ["finance", "economics"]}
    items = parse_feed(raw, src, "2026-12-13")
    assert [(i["url"], i["published"]) for i in items] == [("https://www.tcmb.gov.tr/wps/wcm/connect/tr/anket", "2026-12-11")]


def test_agri_only_kisi_adi_ciftci_tarim_sayilmaz():
    from app.category_map import is_agricultural
    assert not is_agricultural("İçişleri Bakanı Çiftçi: Yeni göreve iadeler")
    assert not is_agricultural("Bakan Çiftçi'den açıklama")
    assert is_agricultural("Bakan Yumaklı: çiftçiye destek") and is_agricultural("Bakan Çiftçi çiftçilere müjde verdi")
    assert is_agricultural("Çiftçi Kayıt Sistemi başvuruları")


def test_tarim_suzgeci_kuresel_terimler():
    """agri_only: İngilizce/Avrupa dillerinde tarıma özgü terimler; çok anlamlı sözcükler (plant, seed, Ağrı) tarım sayılmaz."""
    from app.category_map import is_agricultural
    for t in ("FAO Food Price Index declines in November, led by maize and sugar prices",
              "Projected Cattle Finishing Breakeven Prices for 2027", "Irrigation scheduling in orchards",
              "Elevage : la base nationale des opérateurs", "La cosecha de soja", "Rice export ban lifted"):
        assert is_agricultural(t), t
    for t in ("IMF raises global growth forecast", "Ağrı'da trafik kazası", "Power plant outage in Texas",
              "Startup closes seed funding round", "Rice University study on batteries", "Price of gold rises"):
        assert not is_agricultural(t), t


def test_fetch_api_retries_429_and_scrubs_secrets():
    import urllib.error
    from email.message import Message
    from app import source_intake as si

    calls = []
    sleeps = []

    def fake_fetch(url, hosts, accept=None):
        calls.append(url)
        if len(calls) == 1:
            hdrs = Message()
            hdrs["Retry-After"] = "2"
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", hdrs, None)
        return b'{"results":[]}', url

    raw, final = si._fetch_api(
        "https://api.openalex.org/works?api_key=SECRET123",
        {"api.openalex.org"},
        "application/json",
        "api.openalex.org",
        fetch_fn=fake_fetch,
        sleep=sleeps.append,
        clock=lambda: 100.0,
        gizliler=("SECRET123",),
    )
    assert raw == b'{"results":[]}' and len(calls) == 2
    assert 2.0 in sleeps

    # Retry-After > 30s fails fast without sleeping and never leaks api_key
    sleeps.clear()

    def daily_quota_fetch(url, hosts, accept=None):
        hdrs = Message()
        hdrs["Retry-After"] = "3600"
        raise urllib.error.HTTPError(url, 429, "Too Many Requests", hdrs, None)

    try:
        si._fetch_api(
            "https://api.openalex.org/works?api_key=SECRET123",
            {"api.openalex.org"},
            "application/json",
            "api.openalex.org",
            fetch_fn=daily_quota_fetch,
            sleep=sleeps.append,
            clock=lambda: 200.0,
            gizliler=("SECRET123",),
        )
        assert False, "expected HTTPError"
    except urllib.error.HTTPError as e:
        assert "SECRET123" not in str(e) and "Retry-After 3600s" in str(e)
        assert 3600.0 not in sleeps


def test_read_api_uses_openalex_url_and_hides_key_in_feed_url(monkeypatch):
    from app import robots_gate, source_intake as si

    seen_urls = []

    class AllowAll:
        def can_fetch(self, agent, url):
            return True

    monkeypatch.setenv("OPENALEX_API_KEY", "OA_TEST_KEY_999")
    monkeypatch.setattr(robots_gate, "rules_for", lambda url, fn: AllowAll())
    monkeypatch.setattr(
        si,
        "fetch",
        lambda url, hosts, accept=None, truncate=False: (seen_urls.append(url) or (b'{"results":[]}', url)),
    )
    monkeypatch.setattr(si.time, "sleep", lambda s: None)

    src = {
        "name": "OpenAlex Test",
        "region": "Dünya",
        "language": "en",
        "homepage": "https://openalex.org/",
        "topics": ["science"],
        "api": "openalex",
    }
    res = si.read_api(src, "2026-12-21", {"openalex.org"})
    assert res["status"] == "ok"
    assert len(seen_urls) == 1 and "api_key=OA_TEST_KEY_999" in seen_urls[0]
    assert "OA_TEST_KEY_999" not in res["feed_url"] and "api_key=" not in res["feed_url"]
