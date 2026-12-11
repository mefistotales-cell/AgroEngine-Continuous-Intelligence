"""V4 §6 pilot sınavı: anahtarın biçimi, yalıtımı ve çalıştırıcının puanlaması.

Sistem başarısı burada test edilmez (sınav sonucu ölçümdür, test değil); yalnız sınavın kendisi doğru kurulmuş mu.
"""
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SINAV = json.loads((ROOT / "datasets/sinav/v4_pilot.json").read_text())
spec = importlib.util.spec_from_file_location("v4_sinav", ROOT / "scripts/v4_sinav.py")
vs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vs)


def test_matches_schema():
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((ROOT / "config/schemas/v4_sinav.schema.json").read_text())
    jsonschema.validate(SINAV, schema)


def test_pilot_shape_follows_v4_section_6():
    q = SINAV["sorular"]
    assert len(q) == 50 and len({s["kimlik"] for s in q}) == 50
    bolum = Counter(s["bolum"] for s in q)
    assert bolum["gelistirme"] == 35 and bolum["nihai"] == 15  # 700/300 oranı
    assert sum(s["cekimser_beklenir"] for s in q) / len(q) >= 0.15  # en az %15 "yeterli kanıt yok"
    assert set(Counter(s["konu"] for s in q)) == {"bitkisel", "hayvancilik", "ekonomi", "bilim", "iklim", "teknoloji",
                                                  "toprak_sulama", "tr_dunya"}
    for bol in ("gelistirme", "nihai"):  # iki bölümde de çekimser soru var
        assert any(s["cekimser_beklenir"] for s in q if s["bolum"] == bol)


def test_answer_key_is_not_reachable_from_engines():
    """Cevap anahtarı araştırma motorlarının okuduğu hiçbir yere girmez (V4 §6)."""
    desen = re.compile(r"datasets/sinav|v4_pilot|v4_sinav")
    for kok in ("app", "config"):
        for f in (ROOT / kok).rglob("*"):
            if f.is_file() and f.suffix in (".py", ".json", ".yml", ".yaml") and f.name != "v4_sinav.schema.json":
                assert not desen.search(f.read_text(errors="ignore")), f
    for f in (ROOT / ".github/workflows").glob("*.yml"):
        assert not desen.search(f.read_text()), f


def test_expected_answers_do_not_cite_system_output():
    for s in SINAV["sorular"]:
        k = s["bagimsiz_kaynak"].lower()
        assert not any(x in k for x in ("knowledge_entries", "research.duckdb", "yürütücü çıktısı", "run_ledger")), s["kimlik"]


@pytest.mark.parametrize("bolum", [False, True])
def test_function_questions_all_run_offline(bolum):
    sinav = {**SINAV, "sorular": [s for s in SINAV["sorular"] if s["degerlendirme_yontemi"] == "fonksiyon"]}
    sonuc = vs.calistir(sinav, nihai=bolum)
    assert sonuc["soru"] > 0
    assert [r for r in sonuc["sorular"] if r["sinif"] == "olculemedi"] == []


def test_store_questions_without_store_are_not_counted_as_success():
    sinav = {**SINAV, "sorular": [s for s in SINAV["sorular"] if s["degerlendirme_yontemi"].startswith("hazine")]}
    sonuc = vs.calistir(sinav)
    assert {r["sinif"] for r in sonuc["sorular"]} == {"olculemedi"}
    assert sonuc["ozet"]["olculen"] == 0 and sonuc["ozet"]["dogruluk"] is None


def test_scoring_classes():
    cevapli = {"cekimser_beklenir": False, "beklenen": {"tur": "sayi", "deger": 1.54}, "hata_payi": 0.005}
    cekimser = {"cekimser_beklenir": True, "beklenen": {"tur": "cekimser"}}
    assert vs.puanla(cevapli, {"cekimser": False, "deger": "1.54"}) == "dogru"
    assert vs.puanla(cevapli, {"cekimser": False, "deger": "1.60"}) == "yanlis"
    assert vs.puanla(cevapli, {"cekimser": True, "deger": None}) == "yanlis_cekimser"
    assert vs.puanla(cekimser, {"cekimser": True, "deger": None}) == "dogru_cekimser"
    assert vs.puanla(cekimser, {"cekimser": False, "deger": 3}) == "cevap_vermemeliydi"
    kunye = {"cekimser_beklenir": False, "beklenen": {"tur": "kunye", "baslik": "Design of a Horizontal Penetrometer", "yil": 2010}}
    assert vs.puanla(kunye, {"cekimser": False, "deger": {"baslik": "Design of a horizontal penetrometer.", "yil": 2010}}) == "dogru"
    assert vs.puanla(kunye, {"cekimser": False, "deger": {"baslik": "Design of a horizontal penetrometer", "yil": 2011}}) == "yanlis"


def test_store_methods_read_only(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    db = tmp_path / "research.duckdb"
    con = duckdb.connect(str(db))
    con.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, "
                "origin VARCHAR, recorded DATE)")
    rows = [("feed_nutrient", "yem-1", json.dumps({"feed": "Arpa", "parameter": "HP", "value": "11.55"}),
             json.dumps(["https://doi.org/10.34108/eujhs.460877"])),
            ("research", "doi:10.1/x|bil-07", json.dumps({"title": "Root canal", "year": 2026}), "[]"),
            ("technology", "agtech-pilot-03", json.dumps({"stage": "TRL bilinmiyor"}), "[]")]
    for kind, key, payload, sources in rows:
        con.execute("INSERT INTO knowledge_entries VALUES (?, ?, 'd', ?, ?, 't', DATE '2026-12-11')", [kind, key, payload, sources])
    con.close()
    h = [db]
    assert vs.cevap_hazine_yem({"doi": "10.34108/eujhs.460877", "yem": "Arpa", "parametre": "HP"}, h) == {"cekimser": False, "deger": 11.55}
    assert vs.cevap_hazine_yem({"doi": "10.34108/eujhs.460877", "yem": "Kanola", "parametre": "HP"}, h)["cekimser"]
    assert vs.cevap_hazine_ilgi({"doi": "10.1/x"}, h) == {"cekimser": False, "deger": ["bil-07"]}
    assert vs.cevap_hazine_kunye({"doi": "10.9/yok"}, h)["cekimser"]
    assert vs.cevap_hazine_teknoloji({"anahtar": "agtech-pilot-03"}, h)["cekimser"]


def test_store_reader_uses_latest_version_and_skips_withdrawn(tmp_path):
    """K-019: geri çekilen kaydın eski sürümü tabloda kalır; sınav onu sistemin okuyucusu gibi görmez."""
    duckdb = pytest.importorskip("duckdb")
    db = tmp_path / "research.duckdb"
    con = duckdb.connect(str(db))
    con.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, "
                "origin VARCHAR, recorded DATE)")
    ins = "INSERT INTO knowledge_entries VALUES ('research', ?, ?, ?, '[]', 't', ?)"
    con.execute(ins, ["doi:10.1/dis|bil-07", "a", json.dumps({"title": "Root canal irrigation"}), "2026-12-10"])
    con.execute(ins, ["doi:10.1/dis|bil-07", "b", json.dumps({"title": "Root canal irrigation", "geri_cekildi": True,
                                                              "revision": 1}), "2026-12-11"])
    con.execute(ins, ["doi:10.1/tarla|bil-03", "c", json.dumps({"title": "Drip irrigation maize", "year": 2025}), "2026-12-10"])
    con.execute(ins, ["doi:10.1/tarla|bil-03", "d", json.dumps({"title": "Drip irrigation of maize", "year": 2025}), "2026-12-11"])
    con.close()
    h = [db]
    assert vs.cevap_hazine_ilgi({"doi": "10.1/dis"}, h) == {"cekimser": True, "deger": None}
    assert vs.cevap_hazine_kunye({"doi": "10.1/dis"}, h)["cekimser"]
    assert vs.cevap_hazine_kunye({"doi": "10.1/tarla"}, h)["deger"]["baslik"] == "Drip irrigation of maize"
