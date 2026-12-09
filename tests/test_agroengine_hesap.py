"""AgroEngine hesabı iskeleti: kaynaklı fiyat × kaynaklı miktar, birim cebiri, eksikte toplam yok, resmî değil etiketi."""
import json
from pathlib import Path
import pytest
from app import agroengine_hesap as ah

ROOT = Path(__file__).resolve().parents[1]
DATA = ah.load()
SRC = {"id": "test-kaynak", "url": "https://example.org/x", "title": "T", "publisher": "Y", "published": "2026-01-01",
       "province": "Adana", "crop": "pamuk", "crop_key": "cotton"}


def entry(i, comp, vt, unit, source="test-kaynak"):
    return {"id": i, "source": source, "component": comp, "item": comp, "value": float(vt.replace(",", ".")), "value_text": vt, "unit": unit,
            "period": "2026", "quote": f"{comp} {vt} {unit}", "note": None, "province": "Adana", "crop": "pamuk"}


def synthetic():
    data = json.loads(json.dumps(DATA))
    data["sources"] = [SRC]
    data["quantities"], data["prices"] = [], []
    return data


def test_repository_data_is_clean_and_has_no_worked_example():
    assert ah.problems(DATA) == []
    assert DATA["label"] == "AgroEngine hesabı (resmî değil)" == ah.LABEL
    assert DATA["publish_enabled"] is False
    # kaynaklı girdi fiyatı yok; bu yüzden örnek hesap yok
    assert DATA["prices"] == [] and DATA["cases"] == []
    assert [c["id"] for c in DATA["components"]] == list(ah.COMPONENTS)


def test_real_data_gives_no_total_and_lists_missing_components():
    for prov, crop in (("Adana", "pamuk"), ("Hatay", "pamuk")):
        r = ah.calculate(DATA, prov, crop)
        assert r["total"] is None
        assert {m["component"] for m in r["missing"]} == set(ah.COMPONENTS)
        assert r["label"] == "AgroEngine hesabı (resmî değil)" and r["official"] is False
        assert r["counts_toward_province_coverage"] is False


def test_every_quantity_has_source_quote_and_unit():
    src = {s["id"]: s for s in DATA["sources"]}
    for q in DATA["quantities"]:
        assert ah.has_source(q, src), q["id"]
        ah.per_da(q)


def test_hectare_converted_to_decare_by_definition():
    q = next(q for q in DATA["quantities"] if q["unit"] == "lt/ha")
    assert ah.per_da(q) == (pytest.approx(q["value"] / 10), "lt")


def test_complete_synthetic_case_sums_price_times_quantity():
    data = synthetic()
    spec = {"gübre": ("30", "TL/kg", "20", "kg/da"), "mazot": ("2", "TL/lt", "5", "lt/da"), "ilaç": ("10", "TL/lt", "1", "lt/da"),
            "tohum": ("4", "TL/kg", "2", "kg/da"), "işçilik": ("5", "TL/saat", "3", "saat/da"), "sulama": ("7", "TL/defa", "3", "defa/da"),
            "kira": ("100", "TL/da", "1", "da/da")}
    n = 0
    for comp, (pv, pu, qv, qu) in spec.items():
        n += 1
        data["prices"].append(entry(f"p{n}", comp, pv, pu))
        data["quantities"].append(entry(f"q{n}", comp, qv, qu))
    r = ah.calculate(data, "Adana", "pamuk")
    assert r["missing"] == []
    assert r["total"] == pytest.approx(30 * 20 + 2 * 5 + 10 * 1 + 4 * 2 + 5 * 3 + 7 * 3 + 100 * 1)
    assert r["label"] == "AgroEngine hesabı (resmî değil)" and r["counts_toward_province_coverage"] is False


def test_missing_component_gives_no_total():
    data = synthetic()
    for i, comp in enumerate(ah.COMPONENTS[:-1]):
        data["prices"].append(entry(f"p{i}", comp, "2", "TL/kg"))
        data["quantities"].append(entry(f"q{i}", comp, "3", "kg/da"))
    r = ah.calculate(data, "Adana", "pamuk")
    assert r["total"] is None and [m["component"] for m in r["missing"]] == ["kira"]


def test_unit_mismatch_is_rejected():
    src = {SRC["id"]: SRC}
    with pytest.raises(ValueError):
        ah.component_cost(entry("p", "mazot", "2", "TL/lt"), entry("q", "mazot", "3", "kg/da"), src)
    with pytest.raises(ValueError):
        ah.component_cost(entry("p", "mazot", "2", "USD/lt"), entry("q", "mazot", "3", "lt/da"), src)
    assert ah.component_cost(entry("p", "mazot", "2", "TL/lt"), entry("q", "mazot", "30", "lt/ha"), src) == pytest.approx(6.0)


def test_unsourced_component_is_rejected():
    src = {SRC["id"]: SRC}
    p, q = entry("p", "mazot", "2", "TL/lt"), entry("q", "mazot", "3", "lt/da")
    q["source"] = "yok"
    with pytest.raises(ValueError):
        ah.component_cost(p, q, src)
    q["source"] = "test-kaynak"
    q["quote"] = ""
    with pytest.raises(ValueError):
        ah.component_cost(p, q, src)


def test_incomplete_case_flagged_by_problems():
    data = json.loads(json.dumps(DATA))
    data["cases"] = [{"province": "Adana", "crop": "pamuk"}]
    assert any("tamamlanmamış" in e for e in ah.problems(data))


def test_not_wired_to_province_coverage():
    assert ah.COUNTS_TOWARD_PROVINCE_COVERAGE is False
    text = (ROOT / "app" / "agroengine_hesap.py").read_text(encoding="utf-8")
    assert "duckdb" not in text and "import app.target_progress" not in text and "from app.cost_discovery" not in text
