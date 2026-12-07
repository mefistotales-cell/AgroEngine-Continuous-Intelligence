import json

import pytest

from app.comparison import science as sc

GAP = {"id": "g1", "type": "practice_absent", "status": "open", "development_url": "https://news.example/1",
       "development_title": "Drone spraying cuts pesticide use in wheat", "title": "Drone spraying cuts pesticide use in wheat — x",
       "evidence": ["https://news.example/1"], "evidence_publishers": ["news.example"], "evidence_domains": 1,
       "confidence": "düşük", "cukurova_priority": True}


def fetcher(pages):
    def f(url):
        for key, value in pages.items():
            if url.startswith(key):
                return value
        raise ValueError("404")
    return f


OA = {"results": [
    {"id": "W1", "doi": "https://doi.org/10.1/good", "title": "Unmanned aerial vehicle spraying reduces pesticide use in wheat fields",
     "publication_year": 2023, "cited_by_count": 12, "is_retracted": False},
    {"id": "W2", "doi": "https://doi.org/10.1/retracted", "title": "Drone spraying pesticide wheat yield", "publication_year": 2022, "is_retracted": False},
    {"id": "W3", "doi": "https://doi.org/10.1/offtopic", "title": "Coffee roasting chemistry", "publication_year": 2022, "is_retracted": False},
    {"id": "W4", "doi": None, "title": "Drone spraying wheat pesticide", "publication_year": 2021}]}
PAGES = {
    "https://api.openalex.org/works?": OA,
    "https://api.crossref.org/works?filter=updates%3A10.1%2Fretracted": {"message": {"items": [{"update-to": [{"type": "retraction"}]}]}},
    "https://api.crossref.org/works?": {"message": {"items": []}},
    "https://api.crossref.org/works/10.1/good": {"message": {"title": ["Unmanned aerial vehicle spraying reduces pesticide use in wheat fields"], "container-title": ["Crop Protection"]}},
    "https://api.crossref.org/works/10.1/retracted": {"message": {"title": ["Drone spraying pesticide wheat yield"]}},
}


def test_papers_verified_and_retracted_or_offtopic_excluded():
    papers = sc.papers_for(GAP, "drone spraying pesticide wheat", 2016, fetcher(PAGES))
    assert [p["doi"] for p in papers] == ["10.1/good"]
    assert papers[0]["crossref_verified"] and papers[0]["venue"] == "Crop Protection" and papers[0]["url"] == "https://doi.org/10.1/good"


def test_attach_adds_independent_scientific_source_capped_confidence():
    g = sc.attach(dict(GAP), [{"url": "https://doi.org/10.1/good", "title": "t"}])
    assert g["evidence_domains"] == 2 and not g["weak_evidence"] and g["confidence"] == "orta" and "doğrulamaz" in g["scientific_note"]


def test_only_allowed_hosts():
    with pytest.raises(ValueError):
        sc.get_json("https://evil.example/x")
    with pytest.raises(ValueError):
        sc.get_json("http://api.openalex.org/works")


def test_queries_fall_back_to_title_when_model_fails():
    def broken(*a, **k):
        raise RuntimeError("Tüm sağlayıcılar başarısız")
    qs, method = sc.queries([GAP], broken)
    assert qs["g1"] == GAP["development_title"] and "alınamadı" in method
    ok = lambda payload, system=None, validate=None: json.dumps({"queries": {"g1": "UAV pesticide spraying wheat"}})
    assert sc.queries([GAP], ok)[0]["g1"] == "UAV pesticide spraying wheat"


def test_run_updates_gaps_and_prints_evidence(tmp_path, capsys):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [dict(GAP)]}))
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": [{"url": "https://news.example/1", "title": "Drone spraying cuts pesticide use in wheat", "summary": "Farmers..."}]}))
    def router(payload, system=None, validate=None):
        return json.dumps({"queries": {"g1": "drone spraying pesticide wheat"}} if "queries" in system else {"relevant": ["r0"]})
    s = sc.run(tmp_path, router=router, fetcher=fetcher(PAGES), year_from=2016)
    gap = json.loads((tmp_path / "gaps-report.json").read_text())["gaps"][0]
    assert s["with_papers"] == 1 and gap["evidence_domains"] == 2 and "https://doi.org/10.1/good" in gap["evidence"]
    out = capsys.readouterr().out
    assert "EVIDENCE " in out and "SCIENCE " in out


def test_irrelevant_or_unjudged_papers_not_attached():
    items = [(GAP, {"title": "Tomato biostimulants"}), (GAP, {"title": "UAV spraying in wheat"})]
    assert sc.judge_relevance(items, lambda p, system=None, validate=None: json.dumps({"relevant": ["r1"]}))[0] == {1}
    def broken(*a, **k):
        raise RuntimeError("yok")
    assert sc.judge_relevance(items, broken)[0] == set()
