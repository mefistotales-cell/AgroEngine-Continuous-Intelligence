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
    assert citrus["uygunluk"] == "ön eleme"
    assert citrus["kucuk_uretici"] == "bilinmiyor"
    assert citrus["su_mevcudiyeti"] == "bilinmiyor"
    irrigation = next(r for r in rows if r["il"] == "Adana" and r["pilot"] == 1)
    assert float(irrigation["et0_mm"]) > 0
    herd = next(r for r in rows if r["il"] == "İzmir" and r["pilot"] == 14)
    assert herd["hayvan_varligi"] == "bilinmiyor"
    assert all(r["son_pozitif_uretim_yili"] is None for r in rows if r["pilot"] == 14)
    assert all(r["uygunluk"] != "uygun" for r in rows)


def test_knowledge_retry(tmp_path):
    entries = list(agtech.cards())
    db = tmp_path / "agtech.duckdb"
    assert knowledge.store(db, entries, "2026-12-09")["added_versions"] == 20
    assert knowledge.store(db, entries, "2026-12-09")["added_versions"] == 0


def test_incomplete_score():
    assert agtech.score({})["total"] is None
    with pytest.raises(ValueError):
        agtech.score({"ekonomi": {"points": 26, "source": "", "reason": "a"}})


def _case(**extra):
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
        claim_class="model varsayımı",
        params={
            k: dict(value=v, kind="varsayım", source=src) for k, v in values.items()
        },
    )
    case.update(extra)
    return case


def test_economic_case():
    case = _case()
    result = agtech.scenario(case)
    assert (result["npv"], result["annual_roi"], result["payback_years"]) == (
        25,
        0.25,
        4,
    )
    assert result["total_interest"] == 0 and result["break_even_size"] == 6
    assert result["irr"] is not None and result["yatirim_tavsiyesi"] == "verilmez"
    assert result["labor_saving"] == "bilinmiyor"
    saved = result["annual_benefit"]
    case["params"]["labor_saving"] = dict(
        value=7, kind="varsayım", source="https://www.fao.org/"
    )
    assert agtech.scenario(case)["annual_benefit"] == saved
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


SRC = "https://www.fao.org/"


def test_records_keep_unknowns():
    from app.agtech_records import (
        areas,
        investment_gate,
        olgunluk_from_trl,
        pilot_records,
        quoted_claims,
        technology_record,
    )

    names = [line.split(". ", 1)[1] for line in (agtech.ROOT / "docs/agtech/ALANLAR.md").read_text().splitlines() if line[:1].isdigit()]
    assert names == areas()
    records = pilot_records()
    assert len(records) == 20
    okunan = {row["pilot_id"] for row in records if row["source_check"] == "yeniden_okundu"}
    assert okunan == {13, 14, 15}
    assert all(row["trl"] == "bilinmiyor" for row in records if row["pilot_id"] not in okunan)
    assert all(row["trl"] == 9 for row in records if row["pilot_id"] in okunan)
    assert all(row["market_product"] is False for row in records)
    assert all(row["capex"] == "bilinmiyor" and row["yatirim_tavsiyesi"] == "verilmez" for row in records)
    sicak = next(row for row in records if row["pilot_id"] == 15)
    assert sicak["yield_gain"]["value"] == 5.0 and sicak["yield_gain"]["origin"] == "bağımsız saha"
    milking = next(row for row in records if row["pilot_id"] == 14)
    assert milking["area"] == "Robotik sağım" and "anlamlı fark" in milking["negative_results"]
    assert all(row["counts_as_measurement"] is False for row in quoted_claims())
    assert olgunluk_from_trl("bilinmiyor", SRC, "yok") is None
    assert olgunluk_from_trl(9, SRC, "işletme kaydı")["points"] == 10
    assert investment_gate(agtech.score({}), "bilinmiyor")["yatirim_tavsiyesi"] == "verilmez"
    with pytest.raises(ValueError):
        technology_record(
            {
                "name": "Erken prototip",
                "problem": "Henüz saha kanıtı yok.",
                "area_id": 1,
                "sources": [SRC],
                "trl": 4,
                "trl_basis": "laboratuvar düzeneği",
                "trl_source": SRC,
                "market_product": True,
                "study_type": "laboratuvar",
            }
        )


def test_v7_alanlar_ve_prototip_ayrimi():
    from app.agtech_records import AREA_COUNT, areas, technology_record

    assert AREA_COUNT == 39 and areas()[35:] == [
        "Hassas ekim", "Tarımsal dijital ikizler", "Gıda işleme otomasyonu", "Tarımsal karar destek yazılımları"]
    base = {"name": "Dijital ikiz denemesi", "problem": "Sulama zamanlaması", "area_id": 37, "sources": [SRC]}
    rec = technology_record(base)
    assert rec["area"] == "Tarımsal dijital ikizler"
    assert rec["prototype_status"] == rec["field_trial"] == rec["labour_saving"] == "bilinmiyor"
    rec = technology_record({**base, "prototype_status": "saha prototipi", "field_trial": "2 sezon, 3 parsel",
                             "labour_saving": {"value": 12, "unit": "saat/da", "source": SRC, "origin": "bağımsız saha"}})
    assert rec["labour_saving"]["value"] == 12 and rec["prototype_status"] == "saha prototipi"
    with pytest.raises(ValueError):
        technology_record({**base, "prototype_status": "hemen hemen ürün"})
    with pytest.raises(ValueError):  # patent ya da prototip ticari ürün olarak yazılamaz
        technology_record({**base, "prototype_status": "ticari ürün"})
    with pytest.raises(ValueError):
        technology_record({**base, "area_id": 40})


def test_v7_senaryolari():
    out = agtech.v7_scenarios({"teknoloji": _case(claim_class="bağımsız saha sonucu"), "kooperatif": _case()})
    assert [r["senaryo"] for r in out["rows"]] == ["mevcut", "teknoloji", "kooperatif"]
    assert out["kanitlanmis"] == ["teknoloji"] and out["varsayimsal"] == ["kooperatif"]
    assert out["eksik"] == ["dusuk_yatirim", "orta_yatirim", "olumsuz_piyasa"]
    assert out["rows"][1]["yillik_net_fark"] == 25 and out["rows"][1]["geri_odeme_yil"] == 4 and out["yatirim_tavsiyesi"] == "verilmez"
    with pytest.raises(ValueError):
        agtech.v7_scenarios({"mucize": _case()})


def test_matrix_and_claim_split():
    cases = []
    for scale in agtech.SCALES:
        for name in agtech.SCENARIOS:
            cases.append(_case(scale=scale, scenario=name, claim_class="model varsayımı"))
    table = agtech.matrix(cases)
    assert len(table["rows"]) == 9 and table["yatirim_tavsiyesi"] == "verilmez"
    assert table["karisik_talep"] is False
    vendor = agtech.scenario(_case(claim_class="üretici beyanı"))
    field = agtech.scenario(_case(claim_class="bağımsız saha sonucu"))
    with pytest.raises(ValueError):
        agtech.blend([vendor, field])
    assert agtech.blend([field, field])["yatirim_tavsiyesi"] == "verilmez"
    with pytest.raises(ValueError):
        agtech.matrix(cases[:8])


def test_dedup_and_failures():
    from app.agtech_ip import collapse, cost_change, failed_trials, search

    patent = dict(type="patent", source="https://patents.google.com/", patent_family="WO1")
    grouped = collapse([patent, {**patent, "doi": "https://doi.org/10.1000/patent"}])
    assert grouped["kept"] == 1 and grouped["removed"]["patent_ailesi"] == 1
    study = dict(type="laboratuvar", source=SRC, doi="https://doi.org/10.1000/a", title="ot robotu")
    other = dict(type="laboratuvar", source=SRC, doi="https://doi.org/10.1000/b", title="ot robotu")
    assert collapse([study, other])["kept"] == 2
    version = {**other, "version_of": "10.1000/a"}
    assert collapse([study, version])["kept"] == 1
    news = dict(type="haber", source=SRC, canonical_url="https://example.com/haber", title="duyuru")
    assert collapse([news, {**news, "title": "başka başlık"}])["removed"]["haber"] == 1
    assert cost_change(
        {"value": None, "unit": "TRY/da", "currency": "TRY", "source": SRC},
        {"value": 12, "unit": "TRY/da", "currency": "TRY", "source": SRC},
    )["durum"] == "bilinmiyor"
    trial = dict(type="saha denemesi", source=SRC, outcome="başarısız", doi="10.1000/fail")
    assert len(failed_trials([trial, {**trial, "outcome": "sürüyor"}])) == 1
    assert search("Espacenet", "sulama", fetch=lambda url: (_ for _ in ()).throw(AssertionError(url)))["ok"] is False


def test_public_search_respects_robots():
    from app import robots_gate
    from app.agtech_ip import crossref_search, doaj_search, github_search, search, semantic_scholar_search, zenodo_search

    robots_gate.clear()

    def blocked(url):
        if str(url).endswith("/robots.txt"):
            return b"User-agent: *\nDisallow: /\n"
        raise AssertionError(url)

    assert github_search("irrigation", blocked)["ok"] is False

    def allow(payload):
        def fetch(url):
            if str(url).endswith("/robots.txt"):
                return b"User-agent: *\nAllow: /\n"
            return json.dumps(payload).encode()

        return fetch

    robots_gate.clear()
    repo = github_search(
        "irrigation",
        allow({"items": [{"full_name": "ornek/sulama", "html_url": "https://github.com/ornek/sulama", "description": "", "license": None}]}),
    )["records"][0]
    assert repo["license"] == "bilinmiyor" and repo["hardware_cost"] == "bilinmiyor"
    robots_gate.clear()
    assert search(
        "GitHub",
        "irrigation",
        fetch=allow({"items": [{"full_name": "ornek/sulama", "html_url": "https://github.com/ornek/sulama", "license": {"spdx_id": "MIT"}}]}),
    )["records"][0]["license"] == "MIT"
    robots_gate.clear()
    zen = zenodo_search(
        "sensor",
        allow({"hits": {"hits": [{"metadata": {"title": "Nem", "doi": "10.5281/zenodo.1", "license": {"id": "cc-by-4.0"}}}]}}),
    )
    assert zen["records"][0]["license"] == "cc-by-4.0"
    robots_gate.clear()
    cross = crossref_search("sensor", allow({"message": {"items": [{"DOI": "10.1000/z", "title": ["Nem"], "URL": "https://doi.org/10.1000/z"}]}}))
    assert cross["records"][0]["status"] == "bibliyografik_aday"
    robots_gate.clear()
    doaj = doaj_search(
        "sensor",
        allow({"results": [{"bibjson": {"title": "Nem", "identifier": [{"type": "doi", "id": "10.1000/d"}]}}]}),
    )
    assert doaj["records"][0]["url"].startswith("https://doi.org/")
    robots_gate.clear()
    scholar = semantic_scholar_search(
        "sensor",
        allow({"data": [{"title": "Nem", "url": "https://www.semanticscholar.org/paper/nem", "externalIds": {}}]}),
    )
    assert scholar["records"][0]["doi"] == "bilinmiyor"


def test_watch_and_discovery(tmp_path):
    from app import robots_gate
    from app.agtech_catalog import build
    from app.agtech_discovery import discover
    from app.agtech_records import decision_sheet, turkey_tracks
    from app.agtech_watch import period_report
    import json as js

    report = period_report("2026-12-03", "2026-12-09", "haftalik", [], [], [], [], {})
    assert report["diller"] == ["tr", "en", "de", "fr", "es", "pt", "zh", "ja", "ko"]
    assert report["yeni_patent"]["durum"] == "otomatik patent kaydı yok"
    assert all(call["eligibility"] == "bilinmiyor" for call in report["finansman_cagrisi"]["kayit"])
    assert report["publish_enabled"] is False
    projects = js.loads((agtech.DATA / "projects.json").read_text())
    sheet = decision_sheet(projects[0])
    assert "investment" not in {item["key"] for item in sheet["questions"]}  # maliyet zorunlu soru değildir
    sorun = next(item for item in sheet["questions"] if item["key"] == "problem")
    assert sorun["status"] == "kanıt gerekli"
    from app.agtech_ip import cost_change
    from app.agtech_records import institution_channels

    changed = cost_change(
        {"value": 10, "unit": "TRY/da", "currency": "TRY", "source": SRC},
        {"value": 12, "unit": "TRY/da", "currency": "TRY", "source": SRC},
    )
    assert changed["fark"] == 2
    discovery = js.loads((agtech.DATA / "source_discovery.json").read_text())
    assert set(institution_channels(discovery[0])["bolumler"].values()) == {"bilinmiyor"}
    readings = js.loads((agtech.DATA / "turkiye_okumalari.json").read_text())
    tracks = turkey_tracks(readings)
    assert tracks["universite_prototipi"] == [] and tracks["patent"] == []
    assert tracks["ticarilesmemis_arastirma"]
    assert all(row["ticari_durum"] == "bilinmiyor" for row in tracks["ticarilesmemis_arastirma"])
    robots_gate.clear()

    def fetch(url):
        if str(url).endswith("/robots.txt"):
            return b"User-agent: *\nAllow: /\n"
        return js.dumps(
            {
                "results": [
                    {
                        "id": "https://openalex.org/W1",
                        "doi": "https://doi.org/10.1000/abc",
                        "title": "Sulama denemesi",
                        "publication_date": "2026-12-01",
                        "is_retracted": False,
                        "type": "article",
                        "primary_location": {"source": {"display_name": "X", "id": "https://openalex.org/S1"}},
                        "authorships": [],
                    }
                ]
            }
        ).encode()

    assert discover(tmp_path / "kesif.json", limit=1, terms=["tarımsal sulama"], pause=0, fetch=fetch) == []
    saved = js.loads((tmp_path / "kesif.json").read_text())
    assert saved["records"][0]["title"] == "Sulama denemesi"
    out = tmp_path / "rapor"
    assert build(agtech.DATA / "openalex_snapshot.json", out, "2026-12-09") >= 500
    weekly = js.loads((out / "haftalik.json").read_text())
    assert len(weekly["izleme"]["diller"]) == 9


def test_gap_doc_matches_counts():
    from app.agtech_records import counts

    text = (agtech.ROOT / "docs/agtech/BRIEF_KARSILASTIRMA.md").read_text()
    start = text.index("```json\n") + len("```json\n")
    block = text[start : text.index("```", start)]
    assert json.loads(block) == counts()
    assert "—" not in text


def test_kaynak_dogrulama_kurallari(tmp_path, monkeypatch):
    import app.agtech_records as ar

    rows = json.loads((ar.DATA / "kaynak_dogrulama.json").read_text(encoding="utf-8"))
    pilots = {p["id"]: p["source"] for p in json.loads((ar.DATA / "pilots.json").read_text())}
    for row in rows["pilotlar"]:
        assert row["kaynak"] == pilots[row["pilot_id"]]
        assert row["dogrulanmadi"], "doğrulanamayan ayrıntı listesi boş bırakılmaz"
    bozuk = dict(rows)
    bozuk["pilotlar"] = [dict(rows["pilotlar"][0], olculer={"input_saving": {"value": 1, "unit": "x", "source": "https://ornek.org/a", "origin": "tahmin"}})]
    monkeypatch.setattr(ar, "DATA", tmp_path)
    (tmp_path / "pilots.json").write_text((agtech.ROOT / "datasets/agtech/pilots.json").read_text())
    (tmp_path / "kaynak_dogrulama.json").write_text(json.dumps(bozuk, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(ValueError):
        ar.pilot_records()
