import json
import urllib.error

import pytest

from app import agtech_turkiye as t
from app.agtech_records import UNKNOWN, pilot_records


@pytest.fixture
def cfg():
    return t.config()


def fake_get(world=1000, tr=10, base_world=100_000, base_tr=2000):
    calls = []

    def get(url):
        calls.append(url)
        if "group_by=publication_year" in url:
            return {"meta": {"count": tr}, "group_by": [{"key": "2024", "count": tr}]}
        if "sort=publication_date" in url:
            return {"results": [{"doi": "https://doi.org/10.1/x", "title": "T", "publication_year": 2024}]}
        if "primary_topic.field.id" in url:
            return {"meta": {"count": base_world}, "group_by": [
                {"key": "https://openalex.org/countries/TR", "count": base_tr},
                {"key": "https://openalex.org/countries/ES", "count": base_tr}]}
        return {"meta": {"count": world}, "group_by": [
            {"key": "https://openalex.org/countries/TR", "count": tr},
            {"key": "https://openalex.org/countries/ES", "count": 2 * tr}]}
    get.calls = calls
    return get


def test_intensity_math():
    base = {"world": 100_000, "TR": 2000, "peers": {"ES": 1000}}
    topic = {"world": 1000, "TR": 10, "peers": {"ES": 20}}
    assert t.intensity(topic, base) == 0.5  # %1 / %2
    assert t.intensity(topic, base, "ES") == 2.0
    assert t.intensity(topic, None) is None
    assert t.intensity({"world": 0, "TR": 0, "peers": {}}, base) is None


def test_research_dimension_levels(cfg):
    base = {"world": 100_000, "TR": 2000, "peers": {}}
    mk = lambda tr: {"world": 1000, "TR": tr, "peers": {}}
    assert t.research_dimension(mk(0), base, cfg)["status"].startswith("eksik")
    assert t.research_dimension(mk(5), base, cfg)["status"].startswith("zayıf")
    assert t.research_dimension(mk(15), base, cfg)["status"] == "ortalamanın altında"
    assert t.research_dimension(mk(30), base, cfg)["status"].startswith("Türkiye ortalaması")
    assert t.research_dimension(None, base, cfg)["status"] == t.GAP


def test_topic_queries_are_broad_not_narrowed(cfg):
    from app.agtech_discovery import QUERIES
    assert [q for _, q in t.topic_queries(cfg)] == QUERIES
    assert set(cfg["focus_queries"]) <= {str(i) for i in range(1, len(QUERIES) + 1)}


def test_refresh_counts_broad_and_focus(cfg):
    get = fake_get()
    snap = t.refresh(cfg, get=get, robots=lambda u: b"User-agent: *\nAllow: /\n", pause=0, today="2026-12-10")
    assert snap["errors"] == [] and len(snap["topics"]) == 20
    assert snap["baseline"] == {"label": cfg["baseline_label"], "world": 100_000, "TR": 2000,
                                "peers": {p: (2000 if p == "ES" else 0) for p in cfg["peers"]}}
    first = snap["topics"][0]
    assert first["query"] == "irrigation scheduling" and first["focus"]["query"] == cfg["focus_queries"]["1"]
    assert first["tr_examples"] == [{"doi": "10.1/x", "title": "T", "year": 2024}]


def test_refresh_stops_on_quota(cfg):
    n = {"i": 0}

    def get(url):
        n["i"] += 1
        if n["i"] > 3:
            raise PermissionError("kota")
        return fake_get()(url)
    snap = t.refresh(cfg, get=get, robots=lambda u: b"User-agent: *\nAllow: /\n", pause=0)
    assert snap["errors"] == ["pilot 1: kota"] and snap["topics"] == []


def test_refresh_respects_robots(cfg):
    get = fake_get()
    snap = t.refresh(cfg, get=get, robots=lambda u: b"User-agent: *\nDisallow: /\n", pause=0)
    assert snap["errors"] == ["OpenAlex robots.txt izin vermiyor"] and get.calls == []


def test_openalex_get_retries_once_then_stops(monkeypatch):
    import app.comparison.science as s
    calls, waits = [], []

    def boom(url):
        calls.append(url)
        raise urllib.error.HTTPError(url, 429, "x", {"Retry-After": "300"}, None)
    monkeypatch.setattr(s, "get_json", boom)
    with pytest.raises(PermissionError):
        t._openalex_get("u", wait=waits.append)
    assert len(calls) == 2 and waits == [60]

    def forbidden(url):
        raise urllib.error.HTTPError(url, 403, "x", {}, None)
    monkeypatch.setattr(s, "get_json", forbidden)
    waits.clear()
    with pytest.raises(PermissionError):
        t._openalex_get("u", wait=waits.append)
    assert waits == []


def _rec(**kw):
    base = pilot_records()[0]
    return {**base, **kw}


def _measure(value, source, origin="bağımsız saha"):
    return {"value": value, "unit": "TL", "source": source, "origin": origin}


def test_foreign_cost_is_not_turkey_cost():
    d = t.record_dimensions(_rec(capex=_measure(100, "https://example.com/p"), opex=UNKNOWN))
    assert d["turkiye_maliyet"]["status"] == t.GAP and "Türkiye fiyatı doğrulanmadı" in d["turkiye_maliyet"]["detail"]
    d = t.record_dimensions(_rec(capex=_measure(100, "https://tarim.gov.tr/x"), opex=UNKNOWN))
    assert d["turkiye_maliyet"]["status"] == "Türkiye kaynaklı maliyet var"
    d = t.record_dimensions(_rec(capex=UNKNOWN, opex=UNKNOWN))
    assert d["turkiye_maliyet"]["status"] == t.GAP


def test_vendor_claim_is_not_economic_evidence():
    from app.agtech_records import MEASURES
    field = next(f for f in MEASURES if f not in ("capex", "opex", "payback"))
    clean = {f: UNKNOWN for f in MEASURES}
    d = t.record_dimensions(_rec(**{**clean, field: _measure(10, "https://vendor.com", "üretici beyanı")}))
    assert d["ekonomik_etki"]["status"] == t.GAP
    d = t.record_dimensions(_rec(**{**clean, field: _measure(10, "https://uni.edu", "bağımsız saha")}))
    assert d["ekonomik_etki"]["status"].startswith("bağımsız saha ölçüsü var") and "Türkiye dışı" in d["ekonomik_etki"]["status"]


def test_field_trial_always_gap_and_patent_note():
    for rec in pilot_records():
        d = t.record_dimensions(rec)
        assert d["turkiye_saha"]["status"] == t.GAP
        assert "serbestçe" in d["patent_lisans"]["note"]


def test_unknown_trl_stays_unknown():
    assert t.record_dimensions(_rec(trl=UNKNOWN))["trl"] == {"status": t.GAP}


def test_gaps_has_no_total_score(cfg):
    snap = t.refresh(cfg, get=fake_get(), robots=lambda u: b"", pause=0)
    rows = t.gaps(pilot_records(), snap, cfg)
    assert len(rows) == 20
    for r in rows:
        assert r["yatirim_tavsiyesi"] == "verilmez" and "kesin uygunluk" in r["uygunluk"]
        assert not {"score", "puan", "total"} & set(r)
        assert set(r["dimensions"]) == set(cfg["dimensions"])
        assert r["missing"] + r["known"] == len(cfg["dimensions"]) == 11
        assert len(r["needs"]) == r["missing"]
    assert rows[0]["dimensions"]["turkiye_arastirma"]["relative_intensity"] == 0.5


def test_write_outputs_offline(tmp_path, cfg):
    snap = json.loads(t.SNAPSHOT.read_text())
    rows = t.gaps(pilot_records(), snap, cfg)
    summ = t.summary(rows, snap)
    t.write(tmp_path, rows, summ, cfg)
    md = (tmp_path / "teknoloji-turkiye-eksikleri.md").read_text()
    assert "Tek toplam puan yoktur" in md and "Odak" in md
    data = json.loads((tmp_path / "teknoloji-turkiye-eksikleri.json").read_text())
    assert data["summary"]["publish_enabled"] is False
    lines = (tmp_path / "teknoloji-turkiye-eksikleri.csv").read_text().splitlines()
    assert len(lines) == 1 + 20 * 11


def test_snapshot_is_complete():
    snap = json.loads(t.SNAPSHOT.read_text())
    assert snap["errors"] == [] and len(snap["topics"]) == 20 and snap["metadata_license"] == "CC0"
    assert all("focus" in x for x in snap["topics"])


def test_knowledge_entries_use_existing_kind():
    from app import knowledge
    es = t.knowledge_entries()
    assert len(es) == 20 and {e["kind"] for e in es} == {"institutional_gap"}
    assert all(t.API in e["sources"] and e["payload"]["yatirim_tavsiyesi"] == "verilmez" for e in es)
    assert es == t.knowledge_entries()  # aynı girdi → aynı özet; yeni sürüm üretmez
    keys = {e["key"] for e in knowledge.from_agtech()}
    assert {f"tech-gap-{i:02}" for i in range(1, 21)} <= keys


def test_agtech_report_writes_gap_files(tmp_path):
    from app import agtech
    agtech.report(tmp_path, "2026-12-10")
    assert (tmp_path / "teknoloji-turkiye-eksikleri.md").exists()


def test_adaptability_conditions_separate_and_no_verdict(cfg):
    snap = json.loads(t.SNAPSHOT.read_text())
    rows = t.gaps(pilot_records(), snap, cfg)
    province = {1: {"iller": 81, "eslesen": 20, "veri_yetersiz": 61, "ornek": ["Adana"]}}
    findings = [{"key": "a", "title": "Irrigation scheduling of cotton with sensors", "doi": "10.1/a", "location": "Adana, Türkiye"},
                {"key": "b", "title": "Irrigation scheduling in Spain", "doi": "10.1/b", "location": "Spain"}]
    ad = {a["pilot_id"]: a for a in t.adaptability(rows, province, findings)}
    a1 = ad[1]
    assert set(a1["conditions"]) == {"il_on_eleme", "bilimsel_birikim", "incelenmis_kanit", "turkiye_maliyet", "turkiye_saha"}
    assert a1["conditions"]["incelenmis_kanit"]["papers"] == 2 and a1["conditions"]["incelenmis_kanit"]["turkey_papers"] == 1
    assert "il_on_eleme" in a1["met"] and "turkiye_saha" not in a1["met"]
    assert a1["sonraki_adim"] == t.NEXT_STEP["turkiye_maliyet"]
    for a in ad.values():
        assert a["sonuc"].startswith("ön değerlendirme") and a["uygunluk"] == "kesin uygunluk sonucu üretilmez"
        assert not {"score", "puan"} & set(a)
    assert ad[2]["conditions"]["il_on_eleme"]["status"] == t.GAP


def test_province_screen_counts():
    rows = [{"pilot": 1, "il": "Adana", "on_eleme": "ürün ve iklim kaydı eşleşti", "uygunluk": "ön eleme"},
            {"pilot": 1, "il": "Bayburt", "on_eleme": "yerel veri gerekli", "uygunluk": "veri yetersiz"}]
    assert t.province_screen(rows) == {1: {"iller": 2, "eslesen": 1, "veri_yetersiz": 1, "ornek": ["Adana"]}}


def test_evidence_requests_from_gaps_and_feasibility(cfg):
    snap = json.loads(t.SNAPSHOT.read_text())
    rows = t.gaps(pilot_records(), snap, cfg)
    ad = t.adaptability(rows, {}, [{"key": "a", "title": "Irrigation scheduling trial", "doi": "d", "location": ""}])
    feas = {"cases": [{"gap_id": "c1", "name": "Mısır damla", "without_evidence": ["yield_gain"],
                       "match": {"products": ["maize"], "intervention_terms": ["drip", "irrigat", "micro-irrigation"]}},
                      {"gap_id": "c2", "name": "tam", "without_evidence": [], "match": {"products": ["wheat"]}}]}
    r = t.evidence_requests(ad, feas)
    ids = [x["gap_id"] for x in r["requests"]]
    assert "tech-gap-01" not in ids and "tech-gap-02" in ids and "c1" in ids and "c2" not in ids
    c1 = next(x for x in r["requests"] if x["gap_id"] == "c1")
    assert c1["query"] == "(maize) AND (drip* OR irrigat* OR micro-irrigation)"
    assert all(x["subjects"] == ["teknoloji"] for x in r["requests"] if x["gap_id"].startswith("tech-gap"))


def test_economic_requests_turkey_affiliation():
    from app import agroengine_hesap as h
    e = t.economic_gaps(h.gap_report(h.load()))
    assert len(e) == 23 and "gübre" in e["wheat"]
    r = t.evidence_requests([], None, {"maize": ["gübre"], "wheat": []})
    assert [x["gap_id"] for x in r["requests"]] == ["maliyet-maize"]
    x = r["requests"][0]
    assert x["affiliation"] == ["Turkey", "Türkiye"] and "(maize OR corn) AND (" in x["query"] and x["subjects"] == ["maize"]
