from pathlib import Path

import yaml

WF = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/open-data.yml").read_text(encoding="utf-8"))
ON = WF.get("on", WF.get(True))
JOB = WF["jobs"]["collect"]


def test_schedules_fao_weekly_psd_daily_eurostat_monthly():
    crons = [s["cron"] for s in ON["schedule"]]
    assert crons == ["17 3 * * 1", "47 4 * * *", "29 5 3 * *"]
    pick = next(s["run"] for s in JOB["steps"] if s.get("id") == "pick")
    assert "'17 3 * * 1') s=fao" in pick and "'47 4 * * *') s=psd" in pick and "'29 5 3 * *') s=eurostat" in pick


def test_writes_only_on_main_and_single_writer_group():
    assert "agroengine-durable-data" in JOB["concurrency"]["group"] and "refs/heads/main" in JOB["concurrency"]["group"]
    writers = [s for s in JOB["steps"] if s.get("name") in ("Hazineye yaz ve verim raporu", "data dalına yaz ve doğrula")]
    assert len(writers) == 2 and all("refs/heads/main" in s["if"] and "pull_request" in s["if"] for s in writers)
    assert "--apply" in writers[0]["run"] and "source-yield.md" in writers[0]["run"]


def test_no_secrets_used():
    text = (Path(__file__).resolve().parents[1] / ".github/workflows/open-data.yml").read_text(encoding="utf-8")
    assert "secrets." not in text
