"""Ekonomik fizibilite çalışmaları: hesaplama, kalıcı kayıt ve maliyet verisiyle bağlantı.

Hesap motoru `app/economics.py`'dir (NBD, İVO, geri ödeme, Monte Carlo, duyarlılık). Bu modül:
1. `config/scenario_assumptions.json`'daki her ekonomik vakayı çözümler ve sonucu `feasibility_studies` tablosuna
   sürümlü yazar (girdiler değişirse yeni sürüm; eski sonuç silinmez). Vizyon hedefi "ekonomik fizibilite
   çalışması" buradan sayılır.
2. Her vakanın girdilerini ortak hazinedeki maliyet verisiyle karşılaştırır: aynı ürün/kalem/birim için editör
   onaylı maliyet varsa "kullanılabilir kanıt", yalnızca aday varsa "editör onayı bekleyen kanıt" olarak listeler.
   Girdi kendiliğinden değiştirilmez (editör kararı); varsayım türündeki girdiler "ölçülmüş" kanıtla
   değiştirilebilecekleri yerde işaretlenir.
Yapay zekâ kullanılmaz; kaynaksız girdi kabul edilmez (economics.validate).

Kullanım (GitHub, server-sync; tek yazar):
  python -m app.feasibility --assumptions config/scenario_assumptions.json --archive memory-data/archive/research.duckdb
"""
from app.consistency import open_archive_db
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

DDL = ("CREATE TABLE IF NOT EXISTS feasibility_studies (gap_id VARCHAR, digest VARCHAR, name VARCHAR, currency VARCHAR, "
       "unit VARCHAR, period VARCHAR, npv DOUBLE, irr DOUBLE, payback_years DOUBLE, share_npv_positive DOUBLE, "
       "result JSON, measured_inputs JSON, assumed_inputs JSON, input_sources JSON, cost_evidence JSON, status VARCHAR, "
       "recorded_at TIMESTAMP, PRIMARY KEY (gap_id, digest))")
# Vaka girdisi → hazinedeki maliyet kalemi (cost_discovery ITEMS) ve birim eşlemesi
PARAM_ITEMS = {"price": ("price",), "opex_change": ("operating_cost", "total_cost"), "cost_saving": ("operating_cost", "total_cost"),
               "capex": ("total_cost",)}
UNIT_OF = {"price": "TL/kg", "opex_change": "TL/da", "cost_saving": "TL/da", "capex": "TL/da"}


def digest(case):
    return hashlib.sha256(json.dumps(case, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]


def cost_evidence(db, case, products):
    """Vaka girdileri için hazinedeki maliyet kanıtı (onaylı önce, sonra güncel aday)."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    if "cost_observations" not in names or not products:
        return {}
    out = {}
    for name, items in PARAM_ITEMS.items():
        if name not in case.get("params", {}):
            continue
        rows = db.execute(
            "SELECT status, institution, region, product, item, label, period, value, unit, source FROM cost_observations "
            f"WHERE product IN ({','.join('?' * len(products))}) AND item IN ({','.join('?' * len(items))}) AND unit = ? "
            "ORDER BY status = 'onaylı' DESC, period DESC LIMIT 5", [*products, *items, UNIT_OF[name]]).fetchall()
        if rows:
            cols = ("status", "institution", "region", "product", "item", "label", "period", "value", "unit", "source")
            ev = [dict(zip(cols, r)) for r in rows]
            approved = [e for e in ev if e["status"] in ("onaylı", "editör onaylı")]
            out[name] = {"use": "kullanılabilir kanıt" if approved else "editör onayı bekleyen kanıt",
                         "current_kind": case["params"][name].get("kind"), "evidence": ev}
    return out


def products_of(case, gap_subjects):
    from app.cost_discovery import product_of
    return sorted(set(gap_subjects or []) | set(product_of(case.get("name"))))


def run(assumptions, archive, subjects=None, runs=2000):
    import duckdb
    from app.economics import analyze
    cases = {k: v["economics"] for k, v in assumptions.get("assumptions", {}).items() if isinstance(v, dict) and v.get("economics")}
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    report = {"cases": len(cases), "new_versions": 0, "errors": {}, "studies": []}
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        for gap_id, case in sorted(cases.items()):
            try:
                res = analyze(case, runs=runs)
            except ValueError as e:  # eksik ya da kaynaksız girdi: hesap yapılmaz, raporda görünür
                report["errors"][gap_id] = str(e)
                continue
            ev = cost_evidence(db, case, products_of(case, (subjects or {}).get(gap_id)))
            d = digest(case)
            exists = db.execute("SELECT count(*) FROM feasibility_studies WHERE gap_id = ? AND digest = ?", [gap_id, d]).fetchone()[0]
            if not exists:
                r, u = res["result"], res["uncertainty"]
                db.execute("INSERT INTO feasibility_studies VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [gap_id, d, res["case"], res["currency"], res["unit"], res["period"], r["npv"], r["irr"],
                            r["payback_years"], u["share_npv_positive"], json.dumps(res, ensure_ascii=False),
                            json.dumps(res["measured_inputs"]), json.dumps(res["assumed_inputs"]),
                            json.dumps({k: p["source"] for k, p in res["inputs"].items()}, ensure_ascii=False),
                            json.dumps(ev, ensure_ascii=False), "hesaplanan", now])
                report["new_versions"] += 1
            else:  # sonuç aynı; maliyet kanıtı güncellenir
                db.execute("UPDATE feasibility_studies SET cost_evidence = ? WHERE gap_id = ? AND digest = ?",
                           [json.dumps(ev, ensure_ascii=False), gap_id, d])
            report["studies"].append({"gap_id": gap_id, "name": res["case"], "npv": res["result"]["npv"],
                                      "share_npv_positive": res["uncertainty"]["share_npv_positive"],
                                      "assumed_inputs": res["assumed_inputs"],
                                      "evidence_available_for": {k: v["use"] for k, v in ev.items()}})
        report["total_studies"] = db.execute("SELECT count(DISTINCT gap_id) FROM feasibility_studies").fetchone()[0]
    print("FEASIBILITY " + json.dumps({k: v for k, v in report.items() if k != "studies"}, ensure_ascii=False))
    return report


# Vaka girdisi → bilimsel sonuç cümlesinde aranacak ölçü (İngilizce makale metni). capex bilimsel sonuçtan okunmaz.
SCIENCE_PARAMS = {
    "yield_gain": r"\b(yield|grain|production|productivity|biomass|milk (yield|production)|weight gain)\b",
    "cost_saving": r"\b(cost|costs|water (use|saving|productivity)|irrigation water|fuel|energy|labou?r|fertili[sz]er|nitrogen input)\b",
    "opex_change": r"\b(cost|costs|operating|fuel|energy|labou?r|maintenance)\b",
    "price": r"\b(price|premium|market value)\b",
}
# Vaka adındaki müdahale sözcüğü (Türkçe) → makale başlığı ya da sonuç cümlesinde aranacak İngilizce kök.
INTERVENTIONS = {"damla": ("drip", "trickle", "micro-irrigation"), "yağmurlama": ("sprinkler",), "sulama": ("irrigat",),
                 "güneş": ("solar", "photovoltaic"), "agrivoltaik": ("agrivoltaic",), "sensör": ("sensor",),
                 "robot": ("robot",), "sağım": ("milking",), "yemleme": ("feeding",), "sera": ("greenhouse",),
                 "perde": ("screen", "curtain"), "gübre": ("fertili",), "azot": ("nitrogen",), "ilaç": ("pesticide", "spray"),
                 "budama": ("pruning",), "hasat": ("harvest",), "soğuk": ("cold storage", "cold chain"), "don": ("frost",),
                 "malç": ("mulch",), "toprak işleme": ("tillage",), "doğrudan ekim": ("no-till", "direct seeding")}
TR_WORDS = ("türkiye", "turkey", "türkiyė", "adana", "çukurova", "cukurova")


def science_evidence(case, findings, products):
    """Vaka girdileri için hazinedeki incelenmiş bilimsel sonuçlar (science_fulltext.bulgular, B3 ve üstü). Girdi
    değiştirilmez: her eşleşme "editör onayı bekleyen bilimsel kanıt adayı"dır. Türkiye'de yapılmamış çalışma Türkiye
    etkisi sayılmaz; sonuç cümlesi ve konumu aynen alıntılanır, yorum ya da birim dönüşümü yapılmaz."""
    import re
    out = {}
    name_l = str(case.get("name") or "").lower()
    stems = sorted({s for tr, en in INTERVENTIONS.items() if tr in name_l for s in en})
    by_product = [f for f in findings if set(f.get("subjects") or []) & set(products)]
    hit = lambda text: not stems or any(s in text.lower() for s in stems)
    rel = [f for f in by_product if hit(f.get("title") or "") or any(hit(r.get("text", "")) for r in f.get("results", []))]
    out["_match"] = {"products": products, "intervention_terms": stems, "papers_same_product": len(by_product),
                     "papers_same_product_and_intervention": len(rel),
                     "rule": "ürün ve müdahale birlikte eşleşmeli; yalnız ürün eşleşmesi kanıt adayı sayılmaz"}
    for name, pattern in SCIENCE_PARAMS.items():
        if name not in case.get("params", {}):
            continue
        rx, items = re.compile(pattern, re.I), []
        for f in rel:
            title_hit = hit(f.get("title") or "")
            loc = str(f.get("location") or "").lower()
            turkey = any(w in loc for w in TR_WORDS)
            for r in f.get("results", []):
                if rx.search(r.get("text", "")) and (title_hit or hit(r.get("text", ""))):
                    items.append({"doi": f.get("doi"), "title": (f.get("title") or "")[:160], "science_level": f["science_level"],
                                  "b4_candidate": f.get("b4_candidate", False), "quote": r["text"],
                                  "where": {k: r.get(k) for k in ("section", "anchor", "page") if r.get(k)},
                                  "numbers": r.get("numbers", []), "table_match": r.get("table_match", []),
                                  "turkey": "Türkiye çalışması" if turkey else "Türkiye dışı ya da konum bilinmiyor: Türkiye etkisi sayılmaz"})
        if items:
            items.sort(key=lambda x: (not x["b4_candidate"], not x["table_match"], x["turkey"] != "Türkiye çalışması"))
            out[name] = {"use": "editör onayı bekleyen bilimsel kanıt adayı", "current_kind": case["params"][name].get("kind"),
                         "papers": len({i["doi"] for i in items}), "evidence": items[:5],
                         "note": "Makale sonucu ekonomik girdiye kendiliğinden aktarılmaz; birim, ölçek ve koşul editörce eşlenir."}
    return out


def science_report(assumptions, archive, subjects=None, min_level="B3"):
    """Salt okur: her ekonomik vaka için bilimsel kanıt adayları. Hazineye yazmaz (üretim akışı değişmez)."""
    from app.comparison.science_fulltext import bulgular
    findings = bulgular(archive, min_level=min_level)
    locations = _locations(archive, [f["key"] for f in findings])
    for f in findings:
        f["location"] = locations.get(f["key"])
    cases = {k: v["economics"] for k, v in assumptions.get("assumptions", {}).items() if isinstance(v, dict) and v.get("economics")}
    rows = []
    for gap_id, case in sorted(cases.items()):
        products = products_of(case, (subjects or {}).get(gap_id))
        ev = science_evidence(case, findings, products)
        rows.append({"gap_id": gap_id, "name": case.get("name"), "products": products,
                     "inputs": {k: p.get("kind") for k, p in case.get("params", {}).items()},
                     "match": ev.pop("_match"), "science_evidence": ev,
                     "without_evidence": sorted(set(SCIENCE_PARAMS) & set(case.get("params", {})) - set(ev))})
    report = {"findings_considered": len(findings), "min_level": min_level, "cases": rows, "publish_enabled": False,
              "note": "Bilimsel sonuçlar ekonomik girdiyi değiştirmez; editör onayı ve Türkiye koşullarına uyarlama gerekir."}
    print("FEASIBILITY_SCIENCE " + json.dumps({"findings": len(findings), "cases": len(rows),
                                                "with_evidence": sum(1 for r in rows if r["science_evidence"])}, ensure_ascii=False))
    return report


def _locations(archive, keys):
    if not keys:
        return {}
    import duckdb
    from contextlib import closing
    with open_archive_db(str(archive), read_only=True) as db:
        rows = db.execute("SELECT key, payload->>'location' FROM knowledge_entries WHERE kind = 'research' AND origin = 'science' "
                          f"AND key IN ({','.join('?' * len(keys))})", keys).fetchall()
    return {k: v for k, v in rows}


def gap_subjects(registry_path):
    p = Path(registry_path or "")
    if not p.exists():
        return {}
    return {g["id"]: g.get("subjects") or [] for g in json.loads(p.read_text(encoding="utf-8")).get("gaps", []) if g.get("id")}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--assumptions", required=True)
    ap.add_argument("--archive", required=True)
    ap.add_argument("--registry", help="gaps-registry.json (ürün eşlemesi için)")
    ap.add_argument("--science", help="yalnız bilimsel kanıt raporu yaz (salt okur; hazineye yazmaz): çıktı JSON yolu")
    a = ap.parse_args()
    if not Path(a.archive).exists():
        print("FEASIBILITY hazine yok; atlandı")
        return
    if a.science:
        rep = science_report(json.loads(Path(a.assumptions).read_text(encoding="utf-8")), a.archive, gap_subjects(a.registry))
        Path(a.science).write_text(json.dumps(rep, ensure_ascii=False, indent=2))
        return
    run(json.loads(Path(a.assumptions).read_text(encoding="utf-8")), a.archive, gap_subjects(a.registry))


if __name__ == "__main__":
    main()
