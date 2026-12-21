"""consistency kayıpsız geri yükleme testi ve stres-rapor zamanlayıcı kapatma denetimi (21 Aralık 2026).

`consistency.duckdb` (#552 ile Parquet'e taşındı) için bağımsız yedekleme → bozma/silme → geri yükleme
döngüsünün satır, şema, birincil anahtar ve içerik parmak izi bazında kayıpsız olduğunu doğrular.
Ayrıca `.github/workflows/stres-rapor.yml` iş akışının zamanlayıcı olmadan yalnız elle çalıştığını denetler.
"""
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

BACKUP_WF = ROOT / ".github/workflows/backup.yml"
STRES_WF = ROOT / ".github/workflows/stres-rapor.yml"


def _temiz_env():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env["PYTHONPATH"] = str(ROOT)
    return env


def _research_db(path, n=3):
    with duckdb.connect(str(path)) as con:
        con.execute("CREATE TABLE intake_versions (id INTEGER PRIMARY KEY, v VARCHAR)")
        for i in range(n):
            con.execute("INSERT INTO intake_versions VALUES (?, ?)", [i, f"r{i}"])
        con.execute("CREATE TABLE intake_sightings (id INTEGER PRIMARY KEY)")
        con.execute("INSERT INTO intake_sightings VALUES (1)")
        con.execute("CHECKPOINT")


def _tuik_db(path, n=2):
    with duckdb.connect(str(path)) as con:
        con.execute("CREATE TABLE tuik_observations (id INTEGER PRIMARY KEY, v VARCHAR)")
        for i in range(n):
            con.execute("INSERT INTO tuik_observations VALUES (?, ?)", [i, f"t{i}"])
        con.execute("CHECKPOINT")


def _consistency_db(path, checks_n=6, untested_n=3):
    """Üretim MANIFEST şemasıyla birebir uyumlu consistency.duckdb (4 tablo, JSON + TIMESTAMP + bileşik PK)."""
    with duckdb.connect(str(path)) as con:
        con.execute(
            'CREATE TABLE consistency_checks("key" VARCHAR PRIMARY KEY, "source" VARCHAR, '
            'province VARCHAR, product_code VARCHAR, product_name VARCHAR, product VARCHAR, '
            '"year" VARCHAR, metric VARCHAR, unit VARCHAR, "value" VARCHAR, status VARCHAR, '
            "tests JSON, reason VARCHAR, file_sha VARCHAR, checked_at TIMESTAMP)"
        )
        con.execute("CREATE TABLE consistency_counts(status VARCHAR PRIMARY KEY, n BIGINT)")
        con.execute(
            'CREATE TABLE consistency_untested_cells(province VARCHAR, product VARCHAR, '
            '"year" VARCHAR, metric VARCHAR, n BIGINT, PRIMARY KEY(province, product, "year", metric))'
        )
        con.execute("CREATE TABLE consistency_untested_reasons(reason VARCHAR PRIMARY KEY, n BIGINT)")

        statuses = ("eslesti", "kalan", "sicrama")
        for i in range(checks_n):
            st = statuses[i % len(statuses)]
            con.execute(
                "INSERT INTO consistency_checks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                [
                    f"chk-{i:04d}",
                    "medas",
                    "Mersin" if i % 2 == 0 else "Adana",
                    f"P{i:02d}",
                    "Buğday" if i % 2 == 0 else "Mısır",
                    "bugday" if i % 2 == 0 else "misir",
                    str(2020 + (i % 5)),
                    "verim",
                    "kg/da",
                    f"{450 + i * 10}",
                    st,
                    json.dumps({"diff_pct": round(i * 0.5, 2), "ok": st == "eslesti"}),
                    None if st == "eslesti" else f"neden-{i}",
                    f"sha{i:08x}",
                    f"2026-12-21 13:44:{i % 60:02d}",
                ],
            )
        con.execute("INSERT INTO consistency_counts VALUES ('eslesti', ?), ('kalan', ?), ('sicrama', ?), ('test_edilemedi', ?)",
                    [checks_n // 3 + (1 if checks_n % 3 > 0 else 0),
                     checks_n // 3 + (1 if checks_n % 3 > 1 else 0),
                     checks_n // 3,
                     untested_n])
        for i in range(untested_n):
            con.execute(
                "INSERT INTO consistency_untested_cells VALUES (?, ?, ?, ?, ?)",
                ["Mersin", f"urun-{i}", str(2021 + i), "uretim", i + 1],
            )
        con.execute("INSERT INTO consistency_untested_reasons VALUES ('eksik_seri', ?), ('tek_yil', 1)", [untested_n])
        con.execute("CHECKPOINT")


def _arsiv_hazirla(tmp_path, consistency_parquet=True, eski_n=2, guncel_n=9):
    """data dalı archive/ taklidi: research, tuik ve consistency (donmuş .duckdb + yetkili Parquet)."""
    archive = tmp_path / "archive"
    archive.mkdir()
    _research_db(archive / "research.duckdb", n=2)
    _tuik_db(archive / "tuik.duckdb", n=2)
    _consistency_db(archive / "consistency.duckdb", checks_n=eski_n, untested_n=1)
    (archive / "gaps-registry.json").write_text(json.dumps({"gaps": []}), encoding="utf-8")

    guncel_res = tmp_path / "src-research.duckdb"
    guncel_tuik = tmp_path / "src-tuik.duckdb"
    guncel_cons = tmp_path / "src-consistency.duckdb"
    _research_db(guncel_res, n=4)
    _tuik_db(guncel_tuik, n=5)
    _consistency_db(guncel_cons, checks_n=guncel_n, untested_n=4)

    hazine_store.yaz(guncel_res, archive / "hazine", "research")
    hazine_store.yaz(guncel_tuik, archive / "hazine", "tuik")
    if consistency_parquet:
        hazine_store.yaz(guncel_cons, archive / "hazine", "consistency")
    return archive, guncel_cons


def _yedek_hazirla(archive, backup):
    wf = yaml.safe_load(BACKUP_WF.read_text(encoding="utf-8"))
    adim = next(s for s in wf["jobs"]["backup"]["steps"] if s.get("name", "").startswith("Yedek paketini hazırla"))
    run = adim["run"]
    kopya = run[:run.index("python scripts/backup_verify.py manifest backup")]
    backup.mkdir()
    betik = f'cd "{backup.parent}"\n' + kopya.replace("data-branch/archive", str(archive))
    return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", betik],
                          capture_output=True, text=True, env=_temiz_env())


def _paketle_ve_ac(backup, restore):
    tar = backup.parent / "consistency-backup.tar.gz"
    with tarfile.open(tar, "w:gz") as t:
        for p in sorted(backup.iterdir()):
            t.add(p, arcname=p.name)
    restore.mkdir()
    with tarfile.open(tar) as t:
        t.extractall(restore, filter="data")


def _cli(cmd, folder):
    return subprocess.run([sys.executable, str(ROOT / "scripts/backup_verify.py"), cmd, str(folder)],
                          capture_output=True, text=True, cwd=ROOT, env=_temiz_env())


def test_consistency_kayipsiz_yedek_bozma_ve_geri_yukleme(tmp_path):
    """Yedek -> orijinal arşivi boz/sil -> geri yükle -> verify PASS ve tüm 4 tabloda birebir satır/şema/parmak izi."""
    archive, orijinal_cons = _arsiv_hazirla(tmp_path, consistency_parquet=True, eski_n=2, guncel_n=9)
    orijinal_profil = bv.profile(orijinal_cons)

    backup = tmp_path / "backup"
    restore = tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    m = bv.manifest(backup)
    assert m["parquet"]["consistency"] is True
    assert "consistency@parquet" in m["profiles"]
    assert m["profiles"]["consistency@parquet"] == orijinal_profil
    assert m["profiles"]["consistency@parquet"]["consistency_checks"]["rows"] == 9  # donmuş kopya 2; yetkili Parquet 9

    _paketle_ve_ac(backup, restore)

    # Felaket/kayıp simülasyonu: orijinal çalışma arşivi tamamen silinir.
    shutil.rmtree(archive)
    assert not archive.exists()

    # Bağımsız geri yükleme doğrulaması geçmelidir.
    v = _cli("verify", restore)
    assert v.returncode == 0, v.stdout + v.stderr
    out = json.loads(v.stdout.strip().splitlines()[-1])
    assert out["kaynak"] == "parquet" and out["problems"] == []

    # Geri yüklenen hazineden consistency.duckdb yeniden kurulur ve orijinalle birebir karşılaştırılır.
    geri_db = tmp_path / "geri-consistency.duckdb"
    hazine_store.kur(restore / "hazine", geri_db, "consistency")
    geri_profil = bv.profile(geri_db)
    assert geri_profil == orijinal_profil
    assert bv.compare_profiles("consistency@parquet", orijinal_profil, geri_profil) == []

    # Satır düzeyinde çift yönlü EXCEPT farkı: her 4 tabloda tam 0 fark (kayıpsız).
    with duckdb.connect() as con:
        con.execute(f"ATTACH '{orijinal_cons}' AS kaynak (READ_ONLY)")
        con.execute(f"ATTACH '{geri_db}' AS geri (READ_ONLY)")
        for tablo in ("consistency_checks", "consistency_counts", "consistency_untested_cells", "consistency_untested_reasons"):
            eksik = con.execute(f"SELECT count(*) FROM (SELECT * FROM kaynak.{tablo} EXCEPT SELECT * FROM geri.{tablo})").fetchone()[0]
            fazla = con.execute(f"SELECT count(*) FROM (SELECT * FROM geri.{tablo} EXCEPT SELECT * FROM kaynak.{tablo})").fetchone()[0]
            assert eksik == 0 and fazla == 0, f"{tablo}: eksik={eksik}, fazla={fazla}"


def test_consistency_parquet_bozulursa_donmus_duckdb_saglam_olsa_da_duser(tmp_path):
    archive, _ = _arsiv_hazirla(tmp_path, consistency_parquet=True)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    bv.manifest(backup)
    _paketle_ve_ac(backup, restore)
    (restore / "hazine" / "consistency" / "consistency_checks.parquet").write_bytes(b"bozuk-parquet")
    r = _cli("verify", restore)
    assert r.returncode != 0 and "consistency" in (r.stdout + r.stderr)


def test_consistency_parquet_eksikse_geri_yukleme_duser(tmp_path):
    archive, _ = _arsiv_hazirla(tmp_path, consistency_parquet=True)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    bv.manifest(backup)
    _paketle_ve_ac(backup, restore)
    (restore / "hazine" / "consistency" / "consistency_untested_cells.parquet").unlink()
    r = _cli("verify", restore)
    assert r.returncode != 0 and "consistency_untested_cells.parquet" in (r.stdout + r.stderr)


def test_consistency_manifest_satir_oynamasi_kur_ve_verify_reddeder(tmp_path):
    archive, _ = _arsiv_hazirla(tmp_path, consistency_parquet=True)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    bv.manifest(backup)
    _paketle_ve_ac(backup, restore)
    hm = restore / "hazine" / "MANIFEST.json"
    veri = json.loads(hm.read_text(encoding="utf-8"))
    veri["veritabanlari"]["consistency"]["tablolar"]["consistency_checks"]["satir"] += 1
    hm.write_text(json.dumps(veri), encoding="utf-8")
    assert _cli("verify", restore).returncode != 0
    with pytest.raises(SystemExit, match="kurulamadı"):
        bv.parquet_kur(restore, tmp_path / "bozuk.duckdb", "consistency")


def test_consistency_parquet_yoksa_eski_duckdb_profili_korunur(tmp_path):
    archive, _ = _arsiv_hazirla(tmp_path, consistency_parquet=False, eski_n=3)
    backup, restore = tmp_path / "backup", tmp_path / "restore"
    assert _yedek_hazirla(archive, backup).returncode == 0
    m = bv.manifest(backup)
    assert "consistency" not in m["parquet"] and "consistency.duckdb" in m["profiles"]
    assert m["profiles"]["consistency.duckdb"]["consistency_checks"]["rows"] == 3
    _paketle_ve_ac(backup, restore)
    assert _cli("verify", restore).returncode == 0


def test_stres_rapor_zamanlayici_kapali_yalniz_elle():
    """stres-rapor.yml zamanlanmış uyarı/hata üretmez; yalnız elle (workflow_dispatch) tetiklenebilir."""
    wf = yaml.safe_load(STRES_WF.read_text(encoding="utf-8"))
    on_blok = wf.get("on", wf.get(True))  # PyYAML 'on' anahtarını bool True okuyabilir
    assert isinstance(on_blok, dict)
    assert "workflow_dispatch" in on_blok
    assert "schedule" not in on_blok
