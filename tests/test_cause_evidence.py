"""İlk parti kanıtı: alıntı zorunlu, açıklandı yalnız G3/G4, ağ yok."""
import json
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")
from app import cause_evidence as ce

ROOT = Path(__file__).resolve().parents[1]


def test_batch_is_sourced_and_not_explained():
    data = ce.load()
    schema = json.loads((ROOT / "config/schemas/cause_evidence.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)
    assert ce.problems(data) == []
    done = ce.evaluate(data)
    by_key = {g["group_key"]: g for g in done["groups"]}
    assert len(by_key) == 10
    assert all(g["durum"] != "açıklandı" for g in done["groups"])
    assert by_key["yaygin:2025:01_24_24_00_01:crop_production:Ton:düşüş"]["sentence"] == "Neden bilinmiyor."
    kayisi = by_key["yaygin:2025:01_24_23_00_01:crop_production:Ton:düşüş"]
    assert kayisi["confidence"] == "G1" and kayisi["etiket"] == ce.CAUSAL_ONLY and kayisi["durum"] != "açıklandı"
    assert all(g["etiket"] == "" for k, g in by_key.items() if k != kayisi["group_key"])
    seftali = by_key["yaygin:2025:01_24_25_00_00:crop_production:Ton:düşüş"]
    assert seftali["durum"] == "aday" and seftali["confidence"] == "G1"
    assert "kanıt yetersiz" in seftali["sentence"] and "Aday neden" not in seftali["sentence"]
    assert all(g["g3"] == "kanıt yetersiz" for g in done["groups"])  # katı G3: hiçbir grupta iki bağımsız K1 yok
    arpa = by_key["yaygin:2025:barley:crop_yield:Kg_Dekar:düşüş"]
    # Katı kural: yıl, ürün ve ölçü aynı alıntıda olmalı; eskiden aynı adresteki alıntılar birleşip G2 veriyordu.
    assert arpa["confidence"] == "G1" and arpa["durum"] == "aday" and arpa["sentence"].startswith("Öngörü")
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


def test_class_belongs_to_the_document_not_the_publisher():
    # Bakanlık bülteni TÜİK sayısını aktarıyorsa K3, il müdürlüğünün kendi hasar tespitini veriyorsa K1.
    relay = _ev("a", "tuik", "K3", publisher="Tarım ve Orman Bakanlığı")
    own = _ev("b", "malatya-il-mudurlugu", "K1", publisher="Tarım ve Orman Bakanlığı")
    other = _ev("c", "mgm", "K1")
    assert ce.assess([relay, other], GROUP)["level"] == "G2"
    assert ce.assess([own, other], GROUP)["level"] == "G3"
