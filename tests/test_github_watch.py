import json
from datetime import datetime, timezone

from app import github_watch as gw

NOW = datetime(2026, 12, 8, 4, 0, tzinfo=timezone.utc)


def runs(*items):
    payload = {"workflow_runs": [{"name": n, "created_at": t} for n, t in items]}
    return lambda url: json.dumps(payload).encode()


def test_ok_when_recent():
    opener = runs(("Source intake and category validation", "2026-12-08T03:23:00Z"), ("Server sync", "2026-12-08T01:53:00Z"),
                  ("Health check", "2026-12-08T03:47:00Z"), ("Source intake and category validation", "2026-12-07T23:23:00Z"))
    r = gw.check(opener, NOW)
    assert r["status"] == "ok" and r["stale"] == [] and r["workflows"]["Server sync"]["age_h"] == 2.1


def test_schedule_gap_like_7_december():
    """7 Aralık 17:21'den sonra zamanlanmış çalışma yok: üç iş de gecikmede."""
    opener = runs(("Source intake and category validation", "2026-12-07T17:21:26Z"), ("Health check", "2026-12-07T16:21:14Z"))
    r = gw.check(opener, NOW)
    assert r["status"] == "gecikme" and set(r["stale"]) == set(gw.WATCH)
    assert r["workflows"]["Server sync"]["last"] is None and r["workflows"]["Health check"]["age_h"] > 11


def test_network_failure_is_unknown_not_problem(tmp_path):
    def broken(url):
        raise OSError("ağ yok")
    r = gw.check(broken, NOW)
    assert r["status"] == "bilinmiyor" and "ağ yok" in r["error"]


def test_only_reads_public_schedule_runs():
    seen = []
    gw.check(lambda u: seen.append(u) or b'{"workflow_runs": []}', NOW)
    assert seen == [gw.API] and "event=schedule" in seen[0]


def test_kick_dispatches_stale_once_per_window(tmp_path):
    state = tmp_path / "kick.json"
    sent = []
    opener = lambda url, body: sent.append((url, json.loads(body))) or 204
    result = {"status": "gecikme", "stale": ["Server sync", "Health check"]}
    assert gw.kick(result, state, token="t", now=NOW, opener=opener) == ["Server sync", "Health check"]
    assert sent[0] == ("https://api.github.com/repos/mefistotales-cell/AgroEngine-Continuous-Intelligence/actions/workflows/"
                       "server-sync.yml/dispatches", {"ref": "main"})
    sent.clear()
    later = NOW.replace(hour=5)  # 1 saat sonra: pencere dolmadı
    assert gw.kick({"status": "gecikme", "stale": ["Server sync"]}, state, token="t", now=later, opener=opener) == [] and sent == []
    much_later = NOW.replace(hour=7)
    assert gw.kick({"status": "gecikme", "stale": ["Server sync"]}, state, token="t", now=much_later, opener=opener) == ["Server sync"]


def test_no_token_or_ok_means_no_dispatch(tmp_path):
    def boom(url, body):
        raise AssertionError("tetiklenmemeli")
    r = {"status": "gecikme", "stale": ["Server sync"]}
    assert gw.kick(r, tmp_path / "k.json", token="", now=NOW, opener=boom) == [] and r["kick"].startswith("anahtar yok")
    assert gw.kick({"status": "ok", "stale": []}, tmp_path / "k.json", token="t", now=NOW, opener=boom) == []
    assert gw.kick({"status": "bilinmiyor"}, tmp_path / "k.json", token="t", now=NOW, opener=boom) == []


def test_dispatch_failure_recorded_not_raised(tmp_path):
    def fail(url, body):
        raise OSError("403")
    r = {"status": "gecikme", "stale": ["Health check"]}
    assert gw.kick(r, tmp_path / "k.json", token="t", now=NOW, opener=fail) == [] and "403" in r["kick_errors"]["Health check"]
