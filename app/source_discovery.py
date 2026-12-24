"""Kaynak keşif ve doğrulama motoru (V10 Global Source Discovery Engine, 1. aşama).

Aday havuzundaki (config/source_candidates.json) ve kayıtlı ama kapalı (global_sources.json) kaynaklar
doğrulanır. Doğrulama:
  1. robots.txt alınır; ana sayfa ve besleme adresi taranabilir olmalıdır.
  2. Ana sayfadaki <link rel="alternate"> beslemeleri, sonra yaygın besleme yolları denenir
     (/feed, /rss, /rss.xml, /feed.xml, /atom.xml, /index.xml, /feeds/posts/default).
  3. Besleme gerçekten RSS/Atom olarak ayrıştırılmalı ve en az bir başlık + bağlantı içermelidir.
Yalnızca yayıncının kendi alan adına (ve onun www/alt adına) gidilir; dışarı yönlendirme reddedilir
(source_intake ile aynı güvenlik kuralları). Hiçbir kaynak bu modülle kendiliğinden etkinleşmez:
doğrulanan kaynaklar PR ile global_sources.json'a eklenir.
"""
import argparse
import json
import urllib.parse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from defusedxml import ElementTree as ET

from app.source_intake import AGENT, Links, allowed, fetch
from app.yanit import birlestir

ROOT = Path(__file__).resolve().parents[1]
FEED_PATHS = ("/feed", "/feed/", "/rss", "/rss.xml", "/feed.xml", "/atom.xml", "/index.xml", "/feeds/posts/default")


def hosts_for(url):
    host = urllib.parse.urlsplit(url).hostname or ""
    base = host.removeprefix("www.")
    return {host, base, "www." + base}


def parse_feed_date(value):
    """Return an aware UTC datetime; unknown or ambiguous dates are ignored."""
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            stamp = parsedate_to_datetime(value)
        except (ValueError, TypeError, OverflowError):
            return None
    if stamp is None or stamp.tzinfo is None:
        return None
    try:
        return stamp.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None


def feed_stats(raw):
    """RSS/Atom ise öğe sayısı ve en yeni tarih metni; değilse ValueError."""
    root = ET.fromstring(raw)
    if root.tag.split("}")[-1] not in ("rss", "feed", "RDF"):
        raise ValueError("RSS/Atom değil")
    items, latest = 0, None
    for e in root.iter():
        if e.tag.split("}")[-1] not in ("item", "entry"):
            continue
        fields = {x.tag.split("}")[-1]: x for x in e}
        title = "".join(fields["title"].itertext()).strip() if "title" in fields else ""
        link = fields.get("link")
        href = ("".join(link.itertext()).strip() or link.get("href", "")) if link is not None else ""
        if title and href:
            items += 1
            stamp = next(("".join(fields[k].itertext()).strip() for k in ("pubDate", "published", "updated", "date") if k in fields), "")
            parsed = parse_feed_date(stamp)
            if parsed is not None and (latest is None or parsed > latest):
                latest = parsed
    if not items:
        raise ValueError("beslemede başlık ve bağlantılı öğe yok")
    return items, latest.isoformat().replace("+00:00", "Z") if latest is not None else ""


def verify(source, fetcher=fetch):
    """Tek kaynak: {"status": "verified"|"failed", "feed_url", "items", "reason"}."""
    home = source["homepage"]
    hosts = hosts_for(home)
    out = {k: source.get(k) for k in ("name", "homepage", "region", "country", "language", "kind", "topics")}
    try:
        host = urllib.parse.urlsplit(home).hostname
        from app import robots_gate  # RFC 9309: 4xx serbest, 5xx/erişilemez/HTML yasak
        rp = robots_gate.rules_for("https://" + host + "/", lambda u: fetcher(u, hosts), cache=False)
    except Exception as e:  # beklenmeyen hata: izin varsayılmaz
        return out | {"status": "failed", "reason": f"robots.txt alınamadı: {str(e)[:120]}"}
    if not rp.can_fetch(AGENT, home):
        return out | {"status": "failed", "reason": f"robots.txt ana sayfayı yasaklıyor ({rp.reason})"}
    candidates = []
    if source.get("feed_url"):
        candidates.append(source["feed_url"])
    try:
        raw, final = fetcher(home, hosts)
        parser = Links()
        parser.feed(raw.decode("utf-8", errors="replace"))
        candidates += [u for u in (birlestir(final, x) for x in parser.feeds) if u]
    except Exception as e:
        out["homepage_error"] = str(e)[:120]
    root = "https://" + urllib.parse.urlsplit(home).hostname
    candidates += [root + p for p in FEED_PATHS]
    tried = []
    for url in dict.fromkeys(candidates):
        if len(tried) >= 10:
            break
        if not allowed(url, hosts) or not rp.can_fetch(AGENT, url):
            continue
        tried.append(url)
        try:
            raw, final = fetcher(url, hosts)
            items, latest = feed_stats(raw)
            return out | {"status": "verified", "feed_url": final if allowed(final, hosts) else url,
                          "items": items, "latest": latest, "verified_on": date.today().isoformat()}
        except Exception:
            continue
    reason = "çalışan RSS/Atom beslemesi bulunamadı" + (f" ({out['homepage_error']})" if out.get("homepage_error") else "")
    return out | {"status": "failed", "reason": reason, "tried": len(tried)}


def pool(candidates_path, registry_path):
    """Doğrulanacaklar: aday havuzu + kayıtlı ama kapalı kaynaklar; aynı alan adı bir kez."""
    registry = json.loads(Path(registry_path).read_text(encoding="utf-8"))
    active = {h for s in registry if s.get("enabled") for h in hosts_for(s["homepage"])}
    rows = [dict(s, origin="kapalı kayıt") for s in registry if not s.get("enabled")]
    if Path(candidates_path).exists():
        rows += [dict(c, origin="aday") for c in json.loads(Path(candidates_path).read_text(encoding="utf-8"))["candidates"]]
    seen, out = set(active), []
    for r in rows:
        key = urllib.parse.urlsplit(r["homepage"]).hostname.removeprefix("www.") + urllib.parse.urlsplit(r["homepage"]).path.rstrip("/")
        if key in seen or (urllib.parse.urlsplit(r["homepage"]).path.strip("/") == "" and hosts_for(r["homepage"]) & active):
            continue
        seen.add(key)
        out.append(r)
    return out, len({s["homepage"] for s in registry if s.get("enabled")})


def coverage(results, active_count):
    ok = [r for r in results if r["status"] == "verified"]
    return {"active_before": active_count, "checked": len(results), "verified": len(ok), "failed": len(results) - len(ok),
            "total_if_promoted": active_count + len(ok),
            "by_region": dict(Counter(r.get("region") for r in ok)), "by_language": dict(Counter(r.get("language") for r in ok)),
            "by_kind": dict(Counter(r.get("kind") for r in ok)), "by_country": dict(Counter(r.get("country") or r.get("region") for r in ok)),
            "failure_reasons": dict(Counter(r["reason"].split(":")[0].split(" (")[0] for r in results if r["status"] != "verified"))}


OZET_ADAY = 20


def ozet(report):
    """Sunucu paketine ve panele giden kısa özet (`ozet.json`): kaç aday doğrulandı, en yeni yayınlayan ilk 20 aday.
    Kaynak kendiliğinden açılmaz; kayda ekleme PR ile olur."""
    ok = sorted((r for r in report["results"] if r["status"] == "verified"), key=lambda r: r.get("latest") or "", reverse=True)
    c = report["coverage"]
    return {"date": report["date"], "bakilan": c["checked"], "dogrulanan": c["verified"], "elenen": c["failed"],
            "elenme_nedenleri": c["failure_reasons"],
            "adaylar": [{k: r.get(k) for k in ("name", "homepage", "feed_url", "country", "language", "kind", "items", "latest")}
                        for r in ok[:OZET_ADAY]], "publish_enabled": False}


def run(output, candidates_path=None, registry_path=None, workers=12):
    candidates_path = candidates_path or ROOT / "config/source_candidates.json"
    registry_path = registry_path or ROOT / "config/global_sources.json"
    rows, active = pool(candidates_path, registry_path)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(verify, rows))
    report = {"date": date.today().isoformat(), "coverage": coverage(results, active), "results": results, "publish_enabled": False}
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)
    (p / "source-verification.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    (p / "ozet.json").write_text(json.dumps(ozet(report), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"coverage": report["coverage"]}, ensure_ascii=False))
    for r in results:  # iş akışı kaydından PR'a aktarılabilsin diye tek satır
        if r["status"] == "verified":
            print("VERIFIED " + json.dumps({k: r.get(k) for k in ("name", "homepage", "feed_url", "region", "country", "language", "kind", "topics", "items", "latest")}, ensure_ascii=False))
    return report


def main(argv=None):
    a = argparse.ArgumentParser(description="Aday ve kapalı kaynakları doğrula (yalnızca okuma, etkinleştirme yok)")
    a.add_argument("output", nargs="?", default="discovery-output")
    a.add_argument("--candidates")
    a.add_argument("--registry")
    args = a.parse_args(argv)
    run(args.output, args.candidates, args.registry)


if __name__ == "__main__":
    main()
