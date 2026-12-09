"""AgroEngine hesabı (Aşama 2 iskeleti): dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı).

Yedi bileşen: gübre, mazot, ilaç, tohum, işçilik, sulama, kira. Kurallar:
- Her fiyat ve her miktar kendi kaynağını (adres, yayıncı, tarih) ve belgeden birebir alıntıyı taşır; kaynaksız bileşen sayılmaz.
- Birim cebiri: fiyat birimi TL/<u>, miktar birimi <u>/da (ya da <u>/ha; hektar → dekar tam bölme, ÷10) olmalı; aksi halde bileşen hatalıdır.
- Bir bileşende fiyat ya da miktar eksikse toplam HESAPLANMAZ; eksik bileşenler listelenir. Eksik değer tahmin edilmez.
- Sonuç her zaman "AgroEngine hesabı (resmî değil)" etiketlidir; resmî il çizelgesinden ve `cost_open_sources` ara kaynak
  değerlerinden ayrı tutulur ve "maliyet verisi olan il" kapsamına SAYILMAZ (`counts_toward_province_coverage` = False).
- Girdi fiyatları `prices` listesinde bulunur. Şu an kaynaklı fiyat yoktur (liste boş), bu yüzden örnek hesap (`cases`) yoktur.

Kullanım:
    python -m app.agroengine_hesap check
    python -m app.agroengine_hesap missing --province Adana --crop pamuk
"""
import json
import sys
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "config/agroengine_hesap.json"
PRICES_PATH = Path(__file__).resolve().parents[1] / "config/agroengine_girdi_fiyatlari.json"
LABEL = "AgroEngine hesabı (resmî değil)"
COUNTS_TOWARD_PROVINCE_COVERAGE = False
IMPLICIT_RENT_ID = "kira:1-dekar"
COMPONENTS = ("gübre", "mazot", "ilaç", "tohum", "işçilik", "sulama", "kira")
HA_PER_DA = 10  # 1 hektar = 10 dekar (tanım)


def load(path=PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _split(unit):
    a, _, b = unit.partition("/")
    return a, b


def per_da(quantity):
    """Miktarı dekar başına yazılışa çevirir. Hektar → dekar tam bölme (÷10); başka dönüşüm yoktur."""
    unit, area = _split(quantity["unit"])
    if area == "da":
        return quantity["value"], unit
    if area == "ha":
        return quantity["value"] / HA_PER_DA, unit
    raise ValueError(f"{quantity['id']}: miktar birimi /da ya da /ha olmalı: {quantity['unit']}")


def _sources(data):
    return {s["id"]: s for s in data["sources"]}


def load_prices(path=PRICES_PATH):
    """Girdi fiyatları ayrı yapılandırmada (config/agroengine_girdi_fiyatlari.json): belge, bölge, yıl ve birimle."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def years(period):
    """'2020-2021' → {2020, 2021}; '2016' → {2016}; yıl okunamazsa None (dönem belirsiz)."""
    import re
    s = str(period)
    m = re.fullmatch(r"(\d{4})-(\d{4})", s.strip())
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return set(range(a, b + 1)) if a <= b else None
    m = re.fullmatch(r"(\d{4})", s.strip())
    return {int(m.group(1))} if m else None


def has_source(entry, sources):
    s = sources.get(entry.get("source") or entry.get("document"))
    return bool(s and s.get("url") and s.get("publisher") and s.get("published") and entry.get("quote") and entry.get("value_text") in entry["quote"])


def price_factor(price, q_unit):
    """Fiyatı TL/<q_unit> yapan çarpan. İzinli dönüşümler: kuruş→TL (÷100), ton→kg (÷1000). Başkası ValueError."""
    money, per = _split(price["unit"])
    if money == "TL":
        f = 1.0
    elif money == "kuruş":
        f = 0.01
    else:
        raise ValueError(f"{price['id']}: fiyat birimi TL/... ya da kuruş/... olmalı")
    if per == q_unit:
        return f
    if (per, q_unit) == ("ton", "kg"):
        return f / 1000
    raise ValueError(f"birim uyuşmuyor: fiyat {price['unit']}, miktar birimi {q_unit}")


def component_cost(price, quantity, sources):
    """Tek bileşen: TL/da. Fiyat ve miktar kaynaklı ve birimler uyumlu olmalı; aksi halde ValueError."""
    for e, ad in ((price, "fiyat"), (quantity, "miktar")):
        if e is quantity and e["id"] == IMPLICIT_RENT_ID:
            continue  # kira: kullanım miktarı tanım gereği 1 dekar; kaynak gerektiren değer fiyattır
        if not has_source(e, sources):
            raise ValueError(f"{e.get('id')}: {ad} kaynaksız ya da alıntısız")
    q_val, q_unit = per_da(quantity)
    return price["value"] * price_factor(price, q_unit) * q_val


def _implicit_rent_quantity():
    return {"id": IMPLICIT_RENT_ID, "source": None, "component": "kira", "key": "kira:tarla", "value": 1.0, "value_text": "1", "unit": "da/da",
            "period": None, "quote": "1 dekar (tanım)", "item": "1 dekar arazi"}


def _match(price, q, province, sources):
    """(None, uyarılar) eşleşme ya da (neden, []) ret. Anahtar, birim, yıl ve bölge ayrı denetlenir."""
    if price.get("key") != q.get("key"):
        return "anahtar", []
    _, q_unit = per_da(q)
    try:
        price_factor(price, q_unit)
    except ValueError:
        return "birim", []
    notes = []
    region = price["region"]
    if region != province:
        if region.startswith("Türkiye"):
            notes.append(f"bölge: fiyat '{region}', hesap ili {province}")
        else:
            return "bölge", []
    if q["id"] != IMPLICIT_RENT_ID:
        qy = years(q["period"])
        if qy is None:
            return "dönem belirsiz", []
        if price["year"] not in qy:
            return f"dönem uyuşmuyor (miktar {q['period']}, fiyat {price['year']})", []
    return None, notes


def calculate(data, province, crop, prices=None, quantities=None, price_docs=None):
    """Ürün-il için hesap. Eksik bileşen ya da uyuşmazlık varsa total=None; neden `missing` ve `issues` içinde."""
    sources = dict(_sources(data))
    if prices is None:
        pf = load_prices()
        prices = data["prices"] + pf["prices"]
        for d in pf["documents"]:
            sources[d["id"]] = d
    quantities = data["quantities"] if quantities is None else quantities
    parts, missing, issues = {}, [], []
    for comp in COMPONENTS:
        qs = [q for q in quantities if q["component"] == comp and sources.get(q["source"], {}).get("province") == province
              and sources.get(q["source"], {}).get("crop") == crop]
        if comp == "kira":
            qs = [_implicit_rent_quantity()]
        keys = {q.get("key") for q in qs}
        pr = [p for p in prices if p["component"] == comp and p.get("key") in keys]
        if not qs or not pr:
            missing.append({"component": comp, "price": bool(pr), "quantity": bool(qs)})
            continue
        lines, ok = [], True
        for q in qs:
            matches, reasons = [], []
            for p in (p for p in prices if p["component"] == comp):
                why, notes = _match(p, q, province, sources)
                if why is None:
                    matches.append((p, notes))
                elif p.get("key") == q.get("key"):
                    reasons.append({"price_id": p["id"], "price_year": p["year"], "quantity_id": q["id"], "quantity_period": q["period"], "reason": why})
            if len(matches) != 1:
                ok = False
                if len(matches) > 1:
                    issues.append({"quantity_id": q["id"], "reason": "birden fazla fiyat eşleşti (seçilmedi): " + ", ".join(p["id"] for p, _ in matches)})
                else:
                    issues.extend(reasons or [{"quantity_id": q["id"], "reason": "kaynaklı fiyat yok"}])
                break
            p, notes = matches[0]
            lines.append({"price_id": p["id"], "price_year": p["year"], "price_region": p["region"], "quantity_id": q["id"],
                          "tl_per_da": component_cost(p, q, sources), "notes": notes})
        if not ok:
            missing.append({"component": comp, "price": True, "quantity": True, "unmatched": True})
            continue
        parts[comp] = lines
    total, price_years = None, sorted({line["price_year"] for lines in parts.values() for line in lines})
    mixed = len(price_years) > 1
    if not missing and not mixed:
        total = sum(line["tl_per_da"] for lines in parts.values() for line in lines)
    return {
        "label": LABEL,
        "province": province,
        "crop": crop,
        "unit": "TL/da",
        "total": total,
        "components": parts,
        "missing": missing,
        "issues": issues,
        "price_years": price_years,
        "mixed_price_years": mixed,
        "counts_toward_province_coverage": COUNTS_TOWARD_PROVINCE_COVERAGE,
        "official": False,
    }


def problems(data):
    errs = []
    sources = _sources(data)
    if data.get("label") != LABEL:
        errs.append("etiket 'AgroEngine hesabı (resmî değil)' olmalı")
    if data.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    if tuple(c["id"] for c in data["components"]) != COMPONENTS:
        errs.append("bileşen listesi yedi bileşenle birebir olmalı")
    ids = [e["id"] for e in data["quantities"] + data["prices"]]
    if len(set(ids)) != len(ids):
        errs.append("kimlikler tekil değil")
    for e in data["quantities"] + data["prices"]:
        if e["component"] not in COMPONENTS:
            errs.append(f"{e['id']}: bilinmeyen bileşen")
        if not has_source(e, sources):
            errs.append(f"{e['id']}: kaynak ya da alıntı eksik")
    for q in data["quantities"]:
        try:
            per_da(q)
        except ValueError as e:
            errs.append(str(e))
    if data["cases"]:
        for case in data["cases"]:
            r = calculate(data, case["province"], case["crop"])
            if r["total"] is None:
                errs.append(f"örnek hesap tamamlanmamış: {case['province']}/{case['crop']} eksik={[m['component'] for m in r['missing']]}")
    return errs


def price_problems(pf):
    """Girdi fiyatı dosyası: belge bilgisi, birebir alıntı, sayı, resmî değil etiketi, tekil kimlik."""
    from app.cost_open_sources import parse_number
    errs = []
    docs = {d["id"]: d for d in pf["documents"]}
    if pf.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    ids = [p["id"] for p in pf["prices"]]
    if len(set(ids)) != len(ids):
        errs.append("fiyat kimlikleri tekil değil")
    for p in pf["prices"]:
        d = docs.get(p["document"])
        if d is None or not (d["url"] and d["publisher"] and d["published"]):
            errs.append(f"{p['id']}: belge bilgisi eksik")
        if p["component"] not in COMPONENTS:
            errs.append(f"{p['id']}: bilinmeyen bileşen")
        if p["official"] is not False or (d and d["official"] is not False):
            errs.append(f"{p['id']}: resmî değil olmalı")
        if p["value_text"] not in p["quote"]:
            errs.append(f"{p['id']}: değer yazılışı alıntıda yok")
        if not isinstance(p["year"], int) or not p["region"] or not p["date"]:
            errs.append(f"{p['id']}: yıl, bölge ve tarih zorunlu")
        if not p["key"].startswith(p["component"] + ":"):
            errs.append(f"{p['id']}: anahtar bileşenle başlamalı")
        try:
            _split(p["unit"])
        except ValueError:
            errs.append(f"{p['id']}: birim")
        if p["unit"].partition("/")[0] not in ("TL", "kuruş") or "/" not in p["unit"]:
            errs.append(f"{p['id']}: fiyat birimi TL/... ya da kuruş/... olmalı")
        try:
            float(p["value"])
            parse_number(p["value_text"] if not p["value_text"].endswith(" TL") else p["value_text"].replace(" TL", " lira"))
        except ValueError:
            errs.append(f"{p['id']}: sayı yazılışı")
    return errs


def missing(data, province, crop):
    return calculate(data, province, crop)["missing"]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    data = load()
    if argv[:1] == ["check"]:
        errs = problems(data) + price_problems(load_prices())
        print("\n".join(errs) or "temiz")
        return 1 if errs else 0
    if argv[:1] == ["missing"] and "--province" in argv and "--crop" in argv:
        prov = argv[argv.index("--province") + 1]
        crop = argv[argv.index("--crop") + 1]
        print(json.dumps(calculate(data, prov, crop), ensure_ascii=False, indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
