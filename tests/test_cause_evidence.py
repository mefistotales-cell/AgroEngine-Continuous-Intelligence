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
    assert by_key["yaygin:2025:01_24_23_00_01:crop_production:Ton:düşüş"]["confidence"] == "G1"
    seftali = by_key["yaygin:2025:01_24_25_00_00:crop_production:Ton:düşüş"]
    assert seftali["durum"] == "aday" and seftali["confidence"] == "G1" and "Açıklandı sayılmaz." in seftali["sentence"]
    arpa = by_key["yaygin:2025:barley:crop_yield:Kg_Dekar:düşüş"]
    assert arpa["confidence"] == "G2" and arpa["durum"] == "aday" and arpa["sentence"].startswith("Öngörü")
    assert by_key["yaygin:2025:lentil:crop_production:Ton:düşüş"]["confidence"] == "G2"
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
