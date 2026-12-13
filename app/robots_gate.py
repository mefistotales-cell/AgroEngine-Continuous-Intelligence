"""Tek robots.txt kapısı (RFC 9309). Bütün toplayıcılar buradan geçer; dağınık robots kodu yoktur.

RFC 9309 §2.3.1:
- 2xx: dosya ayrıştırılır ve kurallara uyulur. Boş dosya: kural yok, **tümü serbest**. Gövde bir HTML sayfasıysa:
  engel/giriş/bot doğrulama izi taşıyorsa **tümü yasak** (temkinli yorum); iz yoksa sunucu robots.txt'yi bilmiyor ve
  bir site sayfası döndürüyordur ("soft 404", çoğu zaman ana sayfaya yönlendirme): 4xx gibi **tümü serbest**
  (Aşama 4.1, 13 Aralık 2026: EPDK ve Kalkınma Kütüphanesi bu yüzden yanlışlıkla kapalıydı).
- 4xx ("unavailable"): robots.txt yok sayılır, **tümü serbest**.
- 5xx ya da erişilemez ("unreachable": zaman aşımı, bağlantı, sertifika hatası): **tümü yasak**.
- Yönlendirmeler (en çok 5) izlenir; urllib bunu kendisi yapar.

Alan adı eşlemesi: bir alan adı başka bir alan adına kalıcı olarak taşındıysa (data.tuik.gov.tr ⇄
veriportali.tuik.gov.tr) ikisi aynı robots kurallarıyla değerlendirilir; kural kaynağı hedef alan adıdır.

Kullanım:
    rules = robots_gate.rules_for(url, fetch)      # fetch(url) → bayt; HTTP hatasında .code taşıyan istisna
    rules.can_fetch(AGENT, url); rules.site_maps(); rules.reason
"""
import re
import urllib.parse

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


class Rfc9309:
    """RFC 9309 robots.txt ayrıştırıcısı (Aşama 4.1). urllib.robotparser yerine:

    - Aynı ajana uyan BÜTÜN gruplar birleştirilir (§2.2.1). robotparser yalnız ilkini okuyordu: agris.fao.org'da birinci
      `*` grubu `Disallow: /`, ikinci `*` grubu `Allow: /search/*?query=*` diyor; birleşince arama açıktır.
    - `*` (her dizi) ve `$` (son) joker karakterleri (§2.2.3). robotparser bunları düz metin sanıyordu.
    - En uzun eşleşen kural kazanır; eşitlikte Allow kazanır (§2.2.2). /robots.txt her zaman serbesttir.
    - Ajana özel grup varsa yalnız o (birleşmiş) gruplar, yoksa `*` grupları uygulanır.
    """

    def __init__(self, lines):
        self.groups, self._sitemaps = [], []
        agents, rules, in_rules = [], [], False
        for raw in lines:
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, val = (x.strip() for x in line.split(":", 1))
            key = key.lower()
            if key == "user-agent":
                if in_rules:
                    self.groups.append((agents, rules))
                    agents, rules, in_rules = [], [], False
                agents.append(val.lower())
            elif key in ("allow", "disallow"):
                if agents:
                    in_rules = True
                    if val:
                        rules.append((key == "allow", val))
            elif key == "sitemap" and val:
                self._sitemaps.append(val)
        if agents:
            self.groups.append((agents, rules))

    @property
    def has_rules(self):
        return bool(self.groups)

    def _rules_for(self, agent):
        token = agent.split("/", 1)[0].strip().lower()
        own = [r for a, r in self.groups if token and any(x != "*" and x == token for x in a)]
        if own:
            return [x for r in own for x in r]
        return [x for a, r in self.groups if "*" in a for x in r]

    @staticmethod
    def _norm(path):
        # Yüzde kodlamasını tek biçime getir (ayrılmış karakterler korunur), büyük harf kodlar.
        return urllib.parse.quote(urllib.parse.unquote(path), safe="/?=&;:@!$'()*+,%-._~")

    @staticmethod
    def _regex(pattern):
        end = pattern.endswith("$")
        body = Rfc9309._norm(pattern[:-1] if end else pattern)
        return re.compile("^" + ".*".join(re.escape(part) for part in body.split("*")) + ("$" if end else ""))

    def can_fetch(self, agent, url):
        u = urllib.parse.urlsplit(url)
        path = (u.path or "/") + ("?" + u.query if u.query else "")
        if u.path == "/robots.txt":
            return True
        path = self._norm(path)
        best = None  # (uzunluk, allow)
        for allow, pattern in self._rules_for(agent):
            if self._regex(pattern).match(path):
                cand = (len(pattern), allow)
                if best is None or cand[0] > best[0] or (cand[0] == best[0] and allow):
                    best = cand
        return True if best is None else best[1]

    def site_maps(self):
        return list(self._sitemaps)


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

# Engel/giriş/bot doğrulama sayfası izleri (küçük harf). Bunlardan biri varsa HTML yanıt engel sayılır: tümü yasak.
BLOCK_MARKS = (b"just a moment", b"cf-chl", b"challenge-platform", b"captcha", b"attention required", b"access denied",
               b"forbidden", b"erisim engel", b"eri\xc5\x9fim engel", b"engellendi", b"_incapsula_", b"incapsula incident",
               b"ddos-guard", b"sgcaptcha", b"request rejected", b"bot verification", b"unauthorized", b"yetkisiz")


def block_page(body):
    b = body[:20000].lower()
    return any(m in b for m in BLOCK_MARKS)


def evaluate(status, body=b"", content_type="", detail=""):
    """Durum kodu + gövde → kurallar (RFC 9309). detail: erişilemezlikte gerçek neden (yalnız kayıt için)."""
    if status is None or status >= 500:
        why = f"HTTP Error {status}" if status else "bağlantı yok" + (f": {detail}" if detail else "")
        return Rules(DENY_ALL, reason=f"erişilemez ({why})")
    if 400 <= status < 500:
        return Rules(ALLOW_ALL, reason=f"robots.txt yok ({status})")
    if not body.strip():
        # Boş dosya hiç kural içermez: RFC 9309'a göre her şey serbest. Bazı sunucular boş gövdeye text/html yazar
        # (kalkinmakutuphanesi.gov.tr); eski kural bunu "HTML engel sayfası" sanıp tümü yasak sayıyordu (Aşama 4.1).
        return Rules(ALLOW_ALL, reason="robots.txt boş (kural yok)")
    if looks_like_html(body, content_type):
        if block_page(body):
            return Rules(DENY_ALL, reason="robots.txt yerine HTML sayfası (engel/giriş sayfası)")
        # Engel izi taşımayan HTML: sunucu robots.txt'yi bilmiyor ve sitenin bir sayfasını (çoğu zaman ana sayfayı,
        # yönlendirmeyle) döndürüyor; "soft 404". Bu robots.txt'nin yokluğudur (4xx ile aynı), engel değildir.
        # Örnek: epdk.gov.tr/robots.txt → 302 → ana sayfa. Gövde yine de robots kuralı içeriyorsa onlar uygulanır.
        rp = Rfc9309(body.decode("utf-8", errors="replace").splitlines())
        if rp.has_rules:
            return Rules(PARSED, rp, reason="robots.txt okundu (HTML türüyle)")
        return Rules(ALLOW_ALL, reason="robots.txt yok (HTML sayfası döndü, engel izi yok)")
    rp = Rfc9309(body.decode("utf-8", errors="replace").splitlines())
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
