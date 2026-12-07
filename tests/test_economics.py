import pytest

from app import economics as ec

SRC = "https://kaynak.example/rapor"


def p(value, low=None, high=None, kind="varsayım"):
    out = {"value": value, "kind": kind, "source": SRC}
    if low is not None:
        out.update(low=low, high=high)
    return out


CASE = {"name": "Damla sulama, mısır", "currency": "TRY", "unit": "da", "period": "2026",
        "params": {"capex": p(10000, kind="ölçülmüş"), "years": p(5), "discount_rate": p(0.25),
                   "yield_gain": p(100, 50, 150), "price": p(12, 10, 14, kind="ölçülmüş"),
                   "cost_saving": p(500, 300, 700), "opex_change": p(200)}}


def test_npv_irr_payback_math():
    flows = [-1000, 500, 500, 500]
    assert ec.npv(0, flows) == 500
    assert ec.npv(0.1, flows) == pytest.approx(243.43, abs=0.01)
    assert ec.irr(flows) == pytest.approx(0.2338, abs=1e-4)
    assert ec.payback(flows) == 2.0
    assert ec.payback([-1000, 400, 400, 400]) == pytest.approx(2.5)
    assert ec.payback([-1000, 100, 100]) is None
    assert ec.irr([100, 100]) is None


def test_case_evaluation():
    out = ec.analyze(CASE, runs=2000)
    # yıllık fayda = 100×12 + 500 − 200 = 1500; 5 yıl
    assert out["result"]["annual_benefit"] == 1500
    # 10000 / 1500 = 6,7 yıl > 5 yıllık ömür: geri ödemez, NBD negatif
    assert out["result"]["payback_years"] is None and out["result"]["npv"] < 0
    assert out["result"]["label"] == "hesaplanan" and out["publish_enabled"] is False
    assert out["measured_inputs"] == ["capex", "price"] and "yield_gain" in out["assumed_inputs"]
    u = out["uncertainty"]
    assert u["npv_p10"] <= u["npv_p50"] <= u["npv_p90"] and 0 <= u["share_npv_positive"] <= 1
    assert out["sensitivity"][0]["param"] in ("yield_gain", "price", "cost_saving")


def test_monte_carlo_is_reproducible():
    params = ec.validate(CASE)
    assert ec.monte_carlo(params, 500, seed=7) == ec.monte_carlo(params, 500, seed=7)


def test_unsourced_or_invalid_inputs_rejected():
    bad = {**CASE, "params": {**CASE["params"], "capex": {"value": 100, "kind": "varsayım"}}}
    with pytest.raises(ValueError):
        ec.analyze(bad)
    with pytest.raises(ValueError):
        ec.analyze({**CASE, "params": {**CASE["params"], "capex": p(100, kind="tahmin")}})
    with pytest.raises(ValueError):
        ec.analyze({**CASE, "currency": "GBP"})
    with pytest.raises(ValueError):
        ec.analyze({**CASE, "params": {**CASE["params"], "yield_gain": p(100, 120, 150)}})
    no_benefit = {k: v for k, v in CASE["params"].items() if k not in ("yield_gain", "cost_saving")}
    with pytest.raises(ValueError):
        ec.analyze({**CASE, "params": no_benefit})
