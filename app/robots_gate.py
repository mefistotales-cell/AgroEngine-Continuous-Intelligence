"""Tek robots.txt kapısı (RFC 9309). Bütün toplayıcılar buradan geçer; dağınık robots kodu yoktur.

RFC 9309 §2.3.1:
- 2xx: dosya ayrıştırılır ve kurallara uyulur. Ancak gövde bir HTML sayfasıysa (engel/giriş/hata sayfası)
  robots.txt değildir: **tümü yasak** sayılır (temkinli yorum; sunucu robots dosyası yerine sayfa döndürüyor).
- 4xx ("unavailable"): robots.txt yok sayılır, **tümü serbest**.
- 5xx ya da erişilemez ("unreachable": zaman aşımı, bağlantı, sertifika hatası): **tümü yasak**.
- Yönlendirmeler (en çok 5) izlenir; urllib bunu kendisi yapar.

Alan adı eşlemesi: bir alan adı başka bir alan adına kalıcı olarak taşındıysa (data.tuik.gov.tr ⇄
veriportali.tuik.gov.tr) ikisi aynı robots kurallarıyla değerlendirilir; kural kaynağı hedef alan adıdır.

Kullanım:
    rules = robots_gate.rules_for(url, fetch)      # fetch(url) → bayt; HTTP hatasında .code taşıyan istisna
    rules.can_fetch(AGENT, url); rules.site_maps(); rules.reason
"""
import urllib.parse
import urllib.robotparser

# Kalıcı taşınmış alan adları: her iki yönde aynı kurallar (kaynak: sunucudan gözlenen 301/302, 8 Aralık 2026)
ALIASES = {"data.tuik.gov.tr": "veriportali.tuik.gov.tr"}
_REVERSE = {v: k for k, v in ALIASES.items()}

ALLOW_ALL, DENY_ALL, PARSED = "tümü serbest (4xx)", "tümü yasak", "kurallar"
_CACHE = {}


def canonical(host):
    return ALIASES.get(host, host)


def same_site(a, b):
    """İki alan adı eşlemeyle aynı siteyse True (ör. data.tuik.gov.tr ile veriportali.tuik.gov.tr)."""
    return canonical(a) == canonical(b)


def hosts_with_aliases(hosts):
    out = list(hosts)
    for h in hosts:
        for x in (ALIASES.get(h), _REVERSE.get(h)):
            if x and x not in out:
                out.append(x)
    return out


class Rules:
    def __init__(self, kind, parser=None, reason=""):
        self.kind, self.parser, self.reason = kind, parser, reason

    def can_fetch(self, agent, url):
        if self.kind == ALLOW_ALL:
            return True
        if self.kind == DENY_ALL:
            return False
        return self.parser.can_fetch(agent, url)

    def site_maps(self):
        return (self.parser.site_maps() if self.parser else None) or []

    def __repr__(self):
        return f"Rules({self.kind}: {self.reason})"


def looks_like_html(body, content_type=""):
    head = body[:512].lstrip().lower()
    return "html" in str(content_type).lower() or head.startswith((b"<!doctype", b"<html", b"<head", b"<body", b"<?xml"))


def cause(exc):
    """İstisnanın gerçek nedeni, kısa ve tek satır (ör. "TimeoutError: timed out").

    Karar değişmez (erişilemez → tümü yasak); yalnız kayıt doğru olur: zaman aşımı, sertifika, DNS ya da onaylı
    yayıncı dışına yönlendirme ayrı ayrı görülür (V4 §18 kök neden).
    """
    inner = getattr(exc, "reason", None)  # urllib.error.URLError asıl hatayı .reason içinde taşır
    e = inner if isinstance(inner, BaseException) else exc
    text = " ".join(str(e).split())[:CAUSE_CHARS]
    return f"{type(e).__name__}: {text}" if text else type(e).__name__


CAUSE_CHARS = 100


def evaluate(status, body=b"", content_type="", detail=""):
    """Durum kodu + gövde → kurallar (RFC 9309). detail: erişilemezlikte gerçek neden (yalnız kayıt için)."""
    if status is None or status >= 500:
        why = f"HTTP Error {status}" if status else "bağlantı yok" + (f": {detail}" if detail else "")
        return Rules(DENY_ALL, reason=f"erişilemez ({why})")
    if 400 <= status < 500:
        return Rules(ALLOW_ALL, reason=f"robots.txt yok ({status})")
    if looks_like_html(body, content_type):
        return Rules(DENY_ALL, reason="robots.txt yerine HTML sayfası (engel/giriş sayfası)")
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(body.decode("utf-8", errors="replace").splitlines())
    return Rules(PARSED, rp, reason="robots.txt okundu")


def fetch_rules(host, fetch):
    """fetch(url) → bayt ya da (bayt, son adres); HTTP hatası `.code` taşır. Diğer her hata: erişilemez."""
    url = f"https://{canonical(host)}/robots.txt"
    try:
        got = fetch(url)
    except Exception as e:  # noqa: BLE001 — RFC 9309: durum koduna göre karar
        code = getattr(e, "code", None)
        return evaluate(code, detail=cause(e)) if isinstance(code, int) else evaluate(None, detail=cause(e))
    body = got[0] if isinstance(got, tuple) else got
    return evaluate(200, body or b"")


def rules_for(url, fetch, cache=True):
    host = urllib.parse.urlsplit(url).hostname or ""
    key = (canonical(host), fetch)  # aynı çalışmada aynı alan adı bir kez sorulur
    if cache and key in _CACHE:
        return _CACHE[key]
    rules = fetch_rules(host, fetch)
    if cache:
        _CACHE[key] = rules
    return rules


def allowed(url, agent, fetch, cache=True):
    return rules_for(url, fetch, cache).can_fetch(agent, url)


def clear():
    _CACHE.clear()
