"""source-intake.yml: PR kontrolünde canlı ağ okuması yapılmaz; main push'u yalnız kaynak okumayı etkileyen dosyalarla tetiklenir."""
from pathlib import Path

import yaml

WF = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/source-intake.yml").read_text(encoding="utf-8"))
ON = WF.get("on", WF.get(True))
PR_GUARD = "github.event_name != 'pull_request'"


def _live(step):
    run = step.get("run", "")
    uses = step.get("uses", "")
    return ("curl" in run or "python -m app." in run
            or "upload-artifact" in uses or (uses.startswith("actions/checkout") and step.get("with", {}).get("ref") == "data"))


def test_live_network_steps_guarded_on_pull_request():
    steps = WF["jobs"]["intake"]["steps"]
    live = [s for s in steps if _live(s)]
    assert len(live) >= 10
    for s in live:
        assert PR_GUARD in s.get("if", ""), s
    fast = [s for s in steps if s.get("if") == "github.event_name == 'pull_request'"]
    assert len(fast) == 1 and "tests/test_category_classifier.py" in fast[0]["run"] and "curl" not in fast[0]["run"]


def test_required_check_name_unchanged():
    assert "intake" in WF["jobs"]


def test_push_paths_only_source_reading():
    paths = ON["push"]["paths"]
    for bad in ("docs", "README", "server_sync.py", "github_watch.py", "sample_audit.py", "knowledge_entries.json"):
        assert not any(bad in p for p in paths), bad
    for need in ("app/source_intake.py", "app/content_intake.py", "app/category_map.py", "config/global_sources.json",
                 ".github/workflows/source-intake.yml"):
        assert need in paths


def test_running_intake_never_cancelled():
    assert WF["concurrency"]["cancel-in-progress"] is False
