import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pilot_report as pr  # noqa: E402

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def test_uptime_not_measured_without_server_start():
    u = pr.uptime(None, NOW)
    assert u["status"] == pr.NOT_MEASURED and "sunucuda" in u["reason"]


def test_uptime_seven_days():
    assert pr.uptime("2026-12-07T12:00:00Z", NOW)["seven_days_complete"] is True
    assert pr.uptime("2026-12-10T12:00:00Z", NOW)["seven_days_complete"] is False


def test_render_marks_missing_and_counts():
    data = {"runs": {"count": 10, "first": "a", "last": "b", "news_items": 500, "max_open_gaps": 70, "avg_sources_ok": 90.5},
            "models": {"groq": {"calls": 40, "ok": 38}, "claude": {"calls": 7, "ok": 7}},
            "editor_decisions": {"editör onayladı": 2}}
    text = pr.render(data, ("2026-12-07", "2026-12-14"), pr.uptime(None, NOW))
    assert "ölçülmedi" in text and "Ücretli (Claude, yalnızca son denetim): 7 çağrı" in text
    assert "onaylı taslak: 2/5" in text and "7 günlük pilot: tamamlanmadı" in text


def test_collect_from_archive(tmp_path):
    import pytest
    duckdb = pytest.importorskip("duckdb")
    db = tmp_path / "r.duckdb"
    con = duckdb.connect(str(db))
    con.execute("CREATE TABLE model_usage (ts TIMESTAMP, day DATE, provider VARCHAR, model VARCHAR, ok BOOLEAN, error VARCHAR)")
    con.execute("INSERT INTO model_usage VALUES ('2026-12-08 10:00', '2026-12-08', 'groq', 'm', true, '')")
    con.close()
    assert pr.collect(db, "2026-12-07", "2026-12-14")["models"] == {"groq": {"calls": 1, "ok": 1}}
