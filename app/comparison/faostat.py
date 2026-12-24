"""FAOSTAT'tan karşılaştırılabilir gösterge gözlemleri (salt okunur).

Türkiye ve karşılaştırma ülkeleri aynı kaynaktan, aynı element, birim ve yöntemle çekilir; böylece
policy.compare birim/dönem/yöntem uyumunu sağlar. Değerler dönüştürülmez, FAOSTAT birimiyle saklanır.
Tek kaynak (fao.org) olduğu için kanıt "tek yayıncı" sayılır; öneri için ulusal kaynakla
(TÜİK, Bakanlık) doğrulama gerekir — bu bilinçli bir kısıttır.
"""
import csv
import io
import json
import tempfile
import urllib.parse
import urllib.request
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app.yanit import kayitlar

API = "https://fenixservices.fao.org/faostat/api/v1/en/data/QCL"
# API erişilemezse FAOSTAT toplu indirme dosyası (aynı veri, CSV).
BULK = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip"
# K-014: aynı ham QCL ZIP'i aylık "FAOSTAT toplu" iş akışı `veri-faostat` Release ekine koyar. API düşünce önce o okunur;
# FAO toplu sunucusuna ancak o da okunamazsa gidilir (aynı dosya iki yoldan indirilmesin).
RELEASE_BULK = ("https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/releases/download/veri-faostat/"
                "Production_Crops_Livestock_E_All_Data_.Normalized.zip")
# Üretici fiyatı (PP). API kapalıyken QCL ile aynı sıra: önce Release eki, sonra FAO toplu dosyası.
PP_BULK = "https://bulks-faostat.fao.org/production/Prices_E_All_Data_(Normalized).zip"
PP_RELEASE = ("https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/releases/download/veri-faostat/"
              "Prices_E_All_Data_.Normalized.zip")
BULK_LIMIT = 400_000_000
RELEASE_KUNYE = "https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/releases/download/veri-faostat/faostat_manifest.json"
ILK_YIL, TAZE_GUN = 2001, 7
# Çukurova ile iklimce kıyaslanabilir Akdeniz ülkeleri + büyük üreticiler.
AREAS = {223: "Türkiye", 203: "İspanya", 106: "İtalya", 84: "Yunanistan", 68: "Fransa", 231: "ABD", 59: "Mısır"}
# FAOSTAT ürün kodu → (gösterge, eşleştirici ürün anahtarı)
ITEMS = {15: ("crop_yield", "wheat"), 56: ("crop_yield", "maize"), 328: ("crop_yield", "cotton"),
         490: ("crop_yield", "citrus"), 388: ("crop_yield", "tomato"), 242: ("crop_yield", "peanut"),
         567: ("crop_yield", "watermelon"), 882: ("milk_yield", "dairy"),
         # TEPGE piyasa raporlarındaki ürünlerle çapraz doğrulama için (arpa, soya, ayçiçeği)
         44: ("crop_yield", "barley"), 236: ("crop_yield", "soy"), 267: ("crop_yield", "sunflower")}
YIELD_ELEMENTS = (5412, 5417, 5420)
# Üretim miktarı (ton): yalnız Türkiye; TÜİK tablolarıyla çapraz doğrulama için (verim gözlemlerine ve eksiklere karışmaz).
PRODUCTION_ELEMENT = 5510
PRODUCTION_ITEMS = {15: "wheat", 44: "barley", 56: "maize", 267: "sunflower", 328: "cotton", 157: "sugar_beet",
                    388: "tomato", 397: "cucumber", 568: "melon", 567: "watermelon", 403: "onion", 560: "grape",
                    515: "apple", 260: "olive", 490: "citrus", 225: "hazelnut", 667: "tea"}
TURKEY = 223
PRODUCTION_METHOD = "FAOSTAT QCL üretim miktarı (ton); Türkiye verisi ulusal kaynaktan (TÜİK/Bakanlık) aktarılır"
# Üretici (çiftçi satış) fiyatı: FAOSTAT PP. MALİYET DEĞİLDİR; "fiyat" etiketiyle ayrı tutulur, maliyet hesabına girmez.
PP_API = "https://fenixservices.fao.org/faostat/api/v1/en/data/PP"
PP_METHOD = "FAOSTAT PP üretici fiyatı (çiftçi satış fiyatı, USD/ton); maliyet değil"
PP_CITATION = "FAO. {year}. FAOSTAT: Agricultural producer prices. Accessed on {date}. https://www.fao.org/faostat/en/#data/PP Licence: CC-BY-4.0"
METHOD = "FAOSTAT QCL verim (üretim / hasat alanı veya hayvan başına); değer FAOSTAT biriminde, dönüştürülmedi"


def _valid_value(value):
    """Reject missing, nonnumeric, nonfinite and negative measurements; keep zero."""
    try:
        number = Decimal(str(value))
        return number.is_finite() and number >= 0
    except (InvalidOperation, ValueError, TypeError):
        return False


def url(years):
    items = list(ITEMS) + [i for i in PRODUCTION_ITEMS if i not in ITEMS]
    query = {"area": ",".join(map(str, AREAS)), "item": ",".join(map(str, items)),
             "element": ",".join(map(str, YIELD_ELEMENTS + (PRODUCTION_ELEMENT,))), "year": ",".join(map(str, years)),
             "show_codes": "true", "output_type": "objects"}
    return API + "?" + urllib.parse.urlencode(query)


def parse(payload, years):
    """FAOSTAT JSON → gösterge gözlemleri. Eksik/bozuk satırlar atlanır, sayı uydurulmaz."""
    out = []
    for row in kayitlar(payload, "data"):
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
        if not _valid_value(value) or not unit or "yield" not in str(row.get("Element", "")).lower():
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


def pp_url(years):
    query = {"area": ",".join(map(str, AREAS)), "item": ",".join(map(str, ITEMS)), "year": ",".join(map(str, years)),
             "show_codes": "true", "output_type": "objects"}
    return PP_API + "?" + urllib.parse.urlencode(query)


def _yillik_fiyat(row):
    """Aylık satır yıllık fiyat değildir. Ay alanı yoksa (API) satır kalır. 7021 FAOSTAT yıllık ay kodudur."""
    months = row.get("Months")
    if months in (None, ""):
        code = str(row.get("Months Code") or "").strip()
        return code in ("", "7021")
    text = str(months).strip().lower()
    return text in ("annual value", "7021")


def parse_prices(payload, years, accessed):
    """FAOSTAT PP → çiftçi satış fiyatı gözlemleri (yalnız yıllık USD/ton). Etiket 'fiyat'; maliyet değil."""
    out = []
    for row in kayitlar(payload, "data"):
        try:
            area, item = int(row.get("Area Code") or 0), int(row.get("Item Code") or 0)
        except (TypeError, ValueError):
            continue
        element, unit, value, year = str(row.get("Element") or ""), str(row.get("Unit") or "").strip(), row.get("Value"), str(row.get("Year"))
        if area not in AREAS or item not in ITEMS or year not in {str(y) for y in years}:
            continue
        if not _yillik_fiyat(row):
            continue
        if "producer price" not in element.lower() or "usd" not in (element + unit).lower() or not _valid_value(value) or not unit:
            continue
        out.append({"metric": "producer_price", "label": "fiyat", "kind": "fiyat", "subject": ITEMS[item][1], "region": AREAS[area],
                    "period": year, "unit": unit, "value": str(value), "method": PP_METHOD,
                    "source": f"https://www.fao.org/faostat/en/#data/PP?area={area}&item={item}&year={year}",
                    "source_record": f"FAOSTAT PP area={area} item={item} element={row.get('Element Code')} year={year}",
                    "citation": PP_CITATION.format(year=accessed[:4], date=accessed), "flag": row.get("Flag")})
    return out


def fetch_prices(years, opener=urllib.request.urlopen):
    req = urllib.request.Request(pp_url(years), headers={"User-Agent": "AgroEngineResearch", "Accept": "application/json"})
    with opener(req, timeout=60) as r:
        return json.loads(r.read(20_000_000))


def parse_production(payload, years):
    """Türkiye üretim miktarı (ton) gözlemleri: metric crop_production. Eksik/bozuk satır atlanır."""
    out = []
    for row in kayitlar(payload, "data"):
        try:
            area, item = int(row.get("Area Code") or 0), int(row.get("Item Code") or 0)
        except (TypeError, ValueError):
            continue
        year, value, unit = str(row.get("Year")), row.get("Value"), str(row.get("Unit") or "").strip()
        if (area != TURKEY or item not in PRODUCTION_ITEMS or year not in {str(y) for y in years}
                or str(row.get("Element", "")).lower() != "production" or not _valid_value(value) or unit not in ("t", "tonnes")):
            continue
        out.append({"metric": "crop_production", "subject": PRODUCTION_ITEMS[item], "region": "Türkiye", "period": year, "unit": "t",
                    "method": PRODUCTION_METHOD, "value": str(value),
                    "source": f"https://www.fao.org/faostat/en/#data/QCL?area={area}&item={item}&year={year}",
                    "source_record": f"FAOSTAT QCL area={area} item={item} element={row.get('Element Code')} year={year}",
                    "flag": row.get("Flag")})
    return out


def fetch(years, opener=urllib.request.urlopen):
    req = urllib.request.Request(url(years), headers={"User-Agent": "AgroEngineResearch", "Accept": "application/json"})
    with opener(req, timeout=60) as r:
        return json.loads(r.read(20_000_000))


def bulk_rows(path, years):
    """Toplu ZIP içindeki normalize CSV'den yalnızca ilgili alan/ürün/yıl/verim satırları."""
    wanted_years = {str(y) for y in years}
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv") and "all_data" in n.lower())
        with z.open(name) as raw:
            reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace"))
            for row in reader:
                element = str(row.get("Element", "")).lower()
                if str(row.get("Year")) not in wanted_years or ("yield" not in element and element != "production"):
                    continue
                try:
                    area, item = int(row.get("Area Code") or 0), int(row.get("Item Code") or 0)
                    if element == "production":
                        if area != TURKEY or item not in PRODUCTION_ITEMS:
                            continue
                    elif area not in AREAS or item not in ITEMS:
                        continue
                except ValueError:
                    continue
                yield row


def fetch_bulk(years, opener=urllib.request.urlopen, source=BULK):
    req = urllib.request.Request(source, headers={"User-Agent": "AgroEngineResearch"})
    with tempfile.NamedTemporaryFile(suffix=".zip") as tmp:
        with opener(req, timeout=300) as r:
            size = 0
            while chunk := r.read(1 << 20):
                size += len(chunk)
                if size > BULK_LIMIT:
                    raise ValueError("FAOSTAT toplu dosyası beklenenden büyük")
                tmp.write(chunk)
        tmp.flush()
        return {"data": list(bulk_rows(tmp.name, years))}


def fetch_release(years, opener=urllib.request.urlopen):
    return fetch_bulk(years, opener, source=RELEASE_BULK)


def _price_keep(years):
    wanted = {str(y) for y in years}

    def keep(row):
        if str(row.get("Year")) not in wanted:
            return False
        element = str(row.get("Element") or "").lower()
        if "producer price" not in element or "usd" not in element:
            return False
        try:
            area, item = int(row.get("Area Code") or 0), int(row.get("Item Code") or 0)
        except ValueError:
            return False
        return area in AREAS and item in ITEMS

    return keep


def fetch_price_zip(years, opener=urllib.request.urlopen, source=PP_RELEASE):
    """PP toplu ZIP. Aylık satır parse_prices'ta elenir."""
    req = urllib.request.Request(source, headers={"User-Agent": "AgroEngineResearch"})
    keep = _price_keep(years)
    with tempfile.NamedTemporaryFile(suffix=".zip") as tmp:
        with opener(req, timeout=300) as r:
            size = 0
            while chunk := r.read(1 << 20):
                size += len(chunk)
                if size > BULK_LIMIT:
                    raise ValueError("FAOSTAT toplu dosyası beklenenden büyük")
                tmp.write(chunk)
        tmp.flush()
        with zipfile.ZipFile(tmp.name) as z:
            name = next(n for n in z.namelist() if n.lower().endswith(".csv") and "all_data" in n.lower())
            with z.open(name) as raw:
                reader = csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace"))
                return {"data": [row for row in reader if keep(row)]}


def fetch_price_release(years, opener=urllib.request.urlopen):
    return fetch_price_zip(years, opener, source=PP_RELEASE)


def fetch_price_bulk(years, opener=urllib.request.urlopen):
    return fetch_price_zip(years, opener, source=PP_BULK)


def tum_yillar(bugun=None):
    """2001'den bu yıla. Yıl sabit yazılmaz: yazıldığında yeni yayımlanan yıl hiç okunmuyordu (23 Aralık 2026'ya kadar 2024)."""
    from datetime import date
    return list(range(ILK_YIL, (bugun or date.today()).year + 1))


def _saklanan(durum, years, simdi, gun):
    """Sunucudaki son iyi okuma; `gun` günden eskiyse ya da başka yıllar içinse None. gun=None: ne kadar eski olursa olsun."""
    from datetime import datetime, timedelta
    try:
        s = json.loads(Path(durum).read_text(encoding="utf-8"))
        eski = simdi - datetime.fromisoformat(s["okundu"])
        return s if gun is None or (s["yillar"] == list(years) and eski <= timedelta(days=gun)) else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _release_bayat(opener, simdi):
    """Release kopyası 45 günden eskiyse FAO'nun kendi dosyası önce denenir. Künye okunamazsa sıra değişmez (K-014)."""
    from datetime import datetime, timedelta
    try:
        with opener(urllib.request.Request(RELEASE_KUNYE, headers={"User-Agent": "AgroEngineResearch"}), timeout=60) as r:
            return simdi - datetime.fromisoformat(json.loads(r.read(1 << 20))["indirme_zamani"]) > timedelta(days=45)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def guncel(output, years, durum, opener=urllib.request.urlopen, simdi=None):
    """Sunucu yolu: FAO haftada bir okunur, arada ve kaynak kapalıyken son iyi okuma kullanılır; veri her döngüde hazırdır."""
    from datetime import datetime, timezone
    simdi, years, p = simdi or datetime.now(timezone.utc), list(years), Path(output)
    p.mkdir(parents=True, exist_ok=True)
    saklanan = _saklanan(durum, years, simdi, TAZE_GUN)
    if not saklanan:
        rapor = run(output, years, opener, release_sonda=_release_bayat(opener, simdi))
        if rapor["status"] == "ok" and rapor["producer_prices"]["status"] == "ok":
            uretim = json.loads((p / "faostat-production.json").read_text(encoding="utf-8"))
            son = max(int(o["period"]) for o in rapor["observations"])
            gecici = Path(durum).with_suffix(".tmp")
            gecici.write_text(json.dumps({"okundu": simdi.isoformat(), "yillar": years, "veri_sonu": f"{son}-12-31", "rapor": rapor,
                                          "uretim": uretim}, ensure_ascii=False), encoding="utf-8")
            gecici.replace(durum)
            return rapor
        saklanan = _saklanan(durum, years, simdi, None)
        if not saklanan:
            return rapor
        saklanan["rapor"]["okunamadi"] = {"qcl": rapor["attempts"], "pp": rapor["producer_prices"]["attempts"]}
    rapor = {**saklanan["rapor"], "saklanan_kopya": saklanan["okundu"]}
    (p / "faostat-observations.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2))
    (p / "faostat-production.json").write_text(json.dumps(saklanan["uretim"], ensure_ascii=False, indent=2))
    print(json.dumps({"faostat": "saklanan", "okundu": saklanan["okundu"], "veri_sonu": saklanan["veri_sonu"],
                      "okunamadi": rapor.get("okunamadi")}, ensure_ascii=False))
    return rapor


def run(output, years, opener=urllib.request.urlopen, release_sonda=False):
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)

    def sirala(yollar):
        return sorted(yollar, key=lambda y: y[0] == "release") if release_sonda else yollar
    attempts = []
    observations, status, method = [], "unavailable", None
    production = []
    for name, getter in sirala((("api", fetch), ("release", fetch_release), ("bulk", fetch_bulk))):
        try:
            payload = getter(years, opener)
            observations = parse(payload, years)
            production = parse_production(payload, years) or production
            status, method = ("ok" if observations else "empty"), name
            attempts.append({"method": name, "status": status})
            if observations:
                break
        except Exception as e:  # ağ hatası raporlanır; boşmuş gibi davranılmaz
            attempts.append({"method": name, "status": "unavailable", "error": str(e)[:300]})
    # Çiftçi satış fiyatı (PP) ayrı anahtarda: verim gözlemlerine ve maliyete karışmaz.
    # API kapalıyken QCL ile aynı yedek: Release eki, olmazsa FAO toplu dosyası.
    from datetime import date
    accessed = date.today().isoformat()
    prices, price_status, price_method, price_error = [], "unavailable", None, None
    price_attempts = []
    for name, getter in sirala((("api", fetch_prices), ("release", fetch_price_release), ("bulk", fetch_price_bulk))):
        try:
            got = parse_prices(getter(years, opener), years, accessed)
            st = "ok" if got else "empty"
            price_attempts.append({"method": name, "status": st})
            prices, price_status, price_method, price_error = got, st, name, None
            if got:
                break
        except Exception as e:  # ağ hatası raporlanır; boş fiyat uydurulmaz
            price_error = str(e)[:300]
            price_attempts.append({"method": name, "status": "unavailable", "error": price_error})
    report = {"source": "FAOSTAT QCL", "years": list(years), "status": status, "method": method,
              "attempts": attempts, "observations": observations, "publish_enabled": False,
              "producer_prices": {"status": price_status, "method": price_method, "error": price_error,
                                  "attempts": price_attempts, "label": "fiyat (maliyet değil)",
                                  "observations": prices}}
    (p / "faostat-observations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    # Üretim miktarı ayrı dosyada: yalnız gösterge hazinesine (çapraz doğrulama) girer, eksik motoruna verilmez.
    (p / "faostat-production.json").write_text(json.dumps({"source": "FAOSTAT QCL", "observations": production},
                                                          ensure_ascii=False, indent=2))
    print(json.dumps({"faostat": status, "method": method, "observations": len(observations),
                      "attempts": attempts,
                      "producer_prices": {"status": price_status, "method": price_method,
                                          "observations": len(prices), "attempts": price_attempts}},
                     ensure_ascii=False))
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("output", nargs="?", default="pilot-output")
    parser.add_argument("--years", help="virgülle; verilmezse 2001'den bu yıla")
    parser.add_argument("--durum", help="son iyi okumanın saklandığı dosya (sunucu)")
    args = parser.parse_args()
    yillar = [int(y) for y in args.years.split(",")] if args.years else tum_yillar()
    if args.durum:
        guncel(args.output, yillar, args.durum)
    else:
        run(args.output, yillar)
