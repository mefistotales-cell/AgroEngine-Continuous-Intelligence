"""Kayıt azalması kapısı (app/azalma_kapisi.py): kaydı eksilen arşiv `data` dalına yazılmaz, önceki arşiv durur."""
import json
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

from app import azalma_kapisi as ak
from app import hazine_store as hs
from app import hazine_temizligi as ht

KOK = Path(__file__).resolve().parents[1]


def _git(d, *a):
    r = subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def _degistir(arsiv, *sorgular, ad="research"):
    with duckdb.connect(str(arsiv / f"{ad}.duckdb")) as db:
        for q in sorgular:
            db.execute(q)
    hs.parquet_yaz(arsiv, ad)


@pytest.fixture
def arsiv(tmp_path):
    """`data` dalının kopyası: bir commit'lik hazine."""
    a = tmp_path / "memory-data" / "archive"
    a.mkdir(parents=True)
    _degistir(a, "CREATE TABLE intake_versions (url VARCHAR, sha VARCHAR, baslik VARCHAR, PRIMARY KEY (url, sha))",
              "INSERT INTO intake_versions SELECT 'https://ornek.tr/' || range, 'a', 'domates' FROM range(100)",
              "CREATE TABLE decisions (key VARCHAR PRIMARY KEY)", "INSERT INTO decisions SELECT range::VARCHAR FROM range(20)",
              "CREATE TABLE olcu (x INTEGER)", "INSERT INTO olcu SELECT range FROM range(10)", ht.DDL)
    d = a.parent
    _git(d, "init", "-q")
    _git(d, "add", "archive/hazine")
    _git(d, "commit", "-q", "-m", "ilk")
    return a


def _kapi(a):
    return subprocess.run([sys.executable, "-P", "-m", "app.hazine_store", "data-kapisi", str(a), "--parquet-zorunlu", "research"],
                          capture_output=True, text=True, cwd=a.parent, env={"PYTHONPATH": str(KOK), "PATH": "/usr/bin:/bin"})


def test_eksilen_arsiv_yazilmaz_onceki_arsiv_durur(arsiv):
    _degistir(arsiv, "DELETE FROM intake_versions WHERE url LIKE '%/7'")
    r = _kapi(arsiv)
    assert r.returncode == 1 and "tablo=research.intake_versions eksilen=1 onceki=100 yeni=99" in r.stderr and "ornek.tr/7" in r.stderr
    eski = json.loads(_git(arsiv.parent, "show", "HEAD:archive/hazine/MANIFEST.json"))
    assert eski["veritabanlari"]["research"]["tablolar"]["intake_versions"]["satir"] == 100
    _degistir(arsiv, "INSERT INTO intake_versions VALUES ('https://ornek.tr/7', 'a', 'domates')")  # kayıt geri gelince geçer
    assert _kapi(arsiv).returncode == 0


def test_eklenen_kayit_eksileni_gizlemez(arsiv):
    _degistir(arsiv, "DELETE FROM intake_versions WHERE url LIKE '%/1_'",
              "INSERT INTO intake_versions SELECT 'https://yeni.tr/' || range, 'a', 'biber' FROM range(50)")
    s = ak.denetle(arsiv / "hazine", {})
    assert s["durum"] == "azaldi" and s["azalan"][0]["eksilen"] == 10 and s["azalan"][0]["yeni"] == 140


def test_buyuyen_ve_guncellenen_arsiv_gecer(arsiv):
    _degistir(arsiv, "UPDATE intake_versions SET baslik = 'biber'", "INSERT INTO intake_versions VALUES ('https://yeni.tr', 'a', 'x')",
              "CREATE TABLE yeni_tablo (x INTEGER)", "INSERT INTO olcu VALUES (99)")
    assert ak.denetle(arsiv / "hazine", {}) == {"durum": "tamam", "bakilan": 2, "azalan": []}
    assert _kapi(arsiv).returncode == 0


def test_kaybolan_tablo_ve_anahtarsiz_tablo(arsiv):
    _degistir(arsiv, "DROP TABLE intake_versions", "DELETE FROM olcu WHERE x < 3")
    s = ak.denetle(arsiv / "hazine", {})
    assert {(x["tablo"], x["eksilen"], x["gecti"]) for x in s["azalan"]} == {("research.intake_versions", 100, None), ("research.olcu", 3, None)}
    assert "yeni=yok" in " ".join(ak.ihlaller(s))


def test_temizlik_gerekcesiyle_gecer_fazlasi_gecmez(arsiv):
    kayit = "INSERT INTO temizlik_kaydi VALUES ('2026-12-22', 'intake_versions', 'deneme', {}, 'tamam', 'neden')"
    _degistir(arsiv, "DELETE FROM intake_versions WHERE url LIKE '%/1_'", kayit.format(10))
    assert ak.denetle(arsiv / "hazine", {})["azalan"][0]["gecti"] == "temizlik kaydı" and _kapi(arsiv).returncode == 0
    _git(arsiv.parent, "commit", "-qam", "temizlik")
    # eski temizlik kaydı yeni kaybı açıklamaz
    _degistir(arsiv, "DELETE FROM intake_versions WHERE url LIKE '%/2_'")
    assert ak.denetle(arsiv / "hazine", {})["durum"] == "azaldi"
    _degistir(arsiv, "UPDATE temizlik_kaydi SET satir = 19")  # 10 kayıt eksildi, yalnız 9'u açıklandı
    assert ak.denetle(arsiv / "hazine", {})["durum"] == "azaldi"


def test_yeniden_kurulan_tablo_az_azalabilir_bosalamaz(arsiv):
    _degistir(arsiv, "DELETE FROM decisions WHERE key IN ('1', '2')")
    assert ak.denetle(arsiv / "hazine", {})["azalan"][0]["gecti"] == "yeniden kurulan tablo"
    _degistir(arsiv, "DELETE FROM decisions")
    assert ak.denetle(arsiv / "hazine", {})["durum"] == "azaldi"


def test_editor_izni_sinirli_ve_surelidir(arsiv, tmp_path):
    yol = tmp_path / "izin.json"
    izin = {"tablo": "research.intake_versions", "en_cok": 100, "son_gun": "2026-12-23"}
    yol.write_text(json.dumps({"izinler": [izin]}))
    assert ak.izinler(yol, "2026-12-23") == {"research.intake_versions": 100} and ak.izinler(yol, "2026-12-24") == {}
    _degistir(arsiv, "DROP TABLE intake_versions")
    assert ak.denetle(arsiv / "hazine", {"research.intake_versions": 100})["durum"] == "tamam"
    assert ak.denetle(arsiv / "hazine", {"research.intake_versions": 99})["durum"] == "azaldi"


def test_veritabani_tumden_kaybolursa_yakalanir(arsiv):
    _degistir(arsiv, "CREATE TABLE tuik_flows (id VARCHAR PRIMARY KEY)", "INSERT INTO tuik_flows VALUES ('a')", ad="tuik")
    _git(arsiv.parent, "add", "archive/hazine")
    _git(arsiv.parent, "commit", "-qm", "tuik")
    p = arsiv / "hazine" / hs.MANIFEST
    m = json.loads(p.read_text())
    del m["veritabanlari"]["tuik"]
    p.write_text(json.dumps(m))
    assert [x["tablo"] for x in ak.denetle(arsiv / "hazine", {})["azalan"]] == ["tuik.tuik_flows"]


def test_ilk_yazim_gecer_bozuk_onceki_manifest_gecmez(arsiv, tmp_path):
    ilk = tmp_path / "ilk"
    ilk.mkdir()
    _degistir(ilk, "CREATE TABLE t (x INTEGER)")
    assert ak.denetle(ilk / "hazine", {})["durum"] == "ilk_yazim"  # git deposu yok
    dogru = (arsiv / "hazine" / hs.MANIFEST).read_text()
    (arsiv / "hazine" / hs.MANIFEST).write_text("{bozuk")
    _git(arsiv.parent, "commit", "-qam", "bozuk")
    (arsiv / "hazine" / hs.MANIFEST).write_text(dogru)
    assert _kapi(arsiv).returncode == 1  # öncekiyle karşılaştırılamayan arşiv yazılmaz


def test_hazine_yazan_her_is_kapidan_gecer():
    """`archive/hazine` klasörünü commit'e ekleyen her iş akışı, eklemeden önce data-kapisi çağırır."""
    yazan = 0
    for p in (KOK / ".github/workflows").glob("*.yml"):
        t = p.read_text(encoding="utf-8")
        for i in [i for i in range(len(t)) if t.startswith("git add -A archive/hazine", i)]:
            onceki = max(t.rfind("git push origin HEAD:refs/heads/data", 0, i), 0)
            assert "app.hazine_store data-kapisi" in t[onceki:i], p.name
            yazan += 1
    assert yazan >= 4
