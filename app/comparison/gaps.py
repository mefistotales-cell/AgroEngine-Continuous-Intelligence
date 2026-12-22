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
# Uygulama eksiği taranan konular: teknoloji, makine, politika, girdi/yem, finans, bilim, üretim,
# ayrıca bitkisel üretim ve hayvancılık gelişmeleri (piyasa ve dış ticaret haberleri hariç).
PRACTICE_TOPICS = {"technology", "machinery", "policy", "inputs", "feed", "finance", "science", "production",
                   "crops", "livestock"}
# Çukurova'da yetişen ürünler (comparison.match anahtarları). Yalnız etikettir; sıralamada öncelik vermez (editör yönü, 22 Aralık 2026).
CUKUROVA = {"citrus", "cotton", "maize", "wheat", "peanut", "watermelon", "tomato", "pepper",
            "potato", "banana", "avocado", "olive", "grape", "soy", "sunflower"}
BEHIND_THRESHOLD = Decimal("10")  # yüzde; daha küçük farklar eksik sayılmaz
PRODUCT_TR = {"wheat": "buğday", "maize": "mısır", "cotton": "kütlü pamuk", "soy": "soya", "cattle": "sığır", "dairy": "süt",
              "sheep": "koyun", "poultry": "tavuk", "citrus": "portakal", "rice": "çeltik", "barley": "arpa",
              "sunflower": "ayçiçeği", "tomato": "domates", "pepper": "biber", "watermelon": "karpuz", "potato": "patates",
              "peanut": "yer fıstığı", "olive": "zeytin", "grape": "üzüm", "banana": "muz", "avocado": "avokado",
              "goat": "keçi", "honey": "bal", "chickpea": "nohut", "lentil": "mercimek", "dry_bean": "kuru fasulye",
              "onion": "kuru soğan", "tea": "yaş çay", "hazelnut": "fındık", "apricot": "kayısı", "sugar_beet": "şeker pancarı",
              "oats": "yulaf"}


def num(value):
    """Kaynak değerini anlamını değiştirmeden okunur yazar (2991.600000 → 2991.6)."""
    d = Decimal(str(value))
    text = format(d.normalize(), "f")
    return text


def tr(subject):
    return PRODUCT_TR.get(subject, subject)


# İkinci düzey alan adları: "tarim.gov.tr" ile "bakanlik.gov.tr" ayrı yayıncıdır, "gov.tr" tek yayıncı sayılmaz.
SECOND_LEVEL = {"com.tr", "gov.tr", "org.tr", "edu.tr", "net.tr", "gen.tr", "bel.tr", "av.tr", "k12.tr", "web.tr",
                "co.uk", "org.uk", "gov.uk", "ac.uk", "com.br", "gov.br", "org.br", "com.ar", "gob.ar", "gob.es",
                "com.au", "gov.au", "org.au", "co.nz", "govt.nz", "co.jp", "go.jp", "ac.jp", "com.cn", "gov.cn",
                "co.za", "gov.za", "com.mx", "gob.mx"}


def valid_source(url):
    """Kaynak adresi: https, gerçek alan adı, kimlik bilgisi yok, standart port, IP veya yerel ad değil."""
    if not isinstance(url, str) or url != url.strip() or any(c.isspace() for c in url):
        return False
    try:
        u = urlsplit(url)
        port = u.port
    except ValueError:
        return False
    host = (u.hostname or "").lower()
    if u.scheme != "https" or not host or u.username or u.password or port not in (None, 443):
        return False
    labels = host.split(".")
    if len(labels) < 2 or not all(labels) or host == "localhost" or host.endswith(".localhost"):
        return False
    if all(part.isdigit() for part in labels) or ":" in host:  # IPv4 / IPv6
        return False
    if not labels[-1].isalpha() or len(labels[-1]) < 2:
        return False
    return True


def publisher(url):
    """Yayıncı kimliği: kayıtlı alan adı (alt alan adları aynı yayıncı sayılır)."""
    labels = (urlsplit(url).hostname or "").lower().split(".")
    if len(labels) >= 3 and ".".join(labels[-2:]) in SECOND_LEVEL:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


# Geriye uyumluluk: eski çağrılar yayıncı kimliğini kullanır.
domain = publisher


def gap_id(kind, key):
    return hashlib.sha256(f"{kind}|{key}".encode()).hexdigest()[:16]


def record(kind, key, title, evidence, confidence, subjects=(), topic=None, metric=None, extra=None):
    if kind not in TYPES:
        raise ValueError("Unknown gap type")
    urls = sorted({u for u in evidence if valid_source(u)})
    if not urls:
        raise ValueError("Evidence required")
    subjects = sorted(set(subjects))
    publishers = sorted({publisher(u) for u in urls})
    # Farklı yayıncı bağımsızlığı kanıtlamaz (aynı ajans haberi, aynı veri kaynağı, ortak sahiplik).
    # Editör doğrulamadan "yüksek" güven verilmez.
    capped = "orta" if confidence == "yüksek" else confidence
    from app.comparison.match import AGROVOC_IDS
    result = {
        "id": gap_id(kind, key),
        "agrovoc": sorted(AGROVOC_IDS[s] for s in set(subjects) if s in AGROVOC_IDS),
        "type": kind,
        "title": title,
        "topic": topic,
        "metric": metric,
        "subjects": subjects,
        "evidence": urls,
        "evidence_publishers": publishers,
        "evidence_domains": len(publishers),
        "confidence": capped,
        "confidence_if_independence_confirmed": confidence,
        "independence": "editör doğrulamalı",
        # Üretici grubu kaynaktan açıkça okunmadıkça tahmin edilmez.
        "producer_groups": "belirlenmedi",
        "cukurova_priority": bool(set(subjects) & CUKUROVA),
        "weak_evidence": len(publishers) < 2,
        "status": "open",
        "requires_editor": True,
        "publishable": False,
    }
    if extra:
        result.update(extra)
    return result


SAME_STORY = 0.6


def practice_gaps(comparisons, candidates, links=()):
    """Türkiye karşılığı bulunamayan somut dünya gelişmeleri.

    Her gelişme ayrı eksiktir; aynı haber birleşir: başlık benzerliği (aynı dil) ya da çok dilli olay
    tekilleştirmenin onayladığı çiftler (links, app/comparison/events.py). Konu ve ürün yalnızca etikettir;
    ilgisiz haberler aynı konu+ürün diye birleştirilmez.
    """
    from app.site_memory import similarity
    by_url = {c["url"]: c for c in candidates}
    items = []
    for row in comparisons:
        if row.get("matches") or row.get("topic") not in PRACTICE_TOPICS or not row.get("products"):
            continue
        world = by_url.get(row.get("world_url"))
        if world and world.get("title"):
            items.append((world, row))
    items.sort(key=lambda x: (x[0].get("published") or "", x[0]["url"]))
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        a, b = find(i), find(j)
        if a != b:
            parent[max(a, b)] = min(a, b)  # en erken haber küme başı kalır

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if similarity(items[i][0]["title"], items[j][0]["title"]) >= SAME_STORY:
                union(i, j)
    index = {w["url"]: i for i, (w, _) in enumerate(items)}
    for a, b in links:
        if a in index and b in index:
            union(index[a], index[b])
    groups = {}
    for i in range(len(items)):
        groups.setdefault(find(i), []).append(items[i])
    clusters = [groups[k] for k in sorted(groups)]
    out = []
    for cluster in clusters:
        lead, row = cluster[0]
        urls = [w["url"] for w, _ in cluster]
        products = sorted({p for _, r in cluster for p in r["products"]})
        domains = {domain(u) for u in urls}
        # Yokluk hiçbir zaman "yüksek" güven almaz; tek yayıncılı gelişme zayıf kanıttır.
        confidence = "orta" if len(domains) >= 2 else "düşük"
        title = f"{lead['title'].strip()} — Türkiye karşılığı bulunamadı"
        out.append(record("practice_absent", "dev|" + lead["url"], title, urls, confidence, products, topic=row["topic"],
                          extra={"development_url": lead["url"], "development_title": lead["title"].strip(),
                                 "development_region": lead.get("region"), "development_published": lead.get("published"),
                                 "world_titles": [w.get("title") for w, _ in cluster][:5], "absence_signal_only": True}))
    return out


def retire_legacy(registry, day):
    """Konu+ürün toplamalı eski uygulama eksikleri somut gelişme eksikleriyle değiştirildi."""
    for g in registry:
        if g.get("type") == "practice_absent" and not g.get("development_url") and g.get("status") == "open":
            g.update(status="superseded", superseded_on=day,
                     superseded_reason="Konu+ürün toplaması; somut gelişme eksikleriyle değiştirildi")
    return registry


CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


def _config(name):
    return json.loads((CONFIG_DIR / name).read_text(encoding="utf-8"))


def primary_source(url, region):
    """Verinin asıl kaynağı: derleyici (FAO) ise bölgenin resmi istatistik kurumu; bilinen yayıncıysa onun kaynağı."""
    prov = _config("source_provenance.json")
    pub = publisher(url)
    if pub in prov["compilers"]:
        return prov["national_statistics"].get(region, f"{region} ulusal istatistik kurumu")
    if pub in prov["publishers"]:
        return prov["publishers"][pub]["primary"]
    return pub


def harvest_year(period, subject):
    """Pazarlama yılı (2023/24) → hasat yılı (2023), ürün kuralına göre. Takvim yılı aynen döner."""
    period = str(period)
    if "/" not in period:
        return period
    start, end = period.split("/", 1)
    rule = _config("consistency_rules.json")["marketing_year_to_harvest_year"].get(subject)
    if rule == "start":
        return start
    if rule == "end":
        return start[:2] + end if len(end) == 2 else end
    return None


def convert(value, from_unit, to_unit):
    """Kesin birim çevrimi; tanımlı değilse None (tahmin yapılmaz)."""
    norm = lambda u: u.replace(" ", "").lower()
    if norm(from_unit) == norm(to_unit):
        return Decimal(str(value))
    factor = _config("consistency_rules.json")["unit_factors"].get(f"{norm(from_unit)}->{norm(to_unit)}")
    return None if factor is None else Decimal(str(value)) * Decimal(str(factor))


def corroboration(gap_world, gap_turkey, national):
    """Türkiye değerinin başka yayıncıdaki (TEPGE, TÜİK) karşılığı ve otomatik tutarlılık denetimi.

    Dönem: pazarlama yılı ürün kuralıyla hasat yılına eşlenir. Birim: yalnızca kesin çevrimler.
    Fark tolerans içindeyse "tutarlı", dışındaysa "tutarsız", çevrim/eşleme yoksa "denetlenemedi".
    """
    base = publisher(gap_turkey["source"])
    tolerance = Decimal(str(_config("consistency_rules.json")["tolerance_percent"]))
    out = []
    for o in national:
        if o.get("region") != "Türkiye" or o["metric"] != gap_turkey["metric"] or o["subject"] != gap_turkey["subject"]:
            continue
        if not valid_source(o["source"]) or publisher(o["source"]) == base:
            continue
        year = harvest_year(o["period"], o["subject"])
        if year != str(gap_turkey["period"]):
            continue
        converted = convert(o["value"], o["unit"], gap_turkey["unit"])
        if converted is None:
            status, diff = "denetlenemedi", None
        else:
            reference = Decimal(str(gap_turkey["value"]))
            diff = (abs(converted - reference) / reference * 100) if reference else None
            status = "tutarlı" if diff is not None and diff <= tolerance else "tutarsız"
        out.append({"value": num(o["value"]), "unit": o["unit"], "period": o["period"], "source": o["source"],
                    "source_record": o.get("source_record"), "harvest_year": year,
                    "converted_value": num(converted.quantize(Decimal("0.1"))) if converted is not None else None,
                    "converted_unit": gap_turkey["unit"],
                    "difference_percent": num(diff.quantize(Decimal("0.01"))) if diff is not None else None,
                    "consistency": status, "primary_source": primary_source(o["source"], "Türkiye")})
    return out


# Hedef seçiminde öncelik: Çukurova ile iklimce kıyaslanabilir Akdeniz ülkeleri.
MEDITERRANEAN = ("İspanya", "İtalya", "Yunanistan")


def indicator_gaps(comparisons, catalog, national=()):
    """indicators.compare sonuçlarından; aynı gösterge ve ürün için TEK eksik (ülke ve dönemler içinde listelenir).

    Başlık ve pilot hedefi en güncel dönemdeki "referans ülke"ye göre kurulur: önce Akdeniz ülkeleri,
    aralarında Türkiye'ye en yakın (ulaşılabilir) olan. Diğer karşılaştırmalar `comparisons` alanında durur.
    """
    groups = {}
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
        groups.setdefault((world["metric"], world["subject"]), []).append((c, diff, spec))
    out = []
    for (metric, subject), items in sorted(groups.items()):
        spec = items[0][2]
        latest = max(c["world"]["period"] for c, _, _ in items)
        current = [(c, d) for c, d, _ in items if c["world"]["period"] == latest]
        # Referans: Akdeniz ülkesi varsa onlar arasından, yoksa tümünden; farkı en küçük olan (ulaşılabilir hedef).
        pool = [x for x in current if x[0]["world"]["region"] in MEDITERRANEAN] or current
        ref, ref_diff = min(pool, key=lambda x: abs(x[1]))
        world, turkey = ref["world"], ref["turkey"]
        support = []
        for c, _, _ in items:
            for s in corroboration(c["world"], c["turkey"], national):
                if s not in support:
                    support.append(s)
        evidence = sorted({u for c, _, _ in items for u in (c["world"]["source"], c["turkey"]["source"])}
                          | {s["source"] for s in support})
        checks = {s["consistency"] for s in support}
        turkey_check = "tutarlı" if "tutarlı" in checks else ("tutarsız" if "tutarsız" in checks else
                                                               ("denetlenemedi" if checks else "ikinci kaynak yok"))
        turkey_primaries = sorted({primary_source(turkey["source"], "Türkiye")} | {s["primary_source"] for s in support})
        independence = (f"bağımsız değil: Türkiye değerinin tüm kaynakları {turkey_primaries[0]} kökenli; "
                        "ikinci kaynak yalnızca aktarımı doğrular") if len(turkey_primaries) == 1 else "farklı birincil kaynaklar"
        # Aynı birincil kaynak bağımsız doğrulama sayılmaz: güven "orta"yı geçmez.
        confidence = "orta"
        others = sorted({c["world"]["region"] for c, _ in current if c["world"]["region"] != world["region"]})
        title = (f"{spec['label']} ({tr(subject)}, {latest}): Türkiye {num(turkey['value'])} {world['unit']}; "
                 f"{world['region']} {num(world['value'])} {world['unit']}"
                 + (f"; Türkiye ayrıca {', '.join(others)} ülkelerinin gerisinde" if others else ""))
        listing = sorted(({"region": c["world"]["region"], "period": c["world"]["period"],
                           "world_value": num(c["world"]["value"]), "turkey_value": num(c["turkey"]["value"]),
                           "unit": c["world"]["unit"], "percent_difference": str(d),
                           "sources": [c["world"]["source"], c["turkey"]["source"]]} for c, d, _ in items),
                         key=lambda r: (r["period"], r["region"]), reverse=True)
        out.append(record("indicator_behind", f"{metric}|{subject}", title, evidence, confidence, [subject],
                          metric=metric,
                          extra={"percent_difference": str(ref_diff), "comparison_world_region": world["region"],
                                 "reference_rule": "Akdeniz ülkeleri öncelikli; en güncel dönemde Türkiye'ye en yakın olan",
                                 "period": latest, "turkey_value": num(turkey["value"]),
                                 "world_value": num(world["value"]), "unit": world["unit"],
                                 "direction": spec["direction"], "turkey_corroboration": support,
                                 "turkey_value_check": turkey_check, "turkey_primary_sources": turkey_primaries,
                                 "primary_sources": sorted({primary_source(c["world"]["source"], c["world"]["region"]) for c, _, _ in items}
                                                           | set(turkey_primaries)),
                                 "comparisons": listing}))
        gap = out[-1]
        gap["independence"] = independence
        gap["confidence_if_independence_confirmed"] = "orta"
        # Öneri için Türkiye değeri ikinci kaynakla tutarlı olmalı; tutarsız ya da denetlenemeyen değer zayıf kanıttır.
        gap["weak_evidence"] = turkey_check != "tutarlı"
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
        title = f"{spec['label']} ({tr(subject)}, {period}): dünya verisi var, Türkiye verisi bulunamadı"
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
        evidence = sorted(u for u in set(old["evidence"]) | set(g["evidence"]) if valid_source(u))
        publishers = sorted({publisher(u) for u in evidence})
        old.update(evidence=evidence, evidence_publishers=publishers, evidence_domains=len(publishers),
                   weak_evidence=len(publishers) < 2, last_seen=day)
        rank = {"düşük": 0, "orta": 1, "yüksek": 2}
        if rank[g["confidence"]] > rank[old["confidence"]]:
            old["confidence"] = g["confidence"]
    return sorted(registry.values(), key=lambda g: (-g["evidence_domains"], g["id"]))


def run(output, observations=None, existing=None, day=None, known=None):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    p = Path(output)
    day = day or datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
    catalog = {r["id"]: r for r in json.loads((Path(__file__).resolve().parents[2] / "config/indicators.json").read_text())["indicators"]}
    intake = json.loads((p / "source-intake.json").read_text())
    report_path = p / "comparison-report.json"
    if not report_path.exists():
        raise FileNotFoundError(f"Girdi dosyası yok: {report_path} (önce app.comparison.match çalıştırılmalı)")
    comparisons = json.loads(report_path.read_text())["matches"]
    observations = observations or []
    events = json.loads((p / "events.json").read_text()) if (p / "events.json").exists() else {}
    found = practice_gaps(comparisons, intake["candidates"], [tuple(x) for x in events.get("confirmed", [])]) + data_gaps(observations, catalog) + known_gaps(known or [], catalog)
    if observations:
        from app.comparison.indicators import compare
        pairs = []
        for t in (o for o in observations if o["region"] == "Türkiye"):
            for w in (o for o in observations if o["region"] != "Türkiye"):
                if (w["metric"], w["subject"], w["period"]) == (t["metric"], t["subject"], t["period"]):
                    pairs.append(compare(w, t))
        found += indicator_gaps(pairs, catalog, national=observations)
    gaps = retire_legacy(merge(existing or [], found, day), day)
    report = {"date": day, "gaps": gaps,
              "counts": {k: sum(g["type"] == k and g.get("status") == "open" for g in gaps) for k in TYPES}
              | {"superseded": sum(g.get("status") == "superseded" for g in gaps)},
              "publish_enabled": False}
    (p / "gaps-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({"gaps": sum(g.get("status") == "open" for g in gaps), **report["counts"], "publish_enabled": False}))
    # Editör kanıt hazırlığı: iki ya da daha çok yayıncılı açık gelişme eksiklerinin beslemedeki başlık ve özeti
    # (aynen) günlüğe yazılır; editör dosyaları hazırlar ve onaylar. Yorum ya da sayı eklenmez.
    by_url = {c["url"]: c for c in intake["candidates"]}
    for g in gaps:
        if g["type"] == "practice_absent" and g.get("status") == "open" and g.get("development_url") and g["evidence_domains"] >= 2:
            sources = [{"url": u, "excerpt": " ".join(x for x in (by_url[u].get("title", "").strip(),
                                                                  (by_url[u].get("summary") or "").strip()[:600]) if x)}
                       for u in g["evidence"] if u in by_url]
            print("EVIDENCE " + json.dumps({"gap_id": g["id"], "title": g["development_title"], "sources": sources}, ensure_ascii=False))
    # İnceleme kolaylığı: en öncelikli eksiklerin özeti günlüğe yazılır.
    for g in gaps[:15]:
        print(json.dumps({"gap": g["title"], "type": g["type"], "confidence": g["confidence"],
                          "publishers": g.get("evidence_publishers"), "cukurova": g["cukurova_priority"]}, ensure_ascii=False))
    return report


def load_observations(paths):
    """Gözlem dosyaları: liste ya da {"observations": [...], "known_data_gaps": [...]}. Her gözlem doğrulanır."""
    from app.comparison.indicators import validate
    observations, known = [], []
    for path in paths or []:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        rows = data if isinstance(data, list) else data.get("observations", [])
        observations += [validate(r) for r in rows]
        if isinstance(data, dict):
            known += data.get("known_data_gaps", [])
    return observations, known


def known_gaps(known, catalog):
    """Kaynaklı bilinen veri boşlukları (ör. resmi istatistiğin yayımlanmaması) → data_missing."""
    out = []
    for k in known:
        spec = catalog.get(k["metric"], {"label": k["metric"]})
        out.append(record("data_missing", f"known|{k['metric']}|{k['subject']}|{k['region']}",
                          f"{spec['label']} ({tr(k['subject'])}): {k['note']}", [k["source"]], "orta", [k["subject"]],
                          metric=k["metric"], extra={"known_data_gap": True}))
    return out


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Türkiye eksik tespiti")
    parser.add_argument("output", nargs="?", default="pilot-output")
    parser.add_argument("--observations", nargs="*", default=[], help="Gösterge gözlem dosyaları (JSON)")
    parser.add_argument("--registry", help="Kalıcı eksik kaydı (data dalından); yoksa yeni kayıt başlar")
    parser.add_argument("--status", help="Editör kararları: config/gap_status.json")
    args = parser.parse_args(argv)
    observations, known = load_observations([p for p in args.observations if Path(p).exists()])
    existing = []
    if args.registry and Path(args.registry).exists():
        existing = json.loads(Path(args.registry).read_text()).get("gaps", [])
    decisions = json.loads(Path(args.status).read_text()).get("closed", {}) if args.status and Path(args.status).exists() else {}
    return run(args.output, observations=observations, known=known, existing=apply_status(existing, decisions))


def apply_status(gaps, closed):
    """Editörün kapattığı eksikler (çözüldü / geçersiz) gerekçesiyle kapanır; bir daha açılmaz."""
    out = []
    for g in gaps:
        if g["id"] in closed and g.get("status") != "closed":
            g = {**g, "status": "closed", "closed_reason": closed[g["id"]]}
        out.append(g)
    return out


if __name__ == "__main__":
    main()
