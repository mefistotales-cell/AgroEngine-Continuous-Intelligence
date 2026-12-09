import json

import pytest

from app import agtech
from app.agtech_catalog import shortlist
from app import knowledge


def test_real_provinces():
    rows = list(agtech.province_matrix())
    assert len({(r["plaka"], r["pilot"]) for r in rows}) == 1620
    citrus = next(r for r in rows if r["il"] == "Mersin" and r["pilot"] == 5)
    assert citrus["son_pozitif_uretim_yili"] and float(citrus["yagis_mm"]) >= 0
    assert all(r["son_pozitif_uretim_yili"] is None for r in rows if r["pilot"] == 14)


def test_knowledge_retry(tmp_path):
    entries = list(agtech.cards())
    db = tmp_path / "agtech.duckdb"
    assert knowledge.store(db, entries, "2026-12-09")["added_versions"] == 20
    assert knowledge.store(db, entries, "2026-12-09")["added_versions"] == 0


def test_incomplete_score():
    assert agtech.score({})["total"] is None
    with pytest.raises(ValueError):
        agtech.score({"ekonomi": {"points": 26, "source": "", "reason": "a"}})


def test_economic_case():
    src = "https://www.fao.org/"
    values = dict(
        capex=100,
        years=5,
        discount_rate=0,
        cost_saving=30,
        opex_change=5,
        loan_amount=50,
        loan_rate=0,
        loan_years=5,
        unit_contribution=5,
        annual_fixed_cost=10,
    )
    case = dict(
        scope_source=src,
        size=10,
        price_year=2026,
        currency="TRY",
        unit="da",
        params={
            k: dict(value=v, kind="varsayım", source=src) for k, v in values.items()
        },
    )
    result = agtech.scenario(case)
    assert (result["npv"], result["annual_roi"], result["payback_years"]) == (
        25,
        0.25,
        4,
    )
    assert result["total_interest"] == 0 and result["break_even_size"] == 6
    del case["params"]["opex_change"]
    with pytest.raises(ValueError):
        agtech.scenario(case)


def test_catalog_provenance():
    snapshot = json.loads((agtech.DATA / "openalex_snapshot.json").read_text())
    queue = list(shortlist(snapshot["records"], "2026-12-09"))
    assert len(queue) >= 500
    assert len({w["doi"] for w in queue}) == len(queue)
    assert all(w["status"] == "bibliyografik_aday" for w in queue)


def test_trl_and_patent_family():
    from app.agtech_evidence import evidence, group

    rec = dict(type="patent", source="https://patents.google.com/", patent_family="A")
    assert len(group([rec, rec])) == 1 and not evidence(rec)["independent_evidence"]
    with pytest.raises(ValueError):
        evidence({**rec, "trl": 9, "trl_basis": "patent numarası"})
