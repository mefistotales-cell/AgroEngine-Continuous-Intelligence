"""Doğrulama fabrikası A1: "kaynakla eşleşti ve tutarlı" (editör kararı, 8 Aralık 2026).

Bir değer A1 sayılır, ancak şunların hepsi doğruysa:
  1. Resmî kaynaktan birebir okunmuş (bugün: TÜİK MEDAS il tabloları, `regional_statistics`; dosyanın SHA-256'sı
     kayıtta). Değer değiştirilmez, yeni değer üretilmez.
  2. En az bir iç tutarlılık testine girmiş ve girdiği her testten geçmiş:
     - türetme ve birim bütünlüğü (eski adı oran testi): verim ≈ üretim (ton) × 1000 / hasat edilen alan (dekar) ya da
       / meyve veren ağaç. DÜRÜST NOT: MEDAS verimi üretim/alan bölümünden türetilir (ilk ölçümde 4.225 verimin hepsi
       yuvarlama payı içinde tuttu); bu test bağımsız doğrulama değildir. Ölçtüğü şey aktarım ve birim hatasıdır:
       tutmazsa neden sınıflanır (oran ≈10/0,1: dekar–hektar karışıklığı; ≈1000/0,001: ton–kg karışıklığı; diğer:
       yuvarlama/aktarım hatası). Tolerans ±%2 ya da yayımlanan 0,5 birim yuvarlama.
     - il toplamı ≈ Türkiye toplamı (±%1): yalnızca 81 ilin tamamı ve Türkiye toplamı aynı ürün, ölçü ve yılda
       varsa uygulanır; uygulanamıyorsa rapora "uygulanamadı" yazılır.
  3. Yıldan yıla aşırı sıçrama yok: oran config'deki aralığın dışındaysa kayıt "sıçrama işaretli" olur, otomatik
     sayılmaz, editör incelemesine gider (sıçrama hata demek değildir; karar editöründür).

Durumlar: "eşleşti ve tutarlı" (A1), "tutarlılık testinden kaldı" (editöre), "sıçrama işaretli" (editöre),
"test edilemedi" (sayılmaz; ör. ekilen alan, meyve vermeyen ağaç). Sıfır ya da boş değer (ürün o yıl yok) alınmaz.
Eşikler: config/consistency_checks.json. Yapay zekâ kullanılmaz.

Kullanım (GitHub, server-sync; tek yazar):
  python -m app.consistency run --archive A [--review REVIEW.md]
  python -m app.consistency issue --archive A        (GITHUB_TOKEN ile editör issue'su; liste boşsa kapanır)
"""
import argparse
import json
import os
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "consistency_checks.json"
OK, FAILED, JUMP, UNTESTED = "eşleşti ve tutarlı", "tutarlılık testinden kaldı", "sıçrama işaretli", "test edilemedi"
REVIEW = (FAILED, JUMP)
TURKEY = {"türkiye", "turkiye", "turkey", "tr"}
DDL = ("CREATE TABLE IF NOT EXISTS consistency_checks (key VARCHAR PRIMARY KEY, source VARCHAR, province VARCHAR, "
       "product_code VARCHAR, product_name VARCHAR, product VARCHAR, year VARCHAR, metric VARCHAR, unit VARCHAR, value VARCHAR, status VARCHAR, "
       "tests JSON, reason VARCHAR, file_sha VARCHAR, checked_at TIMESTAMP)")
LABEL, TITLE = "tutarlilik-incelemesi", "Tutarlılık incelemesi: testten kalan ve sıçrama işaretli resmî değerler"
REVIEW_LIMIT = 60


def rules():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def _num(v):
    try:
        d = Decimal(str(v).strip())
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def unit_error(ratio, cfg):
    """hesaplanan/yayımlanan oranından hata sınıfı: birim karışıklığı (×10, ×1000 ve tersleri) ya da yuvarlama/aktarım."""
    tol = Decimal(str(cfg["ratio"].get("unit_error_tolerance_pct", 5))) / 100
    for name, factor in (cfg["ratio"].get("unit_error_factors") or {}).items():
        for f in (Decimal(str(factor)), 1 / Decimal(str(factor))):
            if abs(ratio / f - 1) <= tol:
                return name
    return "yuvarlama/aktarım hatası"


def _key(r):
    return "|".join([r["source"], r["province"], r["product_code"], r["year"], r["metric"], r["unit"]])


def evaluate(records, cfg=None, national=None):
    """records: [{source, province, product_code, product_name, year, metric, unit, value, file_sha}] →
    aynı sırada sonuç listesi (status, tests, reason). Sıfır/boş değerler alınmaz.
    national: [{subject, metric, year, value, source_record}] — TÜİK veri portalının Türkiye toplamları (il toplamı testi)."""
    cfg = cfg or rules()
    tol = Decimal(str(cfg["ratio"]["tolerance_pct"]))
    half = Decimal(str(cfg["ratio"]["rounding_half_unit"]))
    recs = []
    for r in records:
        v = _num(r.get("value"))
        if v is None or v == 0:
            continue
        recs.append({**r, "province": str(r["province"]), "year": str(r["year"]), "_v": v, "tests": [], "fail": [], "jump": None})
    idx = {(r["source"], r["province"], r["product_code"], r["year"], r["metric"], r["unit"]): r for r in recs}

    # 1) oran testi
    for r in recs:
        if r["metric"] != "crop_yield":
            continue
        base = (r["source"], r["province"], r["product_code"], r["year"])
        prod = idx.get(base + ("crop_production", "Ton"))
        unit = r["unit"].lower()
        if "dekar" in unit:
            # Tarla ürününde hasat edilen alan; meyve/bağda toplu meyvelik alanı; yalnız ikisi de yoksa ekilen alan
            area, area_name = next(((idx[base + (m, "Dekar")], n) for m, n in (("harvested_area", "hasat edilen alan"),
                                    ("orchard_area", "toplu meyvelik alanı"), ("sown_area", "ekilen alan"))
                                   if base + (m, "Dekar") in idx), (None, ""))
        elif "ağaç" in unit:
            area, area_name = idx.get(base + ("bearing_trees", "Adet Sayısı")), "meyve veren ağaç"
        else:
            continue
        if not prod or not area:
            continue
        calc = prod["_v"] * 1000 / area["_v"]
        diff = abs(calc - r["_v"])
        passed = diff <= max(r["_v"] * tol / 100, half)
        note = (f"{unit_error(calc / r['_v'], cfg)}: üretim×1000/{area_name} = {calc:.2f}, yayımlanan verim {r['_v']} "
                f"(fark %{diff / r['_v'] * 100:.2f}; tolerans %{tol} ya da {half} birim yuvarlama)")
        for x in (r, prod, area):
            x["tests"].append("türetme")
            if not passed:
                x["fail"].append(note)

    # 2) il toplamı ≈ Türkiye toplamı (yalnız tam il kapsamında)
    ps = cfg["province_sum"]
    groups = defaultdict(list)
    for r in recs:
        groups[(r["source"], r["product_code"], r["year"], r["metric"], r["unit"])].append(r)
    for rows in groups.values():
        total = next((x for x in rows if x["province"].lower() in TURKEY), None)
        provs = [x for x in rows if x["province"].lower() not in TURKEY]
        if not total or len({x["province"] for x in provs}) < ps["min_provinces"] or rows[0]["metric"] == "crop_yield":
            continue
        s = sum(x["_v"] for x in provs)
        passed = abs(s - total["_v"]) <= total["_v"] * Decimal(str(ps["tolerance_pct"])) / 100
        for x in provs + [total]:
            x["tests"].append("il toplamı")
            if not passed:
                x["fail"].append(f"il toplamı {s} ≠ Türkiye {total['_v']} (tolerans %{ps['tolerance_pct']})")

    # 2b) il toplamı ≈ TÜİK ulusal tablosu (MEDAS'ta Türkiye satırı yok; ulusal değer TÜİK veri portalı tablosundan).
    # DÜRÜST NOT: TÜİK ulusal değeri illerin toplamıdır; test bağımsız doğrulama değil, eksik il, aktarım ve tanım
    # (ürün kapsamı) farkını yakalar.
    if national:
        nat_cfg = ps.get("national_groups") or {}
        sums = defaultdict(lambda: [Decimal(0), [], set()])
        for r in recs:
            for subject, products in nat_cfg.items():
                if r.get("product") in products and r["metric"] in ("crop_production", "sown_area") and r["province"].lower() not in TURKEY:
                    cell = sums[(subject, r["metric"], r["year"])]
                    cell[0] += r["_v"]
                    cell[1].append(r)
                    cell[2].add(r["province"])
        for n in national:
            key = (n["subject"], n["metric"], str(n["year"]))
            nv = _num(n.get("value"))
            if key not in sums or not nv:
                continue
            total, members, provs = sums[key]
            if len(provs) < ps["min_provinces"]:
                continue  # eksik il kapsamında toplam ulusal değeri vermez: test uygulanmaz (yanlış 'kaldı' üretmez)
            passed = abs(total - nv) <= nv * Decimal(str(ps["tolerance_pct"])) / 100
            for x in members:
                x["tests"].append("il toplamı")
                if not passed:
                    x["fail"].append(f"il toplamı: {len(provs)} il toplamı {total} ≠ TÜİK Türkiye {nv} ({n.get('source_record', '')}; "
                                     f"fark %{(total - nv) / nv * 100:.2f}, tolerans %{ps['tolerance_pct']})")

    # 3) yıldan yıla sıçrama
    limits = cfg["jump"]["limits"]
    for r in recs:
        lim = limits.get(r["metric"])
        if not lim:
            continue
        try:
            prev = idx.get((r["source"], r["province"], r["product_code"], str(int(r["year"]) - 1), r["metric"], r["unit"]))
        except ValueError:
            continue
        if prev:
            ratio = r["_v"] / prev["_v"]
            if ratio < Decimal(str(lim[0])) or ratio > Decimal(str(lim[1])):
                r["jump"] = f"yıldan yıla oran {ratio:.2f} ({prev['_v']} → {r['_v']}); izin aralığı {lim[0]}–{lim[1]}"

    out = []
    for r in recs:
        if r["fail"]:
            status, reason = FAILED, "; ".join(dict.fromkeys(r["fail"]))
        elif r["jump"]:
            status, reason = JUMP, r["jump"]
        elif r["tests"]:
            status, reason = OK, ""
        else:
            status, reason = UNTESTED, "uygulanabilir test yok"
        out.append({k: v for k, v in r.items() if not k.startswith("_") and k not in ("fail", "jump")}
                   | {"value": str(r["_v"]), "status": status, "tests": sorted(set(r["tests"])), "reason": reason, "key": _key(r)})
    return out


def coverage(results, cfg=None):
    """A1 hedefi kapsamdır (editör kararı, 8 Aralık 2026): 81 il × 23 ürün (onaylı liste) × yıllar. Hücre (il, ürün, yıl) kapsandı:
    ürünün en az bir alt kaleminde üretim, alan ve verim üçlüsü 'eşleşti ve tutarlı' ve hücrede testten kalan ya da
    sıçrama işaretli değer yok. Üretimi olmayan hücre paydaya girmez."""
    cfg = cfg or rules()
    cov = cfg["coverage"]
    lo, hi = cov["years"]
    group_of = {p: g for g, ps in cov["products"].items() for p in ps}
    cells = defaultdict(lambda: {"grown": False, "bad": False, "ok_codes": defaultdict(set)})
    for r in results:
        g = group_of.get(r.get("product") or "")
        try:
            y = int(r["year"])
        except (TypeError, ValueError):
            continue
        if not g or not lo <= y <= hi or r["province"].lower() in TURKEY:
            continue
        cell = cells[(r["province"], g, y)]
        if r["metric"] == "crop_production":
            cell["grown"] = True
        if r["status"] in REVIEW:
            cell["bad"] = True
        if r["status"] == OK and r["metric"] in ("crop_production", "crop_yield", "harvested_area", "bearing_trees", "orchard_area", "sown_area"):
            cell["ok_codes"][r["product_code"]].add(r["metric"] if r["metric"] in ("crop_production", "crop_yield") else "alan")
    full = {"alan", "crop_production", "crop_yield"}
    grown = {k: v for k, v in cells.items() if v["grown"]}
    ok = {k for k, v in grown.items() if not v["bad"] and any(m >= full for m in v["ok_codes"].values())}
    by_prov, by_prod = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for k in grown:
        for d, key in ((by_prov, k[0]), (by_prod, k[1])):
            d[key][0] += 1
            d[key][1] += k in ok
    n_prov, n_prod = cov["provinces_total"], len(cov["products"])
    full_prov = sum(1 for t, o in by_prov.values() if t and o == t)
    full_prod = sum(1 for t, o in by_prod.values() if t and o == t)
    return {"yıllar": f"{lo}–{hi}", "ürün_listesi": cov.get("products_status", ""),
            "hücre": {"üretimi_olan": len(grown), "kapsanan": len(ok),
                      "yüzde": round(100 * len(ok) / len(grown), 1) if grown else 0.0},
            "il": {"verisi_olan": len(by_prov), "tam_kapsanan": full_prov, "yüzde_81": round(100 * full_prov / n_prov, 1)},
            "ürün": {"verisi_olan": len(by_prod), "tam_kapsanan": full_prod, "toplam": n_prod, "yüzde": round(100 * full_prod / n_prod, 1)},
            "il_başına": {p: round(100 * o / t, 1) for p, (t, o) in sorted(by_prov.items())},
            "ürün_başına": {g: round(100 * o / t, 1) for g, (t, o) in sorted(by_prod.items())}}


def summary(results, cfg=None):
    c = Counter(r["status"] for r in results)
    province_sum_applied = sum("il toplamı" in r["tests"] for r in results)
    reasons = Counter(r["reason"].split(":")[0] for r in results if r["status"] == FAILED)
    return {"eşleşti_ve_tutarlı": c.get(OK, 0), "testten_kaldı": c.get(FAILED, 0), "sıçrama_işaretli": c.get(JUMP, 0),
            "test_edilemedi": c.get(UNTESTED, 0), "toplam": len(results), "kalma_nedenleri": dict(reasons),
            "il_toplamı_testi": province_sum_applied or "uygulanamadı (81 il ve Türkiye toplamı aynı tabloda yok)",
            "kapsam": coverage(results, cfg)}


def load(db):
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    if "regional_statistics" not in names:
        return []
    cols = ("source", "province", "product_code", "product_name", "product", "year", "metric", "unit", "value", "file_sha")
    return [dict(zip(cols, row)) for row in db.execute(f"SELECT {', '.join(cols)} FROM regional_statistics").fetchall()]


def load_national(db):
    """TÜİK veri portalının Türkiye toplamları (gösterge gözlemleri; config/official_tables.json üzerinden hazinede)."""
    if "indicator_observations" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
        return []
    out = []
    for (payload,) in db.execute("SELECT payload FROM indicator_observations").fetchall():
        o = json.loads(payload) if isinstance(payload, str) else payload
        if ("tuik.gov.tr" in str(o.get("source", "")) and str(o.get("region", "")).lower() in TURKEY
                and o.get("metric") in ("crop_production", "sown_area")):
            out.append({"subject": o.get("subject"), "metric": o["metric"], "year": str(o.get("period")), "value": o.get("value"),
                        "source_record": o.get("source_record", "")})
    return out


def run(archive):
    import duckdb
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        results = evaluate(load(db), national=load_national(db))
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        db.execute("BEGIN")
        try:
            db.execute("DROP TABLE IF EXISTS consistency_checks")  # sütun düzeni değişebilir; tablo her çalışmada yeniden kurulur
            db.execute(DDL)
            db.executemany("INSERT INTO consistency_checks VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [[r["key"], r["source"], r["province"], r["product_code"], r.get("product_name"), r.get("product"), r["year"], r["metric"],
                             r["unit"], r["value"], r["status"], json.dumps(r["tests"], ensure_ascii=False), r["reason"],
                             r.get("file_sha"), now] for r in results])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
    s = summary(results)
    print("CONSISTENCY " + json.dumps(s, ensure_ascii=False))
    return results, s


def stored(db):
    """Hazinedeki son sonuçlar (hedef raporu ve editör issue'su için)."""
    if "consistency_checks" not in {t[0] for t in db.execute("SHOW TABLES").fetchall()}:
        return []
    cols = ("key", "source", "province", "product_code", "product_name", "product", "year", "metric", "unit", "value", "status", "tests", "reason")
    have = {r[0] for r in db.execute("DESCRIBE consistency_checks").fetchall()}
    sel = ", ".join(c if c in have else f"NULL AS {c}" for c in cols)
    rows = [dict(zip(cols, x)) for x in db.execute(f"SELECT {sel} FROM consistency_checks").fetchall()]
    for x in rows:
        x["tests"] = json.loads(x["tests"]) if isinstance(x["tests"], str) else (x["tests"] or [])
    return rows


def render(results, s=None, limit=REVIEW_LIMIT):
    """Editör listesi: testten kalanlar önce, sonra sıçrama işaretliler. Tam liste hazinede (consistency_checks)."""
    s = s or summary(results)
    cfg = rules()
    review = sorted((r for r in results if r["status"] in REVIEW), key=lambda r: (r["status"] != FAILED, r["province"], r["product_code"], r["year"]))
    by_reason = Counter((r["status"], r["metric"]) for r in review)
    lines = ["> Otomatik liste. Bu değerler resmî kaynakta birebir yazıyor ama iç tutarlılık testinden kaldı ya da yıldan yıla "
             "aşırı değişti; **A1 'kaynakla eşleşti ve tutarlı' sayısına girmez.** Editör kararı: yorumun ilk satırına "
             "`doğru: <anahtar>` (değer gerçek; sayılabilir) ya da `hatalı: <anahtar> <neden>` yazın.", "",
             f"**Özet:** eşleşti ve tutarlı {s['eşleşti_ve_tutarlı']}, testten kaldı {s['testten_kaldı']}, sıçrama işaretli "
             f"{s['sıçrama_işaretli']}, test edilemedi {s['test_edilemedi']}. İl toplamı testi: {s['il_toplamı_testi']}.",
             f"**A1 kapsamı ({s['kapsam']['yıllar']}; ürün listesi {s['kapsam']['ürün_listesi']}):** hücre %{s['kapsam']['hücre']['yüzde']} "
             f"({s['kapsam']['hücre']['kapsanan']}/{s['kapsam']['hücre']['üretimi_olan']}), 81 ilin %{s['kapsam']['il']['yüzde_81']}'i tam kapsandı, "
             f"{s['kapsam']['ürün']['toplam']} ürünün %{s['kapsam']['ürün']['yüzde']}'i tam kapsandı. Kayıt sayısı bilgi amaçlıdır, hedef kapsamdır.",
             "**Dürüst not:** MEDAS verimi üretim/alan bölümünden türetilir; verim testi bağımsız doğrulama değildir, yalnızca "
             "aktarım ve birim hatasını (dekar–hektar, ton–kg, yuvarlama) yakalar. Anlamlı iç test, 81 il verisiyle il toplamı ≈ "
             "Türkiye toplamıdır.",
             f"**Eşikler:** türetme ±%{cfg['ratio']['tolerance_pct']} (ya da {cfg['ratio']['rounding_half_unit']} birim yuvarlama); "
             "sıçrama aralıkları " + ", ".join(f"{k} {v[0]}–{v[1]}" for k, v in cfg["jump"]["limits"].items()) + ".", "",
             "**Dağılım:** " + (", ".join(f"{st} / {m}: {n}" for (st, m), n in sorted(by_reason.items())) or "yok"), "",
             "| Durum | İl | Ürün | Yıl | Ölçü | Değer | Neden | Anahtar |", "|---|---|---|---|---|---|---|---|"]
    for r in review[:limit]:
        lines.append(f"| {r['status']} | {r['province']} | {r.get('product_name') or r['product_code']} | {r['year']} | {r['metric']} | "
                     f"{r['value']} {r['unit']} | {r['reason']} | `{r['key']}` |")
    if len(review) > limit:
        lines.append(f"\nİlk {limit} satır gösterildi; toplam {len(review)}. Tam liste: hazinede `consistency_checks` tablosu.")
    return "\n".join(lines) + "\n", bool(review)


def sync_issue(api, body, needed):
    issues = [i for i in api.request("GET", f"/issues?state=open&labels={LABEL}&per_page=20") if "pull_request" not in i]
    current = next((i for i in issues if i["title"] == TITLE), None)
    if needed:
        if current:
            if current.get("body") != body:
                api.request("PATCH", f"/issues/{current['number']}", {"body": body})
            return current["number"]
        try:
            api.request("GET", "/labels/" + LABEL)
        except Exception:
            api.request("POST", "/labels", {"name": LABEL, "color": "fbca04", "description": "A1 tutarlılık testinden kalan resmî değerler"})
        return api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})["number"]
    if current:
        api.request("PATCH", f"/issues/{current['number']}", {"state": "closed"})
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--archive", required=True)
    r.add_argument("--review", help="Editör listesi (markdown)")
    i = sub.add_parser("issue")
    i.add_argument("--archive", required=True)
    a = ap.parse_args(argv)
    if not Path(a.archive).exists():
        print("CONSISTENCY hazine yok")
        return
    if a.cmd == "run":
        results, s = run(a.archive)
        if a.review:
            Path(a.review).write_text(render(results, s)[0], encoding="utf-8")
        return
    import duckdb
    with duckdb.connect(str(a.archive), read_only=True) as db:
        rows = stored(db)
    from app.pdf_tables import GitHub
    body, needed = render(rows)
    print("CONSISTENCY_ISSUE", sync_issue(GitHub(os.environ.get("GITHUB_TOKEN", ""), os.environ.get("GITHUB_REPOSITORY", GitHub.REPO)),
                                          body, needed))


if __name__ == "__main__":
    main()
