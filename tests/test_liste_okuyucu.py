"""Liste sayfası okuyucusu: açık tarih şartı, desen/alan süzgeci, robots, istek sınırı (ağ yok)."""
from app import liste_okuyucu as lo

HOSTS = {"www.ornek.org", "ornek.org"}
LISTE = """
<a href="/detail/yeni-haber-bir">1</a><a href="/detail/yeni-haber-bir?x=1">tekrar</a>
<a href="/detail/tarihsiz-haber">2</a><a href="https://baska.org/detail/yabanci">3</a>
<a href="/hakkimizda">4</a><a href="/2026/12/10/adres-tarihli/">5</a><a href="/detail/yasakli-haber">6</a>
"""
SAYFALAR = {
    "https://www.ornek.org/detail/yeni-haber-bir": '<script>{"headline": "Yeni tarım haberi bir", "datePublished": "2026-12-11T10:00:00+01:00"}</script>',
    "https://www.ornek.org/detail/tarihsiz-haber": "<h1>Tarihi olmayan bir haber</h1>",
    "https://www.ornek.org/2026/12/10/adres-tarihli/": "<title>Adresinde tarihi olan haber</title>",
    "https://www.ornek.org/detail/yasakli-haber": '<h1>Yasaklı sayfa haberi</h1><time datetime="2026-12-11">x</time>',
}


class Robots:
    def can_fetch(self, agent, url):
        return "yasakli" not in url


def kur(istekler):
    def fetch(url, hosts, accept=None, truncate=False):
        istekler.append(url)
        if url == "https://www.ornek.org/haberler":
            return LISTE.encode(), url
        return SAYFALAR[url].encode(), url
    return fetch


def build_item(source, day, link, title, stamp, summary):
    return {"url": link, "title": title, "published": stamp[:10]}


SRC = {"name": "Örnek", "liste_url": "https://www.ornek.org/haberler", "liste_deseni": r"^/(detail/[a-z-]+|20\d\d/\d\d/\d\d/[a-z-]+/)$"}


def test_yalniz_acik_tarihli_ve_izinli_makaleler():
    istekler = []
    r = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, kur(istekler), "text/html", "Ajan", build_item)
    assert r["status"] == "ok" and r["method"] == "liste"
    assert [(x["title"], x["published"]) for x in r["items"]] == [
        ("Yeni tarım haberi bir", "2026-12-11"), ("Adresinde tarihi olan haber", "2026-12-10")]
    assert all(x["discovery_method"] == "liste" for x in r["items"])
    assert not any("yasakli" in u or "baska.org" in u or "hakkimizda" in u for u in istekler)
    assert r["adres_sayisi"] == 4  # tekrar ve yabancı alan sayılmaz


def test_makale_siniri(monkeypatch):
    monkeypatch.setattr(lo, "MAKALE_SINIRI", 1)
    istekler = []
    r = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, kur(istekler), "text/html", "Ajan", build_item)
    assert len(istekler) == 2 and len(r["items"]) == 1


def test_robots_liste_yasagi():
    class Yasak:
        def can_fetch(self, a, u):
            return False
    try:
        lo.oku(SRC, "2026-12-13", Yasak(), HOSTS, kur([]), "text/html", "Ajan", build_item)
    except ValueError as e:
        assert "robots" in str(e)
    else:
        raise AssertionError("robots yasağı aşılmamalı")


def test_tarihli_haber_yoksa_durum():
    def fetch(url, hosts, accept=None, truncate=False):
        liste = '<a href="/detail/bir-haber">1</a><a href="/detail/iki-haber">2</a>'
        return (liste if url.endswith("haberler") else "<h1>Tarihsiz uzun başlık</h1>").encode(), url
    r = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, fetch, "text/html", "Ajan", build_item)
    assert r["status"] == "liste_tarihli_haber_yok" and r["items"] == []


def test_baslik_onceligi():
    assert lo.baslik('<meta property="og:title" content="Detail"><h1> Gerçek başlık burada </h1>') == "Gerçek başlık burada"
