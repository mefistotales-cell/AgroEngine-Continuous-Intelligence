"""tuik.duckdb Parquet'e taşındı (21 Aralık 2026): server-sync tuik'i de research ile aynı sözleşmeyle yazar.

tuik.duckdb 84,9 MB'a çıkmıştı (sınır 90 MB). Artık archive/hazine/tuik/*.parquet + MANIFEST.json yetkilidir; eski
archive/tuik.duckdb data dalında geri dönüş kopyası olarak dokunulmadan kalır. Ayrıca `consistency shrink
--no-enforce`: Parquet'ten kurulan çalışma kopyası 90 MB'ı aşsa da sıkıştırma adımı eşitlemeyi durdurmaz.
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


def _tuik(path, ek=0, onek="p"):
    from app.tuik_sdmx import DDL, FLOWS_DDL
    with duckdb.connect(str(path)) as db:
        db.execute(DDL)
        db.execute(FLOWS_DDL)
        db.execute("INSERT OR IGNORE INTO tuik_flows VALUES ('F1', 'akış', 'uretim', 'x', 1, 'ok', 's', 's')")
        db.execute("INSERT OR IGNORE INTO tuik_observations SELECT 'F1', 'uretim', 's' || i, '{}', ? || i, "
                   "CAST(i AS VARCHAR), 'ton', 'https://nsiws.tuik.gov.tr/x', 'TÜİK', 's', 's' FROM range(?) t(i)",
                   [onek, ek + 3])
        db.execute("CHECKPOINT")


def _data_deposu(tmp_path):
    work = tmp_path / "memory-data"
    (work / "archive").mkdir(parents=True)
    _git(work, "init", "-q")
    _git(work, "config", "user.email", "t@example.com")
    _git(work, "config", "user.name", "t")
    _research(work / "archive/research.duckdb")
    _tuik(work / "archive/tuik.duckdb")
    _git(work, "add", "archive/research.duckdb", "archive/tuik.duckdb")
    _git(work, "commit", "-q", "-m", "legacy")
    return work


def _tur(work, ek, onek):
    """server-sync sırası: calisma-ac (iki ad) -> TÜİK yazımı -> parquet-yaz -> gecis-dogrula -> eski-yerinde -> kapı."""
    a = work / "archive"
    for ad in ("research", "tuik"):
        r = _cli("calisma-ac", a, "--ad", ad)
        assert r.returncode == 0, r.stderr
    _tuik(a / "tuik.duckdb", ek=ek, onek=onek)
    for cmd in (("parquet-yaz", a, "--ad", "research"), ("gecis-dogrula", a, "--ad", "research"),
                ("parquet-yaz", a, "--ad", "tuik"), ("gecis-dogrula", a, "--ad", "tuik"),
                ("eski-yerinde", a, "--ad", "research"), ("eski-yerinde", a, "--ad", "tuik"),
                ("data-kapisi", a, "--parquet-zorunlu", "research", "--parquet-zorunlu", "tuik")):
        r = _cli(*cmd)
        assert r.returncode == 0, (cmd, r.stdout, r.stderr)


def test_tuik_parquet_yazilir_eski_dosya_degismez_ikinci_tur_parquetten_toplar(tmp_path):
    work = _data_deposu(tmp_path)
    eski = (work / "archive/tuik.duckdb").read_bytes()
    _tur(work, 4, "p")
    assert (work / "archive/tuik.duckdb").read_bytes() == eski  # geri dönüş kopyası yerinde
    m = hs.manifest_oku(work / "archive/hazine")
    assert {"research", "tuik"} <= set(m["veritabanlari"])
    assert set(m["veritabanlari"]["tuik"]["tablolar"]) == {"tuik_flows", "tuik_observations"}
    _git(work, "add", "-A", "archive/hazine")
    _git(work, "commit", "-q", "-m", "parquet 1")
    _tur(work, 2, "q")  # ikinci yazar Parquet'ten açar; eski DuckDB'deki 3 satırdan değil
    assert (work / "archive/tuik.duckdb").read_bytes() == eski
    assert "tuik.duckdb" not in _git(work, "status", "--short")
    geri = tmp_path / "geri.duckdb"
    hs.kur(work / "archive/hazine", geri, "tuik")
    with duckdb.connect(str(geri), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM tuik_observations").fetchone()[0] == 7 + 5


def test_kapi_tuik_parquet_yoksa_reddeder(tmp_path):
    work = _data_deposu(tmp_path)
    a = work / "archive"
    assert _cli("calisma-ac", a, "--ad", "research").returncode == 0
    assert _cli("parquet-yaz", a, "--ad", "research").returncode == 0
    r = _cli("data-kapisi", a, "--parquet-zorunlu", "research", "--parquet-zorunlu", "tuik")
    assert r.returncode == 1 and "PARQUET_YOK ad=tuik" in r.stderr


def test_server_sync_tuik_parquet_sozlesmesi():
    steps = yaml.safe_load(SYNC.read_text(encoding="utf-8"))["jobs"]["sync"]["steps"]
    run = {s.get("name", ""): s.get("run", "") for s in steps}
    ac = next(v for k, v in run.items() if k.startswith("Çalışma kopyasını aç"))
    assert "calisma-ac memory-data/archive --ad research" in ac and "calisma-ac memory-data/archive --ad tuik" in ac
    pq = next(v for k, v in run.items() if k.startswith("Parquet yaz ve doğrula (server-sync"))
    assert "parquet-yaz memory-data/archive --ad tuik" in pq and "gecis-dogrula memory-data/archive --ad tuik" in pq
    ey = next(v for k, v in run.items() if k.startswith("Eski research.duckdb geri dönüş"))
    assert "eski-yerinde memory-data/archive --ad tuik" in ey
    kapi = next(v for k, v in run.items() if k.startswith("data yazım kapısı (server-sync"))
    assert "--parquet-zorunlu research --parquet-zorunlu tuik" in kapi
    yaz = run["data dalına yaz ve doğrula"]
    ekle = next(s for s in yaz.splitlines() if s.strip().startswith("for f in"))
    assert "archive/tuik.duckdb" not in ekle and "archive/research.duckdb" not in ekle
    assert "git add -A archive/hazine" in yaz
    # sıra: Parquet yaz < eski-yerinde < kapı < commit
    adlar = [s.get("name", "") for s in steps]
    i = [next(n for n, ad in enumerate(adlar) if ad.startswith(p)) for p in
         ("Parquet yaz ve doğrula (server-sync", "Eski research.duckdb geri dönüş", "data yazım kapısı (server-sync",
          "data dalına yaz ve doğrula")]
    assert i == sorted(i)
    birlestir = run["hedef ilerlemesi (vizyon hedefleri, günlük)"]
    assert "python -m app.consistency shrink --archive memory-data/archive/research.duckdb --no-enforce" in birlestir


def _shrink(a, *ek):
    return subprocess.run([sys.executable, "-P", "-m", "app.consistency", "shrink", "--archive", str(a),
                           "--limit", "0", "--hard-limit", "100", *ek], cwd=KOK, env=_env(),
                          capture_output=True, text=True, timeout=180)


def test_shrink_no_enforce_sinir_ustunu_uyariya_cevirir_ozgun_dosya_korunur(tmp_path):
    a = tmp_path / "research.duckdb"
    _research(a)
    once = a.read_bytes()
    r = _shrink(a)
    assert r.returncode != 0 and "Sıkıştırma sonrası boyut sınırı aşıldı" in r.stderr
    r = _shrink(a, "--no-enforce")
    assert r.returncode == 0, r.stderr
    assert "::warning::Çalışma kopyası sıkıştırma sonrası sınır üstünde" in r.stdout
    assert a.read_bytes() == once
