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


def test_complete_citations_versions_old_entries_without_losing_any(tmp_path):
    """Yazar alanı olmadan yazılmış künyeler Crossref'ten tamamlanır, yeni sürüm olur; eski sürüm kalır; geri çekilen ve
    erişilemeyen kayda dokunulmaz; ikinci çalışmada tamamlanmış kayıt yeniden sorulmaz."""
    pytest.importorskip("duckdb")
    from app import knowledge as kn
    from app.kayit import kunye_sayimi
    import duckdb
    db = tmp_path / "research.duckdb"
    base = {"subjects": ["wheat"], "finding": "künye", "location": "belirtilmedi", "design": "hakemli makale (Crossref doğrulandı)",
            "venue": "Crop Protection", "year": 2023, "gap_id": "g1", "agrovoc": [], "verification": "künye"}
    old = [kn.entry("research", f"doi:{d}|g1", {**base, "doi": d, "title": t}, [f"https://doi.org/{d}"], origin="science")
           for d, t in (("10.1/good", "Unmanned aerial vehicle spraying reduces pesticide use in wheat fields"),
                        ("10.1/retracted", "Drone spraying pesticide wheat yield"),
                        ("10.1/noauth", "Wheat zinc trial"), ("10.1/missing", "Lost paper"))]
    kn.store(db, old, "2026-12-07")
    pages = {**PAGES, "https://api.crossref.org/works/10.1/noauth": {"message": {"title": ["Wheat zinc trial"]}}}
    got = sc.complete_citations(db, fetcher(pages))
    assert (got["checked"], got["completed"], got["no_authors"]) == (4, 1, 1)
    assert got["failed"] == {"geri çekilmiş": 1, "Crossref'te bulunamadı": 1}
    by_key = {e["key"]: e["payload"]["authors"] for e in got["entries"]}
    assert by_key == {"doi:10.1/good|g1": ["Yılmaz, Ayşe", "FAO"], "doi:10.1/noauth|g1": []}
    kn.store(db, kn.from_citations(got), "2026-12-11")
    with duckdb.connect(str(db), read_only=True) as c:
        assert c.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0] == 6  # 4 eski sürüm kaldı + 2 yeni sürüm
        assert kunye_sayimi(c)["research"]["sayılan"] == 1
    again = sc.complete_citations(db, fetcher(pages))
    assert again["checked"] == 2 and not again["entries"]  # yalnız denetimden geçmeyenler yeniden denenir


def test_complete_citations_limit_and_missing_archive(tmp_path):
    assert sc.complete_citations(tmp_path / "yok.duckdb")["entries"] == []
    pytest.importorskip("duckdb")
    from app import knowledge as kn
    db = tmp_path / "research.duckdb"
    kn.store(db, [kn.entry("research", f"doi:10.1/n{i}|g", {"doi": f"10.1/n{i}", "title": "Wheat zinc trial", "subjects": ["wheat"], "finding": "künye",
                                                      "location": "belirtilmedi", "design": "hakemli makale"}, [f"https://doi.org/10.1/n{i}"], origin="science")
                  for i in range(3)], "2026-12-07")
    pages = {f"https://api.crossref.org/works/10.1/n{i}": {"message": {"title": ["Wheat zinc trial"], "author": [{"name": "X"}]}}
             for i in range(3)}
    got = sc.complete_citations(db, fetcher({**pages, "https://api.crossref.org/works?": {"message": {"items": []}}}), limit=2)
    assert got["completed"] == 2 and got["remaining"] == 1


def _yazarsiz_arsiv(tmp_path, dois):
    from app import knowledge as kn
    db = tmp_path / "research.duckdb"
    kn.store(db, [kn.entry("research", f"talimat:{d}|g", {"doi": d, "title": "Wheat zinc trial", "subjects": ["wheat"], "finding": "künye",
                                                        "location": "belirtilmedi", "design": "yayın özeti"}, [f"https://doi.org/{d}"], origin="science")
                  for d in dois], "2026-12-22")
    return db


def _toplu_crossref(istekler, bildirim=(), eksik=(), toplam=None):
    """Crossref'in toplu cevabını taklit eder; tek tek sorguyu da sayar."""
    from urllib.parse import parse_qs, urlsplit

    def f(url):
        istekler.append(url)
        u = urlsplit(url)
        if u.path != "/works":
            raise ValueError("404")
        deger = [x.split(":", 1) for x in parse_qs(u.query)["filter"][0].split(",")]
        if deger[0][0] == "updates":
            return {"message": {"items": list(bildirim), "total-results": len(bildirim) if toplam is None else toplam}}
        return {"message": {"items": [{"DOI": d.upper(), "title": ["Wheat zinc trial"], "author": [{"name": "X"}]} for _, d in deger if d not in eksik]}}
    return f


def test_toplu_kunye_az_istekle_tamamlar(tmp_path):
    """22 Aralık 2026: 6.655 yazarsız kayıtta DOI başına iki istek 7-8 dakika sürüyor, `intake` işini iptale götürüyordu."""
    pytest.importorskip("duckdb")
    db, istekler = _yazarsiz_arsiv(tmp_path, [f"10.1/n{i}" for i in range(90)]), []
    got = sc.complete_citations(db, _toplu_crossref(istekler, [{"DOI": "10.1/geri", "update-to": [{"DOI": "10.1/N7", "type": "retraction"}]}]))
    assert got["completed"] == 89 and got["failed"] == {"geri çekilmiş": 1} and got["remaining"] == 0
    assert len(istekler) == 10  # 5 öbek, öbek başına 2 istek
    assert "talimat:10.1/n7|g" not in {e["key"] for e in got["entries"]}


def test_toplu_kunyede_donmeyen_doi_tek_tek_sorulur(tmp_path):
    pytest.importorskip("duckdb")
    db, istekler = _yazarsiz_arsiv(tmp_path, ["10.1/a", "10.1/b", "10.1/c,d"]), []
    got = sc.complete_citations(db, _toplu_crossref(istekler, eksik=("10.1/b",)))
    assert got["completed"] == 1 and got["failed"] == {"Crossref'te bulunamadı": 2}
    assert not any("c%2Cd" in u and "/works?" in u for u in istekler)  # virgüllü DOI toplu süzgeci bozmaz


def test_toplu_kunye_bildirim_eksikse_temiz_saymaz(tmp_path):
    """Geri çekilme bildirimi eksik okunan öbek onaylanmaz; kayıtlar sonraki çalışmaya kalır."""
    pytest.importorskip("duckdb")
    got = sc.complete_citations(_yazarsiz_arsiv(tmp_path, ["10.1/a", "10.1/b"]), _toplu_crossref([], toplam=700))
    assert not got["entries"] and got["remaining"] == 2 and "eksik geldi" in got["error"]


@pytest.mark.parametrize("kod,kalan,istek", [(429, 90, 3), (400, 0, None)])
def test_toplu_kunye_hatasi(tmp_path, kod, kalan, istek):
    """Üç kez üst üste hız sınırı gelirse bırakılır; bozuk DOI'li öbek (400) tek tek sorulur."""
    pytest.importorskip("duckdb")
    from urllib.error import HTTPError
    db, istekler = _yazarsiz_arsiv(tmp_path, [f"10.1/n{i}" for i in range(90)]), []

    def f(url):
        istekler.append(url)
        if "/works?" in url and "doi%3A" in url:
            raise HTTPError(url, kod, "x", {}, None)
        return {"message": {"items": []}} if "/works?" in url else {"message": {"title": ["Wheat zinc trial"], "author": [{"name": "X"}]}}
    got = sc.complete_citations(db, f)
    assert got["remaining"] == kalan and got["completed"] == 90 - kalan
    assert istek is None or len(istekler) == istek


def test_gecici_hiz_siniri_calismayi_bosa_cikarmaz(tmp_path):
    """Her öbeğin ilk isteği 429 alsa da hepsi tamamlanır."""
    pytest.importorskip("duckdb")
    from urllib.error import HTTPError
    db, gorulen = _yazarsiz_arsiv(tmp_path, [f"10.1/n{i}" for i in range(50)]), set()
    asil = _toplu_crossref([])

    def f(url):
        if "doi%3A" in url and url not in gorulen:
            gorulen.add(url)
            raise HTTPError(url, 429, "x", {}, None)
        return asil(url)
    got = sc.complete_citations(db, f)
    assert got["completed"] == 50 and got["remaining"] == 0 and "error" not in got


def test_toplu_kunye_sure_sinirinda_durur(tmp_path):
    pytest.importorskip("duckdb")
    istekler = []
    got = sc.complete_citations(_yazarsiz_arsiv(tmp_path, ["10.1/a"]), _toplu_crossref(istekler), butce_s=0)
    assert not istekler and got["remaining"] == 1


def test_from_citations_skips_broken_entry():
    from app.knowledge import from_citations
    good = {"kind": "research", "key": "k", "sources": ["https://doi.org/10.1/x"], "payload": {
        "title": "t", "subjects": ["wheat"], "finding": "künye", "location": "belirtilmedi", "design": "hakemli makale", "authors": ["A"]}}
    assert [e["key"] for e in from_citations({"entries": [good, {"kind": "research", "key": "b", "payload": {}}, {}]})] == ["k"]
    assert from_citations(None) == []


def _ft_archive(tmp_path, dois):
    from app import knowledge as kn
    db = tmp_path / "research.duckdb"
    base = {"subjects": ["wheat"], "finding": "künye", "location": "belirtilmedi", "design": "hakemli makale (Crossref doğrulandı)",
            "venue": "Crop Protection", "year": 2023, "gap_id": "g1", "agrovoc": [], "verification": "künye", "authors": ["A"]}
    kn.store(db, [kn.entry("research", f"doi:{d}|g1", {**base, "doi": d, "title": f"Wheat trial {d}"}, [f"https://doi.org/{d}"],
                           origin="science") for d in dois], "2026-12-07")
    return db


FT_PAGE = {"https://api.openalex.org/works?": {"results": [
    {"doi": "https://doi.org/10.1/cc", "is_retracted": False, "language": "en",
     "open_access": {"is_oa": True, "oa_status": "gold"},
     "best_oa_location": {"license": "cc-by", "version": "publishedVersion", "pdf_url": "https://x.org/cc.pdf",
                          "landing_page_url": "https://doi.org/10.1/cc"}},
    {"doi": "https://doi.org/10.1/nd", "open_access": {"is_oa": True, "oa_status": "hybrid"},
     "best_oa_location": {"license": "cc-by-nc-nd"}},
    {"doi": "https://doi.org/10.1/bronze", "open_access": {"is_oa": True, "oa_status": "bronze"},
     "best_oa_location": {"license": None, "pdf_url": "https://x.org/b.pdf"}},
    {"doi": "https://doi.org/10.1/closed", "open_access": {"is_oa": False, "oa_status": "closed"}, "best_oa_location": None}]}}


def test_fulltext_access_license_classes_level_and_versioning(tmp_path):
    """Tam metin erişimi OpenAlex'ten tek toplu istekle; lisansa göre işlenebilirlik; düzey B1 (künye), tam metin B3 sayılmaz;
    bulunamayan DOI sürümlenmez; ikinci çalışmada denetlenen kayıt yeniden sorulmaz."""
    pytest.importorskip("duckdb")
    from app import knowledge as kn
    db = _ft_archive(tmp_path, ["10.1/cc", "10.1/nd", "10.1/bronze", "10.1/closed", "10.1/missing"])
    istek = []
    sayfa = fetcher(FT_PAGE)
    got = sc.fulltext_access(db, lambda u: (istek.append(u), sayfa(u))[1])
    assert len(istek) == 1 and "doi:10.1/bronze|10.1/cc|10.1/closed|10.1/missing|10.1/nd" in istek[0]
    assert (got["checked"], got["open"], got["closed"], got["processable"], got["not_found"]) == (5, 3, 1, 3, 1)
    ft = {e["payload"]["doi"]: e["payload"]["fulltext"] for e in got["entries"]}
    assert ft["10.1/cc"]["processable"] and ft["10.1/cc"]["pdf_url"] == "https://x.org/cc.pdf"
    assert ft["10.1/nd"]["reuse"].startswith("analiz edilebilir") and ft["10.1/nd"]["processable"]
    # Editör kararı (13 Ara 2026): lisansı belirtilmemiş açık erişim yalnız bilgi çıkarımı için işlenir, CC önce.
    assert ft["10.1/bronze"]["processable"] and ft["10.1/bronze"]["usage"] == "yalniz_bilgi"
    assert ft["10.1/bronze"]["reuse"] == "lisans: belirtilmemiş; kullanım: yalnız bilgi"
    assert ft["10.1/cc"]["usage"] == "cc"
    assert not ft["10.1/closed"]["processable"] and "kapalı" in ft["10.1/closed"]["reuse"]
    assert {e["payload"]["science_level"] for e in got["entries"]} == {"B1"}
    assert all(e["payload"]["authors"] == ["A"] for e in got["entries"])  # önceki alanlar korunur
    kn.store(db, kn.from_citations(got), "2026-12-11")
    again = sc.fulltext_access(db, fetcher(FT_PAGE))
    assert again["checked"] == 1 and not again["entries"]  # yalnız OpenAlex'te bulunamayan yeniden sorulur


def test_fulltext_access_error_limit_and_base(tmp_path):
    assert sc.fulltext_access(tmp_path / "yok.duckdb")["entries"] == []
    pytest.importorskip("duckdb")
    db = _ft_archive(tmp_path, ["10.1/cc", "10.1/nd", "10.1/closed"])
    def down(url):
        raise OSError("ağ")
    err = sc.fulltext_access(db, down)
    assert err["error"].startswith("OSError") and not err["entries"]
    lim = sc.fulltext_access(db, fetcher(FT_PAGE), limit=2)
    assert lim["checked"] == 2 and lim["remaining"] == 1
    base = {"doi:10.1/cc|g1": {"title": "Wheat trial 10.1/cc", "subjects": ["wheat"], "finding": "künye", "location": "belirtilmedi",
                               "design": "hakemli makale (Crossref doğrulandı)", "doi": "10.1/cc", "authors": ["Yeni, Yazar"]}}
    got = sc.fulltext_access(db, fetcher(FT_PAGE), base=base)
    cc = next(e for e in got["entries"] if e["key"] == "doi:10.1/cc|g1")
    assert cc["payload"]["authors"] == ["Yeni, Yazar"] and cc["payload"]["fulltext"]["license"] == "cc-by"


def test_only_allowed_hosts_for_fulltext():
    with pytest.raises(ValueError):
        sc.get_json("https://example.org/works?filter=doi:1")


def test_lisans_kurali_acik_erisimin_tumu_yalniz_bilgi_kapali_islenmez():
    pub = {"open_access": {"is_oa": True}, "best_oa_location": {"license": "publisher-specific-oa", "pdf_url": "https://x.org/p.pdf"}}
    ft = sc.fulltext_status(pub)
    assert ft["processable"] and ft["usage"] == "yalniz_bilgi" and ft["reuse"] == "lisans: publisher-specific-oa; kullanım: yalnız bilgi"
    assert not sc.fulltext_status(pub, kural={"diger_acik_erisim": "islenmez"})["processable"]
    assert not sc.fulltext_status({"open_access": {"is_oa": False}})["processable"]
    acik = {"open_access": {"is_oa": True}, "best_oa_location": {"license": None, "pdf_url": "https://x.org/b.pdf"}}
    assert sc.fulltext_status(acik)["processable"]  # config: yalniz_bilgi
    assert not sc.fulltext_status(acik, kural={"diger_acik_erisim": "islenmez"})["processable"]
    assert sc.lisans_kurali()["oncelik"] == "cc_once"


def test_ders_kaydi_D01_tip_yayini_kanit_olarak_eklenmez():
    oa = {"results": [{"id": "W9", "doi": "https://doi.org/10.1/hasta", "title": "Drone spraying pesticide exposure in wheat farmers: hospital patient study",
                       "publication_year": 2023, "is_retracted": False}]}
    pages = {**PAGES, "https://api.openalex.org/works?": oa,
             "https://api.crossref.org/works/10.1/hasta": {"message": {"title": ["Drone spraying pesticide exposure in wheat farmers: hospital patient study"]}}}
    assert sc.papers_for(GAP, "drone spraying pesticide wheat", 2016, fetcher(pages)) == []
