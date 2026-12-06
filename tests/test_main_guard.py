import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("main_guard", Path(__file__).resolve().parents[1] / "scripts/main_guard.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def push(ref="refs/heads/main", forced=False, after="abc1234def"):
    return {"ref": ref, "forced": forced, "after": after}


def pr(number=5, head="h1"):
    return {"number": number, "merged_at": "2026-12-06T17:00:00Z", "base": {"ref": "main"}, "head": {"sha": head}}


def runs(**conclusions):
    return [{"name": k, "conclusion": v, "completed_at": "2026-12-06T16:59:00Z"} for k, v in conclusions.items()]


def kinds(alerts):
    return [k for k, _ in alerts]


def test_direct_push_to_main_alerts():
    assert kinds(guard.evaluate("push", push(), prs=[])) == ["direct_push"]


def test_clean_merged_pr_no_alert():
    checks = {"h1": runs(lint="success", tests="success", intake="success")}
    assert guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks) == []


def test_failed_or_missing_check_alerts():
    failed = {"h1": runs(lint="success", tests="failure", intake="success")}
    alerts = guard.evaluate("push", push(), prs=[pr()], checks_by_sha=failed)
    assert kinds(alerts) == ["failed_checks"] and "tests: failure" in alerts[0][1]
    missing = {"h1": runs(lint="success", tests="success")}
    assert "intake: missing" in guard.evaluate("push", push(), prs=[pr()], checks_by_sha=missing)[0][1]


def test_latest_rerun_wins():
    checks = {"h1": [{"name": "tests", "conclusion": "failure", "completed_at": "2026-12-06T16:00:00Z"},
                     {"name": "tests", "conclusion": "success", "completed_at": "2026-12-06T16:30:00Z"},
                     {"name": "lint", "conclusion": "success", "completed_at": "2026-12-06T16:00:00Z"},
                     {"name": "intake", "conclusion": "success", "completed_at": "2026-12-06T16:00:00Z"}]}
    assert guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks) == []


def test_force_push_to_protected_branches():
    assert "force_push" in kinds(guard.evaluate("push", push(forced=True), prs=[pr()], checks_by_sha={"h1": runs(lint="success", tests="success", intake="success")}))
    assert kinds(guard.evaluate("push", push("refs/heads/data", forced=True))) == ["force_push"]
    # data'ya iş akışının normal yazması uyarı üretmez.
    assert guard.evaluate("push", push("refs/heads/data")) == []
    # Görev dalına force push serbest.
    assert guard.evaluate("push", push("refs/heads/ai/claude/x", forced=True)) == []


def test_protected_branch_deletion_alerts_only_for_main_and_data():
    assert kinds(guard.evaluate("delete", {"ref": "data", "ref_type": "branch"})) == ["deleted"]
    assert guard.evaluate("delete", {"ref": "ai/codex/gosterge", "ref_type": "branch"}) == []
    assert guard.evaluate("delete", {"ref": "main", "ref_type": "tag"}) == []


class Fake:
    def __init__(self):
        self.issues, self.comments = [], []

    def ensure_label(self):
        pass

    def open_issues(self):
        return list(self.issues)

    def create_issue(self, title, body):
        issue = {"number": len(self.issues) + 1, "title": title, "body": body}
        self.issues.append(issue)
        return issue

    def comment(self, number, body):
        self.comments.append((number, body))


def test_one_issue_per_kind_then_comments():
    api = Fake()
    guard.report(api, [("direct_push", "ilk")], "https://run/1")
    guard.report(api, [("direct_push", "ikinci")], "https://run/2")
    assert len(api.issues) == 1 and api.comments == [(1, "ikinci\n\nİş akışı: https://run/2")]
    assert guard.report(api, [], "https://run/3") == []
