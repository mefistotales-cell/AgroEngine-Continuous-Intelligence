"""Liste sayfası okuyucusu (hedef 150/168): akışı ve haber site haritası olmayan yayıncılar için.

Kayıtta `liste_url` (yayıncının kendi haber/basın listesi) ve `liste_deseni` (makale yolu için düzenli ifade) verilir.
Akış:
  1. Liste sayfası robots.txt izniyle okunur; yalnız aynı yayıncının, desene uyan bağlantıları alınır.
  2. Makale sayfası (robots izniyle, en çok MAKALE_SINIRI sayfa) okunur. Tarih AÇIK olmalıdır: adresteki
     /YYYY/MM/DD/ kalıbı, yoksa JSON-LD `datePublished`, `article:published_time` ya da ilk `<time datetime>`; bunlar
     da yoksa sayfa metninde yazılı TEK tarih (`gorunur_tarih`: "11.12.2026" ya da "11 Aralık 2026"; sayfada birden
     çok farklı tarih varsa hangisinin haber tarihi olduğu belirsizdir ve kullanılmaz). Tarih bulunamayan makale
     atılır; tarih tahmin edilmez, `lastmod` kullanılmaz. (Türkiye kamu sitelerinin çoğu tarihi işaretlemeden yazar:
     13 Aralık 2026 ölçümünde Ticaret, Enerji, TÜRKPATENT, YÖK.)
  3. Başlık JSON-LD `headline`, `<h1>`, `og:title` ya da `<title>`; öğe `source_intake.build_item` yolundan geçer (süzgeç, sınıf, tarih penceresi).
Engel aşılmaz: 403/Cloudflare sayfası hata olarak kalır. İstek sayısı kaynak başına 1 + MAKALE_SINIRI ile sınırlıdır (30 öğe sınırı akışlarla aynı).
"""
import re
from collections import Counter
import html
import json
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


AYLAR = {"ocak": 1, "şubat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "haziran": 6, "temmuz": 7, "ağustos": 8, "eylül": 9,
         "ekim": 10, "kasım": 11, "aralık": 12}
_GORUNUR = re.compile(r"(?<![\d.])(\d{1,2})[./](\d{1,2})[./](20\d\d)(?![\d.])|(?<!\d)(\d{1,2})\s+([^\W\d_]+)\s+(20\d\d)(?!\d)")
_GIZLI = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.S | re.I)


def _ay(ad):
    """Türkçe ay adı → numara; büyük/küçük harf ve i/ı/İ/I farkı yok sayılır. Ay adı değilse None."""
    return {_sade(k): v for k, v in AYLAR.items()}.get(_sade(ad))


def _sade(ad):
    return ad.replace("İ", "i").replace("I", "i").lower().replace("ı", "i").replace("i̇", "i")


def gorunur_tarih(govde):
    """Sayfa metninde yazılı tek tarih (ISO). Birden çok farklı tarih ya da geçersiz tarih varsa None (tahmin yok)."""
    from datetime import date
    metin = html.unescape(re.sub(r"<[^>]+>", " ", _GIZLI.sub(" ", govde)))
    bulunan = set()
    for m in _GORUNUR.finditer(metin):
        try:
            if m.group(1):
                d = date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            elif _ay(m.group(5)):
                d = date(int(m.group(6)), _ay(m.group(5)), int(m.group(4)))
            else:
                continue                                  # "3 kişi 2026" gibi: tarih değil
        except ValueError:
            return None
        bulunan.add(d.isoformat())
        if len(bulunan) > 1:
            return None
    return next(iter(bulunan), None)


_HEADLINE = r'"headline"\s*:\s*"((?:[^"\\]|\\.)+)"'


def basliklar(govde):
    """Başlık adayları, öncelik sırasıyla: JSON-LD headline > her <h1> > og:title > <title> > her <h2>.
    (DLG'de og:title genel 'Detail' sözcüğü; TİGEM'de ilk <h1> boş; Ticaret'te <h1> site adı, başlık <h2>'de.)"""
    for rx in (_HEADLINE, r"<h1[^>]*>(.*?)</h1>", r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"',
               r"<title[^>]*>(.*?)</title>", r"<h2[^>]*>(.*?)</h2>"):
        for m in re.finditer(rx, govde, re.S):
            ham = m.group(1)
            if rx is _HEADLINE:  # JSON dizgesi: \u00dc ve \" kaçışları çözülür (TÜBİTAK MAM, 13 Ara 2026)
                try:
                    ham = json.loads('"' + ham + '"')
                except ValueError:
                    pass
            ad = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>|\s+", " ", ham))).strip()
            if len(ad) > 8:
                yield ad


def baslik(govde, genel=()):
    """İlk uygun aday; `genel` (aynı kaynağın birden çok sayfasında aynen geçen site adı) atlanır."""
    return next((ad for ad in basliklar(govde) if ad not in genel), "")


def oku(source, day, robots, hosts, fetch, accept, agent, build_item):
    """`source_intake.read_once` içinden çağrılır; bağımlılıklar parametre (sınamada sahte ağ)."""
    liste = source["liste_url"]
    if not robots.can_fetch(agent, liste):
        raise ValueError("robots disallows list page")
    raw, son = fetch(liste, hosts, accept=accept, truncate=True)
    adresler = baglantilar(raw.decode("utf-8", "replace"), son, source["liste_deseni"], hosts)
    sayfalar, okunan = [], 0
    for u in adresler:
        if okunan >= MAKALE_SINIRI:
            break
        if not robots.can_fetch(agent, u):
            continue
        okunan += 1  # başlık makale sayfasından okunur (liste bağlantı metni güvenilir değil)
        try:
            sayfalar.append((u, fetch(u, hosts, accept=accept, truncate=True)[0].decode("utf-8", "replace")))
        except Exception:
            continue
    ilk = Counter(baslik(g) for _, g in sayfalar)
    genel = {ad for ad, n in ilk.items() if n > 1 and ad}  # farklı makalelerde aynı "başlık" = site adı
    items, tarihli = [], 0
    for u, g in sayfalar:
        tarih, ad = adres_tarihi(u) or sayfa_tarihi(g) or gorunur_tarih(g), baslik(g, genel)
        if not tarih or not ad or len(items) >= 30:
            continue
        tarihli += 1
        try:
            item = build_item(source, day, u, ad, tarih, "")
        except (ValueError, TypeError):
            continue
        if item:
            items.append({**item, "discovery_method": "liste"})
    # Tarihli haber bulunup süzgeçte (agri_only, 30 gün penceresi) elendiyse kaynak çalışıyordur: akışlardaki gibi "ok"
    # ve 0 öğe. Onarım zinciri yalnız gerçekten tarihli haber okunamadığında devreye girer.
    return {"name": source["name"], "status": "ok" if items or tarihli else "liste_tarihli_haber_yok", "method": "liste",
            "feed_url": liste, "adres_sayisi": len(adresler), "tarihli": tarihli, "items": items}
