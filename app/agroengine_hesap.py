"""AgroEngine hesabı: dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı).

Yedi bileşen: gübre, mazot, ilaç, tohum, işçilik, sulama, kira. Ürün ve il yapılandırmadan gelir; ürüne özel kod yoktur.
Kurallar:
- Her fiyat, miktar ve dönüşüm kaynağını (adres, yayıncı, tarih) ve belgeden birebir alıntıyı taşır.
- Eşleşme: anahtar (`mazot:lt`), birim, bölge ve yıl uyuşmalı. Tek izinli yerleşik dönüşümler: ton→kg, kuruş→TL, hektar→dekar.
  Kaynaklı dönüşümler `config/agroengine_donusumler.json` içindedir: gübre besin yüzdeleri (saf besin ↔ ticari gübre), gün→saat, Tarım-GFE yıllık değişimleri.
- Fiyat yılı miktarın dönemi dışındaysa Tarım-GFE değişimiyle "endekslenmiş" değere çevrilir (alt endeks varsa o, yoksa genel); özgün fiyat ve tarih korunur.
  Endeks yoksa bileşen eksik sayılır.
- Aynı anahtarda birden çok aday fiyat sessizce seçilmez: aralık (düşük-yüksek) olarak raporlanır.
- Hesap hiçbir zaman hata fırlatmaz: eksik/geçersiz girdi, birim uyuşmazlığı, boş yapılandırma ya da sıfıra bölme durumunda bileşen
  için açık bir neden (`gaps`) yazılır. Eksik bileşen varsa tam toplam yoktur; eşleşen bileşenlerin kısmi toplamı ayrı verilir.
- Sonuç "AgroEngine hesabı (resmî değil)" etiketlidir, resmî ve ara kaynak değerlerinden ayrıdır, "maliyet verisi olan il" kapsamına SAYILMAZ.

Kullanım:
    python -m app.agroengine_hesap check
    python -m app.agroengine_hesap calculate --province Adana --crop pamuk
    python -m app.agroengine_hesap gaps [--province Adana]     # tüm ürünler için bileşen bazında boşluk raporu
"""
import json
import math
import re
import sys
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config"
PATH = CONFIG / "agroengine_hesap.json"
PRICES_PATH = CONFIG / "agroengine_girdi_fiyatlari.json"
CONV_PATH = CONFIG / "agroengine_donusumler.json"
CROPS_PATH = CONFIG / "agrovoc_concepts.json"
LABEL = "AgroEngine hesabı (resmî değil)"
COUNTS_TOWARD_PROVINCE_COVERAGE = False
IMPLICIT_RENT_ID = "kira:1-dekar"
COMPONENTS = ("gübre", "mazot", "ilaç", "tohum", "işçilik", "sulama", "kira")
HA_PER_DA = 10  # 1 hektar = 10 dekar (tanım)


def _read(path, default):
    try:
        v = json.loads(Path(path).read_text(encoding="utf-8"))
        return v if isinstance(v, type(default)) else default
    except (OSError, ValueError):
        return default


def load(path=PATH):
    return _read(path, {})


def load_prices(path=PRICES_PATH):
    return _read(path, {})


def load_conversions(path=CONV_PATH):
    return _read(path, {})


def crop_keys():
    """AgroEngine ürün anahtarları (23): config/agrovoc_concepts.json."""
    return sorted(_read(CROPS_PATH, {}).get("concepts", {}))


def _num(x):
    """Sonlu, pozitif sayı ya da None (bool ve metin sayılmaz)."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    return float(x) if math.isfinite(x) and x > 0 else None


def _split(unit):
    if not isinstance(unit, str) or "/" not in unit:
        return None, None
    a, _, b = unit.partition("/")
    return (a.strip() or None), (b.strip() or None)


def years(period):
    """'2020-2021' → {2020, 2021}; '2016' → {2016}; okunamazsa None (dönem belirsiz)."""
    s = str(period).strip()
    m = re.fullmatch(r"(\d{4})-(\d{4})", s)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return set(range(a, b + 1)) if a <= b else None
    m = re.fullmatch(r"(\d{4})", s)
    return {int(m.group(1))} if m else None


def per_da(q):
    """Miktar → (dekar başına değer, birim) ya da None (geçersiz). Hektar → dekar tam bölme."""
    v = _num(q.get("value")) if isinstance(q, dict) else None
    unit, area = _split(q.get("unit") if isinstance(q, dict) else None)
    if v is None or unit is None:
        return None
    if area == "da":
        return v, unit
    if area == "ha":
        return v / HA_PER_DA, unit
    return None


def _money_factor(unit):
    money, per = _split(unit)
    return {"TL": 1.0, "kuruş": 0.01}.get(money), per


def _per_factor(per, target, conv):
    """Fiyatın 'per' birimini hedef birime çeviren çarpan: (çarpan, not) ya da None. Yerleşik: ton→kg; kaynaklı: config."""
    if per == target:
        return 1.0, None
    if (per, target) == ("ton", "kg"):
        return 1 / 1000, None
    for c in conv.get("unit_conversions", []):
        d = _num(c.get("divide_by"))
        if c.get("from_per") == per and c.get("to_per") == target and d:
            return 1 / d, f"{per}→{target} dönüşümü ({c.get('id')}): {c.get('valid_for', '')}"
    return None


def _src_ok(e, sources):
    s = sources.get(e.get("source") or e.get("document"))
    return bool(isinstance(s, dict) and s.get("url") and s.get("publisher") and s.get("published")
                and e.get("quote") and e.get("value_text") and str(e["value_text"]) in str(e["quote"]))


def has_source(entry, sources):
    return _src_ok(entry, sources) if isinstance(entry, dict) else False


def _norm_price(p, sources, issues):
    """Fiyat kaydını düzenler; geçersizse None ve neden `issues` içinde."""
    pid = p.get("id", "?") if isinstance(p, dict) else "?"
    if not isinstance(p, dict):
        issues.append({"price_id": pid, "reason": "fiyat kaydı sözlük değil"})
        return None
    v, (f, per) = _num(p.get("value")), _money_factor(p.get("unit"))
    if v is None or f is None or per is None or not p.get("key") or not p.get("component") or not isinstance(p.get("year"), int) or not p.get("region"):
        issues.append({"price_id": pid, "reason": "geçersiz fiyat kaydı (değer, birim, anahtar, bileşen, yıl ya da bölge eksik)"})
        return None
    if not _src_ok(p, sources):
        issues.append({"price_id": pid, "reason": "fiyat kaynaksız ya da alıntısız"})
        return None
    return {"id": pid, "component": p["component"], "key": p["key"], "per": per, "low": v * f, "high": v * f, "year": p["year"], "region": p["region"],
            "date": p.get("date"), "ids": [pid], "labels": [], "adjusted": False, "orig": None, "notes": [], "item": p.get("item")}


def _derive_nutrients(prices, conv, issues):
    """Ticari gübre fiyatından saf besin (N, P2O5) fiyatı: aynı yıl ve bölge içinde, kaynaklı besin yüzdeleriyle.
    Fosfor için aralık: düşük = DAP'taki azot, saf azot fiyatıyla kredilendikten sonra; yüksek = kredisiz."""
    out = []
    ferts = {f.get("id"): f for f in conv.get("fertilizers", []) if isinstance(f, dict)}
    groups = {}
    for p in prices:
        if p["key"].startswith("gübre:") and p["key"][6:] in ferts and p["per"] in ("kg", "ton"):
            groups.setdefault((p["year"], p["region"]), []).append(p)
    for (yr, region), ps in groups.items():
        n_low = n_high = None
        n_ids = []
        for p in ps:
            f = ferts[p["key"][6:]]
            n, pp, kk = _num(f.get("n_pct")), _num(f.get("p2o5_pct")), _num(f.get("k2o_pct"))
            if n and not pp and not kk:
                kg = p["low"] / (1000 if p["per"] == "ton" else 1)
                cost = kg / (n / 100)
                n_low = cost if n_low is None else min(n_low, cost)
                n_high = cost if n_high is None else max(n_high, cost)
                n_ids.append((p, f))
        if n_low is not None:
            out.append(_nutrient("gübre:saf_azot", ps and "gübre", yr, region, n_low, n_high, n_ids, "saf azot (N), saf azotlu gübre fiyatından"))
        for p in ps:
            f = ferts[p["key"][6:]]
            pp, n = _num(f.get("p2o5_pct")), _num(f.get("n_pct")) or 0.0
            if not pp:
                continue
            kg = p["low"] / (1000 if p["per"] == "ton" else 1)
            high = kg / (pp / 100)
            low = high
            note = "azot kredisi uygulanmadı (saf azot fiyatı yok)"
            if n_low is not None and n:
                cand = (kg - (n / 100) * n_low) / (pp / 100)
                if cand > 0:
                    low, note = cand, "düşük uç: gübredeki azot, saf azot fiyatıyla kredilendi; yüksek uç: kredisiz"
            out.append(_nutrient("gübre:saf_fosfor", "gübre", yr, region, low, high, [(p, f)], "saf fosfor (P2O5), " + note))
    for d in out:
        if not (d["low"] > 0 and d["high"] >= d["low"]):
            issues.append({"price_id": d["id"], "reason": "türetilmiş saf besin fiyatı geçersiz"})
    return [d for d in out if d["low"] > 0 and d["high"] >= d["low"]]


def _nutrient(key, comp, yr, region, low, high, pairs, note):
    ids = [p["id"] for p, _ in pairs]
    return {"id": f"türetilmiş:{key}:{yr}:{region}:{'+'.join(ids)}", "component": comp, "key": key, "per": "kg saf besin", "low": low, "high": high, "year": yr,
            "region": region, "date": pairs[0][0].get("date"), "ids": ids, "labels": ["dönüştürülmüş"], "adjusted": False, "orig": None,
            "notes": [note + "; besin yüzdesi kaynağı: " + ", ".join(f"{f.get('id')}={f.get('value_text')} ({f.get('source')})" for _, f in pairs)], "item": note}


def _index_ratio(group, y0, y1, conv):
    """y0 → y1 Tarım-GFE oranı: (oran, not) ya da (None, neden). Alt endeks yoksa genel endeks (not düşülür)."""
    steps = [s for s in conv.get("index_steps", []) if isinstance(s, dict)]

    def chain(g):
        r, y, seen = 1.0, y0, 0
        while y != y1 and seen < 50:
            seen += 1
            up = next((s for s in steps if s.get("group") == g and s.get("from_year") == y and y < y1 and _num(s.get("change_pct")) is not None), None)
            if up:
                r *= 1 + up["change_pct"] / 100
                y = up["to_year"]
                continue
            down = next((s for s in steps if s.get("group") == g and s.get("to_year") == y and y > y1 and _num(s.get("change_pct")) is not None), None)
            if down:
                r /= 1 + down["change_pct"] / 100
                y = down["from_year"]
                continue
            return None
        return r if y == y1 else None
    r = chain(group)
    if r is not None:
        return r, f"Tarım-GFE '{group}' alt endeksi"
    if group != "genel":
        r = chain("genel")
        if r is not None:
            return r, f"'{group}' alt endeksi yok, genel Tarım-GFE kullanıldı"
    return None, f"Tarım-GFE değişimi yok ({y0}→{y1})"


def _implicit_rent_quantity():
    return {"id": IMPLICIT_RENT_ID, "source": None, "component": "kira", "key": "kira:tarla", "value": 1.0, "value_text": "1", "unit": "da/da",
            "period": None, "quote": "1 dekar (tanım)", "item": "1 dekar arazi"}


def _price_keys(q, conv):
    """Miktar anahtarına uyan fiyat anahtarları: kendisi + kaynaklı birim dönüşümüne bağlı takma adlar (ör. işçilik:saat ← işçilik:gün_*)."""
    keys = [q.get("key")]
    for a in conv.get("key_aliases", []):
        if isinstance(a, dict) and a.get("quantity_key") == q.get("key") and isinstance(a.get("price_keys"), list):
            keys += a["price_keys"]
    return keys


def _match(p, q, qpd, province, conv):
    """(eşleşme_dict, None) ya da (None, neden). qpd = (dekar başına değer, birim)."""
    if p["key"] not in _price_keys(q, conv):
        return None, "anahtar"
    fac = _per_factor(p["per"], qpd[1], conv)
    if fac is None:
        return None, f"birim uyumsuz (fiyat '/{p['per']}', miktar '{qpd[1]}')"
    notes = list(p["notes"]) + ([fac[1]] if fac[1] else [])
    if p["region"] != province:
        if str(p["region"]).startswith("Türkiye"):
            notes.append(f"bölge: fiyat '{p['region']}', hesap ili {province}")
        else:
            return None, f"bölge uyumsuz ({p['region']} ≠ {province})"
    low, high, labels, adjusted, orig = p["low"] * fac[0], p["high"] * fac[0], list(p["labels"]), p["adjusted"], p["orig"]
    year = p["year"]
    if q["id"] != IMPLICIT_RENT_ID:
        qy = years(q.get("period"))
        if not qy:
            return None, "miktarın dönemi belirsiz"
        if year not in qy:
            target = min(qy, key=lambda y: abs(y - year))
            ratio, why = _index_ratio(conv.get("component_index_group", {}).get(p["component"], "genel"), year, target, conv)
            if ratio is None:
                return None, f"dönem uyuşmuyor (miktar {q.get('period')}, fiyat {year}) ve {why}"
            orig = {"year": year, "date": p["date"], "low": low, "high": high}
            low, high, adjusted = low * ratio, high * ratio, True
            labels.append("endekslenmiş")
            notes.append(f"{why}: {year}→{target}, ×{ratio:.4f}; özgün fiyat yılı {year}, tarih {p['date']}")
            year = target
    return {"price_ids": p["ids"], "price_id": p["id"], "year": year, "region": p["region"], "date": p["date"], "low": low, "high": high,
            "labels": labels, "adjusted": adjusted, "orig": orig, "notes": notes}, None


def _empty(province, crop, error=None):
    return {"label": LABEL, "province": province, "crop": crop, "unit": "TL/da", "total": None, "total_range": None, "partial_total_range": None,
            "complete": False, "components": {}, "gaps": [], "missing": [], "issues": [], "price_years": [], "mixed_price_years": False,
            "counts_toward_province_coverage": COUNTS_TOWARD_PROVINCE_COVERAGE, "official": False, "error": error}


def calculate(data, province, crop, prices=None, quantities=None, conversions=None):
    """Ürün-il hesabı. Hata fırlatmaz; sorun varsa `gaps`/`issues`/`error` alanları açıklar."""
    try:
        return _calculate(data, province, crop, prices, quantities, conversions)
    except Exception as e:  # noqa: BLE001 - motor hiçbir koşulda çökmemeli
        r = _empty(province, crop, error=f"beklenmeyen hata: {type(e).__name__}: {e}")
        r["gaps"] = r["missing"] = [{"component": c, "reasons": ["hesap tamamlanamadı (beklenmeyen hata)"]} for c in COMPONENTS]
        return r


def _calculate(data, province, crop, prices, quantities, conversions):
    r = _empty(province, crop)
    data = data if isinstance(data, dict) else {}
    issues = r["issues"]
    conv = conversions if isinstance(conversions, dict) else load_conversions()
    sources = {}
    for coll in (data.get("sources"), conv.get("sources")):
        for s in (coll if isinstance(coll, list) else []):
            if isinstance(s, dict) and s.get("id"):
                sources[s["id"]] = s
    if prices is None:
        pf = load_prices()
        raw = [p for p in (data.get("prices") if isinstance(data.get("prices"), list) else [])] + [p for p in (pf.get("prices") or []) if isinstance(p, dict)]
        for d in (pf.get("documents") or []):
            if isinstance(d, dict) and d.get("id"):
                sources[d["id"]] = d
    else:
        raw = [p for p in prices if isinstance(p, dict)] if isinstance(prices, list) else []
    if quantities is None:
        quantities = data.get("quantities")
    quantities = [q for q in quantities if isinstance(q, dict)] if isinstance(quantities, list) else []
    if not isinstance(province, str) or not province.strip() or not isinstance(crop, str) or not crop.strip():
        r["gaps"] = r["missing"] = [{"component": c, "reasons": ["il ya da ürün belirtilmedi"]} for c in COMPONENTS]
        issues.append({"reason": "il ya da ürün belirtilmedi"})
        return r
    norm_prices = [x for x in (_norm_price(p, sources, issues) for p in raw) if x]
    all_prices = norm_prices + _derive_nutrients(norm_prices, conv, issues)
    parts, gaps = {}, []
    for comp in COMPONENTS:
        qs = [q for q in quantities if q.get("component") == comp and _crop_match(sources.get(q.get("source"), {}), crop)
              and sources.get(q.get("source"), {}).get("province") == province]
        reasons = []
        if comp == "kira":
            qs = [_implicit_rent_quantity()]
        if not qs:
            gaps.append({"component": comp, "reasons": [f"kullanım miktarı kaynağı yok ({province}, {crop})"]})
            continue
        lines, ok = [], True
        for q in qs:
            qpd = per_da(q)
            if qpd is None:
                reasons.append(f"{q.get('id')}: miktar geçersiz (değer ya da birim)")
                ok = False
                continue
            if q["id"] != IMPLICIT_RENT_ID and not _src_ok(q, sources):
                reasons.append(f"{q.get('id')}: miktar kaynaksız ya da alıntısız")
                ok = False
                continue
            keys = _price_keys(q, conv)
            cands = [p for p in all_prices if p["component"] == comp and p["key"] in keys]
            if not cands:
                reasons.append(f"{q.get('key')}: kaynaklı fiyat yok")
                ok = False
                continue
            ms, why = [], []
            for p in cands:
                m, w = _match(p, q, qpd, province, conv)
                (ms.append(m) if m else why.append(f"{p['id']}: {w}"))
            if not ms:
                reasons.extend(why)
                ok = False
                continue
            lows, highs = min(m["low"] for m in ms) * qpd[0], max(m["high"] for m in ms) * qpd[0]
            lines.append({"quantity_id": q["id"], "quantity": q.get("value"), "quantity_unit": q.get("unit"), "quantity_period": q.get("period"),
                          "tl_per_da_low": lows, "tl_per_da_high": highs, "candidates": ms, "multiple_candidates": len(ms) > 1,
                          "excluded": why})
        if not ok:
            gaps.append({"component": comp, "reasons": reasons or ["eşleşme yok"]})
            issues.extend({"component": comp, "reason": x} for x in reasons)
            continue
        parts[comp] = {"low": sum(x["tl_per_da_low"] for x in lines), "high": sum(x["tl_per_da_high"] for x in lines), "lines": lines}
    r["components"], r["gaps"], r["missing"] = parts, gaps, gaps
    if parts:
        pl, ph = sum(c["low"] for c in parts.values()), sum(c["high"] for c in parts.values())
        r["partial_total_range"] = [pl, ph]
        yrs = sorted({m["year"] for c in parts.values() for ln in c["lines"] for m in ln["candidates"]})
        r["price_years"], r["mixed_price_years"] = yrs, len(yrs) > 1
        if not gaps:
            r["complete"], r["total_range"] = True, [pl, ph]
            r["total"] = pl if abs(pl - ph) < 1e-9 else None
    return r


def _crop_match(source, crop):
    return isinstance(source, dict) and crop in (source.get("crop"), source.get("crop_key"))


def gap_report(data, provinces=None, crops=None):
    """Tüm ürünler için bileşen bazında boşluk raporu: {ürün: {il: {tam, kısmi, eksik bileşenler}}}. Hata fırlatmaz."""
    try:
        data = data if isinstance(data, dict) else {}
        srcs = [s for s in (data.get("sources") or []) if isinstance(s, dict)]
        provs = provinces or sorted({s.get("province") for s in srcs if s.get("province")}) or []
        keys = crops or crop_keys()
        out = {}
        for k in keys:
            out[k] = {}
            for pv in provs:
                res = calculate(data, pv, k)
                out[k][pv] = {"complete": res["complete"], "partial_total_range": res["partial_total_range"],
                              "gaps": {g["component"]: g["reasons"] for g in res["gaps"]}}
        return out
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


def problems(data):
    errs = []
    if not isinstance(data, dict) or not data:
        return ["yapılandırma boş ya da okunamadı"]
    sources = {s["id"]: s for s in data.get("sources", []) if isinstance(s, dict) and "id" in s}
    if data.get("label") != LABEL:
        errs.append("etiket 'AgroEngine hesabı (resmî değil)' olmalı")
    if data.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    if tuple(c.get("id") for c in data.get("components", [])) != COMPONENTS:
        errs.append("bileşen listesi yedi bileşenle birebir olmalı")
    ents = list(data.get("quantities", [])) + list(data.get("prices", []))
    ids = [e.get("id") for e in ents]
    if len(set(ids)) != len(ids):
        errs.append("kimlikler tekil değil")
    for e in ents:
        if e.get("component") not in COMPONENTS:
            errs.append(f"{e.get('id')}: bilinmeyen bileşen")
        if not has_source(e, sources):
            errs.append(f"{e.get('id')}: kaynak ya da alıntı eksik")
    for q in data.get("quantities", []):
        if per_da(q) is None:
            errs.append(f"{q.get('id')}: miktar birimi /da ya da /ha olmalı ve değer pozitif olmalı")
    for case in data.get("cases", []):
        r = calculate(data, case.get("province"), case.get("crop"))
        if not r["complete"]:
            errs.append(f"örnek hesap tamamlanmamış: {case.get('province')}/{case.get('crop')} eksik={[m['component'] for m in r['gaps']]}")
    return errs


def price_problems(pf):
    """Girdi fiyatı dosyası: belge bilgisi, birebir alıntı, sayı, resmî değil etiketi, tekil kimlik."""
    from app.cost_open_sources import parse_number
    errs = []
    if not isinstance(pf, dict) or not pf:
        return ["fiyat dosyası boş ya da okunamadı"]
    docs = {d["id"]: d for d in pf.get("documents", []) if isinstance(d, dict) and "id" in d}
    if pf.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    ids = [p.get("id") for p in pf.get("prices", [])]
    if len(set(ids)) != len(ids):
        errs.append("fiyat kimlikleri tekil değil")
    for p in pf.get("prices", []):
        d = docs.get(p.get("document"))
        if d is None or not (d.get("url") and d.get("publisher") and d.get("published")):
            errs.append(f"{p.get('id')}: belge bilgisi eksik")
        if p.get("component") not in COMPONENTS:
            errs.append(f"{p.get('id')}: bilinmeyen bileşen")
        if p.get("official") is not False or (d and d.get("official") is not False):
            errs.append(f"{p.get('id')}: resmî değil olmalı")
        if str(p.get("value_text")) not in str(p.get("quote")):
            errs.append(f"{p.get('id')}: değer yazılışı alıntıda yok")
        if not isinstance(p.get("year"), int) or not p.get("region") or not p.get("date"):
            errs.append(f"{p.get('id')}: yıl, bölge ve tarih zorunlu")
        if not str(p.get("key", "")).startswith(str(p.get("component")) + ":"):
            errs.append(f"{p.get('id')}: anahtar bileşenle başlamalı")
        if _money_factor(p.get("unit"))[0] is None or _money_factor(p.get("unit"))[1] is None:
            errs.append(f"{p.get('id')}: fiyat birimi TL/... ya da kuruş/... olmalı")
        try:
            vt = str(p["value_text"])
            parse_number(vt.replace(" TL", " lira") if vt.endswith(" TL") else vt)
        except (ValueError, KeyError):
            errs.append(f"{p.get('id')}: sayı yazılışı")
    return errs


def conversion_problems(conv):
    """Dönüşüm dosyası: her kaynaklı kalemde kaynak, alıntı ve sayı; besin yüzdeleri 0-100; resmî değil."""
    errs = []
    if not isinstance(conv, dict) or not conv:
        return ["dönüşüm dosyası boş ya da okunamadı"]
    sources = {s["id"]: s for s in conv.get("sources", []) if isinstance(s, dict) and "id" in s}
    if conv.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    for coll in ("fertilizers", "unit_conversions", "index_steps"):
        for e in conv.get(coll, []):
            if not has_source(e, sources):
                errs.append(f"{coll}/{e.get('id')}: kaynak ya da alıntı eksik")
    for f in conv.get("fertilizers", []):
        for k in ("n_pct", "p2o5_pct", "k2o_pct"):
            v = f.get(k)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 100:
                errs.append(f"fertilizers/{f.get('id')}: {k} 0-100 olmalı")
    for c in conv.get("unit_conversions", []):
        if _num(c.get("divide_by")) is None:
            errs.append(f"unit_conversions/{c.get('id')}: divide_by pozitif olmalı")
    return errs


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    data = load()

    def opt(name):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else None
    if argv[:1] == ["check"]:
        errs = problems(data) + price_problems(load_prices()) + conversion_problems(load_conversions())
        print("\n".join(errs) or "temiz")
        return 1 if errs else 0
    if argv[:1] in (["calculate"], ["missing"]) and opt("--province") and opt("--crop"):
        print(json.dumps(calculate(data, opt("--province"), opt("--crop")), ensure_ascii=False, indent=1))
        return 0
    if argv[:1] == ["gaps"]:
        pv = opt("--province")
        print(json.dumps(gap_report(data, [pv] if pv else None), ensure_ascii=False, indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
