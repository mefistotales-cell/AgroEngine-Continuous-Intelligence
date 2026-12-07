"""Ekonomik analiz motoru: yatırım maliyeti, NBD (NPV), İVO (IRR), geri ödeme ve Monte Carlo belirsizlik analizi.

Bağımlılıksız (yalnızca Python standart kütüphanesi). Her girdi kaynaklıdır ve türü açıkça yazılır:
  "ölçülmüş"  — resmî istatistik, saha denemesi, fatura/teklif gibi doğrudan gözlem
  "varsayım"  — editörün kaynaklı varsayımı (ör. benzer ülkedeki etki oranı)
Hesaplanan her değer "hesaplanan" olarak işaretlenir. Kaynaksız girdi kabul edilmez; sayı uydurulmaz.

Girdi biçimi (her parametre):
  {"value": 120, "low": 90, "high": 150, "kind": "varsayım", "source": "https://...", "note": "..."}
low/high verilmezse parametre belirsizlik analizinde sabit tutulur.
"""
import math
import random
from decimal import Decimal

from app.comparison.gaps import valid_source

KINDS = {"ölçülmüş", "varsayım"}
CURRENCIES = {"TRY", "USD", "EUR"}
REQUIRED = ("capex", "years", "discount_rate")
BENEFITS = ("yield_gain", "price", "cost_saving", "opex_change")


def param(case, name, required=False):
    p = case.get("params", {}).get(name)
    if p is None:
        if required:
            raise ValueError(f"Ekonomik girdi eksik: {name}")
        return None
    for key in ("value", "kind", "source"):
        if p.get(key) in (None, ""):
            raise ValueError(f"{name}: '{key}' zorunlu")
    if p["kind"] not in KINDS:
        raise ValueError(f"{name}: tür 'ölçülmüş' ya da 'varsayım' olmalı")
    if not valid_source(p["source"]):
        raise ValueError(f"{name}: geçerli https kaynak gerekli")
    value = float(p["value"])
    low, high = float(p.get("low", value)), float(p.get("high", value))
    if not (low <= value <= high) or not all(math.isfinite(x) for x in (low, value, high)):
        raise ValueError(f"{name}: low ≤ value ≤ high olmalı")
    return {"value": value, "low": low, "high": high, "kind": p["kind"], "source": p["source"]}


def validate(case):
    if case.get("currency") not in CURRENCIES:
        raise ValueError("Para birimi TRY, USD veya EUR olmalı")
    if not case.get("unit"):
        raise ValueError("Birim gerekli (ör. 'da', 'işletme', 'baş')")
    params = {n: param(case, n, n in REQUIRED) for n in (*REQUIRED, *BENEFITS)}
    if params["years"]["value"] < 1 or params["years"]["value"] > 30:
        raise ValueError("years 1–30 olmalı")
    if not (0 <= params["discount_rate"]["value"] < 1):
        raise ValueError("discount_rate 0–1 arası oran olmalı (ör. 0.25)")
    if params["yield_gain"] and not params["price"]:
        raise ValueError("yield_gain için price gerekli")
    if not any(params[n] for n in ("yield_gain", "cost_saving")):
        raise ValueError("Fayda girdisi yok: yield_gain+price ya da cost_saving gerekli")
    return params


def annual_benefit(v):
    """Yıllık net fayda = verim artışı × fiyat + maliyet tasarrufu − ek işletme gideri."""
    gain = (v.get("yield_gain") or 0) * (v.get("price") or 0)
    return gain + (v.get("cost_saving") or 0) - (v.get("opex_change") or 0)


def npv(rate, flows):
    return sum(f / (1 + rate) ** t for t, f in enumerate(flows))


def irr(flows, lo=-0.99, hi=10.0, tol=1e-7):
    """İç verim oranı (ikiye bölme). İşaret değişimi yoksa None."""
    f_lo, f_hi = npv(lo, flows), npv(hi, flows)
    if f_lo * f_hi > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = npv(mid, flows)
        if abs(f_mid) < tol:
            return mid
        if f_lo * f_mid < 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def payback(flows, rate=None):
    """Geri ödeme yılı (kesirli). rate verilirse iskontolu. Süre içinde geri ödemezse None."""
    total = 0.0
    for t, f in enumerate(flows):
        f = f / (1 + rate) ** t if rate else f
        if total < 0 <= total + f and t > 0:
            return round(t - 1 + (-total / f if f else 0), 2)
        total += f
    return None


def flows(v):
    years = int(round(v["years"]))
    return [-v["capex"]] + [annual_benefit(v)] * years


def evaluate(v):
    f = flows(v)
    rate = v["discount_rate"]
    r = irr(f)
    return {"annual_benefit": round(annual_benefit(v), 2), "npv": round(npv(rate, f), 2),
            "irr": None if r is None else round(r, 4), "payback_years": payback(f), "discounted_payback_years": payback(f, rate)}


def triangular(rng, p):
    return p["value"] if p["low"] == p["high"] else rng.triangular(p["low"], p["high"], p["value"])


def monte_carlo(params, n=5000, seed=42):
    """Üçgen dağılımlı Monte Carlo; sonuçlar varsayım aralıklarına dayanır, olasılık tahmini değildir."""
    rng = random.Random(seed)
    npvs, paybacks = [], []
    for _ in range(n):
        v = {k: triangular(rng, p) for k, p in params.items() if p}
        res = evaluate(v)
        npvs.append(res["npv"])
        paybacks.append(res["payback_years"])
    npvs.sort()
    q = lambda xs, p: xs[min(len(xs) - 1, int(p * len(xs)))]
    paid = sorted(x for x in paybacks if x is not None)
    return {"runs": n, "seed": seed, "npv_p10": round(q(npvs, 0.10), 2), "npv_p50": round(q(npvs, 0.50), 2),
            "npv_p90": round(q(npvs, 0.90), 2), "share_npv_positive": round(sum(x > 0 for x in npvs) / n, 3),
            "share_paid_back": round(len(paid) / n, 3), "payback_p50": q(paid, 0.5) if paid else None,
            "label": "Varsayım aralıklarına dayalı simülasyon; gerçek olasılık değildir."}


def sensitivity(params):
    """Tek değişkenli duyarlılık: her parametre low/high iken NBD değişimi (en etkiliden aza)."""
    base = {k: p["value"] for k, p in params.items() if p}
    out = []
    for k, p in params.items():
        if not p or p["low"] == p["high"]:
            continue
        lo = evaluate(base | {k: p["low"]})["npv"]
        hi = evaluate(base | {k: p["high"]})["npv"]
        out.append({"param": k, "npv_low": lo, "npv_high": hi, "swing": round(abs(hi - lo), 2)})
    return sorted(out, key=lambda x: -x["swing"])


def analyze(case, runs=5000):
    """Tam ekonomik analiz; girdiler kaynaklı ve türleri işaretli, çıktılar 'hesaplanan'."""
    params = validate(case)
    base = evaluate({k: p["value"] for k, p in params.items() if p})
    return {"case": case.get("name"), "currency": case["currency"], "unit": case["unit"], "period": case.get("period"),
            "inputs": {k: p for k, p in params.items() if p},
            "result": base | {"label": "hesaplanan"},
            "uncertainty": monte_carlo(params, runs),
            "sensitivity": sensitivity(params),
            "measured_inputs": sorted(k for k, p in params.items() if p and p["kind"] == "ölçülmüş"),
            "assumed_inputs": sorted(k for k, p in params.items() if p and p["kind"] == "varsayım"),
            "decimal_check": str(Decimal(str(base["npv"]))),
            "publish_enabled": False}
