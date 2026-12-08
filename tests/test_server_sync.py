import json

import pytest

from app import server_sync as ss

GAP = "0123456789abcdef"


def make_state(tmp_path, statuses=("ok", "degraded")):
    state = tmp_path / "state"
    lines = []
    for n, st in enumerate(statuses):
        ts = f"2026120{7 + n}T120000Z"
        run = state / "runs" / ts
        (run / "pilot-output").mkdir(parents=True)
        (run / "steps.txt").write_text("ok inventory\nok gaps\n" + ("FAIL science\n" if st == "degraded" else ""))
        (run / "pilot-output" / "turkey-search.json").write_text(json.dumps({"status": "ok", "items": [
            {"gap_id": GAP, "title": "x", "query": "domates tarım teknolojisi Türkiye",
             "results": [{"url": f"https://tarimorman.gov.tr/{n}", "domain": "tarimorman.gov.tr", "title": "t",
                          "turkish_domain": True, "snippet": "kırpılır"}]}]}))
        lines.append(json.dumps({"ts": ts, "status": st, "failed": "science" if st == "degraded" else "", "news_items": 10,
                                 "run": str(run), "publish_enabled": False}))
    (state / "uptime.log").write_text("bozuk satır\n" + "\n".join(lines) + "\n")
    return state


def test_export_bundle_small_and_atomic(tmp_path):
    state = make_state(tmp_path)
    out = tmp_path / "export" / "latest.json"
    b = ss.export(state, out, code_version="abc1234")
    assert json.loads(out.read_text()) == b and not out.with_suffix(".tmp").exists()
    assert [r["status"] for r in b["runs"]] == ["ok", "degraded"] and b["runs"][1]["failed"] == ["science"]
    assert "snippet" not in json.dumps(b) and b["runs"][0]["turkey_search"]["items"][0]["gap_id"] == GAP
    assert b["code_version"] == "abc1234" and b["publish_enabled"] is False
    assert b["runs"][0]["github_watch"] is None  # bekçi çıktısı yoksa boş


def test_export_carries_github_watch(tmp_path):
    state = make_state(tmp_path, statuses=("ok",))
    run = next((state / "runs").iterdir())
    (run / "pilot-output" / "github-watch.json").write_text(json.dumps({"status": "gecikme", "stale": ["Server sync"]}))
    b = ss.export(state, tmp_path / "e.json", code_version="x")
    assert b["runs"][0]["github_watch"]["status"] == "gecikme"
    ss.validate(b)


def test_export_carries_hourly_watch_with_kick_errors(tmp_path):
    state = make_state(tmp_path, statuses=("ok",))
    (state / "watch").mkdir()
    (state / "watch" / "github-watch.json").write_text(json.dumps({"status": "gecikme", "stale": ["Server sync"],
                                                                   "kicked": [], "kick_errors": {"Server sync": "HTTPError: 401"}}))
    b = ss.export(state, tmp_path / "e.json", code_version="x")
    assert b["github_watch"]["kick_errors"]["Server sync"] == "HTTPError: 401"


def test_ingest_writes_kick_errors_to_server_status(tmp_path):
    """Tetikleme hatası issue'ya kalmadan server-status.json github_schedule içine yazılır."""
    pytest.importorskip("duckdb")
    state = make_state(tmp_path, statuses=("ok",))
    (state / "watch").mkdir()
    (state / "watch" / "github-watch.json").write_text(json.dumps(
        {"status": "gecikme", "stale": ["Server sync"], "kicked": [],
         "kick_errors": {"Server sync": "HTTPError: 403"}}))
    bundle = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    status = tmp_path / "server-status.json"
    ss.ingest(bundle, tmp_path / "research.duckdb", status)
    schedule = json.loads(status.read_text())["github_schedule"]
    assert schedule["kick_errors"]["Server sync"] == "HTTPError: 403" and schedule["kicked"] == []


def test_apply_watch_replaces_stale_bundle_before_ingest(tmp_path, capsys):
    """Çekim anındaki saatlik dosya, 4 saatlik paketteki kopyadan yeniyse github_schedule onu kullanır."""
    pytest.importorskip("duckdb")
    state = make_state(tmp_path, statuses=("ok",))
    bundle_path = tmp_path / "b.json"
    bundle = ss.export(state, bundle_path, code_version="abc1234")
    assert bundle["github_watch"] is None
    bundle["github_watch"] = {"status": "ok", "checked_at": "20261208T000000Z", "kicked": [], "kick_errors": {}}
    bundle_path.write_text(json.dumps(bundle))
    live = {"status": "gecikme", "checked_at": "20261208T154100Z", "kicked": ["Server sync"],
            "kick_errors": {"Server sync": "HTTPError: 403"}, "stale": ["Server sync"]}
    watch = tmp_path / "watch.json"
    watch.write_text(json.dumps(live))
    assert ss.main(["apply-watch", str(bundle_path), str(watch)]) == 0
    assert "HTTPError" not in capsys.readouterr().out
    merged = json.loads(bundle_path.read_text())
    assert merged["github_watch"]["checked_at"] == "20261208T154100Z"
    assert merged["github_watch"]["kicked"] == ["Server sync"]
    assert merged["github_watch"]["kick_errors"]["Server sync"] == "HTTPError: 403"
    assert merged["publish_enabled"] is False
    status = tmp_path / "server-status.json"
    ss.ingest(merged, tmp_path / "research.duckdb", status)
    schedule = json.loads(status.read_text())["github_schedule"]
    assert schedule["checked_at"] == "20261208T154100Z" and schedule["kicked"] == ["Server sync"]
    assert schedule["kick_errors"]["Server sync"] == "HTTPError: 403"


def test_apply_watch_keeps_bundle_when_live_missing_or_older(tmp_path):
    embedded = {"checked_at": "20261208T120000Z", "kicked": ["Health check"], "status": "ok"}
    bundle = {"schema": 1, "github_watch": dict(embedded)}
    ss.apply_watch(bundle, None)
    ss.apply_watch(bundle, {"missing": True})
    older = {"checked_at": "20261208T040000Z", "kicked": [], "kick_errors": {"Server sync": "HTTPError: 401"}}
    ss.apply_watch(bundle, older)
    assert bundle["github_watch"] == embedded
    same = {"checked_at": "20261208T120000Z", "kicked": ["Server sync"], "kick_errors": {}}
    ss.apply_watch(bundle, same)
    assert bundle["github_watch"]["kicked"] == ["Server sync"]
    path = tmp_path / "b.json"
    path.write_text(json.dumps({"github_watch": embedded, "publish_enabled": False}))
    assert ss.main(["apply-watch", str(path), str(tmp_path / "yok.json")]) == 0
    assert json.loads(path.read_text())["github_watch"]["kicked"] == ["Health check"]
    missing = tmp_path / "missing.json"
    missing.write_text('{"missing": true}')
    (tmp_path / "live.json").write_text(json.dumps({"checked_at": "20261208T180000Z", "kicked": ["Server sync"],
                                                    "kick_errors": {"Health check": "HTTPError: 403"}}))
    assert ss.main(["apply-watch", str(missing), str(tmp_path / "live.json")]) == 0
    assert json.loads(missing.read_text()) == {"missing": True}


def test_validate_rejects_bad_bundles():
    for bad in ({"schema": 2, "runs": []}, {"schema": 1, "runs": [{"ts": "dün", "status": "ok"}]},
                {"schema": 1, "runs": [{"ts": "20261207T120000Z", "status": "ok", "turkey_search": {"items": [
                    {"gap_id": GAP, "results": [{"url": "javascript:x"}]}]}}]}):
        with pytest.raises(ValueError):
            ss.validate(bad)


def test_ingest_idempotent_and_attach(tmp_path):
    pytest.importorskip("duckdb")
    state = make_state(tmp_path)
    bundle = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    archive, status = tmp_path / "research.duckdb", tmp_path / "server-status.json"
    first = ss.ingest(bundle, archive, status)
    assert (first["new_runs"], first["new_candidates"]) == (2, 2)
    again = ss.ingest(bundle, archive, status)  # aynı paket ikinci kez: çoğalma yok
    assert (again["new_runs"], again["new_candidates"], again["server_runs"], again["turkey_candidates"]) == (0, 0, 2, 2)
    st = json.loads(status.read_text())
    assert st["latest_run"]["status"] == "degraded" and st["recent_statuses"] == ["ok", "degraded"]
    assert "github_schedule" in st  # bekçi sonucu (bu pakette yok: None)
    out = tmp_path / "out"
    out.mkdir()
    (out / "gaps-report.json").write_text(json.dumps({"gaps": [{"id": GAP, "status": "open"}, {"id": "x" * 16, "status": "open"}]}))
    assert ss.attach(out, archive) == 1
    gaps = json.loads((out / "gaps-report.json").read_text())["gaps"]
    assert len(gaps[0]["possible_turkey_counterparts"]) == 2 and "kanıtı değildir" in gaps[0]["possible_turkey_counterparts_note"]
    assert "possible_turkey_counterparts" not in gaps[1] and "evidence" not in gaps[0]  # kanıta eklenmez
