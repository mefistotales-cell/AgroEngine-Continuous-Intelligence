import io
import json

import pytest

from app.comparison.faostat import AREAS, ITEMS, parse, run, url

SAMPLE = {"data": [
    {"Area Code": "223", "Area": "Türkiye", "Item Code": "15", "Item": "Wheat", "Element Code": "5412", "Element": "Yield",
     "Year": "2023", "Unit": "kg/ha", "Value": 2900.5, "Flag": "A"},
    {"Area Code": "203", "Area": "Spain", "Item Code": "15", "Item": "Wheat", "Element Code": "5412", "Element": "Yield",
     "Year": "2023", "Unit": "kg/ha", "Value": 2500, "Flag": "A"},
    {"Area Code": "223", "Area": "Türkiye", "Item Code": "15", "Item": "Wheat", "Element Code": "5312", "Element": "Area harvested",
     "Year": "2023", "Unit": "ha", "Value": 6800000, "Flag": "A"},
    {"Area Code": "999", "Area": "X", "Item Code": "15", "Element": "Yield", "Year": "2023", "Unit": "kg/ha", "Value": 1},
    {"Area Code": "223", "Item Code": "56", "Element": "Yield", "Year": "2023", "Unit": "kg/ha", "Value": None},
    {"Area Code": "223", "Item Code": "15", "Element": "Yield", "Year": "2019", "Unit": "kg/ha", "Value": 2700},
]}


def test_parse_keeps_only_yield_rows_with_values_in_known_areas_and_years():
    obs = parse(SAMPLE, [2022, 2023])
    assert [(o["region"], o["value"]) for o in obs] == [("Türkiye", "2900.5"), ("İspanya", "2500")]
    first = obs[0]
    assert first["metric"] == "crop_yield" and first["subject"] == "wheat" and first["unit"] == "kg/ha"
    assert first["source"].startswith("https://www.fao.org/faostat/") and "element=5412" in first["source_record"]


def test_url_covers_turkey_mediterranean_peers_and_cukurova_crops():
    u = url([2023])
    assert "area=223%2C203%2C106%2C84" in u and "item=15%2C56%2C328%2C490%2C388" in u
    assert AREAS[223] == "Türkiye" and ITEMS[328] == ("crop_yield", "cotton")


def test_run_reports_unavailable_instead_of_silent_empty(tmp_path):
    def broken(*a, **k):
        raise OSError("network down")
    report = run(tmp_path, [2023], opener=broken)
    assert report["status"] == "unavailable" and report["method"] is None
    assert [a["method"] for a in report["attempts"]] == ["api", "release", "bulk"]
    assert all("network down" in a["error"] for a in report["attempts"])
    assert json.loads((tmp_path / "faostat-observations.json").read_text())["observations"] == []


def test_faostat_pairs_produce_indicator_gap(tmp_path):
    pytest.importorskip("duckdb")
    from app.comparison.gaps import run as gaps_run
    sample = {"data": [
        {"Area Code": "223", "Item Code": "328", "Element Code": "5412", "Element": "Yield", "Year": "2023", "Unit": "kg/ha", "Value": 3000},
        {"Area Code": "203", "Item Code": "328", "Element Code": "5412", "Element": "Yield", "Year": "2023", "Unit": "kg/ha", "Value": 4000},
    ]}
    from app.comparison.indicators import validate
    observations = [validate(o) for o in parse(sample, [2023])]
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": []}))
    (tmp_path / "comparison-report.json").write_text(json.dumps({"matches": []}))
    report = gaps_run(tmp_path, observations=observations, day="2026-12-06")
    gap = next(g for g in report["gaps"] if g["type"] == "indicator_behind")
    assert gap["subjects"] == ["cotton"] and gap["cukurova_priority"] and gap["weak_evidence"]


def test_bulk_fallback_reads_zip_csv(tmp_path):
    import zipfile
    from app.comparison import faostat
    rows = ("Area Code,Area,Item Code,Item,Element Code,Element,Year Code,Year,Unit,Value,Flag\n"
            "223,Türkiye,328,Seed cotton,5412,Yield,2023,2023,kg/ha,4500,A\n"
            "203,Spain,328,Seed cotton,5412,Yield,2023,2023,kg/ha,3500,A\n"
            "223,Türkiye,328,Seed cotton,5312,Area harvested,2023,2023,ha,500000,A\n"
            "1,Afghanistan,15,Wheat,5412,Yield,2023,2023,kg/ha,2000,A\n")
    zpath = tmp_path / "bulk.zip"
    with zipfile.ZipFile(zpath, "w") as z:
        z.writestr("Production_Crops_Livestock_E_All_Data_(Normalized).csv", rows)
    data = zpath.read_bytes()

    class Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    def opener(req, timeout=0):
        if "fenixservices" in req.full_url:
            raise OSError("HTTP Error 521")
        if req.full_url == faostat.RELEASE_BULK:
            raise OSError("HTTP Error 404")  # Release eki yoksa FAO toplu sunucusu son çare
        return Resp(data)

    report = faostat.run(tmp_path, [2023], opener=opener)
    assert report["status"] == "ok" and report["method"] == "bulk"
    assert [a["method"] for a in report["attempts"]] == ["api", "release", "bulk"]
    assert [(o["region"], o["value"]) for o in report["observations"]] == [("Türkiye", "4500"), ("İspanya", "3500")]


def _pair(turkey_value):
    base = dict(metric="crop_yield", subject="wheat", period="2023", unit="kg/ha", method="FAOSTAT")
    world = dict(base, region="İspanya", value="4000", source="https://www.fao.org/faostat/a")
    turkey = dict(base, region="Türkiye", value=str(turkey_value), source="https://www.fao.org/faostat/b")
    return {"status": "comparable_unverified", "world": world, "turkey": turkey, "percent_difference": "-25"}


NATIONAL = [dict(metric="crop_yield", subject="wheat", period="2023/24", unit="kg/da", value="322",
                 region="Türkiye", source="https://arastirma.tarimorman.gov.tr/tepge/x", source_record="tablo")]
CATALOG = {"crop_yield": {"label": "Bitkisel verim", "direction": "higher"}}


def test_national_source_consistency_checked_automatically():
    from app.comparison.gaps import indicator_gaps
    assert indicator_gaps([_pair(3219.9)], CATALOG)[0]["weak_evidence"]
    ok = indicator_gaps([_pair(3219.9)], CATALOG, national=NATIONAL)[0]
    s = ok["turkey_corroboration"][0]
    # 2023/24 pazarlama yılı → 2023 hasadı; 322 kg/da → 3220 kg/ha; fark %0,00
    assert s["harvest_year"] == "2023" and s["converted_value"] == "3220" and s["consistency"] == "tutarlı"
    assert ok["turkey_value_check"] == "tutarlı" and not ok["weak_evidence"]
    bad = indicator_gaps([_pair(3000)], CATALOG, national=NATIONAL)[0]
    assert bad["turkey_corroboration"][0]["consistency"] == "tutarsız" and bad["weak_evidence"]


def test_same_primary_source_is_not_independent():
    from app.comparison.gaps import indicator_gaps, primary_source
    assert primary_source("https://www.fao.org/faostat/b", "Türkiye") == "TÜİK"
    assert primary_source("https://arastirma.tarimorman.gov.tr/tepge/x", "Türkiye") == "TÜİK"
    assert primary_source("https://www.fao.org/faostat/a", "İtalya") == "ISTAT"
    g = indicator_gaps([_pair(3219.9)], CATALOG, national=NATIONAL)[0]
    assert g["turkey_primary_sources"] == ["TÜİK"] and g["independence"].startswith("bağımsız değil")
    assert g["confidence"] == "orta" and g["confidence_if_independence_confirmed"] == "orta"


def test_unconvertible_unit_not_assumed_consistent():
    from app.comparison.gaps import indicator_gaps
    per_tree = [dict(NATIONAL[0], unit="kg/ağaç", value="101")]
    g = indicator_gaps([_pair(3219.9)], CATALOG, national=per_tree)[0]
    assert g["turkey_corroboration"][0]["consistency"] == "denetlenemedi" and g["weak_evidence"]


def test_producer_prices_labelled_price_not_cost(tmp_path):
    from app.comparison.faostat import parse_prices
    rows = {"data": [
        {"Area Code": 223, "Item Code": 15, "Year": 2023, "Element": "Producer Price (USD/tonne)", "Element Code": 5532,
         "Unit": "USD", "Value": 291.2},
        {"Area Code": 223, "Item Code": 15, "Year": 2023, "Element": "Producer Price (LCU/tonne)", "Element Code": 5530,
         "Unit": "LCU", "Value": 7000},  # yerel para serisi alınmaz
        {"Area Code": 223, "Item Code": 15, "Year": 2023, "Element": "Producer Price (USD/tonne)", "Unit": "USD", "Value": None},
    ]}
    out = parse_prices(rows, [2023], "2026-12-08")
    assert len(out) == 1 and out[0]["label"] == "fiyat" and out[0]["metric"] == "producer_price" and out[0]["subject"] == "wheat"
    assert out[0]["citation"] == ("FAO. 2026. FAOSTAT: Agricultural producer prices. Accessed on 2026-12-08. "
                                  "https://www.fao.org/faostat/en/#data/PP Licence: CC-BY-4.0")
    # yanlışlıkla maliyete yazılsa bile maliyet kalemi sayılmaz
    from app.cost_discovery import NOT_COST
    assert "price" in NOT_COST


def test_turkey_production_separate_from_yield():
    from app.comparison.faostat import parse, parse_production
    rows = {"data": [
        {"Area Code": 223, "Item Code": 15, "Year": 2023, "Element": "Production", "Element Code": 5510, "Unit": "t", "Value": 22000000},
        {"Area Code": 203, "Item Code": 15, "Year": 2023, "Element": "Production", "Unit": "t", "Value": 7000000},  # yalnız Türkiye
        {"Area Code": 223, "Item Code": 225, "Year": 2023, "Element": "Production", "Unit": "t", "Value": 650000},
        {"Area Code": 223, "Item Code": 15, "Year": 2023, "Element": "Yield", "Element Code": 5412, "Unit": "kg/ha", "Value": 3200}]}
    prod = parse_production(rows, [2023])
    assert {(p["subject"], p["value"], p["unit"]) for p in prod} == {("wheat", "22000000", "t"), ("hazelnut", "650000", "t")}
    assert all(p["metric"] == "crop_production" and p["region"] == "Türkiye" for p in prod)
    assert [o["metric"] for o in parse(rows, [2023])] == ["crop_yield"]  # verim gözlemleri değişmedi


def test_release_copy_is_read_before_fao_bulk(tmp_path):
    """K-014: API düşünce aynı ham ZIP önce Release ekinden okunur; FAO toplu sunucusuna gidilmez."""
    import zipfile
    from app.comparison import faostat
    rows = ("Area Code,Area,Item Code,Item,Element Code,Element,Year Code,Year,Unit,Value,Flag\n"
            "223,Türkiye,15,Wheat,5412,Yield,2023,2023,kg/ha,3000,A\n")
    zpath = tmp_path / "r.zip"
    with zipfile.ZipFile(zpath, "w") as z:
        z.writestr("Production_Crops_Livestock_E_All_Data_(Normalized).csv", rows)
    data, asked = zpath.read_bytes(), []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    def opener(req, timeout=0):
        asked.append(req.full_url)
        if "fenixservices" in req.full_url:
            raise OSError("HTTP Error 521")
        return Resp(data)

    report = faostat.run(tmp_path, [2023], opener=opener)
    assert report["status"] == "ok" and report["method"] == "release"
    assert faostat.RELEASE_BULK in asked and faostat.BULK not in asked
    assert faostat.RELEASE_BULK.startswith("https://github.com/") and faostat.RELEASE_BULK.endswith("Production_Crops_Livestock_E_All_Data_.Normalized.zip")


def test_price_uses_release_when_api_is_down(tmp_path):
    """API 521 iken üretici fiyatı Release ekinden okunur. Aylık satır ve yerel para alınmaz."""
    import zipfile
    from app.comparison import faostat
    qcl = ("Area Code,Item Code,Element Code,Element,Year,Unit,Value,Flag\n"
           "223,15,5412,Yield,2023,kg/ha,3000,A\n")
    pp = ("Area Code,Item Code,Element Code,Element,Year,Months Code,Months,Unit,Value,Flag\n"
          "223,15,5532,Producer Price (USD/tonne),2023,7021,Annual value,USD,291.2,A\n"
          "223,15,5532,Producer Price (USD/tonne),2023,7022,January,USD,10,A\n"
          "223,15,5530,Producer Price (LCU/tonne),2023,7021,Annual value,LCU,7000,A\n")
    qpath, ppath = tmp_path / "q.zip", tmp_path / "p.zip"
    with zipfile.ZipFile(qpath, "w") as z:
        z.writestr("Production_Crops_Livestock_E_All_Data_(Normalized).csv", qcl)
    with zipfile.ZipFile(ppath, "w") as z:
        z.writestr("Prices_E_All_Data_(Normalized).csv", pp)
    files = {faostat.RELEASE_BULK: qpath.read_bytes(), faostat.PP_RELEASE: ppath.read_bytes()}
    asked = []

    class Resp(io.BytesIO):
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    def opener(req, timeout=0):
        asked.append(req.full_url)
        if "fenixservices" in req.full_url:
            raise OSError("HTTP Error 521: <none>")
        if req.full_url not in files:
            raise OSError("istenmeyen adres")
        return Resp(files[req.full_url])

    report = faostat.run(tmp_path, [2023], opener=opener)
    fiyat = report["producer_prices"]
    assert fiyat["status"] == "ok" and fiyat["method"] == "release" and fiyat["label"] == "fiyat (maliyet değil)"
    assert fiyat["error"] is None
    assert [a["method"] for a in fiyat["attempts"]] == ["api", "release"]
    assert fiyat["attempts"][0]["status"] == "unavailable" and "521" in fiyat["attempts"][0]["error"]
    assert len(fiyat["observations"]) == 1
    row = fiyat["observations"][0]
    assert row["label"] == "fiyat" and row["metric"] == "producer_price" and row["value"] == "291.2"
    assert row["unit"] == "USD" and row["subject"] == "wheat" and row["region"] == "Türkiye"
    assert faostat.PP_BULK not in asked and faostat.BULK not in asked
