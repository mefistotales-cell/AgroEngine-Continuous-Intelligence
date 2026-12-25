import json
from datetime import datetime, timezone

from app import github_watch as gw

NOW = datetime(2026, 12, 8, 4, 0, tzinfo=timezone.utc)


def gh(runs=(), memory=()):
    """Sahte GitHub: (ad, olay, sonuç, zaman) çalışmaları ve data dalı hafıza commit zamanları."""
    payload = {"workflow_runs": [{"name": n, "event": e, "conclusion": c, "updated_at": t} for n, e, c, t in runs]}
    commits = [{"commit": {"message": f"Archive research run {i}", "committer": {"date": t}}} for i, t in enumerate(memory)]
    commits.append({"commit": {"message": "Server sync 1", "committer": {"date": "2026-12-08T03:59:00Z"}}})

    def opener(url):
        if url == gw.DATA_COMMITS:
            return json.dumps(commits).encode()
        name = next(n for n, f in gw.FILES.items() if f"/workflows/{f}/" in url)
        return json.dumps({"workflow_runs": [r for r in payload["workflow_runs"] if r["name"] == name]}).encode()
    return opener


OK_RUNS = (("Server sync", "schedule", "success", "2026-12-08T03:00:00Z"), ("Health check", "schedule", "success", "2026-12-08T03:47:00Z"))


def test_watch_limits():
    assert gw.WATCH["Server sync"] == 1.5
    assert gw.WATCH["Health check"] == 2
    assert gw.WATCH["Source intake and category validation"] == 5


def test_ok_when_recent():
    r = gw.check(gh(OK_RUNS, ["2026-12-08T01:20:00Z"]), NOW)
    assert r["status"] == "ok" and r["stale"] == [] and r["workflows"]["Server sync"]["age_h"] == 1.0


def test_server_sync_stale_at_exact_limit_and_fresh_just_under():
    """Eşik 1,5 sa (9 Aralık 2026): yaş tam 1,5 sa gecikmedir; 1,4 sa tazedir."""
    exact = gw.check(gh((("Server sync", "schedule", "success", "2026-12-08T02:30:00Z"), OK_RUNS[1]), ["2026-12-08T03:00:00Z"]), NOW)
    assert exact["workflows"]["Server sync"]["age_h"] == 1.5 and exact["workflows"]["Server sync"]["limit_h"] == 1.5
    assert exact["stale"] == ["Server sync"]
    under = gw.check(gh((("Server sync", "schedule", "success", "2026-12-08T02:36:00Z"), OK_RUNS[1]), ["2026-12-08T03:00:00Z"]), NOW)
    assert under["workflows"]["Server sync"]["age_h"] == 1.4 and "Server sync" not in under["stale"] and under["status"] == "ok"


def test_health_stale_at_exact_two_hours():
    """Sağlık eşiği 2 sa (9 Aralık 2026): tam 2,0 sa gecikme, 1,9 sa taze. Saatlik turda yaş ~1 sa olduğu için bekçi karışmaz."""
    fresh_sync = ("Server sync", "schedule", "success", "2026-12-08T03:00:00Z")
    exact = gw.check(gh((fresh_sync, ("Health check", "schedule", "success", "2026-12-08T02:00:00Z")), ["2026-12-08T03:00:00Z"]), NOW)
    assert exact["workflows"]["Health check"]["age_h"] == 2.0 and exact["workflows"]["Health check"]["limit_h"] == 2
    assert exact["stale"] == ["Health check"]
    under = gw.check(gh((fresh_sync, ("Health check", "schedule", "success", "2026-12-08T02:06:00Z")), ["2026-12-08T03:00:00Z"]), NOW)
    assert under["workflows"]["Health check"]["age_h"] == 1.9 and "Health check" not in under["stale"] and under["status"] == "ok"


def test_intake_stale_at_exact_five_hours():
    r = gw.check(gh(OK_RUNS, ["2026-12-07T23:00:00Z"]), NOW)
    assert r["workflows"]["Source intake and category validation"]["age_h"] == 5.0
    assert r["stale"] == ["Source intake and category validation"]


def test_schedule_gap_like_7_december():
    """7 Aralık 17:21'den sonra iş yok: üç iş de gecikmede."""
    r = gw.check(gh((("Health check", "schedule", "success", "2026-12-07T16:21:14Z"),), ["2026-12-07T17:40:00Z"]), NOW)
    assert r["status"] == "gecikme" and set(r["stale"]) == set(gw.WATCH)
    assert r["workflows"]["Server sync"]["last"] is None and r["workflows"]["Health check"]["age_h"] > 11


def test_manual_run_is_not_late():
    """Elle (workflow_dispatch) ya da başka iş akışıyla başlatılmış başarılı çalışma tazelik sayılır."""
    runs = (("Server sync", "workflow_dispatch", "success", "2026-12-08T03:37:00Z"),
            ("Health check", "workflow_run", "success", "2026-12-08T03:58:00Z"))
    r = gw.check(gh(runs, ["2026-12-08T03:40:00Z"]), NOW)
    assert r["status"] == "ok"


def test_server_sync_never_scheduled_but_ran_manually():
    runs = (("Server sync", "workflow_dispatch", "success", "2026-12-08T03:10:00Z"),) + OK_RUNS[1:]
    r = gw.check(gh(runs, ["2026-12-08T02:00:00Z"]), NOW)
    assert "Server sync" not in r["stale"] and r["workflows"]["Server sync"]["last"] == "2026-12-08T03:10:00Z"


def test_failed_pr_and_skipped_runs_do_not_count():
    runs = (("Server sync", "pull_request", "success", "2026-12-08T03:50:00Z"),
            ("Server sync", "workflow_dispatch", "failure", "2026-12-08T03:55:00Z")) + OK_RUNS[1:]
    assert "Server sync" in gw.check(gh(runs, ["2026-12-08T03:00:00Z"]), NOW)["stale"]


def test_intake_freshness_is_memory_commit_not_run():
    """Kapının atladığı çalışma 'başarılı' görünür; tazelik hafıza commit'inden ölçülür (sunucu eşitlemesi sayılmaz)."""
    runs = (("Source intake and category validation", "schedule", "success", "2026-12-08T03:23:00Z"),) + OK_RUNS
    r = gw.check(gh(runs, ["2026-12-07T21:00:00Z"]), NOW)
    assert "Source intake and category validation" in r["stale"]


def test_network_failure_is_unknown_not_problem(tmp_path):
    def broken(url):
        raise OSError("ağ yok")
    r = gw.check(broken, NOW)
    assert r["status"] == "bilinmiyor" and "ağ yok" in r["error"]


def test_only_reads_public_endpoints_per_workflow():
    seen = []
    gw.check(lambda u: seen.append(u) or b"[]" if u == gw.DATA_COMMITS else seen.append(u) or b'{"workflow_runs": []}', NOW)
    assert seen == [gw.API.format(file="server-sync.yml"), gw.API.format(file="health-check.yml"), gw.DATA_COMMITS]
    assert all(u.startswith("https://api.github.com/repos/mefistotales-cell/AgroEngine-Continuous-Intelligence/") for u in seen)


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


def test_kick_exact_two_hours_allowed_one_second_early_not(tmp_path):
    """Tam 2 saatte yeniden başlatılır; 1 sn eksik bekler."""
    state = tmp_path / "kick.json"
    sent = []
    opener = lambda url, body: sent.append(url) or 204
    state.write_text(json.dumps({"Server sync": "2026-12-08T02:00:01Z"}))
    assert gw.kick({"status": "gecikme", "stale": ["Server sync"]}, state, token="t", now=NOW, opener=opener) == [] and sent == []
    state.write_text(json.dumps({"Server sync": "2026-12-08T02:00:00Z"}))
    assert gw.kick({"status": "gecikme", "stale": ["Server sync"]}, state, token="t", now=NOW, opener=opener) == ["Server sync"]


def test_failed_dispatch_does_not_consume_window(tmp_path):
    """403 pencereye yazılmaz; bir saat sonra yeniden denenir."""
    state = tmp_path / "kick.json"

    def fail(url, body):
        raise OSError("403")
    missed = {"status": "gecikme", "stale": ["Server sync"]}
    assert gw.kick(missed, state, token="t", now=NOW, opener=fail) == [] and "403" in missed["kick_errors"]["Server sync"]
    sent = []
    opener = lambda url, body: sent.append(url) or 204
    assert gw.kick({"status": "gecikme", "stale": ["Server sync"]}, state, token="t", now=NOW.replace(hour=5), opener=opener) == ["Server sync"] and sent


def test_concurrent_kick_is_skipped(tmp_path):
    import fcntl
    state = tmp_path / "kick.json"
    with open(str(state) + ".lock", "w") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        r = {"status": "gecikme", "stale": ["Server sync"]}
        assert gw.kick(r, state, token="t", now=NOW, opener=lambda u, b: 204) == [] and "başka bir bekçi" in r["kick"]


def test_new_limits_9_december():
    """9 Aralık 2026 editör onayı: eşitleme 1,5 sa, sağlık denetimi 2 sa."""
    assert gw.WATCH["Server sync"] == 1.5
    assert gw.WATCH["Health check"] == 2


def test_9_december_1241_watchdog_check_is_stale_with_new_limits():
    """9 Aralık 12.41 TSİ (094110Z) bekçi bakışı: son başarılı eşitleme 07:48:09Z (yaş 1,9 sa), sağlık denetimi
    07:12:53Z (yaş 2,5 sa). Eski eşiklerle (2 / 3) 'ok' sayıldı ve tetiklenmedi; yeni eşiklerle (1,5 / 2) gecikmedir."""
    now = datetime(2026, 12, 9, 9, 41, 10, tzinfo=timezone.utc)
    runs = (("Server sync", "workflow_dispatch", "success", "2026-12-09T07:48:09Z"),
            ("Health check", "workflow_run", "success", "2026-12-09T07:12:53Z"))
    r = gw.check(gh(runs, ["2026-12-09T05:01:42Z"]), now)
    assert r["workflows"]["Server sync"]["age_h"] == 1.9
    assert r["workflows"]["Health check"]["age_h"] == 2.5
    assert r["status"] == "gecikme"
    assert {"Server sync", "Health check"} <= set(r["stale"])


def _kosu(**ek):
    return [{"event": "workflow_dispatch", "head_branch": "main", "status": "completed", "conclusion": "success", **ek}]


def test_dongu_sonunda_aktarim_gecikme_beklenmeden_baslar_bekci_ikinci_kez_baslatmaz(tmp_path):
    durum, gonderilen = tmp_path / "k.json", []

    def opener(url, body):
        gonderilen.append(url)
        return 204
    r = gw.paket_gonder(durum, token="t", now=NOW, opener=opener, kosu_getir=lambda ad: _kosu())
    assert r["kicked"] == ["Server sync"] and len(gonderilen) == 1 and "server-sync.yml" in gonderilen[0]
    bekci = {"status": "gecikme", "stale": ["Server sync"]}
    assert gw.kick(bekci, durum, token="t", now=NOW.replace(hour=5), opener=opener, kosu_getir=lambda ad: _kosu()) == []
    assert len(gonderilen) == 1
    # Sonraki döngü iki saatten önce bitse de kendi paketini gönderir.
    assert gw.paket_gonder(durum, token="t", now=NOW.replace(hour=5), opener=opener, kosu_getir=lambda ad: _kosu())["kicked"] == ["Server sync"]


def test_bekcinin_dongu_bitmeden_baslattigi_aktarim_yeni_paketi_bekletmez(tmp_path):
    """25 Aralık 2026: bekçi 11.41'de başlattı, döngü yarım saat dolmadan bitti ve paketi gönderilmedi."""
    durum, ortak = tmp_path / "k.json", dict(token="t", opener=lambda url, body: 204, kosu_getir=lambda ad: _kosu())
    bas = NOW.replace(minute=0)
    assert gw.kick({"status": "gecikme", "stale": ["Server sync"]}, durum, now=bas, **ortak) == ["Server sync"]
    assert gw.paket_gonder(durum, now=bas.replace(minute=18), **ortak)["kicked"] == ["Server sync"]
    # Arka arkaya biten kısa döngüler yine yarım saat bekler.
    assert gw.paket_gonder(durum, now=bas.replace(minute=40), **ortak)["kicked"] == []
    assert gw.paket_gonder(durum, now=bas.replace(minute=48), **ortak)["kicked"] == ["Server sync"]


def test_dongu_sonu_suren_kosuyu_devre_kesiciyi_ve_anahtarsizligi_gozetir(tmp_path):
    def patlar(url, body):
        raise AssertionError("başlatılmamalıydı")
    suren = gw.paket_gonder(tmp_path / "a.json", token="t", now=NOW, opener=patlar, kosu_getir=lambda ad: _kosu(status="in_progress", conclusion=None))
    assert suren["kicked"] == [] and suren["oz_onarim"]["Server sync"]["eylem"] == "bekle"
    dusen = gw.paket_gonder(tmp_path / "b.json", token="t", now=NOW, opener=patlar, kosu_getir=lambda ad: _kosu(conclusion="failure") * 3)
    assert dusen["kicked"] == [] and dusen["oz_onarim"]["Server sync"]["eylem"] == "devre_kesik"
    assert gw.paket_gonder(tmp_path / "c.json", token="", now=NOW, opener=patlar)["kick"].startswith("anahtar yok")


def test_dongu_aktarimi_paket_yazildiktan_sonra_baslatir():
    from pathlib import Path
    betik = (Path(__file__).resolve().parents[1] / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert betik.index("app.server_sync export") < betik.index("app.github_watch \"$OUT\" --paket") < betik.rindex("exit 0")
