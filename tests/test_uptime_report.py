import importlib.util
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("uptime_report", Path(__file__).resolve().parents[1] / "scripts/uptime_report.py")
ur = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ur)

T0 = datetime(2026, 12, 1, tzinfo=timezone.utc)


def cycles(n, step=4, start=T0, status="ok"):
    return [(start + timedelta(hours=step * i), status) for i in range(n)]


def test_18_consecutive_cycles_make_72h():
    runs = cycles(18)
    s = ur.server_section(runs, runs[-1][0] + timedelta(hours=1))
    assert s["valid_window_h"] == 72.0 and s["target_72h"] == "evet" and s["target_168h"] == "hayır"
    assert s["cycles"] == 18 and s["failed_cycles"] == 0 and s["max_gap_h"] == 4
    assert s["window_start_label"].startswith("tahmini")


def test_six_hour_gap_cuts_window():
    runs = cycles(10) + cycles(10, start=T0 + timedelta(hours=36 + 6))
    s = ur.server_section(runs, runs[-1][0])
    assert s["max_gap_h"] == 6 and s["valid_window_h"] == 40.0 and s["target_72h"] == "hayır"


def test_failed_cycle_cuts_window():
    runs = cycles(10) + [(T0 + timedelta(hours=40), "failed")] + cycles(10, start=T0 + timedelta(hours=44))
    s = ur.server_section(runs, runs[-1][0])
    assert s["failed_cycles"] == 1 and s["valid_window_h"] == 40.0 and s["target_72h"] == "hayır"


def test_empty_table_not_measured(tmp_path):
    assert ur.server_section([], T0)["status"] == ur.NOT_MEASURED
    assert ur.load_runs(tmp_path / "yok.duckdb") == []
    text = ur.render(ur.server_section([], T0), ur.github_section({}))
    assert "ölçülmedi" in text and "72 saat" not in text


def test_github_fields_do_not_affect_server_window():
    runs = cycles(18)
    now = runs[-1][0]
    status = {"github_schedule": {"status": "gecikme", "kicked": ["Server sync"],
                                  "workflows": {"Server sync": {"last": None, "age_h": None, "limit_h": 3}}}}
    a = ur.server_section(runs, now)
    g = ur.github_section(status, {"since": "2026-12-01", "schedule": 0, "workflow_dispatch": 12})
    assert ur.server_section(runs, now) == a
    text = ur.render(a, g)
    assert "elle/bekçi başlatılan (workflow_dispatch): 12" in text and "Server sync" in text and "**72.0 sa**" in text


def test_reads_archive(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    p = tmp_path / "r.duckdb"
    with duckdb.connect(str(p)) as db:
        db.execute("CREATE TABLE server_runs (ts VARCHAR, status VARCHAR)")
        db.execute("INSERT INTO server_runs VALUES ('20261207T140900Z','ok'), ('20261207T180900Z','ok')")
    runs = ur.load_runs(p)
    assert [s for _, s in runs] == ["ok", "ok"] and ur.server_section(runs, runs[-1][0])["valid_window_h"] == 8.0
