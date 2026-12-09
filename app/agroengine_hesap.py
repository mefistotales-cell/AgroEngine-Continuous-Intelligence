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
LABEL = "AgroEngine hesabı (resmî değil)"
COUNTS_TOWARD_PROVINCE_COVERAGE = False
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


def has_source(entry, sources):
    s = sources.get(entry.get("source"))
    return bool(s and s.get("url") and s.get("publisher") and s.get("published") and entry.get("quote") and entry.get("value_text") in entry["quote"])


def component_cost(price, quantity, sources):
    """Tek bileşen: TL/da. Fiyat ve miktar kaynaklı ve birimler uyumlu olmalı; aksi halde ValueError."""
    for e, ad in ((price, "fiyat"), (quantity, "miktar")):
        if not has_source(e, sources):
            raise ValueError(f"{e.get('id')}: {ad} kaynaksız ya da alıntısız")
    p_money, p_per = _split(price["unit"])
    if p_money != "TL":
        raise ValueError(f"{price['id']}: fiyat birimi TL/... olmalı")
    q_val, q_unit = per_da(quantity)
    if p_per != q_unit:
        raise ValueError(f"birim uyuşmuyor: fiyat {price['unit']}, miktar {quantity['unit']}")
    return price["value"] * q_val


def calculate(data, province, crop, prices=None, quantities=None):
    """Ürün-il için hesap. Dönüş: eksik bileşen yoksa toplam ve kalemler, varsa total=None ve missing listesi."""
    sources = _sources(data)
    prices = data["prices"] if prices is None else prices
    quantities = data["quantities"] if quantities is None else quantities
    parts, missing = {}, []
    for comp in COMPONENTS:
        pr = [p for p in prices if p["component"] == comp and p.get("province") in (province, None) and p.get("crop", crop) == crop]
        qs = [q for q in quantities if q["component"] == comp and sources.get(q["source"], {}).get("province") == province
              and sources.get(q["source"], {}).get("crop") == crop]
        if not pr or not qs:
            missing.append({"component": comp, "price": bool(pr), "quantity": bool(qs)})
            continue
        # Aynı bileşende birden fazla kaynaklı miktar (ör. gübre N ve P) ayrı satırlar; hepsi için eşleşen fiyat gerekir
        lines, ok = [], True
        for q in qs:
            _, q_unit = per_da(q)
            match = [p for p in pr if _split(p["unit"])[1] == q_unit]
            if not match:
                ok = False
                break
            lines.append({"price_id": match[0]["id"], "quantity_id": q["id"], "tl_per_da": component_cost(match[0], q, sources)})
        if not ok:
            missing.append({"component": comp, "price": True, "quantity": True, "unit_mismatch": True})
            continue
        parts[comp] = lines
    total = None
    if not missing:
        total = sum(line["tl_per_da"] for lines in parts.values() for line in lines)
    return {
        "label": LABEL,
        "province": province,
        "crop": crop,
        "unit": "TL/da",
        "total": total,
        "components": parts,
        "missing": missing,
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


def missing(data, province, crop):
    return calculate(data, province, crop)["missing"]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    data = load()
    if argv[:1] == ["check"]:
        errs = problems(data)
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
