import json

import pytest

from app import run_ledger as rl


def write(tmp, name, data):
    (tmp / name).write_text(json.dumps(data))


def outputs(tmp, failed=("B",)):
    write(tmp, "source-intake.json", {"registered_sources": 3, "candidates": [{}, {}],
                                      "sources": [{"name": "A", "status": "ok"}] + [{"name": n, "status": "failed"} for n in failed]})
    write(tmp, "gaps-report.json", {"gaps": [
        {"type": "practice_absent", "status": "open", "evidence_domains": 2},
        {"type": "practice_absent", "status": "open", "evidence_domains": 1},
        {"type": "practice_absent", "status": "superseded", "evidence_domains": 3},
        {"type": "indicator_behind", "status": "open", "evidence_domains": 2}]})
    write(tmp, "drafts-report.json", {"items": [{"status": "editor_review"}, {"status": "blocked"}], "model_usage": {"groq": {"ok": 1}}})


def test_summary_counts(tmp_path):
    outputs(tmp_path)
    s, failed = rl.summarize(tmp_path)
    assert s["sources_ok"] == 1 and s["sources_failed"] == 1 and failed == ["B"] and s["news_items"] == 2
    assert s["open_gaps"] == 3 and s["developments"] == 2 and s["developments_multi_publisher"] == 1
    assert s["drafts"] == {"blocked": 1, "editor_review": 1} and s["publish_enabled"] is False


def test_degraded_only_after_three_consecutive_failures():
    assert rl.degraded([], ["B"]) == []
    assert rl.degraded([["B"]], ["B"]) == []
    assert rl.degraded([["B", "C"], ["B"]], ["B", "C"]) == ["B"]
    assert rl.degraded([["C"], ["B"]], ["B"]) == []


def test_ledger_persists_and_flags_degraded(tmp_path):
    pytest.importorskip("duckdb")
    db = tmp_path / "r.duckdb"
    for i in range(3):
        outputs(tmp_path)
        s = rl.record(tmp_path, db, run_id=f"run-{i}")
    assert s["degraded_sources"] == ["B"]
    assert json.loads((tmp_path / "run-ledger.json").read_text())["run_id"] == "run-2"


def test_failure_reasons_are_classified_and_kept(tmp_path):
    """V3 §3: 11 Aralık kaydında 50 başarısız kaynağın yalnız adı vardı; neden sınıfı ve kısa hata özete yazılır."""
    sources = [{"name": "A", "status": "ok"},
               {"name": "B", "status": "failed", "error": "HTTP Error 403: Forbidden"},
               {"name": "C", "status": "failed", "error": "<urlopen error [Errno -2] Name or service not known>"},
               {"name": "D", "status": "robots_unavailable_or_disallowed", "error": "robots disallows homepage: 5xx"},
               {"name": "E", "status": "no_feed_discovered"},
               {"name": "F", "status": "failed", "error": "The read operation timed out"},
               {"name": "G", "status": "failed", "error": "HTTP Error 503: Service Unavailable"},
               {"name": "H", "status": "failed"},
               {"name": "I", "status": "failed", "error": "beklenmeyen " + "x" * 500}]
    write(tmp_path, "source-intake.json", {"registered_sources": 9, "sources": sources})
    s, failed = rl.summarize(tmp_path)
    assert failed == ["B", "C", "D", "E", "F", "G", "H", "I"]
    assert s["failure_kinds"] == {"akis_yok": 1, "bilinmiyor": 1, "diger": 1, "dns": 1, "http_403": 1,
                                  "http_5xx": 1, "robots": 1, "zaman_asimi": 1}
    assert s["failed_detail"]["B"] == "http_403: HTTP Error 403: Forbidden"
    assert s["failed_detail"]["H"] == "bilinmiyor: failed"  # neden uydurulmaz
    assert len(s["failed_detail"]["I"]) <= len("diger: ") + rl.DETAIL_CHARS


def test_robots_unreachable_is_split_by_real_cause(tmp_path):
    """V4 §18: robots.txt'ye ulaşılamaması gerçek bir "Disallow" ile aynı sınıfa yazılmaz."""
    pre = "robots disallows homepage: "
    st = "robots_unavailable_or_disallowed"
    sources = [{"name": "A", "status": st, "error": pre + "erişilemez (bağlantı yok: TimeoutError: timed out)"},
               {"name": "B", "status": st, "error": pre + "erişilemez (bağlantı yok: ValueError: Redirect outside approved publisher)"},
               {"name": "C", "status": st, "error": pre + "erişilemez (bağlantı yok: SSLCertVerificationError: zincir)"},
               {"name": "D", "status": st, "error": pre + "erişilemez (HTTP Error 503)"},
               {"name": "E", "status": st, "error": pre + "erişilemez (bağlantı yok)"},
               {"name": "F", "status": st, "error": pre + "robots.txt okundu"},
               {"name": "G", "status": st, "error": pre + "robots.txt yerine HTML sayfası (engel/giriş sayfası)"}]
    assert [rl.failure_kind(s) for s in sources] == ["robots_zaman_asimi", "robots_yonlendirme", "robots_ssl",
                                                      "robots_http_5xx", "robots_erisilemez", "robots", "robots"]


def test_no_failures_gives_empty_reasons(tmp_path):
    write(tmp_path, "source-intake.json", {"sources": [{"name": "A", "status": "ok"}]})
    s, _ = rl.summarize(tmp_path)
    assert s["failure_kinds"] == {} and s["failed_detail"] == {}


def test_summary_separates_failures_of_enabled_sources(tmp_path):
    import json as _json
    from app import run_ledger as rl
    from app.research_network import registry
    reg = registry()
    on = next(r["name"] for r in reg if r.get("enabled"))
    off = next(r["name"] for r in reg if not r.get("enabled"))
    (tmp_path / "source-intake.json").write_text(_json.dumps({"registered_sources": 2, "sources": [
        {"name": on, "status": "failed", "error": "timed out"}, {"name": off, "status": "failed", "error": "HTTP Error 403"}]}))
    s, _ = rl.summarize(tmp_path)
    assert s["sources_failed"] == 2 and s["sources_enabled"] == 1 and s["sources_failed_enabled"] == [on]
