"""Türkiye karşılığı araması (V10-C, sunucu): SearXNG ile Türkçe meta arama. Yapay zekâ kullanmaz, yayın yok.

"Türkiye karşılığı bulunamadı" denen açık dünya gelişmeleri (practice_absent) için ürün + konu + "Türkiye" ifadesiyle
(ör. "domates tarım teknolojisi Türkiye") Türkçe arama yapılır. Sonuçlar KANIT DEĞİLDİR: editörün inceleyeceği
"olası Türkiye karşılığı" adaylarıdır; eksik kaydı ve güven düzeyi bu adımla değişmez.

Yalnızca sunucudaki SearXNG'ye (127.0.0.1) bağlanır. SearXNG erişilemezse durum "unavailable" yazılır ve adım
başarısız sayılır (sunucu kalp atışında "degraded" görünür); boş sonuç "karşılık yok" diye raporlanmaz.
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

SEARX = os.environ.get("SEARXNG_URL", "http://127.0.0.1:8888")
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
MAX_GAPS = 12
PER_GAP = 5
NOTE = "Olası Türkiye karşılıkları (SearXNG, Türkçe arama). Eşleşme kanıtı değildir; editör inceler."


def endpoint(base=SEARX):
    u = urllib.parse.urlsplit(base)
    if u.scheme != "http" or u.hostname not in ALLOWED_HOSTS:
        raise ValueError("SearXNG yalnızca sunucu içinden (127.0.0.1) kullanılır")
    return base.rstrip("/") + "/search"


def search(query, fetcher=None, base=SEARX):
    url = endpoint(base) + "?" + urllib.parse.urlencode({"q": query, "format": "json", "language": "tr"})
    if fetcher:
        return fetcher(url)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json"}), timeout=30) as r:
        return json.loads(r.read(5_000_000))


def domain(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host.removeprefix("www.")


def candidates(payload, limit=PER_GAP):
    """Türkiye alan adları (.tr) önce; aynı alan adından tek sonuç; yalnızca http(s) adresleri."""
    seen, rows = set(), []
    for r in payload.get("results", []):
        url = r.get("url") or ""
        if not url.startswith(("https://", "http://")):
            continue
        d = domain(url)
        if not d or d in seen:
            continue
        seen.add(d)
        rows.append({"url": url, "domain": d, "title": (r.get("title") or "")[:200],
                     "snippet": (r.get("content") or "")[:300], "engines": r.get("engines", [])[:5],
                     "turkish_domain": d.endswith(".tr")})
    rows.sort(key=lambda r: not r["turkish_domain"])
    return rows[:limit]


def select(gaps, limit=MAX_GAPS):
    open_gaps = [g for g in gaps if g.get("type") == "practice_absent" and g.get("status") == "open" and g.get("subjects")]
    open_gaps.sort(key=lambda g: (not g.get("cukurova_priority"), -g.get("evidence_domains", 0), g["id"]))
    return open_gaps[:limit]


def run(output, fetcher=None, base=SEARX):
    from app.comparison.draft import seo_phrase
    p = Path(output)
    gaps = json.loads((p / "gaps-report.json").read_text())["gaps"]
    items, status, error = [], "ok", None
    for g in select(gaps):
        query = seo_phrase(g)
        try:
            rows = candidates(search(query, fetcher, base))
        except Exception as e:  # SearXNG kapalı ya da yanıt bozuk: sonuçsuzluk "karşılık yok" sayılmaz
            status, error = "unavailable", f"{type(e).__name__}: {str(e)[:200]}"
            break
        items.append({"gap_id": g["id"], "title": g.get("development_title") or g["title"], "query": query,
                      "results": rows})
    report = {"status": status, "error": error, "note": NOTE, "searched": len(items),
              "with_candidates": sum(bool(i["results"]) for i in items),
              "candidates": sum(len(i["results"]) for i in items), "items": items, "publish_enabled": False}
    (p / "turkey-search.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({k: report[k] for k in ("status", "searched", "with_candidates", "candidates")}, ensure_ascii=False))
    return report


def summary(path):
    """Sunucu durum adımı için kısa özet (yalnızca standart kütüphane)."""
    d = json.loads(Path(path).read_text())
    print(json.dumps({k: d.get(k) for k in ("status", "error", "searched", "with_candidates", "candidates")}, ensure_ascii=False))
    for item in d.get("items", [])[:5]:
        print("-", item["query"], "→", ", ".join(r["domain"] for r in item.get("results", [])[:3]) or "sonuç yok")


def main(argv=None):
    a = argparse.ArgumentParser(description="SearXNG ile olası Türkiye karşılıkları (sunucu; yayın yok)")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--summary", help="Var olan turkey-search.json özetini yazdır")
    args = a.parse_args(argv)
    if args.summary:
        summary(args.summary)
        return 0
    return 0 if run(args.output)["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
