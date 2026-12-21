"""Doğrulama fabrikası A1: "kaynakla eşleşti ve tutarlı" (editör kararı, 8 Aralık 2026).

Bir değer A1 sayılır, ancak şunların hepsi doğruysa:
  1. Resmî kaynaktan birebir okunmuş (bugün: TÜİK MEDAS il tabloları, `regional_statistics`; dosyanın SHA-256'sı
     kayıtta). Değer değiştirilmez, yeni değer üretilmez.
  2. En az bir iç tutarlılık testine girmiş ve girdiği her testten geçmiş:
     - türetme ve birim bütünlüğü (eski adı oran testi): verim ≈ üretim (ton) × 1000 / hasat edilen alan (dekar) ya da
       / meyve veren ağaç. DÜRÜST NOT: MEDAS verimi üretim/alan bölümünden türetilir; bu test bağımsız doğrulama
       değildir. Ölçtüğü şey aktarım ve birim hatasıdır. Yayımlanan üretim tam tona, alan tam dekara (ağaç tam adede)
       yuvarlanır; kayıt, üretim ∈ [üretim−0,5, üretim+0,5] ve alan ∈ [alan−0,5, alan+0,5] (alt sınır 0) içinden bir
       çiftin verdiği verim, yayımlanan verime kendi ±0,5 aralığında half-up yuvarlanıyorsa geçer. Üst sınır yarıma
       denk gelirse half-up bir üst birime gider, o yüzden verim aralığının üst ucu açık tutulur. Tutmazsa neden
       sınıflanır (oran ≈10/0,1: dekar–hektar karışıklığı; ≈1000/0,001: ton–kg karışıklığı; diğer:
       yuvarlama/aktarım hatası).
     - il toplamı ≈ Türkiye toplamı (±%1): yalnızca 81 ilin tamamı ve Türkiye toplamı aynı ürün, ölçü ve yılda
       varsa uygulanır; uygulanamıyorsa rapora "uygulanamadı" yazılır.
  3. Yıldan yıla aşırı sıçrama yok: oran config'deki aralığın dışındaysa kayıt "sıçrama işaretli" olur, otomatik
     sayılmaz, editör incelemesine gider (sıçrama hata demek değildir; karar editöründür). Aynı yıl, aynı ürün,
     aynı gösterge ve aynı yönde yeterince çok ilde (eşik config'de) görülen sıçramalar editör listesinde tek
     satırdır; olay adı yazılmaz. Kalanlar il × ürün özetidir. Issue gövdesi kısadır; tam liste hazinede ve
     `--review` raporundadır.

Durumlar: "eşleşti ve tutarlı" (A1), "tutarlılık testinden kaldı" (editöre), "sıçrama işaretli" (editöre),
"test edilemedi" (sayılmaz; ör. ekilen alan, meyve vermeyen ağaç). Sıfır ya da boş değer (ürün o yıl yok) alınmaz.
Eşikler: config/consistency_checks.json. Yapay zekâ kullanılmaz.

Sonuçlar `research.duckdb` içinde değil, aynı klasördeki `consistency.duckdb` dosyasındadır.
`test edilemedi` satırları tek tek yazılmaz: toplam `consistency_counts` tablosunda, kapsamı
etkileyen üretim hücreleri (il, ürün, yıl) `consistency_untested_cells` tablosunda durur.
Eşleşen, kalan ve sıçrama satırları `consistency_checks` tablosundadır. Eski tablo hazine
dosyasındaysa çalıştırma onu taşır, düşürür ve dosyayı küçültür (CHECKPOINT, VACUUM; DuckDB
VACUUM dosyayı küçültmezse veritabanı yeniden yazılır).

Hazine köprüsü (Parquet geçişine kadar): `run` sonunda `research.duckdb` 80 MB'ı aşarsa canlı tablolar
sıkıştırılarak yeniden yazılır (`shrink_if_large`); satır sayıları ve kısıtlar aynı, dosya daha küçükse yer değiştirir.

Editör, inceleme issue'sunda (#170) `doğru` ya da `hatalı` yazarsa karar hazine `decisions` tablosuna
işlenir. `doğru` kayıt eşleşti sayılır; `hatalı` eşleşti, kaldı ve sıçrama sayılarına girmez, ayrıca
işaretlenir. Karar yoksa sayılar ve kapsam değişmez. Yetkili yazar, taslak geri bildirimindeki gibi
sahip, üye ya da katkıcıdır ve bot değildir; bu depoda o kişi sahip `mefistotales-cell`'dir.

Kullanım (GitHub, server-sync; tek yazar):
  python -m app.consistency decisions --archive A  # issue 170 yorumları; yalnız okuma
  python -m app.consistency run --archive A [--review RAPOR.md]  # RAPOR.md tam grup listesi
  python -m app.consistency issue --archive A        (özet issue; liste boşsa kapanır)
"""
import argparse
import csv
import errno
import fcntl
import hashlib
import json
import os
import re
import shutil
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "consistency_checks.json"
OK, FAILED, JUMP, UNTESTED = "eşleşti ve tutarlı", "tutarlılık testinden kaldı", "sıçrama işaretli", "test edilemedi"
EDITOR_BAD = "editör hatalı"
REVIEW = (FAILED, JUMP)
PAIR_AREA_METRICS = ("harvested_area", "sown_area", "orchard_area", "bearing_trees")  # sebze kuralında alan sayılır
# app.comparison.editor_feedback.TRUSTED ile aynı kapı; ek olarak yalnız depo sahibi.
EDITOR_TRUSTED = {"OWNER", "MEMBER", "COLLABORATOR"}
EDITOR_LOGIN = "mefistotales-cell"
REVIEW_ISSUE = 170
EDITOR_MARK = "editör"
MAX_REASON = 500
TURKEY = {"türkiye", "turkiye", "turkey", "tr"}
DDL = ("CREATE TABLE IF NOT EXISTS consistency_checks (key VARCHAR PRIMARY KEY, source VARCHAR, province VARCHAR, "
       "product_code VARCHAR, product_name VARCHAR, product VARCHAR, year VARCHAR, metric VARCHAR, unit VARCHAR, value VARCHAR, status VARCHAR, "
       "tests JSON, reason VARCHAR, file_sha VARCHAR, checked_at TIMESTAMP)")
LABEL, TITLE = "tutarlilik-incelemesi", "Tutarlılık incelemesi: testten kalan ve sıçrama işaretli resmî değerler"
GITHUB_BODY_MAX = 65000  # GitHub issue gövdesi 65.536 karakter; pay bırakılır
METRIC_TR = {"crop_yield": "verim", "crop_production": "üretim", "harvested_area": "hasat edilen alan",
             "bearing_trees": "meyve veren ağaç", "sown_area": "ekilen alan", "orchard_area": "toplu meyvelik alanı"}
_RATIO = re.compile(r"yıldan yıla oran ([0-9]+(?:\.[0-9]+)?)")
_DECISION_HEAD = re.compile(r"^(doğru|hatalı):\s*(.*)$", re.S)
_SLUG = re.compile(r"[^0-9A-Za-zÇĞİÖŞÜçğıöşü_]+")
_FULL_NOTE = ("Tam liste `archive/consistency.duckdb` dosyasındaki `consistency_checks` tablosunda "
              "(status = sıçrama işaretli; test edilemedi satırları sayı olarak durur). "
              "Gruplanmış tam rapor: `python -m app.consistency run --archive <hazine> --review RAPOR.md`. "
              "Bu issue özettir.")
CONSISTENCY_DB_NAME = "consistency.duckdb"
COUNTS_DDL = "CREATE TABLE IF NOT EXISTS consistency_counts (status VARCHAR PRIMARY KEY, n BIGINT)"
CELLS_DDL = ("CREATE TABLE IF NOT EXISTS consistency_untested_cells (province VARCHAR, product VARCHAR, year VARCHAR, "
             "metric VARCHAR, n BIGINT, PRIMARY KEY (province, product, year, metric))")
REASONS_DDL = "CREATE TABLE IF NOT EXISTS consistency_untested_reasons (reason VARCHAR PRIMARY KEY, n BIGINT)"
_LEGACY = ("consistency_checks", "consistency_counts", "consistency_untested_cells")
_STATUSES = (OK, FAILED, JUMP, UNTESTED)
DECISIONS_DDL = ("CREATE TABLE IF NOT EXISTS decisions (key VARCHAR PRIMARY KEY, verdict VARCHAR, reason VARCHAR, "
                 "comment_url VARCHAR, author VARCHAR, decided_at TIMESTAMP)")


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


def _nonneg_interval(value, half):
    """Yayımlanan değerin yuvarlama aralığı. Alt sınır sıfırdır (negatif üretim veya alan yok)."""
    lo = value - half
    if lo < 0:
        lo = Decimal(0)
    return lo, value + half


def rounds_half_up(value, half):
    """value'yu 2*half birimine half-up yuvarlar (0,5 → 1; Python round'un çift-e-yuvarlaması değil)."""
    quantum = half * 2
    if quantum <= 0:
        return value
    return (value / quantum).quantize(Decimal(1), rounding=ROUND_HALF_UP) * quantum


def _yield_span(prod, area, half):
    """üretim×1000/alan görüntüsü, iki yuvarlama aralığının dikdörtgeni üzerinde. Üst uç None ise +∞."""
    u_lo, u_hi = _nonneg_interval(prod, half)
    a_lo, a_hi = _nonneg_interval(area, half)
    if a_hi <= 0 or u_hi < 0:
        return None
    y_min = u_lo * 1000 / a_hi
    if a_lo == 0:
        y_max = None if u_hi > 0 else y_min
    else:
        y_max = u_hi * 1000 / a_lo
    return y_min, y_max


def _half_up_hits(y_min, y_max, published, half):
    """[y_min, y_max] (y_max None = +∞) içinde bir verim, half-up ile yayımlanan verimin ±half komşuluğuna düşer.

    Kuantum 2*half'tir (half 0,5 iken 1). y, n*kuantum değerine half-up yuvarlanır ancak
    n*kuantum − half ≤ y < n*kuantum + half. Üst uç açıktır: tam yarı bir üst birime gider.
    """
    quantum = half * 2
    if quantum <= 0:
        return y_min <= published and (y_max is None or published <= y_max)
    low_n = ((published - half) / quantum).to_integral_value(rounding=ROUND_CEILING)
    high_n = ((published + half) / quantum).to_integral_value(rounding=ROUND_FLOOR)
    n = low_n
    while n <= high_n:
        center = n * quantum
        if abs(center - published) <= half:
            lo, hi = center - half, center + half
            if y_min < hi and (y_max is None or y_max >= lo):
                return True
        n += 1
    return False


def derivation_matches(prod, area, yield_value, half):
    """Kayıt geçer: üretim ve alan aralıklarından bir çift, verimi yayımlanan verime half-up ±half ile uyar."""
    span = _yield_span(prod, area, half)
    if span is None:
        return False
    return _half_up_hits(span[0], span[1], yield_value, half)


def _key(r):
    return "|".join([r["source"], r["province"], r["product_code"], r["year"], r["metric"], r["unit"]])


def evaluate(records, cfg=None, national=None):
    """records: [{source, province, product_code, product_name, year, metric, unit, value, file_sha}] →
    aynı sırada sonuç listesi (status, tests, reason). Sıfır/boş değerler alınmaz.
    national: [{subject, metric, year, value, source_record}] — TÜİK veri portalının Türkiye toplamları (il toplamı testi)."""
    cfg = cfg or rules()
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
        u_lo, u_hi = _nonneg_interval(prod["_v"], half)
        a_lo, a_hi = _nonneg_interval(area["_v"], half)
        passed = derivation_matches(prod["_v"], area["_v"], r["_v"], half)
        note = (f"{unit_error(calc / r['_v'], cfg)}: üretim×1000/{area_name} = {calc:.2f}, yayımlanan verim {r['_v']} "
                f"(fark %{diff / r['_v'] * 100:.2f}; üretim [{u_lo}, {u_hi}] ve alan [{a_lo}, {a_hi}] aralığında "
                f"verim, yayımlanan verime ±{half} half-up uymuyor)")
        for x in (r, prod, area):
            x["tests"].append("türetme")
            if not passed:
                x["fail"].append(note)

    # 1b) alan sırası: hasat edilen alan ekilen alanı aşamaz (tanım gereği; kaynak gerekmez). Yayımlanan iki değer de
    # aynı birime half-up yuvarlanır ve yuvarlama sırayı bozmaz, bu yüzden tolerans yoktur. Ekilen alan kaydı başka
    # hiçbir teste girmiyordu (verim hasat alanıyla türetilir); bu test onu test edilir yapar.
    if cfg.get("area_order", {}).get("enabled", True):
        for r in recs:
            if r["metric"] != "sown_area":
                continue
            harvested = idx.get((r["source"], r["province"], r["product_code"], r["year"], "harvested_area", r["unit"]))
            if not harvested:
                continue
            for x in (r, harvested):
                x["tests"].append("alan sırası")
                if harvested["_v"] > r["_v"]:
                    x["fail"].append(f"alan sırası: hasat edilen alan {harvested['_v']} > ekilen alan {r['_v']} ({r['unit']})")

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
    ürünün en az bir alt kaleminde üretim, alan ve verim üçlüsü 'eşleşti ve tutarlı' ve hücrede testten kalan,
    sıçrama işaretli ya da editörün hatalı saydığı değer yok. Üretimi olmayan hücre paydaya girmez. area_production_groups
    gruplarında (verim yayımlanmayan sebzeler) üretim ve alan birlikte yeterlidir; alan ya da üretim satırı editör
    hatalı ise hücre kapsanmaz."""
    cfg = cfg or rules()
    cov = cfg["coverage"]
    lo, hi = cov["years"]
    group_of = {p: g for g, ps in cov["products"].items() for p in ps}
    pair_groups = set(cov.get("area_production_groups", []))
    cells = defaultdict(lambda: {"grown": False, "bad": False, "ok_codes": defaultdict(set), "pair": set()})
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
        if r["status"] in REVIEW or r["status"] == EDITOR_BAD:
            cell["bad"] = True
        metric = r["metric"] if r["metric"] in ("crop_production", "crop_yield") else "alan"
        if r["status"] == OK and r["metric"] in ("crop_production", "crop_yield", "harvested_area", "bearing_trees", "orchard_area", "sown_area"):
            cell["ok_codes"][r["product_code"]].add(metric)
        # Verimi yayımlanmayan ürünler (editör kararı 8 Aralık 2026: sebzede alan ve üretim yeterli): üçlü kurulamadığı için
        # satırlar 'test edilemedi' kalır; bu gruplarda üretim ve alan birlikte varsa hücre kapsanır.
        if g in pair_groups and r["status"] in (OK, UNTESTED) and r["metric"] in ("crop_production", *PAIR_AREA_METRICS):
            cell["pair"].add(metric)
    full = {"alan", "crop_production", "crop_yield"}
    grown = {k: v for k, v in cells.items() if v["grown"]}
    ok = {k for k, v in grown.items() if not v["bad"] and (
        any(m >= full for m in v["ok_codes"].values()) or {"alan", "crop_production"} <= v["pair"])}
    pair_only = sum(1 for k in ok if not any(m >= full for m in grown[k]["ok_codes"].values()))
    by_prov, by_prod = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for k in grown:
        for d, key in ((by_prov, k[0]), (by_prod, k[1])):
            d[key][0] += 1
            d[key][1] += k in ok
    n_prov, n_prod = cov["provinces_total"], len(cov["products"])
    full_prov = sum(1 for t, o in by_prov.values() if t and o == t)
    full_prod = sum(1 for t, o in by_prod.values() if t and o == t)
    min_share = float(cov.get("cell_share_min", 0.9))

    def share(pairs):
        return sum(1 for total, covered in pairs.values() if total and covered / total >= min_share)
    return {"yıllar": f"{lo}–{hi}", "ürün_listesi": cov.get("products_status", ""),
            "hücre": {"üretimi_olan": len(grown), "kapsanan": len(ok),
                      "yüzde": round(100 * len(ok) / len(grown), 1) if grown else 0.0,
                      "alan_ve_üretimle": pair_only},
            "il": {"verisi_olan": len(by_prov), "tam_kapsanan": full_prov, "yüzde_81": round(100 * full_prov / n_prov, 1)},
            "ürün": {"verisi_olan": len(by_prod), "tam_kapsanan": full_prod, "toplam": n_prod, "yüzde": round(100 * full_prod / n_prod, 1)},
            "eşik": {"oran": min_share, "il": share(by_prov), "ürün": share(by_prod)},
            "il_başına": {p: round(100 * o / t, 1) for p, (t, o) in sorted(by_prov.items())},
            "ürün_başına": {g: round(100 * o / t, 1) for g, (t, o) in sorted(by_prod.items())}}


UNTESTED_REASONS = (
    ("meyve vermeyen ağaç", "eşleşeceği bir verim yok"),
    ("ekilen alan", "hasat alanı yok; verim hasat alanıyla türetilir"),
    ("sebze", "verim yayımlanmıyor; kapsamda üretim ve alanla sayılır"),
    ("kapsam dışı ürün", "23 kapsam ürünü dışında; verim üçlüsü kurulamadı"),
    ("kapsam dışı yıl", "kapsam ürünü, 2015–2025 dışında; üçlü kurulamadı"),
    ("üçlü eksik", "kapsam ürünü ve yılı; üretim, alan ya da verimden biri yok"),
)


def untested_reason(r, cfg=None):
    """Test edilemedi satırının sınıfı (raporda sayının doğru okunması için; yalnız sınıflama, test değil)."""
    cov = (cfg or rules())["coverage"]
    in_scope = {p for ps in cov["products"].values() for p in ps}
    pair = {p for g in cov.get("area_production_groups", []) for p in cov["products"].get(g, [])}
    lo, hi = cov["years"]
    metric, product = r.get("metric"), r.get("product") or ""
    if metric == "non_bearing_trees":
        return "meyve vermeyen ağaç"
    if metric == "sown_area":
        return "ekilen alan"
    if product in pair:
        return "sebze"
    if product not in in_scope:
        return "kapsam dışı ürün"
    try:
        year = int(r.get("year"))
    except (TypeError, ValueError):
        return "kapsam dışı yıl"
    return "üçlü eksik" if lo <= year <= hi else "kapsam dışı yıl"


def untested_reasons(results, cfg=None):
    cfg = cfg or rules()
    c = Counter(untested_reason(r, cfg) for r in results if r.get("status") == UNTESTED)
    return {name: int(c.get(name, 0)) for name, _ in UNTESTED_REASONS if c.get(name)}


def summary(results, cfg=None):
    c = Counter(r["status"] for r in results)
    province_sum_applied = sum("il toplamı" in r["tests"] for r in results)
    reasons = Counter(r["reason"].split(":")[0] for r in results if r["status"] == FAILED)
    out = {"eşleşti_ve_tutarlı": c.get(OK, 0), "testten_kaldı": c.get(FAILED, 0), "sıçrama_işaretli": c.get(JUMP, 0),
           "test_edilemedi": c.get(UNTESTED, 0), "test_edilemedi_nedenleri": untested_reasons(results, cfg),
           "toplam": len(results), "kalma_nedenleri": dict(reasons),
           "il_toplamı_testi": province_sum_applied or "uygulanamadı (81 il ve Türkiye toplamı aynı tabloda yok)",
           "kapsam": coverage(results, cfg)}
    return _with_editor(out, results)


def load(db):
    from app.official_tables import medas_view
    if not medas_view(db):  # tablo kardeş tuik.duckdb'de (10 Aralık 2026)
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


def consistency_file(archive):
    """A1 sonuç dosyası: hazine ile aynı klasör, research.duckdb dışında."""
    return Path(archive).parent / CONSISTENCY_DB_NAME


def _tables(db):
    return {r[0] for r in db.execute("SHOW TABLES").fetchall()}


def _has_store(db):
    names = _tables(db)
    return "consistency_checks" in names or "consistency_counts" in names


def _untested_cells(results, cfg=None):
    """Kapsamı değiştiren test edilemedi hücreleri: (il, ürün, yıl, ölçü) başına sayı.

    coverage() hücreyi 'üretimi olan' saymak için crop_production satırına bakar. area_production_groups
    gruplarında (verimi yayımlanmayan sebzeler) hücre üretim ve alanla kapsanır; bu yüzden o gruplarda test
    edilemedi alan satırları da saklanır (8 Aralık 2026: saklanmadıkları için hedef raporu sebzeyi %0 gördü).
    Diğer test edilemedi satırları yüzdeyi değiştirmez; yalnız toplam sayıda durur.
    """
    cfg = cfg or rules()
    cov = cfg["coverage"]
    lo, hi = cov["years"]
    group_of = {p: g for g, ps in cov["products"].items() for p in ps}
    pair_groups = set(cov.get("area_production_groups", []))
    cells = Counter()
    for r in results:
        metric = r.get("metric")
        if r.get("status") != UNTESTED:
            continue
        province = str(r.get("province") or "")
        product = r.get("product") or ""
        if province.lower() in TURKEY or product not in group_of:
            continue
        if metric != "crop_production" and not (group_of[product] in pair_groups and metric in PAIR_AREA_METRICS):
            continue
        try:
            year = int(r["year"])
        except (TypeError, ValueError):
            continue
        if lo <= year <= hi:
            cells[(province, product, str(r["year"]), metric)] += 1
    return cells


def _drop_wal(path):
    wal = Path(str(path) + ".wal")
    if wal.exists():
        wal.unlink()



ATOMIC_JOURNAL_SUFFIX = ".atomic-replace.journal.json"


def _atomic_journal_path(path):
    """Hedef DB'nin yanında tutulan kalıcı atomik yer değiştirme işaretçisi (journal) yolu."""
    return Path(os.path.realpath(os.fspath(path)) + ATOMIC_JOURNAL_SUFFIX)


def _fsync_file(path):
    """Dosya içeriğini diske kalıcı olarak yazar (Linux-uyumlu O_RDONLY + os.fsync)."""
    fd = os.open(os.fspath(path), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _fsync_dir(dir_path):
    """Dizin girdilerini (rename/unlink/create) diske kalıcı olarak yazar."""
    flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
    fd = os.open(os.fspath(dir_path), flags)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _atomic_write_json(path, payload):
    """JSON dosyasını geçici dosya + fsync + os.replace + dizin fsync ile atomik ve kalıcı yazar."""
    path = Path(path)
    tmp = path.with_name(f"{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    data = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    try:
        with open(tmp, "xb") as fout:
            fout.write(data)
            fout.flush()
            os.fsync(fout.fileno())
        os.replace(tmp, path)
        _fsync_dir(path.parent)
    except BaseException:
        _unlink_quiet([tmp])
        raise


def _atomic_backup_locations(backup):
    if backup is None:
        return "db_yedek=yok (özgün dosya yoktu), wal_yedek=yok"
    return _backup_locations(backup)


def _rollback_after_failed_wal_drop(path, backup, had_original, state):
    """os.replace SONRASI eski WAL silinemediğinde önceki durumu kurar. Başarıda None, başarısızlıkta neden döner.

    had_original ise özgün DB + WAL doğrulanmış yedekten geri yüklenir ve fsync edilir; özgün dosya yoktuysa
    yeni konan dosya kaldırılır ve işlem öncesinde WAL yoktuysa yeni dosyanın WAL'ı da kaldırılır.
    """
    path = Path(path)
    wal = Path(str(path) + ".wal")
    try:
        if had_original:
            _restore_from_backup(path, backup)
            _fsync_file(path)
            if backup["wal_bak"] is not None:
                if not wal.exists() or _sha256_and_size(wal) != (backup["wal_size"], backup["wal_sha"]):
                    return "geri yüklenen WAL yedekle eşleşmiyor"
                _fsync_file(wal)
            elif wal.exists():
                return "özgün durumda olmayan WAL geri yükleme sonrası kaldı"
            _fsync_dir(path.parent)
            if _sha256_and_size(path) != (backup["db_size"], backup["db_sha"]):
                return "geri yüklenen DB yedekle eşleşmiyor"
        else:
            if path.exists():
                path.unlink()
            if path.exists():
                return "yeni konan dosya kaldırılamadı"
            if not state["orphan_wal_before"] and wal.exists():
                wal.unlink()
                if wal.exists():
                    return "yeni dosyanın WAL'ı kaldırılamadı"
            _fsync_dir(path.parent)
    except Exception as err:  # geri yükleme hatası asla gizlenmez; çağıran KRİTİK hata olarak bildirir
        return f"{type(err).__name__}: {err}"
    return None


def _verify_journal_backups(j, path):
    """Journal'daki doğrulanmış yedek dosyalarının diskte var olduğunu ve SHA-256'larının tuttuğunu denetler."""
    wal = Path(str(path) + ".wal")
    db_bak = Path(j["backup_db"]) if j.get("backup_db") else None
    wal_bak = Path(j["backup_wal"]) if j.get("backup_wal") else None
    orig_db_sig = (j["orig_db_size"], j["orig_db_sha256"])
    orig_wal_sig = (j["orig_wal_size"], j["orig_wal_sha256"]) if j.get("orig_wal_sha256") is not None else None
    if db_bak is None or not db_bak.exists():
        return None, f"db_yedek_eksik({db_bak})"
    if _sha256_and_size(db_bak) != orig_db_sig:
        return None, f"db_yedek_sha_uyusmuyor({db_bak})"
    if orig_wal_sig is not None:
        if wal_bak is None or not wal_bak.exists():
            return None, f"wal_yedek_eksik({wal_bak})"
        if _sha256_and_size(wal_bak) != orig_wal_sig:
            return None, f"wal_yedek_sha_uyusmuyor({wal_bak})"
    return {
        "db_bak": db_bak,
        "db_size": j["orig_db_size"],
        "db_sha": j["orig_db_sha256"],
        "wal_path": wal,
        "wal_bak": wal_bak,
        "wal_size": j.get("orig_wal_size"),
        "wal_sha": j.get("orig_wal_sha256"),
    }, None


def _cleanup_journal_and_artifacts(path, journal_path, j):
    """Kurtarma veya tamamlama sonrasında geçici dosyaları, yedekleri ve journal'ı temizleyip dizini fsync eder."""
    path = Path(path)
    staged = Path(j["staged_db"]) if j.get("staged_db") else None
    db_bak = Path(j["backup_db"]) if j.get("backup_db") else None
    wal_bak = Path(j["backup_wal"]) if j.get("backup_wal") else None
    extras = [
        path.with_name(path.name + ".writing.csv"),
        *path.parent.glob(f"{path.name}.restore-tmp-*"),
        *path.parent.glob(f"{path.name}.pre-restore-*"),
        *path.parent.glob(f"{path.name}.rewrite-work-*"),
    ]
    if staged is not None:
        extras.extend([staged, Path(str(staged) + ".wal")])
    # Önce geçici dosyalar ve yedekler, en son journal silinir: arada kesinti olursa canlı DB+WAL zaten doğrulanmıştır.
    _unlink_quiet([*extras, db_bak, wal_bak, journal_path])
    _fsync_dir(path.parent)


def recover_pending_atomic_replace(db_path):
    """Yarım kalmış atomik yer değiştirme (SIGKILL / çökme) işaretçisini DuckDB açılmadan ÖNCE denetler ve kurtarır.

    - İşaretçi (journal) yoksa {'found': False, 'action': 'none', ...} döner.
    - İşaretçi varsa journal'daki stage alanına körü körüne güvenmez; canlı DB, canlı WAL ve yedeklerin gerçek
      boyut + SHA-256 değerlerini karşılaştırarak karar verir:
        1. os.replace öncesi kesinti (canlı DB+WAL == özgün): özgün çift sağlam; geçici/yedek/journal temizlenir.
        2. WAL silinmesi sonrası kesinti (canlı DB == yeni, WAL yok, rolling_back değil): yeni DB tutarlı; fsync
           edilip yedek/journal temizlenir.
        3. os.replace sonrası WAL silinmeden kesinti (canlı DB == yeni, canlı WAL == özgün) veya geri yükleme
           sırasında kesinti: doğrulanmış yedekten DB + WAL geri yüklenir, fsync + SHA-256 doğrulanır, ardından
           yedek ve journal temizlenir. (Böylece eski WAL asla yeni DB üzerine uygulanmaz.)
        4. Belirsiz / bozuk / eksik yedek durumu: yedeklere ve journal'a ASLA dokunulmaz, KRITIK RuntimeError verilir.
    """
    path = Path(db_path)
    journal_path = _atomic_journal_path(path)
    with archive_write_lock(path):
        if not journal_path.exists():
            return {"found": False, "action": "none", "file": path.name}
        try:
            j = json.loads(journal_path.read_text(encoding="utf-8"))
            req = (
                "op_id", "operation", "stage", "had_original",
                "orig_db_size", "orig_db_sha256", "orig_wal_size", "orig_wal_sha256",
                "new_db_size", "new_db_sha256", "backup_db", "backup_wal", "staged_db",
            )
            if not isinstance(j, dict):
                raise ValueError("journal kök nesnesi dict değil")
            missing = [k for k in req if k not in j]
            if missing:
                raise ValueError(f"eksik journal alanları: {', '.join(missing)}")
            if j["stage"] not in ("prepared", "replaced", "wal_cleaned", "rolling_back"):
                raise ValueError(f"geçersiz journal stage: {j['stage']!r}")
            if not isinstance(j["had_original"], bool):
                raise ValueError("had_original bool olmalı")
            if not isinstance(j["new_db_size"], int) or j["new_db_size"] < 0 or not isinstance(j["new_db_sha256"], str) or not j["new_db_sha256"]:
                raise ValueError("new_db_size / new_db_sha256 geçersiz")
            if j["had_original"]:
                if not isinstance(j["orig_db_size"], int) or j["orig_db_size"] < 0 or not isinstance(j["orig_db_sha256"], str) or not j["orig_db_sha256"]:
                    raise ValueError("had_original=True iken orig_db_size / orig_db_sha256 geçersiz")
                if not isinstance(j["backup_db"], str) or not j["backup_db"]:
                    raise ValueError("had_original=True iken backup_db eksik")
            if j["orig_wal_sha256"] is not None:
                if not isinstance(j["orig_wal_size"], int) or j["orig_wal_size"] < 0 or not isinstance(j["orig_wal_sha256"], str) or not j["orig_wal_sha256"]:
                    raise ValueError("orig_wal_size / orig_wal_sha256 geçersiz")
        except Exception as err:
            raise RuntimeError(
                f"KRITIK: Yarım kalmış atomik işlem işaretçisi (journal) bozuk veya okunamıyor; "
                f"yedekler ve işaretçi elle kurtarma için diskte korundu "
                f"(file={path.name}, journal={journal_path}, error={type(err).__name__}: {err})"
            ) from err

        wal = Path(str(path) + ".wal")
        had_original = bool(j["had_original"])
        orphan_wal_before = bool(j.get("orphan_wal_before", False))
        orig_db_sig = (j["orig_db_size"], j["orig_db_sha256"]) if had_original else None
        orig_wal_sig = (j["orig_wal_size"], j["orig_wal_sha256"]) if j.get("orig_wal_sha256") is not None else None
        new_db_sig = (j["new_db_size"], j["new_db_sha256"])
        live_db_sig = _sha256_and_size(path) if path.exists() else None
        live_wal_sig = _sha256_and_size(wal) if wal.exists() else None
        j_stage = j["stage"]
        op_id = j["op_id"]

        def _kritik(neden, err=None):
            ek = f", error={type(err).__name__}: {err}" if err is not None else ""
            raise RuntimeError(
                f"KRITIK: Yarım kalmış atomik işlem kurtarılamadı; yedekler ve journal elle kurtarma için "
                f"diskte korundu (file={path.name}, op_id={op_id}, operation={j['operation']}, stage={j_stage}, "
                f"neden={neden}{ek}, journal={journal_path}, "
                f"db_yedek={j.get('backup_db') or 'yok'}, wal_yedek={j.get('backup_wal') or 'yok'}, "
                f"live_db_sha={live_db_sig[1] if live_db_sig else None}, "
                f"live_wal_sha={live_wal_sig[1] if live_wal_sig else None})"
            )

        # Durum A: Özgün durum zaten sağlam (os.replace öncesi kesinti veya tamamlanmış geri dönüş).
        orig_intact = (
            (had_original and live_db_sig == orig_db_sig and live_wal_sig == orig_wal_sig)
            or (
                not had_original
                and live_db_sig is None
                and (live_wal_sig is None or (orphan_wal_before and live_wal_sig == orig_wal_sig))
            )
        )
        if orig_intact:
            if path.exists():
                _fsync_file(path)
            if wal.exists():
                _fsync_file(wal)
            _fsync_dir(path.parent)
            _cleanup_journal_and_artifacts(path, journal_path, j)
            action = "cleaned_after_rollback" if j_stage == "rolling_back" else "cleaned_pre_replace"
            rep = {"found": True, "op_id": op_id, "operation": j["operation"], "stage": j_stage,
                   "action": action, "restored": False, "file": path.name}
            print("ATOMIC_REPLACE_RECOVERY", json.dumps(rep, ensure_ascii=False))
            return rep

        # Durum B: Yeni DB yerleşmiş ve eski WAL zaten silinmiş (tutarlı son durum, rolling_back değilse).
        if live_db_sig == new_db_sig and live_wal_sig is None and j_stage != "rolling_back":
            _fsync_file(path)
            _fsync_dir(path.parent)
            _cleanup_journal_and_artifacts(path, journal_path, j)
            rep = {"found": True, "op_id": op_id, "operation": j["operation"], "stage": j_stage,
                   "action": "finalized_post_wal_cleanup", "restored": False, "file": path.name}
            print("ATOMIC_REPLACE_RECOVERY", json.dumps(rep, ensure_ascii=False))
            return rep

        # Durum C: os.replace sonrası WAL silinmeden kesinti (yeni DB + eski WAL) VEYA rolling_back sırasında kesinti.
        replace_with_old_wal = (
            live_db_sig == new_db_sig
            and live_wal_sig is not None
            and orig_wal_sig is not None
            and live_wal_sig == orig_wal_sig
        )
        interrupted_rollback = (
            j_stage == "rolling_back"
            and live_db_sig in (new_db_sig, orig_db_sig, None)
            and live_wal_sig in (orig_wal_sig, None)
        )
        if replace_with_old_wal or interrupted_rollback:
            backup_dict = None
            if had_original:
                backup_dict, bak_err = _verify_journal_backups(j, path)
                if bak_err is not None:
                    _kritik(bak_err)
            if j_stage != "rolling_back":
                j["stage"] = "rolling_back"
                j["updated_at"] = datetime.now(timezone.utc).isoformat()
                _atomic_write_json(journal_path, j)
            rb_err = _rollback_after_failed_wal_drop(
                path, backup_dict, had_original, {"orphan_wal_before": orphan_wal_before}
            )
            if rb_err is not None:
                _kritik(f"geri_yukleme_basarisiz({rb_err})")
            _cleanup_journal_and_artifacts(path, journal_path, j)
            rep = {"found": True, "op_id": op_id, "operation": j["operation"], "stage": j_stage,
                   "action": "rolled_back_from_backup", "restored": True, "file": path.name}
            print("ATOMIC_REPLACE_RECOVERY", json.dumps(rep, ensure_ascii=False))
            return rep

        # Durum D: Belirsiz / bozuk / beklenmeyen durum — yedeklere ve journal'a asla dokunma.
        _kritik("belirsiz_veya_bozuk_canli_durum")


def _ensure_journal_recovered_locked(path):
    """Çağıranda archive_write_lock(path) varken yarım kalmış journal varsa kurtarır; duruyorsa KRITIK verir."""
    journal_path = _atomic_journal_path(path)
    if journal_path.exists():
        recover_pending_atomic_replace(path)
    if journal_path.exists():
        raise RuntimeError(
            f"KRITIK: Kurtarma sonrası işlem işaretçisi hâlâ diskte; DuckDB bağlantısı açılmadı "
            f"(file={Path(path).name}, journal={journal_path})"
        )


class _LockedDuckDBConnection:
    """connect_archive_db(read_only=False) için ince bağlantı sarmalayıcısı.

    Altta yatan DuckDB bağlantısına tüm erişimi aktarır; archive_write_lock(path) bağlantı kapanana (close() veya
    'with' çıkışı) kadar tutulur ve close() sırasında tam bir kez bırakılır. con.close() hata verse bile kilit
    bırakılır; kapatılmadan çöp toplanırsa __del__ bağlantıyı kapatıp kilidi bırakır.
    """

    __slots__ = ("_con", "_lock_cm", "_lock_released")
    _SELF_RETURNING = ("execute", "executemany", "begin", "commit", "rollback")

    def __init__(self, con, lock_cm):
        object.__setattr__(self, "_con", con)
        object.__setattr__(self, "_lock_cm", lock_cm)
        object.__setattr__(self, "_lock_released", False)

    def _release_lock(self):
        if object.__getattribute__(self, "_lock_released"):
            return
        object.__setattr__(self, "_lock_released", True)
        lock_cm = object.__getattribute__(self, "_lock_cm")
        object.__setattr__(self, "_lock_cm", None)
        if lock_cm is not None:
            lock_cm.__exit__(None, None, None)

    def __getattr__(self, name):
        attr = getattr(object.__getattribute__(self, "_con"), name)
        if name in _LockedDuckDBConnection._SELF_RETURNING and callable(attr):
            con = object.__getattribute__(self, "_con")

            def _chained(*args, **kwargs):
                result = attr(*args, **kwargs)
                return self if result is con else result

            return _chained
        return attr

    def __setattr__(self, name, value):
        setattr(object.__getattribute__(self, "_con"), name, value)

    def close(self):
        try:
            object.__getattribute__(self, "_con").close()
        finally:
            self._release_lock()

    def __enter__(self):
        object.__getattribute__(self, "_con").__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            return object.__getattribute__(self, "_con").__exit__(exc_type, exc, tb)
        finally:
            self._release_lock()

    def __del__(self):
        try:
            if not object.__getattribute__(self, "_lock_released"):
                try:
                    object.__getattribute__(self, "_con").close()
                finally:
                    self._release_lock()
        except BaseException:
            pass


@contextmanager
def open_archive_db(path, *, read_only=False):
    """Arşiv DuckDB bağlantısını journal denetimi + kurtarma bariyeri arkasından güvenle açar.

    - read_only=False: archive_write_lock(path) journal denetimi, kurtarma, bağlantı açılışı ve işlem boyunca
      tutulur (yeniden girilebilir RLock + flock). Kurtarma ile açılış arasına başka yazıcı sızamaz.
    - read_only=True: archive_write_lock(path) journal denetimi, kurtarma VE salt-okunur bağlantının açılışı
      boyunca tutulur; duckdb.connect(..., read_only=True) döndükten (veya hata verdikten) hemen sonra bırakılır.
      Böylece kurtarma ile açılış arasına bir yazıcının os.replace + SIGKILL penceresi giremez; açık salt-okunur
      bağlantı ise kilit dışında kaldığı için eşzamanlı yazıcıları engellemez.
    - Kurtarma başarısız olursa (KRITIK:) duckdb.connect kesinlikle çağrılmaz; yedekler ve journal korunur.
    """
    import duckdb
    if str(path) == ":memory:":
        with duckdb.connect(":memory:") as db:
            yield db
        return
    p = Path(path)
    if read_only:
        with archive_write_lock(p):
            _ensure_journal_recovered_locked(p)
            db = duckdb.connect(str(p), read_only=True)
        try:
            yield db
        finally:
            db.close()
    else:
        with archive_write_lock(p):
            _ensure_journal_recovered_locked(p)
            with duckdb.connect(str(p), read_only=False) as db:
                yield db


def connect_archive_db(path, *, read_only=False):
    """Ham bağlantı döndüren yardımcılar için: DuckDB açılmadan önce kilit altında journal kurtarmasını çalıştırır.

    - read_only=True: duckdb.connect(..., read_only=True) kilit hâlâ tutulurken çağrılır; bağlantı kurulduktan
      (veya hata verdikten) hemen sonra kilit bırakılır ve ham bağlantı döner.
    - read_only=False: kilit bağlantı kapanana kadar tutulur; close() / 'with' çıkışında kilidi bırakan
      _LockedDuckDBConnection sarmalayıcısı döner.
    - Kurtarma veya açılış başarısız olursa kilit temiz biçimde bırakılır ve hata yükseltilir.
    """
    import duckdb
    if str(path) == ":memory:":
        return duckdb.connect(":memory:")
    p = Path(path)
    lock_cm = archive_write_lock(p)
    lock_cm.__enter__()
    try:
        _ensure_journal_recovered_locked(p)
        db = duckdb.connect(str(p), read_only=read_only)
    except BaseException:
        lock_cm.__exit__(None, None, None)
        raise
    if read_only:
        lock_cm.__exit__(None, None, None)
        return db
    try:
        return _LockedDuckDBConnection(db, lock_cm)
    except BaseException:
        try:
            db.close()
        finally:
            lock_cm.__exit__(None, None, None)
        raise


def _atomic_replace_with_backup(path, build, *, stage, candidate_names=(), allow_create=False):
    """_rewrite_database ve write_store için ortak güvenli yer değiştirme akışı (çağıran archive_write_lock tutar).

    build(backup, temps) doğrulanmış aday dosyanın yolunu döndürür; ürettiği geçici dosyaları temps listesine ekler.
    Adımlar: yarım kalmış journal denetimi -> doğrulanmış DB + WAL yedeği (hedef varsa) + fsync -> izole üretim
    + doğrulama + fsync -> eşzamanlı değişim denetimi -> kalıcı journal ('prepared') -> os.replace + dir fsync
    -> journal ('replaced') -> eski WAL temizliği + dir fsync -> journal ('wal_cleaned') -> kalıcılık doğrulaması
    -> temizlik. Yedek ve journal yalnız işlem temiz bittiğinde veya geri dönüş doğrulandığında silinir.
    """
    path = Path(path)
    wal = Path(str(path) + ".wal")
    journal_path = _atomic_journal_path(path)

    # Önce yarım kalmış bir önceki işlem var mı kontrol edilir; varsa otomatik olarak normal yazmaya devam edilmez.
    if journal_path.exists():
        rec = recover_pending_atomic_replace(path)
        raise RuntimeError(
            f"Yarım kalmış önceki atomik işlem tespit edildi ve kurtarıldı; otomatik normal yazmaya devam edilmedi "
            f"(stage={stage}:kurtarma, file={path.name}, op_id={rec['op_id']}, action={rec['action']})"
        )

    had_original = path.exists()
    if not had_original and not allow_create:
        raise FileNotFoundError(f"Yeniden yazılacak dosya yok (stage={stage}, file={path})")
    backup = None
    state = {"orphan_wal_before": (not had_original) and wal.exists()}
    orphan_wal_sig = _sha256_and_size(wal) if state["orphan_wal_before"] else None
    temps = []
    keep_backup = False
    keep_journal = False
    replaced = False
    journal_written = False
    op_id = uuid.uuid4().hex[:16]
    journal = None

    def _write_journal(new_stage):
        nonlocal journal_written
        journal["stage"] = new_stage
        journal["updated_at"] = datetime.now(timezone.utc).isoformat()
        _atomic_write_json(journal_path, journal)
        journal_written = True

    try:
        if had_original:
            backup = _create_verified_backup(path, uuid.uuid4().hex[:10])
            _fsync_file(backup["db_bak"])
            if backup["wal_bak"] is not None:
                _fsync_file(backup["wal_bak"])
        candidate = Path(build(backup, temps))
        _fsync_file(candidate)
        _fsync_dir(path.parent)
        new_db_size, new_db_sha = _sha256_and_size(candidate)
        if had_original:
            degisim = _concurrent_change_since_backup(path, backup)
        elif path.exists():
            degisim = "canli_db_sonradan_olustu"
        elif state["orphan_wal_before"]:
            if not wal.exists():
                degisim = "canli_wal_kayboldu"
            elif _sha256_and_size(wal) != orphan_wal_sig:
                degisim = "canli_wal_degisti"
            else:
                degisim = None
        elif wal.exists():
            degisim = "canli_wal_sonradan_belirdi"
        else:
            degisim = None
        if degisim:
            raise RuntimeError(
                f"Yedeklemeden sonra canlı dosya veya WAL dışarıdan değişti; üzerine yazılmadı "
                f"(stage={stage}:eszamanli-degisim, file={path.name}, neden={degisim})"
            )
        now_iso = datetime.now(timezone.utc).isoformat()
        journal = {
            "version": 1,
            "op_id": op_id,
            "operation": stage,
            "stage": "prepared",
            "target_db": str(path),
            "target_wal": str(wal),
            "had_original": had_original,
            "orig_db_exists": had_original,
            "orig_wal_exists": (backup["wal_bak"] is not None) if backup is not None else state["orphan_wal_before"],
            "orphan_wal_before": state["orphan_wal_before"],
            "backup_db": str(backup["db_bak"]) if backup is not None else None,
            "backup_wal": str(backup["wal_bak"]) if (backup is not None and backup["wal_bak"] is not None) else None,
            "staged_db": str(candidate),
            "orig_db_size": backup["db_size"] if backup is not None else None,
            "orig_db_sha256": backup["db_sha"] if backup is not None else None,
            "orig_wal_size": (backup["wal_size"] if backup is not None else (orphan_wal_sig[0] if orphan_wal_sig else None)),
            "orig_wal_sha256": (backup["wal_sha"] if backup is not None else (orphan_wal_sig[1] if orphan_wal_sig else None)),
            "new_db_size": new_db_size,
            "new_db_sha256": new_db_sha,
            "created_at": now_iso,
            "updated_at": now_iso,
        }
        _write_journal("prepared")

        os.replace(candidate, path)
        replaced = True
        _fsync_dir(path.parent)
        _write_journal("replaced")

        # Eski WAL ancak yeni dosya güvenle yerleştikten SONRA ele alınır.
        if wal.exists():
            try:
                _drop_wal(path)
                _fsync_dir(path.parent)
            except OSError as wal_err:
                _write_journal("rolling_back")
                neden = _rollback_after_failed_wal_drop(path, backup, had_original, state)
                if neden is None:
                    replaced = False
                    raise RuntimeError(
                        f"Yer değişimi sonrası eski WAL silinemedi; önceki durum geri yüklendi (geri dönüş başarılı) "
                        f"(stage={stage}:wal-temizleme, file={path.name}, "
                        f"wal_error={type(wal_err).__name__}: {wal_err})"
                    ) from wal_err
                keep_backup = backup is not None
                keep_journal = True
                raise RuntimeError(
                    f"KRITIK: Yer değişimi sonrası eski WAL silinemedi ve geri yükleme de başarısız; "
                    f"doğrulanmış yedek ve journal elle kurtarma için diskte korundu "
                    f"(stage={stage}:wal-temizleme, file={path.name}, op_id={op_id}, "
                    f"wal_error={type(wal_err).__name__}: {wal_err}, rollback_error={neden}, "
                    f"journal={journal_path}, {_atomic_backup_locations(backup)}, canli_dosya={path})"
                ) from wal_err

        _write_journal("wal_cleaned")
        _fsync_file(path)
        _fsync_dir(path.parent)
        replaced = False
    finally:
        leftovers = [*temps]
        for name in candidate_names:
            base = path.with_name(name)
            leftovers.extend([base, Path(str(base) + ".wal")])
        _unlink_quiet(leftovers)
        cleaned_durable = False
        if backup is not None and not keep_backup and not replaced:
            _unlink_quiet([backup["db_bak"], backup["wal_bak"]])
            cleaned_durable = True
        if journal_written and not keep_journal and not replaced:
            _unlink_quiet([journal_path])
            cleaned_durable = True
        if cleaned_durable and path.parent.exists():
            try:
                _fsync_dir(path.parent)
            except OSError:
                pass


def _verify_written_store(tmp, *, detail, counts, cells, why, stage):
    """Yazılan .writing dosyasını salt-okunur açar ve bellek içi girdilerle birebir karşılaştırır.

    consistency_checks satır sayısı, consistency_counts durum sayıları, consistency_untested_cells ve
    consistency_untested_reasons satır sayıları tutmazsa RuntimeError fırlatır (canlı hedefe dokunulmaz).
    """
    import duckdb
    tmp = Path(tmp)
    beklenen_counts = {status: int(counts.get(status, 0)) for status in _STATUSES}
    if counts.get(EDITOR_BAD):
        beklenen_counts[EDITOR_BAD] = int(counts[EDITOR_BAD])
    try:
        with duckdb.connect(str(tmp), read_only=True) as db:
            n_checks = db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0]
            yazilan_counts = {s: int(n) for s, n in db.execute("SELECT status, n FROM consistency_counts").fetchall()}
            n_cells = db.execute("SELECT count(*) FROM consistency_untested_cells").fetchone()[0]
            n_why = db.execute("SELECT count(*) FROM consistency_untested_reasons").fetchone()[0]
    except duckdb.Error as err:
        raise RuntimeError(
            f"Yazılan sonuç dosyası doğrulanamadı; canlı dosya ve WAL korundu "
            f"(stage={stage}:dogrulama, file={tmp.name}, error={type(err).__name__}: {err})"
        ) from err
    farklar = []
    if n_checks != len(detail):
        farklar.append(f"consistency_checks={n_checks} beklenen={len(detail)}")
    if yazilan_counts != beklenen_counts:
        farklar.append(f"consistency_counts={yazilan_counts} beklenen={beklenen_counts}")
    if n_cells != len(cells):
        farklar.append(f"consistency_untested_cells={n_cells} beklenen={len(cells)}")
    if n_why != len(why):
        farklar.append(f"consistency_untested_reasons={n_why} beklenen={len(why)}")
    if farklar:
        raise RuntimeError(
            f"Yazılan sonuç dosyası bellek içi girdilerle eşleşmiyor; canlı dosya ve WAL korundu "
            f"(stage={stage}:dogrulama, file={tmp.name}, " + "; ".join(farklar) + ")"
        )


def write_store(path, results, now=None):
    """A1 sonuçlarını ayrı dosyaya yazar. test edilemedi satırları tek tek durmaz.

    Güvenceler: tüm işlem archive_write_lock altında yürür; hedef varsa DB + WAL doğrulanmış yedeği alınır;
    .writing dosyası yer değiştirmeden önce bellek içi girdilerle doğrulanır; canlı hedef yedekten beri değiştiyse
    yer değiştirme yapılmaz. Eski WAL ancak doğrulanmış os.replace SONRASINDA silinir; WAL silinemezse eski
    DB + WAL yedekten geri yüklenir, geri yükleme de başarısızsa yedek diskte korunur ve KRİTİK hata verilir.
    """
    import duckdb
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    detail = [r for r in results if r.get("status") != UNTESTED]
    counts = Counter(r.get("status") for r in results)
    cells = _untested_cells(results)
    why = untested_reasons(results)
    tmp = path.with_name(path.name + ".writing")
    csv_path = path.with_name(path.name + ".writing.csv")
    stamp = now.strftime("%Y-%m-%d %H:%M:%S")
    stage = "write_store"

    def build(backup, temps):
        if tmp.exists():
            tmp.unlink()
        _drop_wal(tmp)
        if detail:
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["key", "source", "province", "product_code", "product_name", "product", "year",
                                 "metric", "unit", "value", "status", "tests", "reason", "file_sha", "checked_at"])
                for r in detail:
                    writer.writerow([r.get("key"), r.get("source"), r.get("province"), r.get("product_code"),
                                     r.get("product_name"), r.get("product"), r.get("year"), r.get("metric"),
                                     r.get("unit"), r.get("value"), r.get("status"),
                                     json.dumps(r.get("tests") or [], ensure_ascii=False), r.get("reason") or "",
                                     r.get("file_sha") or "", stamp])
        with duckdb.connect(str(tmp)) as db:
            db.execute(DDL)
            db.execute(COUNTS_DDL)
            db.execute(CELLS_DDL)
            db.execute(REASONS_DDL)
            if why:
                db.executemany("INSERT INTO consistency_untested_reasons VALUES (?, ?)", [[k, v] for k, v in why.items()])
            if detail:
                db.execute("INSERT INTO consistency_checks SELECT key, source, province, product_code, product_name, "
                           "product, year, metric, unit, value, status, tests::JSON, reason, NULLIF(file_sha, ''), "
                           "checked_at::TIMESTAMP FROM read_csv(?, header=true, all_varchar=true)", [str(csv_path)])
            db.executemany("INSERT INTO consistency_counts VALUES (?, ?)",
                           [[status, int(counts.get(status, 0))] for status in _STATUSES]
                           + ([[EDITOR_BAD, int(counts[EDITOR_BAD])]] if counts.get(EDITOR_BAD) else []))
            if cells:
                db.executemany("INSERT INTO consistency_untested_cells VALUES (?,?,?,?,?)",
                               [[*key, n] for key, n in cells.items()])
            db.execute("CHECKPOINT")
        _drop_wal(tmp)
        _verify_written_store(tmp, detail=detail, counts=counts, cells=cells, why=why, stage=stage)
        return tmp

    with archive_write_lock(path):
        _atomic_replace_with_backup(
            path, build, stage=stage, candidate_names=(tmp.name, csv_path.name), allow_create=True
        )
    return path


def coverage_inputs(db):
    """Kapsam: saklanan satırlar. Yeni dosyada test edilemedi hücresi (üretim; sebzede alan da) başına bir satır eklenir."""
    rows = stored(db)
    if "consistency_untested_cells" not in _tables(db):
        return rows
    extra = []
    for province, product, year, metric, _n in db.execute(
            "SELECT province, product, year, metric, n FROM consistency_untested_cells").fetchall():
        extra.append({"province": province, "product": product, "year": str(year), "metric": metric, "status": UNTESTED,
                      "product_code": "", "tests": [], "value": "0", "source": "", "product_name": "", "unit": "",
                      "reason": "", "key": ""})
    return rows + extra


def store_summary(db, cfg=None):
    """Kayıtlı sayıların özeti. test edilemedi, satır adedi değil consistency_counts değeridir.

    Eski tabloda (test edilemedi satır satır) sayılar GROUP BY ile okunur; kapsam aynı kalır.
    """
    cfg = cfg or rules()
    names = _tables(db)
    if "consistency_counts" in names:
        counts = {status: int(n) for status, n in db.execute("SELECT status, n FROM consistency_counts").fetchall()}
    elif "consistency_checks" in names:
        counts = {status: int(n) for status, n in db.execute(
            "SELECT status, count(*) FROM consistency_checks GROUP BY status").fetchall()}
    else:
        return None
    detail = stored(db)
    applied = sum("il toplamı" in (r.get("tests") or []) for r in detail)
    reasons = Counter((r.get("reason") or "").split(":")[0] for r in detail if r.get("status") == FAILED)
    out = {"eşleşti_ve_tutarlı": int(counts.get(OK, 0)), "testten_kaldı": int(counts.get(FAILED, 0)),
           "sıçrama_işaretli": int(counts.get(JUMP, 0)), "test_edilemedi": int(counts.get(UNTESTED, 0)),
           "test_edilemedi_nedenleri": ({k: int(v) for k, v in db.execute(
               "SELECT reason, n FROM consistency_untested_reasons").fetchall()}
               if "consistency_untested_reasons" in names else {}),
           "toplam": sum(int(counts.get(status, 0)) for status in (*_STATUSES, EDITOR_BAD)), "kalma_nedenleri": dict(reasons),
           "il_toplamı_testi": applied or "uygulanamadı (81 il ve Türkiye toplamı aynı tabloda yok)",
           "kapsam": coverage(coverage_inputs(db), cfg)}
    return _with_editor(out, detail)


def read_saved(db=None, archive=None):
    """(özet, satırlar). Açık bağlantıda tablo varsa oradan; yoksa kardeş consistency.duckdb dosyasından."""
    if db is not None and _has_store(db):
        return store_summary(db), stored(db)
    if archive is None:
        return None, None
    path = consistency_file(archive)
    if _atomic_journal_path(path).exists():
        recover_pending_atomic_replace(path)
    if not path.exists():
        return None, None
    with open_archive_db(path, read_only=True) as cdb:
        if not _has_store(cdb):
            return None, None
        return store_summary(cdb), stored(cdb)


def _rewrite_database(path):
    """Canlı tabloları yeni dosyaya kopyalar. VACUUM bu DuckDB sürümünde dosyayı küçültmez.

    Güvenceler (shrink_if_large ile aynı ilke, ayrı yardımcı):
    1. Tüm işlem archive_write_lock altında yürür (yeniden girilebilir; drop_legacy_and_shrink içinden kilitlenmez).
    2. Canlı DB ve varsa .wal için bayt-bayt doğrulanmış yedek alınır; canlı dosya doğrudan açılmaz.
    3. Yeniden yazım yedeğin taze çalışma kopyasında (DB + WAL) yapılır; CHECKPOINT sonrası çalışma kopyası ile
       yeni dosyanın parmak izi eşleşmezse canlı dosya ve WAL'a dokunulmaz.
    4. os.replace hemen öncesinde canlı DB + WAL yedekle aynı değilse işlem iptal edilir.
    5. Eski WAL ancak os.replace SONRASINDA silinir; silinemezse eski DB + WAL yedekten geri yüklenir, geri
       yükleme de başarısızsa yedek diskte korunur ve KRİTİK hata verilir.
    """
    import duckdb
    path = Path(path)
    token = uuid.uuid4().hex[:10]
    dest = path.with_name(f"{path.name}.rewrite-{token}")
    work = path.with_name(f"{path.name}.rewrite-work-{token}")
    work_wal = Path(str(work) + ".wal")
    stage = "_rewrite_database"

    def build(backup, temps):
        temps.extend([work, work_wal, dest, Path(str(dest) + ".wal")])
        _unlink_quiet([work, work_wal, dest, Path(str(dest) + ".wal")])
        _copy_file_atomic_verified(backup["db_bak"], work)
        if backup["wal_bak"] is not None:
            _copy_file_atomic_verified(backup["wal_bak"], work_wal)
        with duckdb.connect(str(work)) as src:
            name = src.execute("SELECT current_database()").fetchone()[0]
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name or ""):
                raise RuntimeError("beklenmeyen veritabanı adı")
            src.execute("CHECKPOINT")
            src.execute(f"ATTACH '{dest.as_posix()}' AS rebuilt")
            src.execute(f'COPY FROM DATABASE "{name}" TO rebuilt')
            src.execute("DETACH rebuilt")
        _drop_wal(dest)
        # Yedek DB + WAL çifti salt-okunur açılır: WAL içindeki işlenmiş kayıtlar dahil mantıksal içerik.
        backup_fp = _fingerprint(backup["db_bak"])
        work_fp = _fingerprint(work)
        dest_fp = _verify_compact_db(dest)
        if not (backup_fp == work_fp == dest_fp):
            raise RuntimeError(
                f"Yeniden yazım içerik parmak izi eşleşmiyor; canlı dosya ve WAL korundu "
                f"(stage={stage}:parmak-izi, file={path.name})"
            )
        return dest

    with archive_write_lock(path):
        _atomic_replace_with_backup(
            path, build, stage=stage,
            candidate_names=(dest.name, work.name, f"{path.name}.rewrite", f"{path.name}.rewrite.wal"),
            allow_create=False,
        )


SHRINK_AT = 80_000_000  # bayt; iş akışlarının sınırı 90 MB. Bu eşiği geçen hazine sıkıştırılarak yeniden yazılır.
HARD_SIZE_LIMIT = 90_000_000  # bayt; Git data dalı üst sınırı.
MAX_SHRINK_EXTRA_RETRIES = 2  # İlk deneme sınır üstünde kalırsa en fazla 2 ek deneme (toplam 3).
ARCHIVE_FILES = ("research.duckdb", "consistency.duckdb", "tuik.duckdb")


def _fingerprint(path):
    """Tablo başına satır sayısı + sıradan bağımsız içerik özeti ve kısıt listesi: yeniden yazımın satırları
    kaybetmediğini, değiştirmediğini ve kısıtları düşürmediğini denetlemek için (yalnız sayı yetmez)."""
    import duckdb
    with duckdb.connect(str(path), read_only=True) as db:
        tables = sorted(r[0] for r in db.execute("SELECT table_name FROM duckdb_tables()").fetchall())
        rows = {t: tuple(db.execute(f'SELECT count(*), sum(hash(t)::HUGEINT) FROM "{t}" t').fetchone())
                for t in tables}
        cons = sorted(db.execute("SELECT table_name, constraint_type, constraint_text FROM duckdb_constraints() "
                                 "WHERE constraint_type IN ('PRIMARY KEY', 'UNIQUE')").fetchall())
    return rows, cons


def _sha256_and_size(path):
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return size, h.hexdigest()


_LOCK_GUARD = threading.Lock()
_THREAD_LOCKS: dict[str, threading.RLock] = {}
_LOCK_DEPTH: dict[str, int] = {}
_LOCK_FD: dict[str, int] = {}


def _archive_lock_path(resolved_key):
    digest = hashlib.sha256(os.fsencode(resolved_key)).hexdigest()[:32]
    return Path(tempfile.gettempdir()) / f"agroengine-archive-{digest}.lock"


@contextmanager
def archive_write_lock(path, *, blocking=True):
    """Aynı arşiv dosyası için süreçler-arası (flock) ve iş parçacıkları-arası yeniden-girilebilir yazım kilidi.

    - Kilit dosyası sistem geçici dizininde çözümlenmiş arşiv yolunun özetine göre tutulur ve silinmez (POSIX
      inode yarışını önler; arşiv çalışma dizininde iz bırakmaz).
    - Aynı iş parçacığındaki iç içe çağrılar (ör. ingest -> shrink_if_large) kilitlenmez.
    - Farklı süreçlerdeki eşzamanlı yazıcılar blocking=True iken sıraya girer, blocking=False iken
      BlockingIOError alır.
    """
    key = os.path.realpath(os.fspath(path))
    with _LOCK_GUARD:
        tlock = _THREAD_LOCKS.get(key)
        if tlock is None:
            tlock = threading.RLock()
            _THREAD_LOCKS[key] = tlock
    if not tlock.acquire(blocking=blocking):
        raise BlockingIOError(errno.EAGAIN, "Arşiv yazım kilidi başka iş parçacığında", key)
    lock_path = _archive_lock_path(key)
    acquired_depth = False
    try:
        depth = _LOCK_DEPTH.get(key, 0)
        if depth == 0:
            fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
            try:
                flags = fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB)
                fcntl.flock(fd, flags)
            except BaseException:
                os.close(fd)
                raise
            _LOCK_FD[key] = fd
            _LOCK_DEPTH[key] = 1
        else:
            _LOCK_DEPTH[key] = depth + 1
        acquired_depth = True
        yield lock_path
    finally:
        if acquired_depth:
            new_depth = _LOCK_DEPTH.get(key, 1) - 1
            if new_depth <= 0:
                _LOCK_DEPTH.pop(key, None)
                fd = _LOCK_FD.pop(key, None)
                if fd is not None:
                    try:
                        fcntl.flock(fd, fcntl.LOCK_UN)
                    finally:
                        os.close(fd)
            else:
                _LOCK_DEPTH[key] = new_depth
        tlock.release()


def _copy_file_atomic_verified(src, dst, *, allow_overwrite=False):
    """Dosyayı aynı dizinde geçici dosyaya kopyalar, fsync + boyut/SHA-256 ile doğrular ve SONRA os.replace ile alır.

    - Varsayılan olarak (allow_overwrite=False) hedef zaten varsa ona dokunmadan FileExistsError fırlatır.
    - Geçici dosya doğrulanmadan os.replace çağrılmaz; herhangi bir hata durumunda yalnız geçici dosya temizlenir,
      önceden var olan hedef asla üzerine yazılmaz ve asla silinmez.
    """
    src, dst = Path(src), Path(dst)
    if not allow_overwrite and dst.exists():
        raise FileExistsError(f"Hedef dosya zaten var; mevcut dosya korundu ({dst.name})")
    tmp = dst.with_name(f"{dst.name}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        with open(src, "rb") as fin, open(tmp, "xb") as fout:
            shutil.copyfileobj(fin, fout, length=1024 * 1024)
            fout.flush()
            os.fsync(fout.fileno())
        src_sig = _sha256_and_size(src)
        tmp_sig = _sha256_and_size(tmp)
        if src_sig != tmp_sig:
            raise RuntimeError(
                f"Yedek bayt karşılaştırması başarısız ({src.name}): kaynak={src_sig[0]} hedef={tmp_sig[0]}"
            )
        if not allow_overwrite and dst.exists():
            raise FileExistsError(f"Hedef dosya kopya sırasında oluştu; mevcut dosya korundu ({dst.name})")
        os.replace(tmp, dst)
        return tmp_sig
    except BaseException:
        _unlink_quiet([tmp])
        raise


def _snapshot_live_pair(path):
    """Canlı DB ve varsa .wal dosyasının (boyut, SHA-256) anlık özetini alır."""
    path = Path(path)
    wal_path = Path(str(path) + ".wal")
    db_sig = _sha256_and_size(path)
    wal_sig = _sha256_and_size(wal_path) if wal_path.exists() else None
    return db_sig, wal_sig


def _create_verified_backup(path, token):
    """Özgün DB ve varsa .wal için aynı dosya sisteminde atomik, bayt-bayt doğrulanmış tutarlı çift yedek oluşturur.

    Kopyalama öncesi ve sonrasında canlı DB + WAL (boyut, SHA-256) anlık görüntüleri karşılaştırılır; iki kopya
    arasında canlı DB veya WAL değişmişse tutarsız (torn) yedek hemen temizlenip reddedilir.
    """
    path = Path(path)
    wal_path = Path(str(path) + ".wal")
    db_bak = path.with_name(f"{path.name}.shrink-bak-{token}")
    wal_bak = None
    try:
        pre_db_sig, pre_wal_sig = _snapshot_live_pair(path)
        wal_bak = path.with_name(f"{path.name}.shrink-bak-{token}.wal") if pre_wal_sig is not None else None
        db_size, db_sha = _copy_file_atomic_verified(path, db_bak)
        wal_size, wal_sha = (None, None)
        if wal_bak is not None:
            wal_size, wal_sha = _copy_file_atomic_verified(wal_path, wal_bak)
        post_db_sig, post_wal_sig = _snapshot_live_pair(path)
        if (
            post_db_sig != pre_db_sig
            or (db_size, db_sha) != pre_db_sig
            or post_wal_sig != pre_wal_sig
            or (wal_bak is not None and (wal_size, wal_sha) != pre_wal_sig)
        ):
            raise RuntimeError(
                f"Yedekleme sırasında canlı DB-WAL çifti değişti; tutarsız yedek reddedildi "
                f"(stage=shrink_if_large:yedek-tutarlilik, file={path.name})"
            )
        return {
            "db_bak": db_bak,
            "db_size": db_size,
            "db_sha": db_sha,
            "wal_path": wal_path,
            "wal_bak": wal_bak,
            "wal_size": wal_size,
            "wal_sha": wal_sha,
        }
    except BaseException:
        _unlink_quiet([db_bak, wal_bak])
        raise


def _read_duckdb_settings(conn):
    """DuckDB çalışma ayarlarını okur; okunamayan ayar tahmin edilmez, 'ölçülemedi' olarak kaydedilir."""
    out = {}
    for key in ("threads", "memory_limit", "preserve_insertion_order"):
        try:
            row = conn.execute(f"SELECT current_setting('{key}')").fetchone()
            out[key] = row[0] if row else "ölçülemedi"
        except Exception:
            out[key] = "ölçülemedi"
    return out


def _verify_compact_db(dest):
    """Sıkıştırılmış adayın açılabilirliğini, temel bütünlüğünü ve parmak izini doğrular."""
    import duckdb
    with duckdb.connect(str(dest), read_only=True) as db:
        db.execute("PRAGMA database_list").fetchall()
    return _fingerprint(dest)


def _backup_locations(backup):
    """Hata mesajları için doğrulanmış yedeklerin tam yollarını verir (elle kurtarma için)."""
    db_bak = backup["db_bak"]
    wal_bak = backup["wal_bak"] if backup["wal_bak"] is not None else "yok"
    return f"db_yedek={db_bak}, wal_yedek={wal_bak}"


def _stage_restore_file(src, stage, expected):
    """Yedeği canlı dosyaya değil, aynı dizindeki ayrı bir hazırlık dosyasına kopyalar; boyut + SHA-256 doğrular."""
    src, stage = Path(src), Path(stage)
    tmp = stage.with_name(f"{stage.name}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        with open(src, "rb") as fin, open(tmp, "xb") as fout:
            shutil.copyfileobj(fin, fout, length=1024 * 1024)
            fout.flush()
            os.fsync(fout.fileno())
        if _sha256_and_size(tmp) != tuple(expected):
            raise RuntimeError(f"hazırlık kopyası yedekle eşleşmiyor ({stage.name})")
        os.replace(tmp, stage)
    except BaseException:
        _unlink_quiet([tmp])
        raise


def _restore_from_backup(path, backup):
    """Yer değişimi sonrası özgün DB'yi (ve varsa özgün .wal'ı) doğrulanmış yedekten bayt-bayt geri yükler.

    1. Hazırlık: DB yedeği ve varsa WAL yedeği canlı dosyalara değil, aynı dizindeki ayrı
       *.restore-tmp dosyalarına kopyalanır, fsync edilir ve boyut + SHA-256 ile yedekle karşılaştırılır.
       Canlı dosyalara dokunulmadan önce, mevcut canlı DB (.pre-restore-db-*.tmp) ve mevcut canlı WAL
       (.pre-restore-wal-*.tmp) aynı dizinde fsync + boyut/SHA-256 doğrulamalı geri-alma kopyaları olarak alınır;
       canlı WAL'ın restore öncesinde var olup olmadığı (pre_restore_wal_existed) kaydedilir.
       Bu aşamadaki her hata canlı DB ve WAL'a dokunmadan sonlanır.
    2. Yerine koyma: tüm hazırlık dosyaları doğrulandıktan SONRA os.replace ile canlı adlara alınır.
       Yedekte WAL yoksa canlı WAL yalnızca DB geri konduktan sonra kaldırılır.
       DB os.replace başarılı olduktan (db_replaced) veya WAL değiştirildikten (wal_changed: WAL os.replace
       ya da WAL unlink başarılı) sonra herhangi bir hata olursa (ikinci yer değiştirme/silme VEYA son
       doğrulama), canlı DB–WAL çiftinin karışık/tutarsız kalmaması için DB ve WAL BİRLİKTE geri alınır:
       canlı DB .pre-restore-db-*.tmp kopyasından os.replace ile atomik geri alınır; canlı WAL restore
       öncesinde vardıysa .pre-restore-wal-*.tmp kopyasından geri konur, yoktuysa restore ile gelen WAL
       silinir. İki geri alma birbirinden bağımsız try/except ile denenir; biri başarısız olsa da diğeri denenir.
    Hata olursa .shrink-bak-* yedeklerine asla dokunulmaz (elle kurtarma için korunur), yalnızca geçici
    *.restore-tmp-* ve *.pre-restore-* dosyaları temizlenir ve DB/WAL geri-alma durumları ile yedek yolları
    bildirilir.
    """
    path = Path(path)
    wal = Path(str(path) + ".wal")
    token = uuid.uuid4().hex[:10]
    db_stage = path.with_name(f"{path.name}.restore-tmp-{token}")
    wal_stage = Path(str(db_stage) + ".wal")
    pre_restore_db = path.with_name(f"{path.name}.pre-restore-db-{token}.tmp") if path.exists() else None
    pre_restore_wal = path.with_name(f"{path.name}.pre-restore-wal-{token}.tmp") if wal.exists() else None
    pre_restore_db_meta = None
    pre_restore_wal_meta = None
    pre_restore_wal_existed = False
    try:
        try:
            _stage_restore_file(backup["db_bak"], db_stage, (backup["db_size"], backup["db_sha"]))
            if backup["wal_bak"] is not None:
                _stage_restore_file(backup["wal_bak"], wal_stage, (backup["wal_size"], backup["wal_sha"]))
            if pre_restore_db is not None:
                pre_restore_db_meta = tuple(_copy_file_atomic_verified(path, pre_restore_db))
            if pre_restore_wal is not None and wal.exists():
                pre_restore_wal_meta = tuple(_copy_file_atomic_verified(wal, pre_restore_wal))
                pre_restore_wal_existed = True
        except Exception as stage_err:
            raise RuntimeError(
                f"Geri yükleme hazırlığı başarısız; canlı DB ve WAL'a dokunulmadı "
                f"(stage=shrink_if_large:geri-yukleme-hazirlik, file={path.name}, "
                f"error={type(stage_err).__name__}: {stage_err}, {_backup_locations(backup)})"
            ) from stage_err
        db_replaced = False
        wal_changed = False
        try:
            os.replace(db_stage, path)
            db_replaced = True
            if backup["wal_bak"] is not None:
                os.replace(wal_stage, wal)
                wal_changed = True
            elif wal.exists():
                wal.unlink()
                wal_changed = True
            if _sha256_and_size(path) != (backup["db_size"], backup["db_sha"]):
                raise RuntimeError(f"geri yüklenen DB yedekle eşleşmiyor ({path.name})")
            if backup["wal_bak"] is not None and _sha256_and_size(wal) != (backup["wal_size"], backup["wal_sha"]):
                raise RuntimeError(f"geri yüklenen WAL yedekle eşleşmiyor ({wal.name})")
        except Exception as swap_err:
            db_rollback_status = "gerekmedi"
            wal_rollback_status = "gerekmedi"
            if db_replaced or wal_changed:
                # DB geri alma (WAL geri almadan bağımsız)
                try:
                    if db_replaced:
                        if pre_restore_db is not None and pre_restore_db.exists():
                            os.replace(pre_restore_db, path)
                            if pre_restore_db_meta is not None and _sha256_and_size(path) == pre_restore_db_meta:
                                db_rollback_status = "basarili"
                            else:
                                db_rollback_status = "dogrulama_uyusmazligi"
                        elif pre_restore_db is None:
                            # Restore öncesinde canlı DB yoktu: restore ile gelen DB kaldırılarak eski durum kurulur.
                            if path.exists():
                                path.unlink()
                            db_rollback_status = "basarili_silindi" if not path.exists() else "basarisiz(silinemedi)"
                        else:
                            db_rollback_status = "basarisiz(pre_restore_db_yok)"
                except OSError as rb_err:
                    db_rollback_status = f"basarisiz({type(rb_err).__name__}: {rb_err})"
                # WAL geri alma (DB geri almadan bağımsız)
                try:
                    if wal_changed:
                        if pre_restore_wal_existed:
                            if pre_restore_wal is not None and pre_restore_wal.exists():
                                os.replace(pre_restore_wal, wal)
                                if pre_restore_wal_meta is not None and _sha256_and_size(wal) == pre_restore_wal_meta:
                                    wal_rollback_status = "basarili"
                                else:
                                    wal_rollback_status = "dogrulama_uyusmazligi"
                            else:
                                wal_rollback_status = "basarisiz(pre_restore_wal_yok)"
                        else:
                            if wal.exists():
                                wal.unlink()
                            wal_rollback_status = "basarili_silindi" if not wal.exists() else "basarisiz(silinemedi)"
                except OSError as rb_err:
                    wal_rollback_status = f"basarisiz({type(rb_err).__name__}: {rb_err})"
            raise RuntimeError(
                f"Geri yükleme yerine koyma aşamasında başarısız; doğrulanmış yedekler korundu "
                f"(stage=shrink_if_large:geri-yukleme-yerine-koyma, file={path.name}, "
                f"canli_db_geri_alma={db_rollback_status}, canli_wal_geri_alma={wal_rollback_status}, "
                f"error={type(swap_err).__name__}: {swap_err}, {_backup_locations(backup)})"
            ) from swap_err
    finally:
        _unlink_quiet([
            db_stage,
            wal_stage,
            pre_restore_db,
            pre_restore_wal,
            *path.parent.glob(f"{path.name}.restore-tmp-*"),
            *path.parent.glob(f"{path.name}.pre-restore-*"),
        ])


def _unlink_quiet(paths):
    for p in paths:
        if p is not None and Path(p).exists():
            try:
                Path(p).unlink()
            except OSError:
                pass


def _concurrent_change_since_backup(path, backup):
    """Canlı DB ve WAL hâlâ doğrulanmış yedekle aynı mı? Farklıysa neden metni, aynıysa None döner.

    WAL yedek anında vardıysa hâlâ var olmalı ve boyut + SHA-256 aynı olmalı; yoktuysa sonradan WAL belirmemeli.
    """
    path = Path(path)
    wal = Path(str(path) + ".wal")
    if not path.exists():
        return "canli_db_yok"
    if _sha256_and_size(path) != (backup["db_size"], backup["db_sha"]):
        return "canli_db_degisti"
    wal_vardi = backup["wal_bak"] is not None
    if wal_vardi:
        if not wal.exists():
            return "canli_wal_kayboldu"
        if _sha256_and_size(wal) != (backup["wal_size"], backup["wal_sha"]):
            return "canli_wal_degisti"
    elif wal.exists():
        return "canli_wal_sonradan_belirdi"
    return None


SHRINK_LIMIT_ERROR = "Sıkıştırma sonrası boyut sınırı aşıldı"  # yalnız bu hata `shrink --no-enforce` ile uyarıya döner


def shrink_if_large(archive, limit=SHRINK_AT, *, hard_limit=HARD_SIZE_LIMIT, max_extra_retries=MAX_SHRINK_EXTRA_RETRIES):
    """Hazine `limit`i aşınca canlı tabloları sıkıştırarak yeni dosyaya yazar (geçici köprü; kalıcı çözüm Parquet).

    Güvenceler:
    1. Tüm kritik bölge (yedekleme -> sıkıştırma -> doğrulama -> os.replace -> WAL temizliği) `archive_write_lock`
       altında yürür; eşgüdümlü yazıcılar son kontrol ile `os.replace` arasına sızamaz.
    2. Özgün DB ve varsa .wal için aynı dosya sisteminde atomik + bayt-bayt (boyut + SHA-256) doğrulanmış tutarlı
       çift yedek alınmadan sıkıştırma veya değiştirme başlamaz.
    3. Bağlantılar, CHECKPOINT ve WAL yaşam döngüsü kontrollü yürütülür: özgün .wal, doğrulanmış os.replace
       başarılı olmadan ASLA silinmez; başarısız işlemde özgün DB ve .wal birlikte bayt-bayt korunur.
    4. Sonuç `hard_limit` (90 MB) üstünde kalırsa en fazla `max_extra_retries` (2) ek deneme yapılır; her ek
       deneme önceki denemenin geçici çıktısından değil, doğrulanmış özgün yedeğin taze kopyasından üretilir.
    """
    path = Path(archive)
    with archive_write_lock(path):
        return _shrink_if_large_locked(
            path, limit=limit, hard_limit=hard_limit, max_extra_retries=max_extra_retries
        )


def _shrink_if_large_locked(path, *, limit=SHRINK_AT, hard_limit=HARD_SIZE_LIMIT,
                            max_extra_retries=MAX_SHRINK_EXTRA_RETRIES):
    import duckdb
    if not path.exists() or path.stat().st_size <= limit:
        return None
    before = path.stat().st_size
    max_attempts = 1 + max(0, int(max_extra_retries))
    token = uuid.uuid4().hex[:10]

    # Güvence 1: Özgün DB + WAL yedeği ve bayt karşılaştırması tamamlanmadan hiçbir işlem başlamaz.
    backup = _create_verified_backup(path, token)
    last_after = before
    attempt_files = []
    attempts_run = 0
    replaced_done = False
    try:
        # Güvence 2: Eşzamanlı yazıcı kilidi varsa özgün dosyaya ve WAL'a dokunmadan hemen hata verir.
        with duckdb.connect(str(path), read_only=True) as probe:
            probe.execute("SELECT 1").fetchone()

        for attempt in range(1, max_attempts + 1):
            attempts_run = attempt
            work_db = path.with_name(f"{path.name}.shrink-work-{token}-a{attempt}")
            work_wal = Path(str(work_db) + ".wal")
            dest = path.with_name(f"{path.name}.shrink-out-{token}-a{attempt}")
            dest_wal = Path(str(dest) + ".wal")
            cur_temps = (work_db, work_wal, dest, dest_wal)
            attempt_files = list(cur_temps)
            _unlink_quiet(cur_temps)

            try:
                # Güvence 3: Her deneme, önceki denemenin geçici çıktısından değil, özgün yedeğin taze kopyasından başlar.
                _copy_file_atomic_verified(backup["db_bak"], work_db)
                if backup["wal_bak"] is not None:
                    _copy_file_atomic_verified(backup["wal_bak"], work_wal)

                t0 = time.monotonic()
                with duckdb.connect(str(work_db)) as src:
                    settings = _read_duckdb_settings(src)
                    src.execute("CHECKPOINT")
                    name = src.execute("SELECT current_database()").fetchone()[0]
                    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name or ""):
                        raise RuntimeError("beklenmeyen veritabanı adı")
                    src.execute(f"ATTACH '{dest.as_posix()}' AS rebuilt")
                    src.execute(f'COPY FROM DATABASE "{name}" TO rebuilt')
                    src.execute("DETACH rebuilt")

                _drop_wal(dest)
                after = dest.stat().st_size
                last_after = after
                orig_fp = _fingerprint(path)
                dest_fp = _verify_compact_db(dest)
                same = orig_fp == dest_fp
                duration_ms = round((time.monotonic() - t0) * 1000, 1)

                attempt_record = {
                    "attempt": attempt,
                    "max_attempts": max_attempts,
                    "file": path.name,
                    "before": before,
                    "after": after,
                    "duration_ms": duration_ms,
                    "duckdb_version": duckdb.__version__,
                    "settings": settings,
                    "same_content": same,
                    "smaller": after < before,
                    "within_hard_limit": after <= hard_limit,
                }
                print("ARCHIVE_SHRINK_ATTEMPT", json.dumps(attempt_record, ensure_ascii=False))

                if same and after < before and after <= hard_limit:
                    # O1: Parmak izi ile os.replace arasındaki eşzamanlı yazım ezilmesin; canlı DB ve WAL
                    # yedekle bayt-bayt (boyut + SHA-256) aynı değilse yer değiştirme yapılmaz.
                    degisim = _concurrent_change_since_backup(path, backup)
                    if degisim:
                        result = {"before": before, "after": after, "replaced": False, "same_content": False,
                                  "concurrent_change": degisim}
                        print("ARCHIVE_SHRINK", json.dumps(result, ensure_ascii=False))
                        return result
                    os.replace(dest, path)
                    replaced_done = True
                    # Güvence 2: Özgün .wal yalnızca doğrulanmış atomik yer değişimi tamamlandıktan sonra temizlenir.
                    # WAL silinemezse yeni DB'nin yanında eski WAL kalır; bu durum sessizce başarı sayılmaz.
                    wal = Path(str(path) + ".wal")
                    try:
                        if wal.exists():
                            wal.unlink()
                    except OSError as wal_err:
                        try:
                            _restore_from_backup(path, backup)
                        except Exception as rb_err:
                            raise RuntimeError(
                                f"Yer değişimi sonrası özgün WAL silinemedi ve geri yükleme de başarısız "
                                f"(stage=shrink_if_large:wal-temizleme, file={path.name}, "
                                f"wal_error={type(wal_err).__name__}: {wal_err}, "
                                f"rollback_error={type(rb_err).__name__}: {rb_err}, "
                                f"{_backup_locations(backup)})"
                            ) from wal_err
                        replaced_done = False
                        raise RuntimeError(
                            f"Yer değişimi sonrası özgün WAL silinemedi; özgün DB ve WAL doğrulanmış yedekten "
                            f"geri yüklendi (stage=shrink_if_large:wal-temizleme, file={path.name}, "
                            f"wal_error={type(wal_err).__name__}: {wal_err})"
                        ) from wal_err
                    replaced_done = False  # WAL temizliği tamamlandı; yedekler artık gerekli değil
                    result = {"before": before, "after": after, "replaced": True}
                    print("ARCHIVE_SHRINK", json.dumps(result))
                    return result

                if not same:
                    result = {"before": before, "after": after, "replaced": False, "same_content": False}
                    if path.stat().st_size <= hard_limit:
                        print("ARCHIVE_SHRINK", json.dumps(result))
                        return result
                    break

                if after <= hard_limit:
                    result = {"before": before, "after": after, "replaced": False, "same_content": True}
                    print("ARCHIVE_SHRINK", json.dumps(result))
                    return result
            finally:
                # Başarısız veya sınır üstü denemenin geçici çıktıları sonraki denemeye asla karışmaz.
                _unlink_quiet(cur_temps)
                attempt_files = []

        actual = path.stat().st_size
        fail_summary = {
            "before": before,
            "after": last_after,
            "actual": actual,
            "replaced": False,
            "attempts": attempts_run,
            "hard_limit": hard_limit,
            "file": path.name,
        }
        print("ARCHIVE_SHRINK", json.dumps(fail_summary, ensure_ascii=False))
        raise RuntimeError(
            f"{SHRINK_LIMIT_ERROR} "
            f"(stage=shrink_if_large, file={path.name}, bytes={actual}, "
            f"last_attempt_bytes={last_after}, limit={hard_limit}, attempts={attempts_run})"
        )
    finally:
        # Yer değiştirme yapıldı ama WAL temizliği tamamlanamadıysa (ör. geri yükleme de başarısız) yedekler
        # elle kurtarma için silinmez; diğer tüm durumlarda geçici ve yedek dosyalar temizlenir.
        keep = [backup["db_bak"], backup["wal_bak"]] if replaced_done else []
        _unlink_quiet([*attempt_files, *[b for b in (backup["db_bak"], backup["wal_bak"]) if b not in keep]])


def check_archive_sizes(archive_dir, *, stage, required=(), optional=(), hard_limit=HARD_SIZE_LIMIT, enforce=True):
    """research.duckdb, consistency.duckdb ve tuik.duckdb dosyalarını ayrı ayrı ölçer ve raporlar.

    Eksik dosyalar sessizce atlanmaz: zorunluysa EKSIK_ZORUNLU (hata), isteğe bağlıysa YOK_ISTEGE_BAGLI olarak
    açıkça loglanır. Sınır aşımında dosya adı, aşama ve gerçek bayt değeriyle RuntimeError fırlatır.
    """
    base = Path(archive_dir)
    specs = [(name, True) for name in required] + [(name, False) for name in optional if name not in required]
    reports = []
    violations = []
    for name, is_req in specs:
        fpath = base / name
        wal = Path(str(fpath) + ".wal")
        wal_bytes = wal.stat().st_size if wal.exists() else 0
        if fpath.exists():
            size = fpath.stat().st_size
            status = "SINIR_USTU" if size > hard_limit else "OK"
            if status == "SINIR_USTU":
                violations.append(f"file={name} bytes={size} limit={hard_limit} status={status}")
        else:
            size = None
            status = "EKSIK_ZORUNLU" if is_req else "YOK_ISTEGE_BAGLI"
            if is_req:
                violations.append(f"file={name} status={status}")
        rec = {
            "stage": stage,
            "file": name,
            "required": is_req,
            "status": status,
            "bytes": size,
            "wal_bytes": wal_bytes,
            "limit": hard_limit,
        }
        reports.append(rec)
        print("ARCHIVE_SIZE_CHECK", json.dumps(rec, ensure_ascii=False))
    if enforce and violations:
        non_research_over = [
            rec["file"] for rec in reports
            if rec["status"] == "SINIR_USTU" and rec["file"] != "research.duckdb"
        ]
        note = ""
        if non_research_over:
            names = ", ".join(non_research_over)
            note = (
                f" — Not: otomatik sıkıştırma (shrink) yalnızca research.duckdb için çalıştırılır; "
                f"{names} için 90 MB sınır aşımı ayrı/elle müdahale gerektirir."
            )
        raise RuntimeError(
            f"Arşiv boyut/varlık denetimi başarısız (stage={stage}): " + "; ".join(violations) + note
        )
    return reports


def drop_legacy_and_shrink(archive):
    """research.duckdb içindeki eski A1 tablolarını düşürür ve dosyayı küçültür."""
    import duckdb
    path = Path(archive)
    with archive_write_lock(path):
        if _atomic_journal_path(path).exists():
            rec = recover_pending_atomic_replace(path)
            raise RuntimeError(
                f"Yarım kalmış önceki atomik işlem tespit edildi ve kurtarıldı; otomatik normal yazmaya devam edilmedi "
                f"(stage=drop_legacy_and_shrink:kurtarma, file={path.name}, op_id={rec['op_id']}, action={rec['action']})"
            )
        if not path.exists():
            return False
        with open_archive_db(path) as db:
            present = [table for table in _LEGACY if table in _tables(db)]
            if not present:
                return False
            for table in present:
                db.execute(f"DROP TABLE IF EXISTS {table}")
            db.execute("CHECKPOINT")
            try:
                db.execute("VACUUM")
            except duckdb.Error:
                pass
        _rewrite_database(path)
        return True


def migrate_legacy(archive):
    """Eski consistency_checks hazine dosyasındaysa sıkı kopyasını ayrı dosyaya taşır ve düşürür.

    Ayrı dosya zaten varsa (bu çalışma yeni sonuç yazdıysa) eski satırlar onun üzerine yazılmaz.
    """
    path = Path(archive)
    if _atomic_journal_path(path).exists():
        recover_pending_atomic_replace(path)
    if not path.exists():
        return False
    with open_archive_db(path, read_only=True) as db:
        if "consistency_checks" not in _tables(db):
            return False
        need_copy = not consistency_file(path).exists()
        rows = stored(db) if need_copy else None
    if need_copy:
        write_store(consistency_file(path), rows)
    return drop_legacy_and_shrink(path)


def evaluate_archive(archive):
    """Hazinedeki resmî satırların karar uygulanmamış A1 sonucu (grup kimlikleri bu listeden çıkar)."""
    with open_archive_db(archive, read_only=True) as db:
        return evaluate(load(db), national=load_national(db))


def decided_results(archive):
    """Eşitlemenin ve hedef raporunun gördüğü tek liste: değerlendirme + editör kararı.

    Kararlar write_store'dan ÖNCE uygulanır; CONSISTENCY özeti bellekteki bu listeden, hedef raporu
    (coverage_inputs / store_summary) consistency.duckdb'ye yazılan aynı listeden okunur, iki sayı ayrışmaz.
    """
    return apply_decisions(evaluate_archive(archive), load_decisions(archive))


def run(archive):
    results = decided_results(archive)
    write_store(consistency_file(archive), results)
    drop_legacy_and_shrink(archive)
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


def _slug(value):
    text = _SLUG.sub("_", str(value or "").strip().replace(" ", "_")).strip("_")
    return text or "yok"


def _claim(gid, seen):
    base, n = gid, 2
    while gid in seen:
        gid = f"{base}_{n}"
        n += 1
    seen.add(gid)
    return gid


def _product_key(row):
    return str(row.get("product") or row.get("product_code") or row.get("product_name") or "?")


def _product_label(members):
    names = []
    for r in members:
        name = r.get("product_name")
        if name and str(name) not in names:
            names.append(str(name))
    key = _product_key(members[0]) if members else "?"
    if not names:
        return key
    if len(names) == 1:
        return f"{names[0]} ({key})" if key and names[0] != key else names[0]
    shown = ", ".join(names[:3])
    if len(names) > 3:
        shown += f" (+{len(names) - 3} ad)"
    return f"{shown} ({key})" if key and key not in names else shown


def _metric_label(metric):
    metric = str(metric or "")
    tr = METRIC_TR.get(metric)
    return f"{tr} ({metric})" if tr else (metric or "?")


def _ratio(row):
    match = _RATIO.search(row.get("reason") or "")
    if not match:
        return None
    try:
        value = Decimal(match.group(1))
    except InvalidOperation:
        return None
    return value if value > 0 else None


def _median(values):
    vals = sorted(values)
    n = len(vals)
    if not n:
        return None
    mid = n // 2
    if n % 2:
        return vals[mid]
    return (vals[mid - 1] + vals[mid]) / 2


def _keys(members):
    return sorted({str(r.get("key") or "") for r in members})


def group_jumps(rows, cfg=None):
    """Sıçrama işaretlileri editör gruplarına böler. Bellekte tek geçiş; tabloya yazılmaz.

    Yaygın grup: aynı yıl, aynı ürün, aynı gösterge (ölçü ve birim), aynı yön ve en az
    group_min_provinces farklı il. Medyan, önce ilin kendi oranlarının medyanı, sonra illerin
    medyanıdır. Olay adı üretilmez. Eşiğin altındakiler il × ürün satırında toplanır.
    Her sıçrama tam bir gruptadır.
    """
    cfg = cfg or rules()
    jump = cfg.get("jump") or {}
    min_provinces = int(jump.get("group_min_provinces", 10))
    example_n = int(jump.get("example_provinces", 3))
    jumps = [r for r in rows if r.get("status") == JUMP]
    buckets = defaultdict(lambda: defaultdict(list))
    loose = []
    for r in jumps:
        ratio = _ratio(r)
        province = str(r.get("province") or "")
        if ratio is None or ratio == 1 or not province or province.lower() in TURKEY:
            loose.append(r)
            continue
        key = (str(r.get("year") or ""), _product_key(r), str(r.get("metric") or ""), str(r.get("unit") or ""),
               "düşüş" if ratio < 1 else "artış")
        buckets[key][province].append((ratio, r))
    widespread, rest = [], list(loose)
    for key, by_prov in buckets.items():
        members = [row for items in by_prov.values() for _, row in items]
        if len(by_prov) >= min_provinces:
            prov_medians = [_median([ratio for ratio, _ in items]) for items in by_prov.values()]
            year, product, metric, unit, direction = key
            widespread.append({"year": year, "product": product, "label": _product_label(members), "metric": metric,
                               "metric_label": _metric_label(metric), "unit": unit, "direction": direction,
                               "province_count": len(by_prov), "median": _median(prov_medians),
                               "examples": sorted(by_prov, key=str.casefold)[:max(example_n, 0)],
                               "provinces": sorted(by_prov, key=str.casefold), "keys": _keys(members),
                               "row_count": len(members)})
        else:
            rest.extend(row for items in by_prov.values() for _, row in items)
    grouped = defaultdict(list)
    for r in rest:
        grouped[(str(r.get("province") or "?"), _product_key(r))].append(r)
    individual = []
    for (province, product), members in grouped.items():
        ranked = []
        for r in members:
            ratio = _ratio(r)
            if ratio is not None and ratio != 1:
                distance = ratio if ratio >= 1 else 1 / ratio
                ranked.append((distance, str(r.get("year") or ""), str(r.get("metric") or ""), ratio, r))
        years = sorted({str(r.get("year")) for r in members if r.get("year") not in (None, "")})
        if ranked:
            distance, year, metric, ratio, _row = max(ranked, key=lambda item: item[:4])
            extreme = f"{year} {_metric_label(metric)} oran {ratio:.2f}"
        else:
            distance, extreme = Decimal(0), "oran okunamadı"
        individual.append({"province": province, "product": product, "label": _product_label(members),
                           "year_count": len(years), "years": years, "extreme": extreme, "extreme_distance": distance,
                           "keys": _keys(members), "row_count": len(members)})
    widespread.sort(key=lambda g: (-g["province_count"], g["year"], g["product"], g["metric"], g["unit"], g["direction"]))
    individual.sort(key=lambda g: (-g["extreme_distance"], g["province"], g["product"]))
    seen, index = set(), {}
    for g in widespread:
        g["id"] = _claim("yaygin:" + ":".join(_slug(x) for x in (g["year"], g["product"], g["metric"], g["unit"], g["direction"])), seen)
        index[g["id"]] = list(g["keys"])
    for g in individual:
        g["id"] = _claim("il:" + ":".join(_slug(x) for x in (g["province"], g["product"])), seen)
        index[g["id"]] = list(g["keys"])
    return {"jumps": len(jumps), "groups": len(widespread) + len(individual), "widespread": widespread,
            "individual": individual, "index": index, "min_provinces": min_provinces, "example_provinces": example_n}


def editor_tally(rows):
    """doğru: eşleşti ve testlerde 'editör'. hatalı: ayrı durum, sayılara girmez."""
    dogru = hatali = 0
    for r in rows:
        if r.get("status") == EDITOR_BAD:
            hatali += 1
        elif r.get("status") == OK and EDITOR_MARK in (r.get("tests") or []):
            dogru += 1
    return dogru, hatali


def _with_editor(out, rows):
    """Karar yoksa sözlük aynı kalır."""
    dogru, hatali = editor_tally(rows)
    if dogru or hatali:
        out["editör_doğru"] = dogru
        out["editör_hatalı"] = hatali
    return out


def apply_decisions(results, decisions):
    """doğru → eşleşti ve tutarlı. hatalı → sayılardan çıkar, ayrıca işaretlenir. Boş liste hiçbir şeyi değiştirmez."""
    if not decisions:
        return results
    by = {d.get("key"): d for d in decisions if d.get("key")}
    if not by:
        return results
    for r in results:
        d = by.get(r.get("key"))
        if not d or d.get("verdict") not in ("doğru", "hatalı"):
            continue
        tests = list(r.get("tests") or [])
        if EDITOR_MARK not in tests:
            tests.append(EDITOR_MARK)
        r["tests"] = sorted(set(tests))
        if d["verdict"] == "doğru":
            r["status"] = OK
            r["reason"] = ""
        else:
            r["status"] = EDITOR_BAD
            r["reason"] = (d.get("reason") or "editör hatalı")[:MAX_REASON]
    return results


def comment_authorized(comment):
    """Taslak geri bildirimindeki kapı, bir de depo sahibi oturumu."""
    user = comment.get("user") or {}
    if user.get("type") == "Bot" or user.get("login") != EDITOR_LOGIN:
        return False
    return comment.get("author_association") in EDITOR_TRUSTED


def _comment_stamp(comment):
    raw = str(comment.get("updated_at") or comment.get("created_at") or "")
    return raw.replace("T", " ").replace("Z", "").strip()


def decisions_from_comments(comments, index):
    """Yetkili yorumların ilk satırı. Aynı anahtarda zamanı geç olan karar kalır. Bilinmeyen grup yazılmaz."""
    chosen = {}
    ordered = sorted(comments or [], key=lambda c: _comment_stamp(c))
    for comment in ordered:
        if not comment_authorized(comment):
            continue
        body = comment.get("body") or ""
        first = body.strip().splitlines()[0] if body.strip() else ""
        parsed = parse_decision(first, index or {})
        if not parsed or parsed["verdict"] not in ("doğru", "hatalı") or not parsed["keys"]:
            continue
        record = {"verdict": parsed["verdict"], "reason": (parsed.get("reason") or "")[:MAX_REASON],
                  "comment_url": comment.get("html_url") or "", "author": (comment.get("user") or {}).get("login") or "",
                  "decided_at": _comment_stamp(comment)}
        for key in parsed["keys"]:
            if key:
                chosen[key] = {"key": key, **record}
    return [chosen[k] for k in sorted(chosen)]


def load_decisions(archive):
    """Hazine `decisions` tablosu. Tablo yoksa boş: sayılar değişmez, dosyaya yazılmaz."""
    path = Path(archive)
    if _atomic_journal_path(path).exists():
        recover_pending_atomic_replace(path)
    if not path.exists():
        return []
    with open_archive_db(path, read_only=True) as db:
        if "decisions" not in _tables(db):
            return []
        cols = ("key", "verdict", "reason", "comment_url", "author", "decided_at")
        return [dict(zip(cols, row)) for row in db.execute(
            "SELECT key, verdict, reason, comment_url, author, decided_at FROM decisions").fetchall()]


def save_decisions(archive, rows):
    """Tabloyu yorumlardan kurulan kümeyle değiştirir. Karar yoksa ve tablo da yoksa dosyaya dokunulmaz."""
    path = Path(archive)
    if _atomic_journal_path(path).exists():
        rec = recover_pending_atomic_replace(path)
        raise RuntimeError(
            f"Yarım kalmış önceki atomik işlem tespit edildi ve kurtarıldı; otomatik normal yazmaya devam edilmedi "
            f"(stage=save_decisions:kurtarma, file={path.name}, op_id={rec['op_id']}, action={rec['action']})"
        )
    if not path.exists():
        return 0
    with open_archive_db(path) as db:
        if not rows and "decisions" not in _tables(db):
            return 0
        db.execute(DECISIONS_DDL)
        db.execute("DELETE FROM decisions")
        if rows:
            db.executemany("INSERT INTO decisions VALUES (?,?,?,?,?,?)",
                           [[r["key"], r["verdict"], r.get("reason") or "", r.get("comment_url") or "",
                             r.get("author") or "", r.get("decided_at") or None] for r in rows])
        db.execute("CHECKPOINT")
    return len(rows)


def _review_issue(issue):
    labels = []
    for lab in issue.get("labels") or []:
        labels.append(lab.get("name") if isinstance(lab, dict) else lab)
    return issue.get("title") == TITLE or LABEL in labels


def fetch_comments(api, number):
    out = []
    for page in range(1, 6):
        batch = api.request("GET", f"/issues/{int(number)}/comments?per_page=100&page={page}")
        if not isinstance(batch, list):
            raise RuntimeError("yorum listesi gelmedi")
        out.extend(batch)
        if len(batch) < 100:
            break
    return out


def sync_decisions(archive, api=None, issue_number=REVIEW_ISSUE):
    """Issue yorumlarını okur (yazmaz) ve hazineye işler. Eşleşmeyen issue tabloyu silmez."""
    if api is None:
        from app.pdf_tables import GitHub
        api = GitHub(os.environ.get("GITHUB_TOKEN", ""), os.environ.get("GITHUB_REPOSITORY", GitHub.REPO))
    number = int(issue_number)
    issue = api.request("GET", f"/issues/{number}")
    if not isinstance(issue, dict) or not _review_issue(issue):
        print("CONSISTENCY_DECISIONS issue eşleşmedi")
        return []
    comments = fetch_comments(api, number)
    # Grup kimlikleri karar uygulanmamış sıçramalardan çıkar. Saklanan satırlarda kararlı kayıtlar artık
    # 'sıçrama işaretli' değildir; index yalnız onlardan kurulsaydı grup kararı bir sonraki okumada düşer,
    # sayılar her çalıştırmada gidip gelirdi.
    rows = evaluate_archive(archive)
    if not rows:
        rows, _summary = load_saved(archive)
    index = group_jumps(rows or []).get("index") or {}
    decided = decisions_from_comments(comments, index)
    save_decisions(archive, decided)
    print("CONSISTENCY_DECISIONS " + json.dumps({"issue": number, "decisions": len(decided)}, ensure_ascii=False))
    return decided


def parse_decision(line, index):
    """Karar satırını satır anahtarlarına açar. Bu işlev yorum okumaz; kalıcılık `sync_decisions` işindedir.

    `doğru: <anahtar>` tek anahtara uygulanır; anahtarın geri kalanı satırın sonuna kadardır
    (kaynak adında boşluk olabilir). `hatalı:` nedeni boşlukla ayrıldığı için anahtar ters tırnak
    içinde yazılır: `hatalı: `<anahtar>` <neden>`. `doğru: grup:<kimlik>` ve
    `hatalı: grup:<kimlik> <neden>` o gruptaki her anahtara açılır. Bilinmeyen grup kimliği
    anahtar üretmez. Issue kapanması liste boşalınca olur.
    """
    match = _DECISION_HEAD.match((line or "").strip())
    if not match or not match.group(2).strip():
        return None
    verdict, rest = match.group(1), match.group(2).strip()
    reason = ""
    if rest.startswith("`"):
        end = rest.find("`", 1)
        if end < 0:
            return None
        token, reason = rest[1:end].strip(), rest[end + 1:].strip()
    elif rest.startswith("grup:"):
        token, _, reason = rest.partition(" ")
    elif verdict == "doğru":
        token = rest
    else:
        token, _, reason = rest.partition(" ")
    if not token:
        return None
    if token.startswith("grup:"):
        keys = list(index.get(token[len("grup:"):], []))
    else:
        keys = [token]
    return {"verdict": verdict, "token": token, "reason": reason.strip(), "keys": keys}


def _fail_row(r):
    return (f"| {r['status']} | {r.get('province')} | {r.get('product_name') or r.get('product_code')} | {r.get('year')} | "
            f"{r.get('metric')} | {r.get('value')} {r.get('unit')} | {r.get('reason')} | `{r.get('key')}` |")


def _wide_row(g):
    indicator = g["metric_label"] + (f", {g['unit']}" if g.get("unit") else "")
    return (f"| {JUMP} | {g['year']} | {g['label']} | {indicator} | {g['province_count']} | {g['direction']} | "
            f"oran {g['median']:.2f} | {', '.join(g['examples'])} | aynı yıl {g['province_count']} ilde | "
            f"`doğru: grup:{g['id']}` |")


def _ind_row(g):
    return (f"| {JUMP} | {g['province']} | {g['label']} | {g['year_count']} | {g['extreme']} | `doğru: grup:{g['id']}` |")


def _wide_header(grouped):
    return ["", f"### Yaygın sıçramalar (aynı yıl, aynı ürün, aynı gösterge, aynı yön; en az {grouped['min_provinces']} il)",
            "", "Neden ve olay adı yazılmaz. Not sütunu yalnız aynı yıl kaç ilde olduğunu söyler. "
            "Medyan değişim, il başına bir yıldan yıla oranın iller arasındaki medyanıdır.", "",
            "| Durum | Yıl | Ürün | Gösterge | İl sayısı | Yön | Medyan değişim | Örnek iller | Not | Karar |",
            "|---|---|---|---|---|---|---|---|---|---|"]


def _ind_header():
    return ["", "### Kalan sıçramalar (il × ürün)", "",
            "Yaygın eşiğin altındaki sıçramalar. Satır başına il ve ürün: kaç yılda görüldüğü ve en büyük sapma.", "",
            "| Durum | İl | Ürün | Yıl sayısı | En büyük sapma | Karar |", "|---|---|---|---|---|---|"]


def _fit_sections(head, sections, footer, limit):
    """Öncelik sırasındaki bölümleri karakter sınırına sığdırır. Düşük öncelikli satırlar düşer."""
    def cost(lines):
        return sum(len(x) + 1 for x in lines)

    budget = limit - 220
    used = cost(head) + cost(footer)
    cuts = []
    for header, rows in sections:
        if not rows or used + cost(header) > budget:
            cuts.append(0)
            continue
        used += cost(header)
        n = 0
        for row in rows:
            row_cost = len(row) + 1
            if used + row_cost > budget:
                break
            used += row_cost
            n += 1
        if n == 0:
            used -= cost(header)
        cuts.append(n)

    def build(notes):
        lines = list(head)
        for (header, rows), n in zip(sections, cuts):
            if n:
                lines.extend(header)
                lines.extend(rows[:n])
        if notes:
            lines += ["", "*Kısaltma:* " + " ".join(notes)]
        lines.extend(footer)
        return "\n".join(lines) + "\n"

    def notes_for():
        out = []
        for (_, rows), n in zip(sections, cuts):
            if rows and n < len(rows):
                out.append(f"{n}/{len(rows)} satır gösterildi; kalanı tam raporda.")
        return out

    text = build(notes_for())
    while len(text) > limit:
        for i in range(len(cuts) - 1, -1, -1):
            if cuts[i] > 0:
                cuts[i] -= 1
                break
        else:
            break
        text = build(notes_for())
    return text


def _issue_lines(results, s, cfg, grouped):
    review = [r for r in results if r.get("status") in REVIEW]
    by_reason = Counter((r["status"], r.get("metric")) for r in review)
    fails = sorted((r for r in review if r["status"] == FAILED),
                   key=lambda r: (str(r.get("province") or ""), str(r.get("product_code") or ""), str(r.get("year") or "")))
    limits = ", ".join(f"{k} {v[0]}–{v[1]}" for k, v in cfg["jump"]["limits"].items())
    head = ["> Otomatik liste. Bu değerler resmî kaynakta birebir yazıyor ama iç tutarlılık testinden kaldı ya da yıldan yıla "
            "aşırı değişti; **A1 'kaynakla eşleşti ve tutarlı' sayısına girmez.** Editör kararı: yorumun ilk satırına "
            "`doğru: <anahtar>` (değer gerçek; sayılabilir) ya da `hatalı: <anahtar> <neden>` yazın. "
            "Anahtar boşluk içeriyorsa tablodaki gibi ters tırnak içinde yazılır. "
            "Grup kararı aynı biçimdedir ve o gruptaki her satır anahtarına açılır: "
            "`doğru: grup:<kimlik>` ya da `hatalı: grup:<kimlik> <neden>`. "
            "Tek anahtar biçimi durur. Depo sahibinin kararı hazine `decisions` tablosuna yazılır; sonraki karar öncekini ezer. "
            "Doğru kayıt eşleşti sayılır, hatalı kayıt sayılardan çıkarılıp ayrıca işaretlenir. Liste boşalınca issue kapanır.", "",
            f"**Özet:** eşleşti ve tutarlı {s['eşleşti_ve_tutarlı']}, testten kaldı {s['testten_kaldı']}, "
            f"sıçrama işaretli {grouped['jumps']}, {grouped['groups']} grupta "
            f"({len(grouped['widespread'])} yaygın, {len(grouped['individual'])} il×ürün), "
            f"test edilemedi {s['test_edilemedi']}"
            + (" (" + ", ".join(f"{k} {v}" for k, v in s["test_edilemedi_nedenleri"].items()) + ")"
               if s.get("test_edilemedi_nedenleri") else "")
            + f". İl toplamı testi: {s['il_toplamı_testi']}.",
            f"**A1 kapsamı ({s['kapsam']['yıllar']}; ürün listesi {s['kapsam']['ürün_listesi']}):** hücre %{s['kapsam']['hücre']['yüzde']} "
            f"({s['kapsam']['hücre']['kapsanan']}/{s['kapsam']['hücre']['üretimi_olan']}), 81 ilin %{s['kapsam']['il']['yüzde_81']}'i tam kapsandı, "
            f"{s['kapsam']['ürün']['toplam']} ürünün %{s['kapsam']['ürün']['yüzde']}'i tam kapsandı. "
            + threshold_clause((s["kapsam"].get("eşik") or {}).get("oran"),
                               (s["kapsam"].get("eşik") or {}).get("il"),
                               (s["kapsam"].get("eşik") or {}).get("ürün"))
            + (f"Bunun {s['kapsam']['hücre']['alan_ve_üretimle']} hücresi verimi yayımlanmayan sebzelerde alan ve üretimle "
               "kapsandı (editör kararı; türetme testi uygulanamaz). " if s["kapsam"]["hücre"].get("alan_ve_üretimle") else "")
            + "Kayıt sayısı bilgi amaçlıdır, hedef kapsamdır.",
            "**Dürüst not:** MEDAS verimi üretim/alan bölümünden türetilir; verim testi bağımsız doğrulama değildir, yalnızca "
            "aktarım ve birim hatasını (dekar–hektar, ton–kg, yuvarlama) yakalar. Anlamlı iç test, 81 il verisiyle il toplamı ≈ "
            "Türkiye toplamıdır.",
            f"**Eşikler:** türetme: üretim ve alan ±{cfg['ratio']['rounding_half_unit']} (alt sınır 0); "
            f"bu aralıktan gelen verim yayımlanan verime aynı payla half-up uyar; "
            f"sıçrama aralıkları {limits}; yaygın grup eşiği {grouped['min_provinces']} il "
            f"(örnek il sayısı {grouped['example_provinces']}).", "",
            "**Dağılım:** " + (", ".join(f"{st} / {m}: {n}" for (st, m), n in sorted(by_reason.items())) or "yok")]
    if s.get("editör_doğru") or s.get("editör_hatalı"):
        head.append(f"**Editör kararı:** doğru {s.get('editör_doğru', 0)} (eşleşti sayılır), "
                    f"hatalı {s.get('editör_hatalı', 0)} (eşleşti, kaldı ve sıçrama sayılarına girmez).")
    sections = []
    if fails:
        sections.append((["", "### Tutarlılık testinden kalanlar", "",
                          "| Durum | İl | Ürün | Yıl | Ölçü | Değer | Neden | Anahtar |",
                          "|---|---|---|---|---|---|---|---|"], [_fail_row(r) for r in fails]))
    flagged = sorted((r for r in results if r.get("status") == EDITOR_BAD),
                     key=lambda r: (str(r.get("province") or ""), str(r.get("product_code") or ""), str(r.get("year") or "")))
    if flagged:
        sections.append((["", "### Editör hatalı saydı", "",
                          "Bu kayıtlar eşleşti, kaldı ve sıçrama sayılarına girmez. Kapsamda hücreyi tutarlı saydırmaz.", "",
                          "| Durum | İl | Ürün | Yıl | Ölçü | Değer | Neden | Anahtar |",
                          "|---|---|---|---|---|---|---|---|"], [_fail_row(r) for r in flagged]))
    if grouped["widespread"]:
        sections.append((_wide_header(grouped), [_wide_row(g) for g in grouped["widespread"]]))
    if grouped["individual"]:
        sections.append((_ind_header(), [_ind_row(g) for g in grouped["individual"]]))
    return head, sections, fails


def threshold_clause(oran, provinces, products):
    """Tam kapsanan yüzdenin yanındaki eşik sayısı. Eşik config'tedir; cümle neden kurmaz."""
    if provinces is None or products is None:
        return ""
    shown = f"{100 * float(oran):g}" if isinstance(oran, (int, float)) else "90"
    return f"Hücrelerinin en az %{shown}'ı kapsanan il {provinces}, ürün {products}. "


def render(results, s=None, body_limit=GITHUB_BODY_MAX):
    """Editör issue özeti. Testten kalanlar önce, sonra yaygın sıçrama grupları, sonra il × ürün.

    Gövde body_limit karakterin altında kalır (varsayılan GitHub sınırının altı). Tam liste hazinede
    ve render_report çıktısındadır. Gruplama tabloya yazılmaz.
    """
    s = s or summary(results)
    cfg = rules()
    grouped = group_jumps(results, cfg)
    head, sections, fails = _issue_lines(results, s, cfg, grouped)
    body = _fit_sections(head, sections, ["", _FULL_NOTE], body_limit)
    flagged = any(r.get("status") == EDITOR_BAD for r in results)
    return body, bool(fails or grouped["jumps"] or flagged)


def render_report(results, s=None):
    """Tam grup raporu: her yaygın grubun illeri ve her grubun satır anahtarları. Issue'ya yazılmaz."""
    s = s or summary(results)
    cfg = rules()
    grouped = group_jumps(results, cfg)
    head, sections, _fails = _issue_lines(results, s, cfg, grouped)
    lines = list(head)
    for header, rows in sections:
        # Issue tablosu yerine, yaygın ve tekil grupların anahtarlarını da dök
        lines.extend(header)
        lines.extend(rows)
    if grouped["widespread"]:
        lines += ["", "### Yaygın grupların illeri ve anahtarları", ""]
        for g in grouped["widespread"]:
            lines.append(f"**{g['id']}** — iller: {', '.join(g['provinces'])}")
            lines += [f"- `{k}`" for k in g["keys"]]
    if grouped["individual"]:
        lines += ["", "### İl × ürün gruplarının anahtarları", ""]
        for g in grouped["individual"]:
            years = ", ".join(g["years"]) or "yıl yok"
            lines.append(f"**{g['id']}** — yıllar: {years}")
            lines += [f"- `{k}`" for k in g["keys"]]
    lines += ["", _FULL_NOTE]
    return "\n".join(lines) + "\n"


def load_saved(archive):
    """Editör issue'su ve hedef raporu: eski tabloyu taşır, sonra ayrı dosyadaki sonucu okur."""
    migrate_legacy(archive)
    summary, rows = read_saved(archive=archive)
    if _atomic_journal_path(archive).exists():
        recover_pending_atomic_replace(archive)
    if summary is None and Path(archive).exists():
        with open_archive_db(archive, read_only=True) as db:
            if _has_store(db):
                return stored(db), store_summary(db)
    return rows or [], summary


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
    r.add_argument("--review", help="Tam grup raporu (markdown); issue gövdesi değildir")
    i = sub.add_parser("issue")
    i.add_argument("--archive", required=True)
    d = sub.add_parser("decisions")
    d.add_argument("--archive", required=True)
    d.add_argument("--issue", type=int, default=REVIEW_ISSUE)
    cs = sub.add_parser("check-sizes")
    cs.add_argument("--dir", required=True, dest="archive_dir")
    cs.add_argument("--stage", required=True)
    cs.add_argument("--required", action="append", default=[])
    cs.add_argument("--optional", action="append", default=[])
    cs.add_argument("--limit", type=int, default=HARD_SIZE_LIMIT)
    cs.add_argument("--no-enforce", action="store_true")
    sh = sub.add_parser("shrink")
    sh.add_argument("--archive", required=True)
    sh.add_argument("--limit", type=int, default=SHRINK_AT)
    sh.add_argument("--hard-limit", type=int, default=HARD_SIZE_LIMIT)
    # Parquet geçişi sonrası: çalışma kopyası data dalına yazılmaz, 90 MB'ı aşabilir. Sıkıştırma yine denenir; sonuç
    # sınır üstünde kalırsa (özgün dosya yedekten korunmuş olarak) uyarı düşer, iş durmaz. Sınırı data-kapisi uygular.
    sh.add_argument("--no-enforce", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "check-sizes":
        req = tuple(a.required)
        opt = tuple(a.optional) if (a.required or a.optional) else ARCHIVE_FILES
        check_archive_sizes(a.archive_dir, stage=a.stage, required=req, optional=opt,
                            hard_limit=a.limit, enforce=not a.no_enforce)
        return
    if a.cmd == "shrink":
        try:
            shrink_if_large(a.archive, limit=a.limit, hard_limit=a.hard_limit)
        except RuntimeError as e:
            if not (a.no_enforce and str(e).startswith(SHRINK_LIMIT_ERROR)):
                raise
            print(f"::warning::Çalışma kopyası sıkıştırma sonrası sınır üstünde (data dalına yazılmaz): {e}")
        return
    if not Path(a.archive).exists():
        print("CONSISTENCY hazine yok")
        return
    if a.cmd == "decisions":
        sync_decisions(a.archive, issue_number=a.issue)
        return
    if a.cmd == "run":
        results, s = run(a.archive)
        if a.review:
            Path(a.review).write_text(render_report(results, s), encoding="utf-8")
        try:  # Parquet geçişine (14 Aralık sonrası) kadar köprü: hazine 90 MB sınırına yaklaşmasın.
            shrink_if_large(a.archive)
        except Exception as e:  # sıkıştırma hatası çalışmayı durdurmaz; eski dosya yerinde kalır
            print(f"::warning::Hazine sıkıştırılamadı: {e}")
        return
    rows, saved = load_saved(a.archive)
    from app.pdf_tables import GitHub
    body, needed = render(rows, saved)
    print("CONSISTENCY_ISSUE", sync_issue(GitHub(os.environ.get("GITHUB_TOKEN", ""), os.environ.get("GITHUB_REPOSITORY", GitHub.REPO)),
                                          body, needed))


if __name__ == "__main__":
    main()
