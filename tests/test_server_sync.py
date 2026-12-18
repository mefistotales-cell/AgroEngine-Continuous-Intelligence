import json
import subprocess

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


def test_export_recovers_science_without_source_intake(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app import knowledge

    state = make_state(tmp_path)
    for ts in ("20261207T120000Z", "20261208T120000Z"):
        run = state / "runs" / ts
        duckdb.connect(str(run / "baseline.duckdb")).close()
        candidate = knowledge.entry("research", "agris:" + ts, {
            "title": "Irrigation", "subjects": ["sulama"], "finding": "Künye", "location": "belirtilmedi",
            "design": "künye", "verification": "aday",
        }, ["https://agris.fao.org/"], "science")
        knowledge.store(run / "pilot-output" / "research.duckdb", [candidate], "2026-12-07")

    bundle = ss.export(state, tmp_path / "bundle.json", code_version="abc1234")
    assert [p["kaynak"] for p in bundle["paketler"]] == [
        "tablo:knowledge_entries@20261207T120000Z#0", "tablo:knowledge_entries@20261208T120000Z#0",
    ]
    archive = tmp_path / "research.duckdb"
    status = tmp_path / "server-status.json"
    ss.ingest(bundle, archive, status)
    persisted = json.loads(status.read_text())
    assert persisted["server_package_summary"]["tables"]["knowledge_entries"]["yeni"] == 2
    assert persisted["server_outbox"]["gonderilen"] == 2
    assert ss.ingest_packages(bundle["paketler"], archive)["duplicate"] == 2


def test_export_prefers_code_version_file(tmp_path, monkeypatch):
    """Deploy'un yazdığı tam commit git'ten önce gelir; git hiç çağrılmaz."""
    state = make_state(tmp_path, statuses=("ok",))
    version = tmp_path / "CODE_VERSION"
    full = "0123456789abcdef0123456789abcdef01234567"
    version.write_text(full + "\n")

    def fail(*_a, **_k):
        raise AssertionError("dosya varken git çağrılmamalı")

    monkeypatch.setattr(ss.subprocess, "run", fail)
    b = ss.export(state, tmp_path / "e.json", version_file=version, app_dir=tmp_path)
    assert b["code_version"] == full and "code_version_error" not in b


def test_export_falls_back_to_git(tmp_path, monkeypatch):
    """Dosya yoksa ya da commit değilse git --short HEAD kullanılır."""
    state = make_state(tmp_path, statuses=("ok",))
    bogus = tmp_path / "CODE_VERSION"
    bogus.write_text("null\n")

    def fake_run(cmd, **_kwargs):
        assert cmd[0] == "git" and "rev-parse" in cmd and "--short" in cmd and "HEAD" in cmd
        return subprocess.CompletedProcess(cmd, 0, stdout="abc1234\n", stderr="")

    monkeypatch.setattr(ss.subprocess, "run", fake_run)
    b = ss.export(state, tmp_path / "e.json", version_file=bogus, app_dir="/opt/agroengine/app")
    assert b["code_version"] == "abc1234" and "code_version_error" not in b
    missing = tmp_path / "yok"
    b2 = ss.export(state, tmp_path / "e2.json", version_file=missing, app_dir="/opt/agroengine/app")
    assert b2["code_version"] == "abc1234"


def test_export_records_git_error_without_secrets(tmp_path, monkeypatch):
    """Dosya ve git ikisi de olmazsa hata kayda geçer; belirteç yazılmaz."""
    pytest.importorskip("duckdb")
    state = make_state(tmp_path, statuses=("ok",))

    def fake_run(cmd, **_kwargs):
        err = ("fatal: detected dubious ownership in repository at '/opt/agroengine/app' "
               "ghp_0123456789abcdefghijklmnop\n")
        return subprocess.CompletedProcess(cmd, 128, stdout="", stderr=err)

    monkeypatch.setattr(ss.subprocess, "run", fake_run)
    b = ss.export(state, tmp_path / "e.json", version_file=tmp_path / "yok", app_dir=tmp_path)
    assert b["code_version"] is None and "dubious ownership" in b["code_version_error"]
    assert "ghp_" not in b["code_version_error"] and "0123456789" not in b["code_version_error"]
    status = tmp_path / "server-status.json"
    ss.ingest(b, tmp_path / "research.duckdb", status)
    st = json.loads(status.read_text())
    assert st["code_version"] is None and st["code_version_error"] == b["code_version_error"]
    assert set(st["kaynak_yonlendirme"]) == {"uretildi", "kaynaklar", "sunucuda", "ilke"}
    assert st["sunucu_adaylari"]["adaylar"] == []
    assert st["server_package_summary"]["errors"] == []
    assert "ghp_" not in status.read_text()

    def missing_git(*_a, **_k):
        raise FileNotFoundError("git")

    monkeypatch.setattr(ss.subprocess, "run", missing_git)
    version, err = ss.resolve_code_version(tmp_path / "yok", tmp_path)
    assert version is None and err.startswith("FileNotFoundError") and "ghp_" not in err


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


def test_engine_stats_travel_to_archive_and_status(tmp_path):
    """Motor başına arama ölçümü paketle hazineye (search_engine_runs) ve server-status.json'a geçer; tekrar gelirse çoğalmaz."""
    duckdb = pytest.importorskip("duckdb")
    state = make_state(tmp_path, statuses=("ok",))
    f = next(state.glob("runs/*/pilot-output/turkey-search.json"))
    d = json.loads(f.read_text())
    d["engines"] = {"duckduckgo": {"sorgu": 4, "sorgu_yaniti": 3, "sonuc": 11, "cevapsiz": 1, "nedenler": {"timeout": 1},
                                   "basari_orani": 0.75},
                    "google": {"sorgu": 4, "sorgu_yaniti": 0, "sonuc": 0, "cevapsiz": 4, "nedenler": {"CAPTCHA": 4}}}
    d["fallback_used"] = 2
    f.write_text(json.dumps(d))
    bundle = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    status, db = tmp_path / "server-status.json", tmp_path / "research.duckdb"
    ss.ingest(bundle, db, status)
    ss.ingest(bundle, db, status)
    with duckdb.connect(str(db), read_only=True) as c:
        rows = c.execute("SELECT engine, queries, answered, results, unresponsive, reasons FROM search_engine_runs ORDER BY 1").fetchall()
    assert [r[:5] for r in rows] == [("duckduckgo", 4, 3, 11, 1), ("google", 4, 0, 0, 4)]
    assert json.loads(rows[1][5]) == {"CAPTCHA": 4}
    assert json.loads(status.read_text())["search_engines"]["google"]["cevapsiz"] == 4


def test_validate_rejects_bad_engine_stats(tmp_path):
    state = make_state(tmp_path, statuses=("ok",))
    bundle = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    bundle["runs"][0]["turkey_search"]["engines"] = {"Kötü; DROP": {"sorgu": 1, "sorgu_yaniti": 0, "sonuc": 0, "cevapsiz": 0}}
    with pytest.raises(ValueError):
        ss.validate(bundle)
    bundle["runs"][0]["turkey_search"]["engines"] = {"bing": {"sorgu": -1, "sorgu_yaniti": 0, "sonuc": 0, "cevapsiz": 0}}
    with pytest.raises(ValueError):
        ss.validate(bundle)


def test_world_candidates_stored_separately_without_duplicates(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    state = make_state(tmp_path, statuses=("ok",))
    f = next(state.glob("runs/*/pilot-output/turkey-search.json"))
    d = json.loads(f.read_text())
    d["world"] = [{"gap_id": GAP, "lang": "es", "query": "tomate robotic", "path": "ilk",
                   "results": [{"url": "https://hortoinfo.es/a", "domain": "hortoinfo.es", "title": "t", "country_tld": "es",
                                "snippet": "kırpılır", "engines": ["brave"]}]}]
    f.write_text(json.dumps(d))
    bundle = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    db = tmp_path / "research.duckdb"
    ss.ingest(bundle, db)
    s = ss.ingest(bundle, db)
    assert s["new_world_candidates"] == 0 and s["world_candidates"] == 1 and s["turkey_candidates"] == 1
    with duckdb.connect(str(db), read_only=True) as c:
        assert c.execute("SELECT lang, country_tld, query FROM world_candidates").fetchall() == [("es", "es", "tomate robotic")]
    bundle["runs"][0]["turkey_search"]["world"][0]["lang"] = "xx"
    with pytest.raises(ValueError):
        ss.validate(bundle)



def test_ingest_esigi_asan_hazineyi_sikistirir(tmp_path, monkeypatch):
    """16 Aralık 2026 eşitleme hatası: paket birleştirmesi dosyayı büyütür; ingest sonunda eşiği aşan hazine
    içerik ve kısıtlar korunarak yeniden yazılır, boyut denetimi sıkıştırılmış dosyayı görür."""
    from app import consistency
    gercek = consistency.shrink_if_large
    cagri = []

    def kayitli(archive, limit=consistency.SHRINK_AT):
        cagri.append(str(archive))
        return gercek(archive, limit=0)
    monkeypatch.setattr(consistency, "shrink_if_large", kayitli)
    archive, status = tmp_path / "research.duckdb", tmp_path / "server-status.json"
    bundle = ss.export(make_state(tmp_path), tmp_path / "bundle.json", code_version="abc")
    s = ss.ingest(bundle, archive, status)
    assert cagri == [str(archive)]
    assert s["archive_shrink"] and s["archive_shrink"]["after"] <= s["archive_shrink"]["before"]
    assert s["archive_bytes"] == archive.stat().st_size
    parmak = consistency._fingerprint(archive)
    ss.ingest(bundle, archive, status)  # ikinci kez: çoğalma yok, içerik aynı
    assert consistency._fingerprint(archive) == parmak


def test_ingest_sikistirma_hatasi_esitlemeyi_durdurmaz(tmp_path, monkeypatch):
    from app import consistency

    def bozuk(archive, limit=0):
        raise RuntimeError("deneme")
    monkeypatch.setattr(consistency, "shrink_if_large", bozuk)
    bundle = ss.export(make_state(tmp_path), tmp_path / "bundle.json", code_version="abc")
    s = ss.ingest(bundle, tmp_path / "research.duckdb", tmp_path / "server-status.json")
    assert s["archive_shrink"]["hata"].startswith("RuntimeError") and s["server_runs"] == 2
