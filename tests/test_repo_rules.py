"""Depo kuralları: otomatik yayın kapalı, koruma kuralları tanımlı, pilot iş akışları elle ve zamanlanmış çalışır."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_publication_never_enabled_in_code_or_config():
    pattern = re.compile(r"""["']?publish_enabled["']?\s*[:=]\s*True|"publish_enabled"\s*:\s*true""")
    offenders = [str(p.relative_to(ROOT)) for folder in ("app", "config", "scripts")
                 for p in (ROOT / folder).rglob("*") if p.is_file() and p.suffix in (".py", ".json")
                 and pattern.search(p.read_text(encoding="utf-8", errors="ignore"))]
    assert offenders == []


def test_rulesets_protect_main_and_data():
    main = json.loads((ROOT / ".github/rulesets/main-protection.json").read_text())
    types = {r["type"] for r in main["rules"]}
    assert {"deletion", "non_fast_forward", "pull_request", "required_status_checks"} <= types
    checks = next(r for r in main["rules"] if r["type"] == "required_status_checks")["parameters"]["required_status_checks"]
    assert {c["context"] for c in checks} == {"lint", "tests", "intake"}
    assert main["bypass_actors"] == []
    data = json.loads((ROOT / ".github/rulesets/data-protection.json").read_text())
    assert data["conditions"]["ref_name"]["include"] == ["refs/heads/data"]
    assert {r["type"] for r in data["rules"]} == {"deletion", "non_fast_forward"}


def test_required_check_jobs_exist():
    test_wf = (ROOT / ".github/workflows/test.yml").read_text()
    intake_wf = (ROOT / ".github/workflows/source-intake.yml").read_text()
    assert re.search(r"^  lint:$", test_wf, re.M) and re.search(r"^  tests:$", test_wf, re.M)
    assert re.search(r"^  intake:$", intake_wf, re.M)


def test_pilot_workflows_manual_and_scheduled():
    for name in ("live-pilot", "browser-smoke", "intelligence-smoke", "memory-smoke", "operations-smoke", "provider-smoke"):
        text = (ROOT / f".github/workflows/{name}.yml").read_text()
        assert "workflow_dispatch:" in text and "schedule:" in text, name
        assert "feature/live-pilot" not in text, name
