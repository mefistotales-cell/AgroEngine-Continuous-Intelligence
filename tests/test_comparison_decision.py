import pytest

from app.comparison.decision import ANSWERED, NEEDS, QUESTIONS, payback
from app.comparison.gaps import record
from app.comparison.recommend import card, scenarios

SCENARIO = {"cost": 1000, "share": 40, "reduction": {"low": 5, "mid": 10, "high": 20},
            "currency": "TRY", "unit": "da", "period": "2026", "source": "https://kaynak.example/maliyet"}
TARGET = {"metric": "hasat kaybı", "baseline": 12, "target": 9, "unit": "%", "source": "https://kaynak.example/kayip"}
INVEST = {"capex": 200, "opex": 10, "currency": "TRY", "unit": "da", "period": "2026", "source": "https://kaynak.example/yatirim"}
WHY = {"text": "Robot hasat makinesi Türkiye'de satılmıyor ve servis ağı yok.", "source": "https://kaynak.example/engel"}
INDEP = {"confirmed": True, "note": "Kaynaklar ayrı kurumlar, aynı ajans haberi değil"}


def gap():
    return record("practice_absent", "technology|tomato", "Robot domates hasadı",
                  ["https://a.example/1", "https://b.example/2"], "orta", ["tomato"], topic="technology",
                  extra={"absence_signal_only": True})


def by_key(c):
    return {q["key"]: q for q in c["decision_support"]["questions"]}


def test_every_card_has_six_questions_in_order():
    c = card(gap())
    assert [q["question"] for q in c["decision_support"]["questions"]] == [q for _, q in QUESTIONS]
    assert c["decision_support"]["total"] == 6


def test_without_evidence_questions_say_what_is_needed():
    q = by_key(card(gap()))
    assert q["why_not"]["status"] == NEEDS and "yüksek ilk yatırım" in q["why_not"]["hypotheses_to_verify"]
    assert q["farmer_gain"]["status"] == NEEDS and "scenario" in q["farmer_gain"]["needed"]
    assert q["problem"]["status"] == NEEDS
    assert "economics" not in card(gap())["decision_support"]
    assert not any("maliyet" in r for r in q["failure"]["reasons"])  # maliyetin bilinmemesi risk sayılmaz
    assert q["cukurova_pilot"]["status"] == NEEDS and "sayısal hedef" in q["cukurova_pilot"]["needed"]
    assert q["failure"]["answer"] == "Belirsizlik düzeyi: yüksek"
    assert "Türkiye'de uygulama olmadığı yalnızca bulunamamaya dayanıyor" in q["failure"]["reasons"]
    assert "cevap: Türkiye'de neden uygulanmıyor?" in card(gap())["missing"]


def test_full_evidence_answers_all_with_payback():
    c = card(gap(), {"scenario": SCENARIO, "target": TARGET, "investment": INVEST, "why_not": WHY, "independence": INDEP,
                      "problem": {"text": "Hasatta işçi bulunamıyor, ürün tarlada kalıyor.", "source": "https://kaynak.example/sorun"}})
    q = by_key(c)
    assert all(item["status"] in (ANSWERED, "taslak (şablon)") for item in q.values())
    assert "40 TRY/da (2026)" in q["farmer_gain"]["answer"]
    assert c["decision_support"]["economics"]["payback"] == {"status": "hesaplandı", "years": "6.7", "basis": "orta senaryo, iskontosuz basit geri ödeme"}
    assert "Çukurova" in q["cukurova_pilot"]["answer"] and "12 → 9" in q["cukurova_pilot"]["answer"]
    assert q["failure"]["answer"] == "Belirsizlik düzeyi: orta"
    assert c["decision_support"]["unanswered"] == ["Hangi kurumlar sorumluluk almalı?"]


def test_payback_requires_same_currency_and_unit():
    sim = scenarios(SCENARIO)
    inv = {"capex": "200", "opex_per_year": "0", "currency": "USD", "unit": "da", "period": "2026", "source": "https://x.example/"}
    assert payback(inv, sim)["status"] == "hesaplanamadı"
    costly = {**inv, "currency": "TRY", "opex_per_year": "50"}
    assert payback(costly, sim)["status"] == "geri ödemez"


def test_inputs_need_valid_sources():
    with pytest.raises(ValueError):
        card(gap(), {"why_not": {"text": "Uzun bir açıklama metni", "source": "elle"}})
    with pytest.raises(ValueError):
        card(gap(), {"investment": {**INVEST, "currency": "TL"}})
    with pytest.raises(ValueError):
        card(gap(), {"investment": {**INVEST, "capex": -5}})


def test_failure_is_never_a_numeric_probability():
    q = by_key(card(gap(), {"failure_note": {"text": "İspanya'da iki pilot ölçek nedeniyle durdu", "source": "https://k.example/f"}}))
    assert "%" not in q["failure"]["answer"] and q["failure"]["editor_assessment"]["source"] == "https://k.example/f"


def test_economics_case_answers_investment_and_gain():
    from app.comparison.decision import answers
    src = "https://kaynak.example/rapor"
    pp = lambda v, lo=None, hi=None, kind="varsayım": {"value": v, "kind": kind, "source": src, **({"low": lo, "high": hi} if lo is not None else {})}
    CASE = {"name": "x", "currency": "TRY", "unit": "da", "params": {"capex": pp(1000, kind="ölçülmüş"), "years": pp(5),
            "discount_rate": pp(0.25), "yield_gain": pp(100, 50, 150), "price": pp(12, 10, 14, kind="ölçülmüş")}}
    g = gap()
    res = answers(g, {"economics": CASE}, None, None, ["TAGEM"], "Çukurova", False)
    q = {x["key"]: x for x in res["questions"]}
    e = res["economics"]
    assert e["status"] == "cevaplandı" and "NBD" in e["answer"] and "hesaplanan" in e["answer"]
    assert q["farmer_gain"]["status"] == "cevaplandı" and "ölçülmüş: capex, price" in q["farmer_gain"]["label"]
    assert e["economics"]["uncertainty"]["runs"] == 5000
