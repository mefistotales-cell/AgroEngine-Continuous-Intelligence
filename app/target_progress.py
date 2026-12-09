"""Vizyon hedeflerinin günlük ölçümü (VISION_AND_TARGETS.md, config/targets.json).

Bilgi hazinesinden (research.duckdb) ölçülür; tahmin yapılmaz. Ölçülemeyen hedef 'ölçülmüyor' olarak gerekçesiyle
raporlanır. Kayıtlar durumlarına göre ayrı sayılır: aday, künye, doğrulandı, editör onaylı. Hedefe yalnızca
'doğrulandı' ve 'editör onaylı' benzersiz kayıtlar sayılır.

Kullanım (GitHub, server-sync iş akışı; tek yazar):
  python -m app.target_progress record --archive memory-data/archive/research.duckdb \
      --out memory-data/archive/target-progress.json
"""
import argparse
import hashlib
import json
import re
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = ROOT / "config" / "targets.json"
DDL = "CREATE TABLE IF NOT EXISTS target_progress (day DATE PRIMARY KEY, report JSON, recorded_at TIMESTAMP)"
STATUSES = ("aday", "künye", "doğrulandı", "editör onaylı")
EDITOR_KINDS = {"editor_correction", "recommendation_outcome"}


def _tables(db):
    return {r[0] for r in db.execute("SHOW TABLES").fetchall()}


def _status_of_knowledge(kind, origin, payload):
    # Editör onayı yalnızca editörden gelen kayıttır. Sistem her öneri kartı için "öneri" durumunda bir
    # recommendation_outcome kaydı yazar; bu bir öneridir, onay değildir (8 Aralık ilk ölçümde 98 sanıldı).
    if (kind in EDITOR_KINDS and origin == "editor") or payload.get("review_status") in ("onaylandı", "editör onaylı"):
        return "editör onaylı"
    v = payload.get("verification")
    if v in STATUSES:
        return v
    if origin == "science":
        return "künye"
    return "aday"


def _region(r):
    from app.cross_verify import _region as norm
    return norm(r)


def _year(period):
    m = re.match(r"(19|20)\d\d", str(period or ""))
    return int(m.group(0)) if m else None


def measure(db, today=None, archive=None):
    """Ham ölçümler: durum sayımları ve hedef metrikleri. Yalnızca hazinede olanı sayar."""
    today = today or datetime.now(timezone.utc).date()
    names = _tables(db)
    status = {s: 0 for s in STATUSES}
    by_table = {}
    m = {}

    # Bilgi kayıtları: her (tür, anahtar) için en son sürüm; mükerrer = aynı içerik başka anahtarda
    unique_verified = set()
    dup_total = dup_count = 0
    if "knowledge_entries" in names:
        rows = db.execute("SELECT kind, key, payload, origin FROM (SELECT *, row_number() OVER "
                          "(PARTITION BY kind, key ORDER BY recorded DESC, digest) rn FROM knowledge_entries) WHERE rn = 1").fetchall()
        seen, counts = {}, {s: 0 for s in STATUSES}
        for kind, key, payload, origin in rows:
            p = json.loads(payload) if isinstance(payload, str) else (payload or {})
            st = _status_of_knowledge(kind, origin, p)
            counts[st] += 1
            if st in ("doğrulandı", "editör onaylı"):
                unique_verified.add(("k", kind, key))
            body = hashlib.sha256(json.dumps({k: v for k, v in p.items() if k not in ("verification", "review_status")},
                                             sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            seen.setdefault((kind, body), []).append(key)
        dup_total = len(rows)
        dup_count = sum(len(v) - 1 for v in seen.values())
        by_table["knowledge_entries"] = counts
        kinds = {}
        for kind, key, _, _ in rows:
            kinds[kind] = kinds.get(kind, 0) + 1
        m["scientific_publications"] = kinds.get("research", 0)
        m["technology_records"] = kinds.get("technology", 0)
    else:
        m["scientific_publications"] = m["technology_records"] = 0

    # Göstergeler: kaynak tablosuyla bağımsız doğrulanan değerler 'doğrulandı'
    numeric_total = numeric_ok = 0
    if "indicator_verifications" in names:
        rows = db.execute("SELECT DISTINCT metric, subject, region, period, status FROM indicator_verifications").fetchall()
        counts = {s: 0 for s in STATUSES}
        for metric, subject, region, period, st in rows:
            st = "doğrulandı" if st == "doğrulandı" else "aday"
            counts[st] += 1
            if st == "doğrulandı":
                unique_verified.add(("v", metric, subject, _region(region), period))
        by_table["indicator_verifications"] = counts
    if "indicator_observations" in names:
        rows = db.execute("SELECT region, period, payload FROM indicator_observations").fetchall()
        by_table["indicator_observations"] = {"aday": len(rows)}
        regions = set()
        for region, period, payload in rows:
            p = json.loads(payload) if isinstance(payload, str) else (payload or {})
            numeric_total += 1
            numeric_ok += 1 if (p.get("unit") and _year(period or p.get("period"))) else 0
            if region:
                regions.add(region)
        m["indicator_countries"] = len(regions)
    else:
        m["indicator_countries"] = 0

    # Maliyet: aday / onaylı; güncel ürünler ve iller
    if "cost_observations" in names:
        from app.cost_discovery import NOT_COST
        rows = db.execute("SELECT DISTINCT source, product, label, period, unit, region, status, item FROM cost_observations").fetchall()
        counts = {s: 0 for s in STATUSES}
        products, provinces = set(), set()
        by_state = {"aday": set(), "editör onaylı": set()}
        historical = set()
        for source, product, label, period, unit, region, st, item in rows:
            if st == "reddedildi":
                continue  # denetimde yanlış bulunan maliyet adayı sayılmaz
            st = "editör onaylı" if st in ("onaylı", "editör onaylı") else "aday"
            counts[st] += 1
            if st == "editör onaylı":
                unique_verified.add(("c", source, product, label, period, unit))
            numeric_total += 1
            numeric_ok += 1 if (unit and _year(period)) else 0
            y = _year(period)
            if item in NOT_COST or not product or product == "belirlenmedi":
                pass  # fiyat, verim, destek, endeks maliyet sayılmaz
            elif y and y >= today.year - 1:  # yalnız güncel dönem (mevcut kural)
                products.add(product)
                by_state[st].add(product)
            elif y:
                historical.add(product)
            if region and "(il)" in str(region):
                provinces.add(str(region).replace("(il)", "").strip().split()[0].lower())
        by_table["cost_observations"] = counts
        m["cost_products"] = len(products)
        m["cost_provinces"] = len(provinces)
        m["cost_products_candidate"] = len(by_state["aday"] - by_state["editör onaylı"])
        m["cost_products_approved"] = len(by_state["editör onaylı"])
        m["cost_products_historical"] = len(historical - products)
    else:
        m["cost_products"] = m["cost_provinces"] = 0
        m["cost_products_candidate"] = m["cost_products_approved"] = m["cost_products_historical"] = 0

    # Türkiye–dünya karşılaştırmaları (app/comparison/store.py): en son sürümü aşılmamış olan benzersiz karşılaştırma
    m["comparisons"] = 0
    if "comparisons" in names:
        m["comparisons"] = db.execute(
            "SELECT count(*) FROM (SELECT id, status, row_number() OVER (PARTITION BY id ORDER BY recorded_at DESC, digest) rn "
            "FROM comparisons) WHERE rn = 1 AND status <> 'superseded'").fetchone()[0]
    # Çapraz doğrulama: en az iki farklı yayıncıda uyuşan değer (app/cross_verify.py)
    # TÜİK SDMX (app/tuik_sdmx.py): fiyat, ücret, endeks ve süt serileri. Tek yayıncılı resmî seri; doğrulanmış
    # sayıya KATILMAZ (çapraz doğrulama yok), raporda ayrı satırdır.
    m["tuik_series"] = {}
    if "tuik_observations" in names:  # eski düzen (hazine içinde)
        m["tuik_series"] = dict(db.execute("SELECT kind, count(*) FROM tuik_observations GROUP BY kind ORDER BY kind").fetchall())
    else:  # yeni düzen: kardeş archive/tuik.duckdb
        try:
            path = next((r[2] for r in db.execute("PRAGMA database_list").fetchall() if r[2]), None)
            if path:
                from app import tuik_sdmx
                m["tuik_series"] = tuik_sdmx.series_counts(path)
        except Exception:  # noqa: BLE001 — rapor TÜİK dosyası okunamadı diye durmaz
            m["tuik_series"] = {}
    # Çukurova il istatistikleri (TÜİK MEDAS; editörün indirdiği tablolar): il başına değer sayısı, bilgi amaçlı
    m["regional_statistics"] = {}
    if "regional_statistics" in names:
        m["regional_statistics"] = dict(db.execute("SELECT province, count(*) FROM regional_statistics GROUP BY province "
                                                   "ORDER BY province").fetchall())
    m["conflicts"] = m["cross_verified"] = m["cross_transfer"] = m["cross_incomparable"] = 0
    if "cross_verifications" in names:
        counts = {s: 0 for s in STATUSES}
        # Aktarım tutarlılığı yalnız bağımsız köken yokken sayılır; doğrulanmış sayısına girmez.
        # Karşılaştırılamaz (tanım farkı) ne doğrulanmışa ne çelişkiliye girer.
        m["cross_transfer"] = db.execute("SELECT count(*) FROM cross_verifications WHERE status = 'aktarım tutarlılığı'").fetchone()[0]
        m["cross_incomparable"] = db.execute("SELECT count(*) FROM cross_verifications WHERE status = 'karşılaştırılamaz (tanım farkı)'").fetchone()[0]
        for domain, metric, subject, region, period, unit, st in db.execute(
                "SELECT domain, metric, subject, region, period, unit, status FROM cross_verifications").fetchall():
            if st == "doğrulandı":
                counts["doğrulandı"] += 1
                m["cross_verified"] += 1
                unique_verified.add(("v", metric, subject, _region(region), period) if domain == "indicator"
                                    else ("x", domain, metric, subject, region, period, unit))
            elif st == "çelişkili":
                m["conflicts"] += 1
        by_table["cross_verifications"] = counts
    # Örneklem denetiminde editörün 'Doğru' dediği karşılaştırmalar editör onaylıdır (maliyet adayları status ile sayılır;
    # künye 'Doğru' yalnızca künye doğruluğudur, bulgu onayı sayılmaz)
    if "audit_results" in names:
        from app.sample_audit import latest_verdicts
        for (table, key), (verdict, _, _) in latest_verdicts(db).items():
            if table == "comparisons" and verdict == "doğru":
                unique_verified.add(("cmp", key.split("|")[0]))
                status["editör onaylı"] += 1
    m["feasibility_studies"] = (db.execute("SELECT count(DISTINCT gap_id) FROM feasibility_studies").fetchone()[0]
                                if "feasibility_studies" in names else 0)
    if "turkey_candidates" in names:
        by_table["turkey_candidates"] = {"aday": db.execute("SELECT count(*) FROM turkey_candidates").fetchone()[0]}

    for counts in by_table.values():
        for s, n in counts.items():
            status[s] += n

    # Aktif kaynak: son 7 günde görülen haberlerin alan adları
    hosts = set()
    if {"intake_versions", "intake_sightings"} <= names:
        since = today - timedelta(days=7)
        for (url,) in db.execute("SELECT DISTINCT json_extract_string(v.payload, '$.url') FROM intake_versions v "
                                 "JOIN intake_sightings s ON s.identity = v.identity AND s.digest = v.digest "
                                 "WHERE s.observed >= ?", [since]).fetchall():
            host = urllib.parse.urlsplit(url or "").hostname
            if host:
                hosts.add(host.removeprefix("www."))
    m["active_sources"] = len(hosts)

    # Döngü başarısı: sunucu döngüleri, son 7 gün
    if "server_runs" in names:
        since = (today - timedelta(days=7)).strftime("%Y%m%d")
        rows = db.execute("SELECT status FROM server_runs WHERE ts >= ?", [since]).fetchall()
        m["cycle_success_rate"] = round(100 * sum(r[0] == "ok" for r in rows) / len(rows), 1) if rows else None
        m["_cycles"] = len(rows)
    else:
        m["cycle_success_rate"] = None

    from app.engine_registry import contract
    m["contract_compliance"] = contract(db)["percent"]
    from app.sample_audit import accuracy
    m["accuracy_sample"], m["_audited"] = accuracy(db)
    m["numeric_period_unit"] = round(100 * numeric_ok / numeric_total, 1) if numeric_total else None
    m["duplicate_rate"] = round(100 * dup_count / dup_total, 2) if dup_total else 0.0
    m["verified_records"] = len(unique_verified)
    _factory(db, names, m, today, archive)
    return {"status_counts": status, "by_table": by_table, "metrics": m}


def _factory(db, names, m, today, archive=None):
    """Doğrulama fabrikası (editör kararı, 8 Aralık 2026): A türü sayısal resmî veri iki hedefle, B türü taslaklar
    haftalık kaliteyle ölçülür. Üç sayı ayrı: A2 doğrulandı (bağımsız iki köken), A1 kaynakla eşleşti ve tutarlı,
    aktarım tutarlılığı yalnız bağımsız köken yokken (hiçbir hedefe sayılmaz). Bağımsız köken toleransın dışındaysa
    çelişkilidir. Tanım farkı (hasat alanı serisi yok) doğrulanmış sayılmaz."""
    m["a2_independent_verified"] = (db.execute("SELECT count(*) FROM cross_verifications WHERE status = 'doğrulandı'").fetchone()[0]
                                    if "cross_verifications" in names else 0)
    m["a1_consistent_records"] = None  # bilgi amaçlı; A1 hedefi kapsamdır (editör kararı, 8 Aralık 2026)
    m["a1_review"] = {}
    m["a1_cell_coverage_pct"] = m["a1_province_coverage_pct"] = m["a1_product_coverage_pct"] = None
    m["a1_province_threshold_count"] = m["a1_product_threshold_count"] = m["a1_coverage_threshold"] = None
    m["a1_coverage"] = None
    m["a1_jump_groups"] = None
    m["a1_untested"] = None
    summary = rows = None
    try:
        from app import consistency
        summary, rows = consistency.read_saved(db, archive)
    except (ImportError, AttributeError, KeyError, TypeError):
        summary = rows = None  # A1 modülü (#164) henüz yoksa ölçülmez
    if summary:
        m["a1_consistent_records"] = summary["eşleşti_ve_tutarlı"]
        m["a1_review"] = {label: summary[key] for label, key in (
            ("tutarlılık testinden kaldı", "testten_kaldı"), ("sıçrama işaretli", "sıçrama_işaretli")) if summary[key]}
        m["a1_untested"] = summary["test_edilemedi"]
        m["a1_untested_reasons"] = summary.get("test_edilemedi_nedenleri") or {}
        cov = summary.get("kapsam")
        if rows is not None:
            try:
                m["a1_jump_groups"] = consistency.group_jumps(rows)["groups"]
            except (AttributeError, KeyError, TypeError):
                pass
        if cov:
            m["a1_coverage"] = cov
            m["a1_cell_coverage_pct"] = cov["hücre"]["yüzde"]
            m["a1_province_coverage_pct"] = cov["il"]["yüzde_81"]
            m["a1_product_coverage_pct"] = cov["ürün"]["yüzde"]
            esik = cov.get("eşik") or {}
            m["a1_province_threshold_count"] = esik.get("il")
            m["a1_product_threshold_count"] = esik.get("ürün")
            m["a1_coverage_threshold"] = esik.get("oran")
    # A2 toleransları rapora açıkça yazılır (config/cross_verify.json)
    from app import cross_verify
    tol = cross_verify.tolerances() if hasattr(cross_verify, "tolerances") else {"default": cross_verify.TOLERANCE_PCT, "publishers": {}}
    m["a2_tolerances"] = {"varsayılan": tol["default"], **{p: spec.get("default") for p, spec in tol["publishers"].items()}}
    # B: son 7 günde editörün onayladığı taslak (taslak issue'larındaki 'onay' kararı; app/comparison/editor_feedback.py)
    m["b_approved_drafts_week"] = 0
    if "knowledge_entries" in names:
        since = (today - timedelta(days=7)).isoformat()
        seen = set()
        for payload, in db.execute("SELECT payload FROM knowledge_entries WHERE kind = 'recommendation_outcome' AND origin = 'editor'").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else payload
            if p.get("status") == "editör onayladı" and str(p.get("at") or "")[:10] >= since:
                seen.add(p.get("issue") or p.get("draft_key"))
        m["b_approved_drafts_week"] = len(seen)


def evaluate(measured, targets, today):
    """Her metrik için sıradaki kilometre taşı, beklenen hız ve durum (yolunda / geride / ölçülmüyor)."""
    start = date.fromisoformat(targets["start"])
    out = []
    for spec in targets["metrics"]:
        value = measured["metrics"].get(spec["id"])
        upcoming = sorted((d, v) for d, v in spec["targets"].items() if date.fromisoformat(d) >= today)
        row = {"id": spec["id"], "name": spec["name"], "value": value}
        if not upcoming:
            row["status"] = "hedef tarihi geçti"
            out.append(row)
            continue
        due, goal = upcoming[0]
        row.update({"target": goal, "due": due})
        if value is None:
            row["status"] = "ölçülmüyor (veri yok)"
        elif spec["kind"] == "count":
            span = (date.fromisoformat(due) - start).days or 1
            expected = goal * max(0, (today - start).days) / span
            row["expected_by_now"] = round(expected)
            row["percent_of_target"] = round(100 * value / goal, 1) if goal else None
            row["status"] = "yolunda" if value >= expected else "geride"
        elif spec["kind"] in ("percent_min", "weekly_min"):
            row["status"] = "yolunda" if value >= goal else "geride"
        else:
            row["status"] = "yolunda" if value <= goal else "geride"
        out.append(row)
    return out


def report(db, targets=None, today=None, previous=None, archive=None):
    targets = targets or json.loads(TARGETS.read_text(encoding="utf-8"))
    today = today or datetime.now(timezone.utc).date()
    measured = measure(db, today, archive=archive)
    rows = evaluate(measured, targets, today)
    growth = None
    if previous:
        pm = previous.get("metrics", {})
        growth = {k: measured["metrics"][k] - pm[k] for k in ("verified_records", "scientific_publications", "technology_records",
                                                               "active_sources", "cost_products") if isinstance(pm.get(k), (int, float))}
    return {"day": today.isoformat(), "status_counts": measured["status_counts"], "by_table": measured["by_table"],
            "metrics": measured["metrics"], "targets": rows, "growth_7d": growth,
            "not_measured": targets["not_measured"],
            "rule": "Hedefe yalnızca 'doğrulandı' ve 'editör onaylı' benzersiz kayıtlar sayılır; aday ve künye ayrı raporlanır.",
            "publish_enabled": False}


def record(archive, out=None, today=None):
    import duckdb
    from app import consistency
    consistency.migrate_legacy(archive)
    today = today or datetime.now(timezone.utc).date()
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        prev = db.execute("SELECT report FROM target_progress WHERE day <= ? ORDER BY day DESC LIMIT 1",
                          [today - timedelta(days=7)]).fetchone()
        rep = report(db, today=today, previous=json.loads(prev[0]) if prev else None, archive=archive)
        db.execute("INSERT OR REPLACE INTO target_progress VALUES (?, ?, current_timestamp)",
                   [today, json.dumps(rep, ensure_ascii=False)])
    if out:
        Path(out).write_text(json.dumps(rep, ensure_ascii=False, indent=2))
    return rep


def _a1_review_text(metrics):
    """Editör incelemesi satırı. Sıçrama varsa grup sayısı da yazılır (sıçrama işaretli N, M grupta)."""
    review = metrics.get("a1_review") or {}
    parts = []
    if "tutarlılık testinden kaldı" in review:
        parts.append(f"tutarlılık testinden kaldı {review['tutarlılık testinden kaldı']}")
    if "sıçrama işaretli" in review:
        n = review["sıçrama işaretli"]
        groups = metrics.get("a1_jump_groups")
        parts.append(f"sıçrama işaretli {n}, {groups} grupta" if groups is not None else f"sıçrama işaretli {n}")
    known = {"tutarlılık testinden kaldı", "sıçrama işaretli"}
    parts += [f"{k} {v}" for k, v in review.items() if k not in known]
    return ", ".join(parts) or "yok"


def _a1_coverage_text(metrics):
    from app.consistency import threshold_clause
    if metrics.get("a1_cell_coverage_pct") is None:
        lead = "henüz ölçülmedi"
    else:
        lead = (f"hücre %{metrics['a1_cell_coverage_pct']}, 81 ilin %{metrics['a1_province_coverage_pct']}'i, "
                f"23 ürünün %{metrics['a1_product_coverage_pct']}'i tam kapsandı. "
                + threshold_clause(metrics.get("a1_coverage_threshold"), metrics.get("a1_province_threshold_count"),
                                   metrics.get("a1_product_threshold_count"))).rstrip()
    if not lead.endswith("."):
        lead += "."
    records = metrics.get("a1_consistent_records")
    shown = records if records is not None else "—"
    return f"{lead} Kayıt sayısı (bilgi, hedef değil): {shown}"


def render(rep):
    lines = [f"# Hedef ilerlemesi — {rep['day']}", "", rep["rule"], "",
             "Durumlara göre kayıtlar: " + ", ".join(f"{k} {v}" for k, v in rep["status_counts"].items()),
             "", "## Doğrulama fabrikası", "",
             "**A türü (sayısal resmî veri) — üç sayı ayrı:**",
             f"- A2 doğrulandı (bağımsız iki köken; Türkiye için pratikte USDA PSD): {rep['metrics'].get('a2_independent_verified', 0)} "
             f"— toleranslar %: " + ", ".join(f"{k} {v:g}" for k, v in (rep['metrics'].get('a2_tolerances') or {}).items()),
             "- A1 kaynakla eşleşti ve tutarlı — hedef kapsam (81 il × 23 ürün (editör onaylı) × 2015–2025): "
             + _a1_coverage_text(rep["metrics"]),
             f"- Aktarım tutarlılığı (aynı kökenli yayıncılar, ör. FAO–TÜİK; bağımsız köken yoksa; hiçbir hedefe sayılmaz): "
             f"{rep['metrics'].get('cross_transfer', 0)}",
             "- A1 editör incelemesinde (testten kalan / sıçrama işaretli; sayılmaz): "
             + _a1_review_text(rep["metrics"]),
             "- A1 test edilemedi (sayılmaz): "
             + (str(rep["metrics"]["a1_untested"]) if rep["metrics"].get("a1_untested") is not None else "—")
             + (" (" + ", ".join(f"{k} {v}" for k, v in rep["metrics"]["a1_untested_reasons"].items()) + ")"
                if rep["metrics"].get("a1_untested_reasons") else ""),
             f"**B türü (yorumlu taslaklar; otomatik onay yok):** son 7 günde editör onaylı taslak "
             f"{rep['metrics'].get('b_approved_drafts_week', 0)} (haftalık kalite hedefi 10–20 sağlam taslak)", "",
             f"Doğrulandı (çapraz, eski ölçü; A2 ile aynı): {rep['metrics'].get('cross_verified', 0)}",
             f"Editör onaylı: {rep['status_counts'].get('editör onaylı', 0)}",
             "Çukurova il istatistikleri (TÜİK MEDAS: alan, üretim, verim, ağaç): "
             + (", ".join(f"{k} {v}" for k, v in (rep['metrics'].get('regional_statistics') or {}).items()) or "henüz yok"),
             "TÜİK SDMX serileri (fiyat/ücret/endeks/süt; doğrulanmış sayıya katılmaz): "
             + (", ".join(f"{k} {v}" for k, v in (rep['metrics'].get('tuik_series') or {}).items()) or "henüz yok"),
             f"Çapraz doğrulamada çelişkili değer (bağımsız köken toleransın dışındaysa da; editör incelemesi): "
             f"{rep['metrics'].get('conflicts', 0)}",
             f"Karşılaştırılamaz (tanım farkı; hasat alanı yok, ekilen alanla kıyaslanmadı; doğrulanmış sayılmaz): "
             f"{rep['metrics'].get('cross_incomparable', 0)}",
             f"Güncel maliyet verisi olan ürün: aday {rep['metrics'].get('cost_products_candidate', 0)}, editör onaylı "
             f"{rep['metrics'].get('cost_products_approved', 0)}; yalnız tarihsel verisi olan ürün: "
             f"{rep['metrics'].get('cost_products_historical', 0)} (fiyat, verim, destek ve endeks maliyet sayılmaz)", "",
             "| Hedef | Değer | Hedef (tarih) | Beklenen | Durum |", "|---|---|---|---|---|"]
    for r in rep["targets"]:
        lines.append(f"| {r['name']} | {r['value'] if r['value'] is not None else '—'} | {r.get('target', '—')} ({r.get('due', '—')}) | "
                     f"{r.get('expected_by_now', '—')} | {r['status']} |")
    lines += ["", "Ölçülmeyen hedefler:"] + [f"- {n['name']}: {n['reason']}" for n in rep["not_measured"]]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--archive", required=True)
    r.add_argument("--out")
    r.add_argument("--markdown")
    a = ap.parse_args()
    if not Path(a.archive).exists():
        print("TARGET_PROGRESS hazine yok; ölçüm yapılmadı")
        return
    rep = record(a.archive, a.out)
    if a.markdown:
        Path(a.markdown).write_text(render(rep), encoding="utf-8")
    print("TARGET_PROGRESS " + json.dumps({"status_counts": rep["status_counts"],
                                           "targets": {t["id"]: [t["value"], t.get("target"), t["status"]] for t in rep["targets"]}},
                                          ensure_ascii=False))


if __name__ == "__main__":
    main()
