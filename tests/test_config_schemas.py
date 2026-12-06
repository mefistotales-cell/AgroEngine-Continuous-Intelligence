"""Yapılandırma dosyaları şemalarına uymalı; bozuk kaynak kaydı birleştirilemez."""
import json
from pathlib import Path
import pytest

jsonschema = pytest.importorskip("jsonschema")
ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ["global_sources", "research", "engine_candidates", "visual_engine_candidates", "indicators", "fairs"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", CONFIGS)
def test_config_matches_schema(name):
    schema = load(ROOT / "config" / "schemas" / f"{name}.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(load(ROOT / "config" / f"{name}.json"), schema)


def test_source_names_unique():
    names = [s["name"] for s in load(ROOT / "config" / "global_sources.json")]
    assert len(names) == len(set(names))


def test_enabled_source_without_endpoint_rejected():
    schema = load(ROOT / "config" / "schemas" / "global_sources.schema.json")
    bad = [{"name": "Örnek", "region": "Türkiye", "language": "tr", "kind": "media",
            "homepage": "https://example.org/", "topics": ["crops"], "status": "ok",
            "feed_url": None, "enabled": True}]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)


def test_publication_cannot_be_enabled_by_config():
    schema = load(ROOT / "config" / "schemas" / "research.schema.json")
    data = load(ROOT / "config" / "research.json")
    data["publish_enabled"] = True
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, schema)


def test_indicator_ids_unique():
    ids = [i["id"] for i in load(ROOT / "config" / "indicators.json")["indicators"]]
    assert len(ids) == len(set(ids))


def test_fair_dates_ordered_and_ids_unique():
    fairs = load(ROOT / "config" / "fairs.json")["fairs"]
    assert len({f["id"] for f in fairs}) == len(fairs)
    for f in fairs:
        if f["next_start"]:
            assert f["next_start"] <= f["next_end"], f["id"]
