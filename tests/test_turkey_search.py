import json
import subprocess
import sys
from pathlib import Path

import pytest

from app import turkey_search as ts

GAP = {"id": "g1", "type": "practice_absent", "status": "open", "subjects": ["tomato"], "topic": "technology",
       "title": "Robot domates hasadı", "development_title": "Japanese farms start robotic tomato harvesting",
       "cukurova_priority": True, "evidence_domains": 2}
PAYLOAD = {"results": [
    {"url": "https://example.com/a", "title": "Global robots", "content": "x", "engines": ["bing"]},
    {"url": "https://www.tarimorman.gov.tr/haber/domates-robot", "title": "Domates hasadında robot", "content": "y", "engines": ["google"]},
    {"url": "https://www.tarimorman.gov.tr/haber/ikinci", "title": "aynı alan adı", "content": "z"},
    {"url": "javascript:alert(1)", "title": "geçersiz"},
]}


def test_only_local_searxng():
    with pytest.raises(ValueError):
        ts.endpoint("https://searx.example.org")
    with pytest.raises(ValueError):
        ts.endpoint("http://10.0.0.5:8888")
    assert ts.endpoint("http://127.0.0.1:8888") == "http://127.0.0.1:8888/search"


def test_candidates_turkish_first_one_per_domain():
    rows = ts.candidates(PAYLOAD)
    assert [r["domain"] for r in rows] == ["tarimorman.gov.tr", "example.com"]
    assert rows[0]["turkish_domain"] and not rows[1]["turkish_domain"]


def test_run_writes_candidates_with_turkish_query(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP, dict(GAP, id="closed", status="closed"),
                                                                    dict(GAP, id="ind", type="indicator_behind")]}))
    seen = []

    def fetcher(url):
        seen.append(url)
        return PAYLOAD
    report = ts.run(tmp_path, fetcher=fetcher)
    assert report["status"] == "ok" and report["searched"] == 1 and report["candidates"] == 2
    assert "language=tr" in seen[0] and "domates" in report["items"][0]["query"] and "Türkiye" in report["items"][0]["query"]
    assert report["publish_enabled"] is False and "kanıtı değildir" in report["note"]


def test_unavailable_is_not_reported_as_no_counterpart(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))

    def down(url):
        raise OSError("Connection refused")
    report = ts.run(tmp_path, fetcher=down)
    assert report["status"] == "unavailable" and "Connection refused" in report["error"] and report["searched"] == 0


def test_summary_runs_as_plain_script(tmp_path):
    """Sunucu durum adımı modülü doğrudan betik olarak çalıştırır (app paketi yolda değil)."""
    f = tmp_path / "turkey-search.json"
    f.write_text(json.dumps({"status": "ok", "searched": 1, "with_candidates": 1, "candidates": 1,
                             "items": [{"query": "domates tarım teknolojisi Türkiye", "results": [{"domain": "tarimorman.gov.tr"}]}]}))
    script = Path(ts.__file__)
    out = subprocess.run([sys.executable, str(script), "--summary", str(f)], capture_output=True, text=True, cwd=tmp_path, check=True)
    assert "tarimorman.gov.tr" in out.stdout and '"status": "ok"' in out.stdout


def test_query_specific_to_development():
    assert ts.query_for(GAP) == "domates robotik hasat Türkiye"
    tela = dict(GAP, subjects=["maize"], development_title="Farmers Testify to TELA Maize's Yield Advantage")
    assert ts.query_for(tela) == "mısır TELA Türkiye"
    generic = dict(GAP, development_title="Strong El Niño may boost prices")
    assert ts.query_for(generic) == "domates tarım teknolojisi Türkiye"  # özgü terim yoksa eski ifade


def test_recently_searched_gaps_skipped(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import datetime, timezone
    # Tablo biçimi app/server_sync.py ile aynı (turkey_candidates).
    CAND_DDL = ("CREATE TABLE IF NOT EXISTS turkey_candidates (gap_id VARCHAR, url VARCHAR, domain VARCHAR, title VARCHAR, "
                "query VARCHAR, turkish_domain BOOLEAN, first_seen VARCHAR, last_seen VARCHAR, PRIMARY KEY (gap_id, url))")
    archive = tmp_path / "research.duckdb"
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    con = duckdb.connect(str(archive))
    con.execute(CAND_DDL)
    con.execute("INSERT INTO turkey_candidates VALUES ('g1','https://a.tr/x','a.tr','t','q',true,?,?)", [now, now])
    con.close()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP, dict(GAP, id="g2")]}))
    seen = []
    report = ts.run(tmp_path, fetcher=lambda url: seen.append(url) or PAYLOAD, archive=archive)
    assert report["reused"] == 1 and report["searched"] == 1 and report["items"][0]["gap_id"] == "g2"
