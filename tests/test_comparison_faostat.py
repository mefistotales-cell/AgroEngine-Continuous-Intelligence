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
    assert report["status"] == "unavailable" and "network down" in report["error"]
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
