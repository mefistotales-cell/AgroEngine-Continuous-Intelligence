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
