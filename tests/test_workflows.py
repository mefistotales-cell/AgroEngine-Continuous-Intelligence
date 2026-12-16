"""source-intake.yml: PR kontrolünde canlı ağ okuması yapılmaz; main push'u yalnız kaynak okumayı etkileyen dosyalarla tetiklenir."""
from pathlib import Path

import yaml

WF = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/source-intake.yml").read_text(encoding="utf-8"))
ON = WF.get("on", WF.get(True))
PR_GUARD = "github.event_name != 'pull_request'"


def _live(step):
    run = step.get("run", "")
    uses = step.get("uses", "")
    return ("curl" in run or "python -m app." in run
            or "upload-artifact" in uses or (uses.startswith("actions/checkout") and step.get("with", {}).get("ref") == "data"))


def test_live_network_steps_guarded_on_pull_request():
    steps = WF["jobs"]["intake"]["steps"]
    live = [s for s in steps if _live(s)]
    assert len(live) >= 10
    for s in live:
        assert PR_GUARD in s.get("if", ""), s
    fast = [s for s in steps if s.get("if") == "github.event_name == 'pull_request'"]
    assert len(fast) == 1 and "tests/test_category_classifier.py" in fast[0]["run"] and "curl" not in fast[0]["run"]


def test_required_check_name_unchanged():
    assert "intake" in WF["jobs"]


def test_push_paths_only_source_reading():
    paths = ON["push"]["paths"]
    for bad in ("docs", "README", "server_sync.py", "github_watch.py", "sample_audit.py", "knowledge_entries.json"):
        assert not any(bad in p for p in paths), bad
    for need in ("app/source_intake.py", "app/content_intake.py", "app/category_map.py", "config/global_sources.json",
                 ".github/workflows/source-intake.yml"):
        assert need in paths


def test_running_intake_never_cancelled():
    assert WF["concurrency"]["cancel-in-progress"] is False


def test_arsiv_birlestirme_erisim_ve_ortam_hafizasini_tasir(tmp_path):
    """Kalıcı arşive: erisim_hafizasi en son haliyle, kaynak_ortam_basari yalnız ortam='github' satırlarıyla geçer;
    sunucu satırı (server-sync.yml yazar) gelen eski kopyayla ezilmez."""
    import subprocess
    import sys
    import textwrap

    import duckdb

    from app.erisim_onarim import DDL
    from app.toplama_paketi import ORTAM_DDL
    root = Path(__file__).resolve().parents[1]
    wf = (root / ".github/workflows/source-intake.yml").read_text(encoding="utf-8")
    # persist-memory ve kuru çalışma aynı birleştirme betiğini çağırır (kopya mantık yok).
    assert wf.count("scripts/hafiza_birlestir.py incoming/research.duckdb memory-data/archive/research.duckdb") == 1
    for betik in ("kuru_hafiza.sh", "hafiza_yazim_testi.sh"):
        assert "hafiza_birlestir.py" in (root / "scripts" / betik).read_text(encoding="utf-8")
    (tmp_path / "incoming").mkdir()
    (tmp_path / "memory-data/archive").mkdir(parents=True)
    iv = "CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE, PRIMARY KEY(identity,digest))"
    isg = "CREATE TABLE intake_sightings (identity VARCHAR, digest VARCHAR, observed DATE, PRIMARY KEY(identity,digest,observed))"
    for yol, satirlar in (
        ("memory-data/archive/research.duckdb",
         ["INSERT INTO kaynak_ortam_basari VALUES ('TMO','sunucu','2026-12-13',5,0,'no_feed','x')",
          "INSERT INTO kaynak_ortam_basari VALUES ('TÜİK','github','2026-12-13',1,0,'eski',NULL)",
          "INSERT INTO erisim_hafizasi VALUES ('TMO','u1','h','rss',NULL,NULL,0,1,'e',NULL)"]),
        ("incoming/research.duckdb",
         ["INSERT INTO kaynak_ortam_basari VALUES ('TMO','sunucu','2026-12-13',1,0,'eski kopya','old')",
          "INSERT INTO kaynak_ortam_basari VALUES ('TÜİK','github','2026-12-13',2,1,NULL,'20261213T060000Z')",
          "INSERT INTO erisim_hafizasi VALUES ('TMO','u2','h','liste',NULL,NULL,0,2,'e2',NULL)"])):
        c = duckdb.connect(str(tmp_path / yol))
        for s in (iv, isg, ORTAM_DDL, DDL, *satirlar):
            c.execute(s)
        c.close()
    r = subprocess.run([sys.executable, str(root / "scripts/hafiza_birlestir.py")], cwd=tmp_path, capture_output=True, text=True,
                       env={**__import__("os").environ, "PYTHONPATH": str(root)})
    assert r.returncode == 0, r.stderr
    c = duckdb.connect(str(tmp_path / "memory-data/archive/research.duckdb"), read_only=True)
    ortam = {(n, o): (d, b) for n, o, _, d, b, *_ in c.execute("SELECT * FROM kaynak_ortam_basari").fetchall()}
    assert ortam[("TMO", "sunucu")] == (5, 0)  # sunucu satırı korunur
    assert ortam[("TÜİK", "github")] == (2, 1)  # GitHub satırı güncel haliyle geçer
    assert c.execute("SELECT feed_url, fail_streak FROM erisim_hafizasi").fetchall() == [("u2", 2)]


def test_kuru_calisma_model_anahtari_vermez_ve_yazmaz():
    girdiler = WF[True]["workflow_dispatch"]["inputs"] if True in WF else WF["on"]["workflow_dispatch"]["inputs"]
    assert girdiler["kuru_calisma"]["default"] is False
    adimlar = WF["jobs"]["intake"]["steps"]
    anahtarlar = {k: v for a in adimlar for k, v in (a.get("env") or {}).items() if k.endswith("_API_KEY")}
    assert len(anahtarlar) == 8
    assert all("!inputs.kuru_calisma" in v for v in anahtarlar.values())
    assert "!inputs.kuru_calisma" in WF["jobs"]["persist-memory"]["if"]
    assert WF["jobs"]["intake"]["permissions"]["contents"] == "read"


def test_yazim_testi_yalniz_test_dalina_yazar():
    """Kontrollü yazım testi: push hedefi sabit test dalı; data ve main'e push yok; main'de çalışmaz."""
    root = Path(__file__).resolve().parents[1]
    betik = (root / "scripts/hafiza_yazim_testi.sh").read_text(encoding="utf-8")
    assert "HEDEF=refs/heads/test/hafiza-yazim" in betik
    pushlar = [l for l in betik.splitlines() if "git push" in l and not l.lstrip().startswith("#")]
    assert pushlar and all("$HEDEF" in l for l in pushlar)
    # Eşzamanlı ya da sunucuda geç tamamlanan push ezilmez: her push kiralıdır, kör zorlama (+HEAD) yoktur.
    assert all("--force-with-lease=" in l for l in pushlar) and not any("+HEAD" in l for l in pushlar)
    assert "refs/heads/data" not in " ".join(pushlar) and "refs/heads/main" not in " ".join(pushlar)
    job = WF["jobs"]["hafiza-yazim-testi"]
    assert "github.ref != 'refs/heads/main'" in job["if"] and "inputs.yazim_testi_kosu != ''" in job["if"]
    assert job["concurrency"]["group"] == "hafiza-yazim-testi" and job["concurrency"]["cancel-in-progress"] is False
    kuru = WF["jobs"]["persist-memory-kuru"]
    assert kuru["permissions"]["contents"] == "read"
    assert all(s.get("with", {}).get("persist-credentials") is False for s in kuru["steps"] if "checkout" in s.get("uses", ""))
