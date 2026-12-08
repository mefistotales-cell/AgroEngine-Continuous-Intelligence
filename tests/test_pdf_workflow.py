"""pdf-tables.yml: PDF tabloları ve maliyet keşfi ayrı işler (≤ 45 dk); persist kısmi sonucu da yazar."""
from pathlib import Path

import yaml

WF = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/pdf-tables.yml").read_text(encoding="utf-8"))
ON = WF.get("on", WF.get(True))
JOBS = WF["jobs"]


def test_cost_discovery_is_separate_job_with_own_timeout():
    assert {"extract", "cost-discovery", "persist"} <= set(JOBS)
    assert all(JOBS[j]["timeout-minutes"] <= 45 for j in ("extract", "cost-discovery"))
    assert "cost_discovery" not in str(JOBS["extract"]["steps"]) and "pdf_tables" not in str(JOBS["cost-discovery"]["steps"])
    assert int(JOBS["cost-discovery"]["env"]["COST_TIME_BUDGET_S"]) < 45 * 60


def test_dispatch_input_selects_job():
    assert ON["workflow_dispatch"]["inputs"]["job"]["options"] == ["all", "pdf", "cost"]
    assert "inputs.job != 'cost'" in JOBS["extract"]["if"] and "inputs.job != 'pdf'" in JOBS["cost-discovery"]["if"]


def test_persist_writes_partial_results():
    p = JOBS["persist"]
    assert set(p["needs"]) == {"extract", "cost-discovery"}
    assert p["if"].startswith("always()") and "github.ref == 'refs/heads/main'" in p["if"] and "'pull_request'" in p["if"]
    assert "needs.extract.result != 'skipped'" in p["if"] and "needs.cost-discovery.result != 'skipped'" in p["if"]
    downloads = [s for s in p["steps"] if "download-artifact" in s.get("uses", "")]
    assert len(downloads) == 2 and all(s.get("continue-on-error") for s in downloads)
    run = next(s["run"] for s in p["steps"] if s.get("name") == "Hazineye yaz")
    assert "[ -f incoming/pdf-tables.json ]" in run and "[ -f incoming/cost-discovery.json ]" in run
    for j in ("extract", "cost-discovery"):
        up = next(s for s in JOBS[j]["steps"] if "upload-artifact" in s.get("uses", ""))
        assert up["if"] == "always()" and up["with"]["if-no-files-found"] == "ignore"


def test_pr_runs_do_not_block_main():
    assert "github.ref" in WF["concurrency"]["group"] and WF["concurrency"]["cancel-in-progress"] is False
