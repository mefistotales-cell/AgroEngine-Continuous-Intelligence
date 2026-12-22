"""Parquet geçiş sözleşmesi (PR-1): çift biçimli okuma, gidiş-dönüş, tekrarlanabilirlik, kesinti, 90 MB kapısı."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

from app import hazine_store as hg
from app import hazine_store as hs

KOK = Path(__file__).resolve().parents[1]


def _arsiv_dizini(tmp_path, ad="research"):
    d = tmp_path / "archive"
    d.mkdir()
    with duckdb.connect(str(d / f"{ad}.duckdb")) as db:
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, recorded TIMESTAMPTZ, "
                   "payload JSON, tags VARCHAR[], meta MAP(VARCHAR, VARCHAR), score DOUBLE, origin VARCHAR, "
                   "PRIMARY KEY (kind, key, digest))")
        db.execute("INSERT INTO knowledge_entries VALUES "
                   "('research', 'a', 'd1', '2026-12-10 10:00:00+03', '{\"x\": 1}', ['yem'], MAP {'k': 'v'}, 1.5, 'science'), "
                   "('research', 'b', 'd2', NULL, NULL, [], MAP {}, NULL, NULL), "
                   "('technology', 'c', 'd3', '2026-12-09 00:00:00+00', '[1, 2]', ['a', NULL], MAP {'ü': 'ş'}, -0.25, 'agtech')")
        db.execute("CREATE TABLE intake_sightings (id BIGINT PRIMARY KEY, seen DATE, ok BOOLEAN, note VARCHAR)")
        db.execute("INSERT INTO intake_sightings SELECT i, DATE '2026-01-01' + i::INTEGER, i % 2 = 0, "
                   "CASE WHEN i % 7 = 0 THEN NULL ELSE 'n' || i END FROM range(500) t(i)")
        db.execute("CREATE TABLE bos_tablo (id INTEGER PRIMARY KEY, v VARCHAR)")
        db.execute("CHECKPOINT")
    return d


def _durum(d):
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(Path(d).rglob("*")) if p.is_file()}


def _degistir(p):
    with duckdb.connect(str(p)) as db:
        db.execute("INSERT INTO knowledge_entries (kind, key, digest) VALUES ('research', 'yeni', 'd9')")
        db.execute("UPDATE intake_sightings SET ok = NOT ok WHERE id < 3")
        db.execute("CHECKPOINT")


def test_parquet_yokken_eski_duckdb_kopyalanir(tmp_path):
    d = _arsiv_dizini(tmp_path)
    hedef = tmp_path / "calisma" / "research.duckdb"
    out = hg.hazirla(d, hedef)
    assert out["kaynak"] == "duckdb" and out["tablo"] == 3 and out["satir"] == 503
    assert hedef.read_bytes() == (d / "research.duckdb").read_bytes()


def test_parquet_varsa_parquetten_kurulur_ve_icerik_ayni(tmp_path):
    d = _arsiv_dizini(tmp_path)
    hg.parquet_yaz(d)
    hedef = tmp_path / "research.duckdb"
    out = hg.hazirla(d, hedef, eski_ile_karsilastir=True)
    assert out["kaynak"] == "parquet" and out["eski_ile_karsilastirma"] == "ayni"
    assert hs.sorgu_karsilastir(d / "research.duckdb", hedef) == []
    assert not Path(str(hedef) + ".wal").exists()


def test_kismi_gecis_parquet_eski_ile_farkliysa_durur_hedef_olusmaz(tmp_path):
    d = _arsiv_dizini(tmp_path)
    hg.parquet_yaz(d)
    _degistir(d / "research.duckdb")  # bir yazıcı yalnız eski DuckDB'yi güncelledi
    hedef = tmp_path / "research.duckdb"
    with pytest.raises(hg.GecisHatasi, match="tutmuyor"):
        hg.hazirla(d, hedef, eski_ile_karsilastir=True)
    assert not hedef.exists()
    assert not [p for p in tmp_path.iterdir() if p.name.endswith(".hazirlaniyor")]


def test_istenen_kaynak_yoksa_durur(tmp_path):
    d = _arsiv_dizini(tmp_path)
    with pytest.raises(hg.GecisHatasi, match="Parquet hazine yok"):
        hg.hazirla(d, tmp_path / "x.duckdb", kaynak="parquet")
    (d / "research.duckdb").unlink()
    with pytest.raises(FileNotFoundError):
        hg.hazirla(d, tmp_path / "x.duckdb")


def test_var_olan_hedefe_dokunulmaz(tmp_path):
    d = _arsiv_dizini(tmp_path)
    hedef = tmp_path / "research.duckdb"
    hedef.write_bytes(b"onceki")
    with pytest.raises(FileExistsError):
        hg.hazirla(d, hedef)
    assert hedef.read_bytes() == b"onceki"


def test_wal_varsa_eski_duckdb_okunmaz_ve_parquet_yazilmaz(tmp_path):
    d = _arsiv_dizini(tmp_path)
    Path(str(d / "research.duckdb") + ".wal").write_bytes(b"yarim")
    with pytest.raises(hg.GecisHatasi, match="wal"):
        hg.hazirla(d, tmp_path / "x.duckdb")
    with pytest.raises(hg.GecisHatasi, match="wal"):
        hg.parquet_yaz(d)
    assert not (d / "hazine").exists()


def test_hazirla_kesintisinde_hedef_olusmaz_kaynak_korunur(tmp_path, monkeypatch):
    d = _arsiv_dizini(tmp_path)
    hg.parquet_yaz(d)
    once = _durum(d)
    gercek = os.replace

    def kesinti(src, dst, *a, **k):
        if str(dst).endswith("research.duckdb") and str(src).endswith(".hazirlaniyor"):
            raise OSError("disk dolu")
        return gercek(src, dst, *a, **k)

    monkeypatch.setattr(hg.os, "replace", kesinti)
    hedef = tmp_path / "calisma" / "research.duckdb"
    with pytest.raises(OSError):
        hg.hazirla(d, hedef)
    assert not hedef.exists()
    assert not [p for p in hedef.parent.iterdir()]
    assert _durum(d) == once


def test_parquet_yaz_kesintisinde_eski_parquet_ve_duckdb_korunur(tmp_path, monkeypatch):
    d = _arsiv_dizini(tmp_path)
    hg.parquet_yaz(d)
    _degistir(d / "research.duckdb")
    once = _durum(d)

    def bozuk(*_):
        raise OSError("disk dolu")

    monkeypatch.setattr(hs, "_manifest_yaz", bozuk)
    with pytest.raises(OSError):
        hg.parquet_yaz(d)
    assert _durum(d) == once
    monkeypatch.undo()
    assert hg.gecis_dogrula(d, ("research",))["research"]["durum"] == "FARKLI"
    hg.parquet_yaz(d)
    assert hg.gecis_dogrula(d, ("research",))["research"]["durum"] == "AYNI"


def test_parquet_yaz_kaynak_duckdb_dosyasina_yazmaz(tmp_path):
    d = _arsiv_dizini(tmp_path)
    once = (d / "research.duckdb").read_bytes()
    out = hg.parquet_yaz(d)
    assert (d / "research.duckdb").read_bytes() == once
    assert out["tablo"] == 3 and out["satir"] == 503 and sorted(out["yazilan"]) == [
        "bos_tablo", "intake_sightings", "knowledge_entries"]
    assert (d / "hazine" / "MANIFEST.json").is_file()


def test_tekrarli_calistirma_ayni_sonuc(tmp_path):
    d = _arsiv_dizini(tmp_path)
    hg.parquet_yaz(d)
    ilk = _durum(d / "hazine")
    ikinci = hg.parquet_yaz(d)
    assert ikinci["yazilan"] == [] and _durum(d / "hazine") == ilk
    a, b = tmp_path / "a.duckdb", tmp_path / "b.duckdb"
    hg.hazirla(d, a, kaynak="parquet")
    hg.hazirla(d, b, kaynak="parquet")
    assert hs.sorgu_karsilastir(a, b) == []
    # kurulan DuckDB'den yeniden Parquet: aynı içerik, aynı manifest özetleri
    d2 = tmp_path / "ikinci" / "archive"
    d2.mkdir(parents=True)
    shutil.copyfile(a, d2 / "research.duckdb")
    hg.parquet_yaz(d2)
    m1 = hs.manifest_oku(d / "hazine")["veritabanlari"]["research"]["tablolar"]
    m2 = hs.manifest_oku(d2 / "hazine")["veritabanlari"]["research"]["tablolar"]
    assert {t: (v["satir"], v["ozet"], v["ddl"]) for t, v in m1.items()} == \
        {t: (v["satir"], v["ozet"], v["ddl"]) for t, v in m2.items()}


def _cli(*args):
    return subprocess.run([sys.executable, "-m", "app.hazine_store", *map(str, args)], cwd=KOK,
                          capture_output=True, text=True, timeout=120)


def test_cli_uclari(tmp_path):
    d = _arsiv_dizini(tmp_path)
    r = _cli("parquet-yaz", d)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout.split("HAZINE_PARQUET_YAZ ", 1)[1])["satir"] == 503
    r = _cli("hazirla", d, tmp_path / "c.duckdb", "--eski-ile-karsilastir")
    assert r.returncode == 0, r.stderr
    r = _cli("gecis-dogrula", d, "--ad", "research")
    assert r.returncode == 0 and '"AYNI"' in r.stdout
    r = _cli("data-kapisi", d, "--parquet-zorunlu", "research")
    assert r.returncode == 0, r.stderr
    _degistir(d / "research.duckdb")
    r = _cli("gecis-dogrula", d, "--ad", "research")
    assert r.returncode == 1 and '"FARKLI"' in r.stdout


def test_data_kapisi_90mb_ustu_duckdb_reddeder(tmp_path):
    d = _arsiv_dizini(tmp_path)
    hg.data_kapisi(d)
    with open(d / "research.duckdb", "r+b") as f:  # seyrek dosya: içerik okunmaz, yalnız boyut
        f.truncate(hg.DATA_DOSYA_SINIRI + 1)
    with pytest.raises(hg.GecisHatasi, match="SINIR_USTU"):
        hg.data_kapisi(d)
    r = _cli("data-kapisi", d)
    assert r.returncode == 1 and "SINIR_USTU" in r.stderr
    with open(d / "research.duckdb", "r+b") as f:
        f.truncate(hg.DATA_DOSYA_SINIRI)
    hg.data_kapisi(d)  # tam sınırda geçer


def test_data_kapisi_siniri_consistency_ile_ayni():
    from app.consistency import HARD_SIZE_LIMIT
    assert hg.DATA_DOSYA_SINIRI == HARD_SIZE_LIMIT == 90_000_000


@pytest.mark.parametrize("ad,durum", [
    ("research.duckdb.wal", "WAL_VAR"),
    ("research.duckdb.atomic-replace.journal.json", "YARIM_ATOMIK_ISLEM"),
    ("hazine/research/intake_sightings.parquet.yaziliyor", "YARIM_PARQUET_YAZIMI"),
])
def test_data_kapisi_wal_ve_yarim_yazimi_reddeder(tmp_path, ad, durum):
    d = _arsiv_dizini(tmp_path)
    p = d / ad
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"x")
    with pytest.raises(hg.GecisHatasi, match=durum):
        hg.data_kapisi(d)


def test_data_kapisi_zorunlu_parquet_eksikse_reddeder(tmp_path):
    d = _arsiv_dizini(tmp_path)
    with pytest.raises(hg.GecisHatasi, match="PARQUET_YOK"):
        hg.data_kapisi(d, parquet_zorunlu=("research",))
    hg.parquet_yaz(d)
    hg.data_kapisi(d, parquet_zorunlu=("research",))
    (d / "hazine" / "research" / "bos_tablo.parquet").unlink()
    with pytest.raises(hg.GecisHatasi, match="PARQUET_DOSYASI_YOK"):
        hg.data_kapisi(d, parquet_zorunlu=("research",))


def test_gecis_komutlari_yalniz_server_sync_is_akisina_bagli():
    """PR-1: Parquet geçiş komutları server-sync ve source-intake (ortak yazar geçişi) iş akışlarına bağlanır."""
    bagli = sorted(p.name for p in (KOK / ".github" / "workflows").glob("*.yml")
                   if "app.hazine_store" in p.read_text(encoding="utf-8"))
    assert bagli == ["server-sync.yml", "source-intake.yml"]
