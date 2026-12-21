"""consistency.duckdb Parquet'e taşındı (21 Aralık 2026): research ve tuik'ten sonra üçüncü veri kümesi.

Mimari doğrulama: üç veri kümesi de tablo başına Parquet + MANIFEST.json olarak yazılır; eski .duckdb dosyaları data
dalında donmuş geri dönüş kopyası olarak kalır ve data dalına yeniden eklenmez. İlk tur eski DuckDB'den açılır,
sonraki tur Parquet'ten açılır; eski kopyanın her satırı Parquet'te bulunur (kayıpsız).
"""
import os
import subprocess
import sys
from pathlib import Path

import duckdb
import yaml

from app import hazine_store as hs

KOK = Path(__file__).resolve().parents[1]
SYNC = KOK / ".github/workflows/server-sync.yml"


def _env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env["PYTHONPATH"] = str(KOK)
    return env


def _cli(*args):
    return subprocess.run([sys.executable, "-P", "-m", "app.hazine_store", *map(str, args)], cwd=KOK,
                          env=_env(), capture_output=True, text=True, timeout=180)


def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def _research(path):
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS server_runs (id VARCHAR PRIMARY KEY, payload JSON)")
        db.execute("INSERT OR IGNORE INTO server_runs VALUES ('r0', '{}')")
        db.execute("CHECKPOINT")


def _consistency(path, n, onek="k", guncel=None):
    """consistency.duckdb taklidi: anahtar + değer + son denetim zamanı (yerinde güncellenen alan)."""
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS consistency_results (key VARCHAR PRIMARY KEY, value DOUBLE, checked_at VARCHAR)")
        db.execute("INSERT OR IGNORE INTO consistency_results SELECT ? || i, i * 1.5, 't0' FROM range(?) t(i)", [onek, n])
        if guncel:
            db.execute("UPDATE consistency_results SET checked_at = ?", [guncel])
        db.execute("CHECKPOINT")


def _data_deposu(tmp_path):
    work = tmp_path / "memory-data"
    (work / "archive").mkdir(parents=True)
    _git(work, "init", "-q")
    _git(work, "config", "user.email", "t@example.com")
    _git(work, "config", "user.name", "t")
    _research(work / "archive/research.duckdb")
    _consistency(work / "archive/consistency.duckdb", 3)
    _git(work, "add", "archive/research.duckdb", "archive/consistency.duckdb")
    _git(work, "commit", "-q", "-m", "legacy")
    return work


def _tur(work, n, onek, guncel):
    """server-sync sırası: calisma-ac -> consistency run (yazım) -> parquet-yaz -> gecis-dogrula -> eski-yerinde -> kapı."""
    a = work / "archive"
    for ad in ("research", "consistency"):
        r = _cli("calisma-ac", a, "--ad", ad)
        assert r.returncode == 0, r.stderr
    _consistency(a / "consistency.duckdb", n, onek=onek, guncel=guncel)
    for cmd in (("parquet-yaz", a, "--ad", "research"), ("gecis-dogrula", a, "--ad", "research"),
                ("parquet-yaz", a, "--ad", "consistency"), ("gecis-dogrula", a, "--ad", "consistency"),
                ("eski-yerinde", a, "--ad", "research"), ("eski-yerinde", a, "--ad", "consistency"),
                ("data-kapisi", a, "--parquet-zorunlu", "research", "--parquet-zorunlu", "consistency")):
        r = _cli(*cmd)
        assert r.returncode == 0, (cmd, r.stdout, r.stderr)


def test_consistency_parquet_kayipsiz_eski_dosya_degismez_ikinci_tur_parquetten(tmp_path):
    work = _data_deposu(tmp_path)
    eski = (work / "archive/consistency.duckdb").read_bytes()
    _tur(work, 5, "k", "t1")
    assert (work / "archive/consistency.duckdb").read_bytes() == eski  # donmuş geri dönüş kopyası yerinde
    assert "consistency" in hs.manifest_oku(work / "archive/hazine")["veritabanlari"]
    _git(work, "add", "-A", "archive/hazine")
    _git(work, "commit", "-q", "-m", "parquet 1")
    _tur(work, 2, "z", "t2")  # ikinci tur Parquet'ten açar
    assert (work / "archive/consistency.duckdb").read_bytes() == eski
    assert "consistency.duckdb" not in _git(work, "status", "--short")
    geri = tmp_path / "geri.duckdb"
    hs.kur(work / "archive/hazine", geri, "consistency")
    c = duckdb.connect()
    c.execute(f"ATTACH '{work / 'archive/consistency.duckdb'}' AS eski (READ_ONLY)")
    c.execute(f"ATTACH '{geri}' AS yeni (READ_ONLY)")
    assert c.execute("SELECT count(*) FROM yeni.consistency_results").fetchone()[0] == 5 + 2
    # Kayıpsızlık: eski kopyadaki her anahtar Parquet'te var; yalnız yerinde güncellenen alan değişebilir.
    assert c.execute("SELECT count(*) FROM (SELECT key FROM eski.consistency_results EXCEPT "
                     "SELECT key FROM yeni.consistency_results)").fetchone()[0] == 0
    assert c.execute("SELECT count(*) FROM (SELECT key, value FROM eski.consistency_results EXCEPT "
                     "SELECT key, value FROM yeni.consistency_results)").fetchone()[0] == 0


def test_kapi_consistency_parquet_yoksa_reddeder(tmp_path):
    work = _data_deposu(tmp_path)
    a = work / "archive"
    assert _cli("calisma-ac", a, "--ad", "research").returncode == 0
    assert _cli("parquet-yaz", a, "--ad", "research").returncode == 0
    r = _cli("data-kapisi", a, "--parquet-zorunlu", "research", "--parquet-zorunlu", "consistency")
    assert r.returncode == 1 and "PARQUET_YOK ad=consistency" in r.stderr


def test_server_sync_consistency_parquet_sozlesmesi():
    steps = yaml.safe_load(SYNC.read_text(encoding="utf-8"))["jobs"]["sync"]["steps"]
    run = {s.get("name", ""): s.get("run", "") for s in steps}
    ac = next(v for k, v in run.items() if k.startswith("Çalışma kopyasını aç"))
    assert "calisma-ac memory-data/archive --ad consistency" in ac
    pq = next(v for k, v in run.items() if k.startswith("Parquet yaz ve doğrula (server-sync"))
    assert "parquet-yaz memory-data/archive --ad consistency" in pq and "gecis-dogrula memory-data/archive --ad consistency" in pq
    ey = next(v for k, v in run.items() if k.startswith("Eski research.duckdb geri dönüş"))
    assert "eski-yerinde memory-data/archive --ad consistency" in ey
    kapi = next(v for k, v in run.items() if k.startswith("data yazım kapısı (server-sync"))
    assert 'CONS="--parquet-zorunlu consistency"' in kapi and kapi.count("$CONS") == 2
    yaz = run["data dalına yaz ve doğrula"]
    ekle = next(s for s in yaz.splitlines() if s.strip().startswith("for f in"))
    for f in ("archive/research.duckdb", "archive/tuik.duckdb", "archive/consistency.duckdb"):
        assert f not in ekle  # üç .duckdb de data dalına yeniden eklenmez
