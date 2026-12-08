"""Doğrulama fabrikası A1: "kaynakla eşleşti ve tutarlı" (editör kararı, 8 Aralık 2026).

Bir değer A1 sayılır, ancak şunların hepsi doğruysa:
  1. Resmî kaynaktan birebir okunmuş (bugün: TÜİK MEDAS il tabloları, `regional_statistics`; dosyanın SHA-256'sı
     kayıtta). Değer değiştirilmez, yeni değer üretilmez.
  2. En az bir iç tutarlılık testine girmiş ve girdiği her testten geçmiş:
     - oran testi: verim ≈ üretim (ton) × 1000 / hasat edilen alan (dekar) ya da / meyve veren ağaç sayısı.
       Tolerans ±%2; TÜİK verimi tam sayıya yuvarladığı için fark yayımlanan yuvarlama payı (0,5 birim) içindeyse de
       geçer. Testteki üç değerin (verim, üretim, alan/ağaç) üçü de testten geçmiş sayılır.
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
       "product_code VARCHAR, product_name VARCHAR, year VARCHAR, metric VARCHAR, unit VARCHAR, value VARCHAR, status VARCHAR, "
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


def _key(r):
    return "|".join([r["source"], r["province"], r["product_code"], r["year"], r["metric"], r["unit"]])


def evaluate(records, cfg=None):
    """records: [{source, province, product_code, product_name, year, metric, unit, value, file_sha}] →
    aynı sırada sonuç listesi (status, tests, reason). Sıfır/boş değerler alınmaz."""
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
            area, area_name = idx.get(base + ("harvested_area", "Dekar")), "hasat edilen alan"
        elif "ağaç" in unit:
            area, area_name = idx.get(base + ("bearing_trees", "Adet Sayısı")), "meyve veren ağaç"
        else:
            continue
        if not prod or not area:
            continue
        calc = prod["_v"] * 1000 / area["_v"]
        diff = abs(calc - r["_v"])
        passed = diff <= max(r["_v"] * tol / 100, half)
        note = (f"oran: üretim×1000/{area_name} = {calc:.2f}, yayımlanan verim {r['_v']} "
                f"(fark %{diff / r['_v'] * 100:.2f}; tolerans %{tol} ya da {half} birim yuvarlama)")
        for x in (r, prod, area):
            x["tests"].append("oran")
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


def summary(results):
    c = Counter(r["status"] for r in results)
    province_sum_applied = sum("il toplamı" in r["tests"] for r in results)
    return {"eşleşti_ve_tutarlı": c.get(OK, 0), "testten_kaldı": c.get(FAILED, 0), "sıçrama_işaretli": c.get(JUMP, 0),
            "test_edilemedi": c.get(UNTESTED, 0), "toplam": len(results),
            "il_toplamı_testi": province_sum_applied or "uygulanamadı (81 il ve Türkiye toplamı aynı tabloda yok)"}


def load(db):
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    if "regional_statistics" not in names:
        return []
    cols = ("source", "province", "product_code", "product_name", "year", "metric", "unit", "value", "file_sha")
    return [dict(zip(cols, row)) for row in db.execute(f"SELECT {', '.join(cols)} FROM regional_statistics").fetchall()]


def run(archive):
    import duckdb
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        results = evaluate(load(db))
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        db.execute("BEGIN")
        try:
            db.execute("DELETE FROM consistency_checks")  # her çalışmada hazineden yeniden hesaplanır
            db.executemany("INSERT INTO consistency_checks VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [[r["key"], r["source"], r["province"], r["product_code"], r.get("product_name"), r["year"], r["metric"],
                             r["unit"], r["value"], r["status"], json.dumps(r["tests"], ensure_ascii=False), r["reason"],
                             r.get("file_sha"), now] for r in results])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
    s = summary(results)
    print("CONSISTENCY " + json.dumps(s, ensure_ascii=False))
    return results, s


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
             f"**Eşikler:** oran ±%{cfg['ratio']['tolerance_pct']} (ya da {cfg['ratio']['rounding_half_unit']} birim yuvarlama); "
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
        cols = ("key", "source", "province", "product_code", "product_name", "year", "metric", "unit", "value", "status", "tests", "reason")
        rows = [dict(zip(cols, x)) for x in db.execute(f"SELECT {', '.join(cols)} FROM consistency_checks").fetchall()] \
            if "consistency_checks" in {t[0] for t in db.execute("SHOW TABLES").fetchall()} else []
    for x in rows:
        x["tests"] = json.loads(x["tests"]) if isinstance(x["tests"], str) else x["tests"]
    from app.pdf_tables import GitHub
    body, needed = render(rows)
    print("CONSISTENCY_ISSUE", sync_issue(GitHub(os.environ.get("GITHUB_TOKEN", ""), os.environ.get("GITHUB_REPOSITORY", GitHub.REPO)),
                                          body, needed))


if __name__ == "__main__":
    main()
