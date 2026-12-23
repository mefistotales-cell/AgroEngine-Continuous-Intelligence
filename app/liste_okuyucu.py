"""Liste sayfası okuyucusu (hedef 150/168): akışı ve haber site haritası olmayan yayıncılar için.

Kayıtta `liste_url` (yayıncının kendi haber/basın listesi) ve `liste_deseni` (makale yolu için düzenli ifade) verilir.
Akış:
  1. Liste sayfası robots.txt izniyle okunur; yalnız aynı yayıncının, desene uyan bağlantıları alınır.
  2. Makale sayfası (robots izniyle, en çok MAKALE_SINIRI sayfa) okunur. Tarih AÇIK olmalıdır: adresteki
     /YYYY/MM/DD/ kalıbı, yoksa JSON-LD `datePublished`, `article:published_time` ya da ilk `<time datetime>`; bunlar
     da yoksa sayfa metninde yazılı TEK tarih (`gorunur_tarih`: "11.12.2026" ya da "11 Aralık 2026"; sayfada birden
     çok farklı tarih varsa hangisinin haber tarihi olduğu belirsizdir ve kullanılmaz); o da yoksa liste sayfasında
     haberin KENDİ kutusunda yazan tek tarih (`kart_tarihleri`). Tarih bulunamayan makale atılır; tarih tahmin edilmez, `lastmod` kullanılmaz. (Türkiye kamu sitelerinin çoğu tarihi işaretlemeden yazar:
     13 Aralık 2026 ölçümünde Ticaret, Enerji, TÜRKPATENT, YÖK.)
  3. Başlık JSON-LD `headline`, `<h1>`, `og:title` ya da `<title>`; öğe `source_intake.build_item` yolundan geçer (süzgeç, sınıf, tarih penceresi).
Bir kez okunmuş makale sayfası yeniden indirilmez (`hafiza`): 23 Aralık 2026'ya kadar her döngü aynı sayfaları baştan indiriyordu,
site başına günde 150'ye yakın istek. Hiç tarihli haber çıkmazsa nedeni (bağlantı yok, sayfa açılmadı) `error` alanına yazılır.
Engel aşılmaz: 403/Cloudflare sayfası hata olarak kalır. İstek sayısı kaynak başına 1 + MAKALE_SINIRI ile sınırlıdır (30 öğe sınırı akışlarla aynı).
"""
import re
from collections import Counter
import html
from html.parser import HTMLParser
import json
from urllib.parse import urljoin, urlsplit
from app.yanit import birlestir

V2_KATMAN = "Veri toplama"
MAKALE_SINIRI = 10
HAFIZA_BASLIK, HAFIZA_GUN = 12, 40  # sayfa başına saklanan başlık adayı; listede bu kadar gün görünmeyen sayfa unutulur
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
        u = birlestir(son_adres, html.unescape(h))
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


_AYLAR_YABANCI = {ad: i for i, adlar in enumerate(
    ("jan january ene enero janeiro", "feb february febrero fevereiro", "mar march marzo março", "apr april abr abril",
     "may mayo maio", "jun june junio junho", "jul july julio julho", "aug august ago agosto",
     "sep sept september septiembre setembro", "oct october octubre out outubro",
     "nov november noviembre novembro", "dec december dic diciembre dez dezembro"), 1) for ad in adlar.split()}
_KART_ISO = re.compile(r"(?<!\d)(20\d\d)-(\d\d)-(\d\d)(?!\d)|(20\d\d)年(\d{1,2})月(\d{1,2})日")
_KART_SAYI = re.compile(r"(?<![\d./])(\d{1,2})[./](\d{1,2})[./](20\d\d)(?![\d./])")
_KART_GUN_AY = re.compile(r"(?<!\d)(\d{1,2})(?:st|nd|rd|th)?\s+(?:de\s+)?([^\W\d_]{3,})\.?,?\s+(?:de\s+)?(20\d\d)(?!\d)", re.I)
_KART_AY_GUN = re.compile(r"\b([^\W\d_]{3,})\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d\d)(?!\d)", re.I)
_BOS_ETIKET = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def metin_tarihleri(metin, gun_once=True):
    """Kısa bir metindeki yazılı tarihler (ISO kümesi). `gun_once` False ise 05/06/2026 gibi iki türlü okunabilen
    sayısal tarih alınmaz: gün ile ayın sırası bilinmiyordur."""
    from datetime import date
    adaylar = [tuple(int(x) for x in m.groups() if x) for m in _KART_ISO.finditer(metin)]
    for m in _KART_SAYI.finditer(metin):
        g, a, y = (int(x) for x in m.groups())
        if gun_once or g > 12 or g == a:
            adaylar.append((y, a, g))
        elif a > 12:
            adaylar.append((y, g, a))
    for rx, gi, ai in ((_KART_GUN_AY, 1, 2), (_KART_AY_GUN, 2, 1)):
        for m in rx.finditer(metin):
            ay = _ay(m.group(ai)) or _AYLAR_YABANCI.get(m.group(ai).lower())
            if ay:
                adaylar.append((int(m.group(3)), ay, int(m.group(gi))))
    out = set()
    for y, a, g in adaylar:
        try:
            out.add(date(y, a, g).isoformat())
        except ValueError:
            continue
    return out


class _Agac(HTMLParser):
    """Sayfanın sade ağacı: her düğüm [üst, haber adresleri, metin parçaları, <time datetime> değerleri]."""

    def __init__(self, coz):
        super().__init__(convert_charrefs=True)
        self.coz, self.kok = coz, [None, set(), [], []]
        self.yigin, self.gizli, self.dugumler = [("", self.kok)], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self.gizli += 1
        dugum = [self.yigin[-1][1], set(), [], []]
        self.dugumler.append(dugum)
        if tag == "a" and a.get("href"):
            u = self.coz(a["href"])
            if u:
                dugum[1].add(u)
        if tag == "time" and a.get("datetime"):
            dugum[3].append(a["datetime"][:10])
        if tag not in _BOS_ETIKET:
            self.yigin.append((tag, dugum))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _BOS_ETIKET:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.gizli = max(0, self.gizli - 1)
        for i in range(len(self.yigin) - 1, 0, -1):
            if self.yigin[i][0] == tag:
                del self.yigin[i:]
                return

    def handle_data(self, data):
        if not self.gizli and data.strip():
            self.yigin[-1][1][2].append(data)


def kart_tarihleri(govde, son_adres, desen, hosts, gun_once=True):
    """Liste sayfasında her haberin kendi kutusunda yazan tarih: {adres: ISO}.

    Kutu, içinde yalnız o haberin bağlantısı olan en geniş öğedir; komşu haberin tarihi bu yüzden karışamaz. Kutuda
    birden çok farklı tarih varsa ya da listede tek haber varsa (kutunun sınırı bilinemez) tarih verilmez."""
    rx = re.compile(desen)

    def coz(h):
        u = birlestir(son_adres, h)
        p = urlsplit(u)
        return u.split("?")[0].split("#")[0] if p.scheme == "https" and p.hostname in hosts and rx.search(p.path) else None

    agac = _Agac(coz)
    agac.feed(govde)
    for d in reversed(agac.dugumler):                     # çocuklar üstlerinden sonra gelir: tersten toplanır
        for i in (1, 2, 3):
            if i == 1:
                d[0][1].update(d[1])
            else:
                d[0][i][:0] = d[i]
    if len(agac.kok[1]) < 2:
        return {}
    bulunan = {}
    for d in agac.dugumler:
        if len(d[1]) == 1 and len(d[0][1]) > 1:
            u = next(iter(d[1]))
            isaretli = set().union(*(metin_tarihleri(x) for x in d[3])) if d[3] else set()
            bulunan.setdefault(u, set()).update(isaretli or metin_tarihleri(" ".join(d[2]), gun_once))
    return {u: next(iter(s)) for u, s in bulunan.items() if len(s) == 1}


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
    return _ilk_baslik(basliklar(govde), genel)


def _ilk_baslik(adaylar, genel=()):
    return next((ad for ad in adaylar if ad not in genel), "")


def _bos_nedeni(adres, okunan, hatalar):
    if not adres:
        return "liste_tarihli_haber_yok: listede haber bağlantısı bulunamadı (sayfa değişmiş ya da engel sayfası geliyor)"
    if hatalar:
        return f"liste_tarihli_haber_yok: {okunan} haber sayfasının {len(hatalar)} tanesi açılmadı: {hatalar[0]}"[:200]
    return f"liste_tarihli_haber_yok: {okunan} haber sayfasında açık tarih bulunamadı"


def oku(source, day, robots, hosts, fetch, accept, agent, build_item, hafiza=None):
    """`source_intake.read_once` içinden çağrılır; bağımlılıklar parametre (sınamada sahte ağ).
    hafiza: {adres: {"t": tarih, "b": başlık adayları, "g": son görüldüğü gün}}; yalnız tarihi ve başlığı bulunan sayfa girer."""
    liste = source["liste_url"]
    if not robots.can_fetch(agent, liste):
        raise ValueError("robots disallows list page")
    raw, son = fetch(liste, hosts, accept=accept, truncate=True)
    liste_govde = raw.decode("utf-8", "replace")
    adresler = baglantilar(liste_govde, son, source["liste_deseni"], hosts)
    kart = kart_tarihleri(liste_govde, son, source["liste_deseni"], hosts, source.get("language") != "en")
    hafiza = {} if hafiza is None else hafiza
    sayfalar, okunan, hatalar = [], 0, []  # sayfalar: (adres, sayfadaki tarih, başlık adayları)
    for u in adresler:
        if okunan >= MAKALE_SINIRI:
            break
        if not robots.can_fetch(agent, u):
            continue
        okunan += 1  # başlık makale sayfasından okunur (liste bağlantı metni güvenilir değil)
        if u in hafiza:
            sayfalar.append((u, hafiza[u]["t"], hafiza[u]["b"]))
            continue
        try:
            g = fetch(u, hosts, accept=accept, truncate=True)[0].decode("utf-8", "replace")
        except Exception as e:
            hatalar.append(f"{type(e).__name__}: {str(e)[:80]}")
            continue
        sayfalar.append((u, adres_tarihi(u) or sayfa_tarihi(g) or gorunur_tarih(g), list(basliklar(g))))
    ilk = Counter(_ilk_baslik(b) for _, _, b in sayfalar)
    genel = {ad for ad, n in ilk.items() if n > 1 and ad}  # farklı makalelerde aynı "başlık" = site adı
    items, tarihli = [], 0
    for u, tarih, adaylar in sayfalar:
        tarih, ad = tarih or kart.get(u), _ilk_baslik(adaylar, genel)
        if not tarih or not ad or len(items) >= 30:
            hafiza.pop(u, None)  # tarihi ya da başlığı çıkmayan sayfa (engel sayfası olabilir) sonraki döngüde yeniden okunur
            continue
        tarihli += 1
        hafiza[u] = {"t": tarih, "b": adaylar[:HAFIZA_BASLIK], "g": day}
        try:
            item = build_item(source, day, u, ad, tarih, "")
        except (ValueError, TypeError):
            continue
        if item:
            items.append({**item, "discovery_method": "liste"})
    # Tarihli haber bulunup süzgeçte (agri_only, 30 gün penceresi) elendiyse kaynak çalışıyordur: akışlardaki gibi "ok"
    # ve 0 öğe. Onarım zinciri yalnız gerçekten tarihli haber okunamadığında devreye girer.
    return {"name": source["name"], "status": "ok" if items or tarihli else "liste_tarihli_haber_yok", "method": "liste",
            **({} if items or tarihli else {"error": _bos_nedeni(len(adresler), okunan, hatalar)}),
            "feed_url": liste, "adres_sayisi": len(adresler), "tarihli": tarihli, "items": items}
