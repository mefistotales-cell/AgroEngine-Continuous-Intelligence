"""FAOSTAT'tan karşılaştırılabilir gösterge gözlemleri (salt okunur).

Türkiye ve karşılaştırma ülkeleri aynı kaynaktan, aynı element, birim ve yöntemle çekilir; böylece
policy.compare birim/dönem/yöntem uyumunu sağlar. Değerler dönüştürülmez, FAOSTAT birimiyle saklanır.
Tek kaynak (fao.org) olduğu için kanıt "tek yayıncı" sayılır; öneri için ulusal kaynakla
(TÜİK, Bakanlık) doğrulama gerekir — bu bilinçli bir kısıttır.
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://fenixservices.fao.org/faostat/api/v1/en/data/QCL"
# Çukurova ile iklimce kıyaslanabilir Akdeniz ülkeleri + büyük üreticiler.
AREAS = {223: "Türkiye", 203: "İspanya", 106: "İtalya", 84: "Yunanistan", 68: "Fransa", 231: "ABD", 59: "Mısır"}
# FAOSTAT ürün kodu → (gösterge, eşleştirici ürün anahtarı)
ITEMS = {15: ("crop_yield", "wheat"), 56: ("crop_yield", "maize"), 328: ("crop_yield", "cotton"),
         490: ("crop_yield", "citrus"), 388: ("crop_yield", "tomato"), 242: ("crop_yield", "peanut"),
         567: ("crop_yield", "watermelon"), 882: ("milk_yield", "dairy")}
YIELD_ELEMENTS = (5412, 5417, 5420)
METHOD = "FAOSTAT QCL verim (üretim / hasat alanı veya hayvan başına); değer FAOSTAT biriminde, dönüştürülmedi"


def url(years):
    query = {"area": ",".join(map(str, AREAS)), "item": ",".join(map(str, ITEMS)),
             "element": ",".join(map(str, YIELD_ELEMENTS)), "year": ",".join(map(str, years)),
             "show_codes": "true", "output_type": "objects"}
    return API + "?" + urllib.parse.urlencode(query)


def parse(payload, years):
    """FAOSTAT JSON → gösterge gözlemleri. Eksik/bozuk satırlar atlanır, sayı uydurulmaz."""
    out = []
    for row in payload.get("data", []):
        try:
            area = int(row.get("Area Code") or row.get("Area Code (M49)") or 0)
            item = int(row.get("Item Code") or 0)
            year = str(row.get("Year"))
            value = row.get("Value")
            unit = str(row.get("Unit") or "").strip()
        except (TypeError, ValueError):
            continue
        if area not in AREAS or item not in ITEMS or year not in {str(y) for y in years}:
            continue
        if value in (None, "") or not unit or "yield" not in str(row.get("Element", "")).lower():
            continue
        metric, subject = ITEMS[item]
        out.append({
            "metric": metric, "subject": subject, "region": AREAS[area], "period": year,
            "unit": unit, "method": METHOD, "value": str(value),
            "source": f"https://www.fao.org/faostat/en/#data/QCL?area={area}&item={item}&year={year}",
            "source_record": f"FAOSTAT QCL area={area} item={item} element={row.get('Element Code')} year={year}",
            "flag": row.get("Flag"),
        })
    return out


def fetch(years, opener=urllib.request.urlopen):
    req = urllib.request.Request(url(years), headers={"User-Agent": "AgroEngineResearch", "Accept": "application/json"})
    with opener(req, timeout=60) as r:
        return json.loads(r.read(20_000_000))


def run(output, years, opener=urllib.request.urlopen):
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)
    try:
        observations = parse(fetch(years, opener), years)
        status = "ok" if observations else "empty"
        error = None
    except Exception as e:  # ağ hatası raporlanır; boşmuş gibi davranılmaz
        observations, status, error = [], "unavailable", str(e)[:300]
    report = {"source": "FAOSTAT QCL", "years": list(years), "status": status, "error": error,
              "observations": observations, "publish_enabled": False}
    (p / "faostat-observations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({"faostat": status, "observations": len(observations), "error": error}, ensure_ascii=False))
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("output", nargs="?", default="pilot-output")
    parser.add_argument("--years", default="2022,2023")
    args = parser.parse_args()
    run(args.output, [int(y) for y in args.years.split(",")])
