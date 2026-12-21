"""PR-1 ortak yazar geçişi: server-sync ve source-intake (persist-memory) Parquet + MANIFEST.json'u birlikte yetkili yapar.

Eski archive/research.duckdb data dalında geri dönüş kopyası olarak kalır; çalışma kopyası 90 MB'ı aşsa da
data dalına yalnız Parquet yazılır; 90 MB üstü / WAL'lı / yarım dosya data-kapisi ile reddedilir.
"""
import os
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest
import yaml

from app import hazine_store as hs

KOK = Path(__file__).resolve().parents[1]
SYNC = KOK / ".github/workflows/server-sync.yml"
INTAKE = KOK / ".github/workflows/source-intake.yml"


def _steps(wf, job):
    return yaml.safe_load(wf.read_text(encoding="utf-8"))["jobs"][job]["steps"]


def _idx(steps, prefix):
    return next(i for i, s in enumerate(steps) if (s.get("name") or "").startswith(prefix))


def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def _cli(*args, cwd=KOK):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env["PYTHONPATH"] = str(KOK)
    return subprocess.run([sys.executable, "-P", "-m", "app.hazine_store", *map(str, args)], cwd=cwd,
                          env=env, capture_output=True, text=True, timeout=180)


def _db(path, ek=0, onek="r"):
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS server_runs (id VARCHAR PRIMARY KEY, payload JSON)")
        db.execute("CREATE TABLE IF NOT EXISTS intake_versions (identity VARCHAR PRIMARY KEY, v VARCHAR)")
        db.execute("INSERT OR IGNORE INTO intake_versions VALUES ('a', NULL), ('b', 'x')")
        if ek:
            db.execute("INSERT OR IGNORE INTO server_runs SELECT ? || i, '{\"i\": ' || i || '}' FROM range(?) t(i)", [onek, ek])
        db.execute("CHECKPOINT")


def _data_deposu(tmp_path):
    """data dalını taklit eden yerel git deposu: archive/research.duckdb geri dönüş kopyası."""
    work = tmp_path / "memory-data"
    (work / "archive").mkdir(parents=True)
    _git(work, "init", "-q")
    _git(work, "config", "user.email", "t@example.com")
    _git(work, "config", "user.name", "t")
    _db(work / "archive/research.duckdb")
    _git(work, "add", "archive/research.duckdb")
    _git(work, "commit", "-q", "-m", "legacy")
    return work


# --- iş akışı sözleşmesi -----------------------------------------------------------------------------------------

def test_iki_yazar_ayni_parquet_sozlesmesini_kullanir():
    for wf, job in ((SYNC, "sync"), (SYNC, "livestock-archive"), (INTAKE, "persist-memory")):
        text = "\n".join(str(s.get("run", "")) for s in _steps(wf, job))
        assert "app.hazine_store calisma-ac" in text, (wf.name, job)
        assert "app.hazine_store parquet-yaz" in text, (wf.name, job)
        assert "app.hazine_store eski-yerinde" in text, (wf.name, job)
        assert "app.hazine_store data-kapisi" in text and "--parquet-zorunlu research" in text, (wf.name, job)
        assert "git add archive/research.duckdb" not in text, (wf.name, job)
        assert "git add -A archive/hazine" in text, (wf.name, job)


def test_sira_calisma_ac_sonra_parquet_sonra_geri_al_sonra_kapi_sonra_commit():
    for wf, job, commit in ((SYNC, "sync", "data dalına yaz ve doğrula"),
                            (SYNC, "livestock-archive", "data dalına yaz ve doğrula"),
                            (INTAKE, "persist-memory", "Commit and push archive")):
        steps = _steps(wf, job)
        ac = _idx(steps, "Çalışma kopyasını aç")
        yaz = _idx(steps, "Parquet yaz ve doğrula")
        geri = _idx(steps, "Eski research.duckdb geri dönüş")
        kapi = _idx(steps, "data yazım kapısı")
        c = _idx(steps, commit)
        assert ac < yaz < geri < kapi < c, (wf.name, job)
        for i in (yaz, geri, kapi):
            assert not steps[i].get("continue-on-error"), (wf.name, job, steps[i].get("name"))


def test_ayni_kilit_grubu_korunur():
    sync = yaml.safe_load(SYNC.read_text(encoding="utf-8"))
    intake = yaml.safe_load(INTAKE.read_text(encoding="utf-8"))
    assert sync["concurrency"]["group"] == "agroengine-durable-data"
    assert intake["jobs"]["persist-memory"]["concurrency"]["group"] == "agroengine-durable-data"
    assert sync["concurrency"]["cancel-in-progress"] is False


def test_intake_okumasi_parquet_manifest_varsa_parquetten():
    text = INTAKE.read_text(encoding="utf-8")
    assert "python -m app.hazine_store hazirla memory-data/archive pilot-output/research.duckdb --ad research" in text
    assert "cp memory-data/archive/research.duckdb pilot-output/research.duckdb" not in text


def test_diger_is_akislari_henuz_degismedi():
    bagli = sorted(p.name for p in (KOK / ".github/workflows").glob("*.yml")
                   if "app.hazine_store" in p.read_text(encoding="utf-8"))
    assert bagli == ["server-sync.yml", "source-intake.yml"]


# --- uçtan uca yerel data deposu ------------------------------------------------------------------------------

def _yazici_turu(work, ek, onek="r"):
    """İş akışındaki yazıcı turu: calisma-ac -> yaz -> parquet-yaz -> gecis-dogrula -> eski-yerinde -> data-kapisi."""
    a = work / "archive"
    r = _cli("calisma-ac", a, "--ad", "research")
    assert r.returncode == 0, r.stderr
    kaynak = r.stdout
    _db(a / "research.duckdb", ek=ek, onek=onek)
    for cmd in (("parquet-yaz", a, "--ad", "research"), ("gecis-dogrula", a, "--ad", "research"),
                ("eski-yerinde", a, "--ad", "research"), ("data-kapisi", a, "--parquet-zorunlu", "research")):
        r = _cli(*cmd)
        assert r.returncode == 0, (cmd, r.stdout, r.stderr)
    return kaynak


def test_ilk_calisma_eskiden_baslar_sonraki_parquetten_ve_eski_dosya_degismez(tmp_path):
    work = _data_deposu(tmp_path)
    legacy = (work / "archive/research.duckdb").read_bytes()
    assert '"kaynak": "duckdb"' in _yazici_turu(work, 5)  # manifest yok: eski DuckDB'den
    assert (work / "archive/research.duckdb").read_bytes() == legacy
    _git(work, "add", "-A", "archive/hazine")
    _git(work, "commit", "-q", "-m", "parquet 1")
    assert '"kaynak": "parquet"' in _yazici_turu(work, 3, "s")  # sonraki yazar Parquet'ten açar
    assert (work / "archive/research.duckdb").read_bytes() == legacy
    durum = _git(work, "status", "--short")
    assert "research.duckdb" not in durum
    # iki yazarın toplamı korunur: 5 + 3 server_runs
    geri = tmp_path / "geri.duckdb"
    hs.kur(work / "archive/hazine", geri, "research")
    with duckdb.connect(str(geri), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM server_runs").fetchone()[0] == 8


def test_calisma_kopyasi_90mb_assa_da_data_dalina_yalniz_parquet_gider(tmp_path):
    work = _data_deposu(tmp_path)
    a = work / "archive"
    assert _cli("calisma-ac", a).returncode == 0
    _db(a / "research.duckdb", ek=5)
    with open(a / "research.duckdb", "r+b") as f:
        f.truncate(hs.DATA_DOSYA_SINIRI + 1)  # seyrek: çalışma kopyası sınır üstü
    # parquet-yaz seyrek kısmı okuyamaz; bu yüzden sınırı kapıda ayrıca sına
    with open(a / "research.duckdb", "r+b") as f:
        f.truncate((a / "research.duckdb").stat().st_size)
    _db(a / "research.duckdb", ek=2)
    assert _cli("parquet-yaz", a).returncode == 0
    buyuk = a / "research.duckdb"
    with open(buyuk, "r+b") as f:
        f.truncate(hs.DATA_DOSYA_SINIRI + 1)
    kapi = _cli("data-kapisi", a, "--parquet-zorunlu", "research")
    assert kapi.returncode == 1 and "SINIR_USTU" in kapi.stderr  # geri alınmadan kapı reddeder
    assert _cli("eski-yerinde", a).returncode == 0
    assert buyuk.stat().st_size < hs.DATA_DOSYA_SINIRI
    assert _cli("data-kapisi", a, "--parquet-zorunlu", "research").returncode == 0


def test_parquet_yazimi_kesilirse_onceki_hazine_korunur(tmp_path, monkeypatch):
    work = _data_deposu(tmp_path)
    a = work / "archive"
    _yazici_turu(work, 5)
    once = {p.relative_to(a).as_posix(): p.read_bytes() for p in a.rglob("*") if p.is_file()}
    _cli("calisma-ac", a)
    _db(a / "research.duckdb", ek=4, onek="k")

    def bozuk(*_):
        raise OSError("disk dolu")

    monkeypatch.setattr(hs, "_manifest_yaz", bozuk)
    with pytest.raises(OSError):
        hs.parquet_yaz(a, "research")
    monkeypatch.undo()
    assert {p.relative_to(a).as_posix(): p.read_bytes() for p in a.rglob("*") if p.is_file()
            and p.name != "research.duckdb"} == {k: v for k, v in once.items() if k != "research.duckdb"}


def test_commit_edilmis_wal_veya_yarim_dosya_kapiyi_gecemez(tmp_path):
    work = _data_deposu(tmp_path)
    a = work / "archive"
    _yazici_turu(work, 1)
    (a / "research.duckdb.wal").write_bytes(b"w")
    r = _cli("data-kapisi", a)
    assert r.returncode == 1 and "WAL_VAR" in r.stderr
