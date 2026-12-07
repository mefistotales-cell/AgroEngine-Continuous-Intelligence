import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import spend_audit as sa  # noqa: E402


def test_billable_after_since_is_violation():
    rows = [("2026-12-06", "claude", "claude-sonnet-5-5", True),
            ("2026-12-08", "groq", "llama", True),
            ("2026-12-08", "ollama", "gpt-oss", False),
            ("2026-12-09", "openrouter", "vendor/model", True),
            ("2026-12-09", "openrouter", "vendor/model:free", True)]
    r = sa.audit(rows, "2026-12-08")
    assert r["status"] == "ihlal"
    assert [v["provider"] for v in r["billable_calls"]] == ["ollama"]  # başarısız deneme de sayılır
    assert r["openrouter_check"] == ["vendor/model"]
    assert r["billable_before_since"] == [{"day": "2026-12-06", "provider": "claude"}]
    assert r["calls_by_provider"]["openrouter"] == {"calls": 2, "ok": 2}


def test_clean_history_is_zero_spend():
    r = sa.audit([("2026-12-08", "groq", "m", True), ("2026-12-08", "gemini", "m", False)], "2026-12-08")
    assert r["status"] == "sıfır harcama" and r["billable_calls"] == []


def test_claude_review_within_budget_ok_over_budget_violation():
    rows = [("2026-12-08", "claude", "c", True)] * 3 + [("2026-12-09", "claude", "c", True)] * 5
    r = sa.audit(rows, "2026-12-08", review_limit=3)
    assert r["status"] == "ihlal" and len(r["billable_calls"]) == 2
    assert r["review_calls_by_day"] == {"2026-12-08": 3, "2026-12-09": 5}
    ok = sa.audit(rows[:3], "2026-12-08", review_limit=3)
    assert ok["status"] == "yalnızca bütçeli son denetim" and ok["billable_calls"] == []
