from app.sitemap_intake import parse,discover
from app.source_intake import date_value,allowed
S={"name":"Fixture","topics":["policy"],"region":"Türkiye","language":"tr"}
XML=b'''<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:n="http://www.google.com/schemas/sitemap-news/0.9"><url><loc>https://example.org/news</loc><n:news><n:publication_date>2026-12-06</n:publication_date><n:title>Ciftciye destek</n:title></n:news></url><url><loc>https://example.org/old</loc><lastmod>2026-12-06</lastmod></url></urlset>'''
def test_explicit_date_only():
    items,children=parse(XML,S,"2026-12-06",date_value)
    assert len(items)==1 and not children
    assert items[0]["suggested_category"]=="destekler-ve-mevzuat" and not items[0]["publishable"]
def test_index():
    _,children=parse(b'<sitemapindex><sitemap><loc>https://example.org/news.xml</loc></sitemap></sitemapindex>',S,"2026-12-06",date_value)
    assert children==["https://example.org/news.xml"]
def test_discovery():
    class Robots:
        def site_maps(self):return ["https://other.org/map.xml","https://example.org/map.xml"]
        def can_fetch(self,*a):return True
    calls=[]
    def fetch(url,hosts):calls.append(url);return XML,url
    r=discover(S,"2026-12-06",Robots(),{"example.org"},fetch,allowed,date_value,"test")
    assert r["status"]=="ok" and len(r["items"])==1
    assert calls==["https://example.org/map.xml"]
