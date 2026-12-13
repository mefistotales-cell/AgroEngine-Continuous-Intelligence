"""Liste sayfası okuyucusu (hedef 150/168): akışı ve haber site haritası olmayan yayıncılar için.

Kayıtta `liste_url` (yayıncının kendi haber/basın listesi) ve `liste_deseni` (makale yolu için düzenli ifade) verilir.
Akış:
  1. Liste sayfası robots.txt izniyle okunur; yalnız aynı yayıncının, desene uyan bağlantıları alınır.
  2. Makale sayfası (robots izniyle, en çok MAKALE_SINIRI sayfa) okunur. Tarih AÇIK olmalıdır: adresteki
     /YYYY/MM/DD/ kalıbı, yoksa JSON-LD `datePublished`, `article:published_time` ya da ilk `<time datetime>`. Tarih bulunamayan makale atılır; tarih tahmin edilmez, `lastmod` kullanılmaz.
  3. Başlık JSON-LD `headline`, `<h1>`, `og:title` ya da `<title>`; öğe `source_intake.build_item` yolundan geçer (süzgeç, sınıf, tarih penceresi).
Engel aşılmaz: 403/Cloudflare sayfası hata olarak kalır. İstek sayısı kaynak başına 1 + MAKALE_SINIRI ile sınırlıdır (30 öğe sınırı akışlarla aynı).
"""
import re
import html
from urllib.parse import urljoin, urlsplit

V2_KATMAN = "Veri toplama"
MAKALE_SINIRI = 10
URL_TARIHI = re.compile(r"/(20\d\d)/(\d\d)/(\d\d)/")
_BAGLANTI = re.compile(r'href="([^"#]+)"')
_TARIH_DESENLERI = (
    re.compile(r'"datePublished"\s*:\s*"([^"]+)"'),
    re.compile(r'<meta[^>]+property="article:published_time"[^>]+content="([^"]+)"'),
    re.compile(r'<meta[^>]+content="([^"]+)"[^>]+property="article:published_time"'),
    re.compile(r'<time[^>]+datetime="([^"]+)"'),
)


def baglantilar(govde, son_adres, desen, hosts):
    """Liste sayfasından desene uyan, aynı yayıncıya ait makale adresleri (sıra korunur, tekrarsız)."""
    rx = re.compile(desen)
    out = []
    for h in _BAGLANTI.findall(govde):
        u = urljoin(son_adres, html.unescape(h))
        p = urlsplit(u)
        if p.scheme != "https" or p.hostname not in hosts or not rx.search(p.path):
            continue
        u = u.split("?")[0]
        if u not in out:
            out.append(u)
    return out


def adres_tarihi(u):
    m = URL_TARIHI.search(urlsplit(u).path)
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None


def sayfa_tarihi(govde):
    for rx in _TARIH_DESENLERI:
        m = rx.search(govde)
        if m:
            return m.group(1)
    return None


def baslik(govde):
    """JSON-LD headline > <h1> > og:title > <title> (DLG'de og:title genel 'Detail' sözcüğü)."""
    for rx in (r'"headline"\s*:\s*"([^"]+)"', r"<h1[^>]*>(.*?)</h1>", r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"',
               r"<title[^>]*>(.*?)</title>"):
        m = re.search(rx, govde, re.S)
        if m:
            ad = html.unescape(re.sub(r"<[^>]+>|\s+", " ", m.group(1))).strip()
            if len(ad) > 8:
                return re.sub(r"\s+", " ", ad)
    return ""


def oku(source, day, robots, hosts, fetch, accept, agent, build_item):
    """`source_intake.read_once` içinden çağrılır; bağımlılıklar parametre (sınamada sahte ağ)."""
    liste = source["liste_url"]
    if not robots.can_fetch(agent, liste):
        raise ValueError("robots disallows list page")
    raw, son = fetch(liste, hosts, accept=accept, truncate=True)
    adresler = baglantilar(raw.decode("utf-8", "replace"), son, source["liste_deseni"], hosts)
    items, okunan = [], 0
    for u in adresler:
        if len(items) >= 30 or okunan >= MAKALE_SINIRI:
            break
        if not robots.can_fetch(agent, u):
            continue
        okunan += 1  # başlık makale sayfasından okunur (liste bağlantı metni güvenilir değil)
        try:
            g = fetch(u, hosts, accept=accept, truncate=True)[0].decode("utf-8", "replace")
        except Exception:
            continue
        tarih, ad = adres_tarihi(u) or sayfa_tarihi(g), baslik(g)
        if not tarih or not ad:
            continue
        try:
            item = build_item(source, day, u, ad, tarih, "")
        except (ValueError, TypeError):
            continue
        if item:
            items.append({**item, "discovery_method": "liste"})
    return {"name": source["name"], "status": "ok" if items else "liste_tarihli_haber_yok", "method": "liste",
            "feed_url": liste, "adres_sayisi": len(adresler), "items": items}
