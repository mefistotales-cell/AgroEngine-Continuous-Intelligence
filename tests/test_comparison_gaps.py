import json

import pytest

from app.comparison.gaps import data_gaps, indicator_gaps, merge, practice_gaps, record, run

CATALOG = {
    "crop_yield": {"label": "Bitkisel verim", "direction": "higher", "unit": "kg/da",
                   "turkey_sources": [{"name": "TÜİK", "url": "https://data.tuik.gov.tr/"}]},
    "fertilizer_cost": {"label": "Gübre maliyeti", "direction": "lower", "unit": "TRY/kg", "turkey_sources": []},
    "producer_price": {"label": "Üretici fiyatı", "direction": "context", "unit": "TRY/kg", "turkey_sources": []},
}


def comparison(url, topic, products, matches=()):
    return {"world_url": url, "topic": topic, "products": products, "matches": list(matches)}


def candidate(url, title="Robotic tomato harvester trial"):
    return {"url": url, "title": title, "region": "Avrupa"}


def test_practice_gap_same_story_merged_unrelated_kept_apart():
    comps = [comparison("https://a.example/1", "technology", ["tomato"]),
             comparison("https://b.example/2", "technology", ["tomato"]),
             comparison("https://c.example/3", "technology", ["tomato"])]
    cands = [candidate("https://a.example/1", "Robotic tomato harvester trial in Spain"),
             candidate("https://b.example/2", "Robotic tomato harvester trial in Spain begins"),
             candidate("https://c.example/3", "Tomato prices fall after drought")]
    gaps = practice_gaps(comps, cands)
    assert len(gaps) == 2
    story = next(g for g in gaps if g["evidence_domains"] == 2)
    assert story["title"].startswith("Robotic tomato harvester trial in Spain") and story["development_url"] == "https://a.example/1"
    assert story["type"] == "practice_absent" and story["confidence"] == "orta" and story["absence_signal_only"]
    assert story["cukurova_priority"] and not story["weak_evidence"] and story["publishable"] is False
    single = next(g for g in gaps if g["evidence_domains"] == 1)
    assert single["confidence"] == "düşük" and single["weak_evidence"]


def test_legacy_aggregated_practice_gaps_are_superseded():
    from app.comparison.gaps import retire_legacy
    legacy = record("practice_absent", "crops|wheat", "Dünyada crops konusunda wheat gelişmesi", ["https://a.example/1"], "düşük", ["wheat"])
    new = practice_gaps([comparison("https://a.example/1", "technology", ["tomato"])], [candidate("https://a.example/1")])[0]
    out = {g["id"]: g for g in retire_legacy([legacy, new], "2026-12-07")}
    assert out[legacy["id"]]["status"] == "superseded" and out[new["id"]]["status"] == "open"


def test_practice_gap_skipped_when_turkey_match_or_market_topic():
    matched = comparison("https://a.example/1", "technology", ["tomato"], [{"url": "https://tr.example/x"}])
    market = comparison("https://a.example/2", "market", ["wheat"])
    no_product = comparison("https://a.example/3", "technology", [])
    cands = [candidate(c["world_url"]) for c in (matched, market, no_product)]
    assert practice_gaps([matched, market, no_product], cands) == []


def obs(region, value, metric="crop_yield", source="https://stats.example/t", subject="wheat", period="2025"):
    return {"metric": metric, "region": region, "value": str(value), "subject": subject, "period": period,
            "unit": CATALOG[metric]["unit"], "source": source}


def pair(world, turkey, pct):
    return {"status": "comparable_unverified", "world": world, "turkey": turkey, "percent_difference": pct}


def test_indicator_gap_direction_and_threshold():
    world = obs("Fransa", 700, source="https://ec.europa.eu/x")
    turkey = obs("Türkiye", 300, source="https://data.tuik.gov.tr/y")
    gaps = indicator_gaps([pair(world, turkey, "-57.14")], CATALOG)
    # Gösterge eksiğinde güven "orta"yı geçmez; Türkiye değeri ikinci kaynakla doğrulanmadıkça kanıt zayıftır.
    assert len(gaps) == 1 and gaps[0]["confidence"] == "orta" and gaps[0]["type"] == "indicator_behind"
    assert gaps[0]["turkey_value_check"] == "ikinci kaynak yok" and gaps[0]["weak_evidence"]
    assert gaps[0]["turkey_value"] == "300" and gaps[0]["world_value"] == "700" and gaps[0]["unit"] == "kg/da"
    # Küçük fark eksik sayılmaz.
    assert indicator_gaps([pair(world, turkey, "-5")], CATALOG) == []
    # Türkiye önde: eksik yok.
    assert indicator_gaps([pair(world, turkey, "20")], CATALOG) == []
    # Maliyet: yüksek olan geride.
    cw, ct = obs("Fransa", 10, "fertilizer_cost"), obs("Türkiye", 14, "fertilizer_cost", source="https://tr.example/z")
    assert len(indicator_gaps([pair(cw, ct, "40")], CATALOG)) == 1
    # Yönü "context" olan gösterge hüküm üretmez.
    pw, pt = obs("Fransa", 10, "producer_price"), obs("Türkiye", 5, "producer_price")
    assert indicator_gaps([pair(pw, pt, "-50")], CATALOG) == []


def test_incomparable_never_produces_gap():
    world, turkey = obs("Fransa", 700), obs("Türkiye", 300)
    assert indicator_gaps([{"status": "incomparable", "world": world, "turkey": turkey}], CATALOG) == []


def test_data_missing_only_without_turkey_observation():
    observations = [obs("Fransa", 700), obs("Fransa", 50, subject="maize"), obs("Türkiye", 300, subject="maize")]
    gaps = data_gaps(observations, CATALOG)
    assert [g["subjects"] for g in gaps] == [["wheat"]]
    assert gaps[0]["turkey_sources_to_check"] == ["https://data.tuik.gov.tr/"]


def test_record_requires_https_evidence():
    with pytest.raises(ValueError):
        record("practice_absent", "k", "t", ["http://insecure.example/"], "düşük")
    with pytest.raises(ValueError):
        record("unknown", "k", "t", ["https://a.example/"], "düşük")


def test_registry_merges_evidence_and_keeps_closed():
    first = record("practice_absent", "technology|tomato", "t", ["https://a.example/1"], "düşük", ["tomato"])
    again = record("practice_absent", "technology|tomato", "t", ["https://b.example/2"], "orta", ["tomato"])
    reg = merge([], [first], "2026-12-06")
    reg = merge(reg, [again], "2026-12-07")
    assert len(reg) == 1 and reg[0]["evidence_domains"] == 2 and reg[0]["confidence"] == "orta"
    assert reg[0]["first_seen"] == "2026-12-06" and reg[0]["last_seen"] == "2026-12-07"
    reg[0]["status"] = "closed"
    third = record("practice_absent", "technology|tomato", "t", ["https://c.example/3"], "orta", ["tomato"])
    reg = merge(reg, [third], "2026-12-08")
    assert reg[0]["status"] == "closed" and "https://c.example/3" not in reg[0]["evidence"]


def test_run_writes_report(tmp_path):
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": [candidate("https://a.example/1")]}))
    (tmp_path / "comparison-report.json").write_text(json.dumps({"matches": [comparison("https://a.example/1", "technology", ["tomato"])]}))
    report = run(tmp_path, day="2026-12-06")
    assert report["counts"]["practice_absent"] == 1 and report["publish_enabled"] is False
    assert json.loads((tmp_path / "gaps-report.json").read_text())["gaps"][0]["cukurova_priority"]


def test_run_with_real_indicator_comparison(tmp_path):
    pytest.importorskip("duckdb")
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": []}))
    (tmp_path / "comparison-report.json").write_text(json.dumps({"matches": []}))
    base = dict(metric="crop_yield", unit="kg/da", period="2025", method="harvested area",
                source_record="table 1", subject="wheat")
    observations = [dict(base, region="Fransa", value=700, source="https://ec.europa.eu/eurostat/x"),
                    dict(base, region="Türkiye", value=300, source="https://data.tuik.gov.tr/y")]
    report = run(tmp_path, observations=observations, day="2026-12-06")
    assert report["counts"]["indicator_behind"] == 1 and report["counts"]["data_missing"] == 0
    gap = next(g for g in report["gaps"] if g["type"] == "indicator_behind")
    assert gap["confidence"] == "orta" and gap["confidence_if_independence_confirmed"] == "orta" and gap["cukurova_priority"]


def test_run_requires_comparison_report(tmp_path):
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": []}))
    with pytest.raises(FileNotFoundError):
        run(tmp_path, day="2026-12-06")


def test_known_data_gap_from_config(tmp_path):
    from app.comparison.gaps import known_gaps
    gaps = known_gaps([{"metric": "milk_yield", "subject": "dairy", "region": "Türkiye",
                        "note": "Resmi sağılan inek sayısı yayımlanmıyor", "source": "https://kaynak.example/x"}],
                      {"milk_yield": {"label": "Süt verimi"}})
    assert gaps[0]["type"] == "data_missing" and gaps[0]["known_data_gap"] and gaps[0]["weak_evidence"]


def test_curated_observations_file_loads(tmp_path):
    pytest.importorskip("duckdb")
    from pathlib import Path
    from app.comparison.gaps import load_observations
    observations, known = load_observations([Path(__file__).resolve().parents[1] / "config/indicator_observations.json"])
    assert {o["region"] for o in observations} == {"AB-27", "Türkiye"} and known[0]["metric"] == "milk_yield"


def test_one_gap_per_crop_with_mediterranean_reference():
    from app.comparison.gaps import indicator_gaps
    catalog = {"crop_yield": {"label": "Bitkisel verim", "direction": "higher"}}

    def pair(region, period, world_value, turkey_value):
        base = dict(metric="crop_yield", subject="wheat", period=period, unit="kg/ha", method="FAOSTAT")
        w = dict(base, region=region, value=str(world_value), source=f"https://www.fao.org/{region}/{period}")
        tk = dict(base, region="Türkiye", value=str(turkey_value), source=f"https://www.fao.org/tr/{period}")
        pct = (turkey_value - world_value) / world_value * 100
        return {"status": "comparable_unverified", "world": w, "turkey": tk, "percent_difference": str(pct)}

    comps = [pair("Fransa", "2023", 7200, 3220), pair("İtalya", "2023", 3692, 3220), pair("Mısır", "2023", 6777, 3220),
             pair("Fransa", "2022", 7000, 2992), pair("İtalya", "2022", 3720, 2992)]
    gaps = indicator_gaps(comps, catalog)
    assert len(gaps) == 1
    g = gaps[0]
    # Referans: en güncel dönemde Akdeniz ülkesi ve en yakın olan → İtalya 2023
    assert g["comparison_world_region"] == "İtalya" and g["period"] == "2023" and g["world_value"] == "3692"
    assert "Fransa, Mısır ülkelerinin gerisinde" in g["title"]
    assert len(g["comparisons"]) == 5 and g["comparisons"][0]["period"] == "2023"


def test_gap_carries_agrovoc_ids_without_changing_id():
    from app.comparison.gaps import gap_id, record
    g = record("practice_absent", "technology|wheat", "Buğday gelişmesi", ["https://a.example/1"], "düşük", ["wheat", "tomato"])
    assert g["agrovoc"] == ["c_7805", "c_8373"] and g["id"] == gap_id("practice_absent", "technology|wheat")
