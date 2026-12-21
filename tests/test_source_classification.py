"""app/source_inventory: sınıflandırma envanteri, filtre, rapor ve panel bağlantısı."""

import json
from pathlib import Path

from app import panel_backend
from app import source_inventory as si

ROOT = Path(__file__).resolve().parents[1]

SAMPLE = [
    {"name": "A", "kind": "official", "region": "Türkiye", "language": "tr", "topics": ["crops", "policy"], "discovery_method": "rss", "enabled": True, "homepage": "https://a.gov.tr/"},
    {"name": "B", "kind": "research", "region": "Avrupa", "language": "en", "topics": ["science"], "discovery_method": "api", "enabled": False},
    {"name": "C", "kind": "", "region": None, "topics": None, "enabled": True},
]


def test_build_inventory_counts_and_multitag():
    inv = si.build_inventory(SAMPLE)
    assert (inv["total"], inv["active"], inv["manual_review"]) == (3, 2, 1)
    topics = {r["value"]: r for r in inv["breakdowns"]["topics"]}
    assert topics["crops"]["total"] == 1 and topics["policy"]["active"] == 1
    assert topics[si.UNSPECIFIED]["total"] == 1
    kinds = {r["value"]: r for r in inv["breakdowns"]["kind"]}
    assert kinds["research"]["manual_review"] == 1
    assert inv["publish_enabled"] is False


def test_empty_list():
    inv = si.build_inventory([])
    assert inv["total"] == 0 and all(v == [] for v in inv["breakdowns"].values())
    assert "Toplam kaynak: **0**" in si.render_markdown(inv)


def test_filter_sources():
    assert [s["name"] for s in si.filter_sources(SAMPLE, kind="OFFICIAL")] == ["A"]
    assert [s["name"] for s in si.filter_sources(SAMPLE, status="manual_review")] == ["B"]
    assert [s["name"] for s in si.filter_sources(SAMPLE, topics="policy", language="tr")] == ["A"]
    assert [s["name"] for s in si.filter_sources(SAMPLE, q="a.gov")] == ["A"]
    assert len(si.filter_sources(SAMPLE, bogus="x")) == 3


def test_real_config_is_consistent_dynamically():
    sources = si.load_sources()
    inv = si.build_inventory(sources)
    assert inv["total"] == len(sources)
    assert inv["active"] == sum(1 for s in sources if s.get("enabled") is True)
    for dim in ("kind", "region", "discovery_method", "language", "status"):
        assert sum(r["total"] for r in inv["breakdowns"][dim]) == len(sources)
    md = si.render_markdown(inv)
    for title in si.DIM_TR.values():
        assert title in md


def test_no_sensitive_fields_in_output():
    dirty = [dict(SAMPLE[0], email="x@y.z", api_key="secret", cost_tl=5)]
    text = json.dumps(si.build_inventory(dirty)) + si.render_markdown(si.build_inventory(dirty))
    assert "x@y.z" not in text and "secret" not in text and "cost" not in text


def test_cli_and_committed_doc(tmp_path):
    src = tmp_path / "s.json"
    src.write_text(json.dumps(SAMPLE), encoding="utf-8")
    j, m = tmp_path / "o.json", tmp_path / "o.md"
    assert si.main(["--sources", str(src), "--json-out", str(j), "--md-out", str(m)]) == 0
    assert json.loads(j.read_text(encoding="utf-8"))["total"] == 3
    doc = (ROOT / "docs" / "KAYNAK_SINIFLANDIRMA.md").read_text(encoding="utf-8")
    assert doc.startswith("# Kaynak sınıflandırma envanteri")
    assert "app.source_inventory" in doc
    assert "source_inventory" in (ROOT / "MODULES.md").read_text(encoding="utf-8")


def test_panel_sources_has_classification_and_language_filter(tmp_path, monkeypatch):
    src = tmp_path / "g.json"
    src.write_text(json.dumps([dict(s, status="ok") for s in SAMPLE]), encoding="utf-8")
    monkeypatch.setenv("AGROENGINE_GLOBAL_SOURCES", str(src))
    monkeypatch.setenv("AGROENGINE_ARCHIVE_DIR", str(tmp_path))
    monkeypatch.setenv("AGROENGINE_RESEARCH_DB", str(tmp_path / "none.duckdb"))
    res = panel_backend.get_sources(limit=10)
    assert res["summary"]["classification"]["total"] == 3
    assert set(res["summary"]["classification"]["breakdowns"]) == set(si.DIMENSIONS)
    res = panel_backend.get_sources(language="tr", limit=10)
    assert [i["name"] for i in res["items"]] == ["A"]


def test_dashboard_has_filterable_inventory_view():
    html = (ROOT / "app" / "dashboard.html").read_text(encoding="utf-8")
    for el_id in ("sources-kind", "sources-method", "sources-language", "sources-inventory"):
        assert f'id="{el_id}"' in html
    assert "renderInventory" in html
