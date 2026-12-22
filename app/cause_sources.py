"""Neden kaynak kataloğu.

Katalog neden yazmaz ve ölçüm taşımaz. Her satır bir adres, kategori, lisans notu ve kökendir.
Güven tavanı kayıttadır: haber ve belge olmayan adres en çok G1, tek birincil belge en çok G2.
G3 iki köken ister; bu dosya onu üretmez. Erişim sınaması elle çalışır. Test ve CI ağa çıkmaz.

  python -m app.cause_sources validate
  python -m app.cause_sources check-access [--timeout 20] [--id KIMLIK]
"""
import argparse
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
DEFAULT = Path(__file__).resolve().parents[1] / "config/cause_sources.json"
BODY_CAP = 512
# Giriş isteyen kapılar. Katalogda dursalar bile check-access istek atmaz.
LOGIN_HOSTS = frozenset({
    "cds.climate.copernicus.eu",
    "data.tuik.gov.tr",
    "veriportali.tuik.gov.tr",
})
CLIMATE_ORIGINS = frozenset({"mgm", "nasa"})
CATEGORIES = frozenset({"iklim", "ekonomi", "bilimsel", "veri_tanim"})
FORMATS = frozenset({"pdf", "html", "api", "arama", "yok"})
OPEN_USES = frozenset({"atif", "iklim_ozet", "arama"})
EXCLUSIVE_USES = frozenset({"hesap_yok", "kullanilmaz", "gonderilmez", "adres_yok"})
USES = OPEN_USES | EXCLUSIVE_USES
_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_MEASUREMENT = re.compile(
    r"\d+(?:[.,]\d+)?\s*(?:%|‰|mm\b|kg\b|ton\b|dekar\b|hektar\b|°C)|yüzde\s+\d",
    re.IGNORECASE,
)
_SECRET = re.compile(r"(?:token|api[_-]?key|password|secret|access[_-]?key)=", re.IGNORECASE)
_DATE = re.compile(r"20\d\d-\d\d-\d\d")
FORBIDDEN_KEYS = frozenset({"quote", "cause", "neden", "value", "ratio"})
LOCKED_RULES = {
    "ai_writes_causes": False,
    "quote_max_chars": 400,
    "explained_confidence": ["G3", "G4"],
    "official_cause_explains": True,  # editör kararı, 22 Aralık 2026
    "news_max_confidence": "G1",
    "no_source_sentence": "neden bilinmiyor",
    "data_definition_always_candidate": True,
    "climate_summary_origins": ["mgm", "nasa"],
    "copernicus_account": False,
    "cimer_send": False,
    "publish_enabled": False,
}


class CauseCatalogError(ValueError):
    def __init__(self, messages):
        super().__init__("\n".join(messages))
        self.messages = list(messages)


class _Status(Exception):
    """robots kapısına durum kodu taşır (gövde yok)."""

    def __init__(self, code):
        super().__init__(str(code))
        self.code = code


def load(path=None):
    return json.loads(Path(path or DEFAULT).read_text(encoding="utf-8"))


def _host(url):
    return (urllib.parse.urlsplit(url or "").hostname or "").lower()


def _strings(obj, key=None):
    if isinstance(obj, str):
        yield key, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _strings(v, k)
    elif isinstance(obj, list):
        for item in obj:
            yield from _strings(item, key)


def _keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from _keys(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _keys(item)


def problems(data):
    """Politika ihlalleri. Boş liste: katalog kullanılabilir. Şema ayrıca testte doğrulanır."""
    out = []
    if not isinstance(data, dict):
        return ["katalog nesne değil"]
    if data.get("publish_enabled") is not False:
        out.append("publish_enabled kapalı kalır")
    if not re.fullmatch(r"20\d\d-\d\d-\d\d", str(data.get("checked") or "")):
        out.append("checked tarihi")
    rules = data.get("rules")
    if rules != LOCKED_RULES:
        out.append("rules karar 9 ile kilitli")
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        return out + ["kaynak listesi boş"]
    seen_keys = set(_keys(data))
    for key in sorted(seen_keys & FORBIDDEN_KEYS):
        out.append(f"yasak alan: {key}")
    for key, text in _strings(data):
        if key == "url":
            continue
        if _MEASUREMENT.search(text):
            out.append("ölçüm (yüzde, mm, kg, ton, dekar) katalogda durmaz")
            break
    ids = [s.get("id") for s in sources if isinstance(s, dict)]
    if len(ids) != len(set(ids)):
        out.append("kimlikler tekil olmalı")
    seen_url = {}
    climate = set()
    for src in sources:
        if not isinstance(src, dict):
            out.append("kaynak nesne değil")
            continue
        sid = str(src.get("id"))
        url = src.get("url")
        uses = src.get("uses") if isinstance(src.get("uses"), list) else []
        use_set = set(uses)
        origin = src.get("origin_id")
        if not _ID.match(str(sid)):
            out.append(f"{sid}: kimlik biçimi")
        for token, label in ((src.get("publisher_id"), "yayıncı"), (origin, "köken")):
            if not _ID.match(str(token or "")):
                out.append(f"{sid}: {label} kimliği")
        if src.get("category") not in CATEGORIES:
            out.append(f"{sid}: kategori")
        if src.get("format") not in FORMATS:
            out.append(f"{sid}: biçim")
        if len(uses) != len(use_set) or not use_set <= USES:
            out.append(f"{sid}: uses")
        exclusive = use_set & EXCLUSIVE_USES
        if exclusive and use_set != exclusive:
            out.append(f"{sid}: kullanılmayan işaret başka rolle karışmaz")
        if len(exclusive) > 1:
            out.append(f"{sid}: tek kullanılmama gerekçesi")
        ceiling = src.get("confidence_ceiling")
        if exclusive:
            if ceiling != "G0":
                out.append(f"{sid}: kullanılmayan kaynağın tavanı G0")
        elif src.get("news") or not src.get("primary") or not src.get("document"):
            if ceiling != "G1":
                out.append(f"{sid}: haber, ikincil veya portal en çok G1")
        elif ceiling != "G2":
            out.append(f"{sid}: tek birincil belgenin tavanı G2")
        if src.get("news") and src.get("primary"):
            out.append(f"{sid}: haber birincil sayılmaz")
        if src.get("news") and ceiling not in {"G0", "G1"}:
            out.append(f"{sid}: haber en çok G1")
        license_note = src.get("license_note") or ""
        if license_note != "doğrulanmadı" and not str(license_note).startswith("okundu: "):
            out.append(f"{sid}: lisans ya doğrulanmadı ya da okundu: ile başlar")
        access = src.get("access_note") or ""
        if access != "adres yok" and not _DATE.search(str(access)):
            out.append(f"{sid}: erişim notu tarihli olmalı")
        host = _host(url) if isinstance(url, str) else ""
        if url is None:
            if src.get("format") != "yok" or src.get("probe") or src.get("document"):
                out.append(f"{sid}: adresi olmayan kayıt yoklanmaz ve belge sayılmaz")
            if not exclusive:
                out.append(f"{sid}: adresi olmayan kayıt uses ile gerekçelenir")
        elif not isinstance(url, str):
            out.append(f"{sid}: adres")
        else:
            parts = urllib.parse.urlsplit(url)
            if parts.scheme != "https" or not parts.hostname or parts.username or parts.password or _SECRET.search(url):
                out.append(f"{sid}: adres yalnız https, parolasız")
            if src.get("format") == "yok":
                out.append(f"{sid}: adresi olan kaydın biçimi yok olamaz")
            pair = (url, src.get("category"))
            if pair in seen_url:
                out.append(f"{sid}: aynı adres ve kategori {seen_url[pair]} ile çakışıyor")
            seen_url[pair] = sid
        expect_probe = bool(url) and not exclusive and host not in LOGIN_HOSTS
        if bool(src.get("probe")) != expect_probe:
            out.append(f"{sid}: probe bayrağı kullanıma uymuyor")
        same = src.get("same_origin_as")
        if not isinstance(same, list):
            out.append(f"{sid}: same_origin_as")
        else:
            for other in same:
                if not _ID.match(str(other)) or other == origin:
                    out.append(f"{sid}: same_origin_as")
        if "iklim_ozet" in use_set:
            climate.add(origin)
            if src.get("category") != "iklim" or origin not in CLIMATE_ORIGINS:
                out.append(f"{sid}: iklim özeti yalnız MGM veya NASA POWER")
        if src.get("confidence_ceiling") in {"G3", "G4"}:
            out.append(f"{sid}: G3 ve G4 tek kaynaktan yazılmaz")
    if climate != CLIMATE_ORIGINS:
        out.append("iklim özeti kökenleri tam olarak mgm ve nasa olmalı")
    return out


def counts_as_origin(origin_id):
    """Adlandırılmış köken G3 çiftine girebilir. dogrulanmadi girmez. Bu fonksiyon neden kurmaz."""
    return bool(_ID.match(str(origin_id or ""))) and origin_id != "dogrulanmadi"


def origins_differ(left, right, catalog):
    """İki köken kimliği ayrı mı. Aynı kimlik, doğrulanmamış köken veya same_origin_as bağı varsa hayır.

    Alıntı, yıl ve ürün eşleşmesi bu fonksiyonda yok. True, G3 olduğu anlamına gelmez.
    """
    if left == right or not counts_as_origin(left) or not counts_as_origin(right):
        return False
    linked = {}
    for src in catalog["sources"]:
        linked.setdefault(src["origin_id"], set()).update(src.get("same_origin_as") or [])
    return right not in linked.get(left, ()) and left not in linked.get(right, ())


def require(data):
    msgs = problems(data)
    if msgs:
        raise CauseCatalogError(msgs)
    return data


def _robots_fetch(opener, timeout):
    def fetch(url):
        got = opener(url, timeout)
        status = got[0]
        body = got[1] if len(got) > 1 else b""
        if status >= 400:
            raise _Status(status)
        if isinstance(body, str):
            body = body.encode("utf-8")
        return bytes(body or b"")
    return fetch


def _row(src, result, detail):
    return {"id": src["id"], "result": result, "detail": str(detail)}


def check_access(data, opener, timeout=20, only=None):
    """Her yoklanan adres için bir sonuç. Ulaşılamayan kayıt hatayı düşürmez.

    opener(url, timeout) → (durum, gövde, son_adres). Sonuç satırına gövde yazılmaz;
    gövde yalnız robots.txt ayrıştırmasında okunur.
    probe false, adresi boş veya girişli kapı olan satıra istek gitmez.
    robots.txt erişilemezse belge istenmez.
    """
    require(data)
    if not 0 < float(timeout) <= 60:
        raise ValueError("zaman aşımı 1–60 saniye")
    known = {s["id"] for s in data["sources"]}
    wanted = set(only) if only else None
    if wanted:
        missing = wanted - known
        if missing:
            raise CauseCatalogError([f"bilinmeyen kimlik: {i}" for i in sorted(missing)])
    from app import robots_gate
    robots_gate.clear()
    fetch = _robots_fetch(opener, timeout)
    rows = []
    try:
        for src in data["sources"]:
            if wanted and src["id"] not in wanted:
                continue
            if not src.get("probe") or not src.get("url"):
                rows.append(_row(src, "yoklanmaz", ",".join(src.get("uses") or [])))
                continue
            if _host(src["url"]) in LOGIN_HOSTS:
                rows.append(_row(src, "yoklanmaz", "girişli adres"))
                continue
            rules = robots_gate.rules_for(src["url"], fetch)
            if rules.kind == robots_gate.DENY_ALL and str(rules.reason).startswith("erişilemez"):
                rows.append(_row(src, "erişilemedi", "robots"))
                continue
            if not rules.can_fetch(AGENT, src["url"]):
                rows.append(_row(src, "robots yasak", rules.reason))
                continue
            try:
                got = opener(src["url"], timeout)
            except urllib.error.HTTPError as e:
                rows.append(_row(src, "http", getattr(e, "code", "http")))
                continue
            except Exception as e:  # noqa: BLE001 — ağ hatası kayıt olur, komut düşmez
                rows.append(_row(src, "erişilemedi", type(e).__name__))
                continue
            status = int(got[0])
            final = got[2] if len(got) > 2 and got[2] else src["url"]
            final_host = _host(final)
            if final_host in LOGIN_HOSTS or status in (401, 403):
                rows.append(_row(src, "giriş veya yasak", status if status in (401, 403) else final_host))
            elif final_host != _host(src["url"]):
                rows.append(_row(src, "yönlendi", final_host))
            elif 200 <= status < 400:
                rows.append(_row(src, "erişildi", status))
            else:
                rows.append(_row(src, "http", status))
    finally:
        robots_gate.clear()
    return rows


def default_opener(url, timeout):
    """TLS doğrulamalı kısa okuma. Gövdenin ilk 512 baytı döner; komut çıktısına yazılmaz."""
    from app import tls
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"})
    try:
        with tls.urlopen(req, timeout=timeout) as resp:
            body = resp.read(BODY_CAP)
            return resp.status, body, resp.geturl()
    except urllib.error.HTTPError as e:
        raw = e.read(BODY_CAP) if getattr(e, "fp", None) else b""
        return e.code, raw, getattr(e, "url", None) or url


def main(argv=None):
    ap = argparse.ArgumentParser(description="Neden kaynak kataloğu (yayın yok, neden yazılmaz)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("--catalog", default=str(DEFAULT))
    c = sub.add_parser("check-access")
    c.add_argument("--catalog", default=str(DEFAULT))
    c.add_argument("--timeout", type=float, default=20)
    c.add_argument("--id", action="append")
    args = ap.parse_args(argv)
    data = load(args.catalog)
    msgs = problems(data)
    if msgs:
        print("\n".join(msgs))
        return 2
    if args.cmd == "validate":
        print(f"katalog geçerli: {len(data['sources'])} kaynak")
        return 0
    try:
        rows = check_access(data, default_opener, timeout=args.timeout, only=args.id)
    except (CauseCatalogError, ValueError) as e:
        print(e)
        return 2
    for row in rows:
        print(f"{row['id']}\t{row['result']}\t{row['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
