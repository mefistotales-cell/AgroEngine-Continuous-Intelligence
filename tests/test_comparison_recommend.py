import json

import pytest

from app.comparison.gaps import record
from app.comparison.recommend import NOT_SET, STATUS_READY, STATUS_WEAK, card, run, scenarios


def strong_gap(**kw):
    g = record("practice_absent", "technology|tomato", "Robot hasat; Türkiye karşılığı yok",
               ["https://a.example/1", "https://b.example/2"], "orta", ["tomato"], topic="technology")
    g.update(kw)
    return g


def test_weak_evidence_gets_no_recommendation():
    weak = record("practice_absent", "k", "t", ["https://a.example/1"], "düşük", ["tomato"], topic="technology")
    c = card(weak)
    assert c["status"] == STATUS_WEAK and "what" not in c and c["publishable"] is False


def test_card_without_assumptions_never_invents_numbers():
    c = card(strong_gap())
    assert c["status"] == STATUS_READY
    assert c["cost_range"] == NOT_SET and c["expected_benefit"] == NOT_SET and c["scenario_source"] is None
    assert c["pilot"]["participants"] == NOT_SET
    assert c["pilot"]["region"].startswith("Çukurova") and c["pilot"]["subject"] == "tomato"
    assert "kooperatif" in " ".join(c["who"]) and len(c["risks_and_counterarguments"]) >= 5
    assert c["requires_editor"] and c["publishable"] is False


def test_metric_playbook_preferred_over_topic():
    gap = record("indicator_behind", "crop_yield|wheat", "Verim farkı",
                 ["https://ec.europa.eu/x", "https://data.tuik.gov.tr/y"], "yüksek", ["wheat"], metric="crop_yield")
    c = card(gap)
    assert "Verim farkının" in c["what"] and "crop_yield" in c["pilot"]["success_metric"]


def test_scenarios_low_mid_high_with_source():
    a = {"cost": 1000, "share": 40, "reduction": {"low": 5, "mid": 10, "high": 20}, "source": "https://source.example/cost"}
    c = card(strong_gap(), a)
    assert c["expected_benefit"] == {"low": "20", "mid": "40", "high": "80"}
    assert c["scenario_source"] == "https://source.example/cost"
    assert all(v["status"] == "hypothetical" for v in c["cost_range"].values())


def test_scenarios_reject_unsourced_or_incomplete_assumptions():
    assert scenarios(None) is None
    with pytest.raises(ValueError):
        scenarios({"cost": 1000, "share": 40, "reduction": {"low": 5, "mid": 10, "high": 20}, "source": "elle"})
    with pytest.raises(ValueError):
        scenarios({"cost": 1000, "share": 40, "reduction": {"mid": 10}, "source": "https://s.example/"})
    with pytest.raises(ValueError):
        scenarios({"cost": 1000, "reduction": {"low": 1, "mid": 2, "high": 3}, "source": "https://s.example/"})


def test_run_reads_gaps_and_skips_closed(tmp_path):
    closed = strong_gap(status="closed")
    closed["id"] = "closed1"
    gaps = [strong_gap(), closed,
            record("practice_absent", "x", "t", ["https://a.example/9"], "düşük", ["wheat"], topic="policy")]
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": gaps}))
    report = run(tmp_path)
    assert report["counts"] == {"ready": 1, "weak": 1} and report["publish_enabled"] is False
    assert json.loads((tmp_path / "recommendations.json").read_text())["cards"][0]["status"] == STATUS_READY


def test_run_without_gaps(tmp_path):
    assert run(tmp_path)["cards"] == []
