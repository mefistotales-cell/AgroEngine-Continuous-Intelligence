"""AgroEngine hesabı: dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı).

Yedi bileşen: gübre, mazot, ilaç, tohum, işçilik, sulama, kira. Ürün ve il yapılandırmadan gelir; ürüne özel kod yoktur.
Kurallar:
- Her fiyat, miktar ve dönüşüm kaynağını (adres, yayıncı, tarih) ve belgeden birebir alıntıyı taşır.
- Eşleşme: anahtar (`mazot:lt`), birim, bölge ve yıl uyuşmalı. Tek izinli yerleşik dönüşümler: ton→kg, kuruş→TL, hektar→dekar.
  Kaynaklı dönüşümler `config/agroengine_donusumler.json` içindedir: gübre besin yüzdeleri (saf besin ↔ ticari gübre), gün→saat, Tarım-GFE yıllık değişimleri.
- Fiyat yılı miktarın dönemi dışındaysa, YALNIZ endeksleme açıkça açılırsa (indexing=True / --index), Tarım-GFE değişimiyle "tahmin (endekslenmiş)" değere çevrilir (alt endeks varsa o, yoksa genel); özgün fiyat ve tarih korunur.
  Endeks yoksa bileşen eksik sayılır.
- Aynı anahtarda birden çok aday fiyat sessizce seçilmez: aralık (düşük-yüksek) olarak raporlanır.
- Hesap hiçbir zaman hata fırlatmaz: eksik/geçersiz girdi, birim uyuşmazlığı, boş yapılandırma ya da sıfıra bölme durumunda bileşen
  için açık bir neden (`gaps`) yazılır. Eksik bileşen varsa tam toplam yoktur; eşleşen bileşenlerin kısmi toplamı ayrı verilir.
- Sonuç "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)" etiketlidir, resmî ve ara kaynak değerlerinden ayrıdır, "maliyet verisi olan il" kapsamına SAYILMAZ.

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
LABEL = "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)"
FORMULA = "dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı); bileşenler: gübre, mazot, ilaç, tohum, işçilik, sulama, kira"
INDEXED_LABEL = "türetilmiş / tahmin"  # endeksli fiyat ve hesaplanan (türetilmiş) maliyet: kaynaklı değer değildir
DERIVED_LABEL = "türetilmiş / tahmin"
# Editör kararı 2026-12-09: AgroEngine hesabı yalnız iç analizdir; Tarım-GFE endekslemesi varsayılan olarak KAPALIDIR (açıkça istenmedikçe).
INDEXING_DEFAULT = False
COUNTS_TOWARD_PROVINCE_COVERAGE = False
IMPLICIT_RENT_ID = "kira:1-dekar"
IMPLICIT_PREFIX = "bedel:1-dekar:"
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
            "date": p.get("date"), "ids": [pid], "labels": [], "adjusted": False, "orig": None, "notes": [], "item": p.get("item"), "crop": p.get("crop")}


def _drop_superseded(prices, raw, out, province=None):
    """`superseded_by` yazılı ve hedefi geçerli fiyatlarda bulunan kayıtlar aday olmaz (silinmez); hesap iline ait olanlar `out` listesine yazılır."""
    live = {p["id"] for p in prices}
    sup = {p.get("id"): p.get("superseded_by") for p in raw if isinstance(p, dict) and p.get("superseded_by")}
    keep = []
    for p in prices:
        tgt = sup.get(p["id"])
        if tgt and tgt in live:
            if province is None or p["region"] == province:
                out.append({"price_id": p["id"], "superseded_by": tgt})
        else:
            keep.append(p)
    return keep


def _year_runs(ys):
    """[2015, 2017, 2018, 2019] → '2015, 2017-2019' (kesintili yıllar aralık gibi yazılmaz)."""
    runs, start = [], ys[0]
    for a, b in zip(ys, ys[1:] + [None]):
        if b != a + 1:
            runs.append(str(start) if start == a else f"{start}-{a}")
            start = b
    return ", ".join(runs)


def _group_reasons(why):
    """Aynı nedeni taşıyan 'kimlik: neden' satırlarını tek satırda toplar (sıra korunur)."""
    groups, years = {}, {}
    for w in why:
        pid, _, reason = w.partition(": ")
        reason = reason or w
        m = re.search(r"(miktar [^,]+), fiyat (\d{4})\)", reason)
        if m and "dönem uyuşmuyor" in reason:  # yalnız fiyat yılı farklı olanlar tek satır: "fiyat 2019-2025"
            reason = reason.replace(m.group(0), m.group(1) + ", fiyat {Y})")
            years.setdefault(reason, set()).add(int(m.group(2)))
        groups.setdefault(reason, []).append(pid)
    out = []
    for reason, ids in groups.items():
        ys = sorted(years.get(reason, ()))
        if ys:
            reason = reason.replace("{Y}", _year_runs(ys))
        out.append(f"{ids[0]}: {reason}" if len(ids) == 1 else f"{ids[0]} ve {len(ids) - 1} fiyat daha: {reason}")
    return out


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


def _derive_taxed(prices, conv, issues):
    """Vergisiz akaryakıt fiyatından vergili fiyat: (vergisiz + ÖTV) × (1 + KDV/100), aynı yıl, kaynaklı ÖTV ve KDV ile.
    Denetim: aynı yılın kaynaklı vergili fiyatı (ör. İstanbul nihai satış) varsa sapma `tolerance_pct` üstündeyse türetilmez."""
    out = []
    for t in conv.get("fuel_taxes", []) if isinstance(conv, dict) else []:
        if not isinstance(t, dict):
            continue
        otv, kdv, yr, tol = _num(t.get("otv_tl_per_lt")), _num(t.get("kdv_pct")), t.get("year"), _num(t.get("tolerance_pct"))
        base = [p for p in prices if p["key"] == t.get("from_key") and p["year"] == yr and p["per"] == "lt"]
        if not (otv and kdv and tol and len(base) == 1):
            issues.append({"price_id": f"vergi:{t.get('id')}", "reason": "vergili fiyat türetilmedi: ÖTV, KDV, sapma sınırı ya da tek vergisiz fiyat eksik"})
            continue
        b = base[0]
        low, high = (b["low"] + otv) * (1 + kdv / 100), (b["high"] + otv) * (1 + kdv / 100)
        chk = [p for p in prices if p["id"] == t.get("check_price_id")]
        if not chk:
            issues.append({"price_id": f"vergi:{t.get('id')}", "reason": "vergili fiyat türetilmedi: denetim fiyatı yok"})
            continue
        dev = abs(low - chk[0]["low"]) / chk[0]["low"] * 100
        if dev > tol:
            issues.append({"price_id": f"vergi:{t.get('id')}", "reason": f"vergili fiyat türetilmedi: denetim fiyatından sapma %{dev:.1f} > %{tol:g}"})
            continue
        note = (f"(vergisiz {b['low']:.4g} + ÖTV {t.get('otv_value_text')} TL/lt) × (1 + KDV {t.get('kdv_value_text')}); kaynak {t.get('source')}; "
                f"denetim: {chk[0]['id']} ({chk[0]['region']}) ile sapma %{dev:.1f}")
        out.append({"id": f"türetilmiş:{t.get('to_key')}:{yr}:{b['id']}", "component": b["component"], "key": t.get("to_key"), "per": "lt",
                    "low": low, "high": high, "year": yr, "region": t.get("region"), "date": b.get("date"), "ids": [b["id"], chk[0]["id"]],
                    "labels": [DERIVED_LABEL], "adjusted": False,
                    "orig": {"kind": "kaynaklı vergisiz fiyat", "prices": [{"id": b["id"], "year": b["year"], "date": b.get("date"), "low": b["low"], "high": b["high"], "per": b["per"]}]},
                    "notes": [note], "item": "vergili motorin (türetilmiş: vergisiz + ÖTV + KDV)"})
    return out


def _nutrient(key, comp, yr, region, low, high, pairs, note):
    ids = [p["id"] for p, _ in pairs]
    return {"id": f"türetilmiş:{key}:{yr}:{region}:{'+'.join(ids)}", "component": comp, "key": key, "per": "kg saf besin", "low": low, "high": high, "year": yr,
            "region": region, "date": pairs[0][0].get("date"), "ids": ids, "labels": [DERIVED_LABEL], "adjusted": False,
            "orig": {"kind": "kaynaklı ticari gübre fiyatı", "prices": [{"id": p["id"], "year": p["year"], "date": p.get("date"), "low": p["low"], "high": p["high"], "per": p["per"]} for p, _ in pairs]},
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


def _direct_dekar_keys(conv):
    """Kaynaklı dekar bedeli (TL/da) olarak kullanılan fiyat anahtarları: yapılandırmadan (ürüne özel kod yok)."""
    d = conv.get("direct_dekar_bedeli") if isinstance(conv, dict) else None
    keys = d.get("price_keys") if isinstance(d, dict) else None
    return [k for k in keys if isinstance(k, str)] if isinstance(keys, list) else []


def _crop_names(crop):
    """Ürün adı ve anahtarı (ör. pamuk ↔ cotton): config/agrovoc_concepts.json ve official_tables PRODUCTS eşlemesinden; kodda sabit liste yok."""
    names = {crop}
    concepts = _read(CROPS_PATH, {}).get("concepts", {})
    try:
        from app.official_tables import PRODUCTS
    except Exception:  # noqa: BLE001
        PRODUCTS = {}
    pairs = list(PRODUCTS.items()) if isinstance(PRODUCTS, dict) else []
    for key, c in (concepts.items() if isinstance(concepts, dict) else []):
        lab = ((c or {}).get("labels") or {}) if isinstance(c, dict) else {}
        pref = [(lab.get(l) or {}).get("pref") for l in ("tr", "en") if isinstance(lab.get(l), dict)]
        if key in names or any(x in names for x in pref if x):
            names |= {key} | {x for x in pref if x}
    for _ in range(2):
        for tr, key in pairs:
            if tr in names or key in names:
                names |= {tr, key}
        for key in concepts:
            if key in names:
                names.add(key)
    return names


def _crop_ok_price(p, crop):
    """Fiyat kaydında `crop` yazılıysa yalnız o ürüne uygulanır (ürün adı ya da anahtarı)."""
    return not p.get("crop") or p.get("crop") in _crop_names(crop)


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


def _match(p, q, qpd, province, conv, indexing=False):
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
    if q["id"] != IMPLICIT_RENT_ID and not str(q["id"]).startswith(IMPLICIT_PREFIX):
        qy = years(q.get("period"))
        if not qy:
            return None, "miktarın dönemi belirsiz"
        if year not in qy:
            if indexing is not True:
                return None, f"dönem uyuşmuyor (miktar {q.get('period')}, fiyat {year}); endeksleme kapalı (varsayılan), sonuç değer olarak kullanılmaz"
            target = min(qy, key=lambda y: abs(y - year))
            ratio, why = _index_ratio(conv.get("component_index_group", {}).get(p["component"], "genel"), year, target, conv)
            if ratio is None:
                return None, f"dönem uyuşmuyor (miktar {q.get('period')}, fiyat {year}) ve {why}"
            orig = {"year": year, "date": p["date"], "low": low, "high": high}
            low, high, adjusted = low * ratio, high * ratio, True
            labels.append(INDEXED_LABEL)
            notes.append(f"{why}: {year}→{target}, ×{ratio:.4f}; özgün fiyat yılı {year}, tarih {p['date']}")
            year = target
    return {"price_ids": p["ids"], "price_id": p["id"], "year": year, "region": p["region"], "date": p["date"], "low": low, "high": high,
            "labels": labels, "adjusted": adjusted, "orig": orig, "notes": notes}, None


def _suffix(n):
    return {1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si"}.get(n, "i")


_PLAIN = (
    ("kullanım miktarı kaynağı yok", "kullanım miktarı kaynağı bulunamadı"),
    ("kaynaklı fiyat yok", "kaynaklı fiyat bulunamadı"),
    ("miktarın dönemi belirsiz", "miktarın dönemi belgede yok"),
    ("birim uyumsuz", "birimler uyuşmuyor"),
    ("bölge uyumsuz", "fiyat başka bir ile ait"),
    ("endeksleme kapalı", "fiyat yılı ile miktar yılı farklı ve endeksleme kapalı (varsayılan)"),
    ("Tarım-GFE değişimi yok", "aradaki yıllar için endeks yok"),
    ("miktar kaynaksız", "miktarın kaynağı ya da alıntısı eksik"),
    ("miktar geçersiz", "miktar değeri ya da birimi geçersiz"),
    ("il ya da ürün belirtilmedi", "il ya da ürün belirtilmedi"),
)


def _plain(component, reasons):
    """Eksik kalem için düz Türkçe açıklama: 'İlaç: kaynaklı fiyat bulunamadı'."""
    name = str(component or "?")
    name = {"i": "İ", "ı": "I"}.get(name[:1], name[:1].upper()) + name[1:]
    out = []
    for r in (reasons if isinstance(reasons, list) else [reasons]):
        txt = str(r)
        hit = next((plain for key, plain in _PLAIN if key in txt), None)
        if hit is None:
            hit = txt.split(": ", 1)[-1]
        if "bölge uyumsuz" in txt and any("dönemi belirsiz" in str(x) for x in reasons):
            continue  # asıl neden miktarın döneminin belgede olmaması; başka il fiyatları ikincil
        m = re.search(r"miktar (\d{4}(?:-\d{4})?), fiyat (\d{4}(?:(?:-|, )\d{4})*)\)", txt)
        if m and "dönem uyuşmuyor" in txt:
            hit = f"{m.group(1)} miktarı ile {m.group(2)} fiyatının yılı farklı" + ("; endeksleme kapalı (varsayılan)" if "endeksleme kapalı" in txt else "")
            m2 = re.search(r"Tarım-GFE değişimi yok \((\d{4})→(\d{4})\)", txt)
            if m2:
                hit += f"; {m2.group(1)}→{m2.group(2)} için endeks yok"
        if hit not in out:
            out.append(hit)
    return f"{name}: " + "; ".join(out) if out else f"{name}: neden belirtilmedi"


def _empty(province, crop, error=None):
    return {"label": LABEL, "value_kind": DERIVED_LABEL, "formula": FORMULA, "sources": [], "original_prices": [], "internal_only": True, "publish_enabled": False, "site_visible": False,
            "indexing_enabled": False, "contains_indexed_estimates": False, "province": province, "crop": crop, "unit": "TL/da", "total": None, "total_range": None, "partial_total_range": None,
            "complete": False, "components": {}, "gaps": [], "missing": [], "issues": [], "superseded": [], "price_years": [], "mixed_price_years": False,
            "counts_toward_province_coverage": COUNTS_TOWARD_PROVINCE_COVERAGE, "official": False, "error": error, "destek": None}


def calculate(data, province, crop, prices=None, quantities=None, conversions=None, indexing=None):
    """Ürün-il hesabı. Hata fırlatmaz; sorun varsa `gaps`/`issues`/`error` alanları açıklar."""
    try:
        return _calculate(data, province, crop, prices, quantities, conversions, indexing)
    except Exception as e:  # noqa: BLE001 - motor hiçbir koşulda çökmemeli
        r = _empty(province, crop, error=f"beklenmeyen hata: {type(e).__name__}: {e}")
        r["gaps"] = r["missing"] = [{"component": c, "reasons": ["hesap tamamlanamadı (beklenmeyen hata)"]} for c in COMPONENTS]
        return _explain(r)


def indexing_enabled(conversions=None, indexing=None):
    """Endeksleme yalnız açıkça açılırsa (argüman True ya da yapılandırmada indexing_enabled true) açıktır; aksi hâlde kapalı."""
    if indexing is not None:
        return indexing is True
    conv = conversions if isinstance(conversions, dict) else load_conversions()
    return conv.get("indexing_enabled") is True


def _calculate(data, province, crop, prices, quantities, conversions, indexing=None):
    r = _empty(province, crop)
    r["destek"] = _destek(crop)
    r["indexing_enabled"] = indexing_enabled(conversions, indexing)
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
        return _explain(r)
    norm_prices = [x for x in (_norm_price(p, sources, issues) for p in raw) if x]
    norm_prices = _drop_superseded(norm_prices, raw, r["superseded"], province)
    all_prices = norm_prices + _derive_nutrients(norm_prices, conv, issues) + _derive_taxed(norm_prices, conv, issues)
    parts, gaps = {}, []
    direct_keys = _direct_dekar_keys(conv)
    for comp in COMPONENTS:
        if comp != "kira" and direct_keys:
            dps = [p for p in all_prices if p["component"] == comp and p["key"] in direct_keys and p["per"] == "da" and _crop_ok_price(p, crop)
                   and (p["region"] == province or str(p["region"]).startswith("Türkiye"))]
            if dps:
                q = _implicit_rent_quantity()
                q.update(id=IMPLICIT_PREFIX + comp, component=comp, key=dps[0]["key"])
                ms, why = [], []
                for p in dps:
                    m, w = _match(p, q, (1.0, "da"), province, conv, r["indexing_enabled"])
                    (ms.append(m) if m else why.append(f"{p['id']}: {w}"))
                if ms:
                    parts[comp] = {"low": min(m["low"] for m in ms), "high": max(m["high"] for m in ms),
                                   "lines": [{"quantity_id": q["id"], "quantity": 1.0, "quantity_unit": "da/da", "quantity_period": None,
                                              "tl_per_da_low": min(m["low"] for m in ms), "tl_per_da_high": max(m["high"] for m in ms),
                                              "candidates": ms, "multiple_candidates": len(ms) > 1, "excluded": why,
                                              "basis": "kaynaklı dekar bedeli (TL/da); kullanım miktarıyla çarpılmadı"}]}
                    continue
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
            cands = [p for p in all_prices if p["component"] == comp and p["key"] in keys and _crop_ok_price(p, crop)]
            if not cands:
                reasons.append(f"{q.get('key')}: kaynaklı fiyat yok")
                ok = False
                continue
            ms, why, other = [], [], []
            for p in cands:
                m, w = _match(p, q, qpd, province, conv, r["indexing_enabled"])
                if m:
                    ms.append(m)
                elif w.startswith("bölge uyumsuz"):
                    other.append(p["region"])
                else:
                    why.append(f"{p['id']}: {w}")
            if other and not why and not ms:
                # İlin kendi fiyatı yok: başka illerin her fiyatını ayrı satır yazmak asıl nedeni gömer; tek özet satır.
                regs = sorted(set(other))
                why.append(f"{q.get('key')}: bölge uyumsuz ({province} için fiyat yok; {len(other)} fiyat başka {len(regs)} bölgeye ait: "
                           + ", ".join(regs[:6]) + (" …" if len(regs) > 6 else "") + ")")
            why = _group_reasons(why)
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
    used = []
    for c in parts.values():
        for ln in c["lines"]:
            for m in ln["candidates"]:
                used += list(m["price_ids"])
            if ln["quantity_id"] != IMPLICIT_RENT_ID and not str(ln["quantity_id"]).startswith(IMPLICIT_PREFIX):
                used.append(ln["quantity_id"])
    pmap = {p.get("id"): p for p in raw if isinstance(p, dict)}
    qmap = {q.get("id"): q for q in quantities}
    for i in dict.fromkeys(used):
        e = pmap.get(i) or qmap.get(i) or {}
        src_id = e.get("document") or e.get("source")
        sc = sources.get(src_id) or {}
        r["sources"].append({"id": i, "source_id": src_id, "url": sc.get("url"), "publisher": sc.get("publisher"), "published": sc.get("published")})
    pmap2 = {p.get("id"): p for p in raw if isinstance(p, dict)}
    for i in dict.fromkeys(used):
        e = pmap2.get(i)
        if e is not None:
            r["original_prices"].append({"id": i, "value": e.get("value"), "value_text": e.get("value_text"), "unit": e.get("unit"), "year": e.get("year"), "date": e.get("date")})
    r["contains_indexed_estimates"] = any(m["adjusted"] for c in parts.values() for ln in c["lines"] for m in ln["candidates"])
    if parts:
        pl, ph = sum(c["low"] for c in parts.values()), sum(c["high"] for c in parts.values())
        r["partial_total_range"] = [pl, ph]
        yrs = sorted({m["year"] for c in parts.values() for ln in c["lines"] for m in ln["candidates"]})
        r["price_years"], r["mixed_price_years"] = yrs, len(yrs) > 1
        if not gaps:
            r["complete"], r["total_range"] = True, [pl, ph]
            r["total"] = pl if abs(pl - ph) < 1e-9 else None
    _explain(r)
    return r


def _destek(crop):
    """Bitkisel üretim desteği (gelir kalemi, maliyetten düşülmez; app.tarimsal_destek). Hata fırlatmaz."""
    try:
        from app import tarimsal_destek
        return tarimsal_destek.agroengine_destek(_crop_names(crop) | {str(crop)})
    except Exception as e:  # noqa: BLE001
        return {"uygulanir": None, "satirlar": [], "not": f"destek okunamadı: {type(e).__name__}"}


def _explain(r):
    """Her eksik kaleme düz Türkçe açıklama ve tepe cümlesi ekler. Kısmi toplam hiçbir zaman bu cümle olmadan verilmez."""
    gaps = r.get("gaps") if isinstance(r.get("gaps"), list) else []
    for g in gaps:
        if isinstance(g, dict):
            g["explanation"] = _plain(g.get("component"), g.get("reasons"))
    r["explanations"] = [g["explanation"] for g in gaps if isinstance(g, dict) and g.get("explanation")]
    if r.get("complete"):
        r["headline"] = "Tam maliyet hesaplandı"
    elif gaps:
        n = len(gaps)
        r["headline"] = f"{'Tam maliyet' if r.get('components') else 'Maliyet'} hesaplanamadı: {len(COMPONENTS)} kalemden {n}'{_suffix(n)} eksik"
    else:
        r["headline"] = "Maliyet hesaplanamadı"
    return r


# V7 §19: kârlılık ve başabaş. Sabit giderler: kira + kaynaklı ek sabit kalemler (amortisman, sigorta, finansman…).
FIXED_COMPONENTS = ("kira",)
# Motorun yedi bileşeninde ayrı karşılığı olmayan değişken kalemler (V7 §18); yalnız kaynaklı TL/da tutarla girer.
DEGISKEN_EK_KALEMLER = ("makine", "hasat", "nakliye", "depolama")
SCENARIO_LABEL = "hesaplanmış senaryo (gerçek gözlem değil)"


def _sourced(item, unit, name, reasons):
    """{"value", "unit", "source", "year"?} ya da None. Kaynaksız, birimi uymayan ya da sonlu olmayan sayı reddedilir."""
    from app.comparison.gaps import valid_source

    if item is None:
        return None
    v = item.get("value") if isinstance(item, dict) else None
    v = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None
    if v is None or v < 0:
        reasons.append(f"{name}: sayı geçersiz")
    elif item.get("unit") != unit:
        reasons.append(f"{name}: birim {unit} olmalı (verilen: {item.get('unit')})")
    elif not valid_source(item.get("source")):
        reasons.append(f"{name}: https kaynak zorunlu")
    else:
        return v
    return None


def karlilik(cost, verim, fiyat, *, destek=None, yan_urun=None, sabit_ek=None, degisken_ek=None, satilabilir_oran=None):
    """Kaynaklı maliyet hesabı (calculate çıktısı) + kaynaklı verim (kg/da) ve satış fiyatı (TL/kg) ile kârlılık.

    Gelir = satılabilir üretim × fiyat (+ yan ürün). Brüt kâr = gelir − değişken gider; net kâr = gelir − toplam maliyet.
    Başabaş fiyatı = toplam maliyet / satılabilir üretim; başabaş verimi = toplam maliyet / fiyat.
    degisken_ek: motorun yedi bileşeni dışındaki kaynaklı değişken kalemler (TL/da): makine kullanımı, hasat, nakliye,
    depolama ({"ad", "value", "unit": "TL/da", "source"}); ad DEGISKEN_EK_KALEMLER içinden olmalı.
    Destekli ve desteksiz sonuçlar ayrı verilir. Maliyet eksikse ya da girdi kaynaksızsa sonuç yoktur (`nedenler`).
    Fiyat/miktar yılları karışıksa ya da endeksli fiyat varsa sonuç "hesaplanmış senaryo" olarak işaretlenir. Hata fırlatmaz.
    """
    out = {"label": LABEL, "internal_only": True, "publish_enabled": False, "unit": "TL/da", "nedenler": [],
           "destekli": None, "desteksiz": None, "olcum_turu": None}
    reasons = out["nedenler"]
    if not isinstance(cost, dict) or not cost.get("complete") or not cost.get("total_range"):
        reasons.append("maliyet tamamlanmadı: girdi kullanım miktarı ya da fiyatı eksik (yalnız fiyattan kesin maliyet hesaplanmaz)")
    y = _sourced(verim, "kg/da", "verim", reasons)
    p = _sourced(fiyat, "TL/kg", "satış fiyatı", reasons)
    if verim is None:
        reasons.append("verim: kaynaklı değer yok")
    if fiyat is None:
        reasons.append("satış fiyatı: kaynaklı değer yok")
    d = _sourced(destek, "TL/da", "destek", reasons) if destek is not None else 0.0
    side = _sourced(yan_urun, "TL/da", "yan ürün geliri", reasons) if yan_urun is not None else 0.0
    oran = 1.0
    if satilabilir_oran is not None:
        oran = _sourced(satilabilir_oran, "oran", "satılabilir oran", reasons)
        if oran is not None and not 0 < oran <= 1:
            reasons.append("satılabilir oran 0-1 arasında olmalı")
            oran = None
    extra = 0.0
    for i, e in enumerate(sabit_ek or []):
        v = _sourced(e, "TL/da", f"sabit gider {e.get('ad', i) if isinstance(e, dict) else i}", reasons)
        extra += v or 0.0
    var_extra, kalemler = 0.0, {}
    for i, e in enumerate(degisken_ek or []):
        ad = e.get("ad") if isinstance(e, dict) else None
        if ad not in DEGISKEN_EK_KALEMLER:
            reasons.append(f"değişken kalem {ad or i}: tanımsız (izinli: {', '.join(DEGISKEN_EK_KALEMLER)})")
            continue
        v = _sourced(e, "TL/da", f"değişken kalem {ad}", reasons)
        if v is not None:
            var_extra += v
            kalemler[ad] = kalemler.get(ad, 0.0) + v
    if reasons:
        return out
    if y == 0 or p == 0:
        out["nedenler"].append("verim ve fiyat sıfırdan büyük olmalı")
        return out
    fixed = [sum(cost["components"][c][k] for c in FIXED_COMPONENTS if c in cost["components"]) + extra for k in ("low", "high")]
    total = [cost["total_range"][0] + extra + var_extra, cost["total_range"][1] + extra + var_extra]
    out["ek_degisken_kalemler"] = kalemler
    variable = [total[0] - fixed[0], total[1] - fixed[1]]
    sat = y * oran
    years = {str(x) for x in cost.get("price_years") or []} | {str(v["year"]) for v in (verim, fiyat) if v.get("year")}
    scenario = cost.get("contains_indexed_estimates") or cost.get("mixed_price_years") or len(years) > 1
    out["olcum_turu"] = SCENARIO_LABEL if scenario else "kaynaklı girdilerle hesap"
    out["yillar"] = sorted(years)

    def block(support):
        gelir = sat * p + side + support
        return {"gelir": gelir,
                "degisken_gider": variable, "sabit_gider": fixed, "toplam_maliyet": total,
                "brut_kar": [gelir - variable[1], gelir - variable[0]],
                "net_kar": [gelir - total[1], gelir - total[0]],
                "birim_maliyet_tl_kg": [total[0] / sat, total[1] / sat],
                "basabas_fiyat_tl_kg": [(total[0] - side - support) / sat, (total[1] - side - support) / sat],
                "basabas_verim_kg_da": [(total[0] - side - support) / (p * oran), (total[1] - side - support) / (p * oran)]}
    out["desteksiz"] = block(0.0)
    out["destekli"] = block(d) if destek is not None else None
    if destek is None:
        out["nedenler"].append("destek tutarı verilmedi: destekli sonuç yok")
    return out


def _crop_match(source, crop):
    return isinstance(source, dict) and bool({source.get("crop"), source.get("crop_key")} & _crop_names(crop))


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
        errs.append("etiket 'AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)' olmalı")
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
    byid = {p.get("id"): p for p in pf.get("prices", []) if isinstance(p, dict)}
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
        if p.get("superseded_by"):
            t = byid.get(p["superseded_by"])
            if t is None or (t.get("key"), t.get("region"), t.get("year")) != (p.get("key"), p.get("region"), p.get("year")) or t.get("superseded_by"):
                errs.append(f"{p.get('id')}: superseded_by hedefi yok ya da anahtar, bölge, yıl farklı")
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
    for d in load_prices().get("documents") or []:  # vergi kalemleri fiyat dosyasındaki belgeye bağlanabilir (aynı belge iki kez yazılmaz)
        if isinstance(d, dict) and d.get("id"):
            sources.setdefault(d["id"], d)
    if conv.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    for t in conv.get("fuel_taxes", []):
        if not (str(t.get("otv_value_text")) in str(t.get("quote")) and str(t.get("kdv_value_text")) in str(t.get("quote"))):
            errs.append(f"fuel_taxes/{t.get('id')}: ÖTV ya da KDV yazılışı alıntıda yok")
    for coll in ("fertilizers", "unit_conversions", "index_steps", "fuel_taxes"):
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
        print(json.dumps(calculate(data, opt("--province"), opt("--crop"), indexing=True if "--index" in argv else None), ensure_ascii=False, indent=1))
        return 0
    if argv[:1] == ["gaps"]:
        pv = opt("--province")
        print(json.dumps(gap_report(data, [pv] if pv else None), ensure_ascii=False, indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
