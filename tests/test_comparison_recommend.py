import json

import pytest

from app.comparison.gaps import publisher, record, valid_source
from app.comparison.recommend import (NOT_SET, STATUS_NEEDS_TARGET, STATUS_READY, STATUS_WEAK, card, load_assumptions,
                                      main, risks, run, scenarios, target)

SCENARIO = {"cost": 1000, "share": 40, "reduction": {"low": 5, "mid": 10, "high": 20},
            "currency": "TRY", "unit": "da", "period": "2026", "source": "https://kaynak.example/maliyet"}
TARGET = {"metric": "hasat kaybı", "baseline": 12, "target": 9, "unit": "%", "source": "https://kaynak.example/kayip"}


def strong_gap(**kw):
    g = record("practice_absent", "technology|tomato", "Robot hasat; Türkiye karşılığı yok",
               ["https://a.example/1", "https://b.example/2"], "orta", ["tomato"], topic="technology")
    g.update(kw)
    return g


def indicator_gap():
    return record("indicator_behind", "crop_yield|wheat", "Verim farkı",
                  ["https://ec.europa.eu/x", "https://data.tuik.gov.tr/y"], "yüksek", ["wheat"], metric="crop_yield",
                  extra={"turkey_value": "300", "world_value": "700", "unit": "kg/da", "period": "2025", "direction": "higher"})


# 1 — Farklı alan adı bağımsızlık değildir
def test_subdomains_are_one_publisher_and_high_confidence_needs_confirmation():
    assert publisher("https://news.example.com/a") == publisher("https://www.example.com/b") == "example.com"
    assert publisher("https://www.tarimorman.gov.tr/x") == "tarimorman.gov.tr"
    assert publisher("https://data.tuik.gov.tr/x") != publisher("https://www.tarimorman.gov.tr/x")
    same = record("practice_absent", "k", "t", ["https://news.example.com/1", "https://www.example.com/2"], "orta", ["tomato"], topic="technology")
    assert same["weak_evidence"] and card(same)["status"] == STATUS_WEAK
    gap = indicator_gap()
    assert gap["confidence"] == "orta" and gap["confidence_if_independence_confirmed"] == "yüksek"
    assert card(gap)["confidence"] == "orta" and card(gap)["independence"]["confirmed"] is False
    confirmed = card(gap, {"independence": {"confirmed": True, "note": "Eurostat ve TÜİK ayrı ölçüm kurumları"}})
    assert confirmed["confidence"] == "yüksek" and confirmed["independence"]["confirmed"]
    assert card(gap, {"independence": {"confirmed": True, "note": ""}})["confidence"] == "orta"


# 2 — Kaynak doğrulaması yalnızca https başlangıcı değildir
@pytest.mark.parametrize("url", ["https://", "https://localhost/x", "https://127.0.0.1/x", "https://[::1]/x",
                                 "https://user:pw@example.com/x", "https://example.com:8443/x", "https://example/x",
                                 "https://example.com/a b", " https://example.com/x", "http://example.com/x",
                                 "https://example.123/x", None])
def test_invalid_sources_rejected(url):
    assert not valid_source(url)


def test_valid_sources_accepted():
    assert valid_source("https://www.tuik.gov.tr/x?y=1") and valid_source("https://example.com:443/x")
    with pytest.raises(ValueError):
        record("practice_absent", "k", "t", ["https://localhost/x"], "düşük")


# 3 — Para birimi, birim ve dönem zorunlu
def test_scenario_requires_currency_unit_period_and_reports_them():
    sim = scenarios(SCENARIO)
    assert sim["unit"] == "TRY/da" and sim["period"] == "2026"
    assert all(v["currency"] == "TRY" and v["unit"] == "TRY/da" and v["period"] == "2026" for v in sim["levels"].values())
    for key in ("currency", "unit", "period", "source"):
        bad = {k: v for k, v in SCENARIO.items() if k != key}
        with pytest.raises(ValueError):
            scenarios(bad)
    for field, value in (("currency", "TL"), ("period", "geçen yıl"), ("source", "https://localhost/x")):
        with pytest.raises(ValueError):
            scenarios({**SCENARIO, field: value})


def test_card_benefit_carries_unit_and_period():
    c = card(strong_gap(), {"scenario": SCENARIO, "target": TARGET})
    assert c["expected_benefit"]["mid"] == {"value": "40", "unit": "TRY/da", "period": "2026"}


# 4 — Konuya özel riskler
def test_topic_specific_risks_differ():
    tech = risks({"topic": "technology"})
    finance = risks({"topic": "finance"})
    assert tech[:2] == finance[:2] and tech[2:] != finance[2:]
    assert any("yedek parça" in r for r in tech) and any("Faiz" in r for r in finance)
    assert any("çeşit" in r for r in risks({"metric": "crop_yield"}))
    assert "editörce eklenmeli" in risks({"topic": "unknown"})[-1]


# 5 — Sayısal pilot hedefi
def test_indicator_gap_gets_numeric_target(monkeypatch):
    from app.comparison import recommend
    monkeypatch.setattr(recommend, "pilot_target_specs", lambda gap: [])
    goal = target(indicator_gap())
    assert goal["baseline"] == "300" and goal["target"] == "400" and goal["unit"] == "kg/da"
    assert card(indicator_gap())["status"] == STATUS_READY


def test_practice_gap_without_target_is_flagged_and_given_target_validated():
    c = card(strong_gap())
    assert c["status"] == STATUS_NEEDS_TARGET and c["pilot"]["success_target"] == NOT_SET and c["missing"]
    ready = card(strong_gap(), {"target": TARGET})
    assert ready["status"] == STATUS_READY and ready["pilot"]["success_target"]["target"] == "9"
    with pytest.raises(ValueError):
        card(strong_gap(), {"target": {**TARGET, "source": "elle"}})


def test_card_never_invents_numbers_without_assumptions():
    c = card(strong_gap())
    assert c["cost_range"] == NOT_SET and c["expected_benefit"] == NOT_SET and c["pilot"]["participants"] == NOT_SET
    assert c["publishable"] is False and c["requires_editor"]


# 6 — Varsayımlar komut satırından
def test_cli_loads_assumptions(tmp_path):
    gap = strong_gap()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [gap]}))
    path = tmp_path / "a.json"
    path.write_text(json.dumps({"assumptions": {gap["id"]: {"scenario": SCENARIO, "target": TARGET}}}))
    report = main([str(tmp_path), "--assumptions", str(path)])
    assert report["counts"] == {"ready": 1, "needs_target": 0, "weak": 0}
    assert report["cards"][0]["scenario_source"] == SCENARIO["source"]
    path.write_text(json.dumps({"wrong": {}}))
    with pytest.raises(ValueError):
        load_assumptions(path)


# 7 — Eksik girdi hata verir
def test_missing_or_malformed_input_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        run(tmp_path)
    (tmp_path / "gaps-report.json").write_text(json.dumps({"other": []}))
    with pytest.raises(ValueError):
        run(tmp_path)


def test_empty_gaps_list_is_valid(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": []}))
    assert run(tmp_path)["cards"] == []


def test_run_skips_closed(tmp_path):
    closed = strong_gap(status="closed")
    closed["id"] = "closed1"
    weak = record("practice_absent", "x", "t", ["https://a.example/9"], "düşük", ["wheat"], topic="policy")
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [strong_gap(), closed, weak]}))
    assert run(tmp_path)["counts"] == {"ready": 0, "needs_target": 1, "weak": 1}


def test_default_pilot_target_flagged_and_product_specific_target_used(tmp_path, monkeypatch):
    from app.comparison import recommend
    monkeypatch.setattr(recommend, "pilot_target_specs", lambda gap: [])
    g = indicator_gap()
    goal = recommend.target(g)
    assert goal["default"] and goal["target"] == "400" and "varsayılan" in goal["rule"]
    assert any("ürüne ve koşula özel pilot hedefi" in m for m in card(g)["missing"])
    spec = {"metric": "crop_yield", "subject": "wheat", "share": 0.1, "rationale": "Kuru tarım koşulunda gerçekçi kazanım payı",
                                                                     "source": "https://kaynak.example/hedef", "condition": "kuru tarım"}
    monkeypatch.setattr(recommend, "pilot_target_specs", lambda gap: [spec, dict(spec, share=0.5, condition="sulu tarım")])
    specific = recommend.target(g)
    assert not specific["default"] and specific["target"] == "340" and specific["condition"] == "kuru tarım"
    assert "%10" in specific["rule"]

    assert [c["target"] for c in specific["by_condition"]] == ["340", "500"]
    assert specific["review_status"] == "editör onayı bekliyor"


def test_configured_pilot_targets_are_sourced_and_per_condition():
    from app.comparison.recommend import pilot_target_specs
    for subject in ("wheat", "maize"):
        specs = pilot_target_specs({"metric": "crop_yield", "subjects": [subject]})
        assert len(specs) >= 2 and len({s["condition"] for s in specs}) == len(specs)
        assert all(s["source"].startswith("https://") and len(s["rationale"]) > 40 for s in specs)


def test_editor_history_attached_to_cards(tmp_path):
    pytest.importorskip("duckdb")
    import json as _json
    from app import knowledge
    from app.comparison import recommend as rc
    db = tmp_path / "research.duckdb"
    e = knowledge.entry("recommendation_outcome", "g-x", {"gap_id": "g-x", "status": "editör reddetti", "outcome": "öneri",
                                                         "reason": "kanıt zayıf", "issue": 70, "at": "2026-12-08"}, origin="editor")
    knowledge.store(db, [e], "2026-12-08")
    assert rc.editor_history(db)["g-x"]["reason"] == "kanıt zayıf"
    assert rc.editor_history(None) == {}
    _ = _json
