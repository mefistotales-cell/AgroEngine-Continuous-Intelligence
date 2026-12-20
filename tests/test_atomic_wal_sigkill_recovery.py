"""Gerçek alt süreç SIGKILL kesintileri, kalıcı journal, fsync bariyerleri ve kurtarma testleri.

Tüm testler izole tmp_path üzerinde yerel olarak çalışır; canlı ağ, git veya iş akışı çağrısı yapmaz.
Her SIGKILL senaryosu gerçek os.kill(os.getpid(), signal.SIGKILL) ile alt süreci sert biçimde sonlandırır.
"""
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

KOK = Path(__file__).resolve().parents[1]
KINDS = ["rewrite", "write_store"]
SABIT_ZAMAN = datetime(2026, 12, 20, 12, 0, 0)


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _wal(path):
    return Path(str(path) + ".wal")


def _pair(path):
    wal = _wal(path)
    return _sha(path), (_sha(wal) if wal.exists() else None)


def _artiklar(d, izinli):
    return sorted(p.name for p in Path(d).iterdir() if p.name not in izinli)


def _yedekler(d):
    return sorted(p for p in Path(d).iterdir() if ".shrink-bak-" in p.name)


def _calistir_py(kod):
    env = {**os.environ, "PYTHONPATH": str(KOK)}
    return subprocess.run(
        [sys.executable, "-c", textwrap.dedent(kod)],
        cwd=str(KOK), env=env, capture_output=True, text=True, timeout=120,
    )


def _satirlar(n=6):
    out = []
    for i in range(n):
        out.append({
            "key": f"k{i}", "source": "TÜİK MEDAS", "province": "Adana", "product_code": "01",
            "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
            "unit": "Ton", "value": str(100 + i), "status": c.OK if i % 2 == 0 else c.FAILED,
            "tests": ["türetme"], "reason": "" if i % 2 == 0 else "fark", "file_sha": "abc",
        })
    out.append({
        "key": "u1", "source": "TÜİK MEDAS", "province": "Mersin", "product_code": "01",
        "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
        "unit": "Ton", "value": "5", "status": c.UNTESTED, "tests": [], "reason": "kaynak yok",
    })
    return out


def _dolu_wal_hazirla(kind, d):
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    if kind == "rewrite":
        a = d / "research.duckdb"
        r = _calistir_py(f"""
            import duckdb
            db = duckdb.connect({str(a)!r})
            db.execute("PRAGMA disable_checkpoint_on_shutdown")
            db.execute("SET checkpoint_threshold='1GB'")
            db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload VARCHAR, "
                       "PRIMARY KEY (kind, key, digest))")
            db.execute("INSERT INTO knowledge_entries SELECT 'research', 'k' || i, 'd' || i, md5(i::VARCHAR) "
                       "FROM range(3000) t(i)")
            db.execute("CHECKPOINT")
            db.execute("INSERT INTO knowledge_entries VALUES ('research', 'walrow', 'dw', 'yalniz-walda')")
            db.close()
        """)
        assert r.returncode == 0, r.stderr
        assert _wal(a).exists() and _wal(a).stat().st_size > 0
        return a
    a = d / "consistency.duckdb"
    c.write_store(a, _satirlar(6), now=SABIT_ZAMAN)
    assert not _wal(a).exists()
    r = _calistir_py(f"""
        import duckdb
        db = duckdb.connect({str(a)!r})
        db.execute("PRAGMA disable_checkpoint_on_shutdown")
        db.execute("SET checkpoint_threshold='1GB'")
        db.execute("INSERT INTO consistency_untested_reasons VALUES ('yalniz-walda', 7)")
        db.close()
    """)
    assert r.returncode == 0, r.stderr
    assert _wal(a).exists() and _wal(a).stat().st_size > 0
    return a


def _tekil_satir_dogrula(kind, path, *, beklenen_durum="orig"):
    """DuckDB'yi salt-okunur açar; yinelenen PK/satır olmadığını ve beklenen kayıtların tam olduğunu doğrular."""
    with duckdb.connect(str(path), read_only=True) as db:
        if kind == "rewrite":
            n_total, n_uniq = db.execute("SELECT count(*), count(DISTINCT key) FROM knowledge_entries").fetchone()
            n_wal = db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'walrow'").fetchone()[0]
            assert n_total == 3001 and n_uniq == 3001 and n_wal == 1
        else:
            n_total, n_uniq = db.execute("SELECT count(*), count(DISTINCT key) FROM consistency_checks").fetchone()
            assert n_total == n_uniq
            n_wal = db.execute(
                "SELECT count(*) FROM consistency_untested_reasons WHERE reason = 'yalniz-walda'"
            ).fetchone()[0]
            if beklenen_durum == "orig":
                assert n_total == 6 and n_wal == 1
            else:
                assert n_total == 4 and n_wal == 0


def _sigkill_senaryo_calistir(kind, a, nokta):
    """Alt süreçte belirlenen noktada gerçek SIGKILL gönderir ve exit code -9 / 137 olduğunu doğrular."""
    islem_kodu = (
        f"c._rewrite_database({str(a)!r})"
        if kind == "rewrite"
        else f"""
        from datetime import datetime
        rows = [
            {{"key": f"k{{i}}", "source": "TÜİK MEDAS", "province": "Adana", "product_code": "01",
              "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
              "unit": "Ton", "value": str(100 + i), "status": c.OK if i % 2 == 0 else c.FAILED,
              "tests": ["türetme"], "reason": "" if i % 2 == 0 else "fark", "file_sha": "abc"}}
            for i in range(4)
        ] + [
            {{"key": "u1", "source": "TÜİK MEDAS", "province": "Mersin", "product_code": "01",
              "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
              "unit": "Ton", "value": "5", "status": c.UNTESTED, "tests": [], "reason": "kaynak yok"}}
        ]
        c.write_store({str(a)!r}, rows, now=datetime(2026, 12, 20, 12, 0, 0))
        """
    )
    kod = f"""
import os, signal
from pathlib import Path
from app import consistency as c

a = Path({str(a)!r})
nokta = {nokta!r}
gercek_replace = os.replace
gercek_drop = c._drop_wal
gercek_write_json = c._atomic_write_json
gercek_restore = c._restore_from_backup

if nokta == "before_replace":
    def hook(src, dst):
        if Path(dst) == a:
            os.kill(os.getpid(), signal.SIGKILL)
        return gercek_replace(src, dst)
    os.replace = hook

elif nokta == "after_replace_before_journal":
    def hook(src, dst):
        r = gercek_replace(src, dst)
        if Path(dst) == a:
            os.kill(os.getpid(), signal.SIGKILL)
        return r
    os.replace = hook

elif nokta == "after_replace_after_journal":
    def hook(p, payload):
        r = gercek_write_json(p, payload)
        if payload.get("stage") == "replaced":
            os.kill(os.getpid(), signal.SIGKILL)
        return r
    c._atomic_write_json = hook

elif nokta == "during_wal_drop_before_unlink":
    def hook(p):
        if Path(p) == a:
            os.kill(os.getpid(), signal.SIGKILL)
        return gercek_drop(p)
    c._drop_wal = hook

elif nokta == "during_wal_drop_after_unlink":
    def hook(p):
        r = gercek_drop(p)
        if Path(p) == a:
            os.kill(os.getpid(), signal.SIGKILL)
        return r
    c._drop_wal = hook

elif nokta == "during_rollback_mid_restore":
    def drop_fail(p):
        if Path(p) == a:
            raise OSError("sigkill-deneme: wal silinemedi")
        return gercek_drop(p)
    c._drop_wal = drop_fail

    def replace_kill(src, dst):
        r = gercek_replace(src, dst)
        if Path(dst) == a and ".restore-tmp-" in Path(src).name:
            # DB geri kondu ama WAL henüz geri konmadan sert kesinti!
            os.kill(os.getpid(), signal.SIGKILL)
        return r
    os.replace = replace_kill

{textwrap.dedent(islem_kodu)}
"""
    r = _calistir_py(kod)
    assert r.returncode in (-signal.SIGKILL, 128 + signal.SIGKILL), (r.returncode, r.stdout, r.stderr)
    return r


# 1 — os.replace ÖNCESİNDE gerçek SIGKILL -------------------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_1_sigkill_before_os_replace(tmp_path, kind):
    a = _dolu_wal_hazirla(kind, tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir(kind, a, "before_replace")

    journal = c._atomic_journal_path(a)
    assert journal.exists()
    assert json.loads(journal.read_text(encoding="utf-8"))["stage"] == "prepared"
    assert _pair(a) == once  # canlı DB + WAL hiç bozulmadı

    rec = c.recover_pending_atomic_replace(a)
    assert rec["found"] is True and rec["action"] == "cleaned_pre_replace" and rec["restored"] is False
    assert _pair(a) == once
    assert not journal.exists()
    assert _artiklar(tmp_path, {a.name, _wal(a).name}) == []
    _tekil_satir_dogrula(kind, a, beklenen_durum="orig")


# 2 — os.replace HEMEN SONRASINDA (WAL silinmeden) gerçek SIGKILL (yinelenen kayıt açığının kapanışı) --------
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("nokta", ["after_replace_before_journal", "after_replace_after_journal"])
def test_2_sigkill_after_os_replace_before_wal_unlink_no_duplicates(tmp_path, kind, nokta):
    a = _dolu_wal_hazirla(kind, tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir(kind, a, nokta)

    journal = c._atomic_journal_path(a)
    assert journal.exists()
    j = json.loads(journal.read_text(encoding="utf-8"))
    # Yeni DB yerleşmiş, eski WAL hâlâ yanında — kurtarma olmadan DuckDB açılsa eski WAL yeni DB'ye uygulanırdı!
    assert _sha(a) == j["new_db_sha256"] and _sha(a) != once[0]
    assert _wal(a).exists() and _sha(_wal(a)) == once[1]

    rec = c.recover_pending_atomic_replace(a)
    assert rec["found"] is True and rec["action"] == "rolled_back_from_backup" and rec["restored"] is True
    assert _pair(a) == once  # özgün DB + WAL bayt-bayt geri yüklendi
    assert not journal.exists()
    assert _artiklar(tmp_path, {a.name, _wal(a).name}) == []
    _tekil_satir_dogrula(kind, a, beklenen_durum="orig")  # 0 yinelenen satır!


# 3 — WAL silme SIRASINDA gerçek SIGKILL (hem unlink öncesi hem unlink sonrası) ------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_3a_sigkill_during_wal_drop_before_unlink(tmp_path, kind):
    a = _dolu_wal_hazirla(kind, tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir(kind, a, "during_wal_drop_before_unlink")

    assert c._atomic_journal_path(a).exists()
    assert _wal(a).exists() and _sha(_wal(a)) == once[1]

    rec = c.recover_pending_atomic_replace(a)
    assert rec["found"] is True and rec["action"] == "rolled_back_from_backup" and rec["restored"] is True
    assert _pair(a) == once
    assert _artiklar(tmp_path, {a.name, _wal(a).name}) == []
    _tekil_satir_dogrula(kind, a, beklenen_durum="orig")


@pytest.mark.parametrize("kind", KINDS)
def test_3b_sigkill_during_wal_drop_after_unlink(tmp_path, kind):
    a = _dolu_wal_hazirla(kind, tmp_path)
    _sigkill_senaryo_calistir(kind, a, "during_wal_drop_after_unlink")

    journal = c._atomic_journal_path(a)
    assert journal.exists()
    j = json.loads(journal.read_text(encoding="utf-8"))
    assert _sha(a) == j["new_db_sha256"] and not _wal(a).exists()

    rec = c.recover_pending_atomic_replace(a)
    assert rec["found"] is True and rec["action"] == "finalized_post_wal_cleanup" and rec["restored"] is False
    assert _sha(a) == j["new_db_sha256"] and not _wal(a).exists()
    assert not journal.exists()
    assert _artiklar(tmp_path, {a.name}) == []
    _tekil_satir_dogrula(kind, a, beklenen_durum="new")


# 4 — Geri yükleme (rollback) SIRASINDA gerçek SIGKILL -------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_4_sigkill_during_rollback_resumes_cleanly(tmp_path, kind):
    a = _dolu_wal_hazirla(kind, tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir(kind, a, "during_rollback_mid_restore")

    journal = c._atomic_journal_path(a)
    assert journal.exists()
    assert json.loads(journal.read_text(encoding="utf-8"))["stage"] == "rolling_back"
    # Yedekler geri yükleme sırasında sert kesilse bile diskte özgün SHA-256 ile sağlam kalır.
    yedekler = _yedekler(tmp_path)
    assert len(yedekler) == 2
    db_bak = [p for p in yedekler if not p.name.endswith(".wal")][0]
    wal_bak = [p for p in yedekler if p.name.endswith(".wal")][0]
    assert (_sha(db_bak), _sha(wal_bak)) == once

    rec = c.recover_pending_atomic_replace(a)
    assert rec["found"] is True and rec["action"] in ("rolled_back_from_backup", "cleaned_after_rollback")
    assert _pair(a) == once
    assert not journal.exists()
    assert _artiklar(tmp_path, {a.name, _wal(a).name}) == []
    _tekil_satir_dogrula(kind, a, beklenen_durum="orig")


# 5 — Yeniden başlatmada yarım kalmış işlemin tespiti (normal yazma körü körüne devam etmez) -----------------
@pytest.mark.parametrize("kind", KINDS)
def test_5_restart_detects_unfinished_journal_halts_normal_write_and_recovers(tmp_path, kind):
    a = _dolu_wal_hazirla(kind, tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir(kind, a, "after_replace_after_journal")

    # Sonraki süreç normal yazma çağrısı yaparsa körü körüne üzerine yazmaz; önce kurtarır ve açık hata verir.
    with pytest.raises(RuntimeError, match="otomatik normal yazmaya devam edilmedi"):
        if kind == "rewrite":
            c._rewrite_database(a)
        else:
            c.write_store(a, _satirlar(2), now=SABIT_ZAMAN)

    # Kurtarma tamamlandı ve özgün DB + WAL geri geldi (yeni yazma uygulanmadı).
    assert not c._atomic_journal_path(a).exists()
    assert _pair(a) == once
    _tekil_satir_dogrula(kind, a, beklenen_durum="orig")

    # Artık journal temiz olduğu için bir sonraki yazma çağrısı güvenle çalışır.
    if kind == "rewrite":
        c._rewrite_database(a)
        _tekil_satir_dogrula(kind, a, beklenen_durum="orig")
    else:
        c.write_store(a, _satirlar(4), now=SABIT_ZAMAN)
        _tekil_satir_dogrula(kind, a, beklenen_durum="new")
    assert not _wal(a).exists()


def test_5b_read_saved_recovers_before_opening_duckdb(tmp_path):
    """Okuma girişi (read_saved) yarım kalmış journal görürse DuckDB açmadan önce kurtarma yapar."""
    a = _dolu_wal_hazirla("write_store", tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir("write_store", a, "after_replace_after_journal")

    ozet, satirlar = c.read_saved(archive=tmp_path / "research.duckdb")
    assert ozet is not None and len(satirlar) == 6
    assert not c._atomic_journal_path(a).exists()
    assert _pair(a) == once
    _tekil_satir_dogrula("write_store", a, beklenen_durum="orig")


# 7 — Artık yedeklerin ve journal'ın hata/bozulma durumunda yanlışlıkla silinmemesi --------------------------
@pytest.mark.parametrize("bozulma", ["corrupt_backup_db", "corrupt_live_db", "corrupt_journal_json"])
def test_7_leftover_backups_and_journal_preserved_on_failure(tmp_path, bozulma):
    a = _dolu_wal_hazirla("rewrite", tmp_path)
    once = _pair(a)
    _sigkill_senaryo_calistir("rewrite", a, "after_replace_after_journal")

    journal = c._atomic_journal_path(a)
    yedekler = _yedekler(tmp_path)
    assert len(yedekler) == 2
    db_bak = [p for p in yedekler if not p.name.endswith(".wal")][0]
    wal_bak = [p for p in yedekler if p.name.endswith(".wal")][0]
    assert (_sha(db_bak), _sha(wal_bak)) == once

    if bozulma == "corrupt_backup_db":
        db_bak.write_bytes(b"bozuk-yedek")
        beklenen_db_bak_sha = _sha(db_bak)
    elif bozulma == "corrupt_live_db":
        a.write_bytes(b"bilinmeyen-canli-db")
        beklenen_db_bak_sha = once[0]
    else:
        journal.write_text("{bozuk-json", encoding="utf-8")
        beklenen_db_bak_sha = once[0]

    with pytest.raises(RuntimeError, match="^KRITIK:"):
        c.recover_pending_atomic_replace(a)

    # Hata sonrası yedekler ve journal ASLA silinmemiş olmalı!
    assert journal.exists()
    assert db_bak.exists() and _sha(db_bak) == beklenen_db_bak_sha
    assert wal_bak.exists() and _sha(wal_bak) == once[1]


# 8 — Journal yazımı, dosya fsync ve dizin fsync bariyer doğrulaması -----------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_8_journal_stages_file_fsync_and_dir_fsync_barriers(tmp_path, monkeypatch, kind):
    a = _dolu_wal_hazirla(kind, tmp_path)
    olaylar = []
    gercek_fsync_file = c._fsync_file
    gercek_fsync_dir = c._fsync_dir
    gercek_write_json = c._atomic_write_json
    gercek_replace = os.replace
    gercek_drop = c._drop_wal

    def spy_fsync_file(p):
        olaylar.append(("fsync_file", Path(p).name))
        return gercek_fsync_file(p)

    def spy_fsync_dir(d):
        olaylar.append(("fsync_dir", Path(d)))
        return gercek_fsync_dir(d)

    def spy_write_json(p, payload):
        olaylar.append(("journal", payload["stage"]))
        return gercek_write_json(p, payload)

    def spy_replace(src, dst):
        if Path(dst) == a:
            olaylar.append(("os_replace_live", Path(dst).name))
        return gercek_replace(src, dst)

    def spy_drop(p):
        if Path(p) == a:
            olaylar.append(("drop_wal_live", Path(p).name))
        return gercek_drop(p)

    monkeypatch.setattr(c, "_fsync_file", spy_fsync_file)
    monkeypatch.setattr(c, "_fsync_dir", spy_fsync_dir)
    monkeypatch.setattr(c, "_atomic_write_json", spy_write_json)
    monkeypatch.setattr(os, "replace", spy_replace)
    monkeypatch.setattr(c, "_drop_wal", spy_drop)

    if kind == "rewrite":
        c._rewrite_database(a)
    else:
        c.write_store(a, _satirlar(4), now=SABIT_ZAMAN)
    monkeypatch.undo()

    # 1. Journal aşamaları sırayla yazıldı: prepared -> replaced -> wal_cleaned
    journal_stages = [v for k, v in olaylar if k == "journal"]
    assert journal_stages == ["prepared", "replaced", "wal_cleaned"]

    # 2. os.replace öncesinde backup DB, backup WAL, staged DB ve dizin fsync edildi
    i_prepared = olaylar.index(("journal", "prepared"))
    i_replace = olaylar.index(("os_replace_live", a.name))
    i_replaced = olaylar.index(("journal", "replaced"))
    i_drop = olaylar.index(("drop_wal_live", a.name))
    i_cleaned = olaylar.index(("journal", "wal_cleaned"))

    assert i_prepared < i_replace < i_replaced < i_drop < i_cleaned
    onceki_fsync_files = [v for k, v in olaylar[:i_prepared] if k == "fsync_file"]
    assert any(".shrink-bak-" in n and not n.endswith(".wal") for n in onceki_fsync_files)
    assert any(".shrink-bak-" in n and n.endswith(".wal") for n in onceki_fsync_files)
    assert len(onceki_fsync_files) >= 3  # backup db + backup wal + staged candidate

    # 3. Kritik bariyerlerde dizin fsync çağrıldı (replace öncesi, replace sonrası, wal unlink sonrası, temizlik sonrası)
    dir_fsyncs = [i for i, (k, v) in enumerate(olaylar) if k == "fsync_dir" and v == tmp_path]
    assert any(i < i_replace for i in dir_fsyncs)
    assert any(i_replace < i < i_drop for i in dir_fsyncs)
    assert any(i_drop < i < i_cleaned for i in dir_fsyncs)
    assert any(i > i_cleaned for i in dir_fsyncs)

    # 4. İşlem bitiminde journal ve yedekler temizlendi
    assert not c._atomic_journal_path(a).exists()
    assert _artiklar(tmp_path, {a.name}) == []
