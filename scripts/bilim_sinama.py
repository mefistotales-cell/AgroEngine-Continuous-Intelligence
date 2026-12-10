"""Bilimsel kanıt motorunun geniş gerçek makale grubuyla sınanması (yayın yok; hazineye yazmaz).

Derlem: Europe PMC açık erişim alt kümesi (CC lisanslı, PMC tam metni olan), 2016 sonrası; konu başına en çok N makale,
konular `app.agtech_discovery.QUERIES` geniş terimleri (daraltılmaz). Her makale için Europe PMC JATS XML'i alınır (robots.txt
Crawl-Delay 10 sn'ye uyulur; ham XML yalnız yerel önbelleğe, depoya girmez) ve `science_fulltext.analyse` ile ayrıştırılır.

Çıktı: makale başına ölçüler (bölümler, tasarım/örneklem/kontrol/koşul/istatistik bulundu mu, sonuç ve tabloyla eşleşen sonuç
sayısı, düzey ve gerekçe) + toplu oranlar + tanınmayan üst düzey bölüm başlıkları (ayrıştırıcı ayarı için) + elle denetim için
örnek alıntılar. Ölçüler motorun ne bulduğunu sayar; bulunanın doğru olduğunu göstermez: doğruluk elle denetimle ayrıca yazılır.

  python scripts/bilim_sinama.py <çıktı> --per-topic 5 --cache <önbellek>
"""
import argparse
import json
import sys
import time
import urllib.parse
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import robots_gate  # noqa: E402
from app.agtech_discovery import QUERIES  # noqa: E402
from app.comparison import science_fulltext as f  # noqa: E402


def search(term, cfg, get, per_topic, from_year=2016):
    q = (f'(TITLE_ABS:"{term}") AND OPEN_ACCESS:y AND IN_PMC:y AND PUB_YEAR:[{from_year} TO 2026] '
         'AND (LICENSE:"cc by" OR LICENSE:"cc0" OR LICENSE:"cc by-sa" OR LICENSE:"cc by-nc" OR LICENSE:"cc by-nc-sa" '
         'OR LICENSE:"cc by-nd" OR LICENSE:"cc by-nc-nd")')
    url = cfg["europe_pmc"]["base"] + "/search?" + urllib.parse.urlencode(
        {"query": q, "resultType": "core", "format": "json", "pageSize": str(per_topic * 3)})
    recs = [r for r in json.loads(get(url)).get("resultList", {}).get("result", []) if f.epmc_open(r)]
    return recs[:per_topic]


def headings(xml):
    """Üst düzey bölüm başlıkları (body/sec/title)."""
    from defusedxml import ElementTree as ET
    body = ET.fromstring(xml).find("body")
    return [" ".join((s.findtext("title") or "").split()) for s in (body if body is not None else []) if s.tag == "sec"]


def measure(xml, cfg):
    blocks, tables = f.blocks_from_jats(xml)
    ev = f.analyse(blocks, tables, cfg)
    m = ev["methods"]
    unknown = [h for h in headings(xml) if h and f.heading_section(h, cfg) is None
               and f.heading_section(f._sec_heading("", h), cfg) is None]
    return {"sections": ev["sections_found"], "methods_section": m["section_found"],
            **{k: len(m[k]) for k in ("design", "sample", "control", "conditions", "statistics")},
            "results": len(ev["results"]), "table_results": sum(1 for r in ev["results"] if r["table_match"]),
            "tables": ev["tables"], "limitations": len(ev["limitations"]), "level": ev["level"] or "yükseltilmedi",
            "reason": ev["level_reason"], "b4_candidate": ev["b4_candidate"], "unknown_headings": unknown,
            "sample_quotes": {k: (m[k][0]["text"] if m[k] else None) for k in ("design", "sample", "control", "statistics")},
            "table_quote": next(({"text": r["text"], "match": r["table_match"][:1]} for r in ev["results"] if r["table_match"]), None)}


def run(out, per_topic, cache, cfg_path=f.CONFIG, get=None, robots=None, topics=None):
    cfg = f.config(cfg_path)
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    get = f.Polite(get or (lambda u: f._http_get(u, timeout=150, max_bytes=cfg["max_pdf_bytes"])), cfg["europe_pmc"]["delay_seconds"])
    robots = robots or (lambda u: f._http_get(u, timeout=30, max_bytes=500_000))
    if not robots_gate.allowed(cfg["europe_pmc"]["base"] + "/search", f.AGENT, robots):
        raise PermissionError("Europe PMC robots.txt izin vermiyor")
    rows, errors, seen = [], [], set()
    t0 = time.time()
    for term in topics or QUERIES:
        try:
            recs = search(term, cfg, get, per_topic)
        except Exception as e:
            errors.append(f"{term}: arama {type(e).__name__}")
            continue
        for r in recs:
            pmcid = r["pmcid"]
            if pmcid in seen:
                continue
            seen.add(pmcid)
            path = cache / f"{pmcid}.xml"
            try:
                if path.exists():
                    xml = path.read_bytes()
                else:
                    _, xml = f.jats_fetch(pmcid, cfg, get)
                    path.write_bytes(xml)
                row = measure(xml, cfg)
            except Exception as e:
                errors.append(f"{pmcid}: {type(e).__name__}: {str(e)[:80]}")
                continue
            rows.append({"topic": term, "pmcid": pmcid, "doi": r.get("doi"), "title": (r.get("title") or "")[:200],
                         "journal": (r.get("journalInfo") or {}).get("journal", {}).get("title"),
                         "year": r.get("pubYear"), "license": r.get("license"), **row})
    n = len(rows) or 1
    pct = lambda k: round(100 * sum(1 for r in rows if r[k]) / n, 1)
    summary = {"papers": len(rows), "topics": len(topics or QUERIES), "per_topic": per_topic, "seconds": round(time.time() - t0),
               "levels": dict(Counter(r["level"] for r in rows)), "b4_candidates": sum(r["b4_candidate"] for r in rows),
               "found_pct": {k: pct(k) for k in ("methods_section", "design", "sample", "control", "conditions", "statistics",
                                                  "results", "table_results", "limitations")},
               "papers_with_tables_pct": pct("tables"),
               "unknown_headings": Counter(h.lower() for r in rows for h in r["unknown_headings"]).most_common(40),
               "reasons": dict(Counter(r["reason"] for r in rows)), "errors": errors,
               "note": "Oranlar motorun bulduğunu sayar; bulunanın doğruluğu elle denetimle ayrıca değerlendirilir."}
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    (o / "bilim-sinama.json").write_text(json.dumps({"summary": summary, "papers": rows}, ensure_ascii=False, indent=1))
    print("BILIM_SINAMA " + json.dumps({k: v for k, v in summary.items() if k != "unknown_headings"}, ensure_ascii=False))
    return summary, rows


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("output")
    a.add_argument("--per-topic", type=int, default=5)
    a.add_argument("--cache", required=True, help="JATS önbelleği (depo dışında)")
    args = a.parse_args()
    run(args.output, args.per_topic, args.cache)
