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
    checks = {"h1": runs(lint="success", tests="success", intake="success", gate="success")}
    assert guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks) == []


def test_failed_or_missing_check_alerts():
    failed = {"h1": runs(lint="success", tests="failure", intake="success", gate="success")}
    alerts = guard.evaluate("push", push(), prs=[pr()], checks_by_sha=failed)
    assert kinds(alerts) == ["failed_checks"] and "tests: failure" in alerts[0][1]
    missing = {"h1": runs(lint="success", tests="success", gate="success")}
    assert "intake: missing" in guard.evaluate("push", push(), prs=[pr()], checks_by_sha=missing)[0][1]


def test_latest_rerun_wins():
    checks = {"h1": [{"name": "tests", "conclusion": "failure", "completed_at": "2026-12-06T16:00:00Z"},
                     {"name": "tests", "conclusion": "success", "completed_at": "2026-12-06T16:30:00Z"},
                     {"name": "lint", "conclusion": "success", "completed_at": "2026-12-06T16:00:00Z"},
                     {"name": "intake", "conclusion": "success", "completed_at": "2026-12-06T16:00:00Z"},
                     {"name": "gate", "conclusion": "success", "completed_at": "2026-12-06T16:00:00Z"}]}
    assert guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks) == []


def test_force_push_to_protected_branches():
    assert "force_push" in kinds(guard.evaluate("push", push(forced=True), prs=[pr()], checks_by_sha={"h1": runs(lint="success", tests="success", intake="success", gate="success")}))
    assert kinds(guard.evaluate("push", push("refs/heads/data", forced=True))) == ["force_push"]
    # data'ya iş akışının normal yazması uyarı üretmez.
    assert guard.evaluate("push", push("refs/heads/data")) == []
    # Görev dalına force push serbest.
    assert guard.evaluate("push", push("refs/heads/ai/claude/x", forced=True)) == []


def test_protected_branch_deletion_alerts_only_for_main_and_data():
    assert kinds(guard.evaluate("delete", {"ref": "data", "ref_type": "branch"})) == ["deleted"]
    assert guard.evaluate("delete", {"ref": "ai/codex/gosterge", "ref_type": "branch"}) == []
    assert guard.evaluate("delete", {"ref": "main", "ref_type": "tag"}) == []


# --- B11 (güvenilirlik denetimi, 17 Aralık 2026): aynı adlı kontroller yanlış PASS üretmez ---

def check(name, conclusion, run_id, t, status="completed"):
    return {"name": name, "conclusion": conclusion, "status": status, "completed_at": t,
            "details_url": f"https://github.com/o/r/actions/runs/{run_id}/job/{abs(hash((name, run_id, t))) % 10**9}"}


def ok_others(run_id=900):
    return [check(n, "success", run_id, "2026-12-06T16:00:00Z") for n in ("tests", "intake", "gate")]


def test_gate_is_required():
    assert "gate" in guard.REQUIRED
    alerts = guard.evaluate("push", push(), prs=[pr()], checks_by_sha={"h1": runs(lint="success", tests="success", intake="success")})
    assert kinds(alerts) == ["failed_checks"] and "gate: missing" in alerts[0][1]


def test_later_success_in_other_workflow_does_not_mask_failure():
    """Eski mantık en son tamamlananı alıyordu: başka iş akışının sonra biten başarılı `lint`'i başarısızı örtüyordu."""
    checks = {"h1": ok_others() + [check("lint", "failure", 101, "2026-12-06T16:00:00Z"),
                                   check("lint", "success", 202, "2026-12-06T16:05:00Z")]}
    alerts = guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks)
    assert kinds(alerts) == ["failed_checks"] and "lint: failure" in alerts[0][1]


def test_earlier_success_in_other_workflow_does_not_mask_failure():
    checks = {"h1": ok_others() + [check("lint", "success", 202, "2026-12-06T16:00:00Z"),
                                   check("lint", "failure", 101, "2026-12-06T16:05:00Z")]}
    assert "lint: failure" in guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks)[0][1]


def test_rerun_in_same_workflow_run_wins():
    checks = {"h1": ok_others() + [check("lint", "failure", 101, "2026-12-06T16:00:00Z"),
                                   check("lint", "success", 101, "2026-12-06T16:05:00Z")]}
    assert guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks) == []


def test_unfinished_or_cancelled_group_fails_closed():
    running = {"h1": ok_others() + [check("lint", "success", 202, "2026-12-06T16:00:00Z"),
                                    check("lint", None, 101, None, status="in_progress")]}
    assert "lint: in_progress" in guard.evaluate("push", push(), prs=[pr()], checks_by_sha=running)[0][1]
    cancelled = {"h1": ok_others() + [check("lint", "success", 202, "2026-12-06T16:00:00Z"),
                                      check("lint", "cancelled", 101, "2026-12-06T16:01:00Z")]}
    assert "lint: cancelled" in guard.evaluate("push", push(), prs=[pr()], checks_by_sha=cancelled)[0][1]


def test_all_groups_success_passes():
    checks = {"h1": ok_others() + [check("lint", "success", 101, "2026-12-06T16:00:00Z"),
                                   check("lint", "success", 202, "2026-12-06T16:05:00Z")]}
    assert guard.evaluate("push", push(), prs=[pr()], checks_by_sha=checks) == []


def test_run_key_falls_back_to_check_suite():
    a = {"name": "lint", "conclusion": "failure", "completed_at": "1", "check_suite": {"id": 1}}
    b = {"name": "lint", "conclusion": "success", "completed_at": "2", "check_suite": {"id": 2}}
    assert guard.check_status([a, b])["lint"] == "failure"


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


def test_rechecks_before_creating_issue():
    """Başka bir denetim aynı türün issue'sunu arada açtıysa ikinci issue açılmaz, yorum yazılır."""
    class Racy(Fake):
        def __init__(self):
            super().__init__()
            self.calls = 0

        def open_issues(self):
            self.calls += 1
            if self.calls == 2:  # ilk listelemeden sonra paralel çalışma issue açtı
                self.issues.append({"number": 7, "title": guard.TITLES["direct_push"]})
            return list(self.issues)
    api = Racy()
    assert guard.report(api, [("direct_push", "x")], "https://run/9") == [7]
    assert len(api.issues) == 1 and api.comments[0][0] == 7


def test_workflow_never_cancels_and_skips_branch_deletes():
    import yaml
    wf = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/main-guard.yml").read_text())
    conc = wf.get("concurrency")
    if conc:
        assert "github.sha" in conc["group"] and "github.event_name" in conc["group"]
        assert conc.get("cancel-in-progress") is not True
    cond = wf["jobs"]["guard"]["if"]
    assert "github.event_name != 'delete'" in cond and '["main","data"]' in cond and "github.event.ref" in cond
