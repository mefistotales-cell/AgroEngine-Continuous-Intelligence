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
# Arama motoru başına bağımsız ölçüm ve otomatik alternatif (V3 §4 arama eksikleri, 11 Aralık 2026).
# SearXNG yanıtındaki `unresponsive_engines` ve sonuçların `engines` alanı motor başına sayılır. Sorgu sonuçsuz kalırsa
# bir kez yedek motorlarla (o sorguda cevap vermeyenler hariç) yeniden aranır. Liste yalnız SearXNG'nin anahtarsız
# genel motorlarıdır; SearXNG'de kapalı olan motor yok sayılır (ölçümde "sonuç yok" görünür, uydurma yapılmaz).
FALLBACK_ENGINES = ("duckduckgo", "brave", "startpage", "qwant", "mojeek", "wikipedia", "bing")
ENGINE_NAME = __import__("re").compile(r"[a-z0-9][a-z0-9 ._-]{0,39}")
# Çok dilli dünya araması (11 Aralık 2026): aynı eksik için Türkiye dışı kanıt adayları. Ürün adı AGROVOC'tan (FAO,
# CC BY 4.0) o dilin tercih edilen adıdır; teknik terim gelişme başlığındaki İngilizce terim ve kısaltmalardır (çeviri
# yapılmaz, uydurulmaz). Terim yoksa İngilizce dışı dilde aranmaz. Her döngüde İngilizce + sırayla bir dil (sunucu yükü).
# Sonuçlar Türkiye karşılığı değildir: .tr alan adları alınmaz, ayrı tabloya (world_candidates) yazılır; kanıt değildir.
WORLD_LANGS = ("es", "pt", "fr", "de", "it")
WORLD_NOTE = ("Dünya kanıt adayları (SearXNG, çok dilli arama; ürün adı AGROVOC). Bağımsız kanıt değildir; "
              "aynı haberi yayan siteler ayrı kaynak sayılmaz; editör inceler.")
AGROVOC_FILE = Path(__file__).resolve().parents[1] / "config" / "agrovoc_concepts.json"


# Gelişmeye özgü teknik terimlerin Türkçesi (sözlük; yapay zekâ kullanılmaz). Eşleşme yoksa terim alınmaz.
TERMS_TR = {
    "robot": "robot", "robotic": "robotik", "drone": "İHA", "drones": "İHA", "uav": "İHA", "harvest": "hasat",
    "harvesting": "hasat", "irrigation": "sulama", "drip": "damla sulama", "hybrid": "hibrit", "hybrids": "hibrit",
    "gene-edited": "gen düzenleme", "genetically": "genetiği değiştirilmiş", "biofortified": "biyofortifikasyon",
    "zinc": "çinko", "cover": "örtü bitkisi", "credit": "kredi", "insurance": "tarım sigortası", "subsidy": "destek",
    "fertilizer": "gübre", "pesticide": "pestisit", "seed": "tohum", "seeds": "tohum", "variety": "çeşit",
    "varieties": "çeşit", "drought": "kuraklık", "biological": "biyolojik mücadele", "precision": "hassas tarım",
    "sensor": "sensör", "sensors": "sensör", "satellite": "uydu", "greenhouse": "sera", "vertical": "dikey tarım",
    "rot": "çürüklük", "disease": "hastalık", "export": "ihracat", "exports": "ihracat", "carbon": "karbon",
    "soil": "toprak", "water": "su", "feed": "yem", "vaccine": "aşı", "milk": "süt",
}
ACRONYM_STOP = {"USDA", "FAO", "EU", "US", "UK", "USA", "AB", "THE", "AND", "FOR", "NEW"}
EN_STOP = {"the", "and", "for", "new", "with", "from", "into", "over", "their", "this", "that", "are", "is", "of", "to", "in",
           "on", "at", "by", "as", "an", "a", "its", "it", "just", "more", "than", "how", "why", "what", "week", "news"}


def _acronyms(words):
    """Kısaltmalar (CIMMYT, UAV). Başlığın çoğu büyük harfse (ör. 'GROWING TOGETHER') kısaltma sayılmaz."""
    import re
    upper = [w for w in words if w.isupper()]
    if words and len(upper) * 2 > len(words):
        return []
    return [w for w in words if re.fullmatch(r"[A-Z]{3,8}", w) and w not in ACRONYM_STOP]


def query_for(gap):
    """Ürün (Türkçe) + gelişmeye özgü terimler + Türkiye. Terim yoksa ürün + konu + Türkiye (seo_phrase)."""
    import re
    from app.comparison.draft import seo_phrase
    from app.comparison.gaps import PRODUCT_TR
    title = gap.get("development_title") or ""
    words = re.findall(r"[A-Za-z][A-Za-z\-]+", title)
    acronyms = _acronyms(words)
    terms = list(dict.fromkeys(acronyms[:2] + [TERMS_TR[w.lower()] for w in words if w.lower() in TERMS_TR]))[:3]
    if not terms:
        return seo_phrase(gap)
    products = [PRODUCT_TR.get(s, s) for s in (gap.get("subjects") or [])[:1]]
    return " ".join([*products, *terms, "Türkiye"])


def langs_for(now=None):
    """Bu döngünün dünya dilleri: İngilizce ve sırayla bir dil (4 saatlik döngü başına dönerek)."""
    from datetime import datetime, timezone
    now = now or datetime.now(timezone.utc)
    return ["en", WORLD_LANGS[(now.timetuple().tm_yday * 6 + now.hour // 4) % len(WORLD_LANGS)]]


def _labels(path=AGROVOC_FILE):
    try:
        concepts = json.loads(Path(path).read_text(encoding="utf-8"))["concepts"]
    except (OSError, ValueError, KeyError):
        return {}
    out = {}
    for key, c in concepts.items():
        for lang, lab in c.get("labels", {}).items():
            names = [n for n in [lab.get("pref"), *lab.get("alt", [])] if n and "(" not in n and not any(ch.isdigit() for ch in n)]
            if names:
                out[(key, lang)] = names[0].lower()
    return out


def world_query(gap, lang, labels=None):
    """AGROVOC ürün adı (o dilde) + başlıktaki İngilizce teknik terimler. Kurulamazsa None (aranmaz)."""
    import re
    labels = _labels() if labels is None else labels
    subjects = gap.get("subjects") or []
    product = labels.get((subjects[0], lang)) if subjects else None
    words = re.findall(r"[A-Za-z][A-Za-z\-]+", gap.get("development_title") or "")
    terms = list(dict.fromkeys(_acronyms(words)[:2] + [w.lower() for w in words if w.lower() in TERMS_TR]))[:3]
    if lang == "en" and product and not terms:
        # Başlık zaten İngilizce: sözlük terimi yoksa başlığın anlamlı kelimeleri (ürün adı ve sayılar hariç) kullanılır.
        terms = [w.lower() for w in words if len(w) > 3 and w.lower() not in EN_STOP and w.lower() not in product.split()][:3]
    if not product or not terms:
        return None
    return " ".join([product, *terms])


def country_tld(domain_name):
    last = domain_name.rsplit(".", 1)[-1]
    return last if len(last) == 2 and last.isalpha() else None


def world_candidates(payload, limit=PER_GAP):
    """Türkiye dışı adaylar: .tr alan adı alınmaz; alan adı başına tek sonuç; yalnızca http(s)."""
    return [{**{k: r[k] for k in ("url", "domain", "title", "snippet", "engines")}, "country_tld": country_tld(r["domain"])}
            for r in candidates(payload, limit=50) if not r["turkish_domain"]][:limit]


def recently_searched(archive, hours=72):
    """Hazinede son `hours` saatte adayı kaydedilmiş eksikler (yeniden aranmaz)."""
    if not archive or not Path(archive).exists():
        return set()
    from contextlib import closing
    from datetime import datetime, timedelta, timezone
    import duckdb
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%Y%m%dT%H%M%SZ")
    from app.consistency import open_archive_db
    with open_archive_db(str(archive), read_only=True) as db:
        if "turkey_candidates" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return set()
        return {r[0] for r in db.execute("SELECT DISTINCT gap_id FROM turkey_candidates WHERE last_seen >= ?", [cutoff]).fetchall()}


def endpoint(base=SEARX):
    u = urllib.parse.urlsplit(base)
    if u.scheme != "http" or u.hostname not in ALLOWED_HOSTS:
        raise ValueError("SearXNG yalnızca sunucu içinden (127.0.0.1) kullanılır")
    return base.rstrip("/") + "/search"


def search(query, fetcher=None, base=SEARX, engines=None, lang="tr"):
    params = {"q": query, "format": "json", "language": lang}
    if engines:
        params["engines"] = ",".join(engines)
    url = endpoint(base) + "?" + urllib.parse.urlencode(params)
    if fetcher:
        return fetcher(url)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Accept": "application/json"}), timeout=30) as r:
        return json.loads(r.read(5_000_000))


def _engine(name):
    name = str(name or "").strip().lower()
    return name if ENGINE_NAME.fullmatch(name) else None


def tally(payload, stats):
    """Bir SearXNG yanıtını motor başına sayar: sonuç getiren, cevap vermeyen (nedeniyle). stats yerinde güncellenir."""
    payload = payload if isinstance(payload, dict) else {}
    seen = set()
    for r in payload.get("results", []) or []:
        for e in r.get("engines", []) or []:
            e = _engine(e)
            if e:
                s = stats.setdefault(e, {"sonuc": 0, "sorgu_yaniti": 0, "cevapsiz": 0, "nedenler": {}})
                s["sonuc"] += 1
                seen.add(e)
    for e in seen:
        stats[e]["sorgu_yaniti"] += 1
    down = []
    for row in payload.get("unresponsive_engines", []) or []:
        name, reason = (row + [None, None])[:2] if isinstance(row, list) else (row, None)
        e = _engine(name)
        if not e:
            continue
        s = stats.setdefault(e, {"sonuc": 0, "sorgu_yaniti": 0, "cevapsiz": 0, "nedenler": {}})
        s["cevapsiz"] += 1
        r = str(reason or "bilinmiyor")[:60]
        s["nedenler"][r] = s["nedenler"].get(r, 0) + 1
        down.append(e)
    return down


def search_measured(query, stats, fetcher=None, base=SEARX, lang="tr"):
    """Ölçümlü arama: sonuçsuz kalırsa bir kez yedek motorlarla (cevap vermeyenler hariç) yeniden aranır.
    Dönüş: (yanıt, kullanılan yol). Bağlantı hatası çağırana gider (SearXNG kapalı: 'unavailable')."""
    payload = search(query, fetcher, base, lang=lang)
    down = tally(payload, stats)
    if (payload or {}).get("results"):
        return payload, "ilk"
    yedek = [e for e in FALLBACK_ENGINES if e not in down]
    if not yedek:
        return payload, "ilk (yedek motor kalmadı)"
    payload2 = search(query, fetcher, base, engines=yedek, lang=lang)
    tally(payload2, stats)
    return payload2, "yedek: " + ",".join(yedek)


def engine_summary(stats, queries):
    """Motor başına bağımsız başarı: sorgu başına yanıt oranı (sonuç getirdiği sorgu / toplam sorgu)."""
    out = {}
    for e, s in sorted(stats.items()):
        out[e] = {**s, "sorgu": queries, "basari_orani": round(s["sorgu_yaniti"] / queries, 3) if queries else None,
                  "nedenler": dict(sorted(s["nedenler"].items(), key=lambda x: -x[1])[:3])}
    return out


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


def run(output, fetcher=None, base=SEARX, archive=None, langs=None):
    p = Path(output)
    langs = langs_for() if langs is None else langs
    labels, world, world_error = _labels(), [], None
    gaps = json.loads((p / "gaps-report.json").read_text())["gaps"]
    items, status, error, stats, queries = [], "ok", None, {}, 0
    recent = recently_searched(archive)  # önceki aramalar hazinede: tekrar aranmaz
    for g in select([g for g in gaps if g["id"] not in recent]):
        query = query_for(g)
        try:
            queries += 1
            payload, path = search_measured(query, stats, fetcher, base)
            rows = candidates(payload)
        except Exception as e:  # SearXNG kapalı ya da yanıt bozuk: sonuçsuzluk "karşılık yok" sayılmaz
            status, error = "unavailable", f"{type(e).__name__}: {str(e)[:200]}"
            break
        items.append({"gap_id": g["id"], "title": g.get("development_title") or g["title"], "query": query,
                      "path": path, "results": rows})
        for lang in langs:
            wq = world_query(g, lang, labels)
            if not wq:
                continue
            try:
                queries += 1
                wp, wpath = search_measured(wq, stats, fetcher, base, lang=lang)
            except Exception as e:  # dünya araması düşerse Türkiye araması etkilenmez; hata kaydedilir
                world_error = f"{type(e).__name__}: {str(e)[:200]}"
                break
            world.append({"gap_id": g["id"], "lang": lang, "query": wq, "path": wpath, "results": world_candidates(wp)})
    report = {"status": status, "error": error, "note": NOTE, "searched": len(items), "reused": len(recent),
              "engines": engine_summary(stats, queries),
              "fallback_used": sum(i["path"].startswith("yedek") for i in items + world),
              "world": world, "world_langs": langs, "world_error": world_error, "world_note": WORLD_NOTE,
              "world_candidates": sum(len(w["results"]) for w in world),
              "with_candidates": sum(bool(i["results"]) for i in items),
              "candidates": sum(len(i["results"]) for i in items), "items": items, "publish_enabled": False}
    (p / "turkey-search.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({k: report[k] for k in ("status", "searched", "with_candidates", "candidates")}, ensure_ascii=False))
    return report


def summary(path):
    """Sunucu durum adımı için kısa özet (yalnızca standart kütüphane)."""
    d = json.loads(Path(path).read_text())
    print(json.dumps({k: d.get(k) for k in ("status", "error", "searched", "with_candidates", "candidates", "fallback_used",
                                             "world_langs", "world_candidates", "world_error")},
                     ensure_ascii=False))
    for e, s in (d.get("engines") or {}).items():
        print(f"  motor {e}: {s['sorgu_yaniti']}/{s['sorgu']} sorguda sonuç, {s['cevapsiz']} kez cevapsız {s['nedenler'] or ''}")
    for item in d.get("items", [])[:5]:
        print("-", item["query"], "→", ", ".join(r["domain"] for r in item.get("results", [])[:3]) or "sonuç yok")


def main(argv=None):
    a = argparse.ArgumentParser(description="SearXNG ile olası Türkiye karşılıkları (sunucu; yayın yok)")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--summary", help="Var olan turkey-search.json özetini yazdır")
    a.add_argument("--archive", help="Ortak hazine (research.duckdb): son 72 saatte aranan eksikler atlanır")
    args = a.parse_args(argv)
    if args.summary:
        summary(args.summary)
        return 0
    return 0 if run(args.output, archive=args.archive)["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
