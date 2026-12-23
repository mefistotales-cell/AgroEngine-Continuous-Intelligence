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


def test_gorunur_tek_tarih_kabul_edilir():
    g = lo.gorunur_tarih
    assert g("<h1>Haber</h1><p>11 Aralık 2026</p>") == "2026-12-11"
    assert g("<span>11.12.2026</span><p>11 ARALIK 2026</p>") == "2026-12-11"   # aynı gün iki biçim
    assert g("<p>3 Şubat 2026</p>") == "2026-02-03" and g("<p>3 ŞUBAT 2026</p>") == "2026-02-03"
    assert g("<p>05/11/2026</p>") == "2026-11-05"
    assert g('<script>var d="01.01.2025"</script><style>x{}</style><p>5 Kasım 2026</p>') == "2026-11-05"
    assert g("<p>5 ekip 2026 yılında 7 Mayıs 2026</p>") == "2026-05-07"  # ay adı olmayan sözcük tarih sayılmaz


def test_gorunur_tarih_belirsizse_kullanilmaz():
    g = lo.gorunur_tarih
    assert g("<p>04.12.2026</p><p>09.12.2026</p>") is None      # birden çok farklı tarih: hangisi haber tarihi belli değil
    assert g("<p>31.02.2026</p>") is None                        # geçersiz tarih
    assert g("<p>sürüm 1.12.2026.3</p>") is None                 # sayı dizisinin parçası
    assert g("<h1>Tarihsiz haber</h1>") is None


def test_sayfa_metnindeki_tek_tarihle_okunur():
    sayfalar = {**SAYFALAR, "https://www.ornek.org/detail/tarihsiz-haber": "<h1>Görünür tarihli haber</h1><p>12.12.2026</p>"}

    def fetch(url, hosts, accept=None, truncate=False):
        return (LISTE if url == SRC["liste_url"] else sayfalar[url]).encode(), url
    r = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, fetch, "text/html", "Ajan", build_item)
    assert ("Görünür tarihli haber", "2026-12-12") in [(x["title"], x["published"]) for x in r["items"]]


def test_site_adi_baslik_sayilmaz():
    liste = '<a href="/detail/haber-bir">1</a><a href="/detail/haber-iki">2</a>'
    sayfalar = {
        "https://www.ornek.org/detail/haber-bir": "<h1>T.C. Örnek Bakanlığı</h1><h2>Buğday hasadı başladı</h2><p>11 Aralık 2026</p>",
        "https://www.ornek.org/detail/haber-iki": "<h1></h1><h1>T.C. Örnek Bakanlığı</h1><h2>Pamuk fiyatları açıklandı</h2><p>10.12.2026</p>",
    }

    def fetch(url, hosts, accept=None, truncate=False):
        return (liste if url == SRC["liste_url"] else sayfalar[url]).encode(), url
    r = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, fetch, "text/html", "Ajan", build_item)
    assert [x["title"] for x in r["items"]] == ["Buğday hasadı başladı", "Pamuk fiyatları açıklandı"]
    assert lo.baslik("<h1></h1><h1>Çukurova işletmesinde güzlük ekiliş</h1>") == "Çukurova işletmesinde güzlük ekiliş"


def test_suzgecte_elenen_tarihli_haber_kaynagi_bozuk_saymaz():
    r = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, kur([]), "text/html", "Ajan", lambda *a: None)
    assert r["status"] == "ok" and r["items"] == [] and r["tarihli"] == 2


def test_json_ld_basligi_kacislari_cozulur():
    g = '<script type="application/ld+json">{"headline":"T\\u00dcB\\u0130TAK MAM \\"HES\\u0130AD\\" \\u00e7al\\u0131\\u015ftay\\u0131"}</script>'
    assert lo.baslik(g) == 'TÜBİTAK MAM "HESİAD" çalıştayı'
    assert lo.baslik('<script>{"headline":"Bozuk \\x kaçışlı ama uzun başlık"}</script>') == "Bozuk \\x kaçışlı ama uzun başlık"


KUTU = """<html><body><p>Bugün 23 Dec 2026</p><ul>
<li><a href="/news/ekmek-ve-lif-arastirmasi"><img src="a.jpg"></a><h3><a href="/news/ekmek-ve-lif-arastirmasi">Ekmek</a></h3><p>15 Dec 2026</p></li>
<li><a href="/news/azot-yonetimi-araci">Azot</a><span>18 Nov 2026</span></li>
<li><a href="/news/iki-tarihli-haber">İki</a><span>1 Nov 2026</span><span>2 Nov 2026</span></li>
<li><a href="/news/tarihsiz-haber-basligi">Tarihsiz</a></li></ul><footer>01 Jan 2020</footer></body></html>"""


def _kutu(govde, **k):
    return lo.kart_tarihleri(govde, "https://a.org/news", r"^/news/[a-z-]{8,}$", {"a.org"}, **k)


def test_kutudaki_tarih_yalniz_kendi_haberine_yazilir():
    k = _kutu(KUTU)
    assert k == {"https://a.org/news/ekmek-ve-lif-arastirmasi": "2026-12-15", "https://a.org/news/azot-yonetimi-araci": "2026-11-18"}


def test_tek_haberli_listede_kutu_siniri_bilinmez():
    assert _kutu('<div><p>15 Dec 2026</p><a href="/news/tek-haber-burada">Tek</a></div>') == {}


def test_kutuda_isaretli_tarih_metinden_once_gelir():
    g = ('<div><article><a href="/news/birinci-haber">B</a><time datetime="2026-12-14T12:00:00Z">14 Aralık</time> toplantı 5 Jan 2027</article>'
         '<article><a href="/news/ikinci-haber">İ</a><time datetime="2026-12-03">3</time></article></div>')
    assert _kutu(g) == {"https://a.org/news/birinci-haber": "2026-12-14", "https://a.org/news/ikinci-haber": "2026-12-03"}


def test_metin_tarihleri_diller_ve_belirsiz_sayi():
    assert lo.metin_tarihleri("21/12/2026") == {"2026-12-21"}
    assert lo.metin_tarihleri("05/06/2026", gun_once=False) == set()      # 5 Haziran mı 6 Mayıs mı bilinmiyor
    assert lo.metin_tarihleri("12/21/2026", gun_once=False) == {"2026-12-21"}
    assert lo.metin_tarihleri("December 17, 2026") == {"2026-12-17"}
    assert lo.metin_tarihleri("22 de dezembro de 2026") == {"2026-12-22"}
    assert lo.metin_tarihleri("2026年12月14日") == {"2026-12-14"}
    assert lo.metin_tarihleri("11 Aralık 2026") == {"2026-12-11"}
    assert lo.metin_tarihleri("31 Feb 2026 ve 3 kişi 2026") == set()


def test_makalede_tarih_yoksa_liste_kutusu_kullanilir():
    from app.source_intake import build_item
    import urllib.robotparser
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(["User-agent: *", "Allow: /"])
    kaynak = {"name": "A", "region": "Avrupa", "language": "en", "topics": ["production"], "homepage": "https://a.org/",
              "liste_url": "https://a.org/news", "liste_deseni": r"^/news/[a-z-]{8,}$"}

    def fetch(u, hosts, accept=None, truncate=False):
        govde = KUTU if u == "https://a.org/news" else f"<h1>Wheat study {u[-18:]}</h1>"
        if u.endswith("azot-yonetimi-araci"):
            govde = "<h1>Barley trial begins in autumn</h1><script>{\"datePublished\":\"2026-12-20\"}</script>"
        return govde.encode(), u

    r = lo.oku(kaynak, "2026-12-23", rp, {"a.org"}, fetch, "*/*", "x", build_item)
    assert r["status"] == "ok" and r["tarihli"] == 2 and len(r["items"]) == 2      # makaledeki tarih varsa o geçerlidir


def test_okunmus_haber_sayfasi_yeniden_indirilmez():
    hafiza, ilk, ikinci = {}, [], []
    a = lo.oku(SRC, "2026-12-13", Robots(), HOSTS, kur(ilk), "text/html", "Ajan", build_item, hafiza)
    b = lo.oku(SRC, "2026-12-14", Robots(), HOSTS, kur(ikinci), "text/html", "Ajan", build_item, hafiza)
    assert a["items"] == b["items"] and len(a["items"]) == 2
    assert ikinci == ["https://www.ornek.org/haberler", "https://www.ornek.org/detail/tarihsiz-haber"], "yalnız liste ve tarihi çıkmayan sayfa"
    assert {s["g"] for s in hafiza.values()} == {"2026-12-14"}


def test_haber_cikmayinca_nedeni_yazilir():
    def fetch(kod):
        def ac(url, hosts, accept=None, truncate=False):
            if url.endswith("haberler"):
                return (LISTE if kod != "bos" else "<p>Bir dakika</p>").encode(), url
            if kod == "red":
                raise OSError("HTTP Error 403: Forbidden")
            return b"<h1>Tarihsiz uzun bir baslik</h1>", url
        return ac
    kaynak = {**SRC, "liste_deseni": r"^/detail/[a-z-]+$"}
    metin = {k: lo.oku(kaynak, "2026-12-13", Robots(), HOSTS, fetch(k), "text/html", "Ajan", build_item)["error"] for k in ("bos", "red", "tarihsiz")}
    assert "bağlantısı bulunamadı" in metin["bos"] and "2 tanesi açılmadı" in metin["red"] and "403" in metin["red"]
    assert "açık tarih bulunamadı" in metin["tarihsiz"]
