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
    assert {c["context"] for c in checks} == {"lint", "tests", "intake", "gate"}
    # Zorunlu kontrolü yalnız GitHub Actions uygulaması karşılayabilir (aynı adlı başka kaynak değil; denetim B11).
    assert all(c.get("integration_id") == 15368 for c in checks)
    assert main["bypass_actors"] == []
    data = json.loads((ROOT / ".github/rulesets/data-protection.json").read_text())
    assert data["conditions"]["ref_name"]["include"] == ["refs/heads/data"]
    assert {r["type"] for r in data["rules"]} == {"deletion", "non_fast_forward"}


def test_required_check_jobs_exist():
    test_wf = (ROOT / ".github/workflows/test.yml").read_text()
    intake_wf = (ROOT / ".github/workflows/source-intake.yml").read_text()
    assert re.search(r"^  lint:$", test_wf, re.M) and re.search(r"^  tests:$", test_wf, re.M)
    assert re.search(r"^  intake:$", intake_wf, re.M) and re.search(r"^  gate:$", intake_wf, re.M)


def _check_names():
    """Her iş akışı işinin GitHub'da görünen kontrol adı: `name:` varsa o, yoksa iş kimliği."""
    import yaml
    names = []
    for wf in sorted((ROOT / ".github/workflows").glob("*.yml")):
        for job_id, job in (yaml.safe_load(wf.read_text(encoding="utf-8")).get("jobs") or {}).items():
            names.append((str((job or {}).get("name", job_id)), f"{wf.name}:{job_id}"))
    return names


def test_required_check_names_are_unique_across_workflows():
    """Zorunlu kontrol adları tüm iş akışlarında tek bir işe aittir; aynı adlı başka iş başarısızı örtemez (B11)."""
    required = {"lint", "tests", "intake", "gate"}
    main_guard = (ROOT / "scripts/main_guard.py").read_text(encoding="utf-8")
    assert all(f'"{n}"' in main_guard for n in required)
    owners = {}
    for name, where in _check_names():
        owners.setdefault(name, []).append(where)
    assert {n: owners.get(n) for n in required} == {
        "lint": ["test.yml:lint"], "tests": ["test.yml:tests"],
        "intake": ["source-intake.yml:intake"], "gate": ["source-intake.yml:gate"]}


def test_pilot_workflows_manual_and_scheduled():
    for name in ("live-pilot", "browser-smoke", "intelligence-smoke", "memory-smoke", "operations-smoke", "provider-smoke"):
        text = (ROOT / f".github/workflows/{name}.yml").read_text()
        assert "workflow_dispatch:" in text and "schedule:" in text, name
        assert "feature/live-pilot" not in text, name
