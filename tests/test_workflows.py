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


def test_tam_test_ayri_iste_ve_arsiv_yazimi_onu_bekler():
    """Testler okumanın süresini yemez; test geçmeden ya da okuma bitmeden arşive yazılmaz."""
    isler = WF["jobs"]
    tam = [ad for ad, i in isler.items() for s in i["steps"] if s.get("run", "").strip() == "python -m pytest -q"]
    assert tam == ["kod-testi"]
    assert set(isler["persist-memory"]["needs"]) == {"intake", "kod-testi"}
    assert not any(k in isler["persist-memory"]["if"] for k in ("always()", "failure()", "cancelled()"))
    assert not any(s.get("continue-on-error") for s in isler["kod-testi"]["steps"]) and not isler["kod-testi"].get("continue-on-error")
    assert "needs.gate.outputs.run == 'true'" in isler["kod-testi"]["if"] and isler["kod-testi"]["permissions"] == {"contents": "read"}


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
    i = wf.index("incoming=Path('incoming/research.duckdb')")
    blok = wf[wf.rfind("python - <<'PY'", 0, i):]
    blok = blok[blok.index("\n") + 1:blok.index("\n          PY")]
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
    (tmp_path / "merge.py").write_text(textwrap.dedent(blok))
    r = subprocess.run([sys.executable, "merge.py"], cwd=tmp_path, capture_output=True, text=True,
                       env={**__import__("os").environ, "PYTHONPATH": str(root)})
    assert r.returncode == 0, r.stderr
    c = duckdb.connect(str(tmp_path / "memory-data/archive/research.duckdb"), read_only=True)
    ortam = {(n, o): (d, b) for n, o, _, d, b, *_ in c.execute("SELECT * FROM kaynak_ortam_basari").fetchall()}
    assert ortam[("TMO", "sunucu")] == (5, 0)  # sunucu satırı korunur
    assert ortam[("TÜİK", "github")] == (2, 1)  # GitHub satırı güncel haliyle geçer
    assert c.execute("SELECT feed_url, fail_streak FROM erisim_hafizasi").fetchall() == [("u2", 2)]


def test_birlestirme_boyut_denetiminden_once_sikistirir():
    """persist-memory: eşiği aşan hazine 90 MB denetiminden ÖNCE sıkıştırılır; hata denetimi atlatmaz."""
    wf = (Path(__file__).resolve().parents[1] / ".github/workflows/source-intake.yml").read_text(encoding="utf-8")
    i_sik = wf.index("shrink_if_large(dest)")
    # PR-1: 90 MB sınırı çalışma kopyasında değil, eski dosya geri alındıktan sonra data-kapisi'nda uygulanır.
    i_den = wf.index("app.hazine_store data-kapisi memory-data/archive --parquet-zorunlu research")
    assert i_sik < i_den
    assert wf.index("app.hazine_store eski-yerinde memory-data/archive --ad research") < i_den


def test_birlestirme_sikistirma_kayit_korur_ve_tekrar_calismada_degismez(tmp_path):
    """persist-memory birleştirmesi (iş akışındaki kodun kendisi), sıkıştırma eşiği 0'a indirilerek çalıştırılır:
    mevcut kayıtlar kaybolmaz ve içerikleri değişmez (aynı anahtarlı çelişen kayıt eskiyi ezmez), yeni kayıt eklenir,
    sıkıştırılan arşiv yeniden açılır, kısıtlar ve satır sayıları korunur; ikinci çalıştırma içeriği birebir aynı bırakır."""
    import subprocess
    import sys
    import textwrap

    import duckdb

    root = Path(__file__).resolve().parents[1]
    wf = (root / ".github/workflows/source-intake.yml").read_text(encoding="utf-8")
    i = wf.index("incoming=Path('incoming/research.duckdb')")
    blok = wf[wf.rfind("python - <<'PY'", 0, i):]
    blok = textwrap.dedent(blok[blok.index("\n") + 1:blok.index("\n          PY")])
    # Yalnız eşik değişir (küçük deneme dosyası da sıkıştırılsın); birleştirme ve denetim kodu iş akışındakiyle aynı.
    on = "import functools\nfrom app import consistency\nconsistency.shrink_if_large = functools.partial(consistency.shrink_if_large, limit=0)\n"
    (tmp_path / "merge.py").write_text(on + blok)
    (tmp_path / "incoming").mkdir()
    (tmp_path / "memory-data/archive").mkdir(parents=True)
    iv = "CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE, PRIMARY KEY(identity,digest))"
    isg = "CREATE TABLE intake_sightings (identity VARCHAR, digest VARCHAR, observed DATE, PRIMARY KEY(identity,digest,observed))"
    hedef = tmp_path / "memory-data/archive/research.duckdb"
    c = duckdb.connect(str(hedef))
    c.execute(iv); c.execute(isg)
    for n in range(300):  # sıkıştırmanın gerçekten bir şey yeniden yazması için yeterli satır
        c.execute("INSERT INTO intake_versions VALUES (?, 'd1', ?, '2026-12-01')", [f"k{n}", '{"title": "eski"}'])
        c.execute("INSERT INTO intake_sightings VALUES (?, 'd1', '2026-12-01')", [f"k{n}"])
    c.close()
    c = duckdb.connect(str(tmp_path / "incoming/research.duckdb"))
    c.execute(iv); c.execute(isg)
    c.execute("INSERT INTO intake_versions VALUES ('k0', 'd1', '{\"title\": \"CELISKILI\"}', '2026-12-16')")  # aynı anahtar
    c.execute("INSERT INTO intake_versions VALUES ('k0', 'd2', '{\"title\": \"yeni surum\"}', '2026-12-16')")  # yeni sürüm
    c.execute("INSERT INTO intake_versions VALUES ('yeni', 'd1', '{\"title\": \"yeni konu\"}', '2026-12-16')")
    c.execute("INSERT INTO intake_sightings VALUES ('k0', 'd2', '2026-12-16')")
    c.close()

    def oku():
        d = duckdb.connect(str(hedef), read_only=True)
        try:
            return ({t: sorted(d.execute(f"SELECT * FROM {t}").fetchall(), key=str) for t in ("intake_versions", "intake_sightings")},
                    sorted(d.execute("SELECT table_name, constraint_type, constraint_column_names FROM duckdb_constraints() "
                                     "WHERE constraint_type IN ('PRIMARY KEY','UNIQUE')").fetchall(), key=str))
        finally:
            d.close()

    once, kisit_once = oku()
    calis = lambda: subprocess.run([sys.executable, "merge.py"], cwd=tmp_path, capture_output=True, text=True,  # noqa: E731
                                   env={**__import__("os").environ, "PYTHONPATH": str(root)})
    r1 = calis()
    assert r1.returncode == 0, r1.stderr
    assert '"replaced": true' in r1.stdout  # sıkıştırma gerçekten yerine kondu
    bir, kisit_bir = oku()  # yeniden açılır ve okunur
    assert kisit_bir == kisit_once  # birincil anahtar kısıtları korunur
    for t in once:  # mevcut her satır aynı içerikle duruyor
        assert set(once[t]) <= set(bir[t]), t
    eski_k0 = [s for s in bir["intake_versions"] if s[0] == "k0" and s[1] == "d1"]
    assert len(eski_k0) == 1 and "eski" in eski_k0[0][2]  # çelişen kayıt eskiyi ezmedi
    assert len(bir["intake_versions"]) == 302 and len(bir["intake_sightings"]) == 301  # +1 sürüm, +1 konu, +1 görülme
    d = duckdb.connect(str(hedef), read_only=True)
    assert d.execute("SELECT COUNT(*) FROM (SELECT identity, digest FROM intake_versions GROUP BY 1, 2 HAVING COUNT(*) > 1)").fetchone()[0] == 0
    d.close()
    r2 = calis()
    assert r2.returncode == 0, r2.stderr
    iki, kisit_iki = oku()
    assert iki == bir and kisit_iki == kisit_bir  # idempotent: yeni kayıt ya da sürüm yok, içerik birebir aynı
