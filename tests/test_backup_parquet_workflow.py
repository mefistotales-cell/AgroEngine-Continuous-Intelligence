"""Parquet 2. adım PR-3: backup.yml + backup_verify.py Parquet + MANIFEST.json yedeği ve geri yükleme provası."""
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import duckdb
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import backup_verify as bv  # noqa: E402
from app import hazine_store  # noqa: E402

WF = ROOT / ".github/workflows/backup.yml"


def _temiz_env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env["PYTHONPATH"] = str(ROOT)
    return env


def _db(path, n=2, tablo="intake_versions"):
    con = duckdb.connect(str(path))
    con.execute(f"CREATE TABLE {tablo} (id INTEGER PRIMARY KEY, v VARCHAR)")
    for i in range(n):
        con.execute(f"INSERT INTO {tablo} VALUES (?, ?)", [i, None if i == 1 else f"d{i}"])
    con.execute("CREATE TABLE intake_sightings (id INTEGER PRIMARY KEY)")
    con.execute("INSERT INTO intake_sightings VALUES (1)")
    con.execute("CHECKPOINT")
    con.close()


def _arsiv(tmp_path, parquet=True, eski_satir=2, yeni_satir=5):
    """data dalı archive/ taklidi. parquet=True ise hazine yeni veriyi, eski research.duckdb donmuş eski veriyi tutar."""
    a = tmp_path / "archive"
    a.mkdir()
    _db(a / "research.duckdb", n=eski_satir)
    _db(a / "tuik.duckdb", n=3, tablo="tuik_observations")
    _db(a / "consistency.duckdb", n=4, tablo="consistency_checks")
    (a / "gaps-registry.json").write_text(json.dumps({"gaps": []}))
    if parquet:
        guncel = tmp_path / "guncel.duckdb"
        _db(guncel, n=yeni_satir)
        hazine_store.yaz(guncel, a / "hazine", "research")
    return a


def _yedek_hazirla(archive, backup):
    """backup.yml'deki 'Yedek paketini hazırla' adımının kopyalama kısmını gerçek bash ile çalıştırır."""
    wf = yaml.safe_load(WF.read_text(encoding="utf-8"))
    adim = next(s for s in wf["jobs"]["backup"]["steps"] if s.get("name", "").startswith("Yedek paketini hazırla"))
    run = adim["run"]
    kopya = run[:run.index("python scripts/backup_verify.py manifest backup")]
    backup.mkdir()
    betik = f'cd "{backup.parent}"\n' + kopya.replace("data-branch/archive", str(archive))
    r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", betik], capture_output=True, text=True, env=_temiz_env())
    return r


def _paketle_ve_ac(backup, restore):
    tar = backup.parent / "paket.tar.gz"
    with tarfile.open(tar, "w:gz") as t:
        for p in sorted(backup.iterdir()):
            t.add(p, arcname=p.name)
    restore.mkdir()
    with tarfile.open(tar) as t:
        t.extractall(restore, filter="data")


def _cli(cmd, folder):
    return subprocess.run([sys.executable, str(ROOT / "scripts/backup_verify.py"), cmd, str(folder)],
                          capture_output=True, text=True, cwd=ROOT, env=_temiz_env())


def _tur(tmp_path, archive):
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    r = _yedek_hazirla(archive, backup)
    assert r.returncode == 0, r.stdout + r.stderr
    m = _cli("manifest", backup)
    assert m.returncode == 0, m.stdout + m.stderr
    _paketle_ve_ac(backup, restore)
    return backup, restore, _cli("verify", restore)


# --- YAML yapısı ---------------------------------------------------------------------------------------------

def test_workflow_parquet_hazine_yedeklenir_ve_main_korumasi_durur():
    metin = WF.read_text(encoding="utf-8")
    wf = yaml.safe_load(metin)
    assert "data-branch/archive/hazine/MANIFEST.json" in metin
    assert "cp -a data-branch/archive/hazine backup/hazine" in metin
    assert "restore/hazine/MANIFEST.json" in metin
    yayin = next(s for s in wf["jobs"]["backup"]["steps"] if s.get("name", "").startswith("Yedeği yayınla"))
    assert yayin["if"] == "github.event_name != 'pull_request' && github.ref == 'refs/heads/main'"
    for db in ("tuik.duckdb", "consistency.duckdb"):
        assert db in metin
    assert "şifresiz paket yüklenmez" in metin
    geri = next(s for s in wf["jobs"]["backup"]["steps"] if s.get("name", "").startswith("Geri yükleme testi"))
    assert "python scripts/backup_verify.py verify restore" in geri["run"]


# --- Parquet yolu --------------------------------------------------------------------------------------------

def test_parquet_yedegi_manifest_ve_tum_parquetleri_icerir_ve_kur_ile_dogrulanir(tmp_path):
    archive = _arsiv(tmp_path)
    backup, restore, v = _tur(tmp_path, archive)
    assert (backup / "hazine" / "MANIFEST.json").is_file()
    kaynak = sorted(p.relative_to(archive).as_posix() for p in (archive / "hazine").rglob("*") if p.is_file())
    assert sorted(p.relative_to(backup).as_posix() for p in (backup / "hazine").rglob("*") if p.is_file()) == kaynak
    m = json.loads((backup / "manifest.json").read_text())
    assert m["parquet"] == {"research": True, "eski_research_duckdb": True}
    assert set(kaynak) <= set(m["files"])
    assert m["tables"]["intake_versions"] == 5  # Parquet'teki güncel veri; donmuş eski dosyada 2
    assert v.returncode == 0, v.stdout + v.stderr
    out = json.loads(v.stdout.strip().splitlines()[-1])
    assert out["kaynak"] == "parquet" and out["restored_tables"]["intake_versions"] == 5 and out["problems"] == []
    assert (restore / "tuik.duckdb").is_file() and (restore / "consistency.duckdb").is_file()


def test_donmus_research_degisse_de_parquet_dogrulamasi_guncel_veriyi_olcer(tmp_path):
    archive = _arsiv(tmp_path, eski_satir=1, yeni_satir=6)
    _, _, v = _tur(tmp_path, archive)
    out = json.loads(v.stdout.strip().splitlines()[-1])
    assert v.returncode == 0 and out["restored_tables"]["intake_versions"] == 6


def test_geri_yuklemede_parquet_bozuksa_donmus_duckdb_saglam_olsa_da_duser(tmp_path):
    archive = _arsiv(tmp_path)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    assert _cli("manifest", backup).returncode == 0
    _paketle_ve_ac(backup, restore)
    next((restore / "hazine" / "research").glob("*.parquet")).write_bytes(b"bozuk")
    v = _cli("verify", restore)
    assert v.returncode != 0 and "Geri yükleme doğrulanamadı" in (v.stderr + v.stdout)


def test_geri_yuklemede_hazine_eksikse_duser(tmp_path):
    archive = _arsiv(tmp_path)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    assert _cli("manifest", backup).returncode == 0
    _paketle_ve_ac(backup, restore)
    shutil.rmtree(restore / "hazine")
    v = _cli("verify", restore)
    assert v.returncode != 0 and "hazine/" in (v.stdout + v.stderr)


def test_geri_yuklemede_kur_icerik_ozeti_tutmazsa_duser(tmp_path):
    archive = _arsiv(tmp_path)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    assert _cli("manifest", backup).returncode == 0
    _paketle_ve_ac(backup, restore)
    hm = restore / "hazine" / "MANIFEST.json"
    m = json.loads(hm.read_text())
    m["veritabanlari"]["research"]["tablolar"]["intake_versions"]["satir"] += 1
    hm.write_text(json.dumps(m))
    # Dosya özeti de değiştiği için iki nedenle düşer; kur hatası ayrıca doğrudan sınanır.
    assert _cli("verify", restore).returncode != 0
    with pytest.raises(SystemExit, match="kurulamadı"):
        bv.parquet_research_kur(restore, tmp_path / "x.duckdb")


def test_parquet_varken_eski_research_duckdb_olmasa_da_yedek_calisir(tmp_path):
    archive = _arsiv(tmp_path)
    (archive / "research.duckdb").unlink()
    backup, _, v = _tur(tmp_path, archive)
    assert json.loads((backup / "manifest.json").read_text())["parquet"]["eski_research_duckdb"] is False
    assert v.returncode == 0, v.stdout + v.stderr


def test_yarim_hazine_manifestsiz_yedeklenmez(tmp_path):
    archive = _arsiv(tmp_path)
    (archive / "hazine" / "MANIFEST.json").unlink()
    r = _yedek_hazirla(archive, tmp_path / "backup")
    assert r.returncode != 0 and "MANIFEST.json yok" in r.stdout


def test_hazine_altinda_beklenmeyen_dosya_reddedilir(tmp_path):
    archive = _arsiv(tmp_path)
    backup = tmp_path / "backup"
    assert _yedek_hazirla(archive, backup).returncode == 0
    (backup / "hazine" / "research.duckdb.wal").write_bytes(b"x")
    m = _cli("manifest", backup)
    assert m.returncode != 0 and "beklenmeyen" in (m.stderr + m.stdout)


# --- Eski yol (manifest yok) ----------------------------------------------------------------------------------

def test_manifest_yoksa_eski_davranis_korunur(tmp_path):
    archive = _arsiv(tmp_path, parquet=False)
    backup, _, v = _tur(tmp_path, archive)
    assert not (backup / "hazine").exists()
    m = json.loads((backup / "manifest.json").read_text())
    assert "parquet" not in m and m["tables"]["intake_versions"] == 2
    assert v.returncode == 0, v.stdout + v.stderr
    assert json.loads(v.stdout.strip().splitlines()[-1])["kaynak"] == "eski_duckdb"


def test_manifest_yoksa_research_eksik_yedek_duser(tmp_path):
    archive = _arsiv(tmp_path, parquet=False)
    (archive / "research.duckdb").unlink()
    r = _yedek_hazirla(archive, tmp_path / "backup")
    assert r.returncode != 0


# --- #546 sonrası: tuik de Parquet'ten yedeklenir ve doğrulanır ---

def _tuik_parquet_arsiv(tmp_path):
    """research ve tuik Parquet'te; data dalındaki tuik.duckdb donmuş eski kopya (3 satır), güncel tuik 7 satır."""
    a = _arsiv(tmp_path)
    guncel_tuik = tmp_path / "guncel-tuik.duckdb"
    _db(guncel_tuik, n=7, tablo="tuik_observations")
    hazine_store.yaz(guncel_tuik, a / "hazine", "tuik")
    return a


def test_tuik_parquet_yedeklenir_ve_guncel_veriyle_dogrulanir(tmp_path):
    a = _tuik_parquet_arsiv(tmp_path)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(a, backup).returncode == 0
    m = bv.manifest(backup)
    assert m["parquet"]["tuik"] is True and "tuik@parquet" in m["profiles"]
    assert m["profiles"]["tuik@parquet"]["tuik_observations"]["rows"] == 7  # donmuş kopya 3 satır; yetkili Parquet 7
    _paketle_ve_ac(backup, restore)
    r = _cli("verify", restore)
    assert r.returncode == 0, r.stdout + r.stderr


def test_tuik_parquet_bozuksa_donmus_duckdb_saglam_olsa_da_duser(tmp_path):
    a = _tuik_parquet_arsiv(tmp_path)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(a, backup).returncode == 0
    bv.manifest(backup)
    _paketle_ve_ac(backup, restore)
    bozulacak = next((restore / "hazine" / "tuik").glob("*.parquet"))
    bozulacak.write_bytes(b"bozuk")
    r = _cli("verify", restore)
    assert r.returncode != 0 and ("tuik" in r.stdout + r.stderr)


def test_tuik_parquet_yoksa_eski_davranis(tmp_path):
    """Yalnız research Parquet'teyse (#546 öncesi) tuik eskisi gibi .duckdb profiliyle doğrulanır."""
    a = _arsiv(tmp_path)
    backup = tmp_path / "backup"
    assert _yedek_hazirla(a, backup).returncode == 0
    m = bv.manifest(backup)
    assert "tuik" not in m["parquet"] and "tuik.duckdb" in m["profiles"]
