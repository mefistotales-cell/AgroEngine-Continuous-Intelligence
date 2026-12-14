"""Resmî JSON API kanalları: RSS'i olmayan kurumların tarihli yayın listesi (Hedef 150/168, 13 Aralık 2026).

Kayıtta `api` alanı olan kaynak `source_intake.read_once`'ta RSS yerine buradan okunur. Her bağdaştırıcı yalnız
istek adresini kurar ve yanıtı (bağlantı, başlık, tarih, özet) satırlarına çevirir; ağ, robots, tarih penceresi ve
sınıflandırma ortak hattadır. Anahtar gerektiren API yoktur; ücretli katman kullanılmaz.

- `worldbank_wds`: Dünya Bankası Documents & Reports API (v3), son 30 gün, "Publications & Research" türü, tarım
  araması. Haber API'si (v2/news) Eylül 2026'dan beri güncellenmiyor; kullanılmaz.
- `openalex`: OpenAlex works, "Agricultural and Biological Sciences" alanı (field 11), son 7 gün, makale. Künyedir,
  bulgu değildir (bilimsel motor ayrıca okur).
- `openalex_tr`: aynı alan, yazarlarından en az biri Türkiye adresli (authorships.countries:TR), son 7 gün.
- `openalex_turkce`: aynı alan, Türkçe makaleler (language:tr), son 7 gün. Çoğu DergiPark dergisidir; DergiPark'ın
  kendi OAI-PMH ucu (/api/) robots.txt ile yasak olduğundan DergiPark künyeleri bu yoldan gelir (13 Ara 2026).
- `openalex_dergi`: tek bir derginin (kayıttaki `issn`, ISSN-L) son 30 gündeki makaleleri; alan süzgeci yok (dergi
  zaten tarım/veteriner/gıda dergisidir). Her dergi ayrı yayıncıdır (Türkiye 250, bilimsel dergiler); OpenAlex yalnız
  erişim yoludur. Künyedir, bulgu değildir. Aynı makale başka kanaldan da gelirse DOI bağlantısı aynıdır (tekil kalır).
- `openalex_kurum`: tek bir kurumun (kayıttaki `openalex_kurum`, OpenAlex kurum kimliği; alt birimleri dahil:
  `authorships.institutions.lineage`) son 30 gündeki tarım alanı (field 11) makaleleri. Türkiye 250 üniversite ve
  araştırma enstitüleri: kurumun kendi sitesinde makine okunur tarihli liste olmadığında kurumun yayın üretimi.
  Künyedir, bulgu değildir; bir makalenin birden çok kurumu olabilir, DOI bağlantısı aynı olduğundan tekil kalır.
- `wp_json`: WordPress sitelerinin herkese açık yazı listesi (`/wp-json/wp/v2/posts`), kaydın kendi ana sayfa alan
  adında; son 30 gün, en yeni 30 yazı (tarih, bağlantı, başlık, özet). RSS'i kapatılmış WordPress kurumları için
  (ör. TZOB: `/feed/` ana sayfaya yönleniyor). robots API adresinde ayrıca denetlenir; giriş ya da anahtar gerekmez.
- `resmi_gazete`: Resmî Gazete'nin o günkü içindekiler sayfası (`/eskiler/YYYY/MM/YYYYMMDD.htm`; JSON değil, HTML,
  windows-1254). Her madde (`–– başlık`, kendi PDF/htm bağlantısıyla) bir satırdır; tarih dosya adındaki gündür,
  özet bölüm başlığıdır (YÖNETMELİKLER, TEBLİĞLER...). Tarım süzgeci (agri_only) yalnız tarımla ilgili mevzuatı bırakır.
  Günlük okunur (sayfa yalnız o günü verir); mükerrer sayılar ve ilân bölümü okunmaz. Mevzuat metni değil, künyedir.
- `nsf_odul`: ABD Ulusal Bilim Vakfı (NSF) Award Search API (`api.nsf.gov/services/v1/awards.json`; anahtar
  gerekmez, robots.txt yok → serbest), son 30 günde verilen ve özetinde "agriculture" geçen ödüller (Küresel 1000,
  patent ve Ar-Ge). Bağlantı ödülün kamuya açık sayfasıdır. Ödül, fonlanan bir araştırma projesidir; sonuç ya da
  çalışan teknoloji kanıtı değildir. Tarım süzgeci (agri_only) başlıkta tarım geçmeyenleri bırakmaz.
  UKRI Gateway to Research (`gtr.ukri.org/gtr/api`) 13 Ara 2026'da denendi: erişilebilir, ancak proje kayıtlarının
  tek tarihi toplu yükleme günü (3 Eyl 2026), başlangıç tarihi boş; tarihli liste kurulamadığı için kanal yoktur.
"""
import html
import json
import re
import urllib.parse
from datetime import date, timedelta

V2_KATMAN = "Veri toplama"
ACCEPT_JSON = "application/json"
SINIR = 30


def _https(u):
    u = str(u or "").strip()
    return "https://" + u[len("http://"):] if u.startswith("http://") else u


def _cdata(v):
    return v.get("cdata!", "") if isinstance(v, dict) else str(v or "")


def worldbank_wds(gun):
    bas = (date.fromisoformat(gun) - timedelta(days=30)).isoformat()
    q = {"format": "json", "rows": SINIR, "qterm": "agriculture", "strdate": bas, "srt": "docdt", "order": "desc",
         "majdocty_exact": "Publications & Research", "fl": "docdt,display_title,url,docty,abstracts"}
    return "https://search.worldbank.org/api/v3/wds?" + urllib.parse.urlencode(q)


def worldbank_wds_satirlar(veri):
    docs = (veri or {}).get("documents") or {}
    for k, d in docs.items():
        if k == "facets" or not isinstance(d, dict):
            continue
        yield {"link": _https(d.get("url")), "title": _cdata(d.get("display_title")).strip(),
               "stamp": str(d.get("docdt") or ""), "summary": _cdata(d.get("abstracts"))[:600]}


def openalex(gun, ek=""):
    bas = (date.fromisoformat(gun) - timedelta(days=7)).isoformat()
    q = {"filter": f"topics.field.id:11,{ek}from_publication_date:{bas},to_publication_date:{gun},type:article",
         "sort": "publication_date:desc", "per-page": SINIR, "select": "id,doi,display_name,publication_date"}
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(q, safe=":,")


def openalex_dergi(gun, kaynak):
    issn = str((kaynak or {}).get("issn") or "")
    if not re.fullmatch(r"\d{4}-\d{3}[\dX]", issn):
        raise ValueError(f"openalex_dergi: geçerli ISSN yok: {issn!r}")
    bas = (date.fromisoformat(gun) - timedelta(days=30)).isoformat()
    q = {"filter": f"primary_location.source.issn:{issn},from_publication_date:{bas},to_publication_date:{gun}",
         "sort": "publication_date:desc", "per-page": SINIR, "select": "id,doi,display_name,publication_date"}
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(q, safe=":,")


def openalex_kurum(gun, kaynak):
    kurum = str((kaynak or {}).get("openalex_kurum") or "")
    if not re.fullmatch(r"I\d{1,12}", kurum):
        raise ValueError(f"openalex_kurum: geçerli kurum kimliği yok: {kurum!r}")
    bas = (date.fromisoformat(gun) - timedelta(days=30)).isoformat()
    q = {"filter": f"authorships.institutions.lineage:{kurum},topics.field.id:11,from_publication_date:{bas},"
                   f"to_publication_date:{gun},type:article",
         "sort": "publication_date:desc", "per-page": SINIR, "select": "id,doi,display_name,publication_date"}
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(q, safe=":,")
def wp_json(gun, kaynak):
    u = urllib.parse.urlsplit(str((kaynak or {}).get("homepage") or ""))
    if u.scheme != "https" or not u.hostname or u.username or u.password or u.port:
        raise ValueError(f"wp_json: geçerli https ana sayfa yok: {u.geturl()!r}")
    bas = (date.fromisoformat(gun) - timedelta(days=30)).isoformat()
    q = {"per_page": SINIR, "after": f"{bas}T00:00:00", "orderby": "date", "order": "desc",
         "_fields": "date,link,title,excerpt"}
    return f"https://{u.hostname}/wp-json/wp/v2/posts?" + urllib.parse.urlencode(q)


def nsf_odul(gun):
    d = date.fromisoformat(gun)
    q = {"keyword": "agriculture", "dateStart": f"{d - timedelta(days=30):%m/%d/%Y}", "dateEnd": f"{d:%m/%d/%Y}",
         "printFields": "id,title,date,agency", "rpp": 25}
    return "https://api.nsf.gov/services/v1/awards.json?" + urllib.parse.urlencode(q, safe="/")


def nsf_odul_satirlar(veri):
    for a in ((veri or {}).get("response") or {}).get("award") or []:
        kimlik, tarih = str(a.get("id") or ""), str(a.get("date") or "")
        m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", tarih)
        if not re.fullmatch(r"\d{5,9}", kimlik) or not m:
            continue
        yield {"link": f"https://www.nsf.gov/awardsearch/showAward?AWD_ID={kimlik}",
               "title": str(a.get("title") or "").strip(), "stamp": f"{m[3]}-{m[1]}-{m[2]}", "summary": ""}


def _duz(v):
    v = v.get("rendered", "") if isinstance(v, dict) else str(v or "")
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", v))).strip()


def wp_json_satirlar(veri):
    for p in veri if isinstance(veri, list) else []:
        if isinstance(p, dict):
            yield {"link": _https(p.get("link")), "title": _duz(p.get("title")), "stamp": str(p.get("date") or ""),
                   "summary": _duz(p.get("excerpt"))[:600]}


RG_KOK = "https://www.resmigazete.gov.tr/eskiler/"


def resmi_gazete(gun):
    d = date.fromisoformat(gun)
    return f"{RG_KOK}{d:%Y/%m/%Y%m%d}.htm"


_RG_MADDE = re.compile(r'<a\s+href="([^"]+)"[^>]*>(.*?)</a>', re.S | re.I)
_RG_BOLUM = re.compile(r'<span style="font-weight: bold">([^<]{3,60})</span>', re.I)


def resmi_gazete_satirlar(govde):
    """İçindekiler HTML'i → satırlar. Yalnız `––` ile başlayan ve adı YYYYMMDD[-n].pdf|htm olan maddeler."""
    bolum, out = "", []
    konumlar = sorted([(m.start(), "b", m) for m in _RG_BOLUM.finditer(govde)] +
                      [(m.start(), "a", m) for m in _RG_MADDE.finditer(govde)], key=lambda x: x[0])
    for _, tur, m in konumlar:
        if tur == "b":
            bolum = html.unescape(m.group(1)).strip()
            continue
        dosya = re.fullmatch(r"(\d{4})(\d{2})(\d{2})(?:-\d+)?\.(?:pdf|htm)", m.group(1).strip())
        metin = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))).strip()
        if not dosya or not metin.startswith("––"):
            continue
        y, a, g = dosya.groups()
        out.append({"link": f"{RG_KOK}{y}/{a}/{m.group(1).strip()}", "title": metin.lstrip("– ").strip(),
                    "stamp": f"{y}-{a}-{g}", "summary": bolum})
    return out


def openalex_satirlar(veri):
    for w in (veri or {}).get("results") or []:
        yield {"link": _https(w.get("doi") or w.get("id")), "title": str(w.get("display_name") or "").strip(),
               "stamp": str(w.get("publication_date") or ""), "summary": ""}


KANALLAR = {"worldbank_wds": (worldbank_wds, worldbank_wds_satirlar), "openalex": (openalex, openalex_satirlar),
            "openalex_tr": (lambda gun: openalex(gun, "authorships.countries:TR,"), openalex_satirlar),
            "openalex_turkce": (lambda gun: openalex(gun, "language:tr,"), openalex_satirlar),
            "openalex_dergi": (openalex_dergi, openalex_satirlar), "openalex_kurum": (openalex_kurum, openalex_satirlar),
            "wp_json": (wp_json, wp_json_satirlar), "nsf_odul": (nsf_odul, nsf_odul_satirlar), "resmi_gazete": (resmi_gazete, resmi_gazete_satirlar)}
HTML_KANAL = {"resmi_gazete"}  # yanıt JSON değil: satır işlevi çözülmüş metni alır
KAYNAKLI = {"openalex_dergi", "openalex_kurum", "wp_json"}  # istek kaydın kendi alanını (issn, openalex_kurum, homepage) kullanır


def istek(ad, gun, kaynak=None):
    if ad not in KANALLAR:
        raise ValueError(f"Bilinmeyen API kanalı: {ad}")
    return KANALLAR[ad][0](gun, kaynak) if ad in KAYNAKLI else KANALLAR[ad][0](gun)


def satirlar(ad, govde):
    if ad in HTML_KANAL:
        metin = govde.decode("windows-1254", "replace") if isinstance(govde, bytes) else govde
        return [s for s in KANALLAR[ad][1](metin) if s["link"].startswith("https://") and s["title"] and s["stamp"]]
    try:
        veri = json.loads(govde)
    except ValueError as e:
        raise ValueError(f"API yanıtı JSON değil: {e}") from e
    return [s for s in KANALLAR[ad][1](veri) if s["link"].startswith("https://") and s["title"] and s["stamp"]]
