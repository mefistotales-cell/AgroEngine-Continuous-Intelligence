"""PR #533 bloklayıcı açılış açığı ve küçük bulgu regresyon testleri.

Tüm testler izole tmp_path üzerinde yerel olarak çalışır; canlı ağ, git veya iş akışı çağrısı yapmaz.
"""
import ast
import hashlib
import json
import os
import signal
import subprocess
import sys
import textwrap
from datetime import datetime
from pathlib import Path

import duckdb
import pytest

from app import consistency as c
from app import server_sync

KOK = Path(__file__).resolve().parents[1]
SABIT_ZAMAN = datetime(2026, 12, 20, 12, 0, 0)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _wal(path):
    return Path(str(path) + ".wal")


def _run_py(kod):
    env = {**os.environ, "PYTHONPATH": str(KOK)}
    return subprocess.run(
        [sys.executable, "-c", textwrap.dedent(kod)],
        cwd=str(KOK), env=env, capture_output=True, text=True, timeout=120,
    )


def _dolu_wal_research(path, n=3000):
    r = _run_py(f"""
        import duckdb
        db = duckdb.connect({str(path)!r})
        db.execute("PRAGMA disable_checkpoint_on_shutdown")
        db.execute("SET checkpoint_threshold='1GB'")
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload VARCHAR, "
                   "PRIMARY KEY (kind, key, digest))")
        db.execute("INSERT INTO knowledge_entries SELECT 'research', 'k' || i, 'd' || i, md5(i::VARCHAR) "
                   "FROM range({n}) t(i)")
        db.execute("CHECKPOINT")
        db.execute("INSERT INTO knowledge_entries VALUES ('research', 'walrow', 'dw', 'yalniz-walda')")
        db.close()
    """)
    assert r.returncode == 0, r.stderr
    assert _wal(path).exists() and _wal(path).stat().st_size > 0
    return path


def _sigkill_rewrite_after_replace(a):
    r = _run_py(f"""
        import os, signal
        from pathlib import Path
        from app import consistency as c
        a = Path({str(a)!r})
        gercek = os.replace
        def hook(src, dst):
            res = gercek(src, dst)
            if Path(dst) == a:
                os.kill(os.getpid(), signal.SIGKILL)
            return res
        os.replace = hook
        c._rewrite_database(a)
    """)
    assert r.returncode in (-signal.SIGKILL, 128 + signal.SIGKILL), (r.returncode, r.stdout, r.stderr)


# 1 — Üretim yolu (server_sync.ingest) SIGKILL sonrası ilk açılışta yinelenen kayıt üretmez ------------------
def test_1_server_sync_ingest_after_sigkill_recovers_before_duckdb_and_has_zero_duplicates(tmp_path):
    a = _dolu_wal_research(tmp_path / "research.duckdb", n=3000)
    before_db, before_wal = _sha(a), _sha(_wal(a))

    _sigkill_rewrite_after_replace(a)
    # Kesinti anında yeni DB + eski WAL yan yana duruyor (kurtarma olmadan DuckDB 3002 satır üretirdi)
    assert c._atomic_journal_path(a).exists()
    assert _sha(a) != before_db and _wal(a).exists() and _sha(_wal(a)) == before_wal

    # İlk üretim açılışı: server_sync.ingest doğrudan çağrılır
    bundle = {
        "schema": server_sync.SCHEMA,
        "runs": [{
            "ts": "20261220T120000Z",
            "status": "ok",
        }],
        "paketler": [],
        "tuik": {"observations": []},
    }
    ozet = server_sync.ingest(bundle, a)
    assert ozet["new_runs"] == 1
    assert not c._atomic_journal_path(a).exists()

    # Eski WAL yeni DB'ye uygulanmadı; 3001 tekil satır, 0 yinelenen kayıt!
    with c.open_archive_db(a, read_only=True) as db:
        n_total, n_uniq = db.execute("SELECT count(*), count(DISTINCT key) FROM knowledge_entries").fetchone()
        n_wal = db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'walrow'").fetchone()[0]
    assert n_total == 3001 and n_uniq == 3001 and n_wal == 1


def test_1b_open_archive_db_read_only_after_sigkill_restores_exact_sha256_and_zero_duplicates(tmp_path):
    a = _dolu_wal_research(tmp_path / "research.duckdb", n=3000)
    before_db, before_wal = _sha(a), _sha(_wal(a))
    _sigkill_rewrite_after_replace(a)

    with c.open_archive_db(a, read_only=True) as db:
        n_total, n_uniq = db.execute("SELECT count(*), count(DISTINCT key) FROM knowledge_entries").fetchone()
        n_wal = db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'walrow'").fetchone()[0]
    assert (_sha(a), _sha(_wal(a))) == (before_db, before_wal)
    assert n_total == 3001 and n_uniq == 3001 and n_wal == 1
    assert not c._atomic_journal_path(a).exists()


# 2 — Statik AST denetimi: app/ içinde izinli liste dışında ham duckdb.connect bulunamaz ---------------------
def test_2_static_ast_no_unprotected_duckdb_connect_in_app():
    """app/**/*.py içindeki tüm duckdb.connect çağrıları yalnızca belgeli izinli listede olabilir."""
    izinli_dosyalar = {
        "app/consistency.py",     # open_archive_db / connect_archive_db + iç geçici dosya + shrink_if_large
        "app/memory_restore.py",  # zip'ten çıkan geçici .restore.tmp doğrulaması (canlı arşiv değil)
        "app/sinav_kabul.py",     # korunan dosya (dokunulmaz)
    }
    ihlaller = []
    for fp in sorted((KOK / "app").rglob("*.py")):
        rel = fp.relative_to(KOK).as_posix()
        if rel in izinli_dosyalar:
            continue
        tree = ast.parse(fp.read_text(encoding="utf-8"), filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "connect" and isinstance(node.func.value, ast.Name) and node.func.value.id == "duckdb":
                    # :memory: bağlantılarına izin verilir
                    if node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == ":memory:":
                        continue
                    ihlaller.append(f"{rel}:{node.lineno}")
    assert ihlaller == [], f"Korumasız duckdb.connect çağrıları bulundu: {ihlaller}"


@pytest.mark.parametrize("read_only", [False, True])
def test_2b_open_archive_db_never_calls_duckdb_connect_when_recovery_fails(tmp_path, monkeypatch, read_only):
    a = _dolu_wal_research(tmp_path / "research.duckdb", n=500)
    before_db, before_wal = _sha(a), _sha(_wal(a))
    _sigkill_rewrite_after_replace(a)

    journal = c._atomic_journal_path(a)
    yedekler = sorted(p for p in tmp_path.iterdir() if ".shrink-bak-" in p.name)
    db_bak = [p for p in yedekler if not p.name.endswith(".wal")][0]
    wal_bak = [p for p in yedekler if p.name.endswith(".wal")][0]
    assert (_sha(db_bak), _sha(wal_bak)) == (before_db, before_wal)

    # Canlı DB'yi boz -> kurtarma KRITIK vermeli ve duckdb.connect hiç çağrılmamalı
    a.write_bytes(b"bozuk-canli-dosya")
    connect_cagrildi = []
    monkeypatch.setattr(duckdb, "connect", lambda *x, **k: connect_cagrildi.append((x, k)))

    with pytest.raises(RuntimeError, match="^KRITIK:"):
        with c.open_archive_db(a, read_only=read_only):
            pass
    monkeypatch.undo()
    assert connect_cagrildi == []
    assert journal.exists()
    assert db_bak.exists() and _sha(db_bak) == before_db
    assert wal_bak.exists() and _sha(wal_bak) == before_wal


def test_2c_connect_archive_db_never_calls_duckdb_connect_when_recovery_fails(tmp_path, monkeypatch):
    a = _dolu_wal_research(tmp_path / "research.duckdb", n=500)
    _sigkill_rewrite_after_replace(a)
    c._atomic_journal_path(a).write_text("{bozuk-json", encoding="utf-8")
    connect_cagrildi = []
    monkeypatch.setattr(duckdb, "connect", lambda *x, **k: connect_cagrildi.append(x))
    with pytest.raises(RuntimeError, match="^KRITIK:"):
        c.connect_archive_db(a)
    monkeypatch.undo()
    assert connect_cagrildi == []


# 3 — Küçük bulgu regresyon testleri ------------------------------------------------------------------------
@pytest.mark.parametrize("eksik_alan", ["orig_db_sha256", "orig_wal_sha256", "backup_db", "staged_db"])
def test_3_missing_journal_field_raises_kritik_not_keyerror_and_preserves_backups(tmp_path, eksik_alan):
    a = _dolu_wal_research(tmp_path / "research.duckdb", n=500)
    before_db, before_wal = _sha(a), _sha(_wal(a))
    _sigkill_rewrite_after_replace(a)

    journal = c._atomic_journal_path(a)
    j = json.loads(journal.read_text(encoding="utf-8"))
    del j[eksik_alan]
    journal.write_text(json.dumps(j), encoding="utf-8")

    yedekler = sorted(p for p in tmp_path.iterdir() if ".shrink-bak-" in p.name)
    db_bak = [p for p in yedekler if not p.name.endswith(".wal")][0]
    wal_bak = [p for p in yedekler if p.name.endswith(".wal")][0]

    with pytest.raises(RuntimeError, match="^KRITIK:"):
        c.recover_pending_atomic_replace(a)

    assert journal.exists()
    assert db_bak.exists() and _sha(db_bak) == before_db
    assert wal_bak.exists() and _sha(wal_bak) == before_wal


def test_4_first_create_detects_external_wal_before_os_replace_and_preserves_it(tmp_path, monkeypatch):
    a = tmp_path / "consistency.duckdb"
    wal = _wal(a)
    assert not a.exists() and not wal.exists()

    gercek_verify = c._verify_written_store
    dis = {}

    def spy_verify(*args, **kwargs):
        r = gercek_verify(*args, **kwargs)
        if not dis:
            dis["w"] = 1
            wal.write_bytes(b"disaridan-beliren-wal")
        return r

    monkeypatch.setattr(c, "_verify_written_store", spy_verify)
    rows = [{
        "key": "k0", "source": "TÜİK MEDAS", "province": "Adana", "product_code": "01",
        "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
        "unit": "Ton", "value": "100", "status": c.OK, "tests": ["türetme"], "reason": "", "file_sha": "abc",
    }]
    with pytest.raises(RuntimeError, match="canli_wal_sonradan_belirdi"):
        c.write_store(a, rows, now=SABIT_ZAMAN)
    monkeypatch.undo()
    assert not a.exists()
    assert wal.exists() and wal.read_bytes() == b"disaridan-beliren-wal"
    assert not c._atomic_journal_path(a).exists()


@pytest.mark.parametrize("nokta", ["before_replace", "after_replace"])
def test_5_write_store_first_create_sigkill_recovery(tmp_path, nokta):
    a = tmp_path / "consistency.duckdb"
    assert not a.exists()
    r = _run_py(f"""
        import os, signal
        from datetime import datetime
        from pathlib import Path
        from app import consistency as c
        a = Path({str(a)!r})
        gercek = os.replace
        nokta = {nokta!r}
        def hook(src, dst):
            if Path(dst) == a and nokta == "before_replace":
                os.kill(os.getpid(), signal.SIGKILL)
            res = gercek(src, dst)
            if Path(dst) == a and nokta == "after_replace":
                os.kill(os.getpid(), signal.SIGKILL)
            return res
        os.replace = hook
        rows = [{{
            "key": "k0", "source": "TÜİK MEDAS", "province": "Adana", "product_code": "01",
            "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
            "unit": "Ton", "value": "100", "status": c.OK, "tests": ["türetme"], "reason": "", "file_sha": "abc",
        }}]
        c.write_store(a, rows, now=datetime(2026, 12, 20, 12, 0, 0))
    """)
    assert r.returncode in (-signal.SIGKILL, 128 + signal.SIGKILL)
    assert c._atomic_journal_path(a).exists()

    rec = c.recover_pending_atomic_replace(a)
    assert rec["found"] is True
    assert not c._atomic_journal_path(a).exists()
    if nokta == "before_replace":
        assert rec["action"] == "cleaned_pre_replace"
        assert not a.exists()
        assert sorted(p.name for p in tmp_path.iterdir()) == []
    else:
        assert rec["action"] == "finalized_post_wal_cleanup"
        assert a.exists() and not _wal(a).exists()
        with c.open_archive_db(a, read_only=True) as db:
            assert db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0] == 1
        assert sorted(p.name for p in tmp_path.iterdir()) == ["consistency.duckdb"]


def test_6_gitignore_covers_journal_and_shrink_backups():
    satirlar = set((KOK / ".gitignore").read_text(encoding="utf-8").splitlines())
    assert "*.atomic-replace.journal.json" in satirlar
    assert "*.atomic-replace.journal.json.*.tmp" in satirlar
    assert "*.shrink-bak-*" in satirlar

