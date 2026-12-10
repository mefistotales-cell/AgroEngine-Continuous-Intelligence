import csv
import json
import sys
from pathlib import Path

import pytest

from app import knowledge

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _inv():
    return {"hazineler": [{"hazine": "yem", "oncelik": "P1", "eksikler": [
        {"id": "yem-01", "durum": "baslanmadi"}, {"id": "yem-02", "durum": "kismi"}]}]}


def _e(gap, doi, level="B3"):
    return {"key": f"doi:{doi}|{gap}", "payload": {"doi": doi, "science_level": level}, "sources": [f"https://doi.org/{doi}"]}


def test_on_eleme_editor_karari_once_gelir(tmp_path):
    p = tmp_path / "e.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["gap_id", "doi", "on_eleme", "editor_karari"])
        w.writeheader()
        w.writerow({"gap_id": "yem-01", "doi": "10.1/A", "on_eleme": "uygun", "editor_karari": "uygun_degil"})
        w.writerow({"gap_id": "yem-01", "doi": "10.1/b", "on_eleme": "kismen", "editor_karari": ""})
        w.writerow({"gap_id": "yem-01", "doi": "10.1/c", "on_eleme": "bilinmeyen", "editor_karari": ""})
    s = knowledge.research_screen(p)
    assert s == {("yem-01", "10.1/a"): "uygun_degil", ("yem-01", "10.1/b"): "kismen"}
    assert knowledge.research_screen(tmp_path / "yok.csv") == {}


def test_konu_disi_calisma_eksigi_ilerletmez():
    entries = [_e("yem-01", "10.1/a"), _e("yem-02", "10.1/b"), _e("yem-02", "10.1/c", "B1")]
    screen = {("yem-01", "10.1/a"): "uygun_degil", ("yem-02", "10.1/b"): "uygun"}
    out = knowledge.closures_from_research(entries, _inv(), screen=screen)["closures"]
    assert [c["gap_id"] for c in out] == ["yem-02"]  # yem-01 konu dışı; B1 sayılmaz
    c = out[0]
    assert c["status"] == "kismi" and c["revision"] == 1 and "uygun 1" in c["summary"]
    # ön eleme yokken motor yalnız durumu baslanmadi → devam_ediyor taşır, kapandi yazmaz
    out = knowledge.closures_from_research(entries, _inv())["closures"]
    assert {c["gap_id"]: c["status"] for c in out} == {"yem-01": "devam_ediyor", "yem-02": "kismi"}
    assert all(c["status"] != "kapandi" for c in out)


def test_kalici_kayit_nc_nd_alintisini_cikarir(tmp_path):
    ea = pytest.importorskip("eksik_arastirma")
    ev = {"abstract": "metin", "methods": ["y"], "results": ["s"], "limitations": ["l"], "tables": ["t"]}

    def ent(doi, lic):
        return {"kind": "research", "key": f"doi:{doi}|yem-01", "origin": "science", "sources": [],
                "payload": {"doi": doi, "title": "T", "science_level": "B3", "fulltext": {"license": lic, "sha256": "x"},
                            "evidence": json.loads(json.dumps(ev))}}
    seed = {"entries": []}
    full = {"entries": [ent("10.1/a", "cc by"), ent("10.1/b", "cc by-nc-nd")]}
    hedef = tmp_path / "k.json"
    assert ea.kalici_yaz(seed, full, hedef) == 2
    d = {e["payload"]["doi"]: e["payload"] for e in json.loads(hedef.read_text())["entries"]}
    assert d["10.1/a"]["evidence"]["results"] == ["s"]
    b = d["10.1/b"]
    assert b["evidence"]["abstract"] == "" and b["evidence"]["results"] == [] and "alinti_cikarildi" in b["evidence"]
    assert b["fulltext"]["sha256"] == "x" and b["science_level"] == "B3" and b["title"] == "T"
    # yeni tur eski anahtarı silmez
    assert ea.kalici_yaz(seed, {"entries": [ent("10.1/c", "cc by")]}, hedef) == 3


def test_depodaki_kalici_kayitlar_lisansa_uygun_ve_idempotent(tmp_path):
    doc = json.loads(knowledge.GAP_RESEARCH_FILE.read_text(encoding="utf-8"))
    assert doc["publish_enabled"] is False
    for e in doc["entries"]:
        p = e["payload"]
        lic = str((p.get("fulltext") or {}).get("license") or "").lower()
        ev = p.get("evidence") or {}
        if lic not in ("cc by", "cc0", "cc by 4.0"):
            assert not any(ev.get(k) for k in ("abstract", "methods", "results", "limitations", "tables")), e["key"]
    screen = knowledge.research_screen()
    assert screen and set(screen.values()) <= knowledge.SCREEN_DECISIONS
    entries = knowledge.from_gap_research()
    assert len(entries) == len(doc["entries"])
    db = tmp_path / "r.duckdb"
    pytest.importorskip("duckdb")
    first = knowledge.store(db, entries, "2026-12-10")
    again = knowledge.store(db, entries, "2026-12-11")
    assert first["added_versions"] == len(entries) and again["added_versions"] == 0
    cl = knowledge.closures_from_research(entries, screen=screen)["closures"]
    assert cl and all(c["status"] in ("devam_ediyor", "kismi") for c in cl)
    ok, rejected = knowledge.from_closures({"closures": cl})
    assert len(ok) == len(cl) and not rejected
