"""V9 PR C — Türkiye eksik tespiti. Kanıt toplar, hüküm vermez; yayın yoktur.

Üç eksik türü:
  practice_absent   Dünyada görülen uygulama/gelişme için Türkiye karşılığı bulunamadı.
                    Bulunamamak yokluğun kanıtı değildir; güven en çok "orta" olur.
  indicator_behind  Aynı birim, dönem, yöntem ve üründe karşılaştırılabilir göstergede
                    Türkiye geride. Sayı yalnızca kaynaklı gözlemden gelir.
  data_missing      Bir gösterge için dünya gözlemi var, Türkiye gözlemi yok.
"""
import hashlib
import json
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

TYPES = ("practice_absent", "indicator_behind", "data_missing")
# Uygulama/gelişme anlatan konular; fiyat ve piyasa haberleri "eksik" üretmez.
PRACTICE_TOPICS = {"technology", "machinery", "policy", "inputs", "feed", "finance", "science", "production"}
# Çukurova öncelikli ürünler (comparison.match anahtarları).
CUKUROVA = {"citrus", "cotton", "maize", "wheat", "peanut", "watermelon", "tomato", "pepper",
            "potato", "banana", "avocado", "olive", "grape", "soy", "sunflower"}
BEHIND_THRESHOLD = Decimal("10")  # yüzde; daha küçük farklar eksik sayılmaz


def domain(url):
    host = (urlsplit(url).hostname or "").lower()
    return host.removeprefix("www.")


def gap_id(kind, key):
    return hashlib.sha256(f"{kind}|{key}".encode()).hexdigest()[:16]


def record(kind, key, title, evidence, confidence, subjects=(), topic=None, metric=None, extra=None):
    if kind not in TYPES:
        raise ValueError("Unknown gap type")
    urls = sorted({u for u in evidence if isinstance(u, str) and u.startswith("https://")})
    if not urls:
        raise ValueError("Evidence required")
    subjects = sorted(set(subjects))
    domains = sorted({domain(u) for u in urls})
    result = {
        "id": gap_id(kind, key),
        "type": kind,
        "title": title,
        "topic": topic,
        "metric": metric,
        "subjects": subjects,
        "evidence": urls,
        "evidence_domains": len(domains),
        "confidence": confidence,
        # Üretici grubu kaynaktan açıkça okunmadıkça tahmin edilmez.
        "producer_groups": "belirlenmedi",
        "cukurova_priority": bool(set(subjects) & CUKUROVA),
        "weak_evidence": len(domains) < 2,
        "status": "open",
        "requires_editor": True,
        "publishable": False,
    }
    if extra:
        result.update(extra)
    return result


def practice_gaps(comparisons, candidates):
    """Türkiye karşılığı bulunamayan dünya gelişmeleri; aynı konu+ürün tek eksikte toplanır."""
    by_url = {c["url"]: c for c in candidates}
    groups = {}
    for row in comparisons:
        if row.get("matches") or row.get("topic") not in PRACTICE_TOPICS or not row.get("products"):
            continue
        world = by_url.get(row.get("world_url"))
        if not world:
            continue
        key = (row["topic"], tuple(sorted(row["products"])))
        groups.setdefault(key, []).append(world)
    out = []
    for (topic, products), items in sorted(groups.items()):
        urls = [i["url"] for i in items]
        domains = {domain(u) for u in urls}
        # Yokluk hiçbir zaman "yüksek" güven almaz.
        confidence = "orta" if len(domains) >= 2 else "düşük"
        title = f"Dünyada {topic} konusunda {', '.join(products)} gelişmesi; Türkiye karşılığı bulunamadı"
        out.append(record("practice_absent", f"{topic}|{','.join(products)}", title, urls, confidence,
                          products, topic=topic,
                          extra={"world_titles": [i.get("title") for i in items][:5],
                                 "absence_signal_only": True}))
    return out


def indicator_gaps(comparisons, catalog):
    """indicators.compare sonuçlarından; yalnızca karşılaştırılabilir ve yönü tanımlı göstergeler."""
    out = []
    for c in comparisons:
        if c.get("status") != "comparable_unverified":
            continue
        world, turkey = c["world"], c["turkey"]
        spec = catalog.get(world["metric"])
        if not spec or spec["direction"] not in ("higher", "lower") or c.get("percent_difference") is None:
            continue
        diff = Decimal(c["percent_difference"])
        behind = diff <= -BEHIND_THRESHOLD if spec["direction"] == "higher" else diff >= BEHIND_THRESHOLD
        if not behind:
            continue
        evidence = [world["source"], turkey["source"]]
        independent = domain(world["source"]) != domain(turkey["source"])
        confidence = "yüksek" if independent else "orta"
        key = "|".join([world["metric"], world["subject"], world["period"], world["region"]])
        title = (f"{spec['label']} ({world['subject']}, {world['period']}): Türkiye {turkey['value']} {world['unit']}, "
                 f"{world['region']} {world['value']} {world['unit']}")
        out.append(record("indicator_behind", key, title, evidence, confidence, [world["subject"]],
                          metric=world["metric"],
                          extra={"percent_difference": str(diff), "comparison_world_region": world["region"],
                                 "period": world["period"]}))
    return out


def data_gaps(observations, catalog):
    """Dünya gözlemi olan ama Türkiye gözlemi olmayan gösterge+ürün+dönem."""
    turkey = {(o["metric"], o["subject"], o["period"]) for o in observations if o["region"] == "Türkiye"}
    world = {}
    for o in observations:
        if o["region"] == "Türkiye" or o["metric"] not in catalog:
            continue
        world.setdefault((o["metric"], o["subject"], o["period"]), []).append(o)
    out = []
    for key, rows in sorted(world.items()):
        if key in turkey:
            continue
        metric, subject, period = key
        spec = catalog[metric]
        title = f"{spec['label']} ({subject}, {period}): dünya verisi var, Türkiye verisi bulunamadı"
        out.append(record("data_missing", "|".join(key), title, [r["source"] for r in rows], "orta", [subject],
                          metric=metric,
                          extra={"period": period,
                                 "turkey_sources_to_check": [s["url"] for s in spec["turkey_sources"]]}))
    return out


def merge(existing, found, day):
    """Eksik kaydı: tekil kimlik; yeni kanıt eklenir, kapanmış eksik yeniden açılmaz."""
    registry = {g["id"]: dict(g) for g in existing}
    for g in found:
        old = registry.get(g["id"])
        if not old:
            registry[g["id"]] = {**g, "first_seen": day, "last_seen": day}
            continue
        if old.get("status") == "closed":
            continue
        evidence = sorted(set(old["evidence"]) | set(g["evidence"]))
        domains = len({domain(u) for u in evidence})
        old.update(evidence=evidence, evidence_domains=domains, weak_evidence=domains < 2, last_seen=day)
        rank = {"düşük": 0, "orta": 1, "yüksek": 2}
        if rank[g["confidence"]] > rank[old["confidence"]]:
            old["confidence"] = g["confidence"]
    return sorted(registry.values(), key=lambda g: (not g["cukurova_priority"], -g["evidence_domains"], g["id"]))


def run(output, observations=None, existing=None, day=None):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    p = Path(output)
    day = day or datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
    catalog = {r["id"]: r for r in json.loads((Path(__file__).resolve().parents[2] / "config/indicators.json").read_text())["indicators"]}
    intake = json.loads((p / "source-intake.json").read_text())
    report_path = p / "comparison-report.json"
    comparisons = json.loads(report_path.read_text())["matches"] if report_path.exists() else []
    observations = observations or []
    found = practice_gaps(comparisons, intake["candidates"]) + data_gaps(observations, catalog)
    if observations:
        from app.comparison.indicators import compare
        pairs = []
        for t in (o for o in observations if o["region"] == "Türkiye"):
            for w in (o for o in observations if o["region"] != "Türkiye"):
                if (w["metric"], w["subject"], w["period"]) == (t["metric"], t["subject"], t["period"]):
                    pairs.append(compare(w, t))
        found += indicator_gaps(pairs, catalog)
    gaps = merge(existing or [], found, day)
    report = {"date": day, "gaps": gaps,
              "counts": {k: sum(g["type"] == k for g in gaps) for k in TYPES},
              "comparison_available": report_path.exists(), "publish_enabled": False}
    (p / "gaps-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({"gaps": len(gaps), **report["counts"], "publish_enabled": False}))
    return report


if __name__ == "__main__":
    import sys
    run(sys.argv[1] if len(sys.argv) > 1 else "pilot-output")
