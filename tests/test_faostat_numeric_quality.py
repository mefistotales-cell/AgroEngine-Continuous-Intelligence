import pytest

from app.comparison.faostat import parse, parse_prices, parse_production


@pytest.mark.parametrize("value", [None, "", "bad", "NaN", "Infinity", "-Infinity", -1, True])
def test_invalid_values_rejected_in_all_series(value):
    row = {"Area Code": 223, "Item Code": 15, "Year": 2023, "Value": value}
    assert not parse({"data": [dict(row, Element="Yield", Unit="kg/ha")]}, [2023])
    assert not parse_production({"data": [dict(row, Element="Production", Unit="t")]}, [2023])
    assert not parse_prices({"data": [dict(row, Element="Producer Price (USD/tonne)", Unit="USD")]},
                            [2023], "2026-12-12")


@pytest.mark.parametrize("value", [0, "0", 1.25, "2.5"])
def test_valid_values_preserved_in_all_series(value):
    row = {"Area Code": 223, "Item Code": 15, "Year": 2023, "Value": value}
    assert parse({"data": [dict(row, Element="Yield", Unit="kg/ha")]}, [2023])[0]["value"] == str(value)
    assert parse_production({"data": [dict(row, Element="Production", Unit="t")]}, [2023])[0]["value"] == str(value)
    assert parse_prices({"data": [dict(row, Element="Producer Price (USD/tonne)", Unit="USD")]},
                        [2023], "2026-12-12")[0]["value"] == str(value)
