"""AgroEngine hesabı iskeleti: kaynaklı fiyat × kaynaklı miktar, birim cebiri, eksikte toplam yok, resmî değil etiketi."""
import json
from pathlib import Path
import pytest
from app import agroengine_hesap as ah

ROOT = Path(__file__).resolve().parents[1]
DATA = ah.load()
PRICES = ah.load_prices()
SRC = {"id": "test-kaynak", "url": "https://example.org/x", "title": "T", "publisher": "Y", "published": "2026-01-01",
       "province": "Adana", "crop": "pamuk", "crop_key": "cotton"}


def entry(i, comp, vt, unit, source="test-kaynak", period="2026"):
    return {"id": i, "source": source, "component": comp, "key": "kira:tarla" if comp == "kira" else f"{comp}:x", "item": comp, "value": float(vt.replace(",", ".")), "value_text": vt, "unit": unit,
            "period": period, "quote": f"{comp} {vt} {unit}", "note": None, "province": "Adana", "crop": "pamuk", "region": "Adana", "year": 2026, "document": source}


def synthetic():
    data = json.loads(json.dumps(DATA))
    data["sources"] = [SRC]
    data["quantities"], data["prices"] = [], []
    return data


def test_repository_data_is_clean_and_has_no_worked_example():
    assert ah.problems(DATA) == []
    assert ah.price_problems(PRICES) == []
    assert DATA["label"] == "AgroEngine hesabı (resmî değil)" == ah.LABEL
    assert DATA["publish_enabled"] is False
    # örnek hesap yok: hiçbir ürün-il için yedi bileşenin hepsi kaynaklı fiyat ve miktarla uyuşmuyor (bkz. aşağıdaki testler)
    assert DATA["cases"] == []
    assert [c["id"] for c in DATA["components"]] == list(ah.COMPONENTS)


def test_real_data_gives_no_total_and_lists_missing_components():
    for prov, crop in (("Adana", "pamuk"), ("Hatay", "pamuk")):
        r = ah.calculate(DATA, prov, crop)
        assert r["total"] is None
        got = {m["component"] for m in r["missing"]}
        assert {"gübre", "ilaç", "tohum", "işçilik", "sulama"} <= got
        assert r["label"] == "AgroEngine hesabı (resmî değil)" and r["official"] is False
        assert r["counts_toward_province_coverage"] is False


def test_hatay_diesel_period_mismatch_is_flagged_not_mixed():
    r = ah.calculate(DATA, "Hatay", "pamuk")
    assert any(m["component"] == "mazot" for m in r["missing"])
    reasons = [i["reason"] for i in r["issues"] if i.get("quantity_id", "").startswith("semerci-celik-2019-hatay-pamuk")]
    assert any("dönem uyuşmuyor (miktar 2016, fiyat 2021)" in x for x in reasons)
    assert "mazot" not in r["components"]


def test_adana_rent_with_two_years_is_ambiguous_not_guessed():
    r = ah.calculate(DATA, "Adana", "pamuk")
    assert "kira" not in r["components"]
    assert any("birden fazla fiyat" in i["reason"] for i in r["issues"])


def test_prices_have_source_date_region_unit_and_quote():
    docs = {d["id"]: d for d in PRICES["documents"]}
    assert len(PRICES["prices"]) == 21
    for p in PRICES["prices"]:
        d = docs[p["document"]]
        assert d["url"].startswith("https://") and d["publisher"] and d["published"] and d["official"] is False
        assert p["region"] and p["date"] and p["year"] and p["unit"] and p["quote"] and p["official"] is False
        assert p["value_text"] in p["quote"]
    # basın aktarımı etiketli (TÜİK ücret istatistiği basından)
    assert docs["tuik-ucret-2021-gazette"]["press_report"] is True


def test_known_price_values():
    byid = {p["id"]: p for p in PRICES["prices"]}
    assert byid["tzob-2021-11:01"]["value"] == 11400 and byid["tzob-2021-11:01"]["unit"] == "TL/ton"
    assert byid["tzob-2021-11:02"]["value"] == 12450
    assert (byid["tzob-2022-01:03"]["value"], byid["tzob-2022-01:04"]["value"]) == (6.68, 11.56)
    assert byid["tzob-2022-01:05"]["value"] == 86 and byid["tzob-2022-01:05"]["unit"] == "kuruş/kWh"
    wages = {(p["region"], p["year"], p["key"]): p["value"] for p in PRICES["prices"] if p["component"] == "işçilik"}
    assert wages[("Adana", 2021, "işçilik:gün_erkek")] == 113 and wages[("Mersin", 2021, "işçilik:gün_kadın")] == 96
    assert wages[("Hatay", 2021, "işçilik:gün_kadın")] == 75


def test_price_years_helper():
    assert ah.years("2020-2021") == {2020, 2021} and ah.years("2016") == {2016}
    assert ah.years("belirtilmedi (Sağlam 2000)") is None


def test_ton_to_kg_and_kurus_conversions_are_exact_definitions():
    p = {"id": "p", "unit": "TL/ton"}
    assert ah.price_factor(p, "kg") == pytest.approx(0.001)
    assert ah.price_factor({"id": "p", "unit": "kuruş/kWh"}, "kWh") == pytest.approx(0.01)
    with pytest.raises(ValueError):
        ah.price_factor({"id": "p", "unit": "TL/gün"}, "saat")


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
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"])
    assert r["missing"] == []
    assert r["total"] == pytest.approx(30 * 20 + 2 * 5 + 10 * 1 + 4 * 2 + 5 * 3 + 7 * 3 + 100 * 1)
    assert r["label"] == "AgroEngine hesabı (resmî değil)" and r["counts_toward_province_coverage"] is False


def test_missing_component_gives_no_total():
    data = synthetic()
    for i, comp in enumerate(ah.COMPONENTS[:-1]):
        data["prices"].append(entry(f"p{i}", comp, "2", "TL/kg"))
        data["quantities"].append(entry(f"q{i}", comp, "3", "kg/da"))
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"])
    assert r["total"] is None and [m["component"] for m in r["missing"]] == ["kira"]


def test_period_mismatch_blocks_synthetic_total():
    data = synthetic()
    spec = {"gübre": ("30", "TL/kg", "20", "kg/da"), "mazot": ("2", "TL/lt", "5", "lt/da"), "ilaç": ("10", "TL/lt", "1", "lt/da"),
            "tohum": ("4", "TL/kg", "2", "kg/da"), "işçilik": ("5", "TL/saat", "3", "saat/da"), "sulama": ("7", "TL/defa", "3", "defa/da"),
            "kira": ("100", "TL/da", "1", "da/da")}
    for n, (comp, (pv, pu, qv, qu)) in enumerate(spec.items()):
        data["prices"].append(entry(f"p{n}", comp, pv, pu))
        data["quantities"].append(entry(f"q{n}", comp, qv, qu, period="2016" if comp == "mazot" else "2026"))
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"])
    assert r["total"] is None and any(m["component"] == "mazot" for m in r["missing"])
    assert any("dönem uyuşmuyor" in i["reason"] for i in r["issues"])


def test_mixed_price_years_give_no_total():
    data = synthetic()
    for n, comp in enumerate(ah.COMPONENTS):
        pr = entry(f"p{n}", comp, "2", "TL/da" if comp == "kira" else "TL/kg", period="2025")
        pr["year"] = 2025 if comp == "gübre" else 2026
        data["prices"].append(pr)
        data["quantities"].append(entry(f"q{n}", comp, "3", "da/da" if comp == "kira" else "kg/da", period="2025-2026"))
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"])
    assert r["mixed_price_years"] is True and r["total"] is None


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
