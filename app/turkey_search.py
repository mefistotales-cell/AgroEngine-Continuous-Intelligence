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
import re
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
# bir kez yedek motorlarla (o sorguda cevap vermeyenler ve devre kesici açık olanlar hariç) yeniden aranır. Liste yalnız
# SearXNG'nin anahtarsız genel motorlarıdır; SearXNG'de kapalı olan motor yok sayılır.
FALLBACK_ENGINES = ("duckduckgo", "brave", "startpage", "qwant", "mojeek", "wikipedia", "bing")
ENGINE_NAME = re.compile(r"[a-z0-9][a-z0-9 ._-]{0,39}")
# Çok dilli dünya araması (11 Aralık 2026): aynı eksik için Türkiye dışı kanıt adayları. Ürün adı AGROVOC'tan (FAO,
# CC BY 4.0) o dilin tercih edilen adıdır; teknik terim gelişme başlığındaki İngilizce terim ve kısaltmalardır (çeviri
# yapılmaz, uydurulmaz). Terim yoksa aranmaz. Her döngüde İngilizce + sırayla bir dil (sunucu yükü).
# Sonuçlar Türkiye karşılığı değildir: .tr alan adları alınmaz, ayrı tabloya (world_candidates) yazılır; kanıt değildir.
WORLD_LANGS = ("es", "pt", "fr", "de", "it")
WORLD_NOTE = ("Dünya kanıt adayları (SearXNG, çok dilli arama; ürün adı AGROVOC). Bağımsız kanıt değildir; "
              "aynı haberi yayan siteler ayrı kaynak sayılmaz; editör inceler.")
AGROVOC_FILE = Path(__file__).resolve().parents[1] / "config" / "agrovoc_concepts.json"
FILTERS_FILE = Path(__file__).resolve().parents[1] / "config" / "turkey_search_filters.json"
_FILTERS_CACHE = {}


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
_TR_CHAR = r"a-zçğıöşü0-9"


def _norm_tr(text):
    return (text or "").replace("İ", "i").replace("I", "ı").lower()


def load_filters(path=FILTERS_FILE):
    """Kara liste, izinli tarım kurumları ve konu ilgililiği yapılandırmasını yükler (config/turkey_search_filters.json)."""
    key = str(Path(path).resolve())
    if key in _FILTERS_CACHE:
        return _FILTERS_CACHE[key]
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    blocked = set()
    for domains in (raw.get("kara_liste") or {}).values():
        blocked.update(d.lower().strip() for d in domains if d)
    path_prefixes = tuple(p.lower().strip().rstrip("/") for p in (raw.get("kara_liste_yol_onekleri") or []) if p)
    allowed_ag = {d.lower().strip() for d in (raw.get("izinli_tarim_alanlari") or []) if d}
    prefix_terms = tuple(sorted({_norm_tr(t.strip()) for t in (raw.get("ilgili_terimler") or []) if t.strip()}))
    exact_terms = tuple(sorted({_norm_tr(t.strip()) for t in (raw.get("tam_kelime_terimler") or []) if t.strip()}))
    prefix_re = re.compile(rf"(?<![{_TR_CHAR}])(?:" + "|".join(re.escape(t) for t in prefix_terms) + ")") if prefix_terms else None
    exact_re = re.compile(rf"(?<![{_TR_CHAR}])(?:" + "|".join(re.escape(t) for t in exact_terms) + rf")(?![{_TR_CHAR}])") if exact_terms else None
    compiled = {
        "blocked_domains": blocked,
        "blocked_path_prefixes": path_prefixes,
        "allowed_ag_domains": allowed_ag,
        "prefix_re": prefix_re,
        "exact_re": exact_re,
    }
    _FILTERS_CACHE[key] = compiled
    return compiled


def _domain_in_set(host, domain_set):
    if not host:
        return False
    return host in domain_set or any(host.endswith("." + d) for d in domain_set)


def is_blocked(url, filters=None):
    """Alan adı (tam veya alt alan adı) ya da yol öneki kara listedeyse True döner."""
    f = load_filters() if filters is None else filters
    u = urllib.parse.urlsplit(url or "")
    host = (u.hostname or "").lower().removeprefix("www.")
    if not host:
        return True
    if _domain_in_set(host, f["blocked_domains"]):
        return True
    host_path = host + (u.path or "").lower()
    for prefix in f["blocked_path_prefixes"]:
        if host_path == prefix or host_path.startswith(prefix + "/"):
            return True
    return False


def is_relevant(url, title="", snippet="", filters=None):
    """Kara listede olmayan adayın tarım/hayvancılık konu ilgililiğini denetler."""
    f = load_filters() if filters is None else filters
    if is_blocked(url, f):
        return False
    d = domain(url)
    if _domain_in_set(d, f["allowed_ag_domains"]):
        return True
    path_text = urllib.parse.unquote(urllib.parse.urlsplit(url or "").path or "")
    text = _norm_tr(f"{title or ''} {snippet or ''} {path_text}")
    if f["prefix_re"] and f["prefix_re"].search(text):
        return True
    if f["exact_re"] and f["exact_re"].search(text):
        return True
    return False


def _acronyms(words):
    """Kısaltmalar (CIMMYT, UAV). Başlığın çoğu büyük harfse (ör. 'GROWING TOGETHER') kısaltma sayılmaz."""
    upper = [w for w in words if w.isupper()]
    if words and len(upper) * 2 > len(words):
        return []
    return [w for w in words if re.fullmatch(r"[A-Z]{3,8}", w) and w not in ACRONYM_STOP]


def query_for(gap):
    """Ürün (Türkçe) + gelişmeye özgü terimler + Türkiye. Terim yoksa ürün + konu + Türkiye (seo_phrase)."""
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
    """AGROVOC ürün adı (o dilde) + sözlükteki tarım terimleri/kısaltmalar. Eşleşme yoksa None (rastgele kelime alınmaz)."""
    labels = _labels() if labels is None else labels
    subjects = gap.get("subjects") or []
    product = labels.get((subjects[0], lang)) if subjects else None
    words = re.findall(r"[A-Za-z][A-Za-z\-]+", gap.get("development_title") or "")
    terms = list(dict.fromkeys(_acronyms(words)[:2] + [w.lower() for w in words if w.lower() in TERMS_TR]))[:3]
    if not product or not terms:
        return None
    return " ".join([product, *terms])


def country_tld(domain_name):
    last = domain_name.rsplit(".", 1)[-1]
    return last if len(last) == 2 and last.isalpha() else None


def world_candidates(payload, limit=PER_GAP, filters=None):
    """Türkiye dışı adaylar: kara liste ve ilgililikten geçer; .tr alınmaz; alan adı başına tek sonuç; yalnız http(s)."""
    return [{**{k: r[k] for k in ("url", "domain", "title", "snippet", "engines")}, "country_tld": country_tld(r["domain"])}
            for r in candidates(payload, limit=50, filters=filters) if not r["turkish_domain"]][:limit]


def recently_searched(archive, hours=72):
    """Hazinede son `hours` saatte adayı kaydedilmiş eksikler (yeniden aranmaz)."""
    if not archive or not Path(archive).exists():
        return set()
    from datetime import datetime, timedelta, timezone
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


def tally(payload, stats, breaker_state=None, now=None):
    """Bir SearXNG yanıtını motor başına sayar ve varsa ortak devre kesiciyi (app/oz_onarim.py) günceller."""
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
    down_reasons = []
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
        down_reasons.append((e, r))
    if breaker_state is not None:
        from app import oz_onarim
        for e in seen:
            oz_onarim.motor_durumu_guncelle(breaker_state, e, basarili=True, simdi=now)
        for e, r in down_reasons:
            oz_onarim.motor_durumu_guncelle(breaker_state, e, basarili=False, neden=r, simdi=now)
    return down


def _tripped_engines(breaker_state, now=None):
    if not breaker_state:
        return set()
    from app import oz_onarim
    return {e for e in breaker_state
            if oz_onarim.motor_devre_karari(breaker_state, e, simdi=now)["eylem"] == "devre_kesik"}


def search_measured(query, stats, fetcher=None, base=SEARX, lang="tr", breaker_state=None, now=None):
    """Ölçümlü arama: ortak devre kesici (app/oz_onarim.py) açık olan motorlar atlanır; sonuçsuz kalırsa yedek denenir."""
    tripped = _tripped_engines(breaker_state, now=now)
    initial_engines = [e for e in FALLBACK_ENGINES if e not in tripped] if tripped else None
    payload = search(query, fetcher, base, engines=initial_engines, lang=lang)
    down = tally(payload, stats, breaker_state=breaker_state, now=now)
    if (payload or {}).get("results"):
        return payload, "ilk"
    tripped = _tripped_engines(breaker_state, now=now)
    yedek = [e for e in FALLBACK_ENGINES if e not in down and e not in tripped]
    if not yedek:
        return payload, "ilk (yedek motor kalmadı)"
    payload2 = search(query, fetcher, base, engines=yedek, lang=lang)
    tally(payload2, stats, breaker_state=breaker_state, now=now)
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


def candidates(payload, limit=PER_GAP, filters=None):
    """Önce kara liste + konu ilgililiği elemesi, SONRA .tr önceliği; alan adı başına tek sonuç; yalnız http(s)."""
    f = load_filters() if filters is None else filters
    seen, rows = set(), []
    for r in payload.get("results", []):
        url = r.get("url") or ""
        if not url.startswith(("https://", "http://")):
            continue
        d = domain(url)
        if not d or d in seen:
            continue
        title = (r.get("title") or "")[:200]
        snippet = (r.get("content") or "")[:300]
        if is_blocked(url, f) or not is_relevant(url, title, snippet, f):
            continue
        seen.add(d)
        rows.append({"url": url, "domain": d, "title": title,
                     "snippet": snippet, "engines": r.get("engines", [])[:5],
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
    items, status, error, stats, queries, breaker_state = [], "ok", None, {}, 0, {}
    recent = recently_searched(archive)  # önceki aramalar hazinede: tekrar aranmaz
    for g in select([g for g in gaps if g["id"] not in recent]):
        query = query_for(g)
        try:
            queries += 1
            payload, path = search_measured(query, stats, fetcher, base, breaker_state=breaker_state)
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
                wp, wpath = search_measured(wq, stats, fetcher, base, lang=lang, breaker_state=breaker_state)
            except Exception as e:  # dünya araması düşerse Türkiye araması etkilenmez; hata kaydedilir
                world_error = f"{type(e).__name__}: {str(e)[:200]}"
                break
            world.append({"gap_id": g["id"], "lang": lang, "query": wq, "path": wpath, "results": world_candidates(wp)})
    from app import oz_onarim
    devre_kesici = {e: oz_onarim.motor_devre_karari(breaker_state, e) for e in sorted(breaker_state)
                    if oz_onarim.motor_devre_karari(breaker_state, e)["eylem"] == "devre_kesik"}
    report = {"status": status, "error": error, "note": NOTE, "searched": len(items), "reused": len(recent),
              "engines": engine_summary(stats, queries),
              "devre_kesici": devre_kesici,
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
