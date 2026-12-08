import hashlib
import json

import pytest

from app import source_files as sf

URL = "https://arastirma.tarimorman.gov.tr/tepge/r.pdf"
PDF = b"%PDF-1.4 rapor"


def server(body=PDF, etag='"v1"', honour=True):
    calls = []

    def opener(url, headers):
        calls.append(dict(headers))
        if honour and headers.get("If-None-Match") == etag:
            return 304, {}, b""
        return 200, {"ETag": etag, "Last-Modified": "Mon, 07 Dec 2026 10:00:00 GMT"}, body
    return opener, calls


def test_conditional_request_unchanged_not_downloaded(tmp_path):
    opener, calls = server()
    first = sf.fetch(URL, None, opener=opener, cache_dir=tmp_path)
    assert first["status"] == "yeni" and first["meta"]["etag"] == '"v1"' and first["meta"]["sha256"] == hashlib.sha256(PDF).hexdigest()
    second = sf.fetch(URL, first["meta"], opener=opener, cache_dir=tmp_path)
    assert calls[1]["If-None-Match"] == '"v1"' and calls[1]["If-Modified-Since"].startswith("Mon")
    assert second["status"] == "değişmedi" and second["data"] == PDF  # yerel arşivden


def test_sha_used_when_server_ignores_conditional():
    opener, _ = server(honour=False)
    first = sf.fetch(URL, None, opener=opener)
    assert sf.fetch(URL, first["meta"], opener=opener)["status"] == "değişmedi"
    changed, _ = server(body=b"%PDF-1.4 yeni", honour=False)
    got = sf.fetch(URL, first["meta"], opener=changed)
    assert got["status"] == "değişti" and got["meta"]["last_changed"] and got["meta"]["first_seen"] == first["meta"]["first_seen"]


def test_https_only():
    with pytest.raises(ValueError):
        sf.fetch("http://x.gov.tr/a.pdf", opener=lambda u, h: (200, {}, b""))


def test_pdf_tables_skips_unchanged_files(tmp_path):
    from app import pdf_tables as pt
    src = tmp_path / "s.json"
    src.write_text(json.dumps({"note": "n", "sources": [{"id": "r", "publisher": "TEPGE", "url": URL, "metric": "crop_yield",
                                                          "subject": "wheat", "region": "Türkiye", "unit": "kg/da", "method": "m",
                                                          "row_keywords": ["verim"], "unit_keywords": ["kg/da"]}]}))
    obs = tmp_path / "o.json"
    obs.write_text(json.dumps({"observations": []}))
    table = {"page": 1, "index": 1, "rows": [["", "2022/23", "2023/24"], ["Verim (kg/da)", "300", "310"]]}
    calls = []

    def extract(path):
        calls.append(path)
        return [table]
    opener, _ = server()
    rep1 = pt.run(tmp_path / "o1", src, obs, extract=extract, file_opener=opener, cache_dir=tmp_path / "c")
    assert len(rep1["results"]) == 2 and rep1["files"][0]["status"] == "yeni" and len(calls) == 1
    meta = {URL: rep1["files"][0]}
    rep2 = pt.run(tmp_path / "o2", src, obs, extract=extract, file_opener=opener, meta=meta)
    assert rep2["unchanged"] == ["r"] and rep2["results"] == [] and len(calls) == 1  # yeniden işlenmedi
    rep3 = pt.run(tmp_path / "o3", src, obs, extract=extract, file_opener=opener, meta=meta, cache_dir=tmp_path / "c", force=True)
    assert len(rep3["results"]) == 2 and len(calls) == 2  # --force: arşivden yeniden işlendi


def test_persist_records_files(tmp_path):
    pytest.importorskip("duckdb")
    opener, _ = server()
    meta = sf.fetch(URL, None, opener=opener)["meta"]
    assert sf.persist([meta], tmp_path / "a.duckdb") == 1
    assert sf.load_meta(tmp_path / "a.duckdb")[URL]["sha256"] == meta["sha256"]
