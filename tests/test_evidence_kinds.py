from app.comparison import evidence_kinds as ek
from app.comparison.decision import ANSWERED, NEEDS


def test_development_splits_event_and_science():
    gap = {"type": "practice_absent", "evidence": ["https://news.example/a", "https://doi.org/10.1/x"],
           "scientific_evidence": [{"url": "https://doi.org/10.1/x", "title": "t"}]}
    k = ek.classify(gap)
    assert k["olay"] == ["https://news.example/a"]
    assert k["bilimsel"] == ["https://doi.org/10.1/x"]
    assert k["ekonomik"] == [] and k["türkiye"] == []


def test_indicator_is_turkey_evidence_not_event():
    gap = {"type": "indicator_behind", "evidence": ["https://www.fao.org/faostat/"],
           "turkey_primary_sources": ["https://data.tuik.gov.tr/"]}
    k = ek.classify(gap)
    assert k["olay"] == []
    assert k["türkiye"] == ["https://www.fao.org/faostat/", "https://data.tuik.gov.tr/"]


def test_economic_and_why_not_only_when_answered():
    card = {"decision_support": {
        "investment": {"status": ANSWERED, "source": ["https://a.example/capex", "https://b.example/price"]},
        "farmer_gain": {"status": ANSWERED, "source": ["https://b.example/price"]},
        "why_not": {"status": NEEDS}}}
    k = ek.classify({"type": "practice_absent", "evidence": []}, card)
    assert k["ekonomik"] == ["https://a.example/capex", "https://b.example/price"]
    assert k["türkiye"] == []
    card["decision_support"]["why_not"] = {"status": ANSWERED, "source": "https://c.example/engel"}
    assert ek.classify({"type": "practice_absent", "evidence": []}, card)["türkiye"] == ["https://c.example/engel"]


def test_lines_mark_missing_categories():
    text = "\n".join(ek.lines({"olay": ["https://n.example"], "bilimsel": [], "ekonomik": [], "türkiye": []}))
    assert "https://n.example" in text
    assert text.count(ek.MISSING) == 3
    assert "olayı doğrulamaz" in text
