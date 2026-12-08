"""Maliyet kaynak kataloğu: değer içermez, doğrulanmamış adres yazmaz, motordaki kaynak kimlikleri gerçektir."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / "config/cost_source_catalog.json").read_text(encoding="utf-8"))
ENGINE = {s["id"] for s in json.loads((ROOT / "config/cost_sources.json").read_text(encoding="utf-8"))["sources"]}


def test_catalog_has_no_cost_values():
    text = json.dumps(CAT, ensure_ascii=False)
    assert not re.search(r"\d[\d.,]*\s*(?:TL|₺|lira)", text, re.I)  # kaynaksız maliyet tahmini yazılmaz


def test_unverified_address_is_not_written():
    for s in CAT["sources"]:
        assert (s["url"] is not None) == s["address_verified"], s["id"]


def test_engine_references_exist():
    for s in CAT["sources"]:
        refs = re.findall(r"[a-z][a-z0-9-]+", s["engine"].split("(")[0]) if s["engine"] != "eklenmedi" else []
        for ref in refs:
            assert ref in ENGINE, (s["id"], ref)


def test_core_institution_kinds_covered():
    names = " ".join(s["institution"] for s in CAT["sources"])
    for required in ("TEPGE", "İl Tarım ve Orman Müdürlükleri", "Ticaret borsaları", "Ziraat odaları"):
        assert required in names
