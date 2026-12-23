"""Vizyon hedeflerinin günlük ölçümü (VISION_AND_TARGETS.md, config/targets.json).

Bilgi hazinesinden (research.duckdb) ölçülür; tahmin yapılmaz. Ölçülemeyen hedef 'ölçülmüyor' olarak gerekçesiyle
raporlanır. Kayıtlar durumlarına göre ayrı sayılır: aday, künye, doğrulandı, editör onaylı. Hedefe yalnızca
'doğrulandı' ve 'editör onaylı' benzersiz kayıtlar sayılır.

Kullanım (GitHub, server-sync iş akışı; tek yazar):
  python -m app.target_progress record --archive memory-data/archive/research.duckdb \
      --out memory-data/archive/target-progress.json
"""
from app.consistency import open_archive_db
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


def _columns(db, table):
    return {r[0] for r in db.execute("DESCRIBE " + table).fetchall()}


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


def approval_key(key):
    """Editör onayının tekil kimliği: 'draft-' kopyası ve aynı eksik için farklı kayıt türleri (editor_correction,
    recommendation_outcome) aynı onaydır."""
    return str(key).removeprefix("draft-")


def _region(r):
    from app.cross_verify import _region as norm
    return norm(r)


def _year(period):
    m = re.match(r"(19|20)\d\d", str(period or ""))
    return int(m.group(0)) if m else None


# Tahmin dönemi (ör. USDA ERS "2027F"): gözlenmiş maliyet değildir; güncel de tarihsel de sayılmaz.
FORECAST_PERIOD = re.compile(r"^\s*(19|20)\d\d\s*(f\b|forecast|tahmin)", re.I)


def _turkey_cost(region, source):
    """Türkiye maliyeti: bölge Türkiye ya da il, veya kaynak .tr alan adında (ör. DergiPark makalesi)."""
    region = str(region or "")
    host = (urllib.parse.urlsplit(str(source or "")).hostname or "").lower()
    return region == "Türkiye" or "(il)" in region or host.endswith(".tr")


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
                          "(PARTITION BY kind, key ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries) WHERE rn = 1 AND "
                          "COALESCE(payload->>'geri_cekildi', '') <> 'true'").fetchall()
        seen, counts = {}, {s: 0 for s in STATUSES}
        approved_seen = set()
        for kind, key, payload, origin in rows:
            p = json.loads(payload) if isinstance(payload, str) else (payload or {})
            st = _status_of_knowledge(kind, origin, p)
            if st == "editör onaylı":
                # Tekilleştirme (editör kararı, 9 Aralık 2026): aynı eksik için hem editor_correction hem
                # recommendation_outcome varsa ve "draft-" kopyası varsa tek onaylı kayıttır.
                ck = approval_key(key)
                if ck in approved_seen:
                    continue
                approved_seen.add(ck)
            counts[st] += 1
            if st in ("doğrulandı", "editör onaylı"):
                unique_verified.add(("k", approval_key(key)) if st == "editör onaylı" else ("k", kind, key))
            body = hashlib.sha256(json.dumps({k: v for k, v in p.items() if k not in ("verification", "review_status")},
                                             sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            seen.setdefault((kind, body), []).append(key)
        dup_total = len(rows)
        dup_count = sum(len(v) - 1 for v in seen.values())
        by_table["knowledge_entries"] = counts
    # Kayıt tanımı (docs/KAYIT_TANIMI.md, editör kararı 9 Aralık 2026): bilimsel yayın ve teknoloji yalnız kalıcı bağlantısı ve
    # tam künyesi olan kayıttır; kalanı "eksik künye" diye ayrı raporlanır, sayılmaz.
    from app import kayit
    ks = kayit.kunye_sayimi(db, names)
    m["scientific_publications"] = ks["research"]["sayılan"]
    m["technology_records"] = ks["technology"]["sayılan"]
    m["scientific_publications_eksik_kunye"] = ks["research"]["eksik künye"]
    m["technology_records_eksik_kunye"] = ks["technology"]["eksik künye"]
    m["eksik_kunye_nedenleri"] = {"research": ks["research"]["eksik nedenleri"], "technology": ks["technology"]["eksik nedenleri"]}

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
        historical, forecast, turkey = set(), set(), set()
        for source, product, label, period, unit, region, st, item in rows:
            if st in ("reddedildi", "eski ayrıştırma"):
                continue  # denetimde yanlış bulunan ya da yeniden ayrıştırmada yerine yenisi gelen maliyet adayı sayılmaz
            st = "editör onaylı" if st in ("onaylı", "editör onaylı") else "aday"
            counts[st] += 1
            if st == "editör onaylı":
                unique_verified.add(("c", source, product, label, period, unit))
            numeric_total += 1
            numeric_ok += 1 if (unit and _year(period)) else 0
            y = _year(period)
            if item in NOT_COST or not product or product == "belirlenmedi":
                pass  # fiyat, verim, destek, endeks maliyet sayılmaz
            elif FORECAST_PERIOD.match(str(period or "")):
                forecast.add(product)  # tahmin: gözlenmiş maliyet değil
            elif y and y >= today.year - 1:  # yalnız güncel dönem (mevcut kural)
                products.add(product)
                by_state[st].add(product)
                if _turkey_cost(region, source):
                    turkey.add(product)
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
        m["cost_products_turkey"] = len(turkey)
        m["cost_products_forecast_only"] = len(forecast - products - historical)
    else:
        m["cost_products"] = m["cost_provinces"] = 0
        m["cost_products_candidate"] = m["cost_products_approved"] = m["cost_products_historical"] = 0
        m["cost_products_turkey"] = m["cost_products_forecast_only"] = 0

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
    from app.official_tables import medas_view
    if medas_view(db):  # tablo kardeş tuik.duckdb'de (10 Aralık 2026)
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
    # Mükerrer oranı: yeni anahtar (kaynak + il + ürün/tür + dönem + gösterge) ile bütün kayıt tablolarında; mükerrer ÷ gelen satır.
    # Eski ölçü (yalnız knowledge_entries, tür + içerik özeti) süreklilik için ayrı adla durur.
    ks_dup = kayit.summarize(db, names)
    m["duplicate_rate"] = ks_dup["mükerrer_oranı"]
    m["duplicate_rate_eski_yontem"] = round(100 * dup_count / dup_total, 2) if dup_total else 0.0
    m["duplicate_detail"] = {k: ks_dup[k] for k in ("satır", "tekil", "mükerrer", "çelişkili_anahtar", "çelişkiler", "tablo_bazında")}
    m["livestock_records"] = ks_dup["hayvancılık_kaydı"]
    # Yem besin değeri (makale tablolarından birebir; aday, doğrulanmış sayılmaz): kayıt, çeşit ve kaynak sayısı ayrı.
    m["feed_nutrient_records"], m["feed_items"], m["feed_sources"] = 0, 0, 0
    if "knowledge_entries" in names:
        feed = db.execute("SELECT count(DISTINCT key), count(DISTINCT json_extract_string(payload, '$.feed')), "
                          "count(DISTINCT json_extract_string(payload, '$.citation')) FROM knowledge_entries "
                          "WHERE kind = 'feed_nutrient'").fetchone()
        m["feed_nutrient_records"], m["feed_items"], m["feed_sources"] = (int(x or 0) for x in feed)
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
    m["a1_consistent_records"] = None  # 5.000 hedefinin ölçüsü (editör kararı, 22 Aralık 2026)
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


def cozulen_sorun(archive):
    """Denetimden geçmiş neden–çözüm–proje yazısı olan çiftçi sorunu sayısı (app/cozum_uretici.py). Yazılar sunucudadır;
    sayı, sunucu paketiyle gelen server-status.json dosyasından okunur. Dosya ya da alan yoksa None: ölçülmüyor."""
    try:
        durum = json.loads((Path(archive).parent / "server-status.json").read_text(encoding="utf-8"))
        return len(set(durum["cozum_uretici"]["cozulen"]))
    except (OSError, ValueError, KeyError, TypeError):
        return None


def panel_onaylari(archive, since=None):
    """Panelde onaylanan otomatik yazı sayısı (app/panel_besleme.py `onay_sayisi`; sunucu paketiyle gelir). since verilirse o günden bu yana."""
    try:
        gunler = json.loads((Path(archive).parent / "server-status.json").read_text(encoding="utf-8"))["panel_onay"]["gunler"]
        return sum(n for g, n in gunler.items() if since is None or g >= since)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return 0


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
    measured["metrics"]["solved_problems"] = cozulen_sorun(archive)
    # Haftalık onay iki yerden gelir: eski taslak issue'ları (measure) ve panelin onay kuyruğu.
    measured["metrics"]["b_approved_drafts_week"] = measured["metrics"].get("b_approved_drafts_week", 0) + panel_onaylari(
        archive, (today - timedelta(days=7)).isoformat())
    measured["metrics"]["panel_approved_articles"] = panel_onaylari(archive)
    rows = evaluate(measured, targets, today)
    growth = None
    if previous:
        pm = previous.get("metrics", {})
        growth = {k: measured["metrics"][k] - pm[k] for k in ("verified_records", "scientific_publications", "technology_records",
                                                               "active_sources", "cost_products") if isinstance(pm.get(k), (int, float))}
    return {"day": today.isoformat(), "status_counts": measured["status_counts"], "by_table": measured["by_table"],
            "metrics": measured["metrics"], "targets": rows, "growth_7d": growth,
            "not_measured": targets["not_measured"], "approval_pace": editor_approval_pace(db, today),
            "rule": "Asıl hedef çözülen çiftçi sorunudur. 5.000 kayıt hedefi resmî kaynakla eşleşen ve tutarlı kayıtla ölçülür; "
                    "'doğrulandı' ve 'editör onaylı' kayıtlar ayrı satırdadır, aday ve künye hiçbirine sayılmaz.",
            "publish_enabled": False}


def record(archive, out=None, today=None):
    import duckdb
    from app import consistency
    with consistency.archive_write_lock(archive):
        consistency.migrate_legacy(archive)
        today = today or datetime.now(timezone.utc).date()
        with open_archive_db(str(archive)) as db:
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
    return f"{lead} Kayıt sayısı (5.000 hedefinin ölçüsü; iki kaynaklı doğrulama değildir): {shown}"


def _kayit_lines(m):
    """Kayıt tanımı satırları (docs/KAYIT_TANIMI.md). Eski raporlarda bu alanlar yoksa satır yazılmaz."""
    d = m.get("duplicate_detail")
    if not d:
        return []
    out = [f"Kayıt tanımı (anahtar: kaynak + il + ürün/tür + dönem + gösterge): satır {d['satır']}, tekil kayıt {d['tekil']}, "
           f"mükerrer {d['mükerrer']} (oran %{m.get('duplicate_rate')}; eski ölçü %{m.get('duplicate_rate_eski_yontem')}); "
           f"çelişkili anahtar {d['çelişkili_anahtar']} (iki satır da saklanır, tek kayıt sayılır)"]
    out += [f"- mükerrer, {t}: {v['mükerrer']} / {v['satır']} (%{v['oran']}), çelişkili anahtar {v['çelişkili anahtar']}"
            for t, v in d["tablo_bazında"].items()]
    out += ["- çelişki örneği ({}): {} → değerler {}".format(c["tablo"], " | ".join(c["anahtar"]), c["değerler"] or "(tabloda)")
            for c in d["çelişkiler"][:5]]
    out.append(f"Eksik künye (sayılmaz): bilimsel yayın {m.get('scientific_publications_eksik_kunye', 0)}, teknoloji "
               f"{m.get('technology_records_eksik_kunye', 0)}; nedenler {m.get('eksik_kunye_nedenleri')}")
    out.append(f"Hayvancılık kaydı (tekil anahtar): {m.get('livestock_records', 0)}")
    out.append(f"Yem besin değeri kaydı (aday, makale tablolarından; doğrulanmış sayılmaz): {m.get('feed_nutrient_records', 0)} "
               f"({m.get('feed_items', 0)} yem, {m.get('feed_sources', 0)} kaynak)")
    return out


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
             f"{rep['metrics'].get('b_approved_drafts_week', 0)} (haftalık kalite hedefi 10–20 sağlam taslak; panel onayları dahil)",
             f"Panelde onaylanan yazı (tüm zamanlar; aşağıdaki 'editör onaylı' kayıt sayısına katılmaz): {rep['metrics'].get('panel_approved_articles', 0)}", "",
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
             f"{rep['metrics'].get('cost_products_historical', 0)}; güncel maliyeti Türkiye kaynaklı ürün: "
             f"{rep['metrics'].get('cost_products_turkey', 0)}; yalnız tahmin dönemi olan ürün (sayılmaz): "
             f"{rep['metrics'].get('cost_products_forecast_only', 0)} (fiyat, verim, destek ve endeks maliyet sayılmaz)",
             *_kayit_lines(rep["metrics"]), "",
             "| Hedef | Değer | Hedef (tarih) | Beklenen | Durum |", "|---|---|---|---|---|"]
    for r in rep["targets"]:
        lines.append(f"| {r['name']} | {r['value'] if r['value'] is not None else '—'} | {r.get('target', '—')} ({r.get('due', '—')}) | "
                     f"{r.get('expected_by_now', '—')} | {r['status']} |")
    lines += ["", "Ölçülmeyen hedefler:"] + [f"- {n['name']}: {n['reason']}" for n in rep["not_measured"]]
    if rep.get("approval_pace"):
        lines += [""] + render_pace(rep["approval_pace"])
    return "\n".join(lines) + "\n"



# ------------------------------------------------------------------ madde 10: aday kayıtların dürüst ölçümü
# Talimat (9 Aralık 2026) madde 10: raporda "aday" sayılan kayıtlar (ör. data dalı a991267: 9114) dört yönden
# denetlenir: köken, mükerrerlik, kaynağa erişim, içerik uyumu. Denetimden geçmeyen kayıt 5.000 hedefine eklenmez.
# Hazineye yazılmaz; sonuç JSON/Markdown dosyasıdır. Ağ denetimi isteğe bağlıdır (--network): robots.txt kapısı,
# alan adı başına bekleme, erişilemeyen ayrı sayılır ve geçti sayılmaz.
ENGINE_KINDS = {"source_reliability", "institutional_gap", "recommendation_outcome"}  # sistemin kendi ürettiği kayıt
CHECKS = ("köken", "mükerrerlik", "erişim", "içerik")
NOT_CHECKED = "denetlenmedi"
FAO_RE = re.compile(r"area=(\d+)\s+item=(\d+)\s+element=(\d+)\s+year=(\d{4})")


def _lowtr(text):
    import html
    import unicodedata
    t = unicodedata.normalize("NFKC", html.unescape(str(text or ""))).replace("İ", "i").replace("I", "ı").lower()
    return " ".join(re.sub(r"[^\w.,%]+", " ", t).split())


def _dec(v):
    from decimal import Decimal, InvalidOperation
    try:
        d = Decimal(str(v).strip())
    except (InvalidOperation, ValueError):
        return None
    return d.normalize() if d == d else None


def _num_key(v):
    d = _dec(v)
    return format(d, "f") if d is not None else str(v or "").strip()


def number_variants(v):
    """Değerin belgede geçebileceği yazımlar: 2457845, 2.457.845, 2,457,845; 7101.8, 7101,8, 7.101,8, 7,101.8."""
    d = _dec(v)
    if d is None:
        return set()
    s = format(d, "f")
    neg = "-" if s.startswith("-") else ""
    whole, _, frac = s.lstrip("-").partition(".")
    out = {whole + ("." + frac if frac else ""), whole + ("," + frac if frac else "")}
    if len(whole) > 3:
        grouped = f"{int(whole):,}"
        out.add(grouped.replace(",", ".") + ("," + frac if frac else ""))  # Türkçe yazım
        out.add(grouped + ("." + frac if frac else ""))  # İngilizce yazım
    return {neg + x for x in out}


def number_in_text(v, text):
    """Değer metinde ayrı bir sayı olarak geçiyor mu (7101.8 ↔ 7101,80; 12 ↛ 123)."""
    frac = "." in format(_dec(v), "f") if _dec(v) is not None else False
    for x in number_variants(v):
        if re.search(r"(?<![\d.,])" + re.escape(x) + (r"0*" if frac else "") + r"(?![\d]|[.,]\d)", text):
            return True
    return False


def title_in_text(title, text, share=0.8):
    t = re.sub(r"(\.\.\.|…)\s*$", "", str(title or "")).strip()
    words = [w for w in _lowtr(t).replace(".", " ").replace(",", " ").split() if len(w) >= 4]
    if not words:
        return False
    body = " " + _lowtr(text).replace(".", " ").replace(",", " ") + " "
    return sum((" " + w + " ") in body for w in words) / len(words) >= share


def candidates(db):
    """Raporda 'aday' sayılan kayıtların tam listesi: measure() ile aynı kurallar, aynı sayı."""
    names = _tables(db)
    out = []
    if "knowledge_entries" in names:
        for kind, key, payload, origin, sources in db.execute(
                "SELECT kind, key, payload, origin, sources FROM (SELECT *, row_number() OVER (PARTITION BY kind, key "
                "ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries) WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true' ORDER BY kind, key").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else (payload or {})
            if _status_of_knowledge(kind, origin, p) != "aday":
                continue
            src = json.loads(sources) if isinstance(sources, str) else (sources or [])
            url = next((u for u in src if str(u).startswith("http")), None)
            engine = kind in ENGINE_KINDS or origin == "system"
            title = p.get("title") or p.get("source")
            rec = {"table": "knowledge_entries", "id": f"{kind}|{key}", "type": kind, "url": url, "title": title,
                   "origin": "motor çıktısı" if engine else "dış kaynak",
                   "region": p.get("region") or p.get("location"), "subject": ", ".join(p.get("subjects") or [])}
            if kind == "research":
                rec["numbers"] = re.findall(r"\d{3,}(?:[.,]\d+)?", str(p.get("finding") or ""))
            rec["dedup"] = [("başlık", _lowtr(title))] if title and not engine else [
                ("içerik", kind, hashlib.sha256(json.dumps(p, sort_keys=True, ensure_ascii=False).encode()).hexdigest())]
            if url:
                rec["dedup"].append(("adres", url.split("#", 1)[0]))
            out.append(rec)
    if "indicator_verifications" in names:
        for metric, subject, region, period, source, value, locator in db.execute(
                "SELECT metric, subject, region, period, min(source), min(value), min(source_record) FROM indicator_verifications "
                "WHERE status <> 'doğrulandı' GROUP BY metric, subject, region, period, status ORDER BY ALL").fetchall():
            out.append({"table": "indicator_verifications", "id": f"{metric}|{subject}|{region}|{period}", "type": "sayı",
                        "url": source, "value": value, "period": period, "locator": locator, "origin": "dış kaynak",
                        "region": region, "subject": subject, "metric": metric,
                        "dedup": [("kayıt", *kayit_anahtari(source, region, subject, period, metric))]})
    if "indicator_observations" in names:
        for identity, payload in db.execute("SELECT identity, payload FROM indicator_observations ORDER BY identity").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else (payload or {})
            out.append({"table": "indicator_observations", "id": identity, "type": "sayı", "url": p.get("source"),
                        "value": p.get("value"), "unit": p.get("unit"), "period": p.get("period"),
                        "locator": p.get("source_record"), "origin": "dış kaynak",
                        "region": p.get("region"), "subject": p.get("subject"), "metric": p.get("metric"),
                        "dedup": [("kayıt", *kayit_anahtari(p.get("source"), p.get("region"), p.get("subject"), p.get("period"),
                                                           p.get("metric")))]})
    if "cost_observations" in names:
        for source, product, label, period, unit, region, st, item, value, locator in db.execute(
                "SELECT source, product, label, period, unit, region, status, item, min(value), min(record) FROM cost_observations "
                "GROUP BY source, product, label, period, unit, region, status, item ORDER BY ALL").fetchall():
            if st in ("reddedildi", "eski ayrıştırma") or st in ("onaylı", "editör onaylı"):
                continue
            out.append({"table": "cost_observations", "id": f"{source}|{product}|{label}|{period}|{unit}|{region}|{item}",
                        "type": "sayı", "url": source, "value": value, "unit": unit, "period": period, "label": label,
                        "locator": locator, "origin": "dış kaynak", "region": region, "subject": product, "item": item,
                        "institution": db.execute("SELECT min(institution) FROM cost_observations WHERE source = ?",
                                                  [source]).fetchone()[0],
                        "method": (db.execute("SELECT min(method) FROM cost_observations WHERE source = ?", [source]).fetchone()[0]
                                   if "method" in _columns(db, "cost_observations") else None),
                        "dedup": [("kayıt", *kayit_anahtari(source, region, product, period, f"{item}|{label}"))]})
    if "turkey_candidates" in names:
        for gap_id, url, title in db.execute("SELECT gap_id, url, title FROM turkey_candidates ORDER BY gap_id, url").fetchall():
            out.append({"table": "turkey_candidates", "id": f"{gap_id}|{url}", "type": "arama sonucu", "url": url,
                        "title": title, "origin": "dış kaynak", "dedup": [("adres", url.split("#", 1)[0])]})
    return out


def audit_offline(cands):
    """Köken (ağsız): motor çıktısı bağımsız kanıt değildir, 'geçti' sayılmaz."""
    for c in cands:
        c["checks"] = {k: NOT_CHECKED for k in CHECKS}
        c["checks"]["köken"] = "geçti" if c["origin"] == "dış kaynak" else "kaldı: motor çıktısı (bağımsızlık eklemez)"
    return cands


def kayit_deger(v):
    from app import kayit
    return kayit.value_key(v)


def kayit_anahtari(kaynak, il, urun, donem, gosterge):
    from app import kayit
    return kayit.anahtar(kaynak, il, urun, donem, gosterge)


def audit_duplicates(cands):
    """Mükerrerlik (kayıt tanımı, editör kararı 9 Aralık 2026). Sayısal kayıtta anahtar kaynak + il + ürün/tür + dönem + gösterge;
    değer ve birim anahtarın parçası değildir. Aynı anahtar, aynı değer: mükerrer. Aynı anahtar, farklı değer: iki satır da
    saklanır, "çelişkili" işaretlenir ve tek kayıt sayılır (temsilci geçer, öteki kalır; `çelişki` alanı ikisinde de dolu).
    Haber, yayın ve arama sonucunda eski anahtarlar (başlık, adres, içerik özeti) değişmedi.
    Grubun temsilcisi önce dış kaynaklı, sonra erişim ve içerik denetiminden geçmiş kayıttır. Ağ denetiminden SONRA çağrılır."""
    def rank(c):
        return (c["origin"] != "dış kaynak", not _passed(c["checks"]["erişim"]), not _passed(c["checks"]["içerik"]),
                c["table"], c["id"])
    seen, first_value, first_cand = {}, {}, {}
    for c in sorted(cands, key=rank):
        first, conflict_key = None, None
        for k in map(tuple, c["dedup"]):
            if k in seen:
                first = seen[k]
                if k[0] == "kayıt" and first_value[k] != kayit_deger(c.get("value")):
                    conflict_key = k
                break
        label = f"{c['table']}:{c['id'][:80]}"
        if first is None:
            c["checks"]["mükerrerlik"] = "geçti"
        elif conflict_key:
            c["checks"]["mükerrerlik"] = f"kaldı: mükerrer, çelişkili ({first})"
            c["çelişki"] = list(conflict_key)
            first_cand[conflict_key]["çelişki"] = list(conflict_key)
        else:
            c["checks"]["mükerrerlik"] = f"kaldı: mükerrer ({first})"
        for k in map(tuple, c["dedup"]):
            seen.setdefault(k, label)
            if k[0] == "kayıt":
                first_value.setdefault(k, kayit_deger(c.get("value")))
                first_cand.setdefault(k, c)
    return cands


def conflict_list(cands):
    """Çelişkili kayıtlar: aynı anahtar, farklı değer. Her grupta temsilci ve çelişen satırlar, değer ve birimle."""
    groups = {}
    for c in cands:
        if c.get("çelişki"):
            groups.setdefault(tuple(c["çelişki"]), []).append(
                {"tablo": c["table"], "id": c["id"], "değer": c.get("value"), "birim": c.get("unit"), "adres": c.get("url"),
                 "temsilci": c["checks"]["mükerrerlik"] == "geçti"})
    return [{"anahtar": list(k), "satırlar": sorted(v, key=lambda r: (not r["temsilci"], r["tablo"], r["id"]))}
            for k, v in sorted(groups.items())]


def _faostat_index(raw_zip, wanted):
    """FAOSTAT toplu dosyasından yalnız istenen (alan, ürün, öğe, yıl) değerleri."""
    import csv
    import io
    import zipfile
    out = {}
    with zipfile.ZipFile(io.BytesIO(raw_zip)) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv") and "All_Data" in n)
        with z.open(name) as f:
            for row in csv.DictReader(io.TextIOWrapper(f, encoding="latin-1")):
                k = (row.get("Area Code"), row.get("Item Code"), row.get("Element Code"), row.get("Year"))
                if k in wanted:
                    out[k] = row.get("Value")
    return out


def _text_of(url, body, content_type=""):
    if body[:5] == b"%PDF-" or url.lower().split("?")[0].endswith(".pdf"):
        import shutil
        import subprocess
        import tempfile
        if not shutil.which("pdftotext"):
            return None
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(body)
            f.flush()
            r = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", errors="replace")
    text = body.decode("utf-8", errors="replace")
    if "html" in content_type.lower() or text.lstrip()[:200].lower().startswith(("<!doctype", "<html")):
        text = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", text)
        text = re.sub(r"(?s)<[^>]+>", " ", text)
    return text


def match_content(c, text, faostat=None):
    """İçerik uyumu: kaynak gerçekten bunu söylüyor mu? Yöntem her sonuca yazılır."""
    if c["origin"] != "dış kaynak":
        return "uygulanmaz: motor çıktısı"
    loc = str(c.get("locator") or "")
    m = FAO_RE.search(loc)
    if m and faostat is not None:
        got = faostat.get(m.groups())
        if got is None:
            return "kaldı: FAOSTAT toplu dosyasında satır yok"
        return "geçti: FAOSTAT toplu dosyasında aynı değer" if _dec(got) == _dec(c["value"]) else \
            f"kaldı: FAOSTAT toplu dosyasında değer {got}"
    if text is None:
        return "denetlenemedi: metin çıkarılamadı"
    if c["type"] == "sayı":
        if "veriportali.tuik.gov.tr/tr/statistical-themes" in str(c.get("url")):
            return "denetlenemedi: dinamik portal; ham tablo depoda yok (yalnız SHA ve satır atfı)"
        if c["url"].lower().split("?")[0].endswith(".csv"):
            import csv
            want = _dec(c["value"])
            rows = [r for r in csv.reader(text.splitlines()) if any(_dec(x) == want for x in r if x.strip())]
            if not rows:
                return "kaldı: değer kaynakta bulunamadı"
            if c.get("period") and not any(str(c["period"]) in [x.strip() for x in r] for r in rows):
                return "kaldı: değer var ama aynı satırda dönem yok"
            return "geçti: CSV satırında dönem ve değer"
        if not number_in_text(c["value"], text):
            return "kaldı: değer kaynakta bulunamadı"
        return "geçti: değer belgede geçiyor (etiket/satır eşleşmesi editörde)"
    if c["type"] == "research":
        nums = c.get("numbers") or []
        if not nums:
            return "denetlenemedi: bulguda sayı yok"
        return "geçti: bulgudaki sayılar belgede" if all(number_in_text(n.replace(",", "."), text) for n in nums) else \
            "kaldı: bulgudaki sayılar belgede bulunamadı"
    return "geçti: başlık sayfada" if title_in_text(c.get("title"), text) else "kaldı: başlık sayfada bulunamadı"


def _default_fetch(url, timeout=20, limit=40_000_000):
    """(durum, gövde, içerik türü). TLS doğrulaması açık (app/tls.py)."""
    import urllib.error
    import urllib.request

    from app import tls
    from app.open_data import AGENT
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with tls.urlopen(req, timeout) as r:
            return r.status, r.read(limit), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""
    except Exception as e:  # noqa: BLE001 — erişilemedi olarak sayılır
        return None, str(e)[:200].encode(), ""


def audit_network(cands, fetch=None, delay=1.5, cache=None, max_urls=None, workers=8, log=print):
    """Kaynağa erişim ve içerik uyumu. robots.txt izin vermezse 'robots izin vermedi', istek başarısızsa 'erişilemedi'
    (ikisi de geçti sayılmaz). Alan adı başına istekler arasında `delay` saniye beklenir. `cache` (JSON dosyası) adres
    başına sonucu tutar; çalışma kesilirse kaldığı yerden sürer. `max_urls` verilirse yalnız o kadar yeni adres
    denetlenir, kalanlar 'denetlenmedi' kalır (örneklem değil; tam liste için sınırsız çalıştırılır)."""
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor

    from app import robots_gate
    from app.open_data import AGENT, FAO_BULK
    fetch = fetch or _default_fetch
    store = json.loads(Path(cache).read_text(encoding="utf-8")) if cache and Path(cache).exists() else {}
    lock = threading.Lock()

    def robots_fetch(u):
        code, body, _ = fetch(u)
        if code != 200:
            e = OSError(f"HTTP {code}")
            e.code = code
            raise e
        return body

    def key_url(c):
        return FAO_BULK if FAO_RE.search(str(c.get("locator") or "")) else str(c.get("url") or "").split("#", 1)[0]

    by_url = {}
    for c in cands:
        if c["origin"] != "dış kaynak" or not c.get("url"):
            why = "uygulanmaz: motor çıktısı" if c["origin"] != "dış kaynak" else "kaldı: kaynak adresi yok"
            c["checks"]["erişim"] = c["checks"]["içerik"] = why
            continue
        by_url.setdefault(key_url(c), []).append(c)
    todo = [u for u in by_url if u not in store]
    if max_urls is not None:
        todo = todo[:max_urls]
    hosts = {}
    for u in todo:
        hosts.setdefault(urllib.parse.urlsplit(u).hostname or "", []).append(u)
    log(f"AUDIT ağ: {len(by_url)} adres, önbellekte {len(by_url) - len([u for u in by_url if u not in store])}, "
        f"bu çalışmada {len(todo)} ({len(hosts)} alan adı)")

    def one(u):
        rules = robots_gate.rules_for(u, robots_fetch)
        if not rules.can_fetch(AGENT, u):
            return {"erişim": "robots izin vermedi", "reason": rules.reason}
        code, body, ctype = fetch(u)
        if code != 200 or not body:
            return {"erişim": "erişilemedi", "code": code}
        res = {"erişim": "erişildi", "code": code, "sha256": hashlib.sha256(body).hexdigest(), "content": {}}
        group = by_url[u]
        if u == FAO_BULK:
            wanted = {FAO_RE.search(str(c["locator"])).groups() for c in group}
            index = _faostat_index(body, wanted)
            for c in group:
                res["content"][c["id"]] = match_content(c, None, faostat=index)
        else:
            text = _text_of(u, body, ctype)
            for c in group:
                res["content"][c["id"]] = match_content(c, text)
        return res

    def host_worker(urls):
        for i, u in enumerate(urls):
            if i:
                time.sleep(delay)
            try:
                res = one(u)
            except Exception as e:  # noqa: BLE001 — tek adres denetimi durdurmaz
                res = {"erişim": "erişilemedi", "code": None, "error": str(e)[:160]}
            res["checked"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            with lock:
                store[u] = res
                if cache and len(store) % 50 == 0:
                    Path(cache).write_text(json.dumps(store, ensure_ascii=False), encoding="utf-8")

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        list(ex.map(host_worker, hosts.values()))
    if cache:
        Path(cache).write_text(json.dumps(store, ensure_ascii=False), encoding="utf-8")
    for u, group in by_url.items():
        res = store.get(u)
        for c in group:
            if not res:
                continue
            if res["erişim"] == "robots izin vermedi":  # robots aşılmaz; kayıt kusurlu değil, denetlenemedi
                c["checks"]["erişim"] = "denetlenemedi: robots.txt izin vermedi"
                c["robots_nedeni"] = res.get("reason")
            else:
                c["checks"]["erişim"] = "geçti" if res["erişim"] == "erişildi" else f"kaldı: {res['erişim']}"
            c["checks"]["içerik"] = (res.get("content", {}).get(c["id"]) or "denetlenmedi: önbellekte sonuç yok") \
                if res["erişim"] == "erişildi" else ("denetlenemedi: robots.txt izin vermedi"
                                                     if res["erişim"] == "robots izin vermedi"
                                                     else "denetlenemedi: kaynağa erişilemedi")
    return cands


def _passed(v):
    return str(v).startswith("geçti")


def audit_summary(cands):
    """Geçen, kalan ve kalma nedenleri. Bir kayıt dört denetimin hepsinden geçerse 'geçti' sayılır;
    'denetlenmedi' ve 'denetlenemedi' geçti sayılmaz."""
    by_check = {k: {} for k in CHECKS}
    by_table, first_fail = {}, {}
    passed = 0
    for c in cands:
        ok = all(_passed(c["checks"][k]) for k in CHECKS)
        passed += ok
        t = by_table.setdefault(c["table"], {"toplam": 0, "geçti": 0})
        t["toplam"] += 1
        t["geçti"] += ok
        for k in CHECKS:
            label = re.sub(r"\s*\(.*\)$", "", str(c["checks"][k])) if str(c["checks"][k]).startswith("kaldı: mükerrer") \
                else str(c["checks"][k])
            by_check[k][label] = by_check[k].get(label, 0) + 1
        if not ok:
            k = next(k for k in CHECKS if not _passed(c["checks"][k]))
            reason = f"{k}: " + re.sub(r"\s*\(.*\)$", "", str(c["checks"][k]))
            first_fail[reason] = first_fail.get(reason, 0) + 1
    return {"toplam": len(cands), "geçti": passed, "kaldı": len(cands) - passed,
            "ilk_kalma_nedeni": dict(sorted(first_fail.items(), key=lambda x: -x[1])),
            "denetim_bazında": {k: dict(sorted(v.items(), key=lambda x: -x[1])) for k, v in by_check.items()},
            "tablo_bazında": by_table}



# ------------------------------------------------------------------ ilkelerle güncellenen sayım (editör, 9 Aralık 2026)
# 1) 5.000 hedefi: yalnız Türkiye kapsamlı, kaynağıyla doğrulanmış SAYISAL kayıt. Haber başlığı sayılmaz (sinyal);
#    ABD maliyet satırları ve Türkiye dışı FAOSTAT satırları "dünya karşılaştırması" olarak ayrı raporlanır.
# 2) 300 hedefi: katı G3; USDA FAS ataşe tahmini öngörüdür, bağımsız doğrulama değildir.
# 3) 700 hedefi: don K2 adayları toplu sayılmaz; yalnız #205'te editörün ilk satırı "k2-kabul:" olan kararıyla
#    kabul ettikleri ayrı satırda gösterilir.
# 4) TÜİK portal kayıtları: depodaki config/official_tables.json (ham tablonun SHA-256'sı ve satır atfıyla) ile
#    karşılaştırılır.
# 5) robots.txt izin vermeyenler "denetlenemedi"; Bilgi Eksiklikleri Atlası tohumu olarak listelenir.
SIGNAL_TYPES = {"development", "arama sonucu"}
NUMERIC_TABLES = {"indicator_observations", "indicator_verifications", "cost_observations"}
TR_REGIONS = ("türkiye", "turkey")
TR_GEO_WORDS = ("türkiye", "çukurova", "adana", "mersin", "hatay", "osmaniye", "akdeniz bölgesi")
TR_PROVINCE_IN_LABEL = re.compile(r"\b(TÜRKİYE|Türkiye|MARMARA|EGE|İÇ ANADOLU|AKDENİZ|KARADENİZ|DOĞU ANADOLU|"
                                  r"GÜNEYDOĞU ANADOLU)\b")
CHAIN_CLIMATE = "iklim→verim→üretim maliyeti"
CHAIN_LIVESTOCK = "hayvancılık→yem→bitkisel üretim→kârlılık"
CHAIN_TECH = "teknoloji→girdi tasarrufu→ekonomik fizibilite"
CHAIN_SCIENCE = "bilimsel kanıt→kök neden→uygulanabilir çözüm"
LIVESTOCK_SUBJECTS = {"milk", "dairy", "cattle", "poultry", "sheep", "goat", "egg", "broiler"}
FEED_WORDS = ("yem", "feed", "saman", "yonca", "silaj")
COST_WORDS = ("maliyet", "masraf", "cost")
OFFICIAL_TABLES = ROOT / "config" / "official_tables.json"


def primary_document(c):
    """Maliyet kaydı birincil belgeden mi? Kaydın kendi yöntem alanı 'resmî değil' ya da 'haber aktarımı' diyorsa
    birincil belge değildir (ör. Bloomberg HT haberinde aktarılan Adana Çiftçiler Birliği hesabı)."""
    m = _lowtr(c.get("method"))
    if "resmî değil" in m or "haber aktarımı" in m or "resmi değil" in m:
        return False, "yöntem alanı: birlik/oda hesabı, resmî değil / haber aktarımı"
    return True, ""


def turkey_scope(c):
    """Kaydın coğrafi kapsamı: 'Türkiye', 'dünya' ya da 'belirlenmedi'. Yalnız kayıtta YAZILI alanlara bakılır."""
    region = _lowtr(c.get("region"))
    if region in TR_REGIONS or "(il)" in str(c.get("region") or "").lower():  # ör. "Adana (il)"
        return "Türkiye", "bölge alanı"
    if c.get("type") == "research" and any(w in region for w in TR_GEO_WORDS):
        return "Türkiye", "konum alanı"
    if region and region not in ("belirtilmedi", "makaledeki bölge"):
        return "dünya", f"bölge alanı: {c.get('region')}"
    if c.get("table") == "cost_observations":
        if not primary_document(c)[0]:
            return "Türkiye" if "bloomberght" in str(c.get("url")) and "Adana" in str(c.get("region")) else "belirlenmedi", \
                "birincil belge değil"
        if str(c.get("institution") or "").startswith("DergiPark"):
            # editör kararı (9 Aralık 2026, #209): kaynağı belli olan DergiPark hakemli makale maliyet satırları
            # Türkiye kapsamlı sayılır; dökümde ayrı satır olarak görünür kalır.
            return "Türkiye", "editör kararı: DergiPark (hakemli makale), kaynağı belli"
        if "ulusalsutkonseyi" in str(c.get("url")) or TR_PROVINCE_IN_LABEL.search(str(c.get("label") or "")):
            # USK Türkiye ulusal süt konseyidir; etiketinde bölge adı (MARMARA, TÜRKİYE ORTALAMASI...) yazıyor
            return "Türkiye", "etiket/kurum (USK ya da bölge adı)"
    return "belirlenmedi", "bölge alanı boş ya da 'belirtilmedi'"


def _official_index(path=None):
    path = Path(path or OFFICIAL_TABLES)
    if not path.exists():
        return {}, {}
    data = json.loads(path.read_text(encoding="utf-8"))
    files = {f["sheet"]: f for f in data.get("files", [])}
    idx = {}
    for o in data.get("observations", []):
        idx.setdefault((o.get("metric"), o.get("subject"), str(o.get("period"))), []).append(o)
    return idx, files


def check_official_tables(cands, path=None):
    """TÜİK veri portalından editörün indirdiği tablolardan çıkarılmış depo gözlemleri (config/official_tables.json):
    aynı ölçü, ürün, dönem, birim ve değer varsa içerik uyumu 'geçti' yazılır, ham dosyanın SHA-256'sı eklenir."""
    idx, files = _official_index(path)
    for c in cands:
        if "veriportali.tuik.gov.tr/tr/statistical-themes" not in str(c.get("url")):
            continue
        sheet = re.match(r"(TD [0-9._]+)", str(c.get("locator") or ""))
        hits = idx.get((c.get("metric"), c.get("subject"), str(c.get("period"))), [])
        same = [o for o in hits if o.get("unit") == c.get("unit") and _dec(o.get("value")) == _dec(c.get("value"))
                and (not sheet or o.get("source_record", "").startswith(sheet.group(1)))]
        if same:
            sha = files.get(sheet.group(1), {}).get("sha256", "") if sheet else ""
            c["checks"]["içerik"] = f"geçti: depodaki TÜİK tablo gözlemiyle aynı değer (ham dosya SHA-256 {sha[:12]})"
            c["official_sha256"] = sha
        elif hits:
            c["checks"]["içerik"] = "kaldı: depodaki TÜİK tablo gözleminde değer farklı"
        else:
            c["checks"]["içerik"] = "denetlenemedi: depodaki TÜİK tablo gözlemlerinde satır yok"
    return cands


def problem_chain(c):
    """'Türkiye sorununa katkı': kaydın hizmet ettiği zincir. Yalnız kayıtta yazılı ölçü/kalem/türden çıkarılır;
    çıkarılamazsa 'belirlenmedi'."""
    text = _lowtr(" ".join(str(c.get(k) or "") for k in ("label", "item", "subject", "metric", "title")))
    subject = _lowtr(c.get("subject"))
    if c.get("type") == "research":
        return CHAIN_SCIENCE
    if c.get("item") == "feed" or any(w in text for w in FEED_WORDS) or subject in LIVESTOCK_SUBJECTS \
            or c.get("metric") == "milk_yield":
        return CHAIN_LIVESTOCK
    if c.get("table") == "cost_observations" and any(w in text for w in COST_WORDS):
        return CHAIN_CLIMATE
    if c.get("metric") in ("crop_yield", "crop_production", "sown_area", "harvested_area"):
        return CHAIN_CLIMATE
    return "belirlenmedi"


def source_group(c):
    """Sayılan kaydın kaynak grubu (dökümde ayrı satır)."""
    url = str(c.get("url") or "")
    if c.get("table") == "knowledge_entries":
        return "araştırma künyesi"
    if "fao.org" in url:
        return "FAOSTAT (Türkiye)"
    if "veriportali.tuik.gov.tr" in url:
        return "TÜİK portalı"
    if "ulusalsutkonseyi" in url:
        return "USK (Ulusal Süt Konseyi)"
    if str(c.get("institution") or "").startswith("DergiPark"):
        return "DergiPark makale maliyeti (editör kararı)"
    return "diğer"


def counting(cands):
    """İlkelerle güncellenen sayım. Dört denetimin hepsinden geçen kayıtlar sınıflanır:
    - 5.000 hedefi (sayılan): Türkiye kapsamlı + sayısal + kaynakla doğrulanmış;
    - sinyal: haber başlığı, arama sonucu (sayılmaz);
    - dünya karşılaştırması: Türkiye dışı sayısal kayıt (sayılmaz, ayrı);
    - kapsam belirlenmedi / sayısal değil: sayılmaz, ayrı."""
    out = {"sayılan (5.000 hedefi: Türkiye, sayısal, kaynakla doğrulanmış)": 0, "sinyal (haber/arama sonucu)": 0,
           "dünya karşılaştırması": 0, "kapsam belirlenmedi": 0, "birincil belge değil (haber aktarımı; sayılmaz)": 0, "sayısal değil (künye vb.)": 0,
           "dört denetimi geçmeyen": 0}
    chains, detail, groups = {}, {}, {}
    for c in cands:
        ok = all(_passed(c["checks"][k]) for k in CHECKS)
        scope, why = turkey_scope(c)
        c["kapsam"], c["kapsam_dayanağı"] = scope, why
        if not ok:
            c["sayım_sınıfı"] = "dört denetimi geçmeyen"
        elif c.get("type") in SIGNAL_TYPES:
            c["sayım_sınıfı"] = "sinyal (haber/arama sonucu)"
        elif c["table"] in NUMERIC_TABLES or c.get("type") == "research":
            if c["table"] == "cost_observations" and not primary_document(c)[0]:
                c["sayım_sınıfı"] = "birincil belge değil (haber aktarımı; sayılmaz)"
            elif scope == "Türkiye":
                c["sayım_sınıfı"] = "sayılan (5.000 hedefi: Türkiye, sayısal, kaynakla doğrulanmış)"
                c["turkiye_sorununa_katki"] = problem_chain(c)
                chains[c["turkiye_sorununa_katki"]] = chains.get(c["turkiye_sorununa_katki"], 0) + 1
                g = source_group(c)
                groups[g] = groups.get(g, 0) + 1
            elif scope == "dünya":
                c["sayım_sınıfı"] = "dünya karşılaştırması"
            else:
                c["sayım_sınıfı"] = "kapsam belirlenmedi"
        else:
            c["sayım_sınıfı"] = "sayısal değil (künye vb.)"
        out[c["sayım_sınıfı"]] += 1
        key = (c["sayım_sınıfı"], c["table"], c.get("type") if c["table"] == "knowledge_entries" else "")
        detail[key] = detail.get(key, 0) + 1
    out["_dağılım"] = {" | ".join(k): v for k, v in sorted(detail.items(), key=lambda x: -x[1])}
    out["Türkiye sorununa katkı (sayılanlar)"] = dict(sorted(chains.items(), key=lambda x: -x[1]))
    out["sayılanlar, kaynak grubuna göre"] = dict(sorted(groups.items(), key=lambda x: -x[1]))
    return out


def gap_entries(cands):
    """Bilgi Eksiklikleri Atlası tohumu: robots.txt izin vermediği için denetlenemeyen kayıtlar. Aşılmaz; yol:
    resmî yol / elle indirme. TEPGE (arastirma.tarimorman.gov.tr) önce."""
    gaps = {}
    for c in cands:
        if not str(c["checks"]["erişim"]).startswith("denetlenemedi: robots.txt"):
            continue
        host = urllib.parse.urlsplit(str(c.get("url") or "")).hostname or ""
        g = gaps.setdefault(host, {"alan_adı": host, "kayıt": 0, "neden": c.get("robots_nedeni"), "adresler": set(),
                                   "tablolar": {}})
        g["kayıt"] += 1
        g["adresler"].add(str(c.get("url")))
        g["tablolar"][c["table"]] = g["tablolar"].get(c["table"], 0) + 1
    rows = []
    for g in gaps.values():
        tepge = "arastirma.tarimorman.gov.tr" in g["alan_adı"] or g["alan_adı"].endswith("tarimorman.gov.tr")
        rows.append({"alan_adı": g["alan_adı"], "kayıt": g["kayıt"], "adres": len(g["adresler"]),
                     "robots_nedeni": g["neden"], "tablolar": g["tablolar"],
                     "aranan_bilgi": "kaynağın kendisindeki değer (içerik uyumu)",
                     "durum": "denetlenemedi: robots.txt izin vermedi",
                     "izlenecek_yol": ("TEPGE/Bakanlık: resmî yol (bilgi edinme ya da kurumsal paylaşım) / elle indirme"
                                       if tepge else "resmî yol / elle indirme"),
                     "öncelik": 1 if tepge else 2})
    return sorted(rows, key=lambda r: (r["öncelik"], -r["kayıt"], r["alan_adı"]))


def frost_k2_accepted(comments):
    """#205'teki editör kararları: yorumun İLK satırı 'k2-kabul:' ya da 'k2-ret:' ile başlar.
    Dönen: kabul edilen grup kimlikleri ve anahtarlar (ret edilenler çıkarılır)."""
    accepted, rejected = set(), set()
    for body in comments:
        first = (body or "").strip().splitlines()[0].strip() if (body or "").strip() else ""
        m = re.match(r"^(k2-kabul|k2-ret):\s*`?([^`\s]+)`?", first)
        if not m:
            continue
        (accepted if m.group(1) == "k2-kabul" else rejected).add(m.group(2))
    return sorted(accepted - rejected), sorted(rejected)


def strict_g3(db, exclude_forecast=True):
    """Katı G3 (#204, app/cause_evidence.assess ile aynı kural): aynı ölçünün en az iki bağımsız K1'i; verinin kendi
    kökeni (Türkiye için TÜİK), öngörü ve haber sayılmaz. Çapraz doğrulama kayıtlarına uygulanır.
    Editör kararı (9 Aralık 2026): USDA FAS ataşe tahmini öngörüdür, bağımsız doğrulama değildir."""
    out = {"doğrulandı (A2, eski kural)": 0, "katı G3": 0, "K1 kökeni tek kalan": 0, "köken dağılımı": {}}
    if "cross_verifications" not in _tables(db):
        return out
    for st, origins, region in db.execute("SELECT status, origins, region FROM cross_verifications").fetchall():
        if st != "doğrulandı":
            continue
        o = json.loads(origins) if isinstance(origins, str) else (origins or [])
        out["doğrulandı (A2, eski kural)"] += 1
        own = "TÜİK" if _lowtr(region).startswith(("türkiye", "turkey")) else None  # verinin kendi kökeni
        k1 = {x for x in o if x != own and "öngörü" not in x.lower()
              and not (exclude_forecast and x.startswith("USDA FAS"))}
        out["katı G3" if len(k1) >= 2 else "K1 kökeni tek kalan"] += 1
        key = " + ".join(sorted(o))
        out["köken dağılımı"][key] = out["köken dağılımı"].get(key, 0) + 1
    return out


def g3_analysis(db):
    """Katı G3'ü DEĞİŞTİRMEZ; yalnız 'doğrulandı' (A2) kayıtların katı G3'te hangi koşulda takıldığını ve iki ara kural
    önerisinin sayısını hesaplar (editör onayı bekliyor).

    Katı G3 koşulları (#204 `cause_evidence.assess`; USDA FAS'ın öngörü sayılması 9 Aralık 2026 editör kararı):
      K-a: verinin kendi kökeni (Türkiye için TÜİK) bağımsız K1 sayılmaz;
      K-b: öngörü/tahmin (USDA FAS ataşe tahmini) K1 sayılmaz;
      K-c: aynı kökenin yeniden yayımı (FAO, Eurostat: köken TÜİK) K3'tür, bağımsızlığa katkı vermez;
      K-d: G3 için farklı kökenden en az iki K1 gerekir.
    Ara kural önerileri (mevcut depo kurallarından; yeni eşik yok):
      A: mevcut A2 kuralı (config/cross_verify.json: farklı köken, tolerans içinde) G3'ten AYRI etiketle sayılır:
         'ulusal resmî istatistik + bağımsız tahminle tutarlı'. G3 sayısı 0 kalır.
      B: A + tamamlanmış dönem (hasat yılı bu yıldan önce) + sapma, depo genel toleransı (%1) içinde: yani tahmin
         kurumuna tanınan %5 gevşekliği kullanılmaz."""
    out = {"toplam (doğrulandı, A2)": 0, "katı G3": 0, "koşul başına takılan": {"K-a": 0, "K-b": 0, "K-c": 0, "K-d": 0},
           "yol bazında": {}, "tek koşul gevşetilirse": {"yalnız K-a gevşer": 0, "yalnız K-b gevşer": 0, "ikisi birden": 0},
           "öneri A (A2, G3'ten ayrı etiket)": 0, "öneri B (A + tamamlanmış dönem + genel tolerans)": 0}
    if "cross_verifications" not in _tables(db) or not {"publishers", "origins", "spread_pct"} <= _columns(db, "cross_verifications"):
        return out
    this_year = datetime.now(timezone.utc).year
    base = float(json.loads((ROOT / "config" / "cross_verify.json").read_text(encoding="utf-8"))["tolerance_pct"]["default"])
    for publishers, origins, region, period, spread in db.execute(
            "SELECT publishers, origins, region, period, spread_pct FROM cross_verifications WHERE status = 'doğrulandı'").fetchall():
        pub = json.loads(publishers) if isinstance(publishers, str) else (publishers or [])
        o = json.loads(origins) if isinstance(origins, str) else (origins or [])
        own = "TÜİK" if _lowtr(region).startswith(("türkiye", "turkey")) else None
        forecast = {x for x in o if x.startswith("USDA FAS") or "öngörü" in x.lower()}
        k1 = {x for x in o if x != own and x not in forecast}
        out["toplam (doğrulandı, A2)"] += 1
        fails = {"K-a": own in o, "K-b": bool(forecast), "K-c": any(x in ("fao.org", "europa.eu") for x in pub),
                 "K-d": len(k1) < 2}
        for k, v in fails.items():
            out["koşul başına takılan"][k] += v
        g = out["yol bazında"].setdefault(" + ".join(sorted(pub)), {"kayıt": 0, **{k: 0 for k in fails}})
        g["kayıt"] += 1
        for k, v in fails.items():
            g[k] += v
        out["katı G3"] += len(k1) >= 2
        out["tek koşul gevşetilirse"]["yalnız K-a gevşer"] += len(k1 | ({own} if own in o else set())) >= 2
        out["tek koşul gevşetilirse"]["yalnız K-b gevşer"] += len(k1 | forecast) >= 2
        out["tek koşul gevşetilirse"]["ikisi birden"] += len(k1 | forecast | ({own} if own in o else set())) >= 2
        out["öneri A (A2, G3'ten ayrı etiket)"] += 1
        completed = _year(period) is not None and _year(period) < this_year
        out["öneri B (A + tamamlanmış dönem + genel tolerans)"] += bool(completed and spread is not None and spread <= base)
    return out


def audit(archive, network=False, cache=None, max_urls=None, delay=1.5, fetch=None, log=print, frost_comments=None):
    from app.consistency import connect_archive_db
    db = connect_archive_db(archive, read_only=True)
    measured = measure(db)
    cands = audit_offline(candidates(db))
    expected = measured["status_counts"]["aday"]
    if len(cands) != expected:
        raise SystemExit(f"AUDIT aday listesi {len(cands)} ≠ rapordaki aday {expected}; kural uyuşmuyor")
    if network:
        audit_network(cands, fetch=fetch, cache=cache, max_urls=max_urls, delay=delay, log=log)
    check_official_tables(cands)
    audit_duplicates(cands)
    k2_ok, k2_no = frost_k2_accepted(frost_comments or [])
    rep = {"archive": str(archive), "archive_sha256": hashlib.sha256(Path(archive).read_bytes()).hexdigest(),
           "status_counts": measured["status_counts"], "network": network, "summary": audit_summary(cands),
           "counting": counting(cands), "conflicts": conflict_list(cands), "gaps": gap_entries(cands), "g3_analysis": g3_analysis(db),
           "strict_g3": strict_g3(db), "editor_approved": measured["status_counts"]["editör onaylı"],
           "frost_k2": {"editör kabulü (#205 k2-kabul)": len(k2_ok), "ret": len(k2_no), "kararlar": k2_ok,
                        "okundu": frost_comments is not None},
           "approval_pace": editor_approval_pace(db, frost_k2=len(k2_ok) if frost_comments is not None else None)}
    db.close()
    return rep, cands


def render_audit(rep):
    s = rep["summary"]
    lines = [f"Aday kayıt denetimi (madde 10) — arşiv SHA-256 {rep['archive_sha256'][:12]}…, ağ denetimi: "
             f"{'evet' if rep['network'] else 'hayır'}", "",
             f"Toplam aday {s['toplam']} | geçti {s['geçti']} | kaldı {s['kaldı']}", "", "İlk kalma nedeni:"]
    lines += [f"- {k}: {v}" for k, v in s["ilk_kalma_nedeni"].items()]
    for k, v in s["denetim_bazında"].items():
        lines += ["", f"{k}:"] + [f"- {a}: {b}" for a, b in v.items()]
    lines += ["", "Tablo bazında (toplam / geçti):"] + [f"- {t}: {v['toplam']} / {v['geçti']}" for t, v in s["tablo_bazında"].items()]
    g = rep["strict_g3"]
    lines += ["", f"Katı G3 (çapraz doğrulama): eski kuralla doğrulandı {g['doğrulandı (A2, eski kural)']}, katı G3 {g['katı G3']}, "
              f"K1 kökeni tek kalan {g['K1 kökeni tek kalan']}; köken dağılımı {g['köken dağılımı']}"]
    c = rep.get("counting") or {}
    lines += ["", "İlkelerle güncellenen sayım (editör kararları, 9 Aralık 2026):"]
    lines += [f"- {k}: {v}" for k, v in c.items() if not k.startswith("_") and not isinstance(v, dict)]
    lines += [f"  - dağılım {k}: {v}" for k, v in (c.get("_dağılım") or {}).items()]
    lines += [f"  - Türkiye sorununa katkı, {k}: {v}" for k, v in (c.get("Türkiye sorununa katkı (sayılanlar)") or {}).items()]
    lines += [f"  - sayılan, kaynak grubu {k}: {v}" for k, v in (c.get("sayılanlar, kaynak grubuna göre") or {}).items()]
    cf = rep.get("conflicts") or []
    lines += ["", f"Çelişkili kayıt (aynı anahtar, farklı değer; tek kayıt sayılır): {len(cf)} anahtar"]
    for grp in cf:
        lines.append("- " + " | ".join(grp["anahtar"][1:]) + ": " + "; ".join(
            f"{r['değer']} {r['birim'] or ''}".strip() + (" (temsilci)" if r["temsilci"] else "") for r in grp["satırlar"]))
    f = rep.get("frost_k2") or {}
    lines += ["", f"300 hedefi (bağımsız doğrulama, katı G3): {g['katı G3']}",
              f"700 hedefi: bugün editör onaylı {rep['editor_approved']}; don K2 editör kabulü (#205, ayrı satır): "
              + (str(f.get('editör kabulü (#205 k2-kabul)')) if f.get("okundu") else "okunmadı")]
    if rep.get("approval_pace"):
        lines += [""] + render_pace(rep["approval_pace"])
    ga = rep.get("g3_analysis")
    if ga:
        lines += ["", "Katı G3 analizi (kural DEĞİŞMEDİ; ara kural önerileri editör onayı bekliyor):",
                  f"- doğrulandı (A2) {ga['toplam (doğrulandı, A2)']}, katı G3 {ga['katı G3']}",
                  "- takılan koşul (K-a verinin kendi kökeni, K-b öngörü, K-c aynı kökenin yeniden yayımı, K-d iki bağımsız K1 yok): "
                  + ", ".join(f"{k} {v}" for k, v in ga["koşul başına takılan"].items()),
                  "- tek koşul gevşerse: " + ", ".join(f"{k} {v}" for k, v in ga["tek koşul gevşetilirse"].items()),
                  "- öneri A (A2, G3'ten ayrı etiket): " + str(ga["öneri A (A2, G3'ten ayrı etiket)"]),
                  f"- öneri B (A + tamamlanmış dönem + genel tolerans): {ga['öneri B (A + tamamlanmış dönem + genel tolerans)']}"]
        lines += [f"  - yol {k}: {v}" for k, v in ga["yol bazında"].items()]
    gaps = rep.get("gaps") or []
    lines += ["", f"Bilgi Eksiklikleri Atlası tohumu (robots.txt izin vermedi; aşılmaz): {sum(x['kayıt'] for x in gaps)} kayıt, "
              f"{len(gaps)} alan adı"]
    lines += [f"- {x['alan_adı']}: {x['kayıt']} kayıt, {x['adres']} adres; neden: {x['robots_nedeni']}; yol: {x['izlenecek_yol']}"
              for x in gaps]
    return "\n".join(lines) + "\n"

def editor_approval_pace(db, today=None, target=700, due=date(2027, 1, 7), frost_k2=None):
    """'Bu hafta editörün onayladığı kayıt sayısı' ve 700 hedefi için gereken haftalık hız (editör isteği, 9 Aralık 2026).

    Ana sayı, hedef raporundaki 'editör onaylı' tanımıyla aynıdır (measure → status_counts['editör onaylı']):
    - bilgi kayıtları: origin = 'editor' (editor_correction, recommendation_outcome) ya da review_status onaylı;
    - örneklem denetimi: audit_results, source_table = 'comparisons', verdict = 'doğru'.
    Aynı eksik için hem editor_correction hem recommendation_outcome varsa tek kayıt sayılır (anahtar aynı).
    Ayrı satırlar (ana sayıya eklenmez):
    - örneklem denetiminde bilgi kaydı 'doğru': künye doğruluğudur, bulgu onayı sayılmaz (mevcut kural);
    - #170 editör kararları (decisions, 'doğru'): A1 sıçrama incelemesi.
    Don K2 (#205) yalnız editörün k2-kabul kararıyla, ayrı satır. Geçmiş uydurulmaz: verinin kapsadığı gün yazılır."""
    today = today or datetime.now(timezone.utc).date()
    names = _tables(db)
    since = today - timedelta(days=7)
    counted, side = {}, {"örneklem denetimi: bilgi kaydı 'doğru' (künye doğruluğu; sayılmaz)": {},
                         "#170 editör kararları (A1 incelemesi; sayılmaz)": {}}

    def add(store, key, d):
        if d is None:
            return
        d = d.date() if isinstance(d, datetime) else d
        if key not in store or d < store[key]:
            store[key] = d

    if "knowledge_entries" in names:
        rows = db.execute("SELECT kind, key, payload, origin, recorded FROM knowledge_entries ORDER BY recorded").fetchall()
        for kind, key, payload, origin, rec in rows:
            p = json.loads(payload) if isinstance(payload, str) else (payload or {})
            if _status_of_knowledge(kind, origin, p) == "editör onaylı":
                add(counted, f"k|{approval_key(key)}", rec)
    if "audit_results" in names:
        for table, key, rec in db.execute("SELECT source_table, item_key, recorded_at FROM audit_results "
                                          "WHERE verdict = 'doğru'").fetchall():
            if table == "comparisons":
                add(counted, f"cmp|{key.split('|')[0]}", rec)
            else:
                add(side["örneklem denetimi: bilgi kaydı 'doğru' (künye doğruluğu; sayılmaz)"], f"a|{table}|{key}", rec)
    if "decisions" in names:
        for key, rec in db.execute("SELECT key, decided_at FROM decisions WHERE verdict = 'doğru'").fetchall():
            add(side["#170 editör kararları (A1 incelemesi; sayılmaz)"], f"d|{key}", rec)
    week = sum(since < d <= today for d in counted.values())
    first = min(counted.values()) if counted else None
    days_of_data = (today - first).days + 1 if first else 0
    approved_total = measure(db, today)["status_counts"].get("editör onaylı", 0)
    days_left = (due - today).days
    needed = round(max(0, target - approved_total) / (days_left / 7), 1) if days_left > 0 else None
    measured = week if days_of_data >= 7 else None
    out = {"bugün": today.isoformat(), "son 7 günde editör onayı (700 tanımı, tekil)": week,
           "toplam (700 tanımı, tekil, tüm zamanlar)": len(counted),
           "ayrı satırlar (tüm zamanlar)": {k: len(v) for k, v in side.items()},
           "veri başlangıcı": first.isoformat() if first else None, "verinin kapsadığı gün": days_of_data,
           "bugün editör onaylı (status_counts)": approved_total, "hedef": target, "hedef tarihi": due.isoformat(),
           "kalan gün": days_left, "gereken haftalık hız": needed, "ölçülen haftalık hız (son 7 gün)": measured}
    if days_of_data < 7:
        out["uyarı"] = (f"veri yalnız {days_of_data} günü kapsıyor (ilk kayıt {out['veri başlangıcı']}); haftalık hız "
                        f"ölçülmedi" + (f"; son 7 gün sayısı {week}, gereken {needed}" if needed is not None else ""))
    elif needed is not None and measured < needed:
        out["uyarı"] = f"ERKEN UYARI: ölçülen haftalık hız {measured} < gereken {needed}; 700 hedefi bu hızla tutmaz"
    else:
        out["uyarı"] = "ölçülen hız gereken hızın altında değil"
    if frost_k2 is not None:
        out["don K2 editör kabulü (#205, ayrı satır)"] = frost_k2
    return out


def render_pace(p):
    lines = [f"**Onay hızı (700 hedefi, {p['hedef tarihi']}):** bu hafta editörün onayladığı kayıt sayısı (son 7 gün, "
             f"700 tanımı, tekil): {p['son 7 günde editör onayı (700 tanımı, tekil)']}",
             "- ayrı satırlar (tüm zamanlar, ana sayıya eklenmez): " + ", ".join(
                 f"{k} {v}" for k, v in p["ayrı satırlar (tüm zamanlar)"].items()),
             f"- bugün editör onaylı: {p['bugün editör onaylı (status_counts)']}; kalan: "
             f"{max(0, p['hedef'] - p['bugün editör onaylı (status_counts)'])}; kalan gün: {p['kalan gün']}; gereken haftalık "
             f"hız: {p['gereken haftalık hız']}; ölçülen haftalık hız: "
             f"{p['ölçülen haftalık hız (son 7 gün)'] if p['ölçülen haftalık hız (son 7 gün)'] is not None else '—'}",
             f"- {p['uyarı']}"]
    if "don K2 editör kabulü (#205, ayrı satır)" in p:
        lines.append(f"- don K2 editör kabulü (#205, ayrı satır, 700'e eklenmez): {p['don K2 editör kabulü (#205, ayrı satır)']}")
    return lines

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--archive", required=True)
    r.add_argument("--out")
    r.add_argument("--markdown")
    au = sub.add_parser("audit", help="madde 10: aday kayıtların dört yönlü denetimi (hazineye yazmaz)")
    au.add_argument("--archive", required=True, help="arşivin KOPYASI (salt okunur açılır)")
    au.add_argument("--network", action="store_true", help="kaynağa erişim + içerik uyumu (robots.txt, yavaş istek)")
    au.add_argument("--cache", help="adres başına ağ sonucu (JSON); kaldığı yerden sürer")
    au.add_argument("--max-urls", type=int, help="bu çalışmada en çok bu kadar yeni adres (kalan 'denetlenmedi')")
    au.add_argument("--delay", type=float, default=1.5, help="alan adı başına istekler arası saniye")
    au.add_argument("--out", help="özet JSON")
    au.add_argument("--records", help="kayıt bazında sonuç (JSON Lines)")
    au.add_argument("--markdown")
    au.add_argument("--frost-decisions", help="#205 yorumlarının gövdeleri (JSON Lines: {\"body\": ...}); k2-kabul sayımı")
    au.add_argument("--gaps", help="Bilgi Eksiklikleri Atlası tohumu (JSON Lines)")
    a = ap.parse_args()
    if a.cmd == "audit":
        frost = None
        if a.frost_decisions:
            frost = [json.loads(x).get("body", "") for x in Path(a.frost_decisions).read_text(encoding="utf-8").splitlines() if x.strip()]
        rep, cands = audit(a.archive, network=a.network, cache=a.cache, max_urls=a.max_urls, delay=a.delay,
                           frost_comments=frost)
        if a.gaps:
            Path(a.gaps).write_text("".join(json.dumps(g, ensure_ascii=False) + "\n" for g in rep["gaps"]), encoding="utf-8")
        if a.out:
            Path(a.out).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
        if a.records:
            Path(a.records).write_text("".join(json.dumps({k: c.get(k) for k in (
                "table", "id", "url", "origin", "checks", "kapsam", "sayım_sınıfı", "turkiye_sorununa_katki")},
                                                          ensure_ascii=False) + "\n" for c in cands), encoding="utf-8")
        if a.markdown:
            Path(a.markdown).write_text(render_audit(rep), encoding="utf-8")
        print("AUDIT " + json.dumps({k: rep["summary"][k] for k in ("toplam", "geçti", "kaldı")}, ensure_ascii=False))
        return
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
