import importlib.util
from datetime import datetime, timezone
from pathlib import Path

spec = importlib.util.spec_from_file_location("health_check", Path(__file__).resolve().parents[1] / "scripts/health_check.py")
health = importlib.util.module_from_spec(spec)
spec.loader.exec_module(health)

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


def run(conclusion, hours_ago):
    stamp = NOW.timestamp() - hours_ago * 3600
    return {"conclusion": conclusion, "created_at": datetime.fromtimestamp(stamp, timezone.utc).isoformat().replace("+00:00", "Z"),
            "html_url": "https://run"}


def test_healthy():
    assert health.evaluate([run("success", 1), run("failure", 5)], "2026-12-07T10:00:00Z", NOW) == []


def test_consecutive_failures_and_stale_success():
    problems = health.evaluate([run("failure", 1), run("failure", 5), run("success", 10)], "2026-12-07T10:00:00Z", NOW)
    assert any("üst üste 2" in p for p in problems) and any("10 saat önce" in p for p in problems)


def test_cancelled_runs_ignored():
    assert health.evaluate([run("cancelled", 1), run("success", 2)], "2026-12-07T10:00:00Z", NOW) == []


def _is(conclusion, dakika, ad="intake"):
    return [{"name": ad, "conclusion": conclusion, "dakika": dakika}]


def test_sure_sinirinda_kesilen_okuma_uyari_verir():
    """22 Aralık 2026: 7 çalışmadan 5'i 20. dakikada kesildi, denetim "cancelled" diye atladı."""
    gun = [_is("cancelled", 20.3), _is("cancelled", 20.3), _is("cancelled", 20.3), _is("success", 19), _is("cancelled", 20.3)]
    assert health.okuma_problems(gun) == ["Kaynak okumanın `intake` işi son 5 çalışmanın 4 tanesinde yarıda kesildi (süre sınırı 20 dakika)."]
    assert health.okuma_problems([_is("cancelled", 20.3), _is("success", 9), _is("success", 9)]) == []  # tek kesinti uyarı değildir


def test_sirada_bekleyip_yerini_birakan_ve_atlanan_calisma_sayilmaz():
    assert health.okuma_problems([[], _is("cancelled", 0), _is("skipped", 0), _is("cancelled", 0), _is("success", 9)]) == []


def test_sure_sinirina_yaklasan_is_once_haber_verir():
    assert "süre sınırına yaklaştı: 17 / 20" in health.okuma_problems([_is("success", 17), _is("success", 9)])[0]
    assert "`kod-testi`" in health.okuma_problems([_is("success", 16.5, "kod-testi")])[0]
    assert health.okuma_problems([_is("success", 9), _is("success", 17)]) == []  # yalnız son durum


def test_denetlenen_sinir_is_akisiyla_ayni():
    import yaml
    isler = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/source-intake.yml").read_text(encoding="utf-8"))["jobs"]
    assert [isler[a]["timeout-minutes"] for a in health.OKUMA_ISLERI] == [health.OKUMA_SINIR_DK] * 2


def test_stale_or_missing_data_branch():
    assert any("13 saattir" in p for p in health.evaluate([run("success", 1)], "2026-12-06T23:00:00Z", NOW))
    assert any("bulunamadı" in p for p in health.evaluate([run("success", 1)], None, NOW))
    assert any("başarılı kaynak okuma yok" in p for p in health.evaluate([], "2026-12-07T10:00:00Z", NOW))


class Fake:
    def __init__(self, issue=None):
        self.issue, self.calls = issue, []

    def open_issue(self):
        return self.issue

    def ensure_label(self):
        pass

    def request(self, method, path, payload=None):
        self.calls.append((method, path))
        return {}


def test_issue_lifecycle():
    assert health.report(Fake(), ["sorun"], NOW, "u") == "opened"
    assert health.report(Fake({"number": 9}), ["sorun"], NOW, "u") == "commented"
    closing = Fake({"number": 9})
    assert health.report(closing, [], NOW, "u") == "closed" and ("PATCH", "/issues/9") in closing.calls
    assert health.report(Fake(), [], NOW, "u") == "healthy"



def test_queue_problems_reported_from_data_branch(monkeypatch):
    import base64
    import json as _json
    import urllib.error
    from app.analysis_queue import problems
    api = health.GitHub("t", health.REPO)
    payload = {"stale_pending": 2, "oldest_pending_hours": 60, "needs_editor": 0, "waiting": []}
    monkeypatch.setattr(api, "request", lambda m, path, p=None: {"content": base64.b64encode(_json.dumps(payload).encode()).decode()})
    assert any("yapay zekâ bekliyor" in p for p in problems(api.queue_report()))

    def missing(m, path, p=None):
        raise urllib.error.HTTPError(path, 404, "yok", None, None)
    monkeypatch.setattr(api, "request", missing)
    assert api.queue_report() is None and problems(api.queue_report() or {}) == []


def test_server_problems():
    from datetime import datetime, timezone
    now = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
    ok = {"synced_at": "20261208T110000Z", "latest_run": {"ts": "20261208T090000Z", "status": "ok"}, "recent_statuses": ["ok", "ok"]}
    assert health.server_problems(ok, now) == [] and health.server_problems(None, now) == []
    stale = dict(ok, synced_at="20261208T010000Z", latest_run={"ts": "20261207T200000Z", "status": "ok"})
    text = " ".join(health.server_problems(stale, now))
    assert "okunamıyor" in text and "çalışma bildirmedi" in text
    bad = dict(ok, recent_statuses=["ok", "degraded", "degraded"], latest_run={"ts": "20261208T090000Z", "failed": ["science"]})
    assert "science" in " ".join(health.server_problems(bad, now))
    late = dict(ok, github_schedule={"status": "gecikme", "stale": ["Server sync"], "checked_at": "20261208T042000Z",
                                     "workflows": {"Server sync": {"age_h": 10.5}}})
    assert "GitHub işleri gecikiyor" in " ".join(health.server_problems(late, now))
    nokey = dict(ok, github_schedule=dict(late["github_schedule"], kick="anahtar yok (yalnızca izleniyor)"))
    assert "Tetikleme: anahtar yok" in " ".join(health.server_problems(nokey, now))
    err = dict(ok, github_schedule={"status": "ok", "kick_errors": {"Server sync": "HTTPError: 401"}})
    assert "başlatamadı" in " ".join(health.server_problems(err, now)) and "401" in " ".join(health.server_problems(err, now))
    assert health.server_problems(dict(ok, github_schedule={"status": "bilinmiyor"}), now) == []


def _watch(name, age, kicked=True):
    return {"status": "gecikme", "stale": [name], "checked_at": "20261209T074305Z",
            "workflows": {name: {"age_h": age}}, **({"kicked": [name]} if kicked else {})}


def test_github_alarm_limits():
    import app.schedule_limits as limits
    assert limits.GITHUB_ALARM_H == {"Source intake and category validation": 5, "Server sync": 3, "Health check": 3}
    # Tetikleme eşikleri değişmez (#224, editör onayı).
    assert limits.GITHUB_LIMITS_H == {"Source intake and category validation": 5, "Server sync": 1.5, "Health check": 2}


def test_kicked_and_under_alarm_limit_is_not_a_problem():
    """#223 (9 Aralık 10.17Z): bekçi eşitlemeyi 2,5 sa'te başlattı; olağan düzen, uyarı açılmaz."""
    from datetime import datetime, timezone
    now = datetime(2026, 12, 9, 10, 17, tzinfo=timezone.utc)
    ok = {"synced_at": "20261209T102100Z", "latest_run": {"ts": "20261209T091700Z", "status": "ok"}, "recent_statuses": ["ok"]}
    assert health.github_alarm(_watch("Server sync", 2.5)) == []
    assert health.server_problems(dict(ok, github_schedule=_watch("Server sync", 2.5)), now) == []
    assert health.github_alarm(_watch("Health check", 2.9)) == []


def test_alarm_at_or_over_limit_even_if_kicked():
    assert health.github_alarm(_watch("Server sync", 3.0)) == ["Server sync"]
    assert health.github_alarm(_watch("Health check", 3.4)) == ["Health check"]
    # 9 Aralık 10.41Z bakışı: kaynak okuma 5,7 sa (eşik 5), tetiklendi; davranış değişmez, uyarı açılır.
    assert health.github_alarm(_watch("Source intake and category validation", 5.7)) == ["Source intake and category validation"]


def test_alarm_when_not_kicked():
    """Tetiklenmediyse (anahtar yok, hata ya da 2 saatlik pencere: önceki tetikleme işe yaramadı) yaştan bağımsız uyarı."""
    assert health.github_alarm(_watch("Server sync", 1.6, kicked=False)) == ["Server sync"]
    gh = dict(_watch("Server sync", 1.6, kicked=False), kick_errors={"Server sync": "HTTPError: 401"})
    assert health.github_alarm(gh) == ["Server sync"]
    assert health.github_alarm({"status": "ok"}) == [] and health.github_alarm({}) == []
    assert health.github_alarm(dict(_watch("Server sync", None), kicked=["Server sync"])) == ["Server sync"]


def test_large_archive_file_read_from_blob(monkeypatch):
    """1 MB'tan büyük dosyada içerik API'si content'i boş döndürür; blob API'sinden okunur (13 Aralık 2026 çöküşü)."""
    import base64
    import json as _json
    api = health.GitHub("t", health.REPO)
    payload = {"exported_at": "20261213T145557Z", "latest_run": {"status": "ok"}}
    calls = []

    def fake(m, path, p=None):
        calls.append(path)
        if path.startswith("/contents/"):
            return {"content": "", "encoding": "none", "sha": "abc123", "size": 1_505_468}
        assert path == "/git/blobs/abc123"
        return {"content": base64.b64encode(_json.dumps(payload).encode()).decode(), "encoding": "base64"}
    monkeypatch.setattr(api, "request", fake)
    assert api.server_status() == payload
    assert calls == ["/contents/archive/server-status.json?ref=data", "/git/blobs/abc123"]
