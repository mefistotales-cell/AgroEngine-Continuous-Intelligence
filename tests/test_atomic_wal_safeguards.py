"""_rewrite_database ve write_store için WAL + atomik yer değiştirme güvenceleri (izole, yalnız tmp_path).

Canlı ağ, git veya iş akışı çağrısı yapmaz. Gerçek, boş olmayan DuckDB WAL'ı ayrı bir alt süreçle üretilir.
"""
import hashlib
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import duckdb
import pytest

from app import consistency as c
from app import official_tables, tuik_sdmx

KOK = Path(__file__).resolve().parents[1]


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _wal_of(path):
    return Path(str(path) + ".wal")


def _pair(path):
    wal = _wal_of(path)
    return _sha(path), (_sha(wal) if wal.exists() else None)


def _artiklar(d, izinli):
    return sorted(p.name for p in Path(d).iterdir() if p.name not in izinli)


def _yedekler(d):
    return sorted(p for p in Path(d).iterdir() if ".shrink-bak-" in p.name)


def _alt_surec(kod):
    r = subprocess.run([sys.executable, "-c", textwrap.dedent(kod)], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr


def _dolu_wal_research(path, n=5000):
    """Gerçek DuckDB ile checkpoint edilmemiş, BOŞ OLMAYAN .wal bırakır; son satır yalnız WAL içindedir."""
    _alt_surec(f"""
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
    wal = _wal_of(path)
    assert wal.exists() and wal.stat().st_size > 0, "boş olmayan gerçek .wal oluşturulamadı"
    return wal


def _satirlar(rows_n=6):
    out = []
    for i in range(rows_n):
        out.append({"key": f"k{i}", "source": "TÜİK MEDAS", "province": "Adana", "product_code": "01",
                    "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
                    "unit": "Ton", "value": str(100 + i), "status": c.OK if i % 2 == 0 else c.FAILED,
                    "tests": ["türetme"], "reason": "" if i % 2 == 0 else "fark", "file_sha": "abc"})
    out.append({"key": "u1", "source": "TÜİK MEDAS", "province": "Mersin", "product_code": "01",
                "product_name": "Buğday", "product": "wheat", "year": "2023", "metric": "crop_production",
                "unit": "Ton", "value": "5", "status": c.UNTESTED, "tests": [], "reason": "kaynak yok"})
    return out


def _dolu_wal_consistency(path):
    """Önce write_store ile gerçek consistency.duckdb yazar, sonra alt süreçle dolu gerçek WAL bırakır."""
    c.write_store(path, _satirlar())
    assert not _wal_of(path).exists()
    _alt_surec(f"""
        import duckdb
        db = duckdb.connect({str(path)!r})
        db.execute("PRAGMA disable_checkpoint_on_shutdown")
        db.execute("SET checkpoint_threshold='1GB'")
        db.execute("INSERT INTO consistency_untested_reasons VALUES ('yalniz-walda', 7)")
        db.close()
    """)
    wal = _wal_of(path)
    assert wal.exists() and wal.stat().st_size > 0, "boş olmayan gerçek .wal oluşturulamadı"
    return wal


def _kur(kind, d):
    """(hedef, çağrı, izinli artık adları, dizin) döndürür."""
    d = Path(d)
    d.mkdir(parents=True, exist_ok=True)
    if kind == "rewrite":
        a = d / "research.duckdb"
        _dolu_wal_research(a)
        return a, (lambda: c._rewrite_database(a)), {"research.duckdb", "research.duckdb.wal"}
    a = d / "consistency.duckdb"
    _dolu_wal_consistency(a)
    from datetime import datetime
    sabit = datetime(2026, 12, 20, 12, 0, 0)
    return a, (lambda: c.write_store(a, _satirlar(4), now=sabit)), {"consistency.duckdb", "consistency.duckdb.wal"}


KINDS = ["rewrite", "write_store"]


def _replace_hatasi(monkeypatch, hedef):
    gercek = os.replace

    def bozuk(src, dst):
        if Path(dst) == hedef:
            raise OSError("deneme: nihai replace hatasi")
        return gercek(src, dst)
    monkeypatch.setattr(os, "replace", bozuk)


def _wal_silme_hatasi(monkeypatch, hedef):
    wal = _wal_of(hedef)
    gercek = Path.unlink
    kalan = {"hata": 1}

    def bozuk(self, *args, **kwargs):
        if self == wal and kalan["hata"]:
            kalan["hata"] -= 1
            raise OSError("deneme: wal silinemedi")
        return gercek(self, *args, **kwargs)
    monkeypatch.setattr(Path, "unlink", bozuk)


# T1 ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_t1_os_replace_hatasinda_canli_db_ve_dolu_wal_bayt_bayt_korunur(tmp_path, monkeypatch, kind):
    a, cagir, izinli = _kur(kind, tmp_path)
    once = _pair(a)
    assert once[1] is not None
    gorulen = []
    gercek = os.replace

    def bozuk(src, dst):
        if Path(dst) == a:
            gorulen.append(_wal_of(a).exists())  # os.replace anında eski WAL hâlâ yerinde olmalı
            raise OSError("deneme: nihai replace hatasi")
        return gercek(src, dst)
    monkeypatch.setattr(os, "replace", bozuk)
    with pytest.raises(OSError, match="nihai replace"):
        cagir()
    monkeypatch.undo()
    assert gorulen == [True]
    assert _pair(a) == once
    assert _artiklar(tmp_path, izinli) == []


# T2 ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_t2_os_replace_sonrasi_wal_silinemezse_db_ve_wal_geri_yuklenir(tmp_path, monkeypatch, kind):
    a, cagir, izinli = _kur(kind, tmp_path)
    once = _pair(a)
    _wal_silme_hatasi(monkeypatch, a)
    with pytest.raises(RuntimeError) as exc:
        cagir()
    monkeypatch.undo()
    msg = str(exc.value)
    assert "geri dönüş başarılı" in msg and "wal silinemedi" in msg and "KRITIK" not in msg
    assert _pair(a) == once
    assert _artiklar(tmp_path, izinli) == []  # başarılı geri dönüşten sonra yedek temizlenir


# T3 ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_t3_geri_yukleme_de_basarisizsa_kritik_hata_ve_yedek_diskte_korunur(tmp_path, monkeypatch, kind):
    a, cagir, izinli = _kur(kind, tmp_path)
    once = _pair(a)
    _wal_silme_hatasi(monkeypatch, a)
    monkeypatch.setattr(c, "_restore_from_backup",
                        lambda *x, **k: (_ for _ in ()).throw(OSError("deneme: geri yukleme")))
    with pytest.raises(RuntimeError) as exc:
        cagir()
    monkeypatch.undo()
    msg = str(exc.value)
    assert msg.startswith("KRITIK:")
    assert "wal silinemedi" in msg and "geri yukleme" in msg
    yedekler = _yedekler(tmp_path)
    assert len(yedekler) == 2
    db_bak = [p for p in yedekler if not p.name.endswith(".wal")][0]
    wal_bak = [p for p in yedekler if p.name.endswith(".wal")][0]
    journal = c._atomic_journal_path(a)
    assert journal.exists() and str(journal) in msg  # journal da elle kurtarma için korunur
    assert str(db_bak) in msg and str(wal_bak) in msg  # korunan yedeğin tam yolu bildirilir
    assert (_sha(db_bak), _sha(wal_bak)) == once  # yedek özgün DB + WAL ile bayt-bayt aynı
    assert _artiklar(tmp_path, izinli | {p.name for p in yedekler} | {journal.name}) == []


# T4 ---------------------------------------------------------------------------------------------------------
def test_t4_rewrite_parmak_izi_uyusmazliginda_os_replace_cagrilmaz(tmp_path, monkeypatch):
    a, cagir, izinli = _kur("rewrite", tmp_path)
    once = _pair(a)
    gercek_fp = c._fingerprint

    def bozuk_fp(p):
        fp = gercek_fp(p)
        if ".rewrite-" in Path(p).name and ".rewrite-work-" not in Path(p).name:
            return ({"bozuk": (0, 0)}, [])
        return fp
    monkeypatch.setattr(c, "_fingerprint", bozuk_fp)
    cagrilar = []
    gercek_replace = os.replace
    monkeypatch.setattr(os, "replace", lambda s, d: (cagrilar.append(Path(d)), gercek_replace(s, d))[1])
    with pytest.raises(RuntimeError, match="parmak izi"):
        cagir()
    monkeypatch.undo()
    assert a not in cagrilar
    assert _pair(a) == once
    assert _artiklar(tmp_path, izinli) == []


def test_t4_write_store_dogrulama_uyusmazliginda_os_replace_cagrilmaz(tmp_path, monkeypatch):
    a, cagir, izinli = _kur("write_store", tmp_path)
    once = _pair(a)
    gercek_drop = c._drop_wal

    def bozuk_drop(p):
        gercek_drop(p)
        if Path(p).name.endswith(".writing") and Path(p).exists():  # yazılan aday dosyadan bir satır silinir
            with duckdb.connect(str(p)) as db:
                db.execute("DELETE FROM consistency_checks WHERE key = 'k0'")
                db.execute("CHECKPOINT")
    monkeypatch.setattr(c, "_drop_wal", bozuk_drop)
    cagrilar = []
    gercek_replace = os.replace
    monkeypatch.setattr(os, "replace", lambda s, d: (cagrilar.append(Path(d)), gercek_replace(s, d))[1])
    with pytest.raises(RuntimeError, match="consistency_checks"):
        cagir()
    monkeypatch.undo()
    assert a not in cagrilar
    assert _pair(a) == once
    assert _artiklar(tmp_path, izinli) == []


def test_t4_write_store_dogrulamasi_sayilari_bellek_ici_girdilerle_karsilastirir(tmp_path):
    a = tmp_path / "consistency.duckdb"
    rows = _satirlar()
    c.write_store(a, rows)
    detail = [r for r in rows if r["status"] != c.UNTESTED]
    from collections import Counter
    counts = Counter(r["status"] for r in rows)
    kw = dict(detail=detail, counts=counts, cells=c._untested_cells(rows), why=c.untested_reasons(rows),
              stage="write_store")
    c._verify_written_store(a, **kw)  # doğru girdilerle geçer
    with pytest.raises(RuntimeError, match="consistency_counts"):
        c._verify_written_store(a, **{**kw, "counts": counts + Counter({c.JUMP: 1})})
    with pytest.raises(RuntimeError, match="consistency_untested_reasons"):
        c._verify_written_store(a, **{**kw, "why": {**kw["why"], "fazla": 1}})


# T5 ---------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_t5_yedek_ile_os_replace_arasinda_dis_degisim_ezilmez(tmp_path, monkeypatch, kind):
    a, cagir, izinli = _kur(kind, tmp_path)
    wal = _wal_of(a)
    gercek_fp = c._fingerprint
    gercek_verify = c._verify_written_store
    dis = {}

    def dis_yazim():
            if dis:
                return
            dis["x"] = 1
            kopya = tmp_path / "dis-yazici.duckdb"
            shutil_copy = __import__("shutil").copyfile
            shutil_copy(a, kopya)
            with duckdb.connect(str(kopya)) as db:
                if kind == "rewrite":
                    db.execute("INSERT INTO knowledge_entries VALUES ('research', 'dis', 'dd', 'dis-yazim')")
                else:
                    db.execute("INSERT INTO consistency_untested_reasons VALUES ('dis-yazim', 1)")
                db.execute("CHECKPOINT")
            os.replace(kopya, a)
            if _wal_of(kopya).exists():
                os.replace(_wal_of(kopya), wal)

    def fp(p):
        r = gercek_fp(p)
        if ".rewrite-" in Path(p).name:
            dis_yazim()
        return r

    def verify(*args, **kwargs):
        r = gercek_verify(*args, **kwargs)
        dis_yazim()
        return r
    monkeypatch.setattr(c, "_fingerprint", fp)
    monkeypatch.setattr(c, "_verify_written_store", verify)
    with pytest.raises(RuntimeError, match="dışarıdan değişti"):
        cagir()
    monkeypatch.undo()
    assert dis
    with duckdb.connect(str(a), read_only=True) as db:
        if kind == "rewrite":
            assert db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'dis'").fetchone()[0] == 1
        else:
            assert db.execute("SELECT count(*) FROM consistency_untested_reasons WHERE reason = 'dis-yazim'"
                              ).fetchone()[0] == 1
    assert not _yedekler(tmp_path)


@pytest.mark.parametrize("kind", KINDS)
def test_t5_wal_dis_degisimi_ezilmez(tmp_path, monkeypatch, kind):
    a, cagir, izinli = _kur(kind, tmp_path)
    wal = _wal_of(a)
    gercek_fp = c._fingerprint
    gercek_verify = c._verify_written_store
    dis = {}

    def dis_yazim():
        if not dis:
            dis["x"] = 1
            with wal.open("ab") as f:
                f.write(b"\x00")  # dış süreç WAL'a bayt ekledi (içerik bozulsa da ezilmemeli)

    def fp(p):
        r = gercek_fp(p)
        if ".rewrite-" in Path(p).name:
            dis_yazim()
        return r

    def verify(*args, **kwargs):
        r = gercek_verify(*args, **kwargs)
        dis_yazim()
        return r
    monkeypatch.setattr(c, "_fingerprint", fp)
    monkeypatch.setattr(c, "_verify_written_store", verify)
    db_sha = _sha(a)
    with pytest.raises(RuntimeError, match="dışarıdan değişti"):
        cagir()
    monkeypatch.undo()
    assert dis and _sha(a) == db_sha
    assert wal.read_bytes().endswith(b"\x00")
    assert not _yedekler(tmp_path)


# T6 ---------------------------------------------------------------------------------------------------------
def test_t6_rewrite_kilit_icinden_ve_drop_legacy_uzerinden_kilitlenmez(tmp_path):
    a = tmp_path / "research.duckdb"
    _dolu_wal_research(a)
    with c.archive_write_lock(a):
        c._rewrite_database(a)
    with duckdb.connect(str(a)) as db:
        db.execute("CREATE TABLE consistency_checks (key VARCHAR)")
        db.execute("INSERT INTO consistency_checks VALUES ('x')")
        db.execute("CHECKPOINT")
    assert c.drop_legacy_and_shrink(a) is True
    with duckdb.connect(str(a), read_only=True) as db:
        assert "consistency_checks" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        assert db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'walrow'").fetchone()[0] == 1
    assert _artiklar(tmp_path, {"research.duckdb"}) == []


def test_t6_tuik_ve_medas_tasima_rewrite_ile_calisir(tmp_path):
    a = tmp_path / "research.duckdb"
    with duckdb.connect(str(a)) as db:
        db.execute(tuik_sdmx.DDL)
        db.execute("INSERT INTO tuik_observations (flow, kind, series, period, value) "
                   "VALUES ('f', 'k', 's', '2023', '1')")
        db.execute("CREATE TABLE knowledge_entries (k VARCHAR)")
        db.execute("CHECKPOINT")
    assert tuik_sdmx.migrate_from_archive(a) is True
    b = tmp_path / "b"
    b.mkdir()
    m = b / "research.duckdb"
    with duckdb.connect(str(m)) as db:
        db.execute(official_tables.MEDAS_DDL)
        db.execute("INSERT INTO regional_statistics (source, metric, product_code, province_code, year, value) "
                   "VALUES ('MEDAS', 'm', 'p', '01', '2023', '1')")
        db.execute("CHECKPOINT")
    try:
        assert official_tables.migrate_medas(m) is True
    except duckdb.Error as err:
        pytest.fail(f"migrate_medas: {err}")
    assert _artiklar(tmp_path, {"research.duckdb", "tuik.duckdb", "b"}) == []
    assert _artiklar(b, {"research.duckdb", "tuik.duckdb"}) == []


def test_t6_baska_surec_kilit_tutarken_rewrite_siraya_girer(tmp_path):
    a = tmp_path / "research.duckdb"
    _dolu_wal_research(a)
    cocuk_kod = f"""
import sys
from app import consistency as c
with c.archive_write_lock({str(a)!r}):
    print("KILIT_ALINDI", flush=True)
    sys.stdin.readline()
"""
    env = {**os.environ, "PYTHONPATH": str(KOK)}
    cocuk = subprocess.Popen([sys.executable, "-c", cocuk_kod], cwd=str(KOK), env=env, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        assert cocuk.stdout.readline().strip() == "KILIT_ALINDI"
        with pytest.raises(BlockingIOError):
            with c.archive_write_lock(a, blocking=False):
                pass
        import threading
        import time
        bitti = threading.Event()

        def calistir():
            c._rewrite_database(a)
            bitti.set()
        t = threading.Thread(target=calistir)
        t.start()
        time.sleep(1.0)
        assert not bitti.is_set()  # çocuk kilidi tutarken rewrite bekler
        cocuk.stdin.write("devam\n")
        cocuk.stdin.flush()
        cocuk.wait(timeout=30)
        t.join(timeout=60)
        assert bitti.is_set()
    finally:
        if cocuk.poll() is None:
            cocuk.kill()
            cocuk.wait(timeout=10)
    assert cocuk.returncode == 0, cocuk.stderr.read()
    assert _artiklar(tmp_path, {"research.duckdb"}) == []


# T7 ---------------------------------------------------------------------------------------------------------
def test_t7_write_store_hedef_yokken_temiz_olusturur(tmp_path):
    a = tmp_path / "consistency.duckdb"
    assert c.write_store(a, _satirlar()) == a
    assert a.exists() and not _wal_of(a).exists()
    assert _artiklar(tmp_path, {"consistency.duckdb"}) == []
    with duckdb.connect(str(a), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0] == 6


def test_t7_write_store_ilk_olusturmada_replace_hatasi_hedef_birakmaz(tmp_path, monkeypatch):
    a = tmp_path / "consistency.duckdb"
    _replace_hatasi(monkeypatch, a)
    with pytest.raises(OSError):
        c.write_store(a, _satirlar())
    monkeypatch.undo()
    assert not a.exists()
    assert _artiklar(tmp_path, set()) == []


# Başarı yolu ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("kind", KINDS)
def test_basarida_wal_icerigi_korunur_ve_wal_replace_sonrasinda_silinir(tmp_path, monkeypatch, kind):
    a, cagir, izinli = _kur(kind, tmp_path)
    wal = _wal_of(a)
    once_fp = c._fingerprint(a)
    gorulen = []
    gercek = os.replace

    def izle(src, dst):
        if Path(dst) == a:
            gorulen.append(wal.exists() and wal.stat().st_size > 0)
        return gercek(src, dst)
    monkeypatch.setattr(os, "replace", izle)
    cagir()
    monkeypatch.undo()
    assert gorulen == [True]
    assert not wal.exists()
    if kind == "rewrite":
        assert c._fingerprint(a) == once_fp  # WAL içindeki satır dahil mantıksal içerik korunur
        with duckdb.connect(str(a), read_only=True) as db:
            assert db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'walrow'").fetchone()[0] == 1
    else:
        (tmp_path / "beklenen").mkdir()
        beklenen = tmp_path / "beklenen" / "consistency.duckdb"
        from datetime import datetime
        c.write_store(beklenen, _satirlar(4), now=datetime(2026, 12, 20, 12, 0, 0))
        assert c._fingerprint(a) == c._fingerprint(beklenen)  # yeni içerik yazıldı, eski WAL uygulanmadı
        with duckdb.connect(str(a), read_only=True) as db:
            assert db.execute("SELECT count(*) FROM consistency_untested_reasons WHERE reason = 'yalniz-walda'"
                              ).fetchone()[0] == 0
    assert _artiklar(tmp_path, {a.name, "beklenen"}) == []
