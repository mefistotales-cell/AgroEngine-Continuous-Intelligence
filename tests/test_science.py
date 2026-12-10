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
    "https://api.crossref.org/works/10.1/good": {"message": {"title": ["Unmanned aerial vehicle spraying reduces pesticide use in wheat fields"], "container-title": ["Crop Protection"],
                                                     "author": [{"family": "Yılmaz", "given": "Ayşe"}, {"name": "FAO"}, {"given": ""}]}},
    "https://api.crossref.org/works/10.1/retracted": {"message": {"title": ["Drone spraying pesticide wheat yield"]}},
}


def test_papers_verified_and_retracted_or_offtopic_excluded():
    papers = sc.papers_for(GAP, "drone spraying pesticide wheat", 2016, fetcher(PAGES))
    assert [p["doi"] for p in papers] == ["10.1/good"]
    assert papers[0]["crossref_verified"] and papers[0]["venue"] == "Crop Protection" and papers[0]["url"] == "https://doi.org/10.1/good"
    assert papers[0]["authors"] == ["Yılmaz, Ayşe", "FAO"]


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


def _science_inputs(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [dict(GAP)]}))
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": []}))


def test_queue_pending_on_outage_then_completed_and_reused(tmp_path):
    """Model kotası dolunca analiz bekler; sonra tamamlanır; sonraki çalışmalar saklanan sonucu kullanır."""
    from app.analysis_queue import Queue
    q = Queue()
    _science_inputs(tmp_path)

    def down(*a, **k):
        raise RuntimeError("Tüm sağlayıcılar başarısız — groq: HTTP 429")
    s = sc.run(tmp_path, router=down, fetcher=fetcher(PAGES), year_from=2016, queue=q)
    assert s["with_papers"] == 0 and q.pending_subjects("science") == {"g1"}
    assert "HTTP 429" in q.get("science", "g1")["last_error"]

    def router(payload, system=None, validate=None):
        return json.dumps({"queries": {"g1": "drone spraying pesticide wheat"}} if "queries" in system else {"relevant": ["r0"]})
    _science_inputs(tmp_path)
    s = sc.run(tmp_path, router=router, fetcher=fetcher(PAGES), year_from=2016, queue=q)
    assert s["with_papers"] == 1 and q.get("science", "g1")["status"] == "done"

    _science_inputs(tmp_path)
    nothing = lambda url: (_ for _ in ()).throw(AssertionError("ağ çağrılmamalı"))
    s = sc.run(tmp_path, router=down, fetcher=nothing, year_from=2016, queue=q)
    gap = json.loads((tmp_path / "gaps-report.json").read_text())["gaps"][0]
    assert (s["reused"], s["checked"], s["with_papers"]) == (1, 0, 1) and "https://doi.org/10.1/good" in gap["evidence"]


def test_queue_network_error_and_unconfigured_ai(tmp_path):
    from app.analysis_queue import Queue
    q = Queue()
    _science_inputs(tmp_path)
    unconfigured = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Model credentials or model ID not configured"))
    sc.run(tmp_path, router=unconfigured, fetcher=fetcher(PAGES), year_from=2016, queue=q)
    assert q.tasks == {}  # anahtarsız çalışma kesinti değildir
    _science_inputs(tmp_path)
    offline = lambda url: (_ for _ in ()).throw(OSError("bağlantı yok"))
    ok = lambda payload, system=None, validate=None: json.dumps({"queries": {"g1": "drone spraying pesticide wheat"}})
    sc.run(tmp_path, router=ok, fetcher=offline, year_from=2016, queue=q)
    assert q.get("science", "g1")["error_kind"] == "network" and q.pending_subjects("science") == {"g1"}


def test_queue_pending_gaps_selected_first_and_obsolete_when_closed(tmp_path):
    from app.analysis_queue import Queue
    q = Queue()
    gaps = [dict(GAP, id=f"g{i}", cukurova_priority=True) for i in range(sc.MAX_GAPS + 5)]
    last = gaps[-1]["id"]
    q.fail("science", last, sc.input_key(gaps[-1]), "HTTP 429")
    assert sc.select(gaps, hour="2026120712", queue=q)[0]["id"] == last
    gaps[-1]["status"] = "closed"
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": gaps}))
    (tmp_path / "source-intake.json").write_text(json.dumps({"candidates": []}))
    sc.run(tmp_path, router=lambda *a, **k: json.dumps({"queries": {}, "relevant": []}), fetcher=fetcher({}), year_from=2016, queue=q)
    assert q.get("science", last)["status"] == "obsolete"
