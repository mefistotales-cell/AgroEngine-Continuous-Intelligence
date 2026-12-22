"""Grup kanıtı: alıntı zorunlu, açıklandı yalnız G3/G4 ya da nedeni yazan resmî belge, ağ yok."""
import copy
import json
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")
from app import cause_evidence as ce

ROOT = Path(__file__).resolve().parents[1]


def test_batch_is_sourced_and_explained_only_by_official_documents():
    data = ce.load()
    schema = json.loads((ROOT / "config/schemas/cause_evidence.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)
    assert ce.problems(data) == []
    done = ce.evaluate(data)
    by_key = {g["group_key"]: g for g in done["groups"]}
    assert len(by_key) == 21
    acik = [g for g in done["groups"] if g["durum"] == "açıklandı"]
    assert len(acik) == 15 and {g["dayanak"] for g in acik} == {"resmî kaynak"}
    # Resmî belge güveni yükseltmez; cümle bağımsız ölçüm iddia etmez, alıntıyı ve yerini taşır.
    assert all(g["confidence"] == "G1" and "ölçülmedi" in g["sentence"] and "«" in g["sentence"] and g["kaynaklar"] for g in acik)
    kiraz = by_key["yaygin:2025:01_24_24_00_01:crop_production:Ton:düşüş"]
    assert "Ek-2, sıra 10: «Kiraz»" in kiraz["sentence"] and "Vişne" not in kiraz["sentence"] and len(kiraz["kaynaklar"]) == 2
    kayisi = by_key["yaygin:2025:01_24_23_00_01:crop_production:Ton:düşüş"]
    assert kayisi["durum"] == "açıklandı" and not any("mgm.gov.tr" in u for u in kayisi["kaynaklar"])  # bağlam alıntısı kaynak sayılmaz
    assert all(g["etiket"] == "" for g in by_key.values())
    mercimek = by_key["yaygin:2025:lentil:crop_production:Ton:düşüş"]
    assert mercimek["durum"] == "aday" and "kanıt yetersiz" in mercimek["sentence"] and "Aday neden" not in mercimek["sentence"]
    assert all(g["g3"] == "kanıt yetersiz" for g in done["groups"])  # katı G3: hiçbir grupta iki bağımsız K1 yok
    arpa = by_key["yaygin:2025:barley:crop_yield:Kg_Dekar:düşüş"]
    # Katı kural: yıl, ürün ve ölçü aynı alıntıda olmalı; eskiden aynı adresteki alıntılar birleşip G2 veriyordu.
    # Neden ABD ve FAO belgelerinden gelir; TMO öngörüsü cümleye girmez.
    assert arpa["confidence"] == "G1" and arpa["durum"] == "açıklandı" and "öngörülüyor" not in arpa["sentence"]
    assert by_key["yaygin:2025:lentil:crop_production:Ton:düşüş"]["confidence"] == "G1"
    for key in (
        "yaygin:2022:barley:crop_yield:Kg_Dekar:artış",
        "yaygin:2020:01_19_10_31_00:harvested_area:Dekar:artış",
        "yaygin:2022:sunflower:crop_production:Ton:artış",
    ):
        assert by_key[key]["durum"] == "neden bilinmiyor" and by_key[key]["confidence"] == "G0"
    yonca = next(h for h in done["hypotheses"] if h["id"] == "h-yonca-veri")
    assert yonca["confidence"] == "G1" and yonca["category"] == "veri_tanim"
    assert all(h["category"] != "veri_tanim" or h["status"] == "aday" for h in done["hypotheses"])


def test_reverify_marks_unreachable_without_failing_and_rejects_a_changed_quote():
    data = ce.load()

    def fetch(url):
        if "Afet" in url:
            raise TimeoutError("slow")
        return "\n".join(ev["quote"] for ev in data["evidence"] if ev["source_url"] == url)

    rows = {r["id"]: r for r in ce.reverify(data, fetch)}
    assert rows["e-mgm-afet-don"]["verification"] == "erişilemedi"
    assert rows["e-mgm-don"]["verification"] == "doğrulandı"
    assert rows["e-tmo-verim"]["verification"] == "doğrulandı"
    bad = ce.reverify(data, lambda url: "alıntı yok")
    assert {r["verification"] for r in bad} == {"reddedildi"}


def test_write_stays_out_of_the_research_archive(tmp_path):
    with pytest.raises(ValueError):
        ce.write_evidence(tmp_path / "research.duckdb", ce.load())
    out = tmp_path / "cause.duckdb"
    ce.write_evidence(out, ce.load())
    assert out.stat().st_size < ce.MAX_BYTES
    import duckdb
    with duckdb.connect(str(out), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM cause_hypotheses").fetchone()[0] >= 10
        sample = db.execute("SELECT quote, verification FROM cause_evidence WHERE evidence_id = 'e-mgm-don'").fetchone()
    assert "İlkbaharın geç donu" in sample[0] and sample[1] == "kaynakta doğrulandı"


def test_evidence_is_not_a_server_sync_step():
    text = (ROOT / ".github/workflows/server-sync.yml").read_text(encoding="utf-8")
    assert "cause_evidence" not in text


GROUP = {"group_key": "t", "year": "2025", "tokens": ["kiraz"], "metric_tokens": ["üretim"]}
NUMERIC = "2025 yılında kiraz üretimi yüzde 30 azaldı."


def _ev(eid, origin, cls, quote=NUMERIC, url=None, stance="destekler", **kw):
    return {"id": eid, "origin_id": origin, "kanit_sinifi": cls, "nedensellik": kw.pop("nedensellik", False),
            "quote": quote, "source_url": url or f"https://{origin}.example/{eid}", "stance": stance,
            "primary": kw.pop("primary", True), "news": kw.pop("news", False), **kw}


def test_g3_needs_two_independent_numeric_sources():
    got = ce.assess([_ev("a", "mgm", "K1"), _ev("b", "tzob", "K1")], GROUP)
    assert got["level"] == "G3" and got["k1"] == ["mgm", "tzob"]


def test_k2_only_is_never_verified():
    rows = [_ev("a", "mgm", "K2", nedensellik=True), _ev("b", "afad", "K2")]
    got = ce.assess(rows, GROUP)
    assert got["level"] == "G1" and got["g3"] == "kanıt yetersiz" and got["k2"] == ["a", "b"]


def test_republisher_adds_no_independence():
    got = ce.assess([_ev("a", "mgm", "K1"), _ev("b", "dergi", "K3")], GROUP)
    assert got["level"] == "G2" and got["k1"] == ["mgm"]
    same = ce.assess([_ev("a", "mgm", "K1"), _ev("b", "mgm", "K1")], GROUP)
    assert same["level"] == "G2"  # aynı köken iki kez sayılmaz
    own = ce.assess([_ev("a", "mgm", "K1"), _ev("b", ce.DATASET_ORIGIN, "K1")], GROUP)
    assert own["level"] == "G2"  # verinin kendi kökeni bağımsız teyit değil


def test_forecast_and_news_do_not_count_as_independent():
    rows = [_ev("a", "mgm", "K1"), _ev("b", "tmo", "K1", ongoru=True), _ev("c", "aa", "K1", news=True)]
    assert ce.assess(rows, GROUP)["level"] == "G2"


def test_sources_are_not_combined_across_quotes():
    url = "https://mgm.example/rapor"
    rows = [_ev("a", "mgm", "K1", quote="2025 yılında üretim azaldı.", url=url),
            _ev("b", "mgm", "K1", quote="Kiraz bahçeleri etkilendi.", url=url)]
    assert ce.assess(rows, GROUP)["level"] == "G1"


def test_no_cause_sentence_without_causality_evidence():
    data = ce.load()
    group = data["batch"][0]  # kiraz 2025
    data["evidence"] = [e for e in data["evidence"] if e["id"] not in ("e-karar-10396", "e-usda-kiraz")]
    for row in data["links"]:
        row["evidence_ids"] = [i for i in row["evidence_ids"] if i in {e["id"] for e in data["evidence"]}]
    data["evidence"] += [
        _ev("e-test-a", "mgm", "K1", quote="2025 yılında kiraz üretimi yüzde 30 azaldı.", retrieved_at="2026-12-09",
            source_id="x", publisher="Test A", locator="s. 1", doc_date="2025"),
        _ev("e-test-b", "tzob", "K1", quote="Kiraz üretimi 2025 yılında yüzde 28 düştü.", retrieved_at="2026-12-09",
            source_id="y", publisher="Test B", locator="s. 2", doc_date="2025")]
    link = next(row for row in data["links"] if row["group_key"] == group["group_key"])
    link["evidence_ids"] = link["evidence_ids"] + ["e-test-a", "e-test-b"]
    _no_catalog = ce.problems
    ce.problems = lambda d: []
    try:
        done = {g["group_key"]: g for g in ce.evaluate(data)["groups"]}[group["group_key"]]
        assert done["confidence"] == "G3" and done["durum"] != "açıklandı"
        assert done["sentence"].startswith("Değişim kaynakta var.") and "kanıt yetersiz" in done["sentence"]
        data["evidence"][-1]["nedensellik"] = True
        data["evidence"][-1]["quote"] = "Kiraz üretimi 2025 yılında don nedeniyle yüzde 28 düştü."
        done = {g["group_key"]: g for g in ce.evaluate(data)["groups"]}[group["group_key"]]
        assert done["durum"] == "açıklandı" and done["sentence"].startswith("Aday neden kaynaktan.")
    finally:
        ce.problems = _no_catalog


DON = {"group_key": "yaygin:2025:x:crop_production:Ton:düşüş", "year": "2025", "tokens": ["armut", "pear"], "metric_tokens": ["üretim", "production"]}


def _resmi(quote, ekler=None, group=DON, yayimci="resmi-gazete", **kw):
    row = {**_ev("r", "resmi-gazete", "K2", quote=quote, nedensellik=True, source_id="s"), **kw, **({"ekler": ekler} if ekler else {})}
    return bool(ce.resmi_neden([row], group, {"s": yayimci}))


def test_official_document_explains_only_when_it_states_product_year_cause_and_effect():
    tam = "2025 yılında zirai don nedeniyle armut ürünleri hasar gördü."
    assert _resmi(tam)
    assert _resmi("2025 yılında zirai don nedeniyle EK-2 ürünlerinde hasar tespit edildi.", [{"locator": "Ek-2", "quote": "Armut"}])
    for eksik in ("2025 yılında zirai don nedeniyle ayva ürünleri hasar gördü.", "Zirai don nedeniyle armut ürünleri hasar gördü.",
                  "2025 yılında armut ürünleri hasar gördü.", "2025 yılında armut bahçelerinde zirai don görüldü.",
                  "2025 yılında uygun yağış nedeniyle armut üretimi arttı."):
        assert not _resmi(eksik), eksik


def test_official_path_refuses_news_forecast_context_and_unofficial_publishers():
    tam = "2025 yılında zirai don nedeniyle armut ürünleri hasar gördü."
    assert not _resmi(tam, yayimci="turk-tarim-orman-dergisi")
    for alan in ({"news": True}, {"ongoru": True}, {"stance": "bağlam"}, {"stance": "çürütür"}, {"nedensellik": False}, {"primary": False}):
        assert not _resmi(tam, **alan), alan


def test_relative_year_needs_the_heading_of_the_same_document():
    alinti = "Turkey production is projected to rise as it recovers from last year’s frost damage."
    assert _resmi(alinti, [{"locator": "başlık", "quote": "2026/27 Fresh Pear Highlights"}], yayimci="usda-fas")
    assert not _resmi(alinti, [{"locator": "başlık", "quote": "2025/26 Fresh Pear Highlights"}], yayimci="usda-fas")
    assert not _resmi(alinti, yayimci="usda-fas")
    # "pear" sözcük başında aranır: "appear" ürün adı sayılmaz.
    assert not _resmi("In 2025 frost damage did not appear to reduce production.", yayimci="usda-fas")


def test_crop_damage_does_not_explain_sown_area():
    alan = {**DON, "group_key": "yaygin:2025:x:harvested_area:Dekar:düşüş", "metric_tokens": ["alan"]}
    assert not _resmi("2025 yılında zirai don nedeniyle armut ürünleri hasar gördü.", group=alan)


def test_extra_quote_is_bounded_and_reverified():
    data = copy.deepcopy(ce.load())
    ev = next(e for e in data["evidence"] if e["id"] == "e-usda-armut")
    metin = ev["quote"] + " " + ev["ekler"][0]["quote"]
    tek = {**data, "evidence": [ev]}
    assert ce.reverify(tek, lambda u: metin)[0]["verification"] == "doğrulandı"
    assert ce.reverify(tek, lambda u: ev["quote"])[0]["verification"] == "reddedildi"
    ev["ekler"][0]["quote"] = "x" * 201
    assert any("ek alıntı" in p for p in ce.problems(data))


def test_class_belongs_to_the_document_not_the_publisher():
    # Bakanlık bülteni TÜİK sayısını aktarıyorsa K3, il müdürlüğünün kendi hasar tespitini veriyorsa K1.
    relay = _ev("a", "tuik", "K3", publisher="Tarım ve Orman Bakanlığı")
    own = _ev("b", "malatya-il-mudurlugu", "K1", publisher="Tarım ve Orman Bakanlığı")
    other = _ev("c", "mgm", "K1")
    assert ce.assess([relay, other], GROUP)["level"] == "G2"
    assert ce.assess([own, other], GROUP)["level"] == "G3"
