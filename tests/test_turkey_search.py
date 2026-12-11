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


def test_engines_measured_independently_and_fallback_skips_unresponsive():
    """V3 §4: her arama motorunun bağımsız başarı ölçümü ve sonuçsuz sorguda otomatik alternatif motor."""
    istekler = []

    def fetcher(url):
        istekler.append(url)
        if "engines=" not in url:  # ilk istek: google ve bing cevap vermedi, sonuç yok
            return {"results": [], "unresponsive_engines": [["google", "CAPTCHA"], ["bing", "timeout"], ["<kötü>", "x"]]}
        return {"results": [{"url": "https://dergipark.org.tr/a", "title": "t", "engines": ["duckduckgo", "brave"]},
                            {"url": "https://tarimorman.gov.tr/b", "title": "u", "engines": ["duckduckgo"]}]}
    stats = {}
    payload, path = ts.search_measured("domates robot hasat Türkiye", stats, fetcher=fetcher, base="http://127.0.0.1:8888")
    assert len(istekler) == 2 and path.startswith("yedek") and payload["results"]
    yedek = istekler[1].split("engines=")[1]
    assert "google" not in yedek and "bing" not in yedek and "duckduckgo" in yedek
    assert set(stats) == {"google", "bing", "duckduckgo", "brave"}  # geçersiz motor adı alınmaz
    assert stats["google"]["cevapsiz"] == 1 and stats["google"]["nedenler"] == {"CAPTCHA": 1}
    assert stats["duckduckgo"] == {"sonuc": 2, "sorgu_yaniti": 1, "cevapsiz": 0, "nedenler": {}}
    ozet = ts.engine_summary(stats, 1)
    assert ozet["duckduckgo"]["basari_orani"] == 1.0 and ozet["google"]["basari_orani"] == 0.0


def test_no_fallback_when_first_search_has_results():
    istekler = []

    def fetcher(url):
        istekler.append(url)
        return PAYLOAD
    stats = {}
    _, path = ts.search_measured("q", stats, fetcher=fetcher, base="http://127.0.0.1:8888")
    assert path == "ilk" and len(istekler) == 1 and stats["google"]["sorgu_yaniti"] == 1


def test_run_report_carries_engine_stats(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))
    rep = ts.run(tmp_path, fetcher=lambda url: PAYLOAD, base="http://127.0.0.1:8888", langs=[])
    assert rep["engines"]["bing"]["sorgu"] == 1 and rep["engines"]["bing"]["sorgu_yaniti"] == 1
    assert rep["fallback_used"] == 0 and rep["items"][0]["path"] == "ilk"


def test_world_query_uses_agrovoc_label_and_english_terms_only():
    """Çok dilli sorgu: ürün adı o dilde AGROVOC'tan, teknik terim başlıktaki İngilizce terim; çeviri uydurulmaz."""
    labels = {("tomato", "es"): "tomate", ("tomato", "en"): "tomato"}
    assert ts.world_query(GAP, "es", labels) == "tomate robotic harvesting"
    assert ts.world_query(GAP, "en", labels) == "tomato robotic harvesting"
    assert ts.world_query(GAP, "de", labels) is None  # AGROVOC adı yoksa aranmaz
    sade = dict(GAP, development_title="Farm news of the week")
    assert ts.world_query(sade, "en", labels) == "tomato farm"  # İngilizce başlığın kendi kelimeleri (çeviri yok)
    assert ts.world_query(sade, "es", labels) is None  # İngilizce dışında terim yoksa aranmaz
    assert ts.world_query(dict(GAP, development_title="GROWING TOGETHER: POTATOES"), "es", labels) is None  # büyük harf kısaltma değil
    gercek = ts._labels()
    assert gercek[("wheat", "de")] == "weizen" and ("wheat", "it") not in gercek  # parantezli ad alınmaz


def test_langs_rotate_and_always_include_english():
    from datetime import datetime, timedelta, timezone
    t0 = datetime(2026, 12, 11, 0, 0, tzinfo=timezone.utc)
    seen = {ts.langs_for(t0 + timedelta(hours=4 * i))[1] for i in range(5)}
    assert seen == set(ts.WORLD_LANGS) and all(ts.langs_for(t0 + timedelta(hours=h))[0] == "en" for h in range(24))


def test_world_results_exclude_turkish_domains_and_are_separate(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))
    istekler = []

    def fetcher(url):
        istekler.append(url)
        if "language=tr" in url:
            return PAYLOAD
        return {"results": [{"url": "https://www.hortoinfo.es/robot", "title": "robot tomate", "engines": ["brave"]},
                            {"url": "https://tarimorman.gov.tr/x", "title": "tr", "engines": ["brave"]},
                            {"url": "https://example.com/y", "title": "y", "engines": ["brave"]}]}
    rep = ts.run(tmp_path, fetcher=fetcher, base="http://127.0.0.1:8888", langs=["en", "es"])
    assert [w["lang"] for w in rep["world"]] == ["en", "es"]
    es = rep["world"][1]
    assert [r["domain"] for r in es["results"]] == ["hortoinfo.es", "example.com"]
    assert es["results"][0]["country_tld"] == "es" and es["results"][1]["country_tld"] is None
    assert [r["domain"] for r in rep["items"][0]["results"]] == ["tarimorman.gov.tr", "example.com"]  # Türkiye araması aynı
    assert rep["engines"]["brave"]["sorgu"] == 3 and "language=es" in istekler[-1]


def test_world_search_failure_keeps_turkish_results(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))

    def fetcher(url):
        if "language=tr" in url:
            return PAYLOAD
        raise OSError("bağlantı koptu")
    rep = ts.run(tmp_path, fetcher=fetcher, base="http://127.0.0.1:8888", langs=["en"])
    assert rep["status"] == "ok" and rep["items"][0]["results"] and rep["world"] == []
    assert rep["world_error"].startswith("OSError")
