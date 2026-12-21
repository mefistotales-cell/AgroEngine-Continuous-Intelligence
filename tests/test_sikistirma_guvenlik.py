"""Hazine sıkıştırmasının (consistency.shrink_if_large) güvenlik şartları, her biri ayrı test:

veri kaybı · çakışma · arşiv bütünlüğü · idempotentlik · eşik sıfır davranışı · hatada özgün arşivin değişmemesi.
Her test gerçek bir DuckDB dosyası üzerinde çalışır; yalnız çağrıyı değil sonucu (satır kimliği + içerik) denetler.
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

KOK = Path(__file__).resolve().parents[1]


def _arsiv(path, n=20000):
    """Birincil anahtarlı sürüm tablosu + anahtarsız (mükerrer satırlı) tablo + JSON/NULL/liste sütunları.
    Parça parça yazılıp bir kısmı silindiği için yeniden yazım dosyayı gerçekten küçültür."""
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE, "
                   "etiketler VARCHAR[], PRIMARY KEY (identity, digest))")
        db.execute("CREATE TABLE run_ledger (run_id VARCHAR, adim VARCHAR, deger DOUBLE)")  # anahtarsız
        for j in range(0, n, 500):
            db.execute("INSERT INTO intake_versions SELECT 'k' || (i + ?), 'd' || ((i + ?) % 3), "
                       "json_object('t', md5(i::VARCHAR), 'n', i), DATE '2026-12-01' + (i % 20)::INTEGER, "
                       "CASE WHEN i % 7 = 0 THEN NULL ELSE ['a', md5(i::VARCHAR)] END FROM range(?) t(i)",
                       [j, j, min(500, n - j)])
            db.execute("CHECKPOINT")
        db.execute("INSERT INTO run_ledger VALUES ('r1', 'x', 1.5), ('r1', 'x', 1.5), ('r2', NULL, NULL)")
        db.execute("DELETE FROM intake_versions WHERE hash(identity) % 3 = 0")
        db.execute("CHECKPOINT")


def _icerik(path):
    """Her tablonun tüm satırları (kimlik + içerik), sıradan bağımsız; mükerrerler sayılır."""
    with duckdb.connect(str(path), read_only=True) as db:
        tablolar = sorted(r[0] for r in db.execute("SELECT table_name FROM duckdb_tables()").fetchall())
        return {t: sorted(db.execute(f'SELECT * FROM "{t}"').fetchall(), key=repr) for t in tablolar}


def _kume(satirlar):
    return {repr(s) for s in satirlar}


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _artik(tmp_path):
    return sorted(p.name for p in tmp_path.iterdir() if ".shrink" in p.name or p.name.endswith(".wal"))


# 1 — Veri kaybı ---------------------------------------------------------------------------------------------------
def test_veri_kaybi_yok_kimlik_ve_icerik_birebir(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a)
    once = _icerik(a)
    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is True
    sonra = _icerik(a)
    assert sonra == once  # her tablo, her satır, her sütun aynı (mükerrer anahtarsız satırlar dahil)
    kimlik = lambda d: {(s[0], s[1]) for s in d["intake_versions"]}  # noqa: E731
    assert kimlik(sonra) == kimlik(once) and len(once["intake_versions"]) > 1000
    assert sonra["run_ledger"].count(("r1", "x", 1.5)) == 2


def test_parmak_izi_yalniz_sayiya_degil_icerige_bakar(tmp_path):
    """Satır sayısı aynı ama içerik farklı kopya 'aynı' sayılmamalı; öyleyse sıkıştırma yerine konmaz."""
    a, b = tmp_path / "a.duckdb", tmp_path / "b.duckdb"
    _arsiv(a, 600)
    _arsiv(b, 600)
    with duckdb.connect(str(b)) as db:
        db.execute("UPDATE intake_versions SET payload = '{\"t\": \"degisti\"}' WHERE identity = "
                   "(SELECT min(identity) FROM intake_versions)")
    fa, fb = c._fingerprint(a), c._fingerprint(b)
    assert {t: v[0] for t, v in fa[0].items()} == {t: v[0] for t, v in fb[0].items()}  # sayılar aynı
    assert fa != fb  # içerik özeti farkı yakalar


# 2 — Çakışma ------------------------------------------------------------------------------------------------------
def test_cakisma_baska_yazici_acikken_sikistirma_dosyaya_dokunmaz(tmp_path):
    """Başka süreç arşive yazarken (DuckDB dosya kilidi) sıkıştırma hata verir; yazıcının kaydı ezilmez."""
    a = tmp_path / "research.duckdb"
    _arsiv(a, 1000)
    once = _icerik(a)
    yazici = subprocess.Popen([sys.executable, "-c", textwrap.dedent(f"""
        import sys, duckdb
        db = duckdb.connect({str(a)!r})
        db.execute("INSERT INTO intake_versions VALUES ('esz', 'd1', '{{}}', DATE '2026-12-17', NULL)")
        print('hazir', flush=True)
        sys.stdin.readline()
        db.close()
    """)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        assert yazici.stdout.readline().strip() == "hazir"
        with pytest.raises(duckdb.Error):
            c.shrink_if_large(a, limit=0)
    finally:
        yazici.communicate("bitti\n", timeout=60)
    assert yazici.returncode == 0
    sonra = _icerik(a)
    assert _kume(once["intake_versions"]) <= _kume(sonra["intake_versions"])  # eski kayıtlar yerinde
    assert any(s[0] == "esz" for s in sonra["intake_versions"])  # eşzamanlı yazılan kayıt kaybolmadı
    assert _artik(tmp_path) == []


def test_cakisma_kopya_ile_yer_degistirme_arasinda_yazilan_kayit_ezilmez(tmp_path, monkeypatch):
    """Kopya alındıktan sonra özgün dosyaya yazılırsa eski kopya onun yerine konmaz (parmak izi farkı)."""
    a = tmp_path / "research.duckdb"
    _arsiv(a, 1000)
    once = _icerik(a)
    gercek = c._fingerprint
    yazildi = []

    def araya_yaz(p):
        if Path(p) == a and not yazildi:  # COPY bitti, os.replace henüz yok: eşitleme tam bu anda yazıyor
            yazildi.append(True)
            with duckdb.connect(str(a)) as db:
                db.execute("INSERT INTO intake_versions VALUES ('arada', 'd1', '{}', DATE '2026-12-17', NULL)")
        return gercek(p)

    monkeypatch.setattr(c, "_fingerprint", araya_yaz)
    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is False and r["same_content"] is False
    sonra = _icerik(a)
    assert _kume(once["intake_versions"]) <= _kume(sonra["intake_versions"])
    assert [s for s in sonra["intake_versions"] if s[0] == "arada"]  # aradaki yazım duruyor
    assert _artik(tmp_path) == []


def test_cakisma_kalici_veri_yazan_isler_ayni_sirada():
    """server-sync ile persist-memory aynı eşzamanlılık grubunda: data arşivine aynı anda iki iş yazmaz."""
    import yaml
    sync = yaml.safe_load((KOK / ".github/workflows/server-sync.yml").read_text(encoding="utf-8"))
    intake = yaml.safe_load((KOK / ".github/workflows/source-intake.yml").read_text(encoding="utf-8"))
    pm = intake["jobs"]["persist-memory"]["concurrency"]
    assert sync["concurrency"]["group"] == pm["group"] == "agroengine-durable-data"
    assert sync["concurrency"]["cancel-in-progress"] is False and pm["cancel-in-progress"] is False


# 3 — Arşiv bütünlüğü ------------------------------------------------------------------------------------------------
def test_sikistirilan_arsiv_yeniden_acilir_ve_tutarlilik_denetiminden_gecer(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a)
    parmak, once = c._fingerprint(a), _icerik(a)
    assert c.shrink_if_large(a, limit=0)["replaced"] is True
    # Ayrı süreçte açılır: tüm tablolar baştan sona okunur, kısıtlar ve özet aynı mı?
    kod = textwrap.dedent(f"""
        import duckdb, json
        from app import consistency as c
        with duckdb.connect({str(a)!r}, read_only=True) as db:
            n = {{t: len(db.execute(f'SELECT * FROM "{{t}}"').fetchall())
                 for (t,) in db.execute("SELECT table_name FROM duckdb_tables()").fetchall()}}
        print(json.dumps(n))
        print(repr(c._fingerprint({str(a)!r})))
    """)
    r = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, cwd=KOK,
                       env={**os.environ, "PYTHONPATH": str(KOK)})
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines()[1] == repr(parmak)
    assert _icerik(a) == once
    with duckdb.connect(str(a)) as db:  # yazılabilir açılır, birincil anahtar hâlâ mükerreri engeller
        k, d = db.execute("SELECT identity, digest FROM intake_versions LIMIT 1").fetchone()
        with pytest.raises(duckdb.ConstraintException):
            db.execute("INSERT INTO intake_versions VALUES (?, ?, '{}', DATE '2026-12-17', NULL)", [k, d])
        db.execute("INSERT INTO intake_versions VALUES ('sonra', 'd1', '{}', DATE '2026-12-17', NULL)")
        db.execute("CHECKPOINT")
    with duckdb.connect(str(a), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM intake_versions WHERE identity = 'sonra'").fetchone()[0] == 1


# 4 — İdempotentlik --------------------------------------------------------------------------------------------------
def test_ikinci_sikistirma_veri_ve_surum_sayisini_degistirmez(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a)
    once = _icerik(a)
    r1 = c.shrink_if_large(a, limit=0)
    bir, boyut1 = _icerik(a), a.stat().st_size
    r2 = c.shrink_if_large(a, limit=0)
    assert r1["replaced"] is True
    assert r2["replaced"] is False or r2["after"] < r2["before"]  # ya dokunmaz ya da yalnız daha da küçültür
    assert a.stat().st_size <= boyut1
    assert _icerik(a) == bir == once  # satır ve sürüm sayısı, içerik aynı
    assert _artik(tmp_path) == []


# 5 — Eşik sıfır davranışı -------------------------------------------------------------------------------------------
def test_esik_sifirda_gercekten_kucultur_ve_dogru_sonuc_verir(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a)
    once, boyut = _icerik(a), a.stat().st_size
    r = c.shrink_if_large(a, limit=0)
    assert r == {"before": boyut, "after": a.stat().st_size, "replaced": True}
    assert r["after"] < boyut  # dosya gerçekten yeniden yazıldı
    assert _icerik(a) == once  # ve sonuç doğru


def test_esik_siniri_tam_boyutta_dokunmaz_bir_bayt_altinda_calisir(tmp_path):
    a = tmp_path / "research.duckdb"
    _arsiv(a, 2000)
    boyut, sha = a.stat().st_size, _sha(a)
    assert c.shrink_if_large(a, limit=boyut) is None and _sha(a) == sha  # sınır dahil: dokunulmaz
    once = _icerik(a)
    r = c.shrink_if_large(a, limit=boyut - 1)
    assert r is not None and r["before"] == boyut and _icerik(a) == once


# 6 — Hata durumunda özgün arşiv değişmez ----------------------------------------------------------------------------
class _BozukBaglanti:
    def __init__(self, db, hedef):
        self._db, self._hedef = db, hedef

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self._db.close()

    def execute(self, sql, *a):
        if sql.startswith(self._hedef):
            raise duckdb.IOException("deneme: disk doldu")
        return self._db.execute(sql, *a)


@pytest.mark.parametrize("nokta", ["kopya", "dogrulama", "yer_degistirme"])
def test_hata_aninda_ozgun_arsiv_bayt_bayt_ayni_kalir(tmp_path, monkeypatch, nokta):
    a = tmp_path / "research.duckdb"
    _arsiv(a)
    sha, once = _sha(a), _icerik(a)
    if nokta == "kopya":
        gercek = duckdb.connect
        monkeypatch.setattr(duckdb, "connect", lambda *x, **k: _BozukBaglanti(gercek(*x, **k), "COPY FROM DATABASE"))
    elif nokta == "dogrulama":
        monkeypatch.setattr(c, "_fingerprint", lambda p: (_ for _ in ()).throw(RuntimeError("deneme: okuma")))
    else:
        monkeypatch.setattr(c.os, "replace", lambda *x: (_ for _ in ()).throw(OSError("deneme: replace")))
    with pytest.raises((duckdb.Error, RuntimeError, OSError)):
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    assert _sha(a) == sha  # özgün dosya bayt bayt aynı
    assert _icerik(a) == once
    assert _artik(tmp_path) == []  # yarım kopya ya da WAL kalmadı


def test_is_akisinda_sikistirma_hatasi_boyut_denetimini_atlatmaz(tmp_path):
    """persist-memory: sıkıştırma hata verirse uyarı basılır ama 90 MB denetimi yine uygulanır; aşan arşiv
    commit/push adımına geçmez (adım hata ile biter)."""
    wf = (KOK / ".github/workflows/source-intake.yml").read_text(encoding="utf-8")
    i = wf.index("incoming=Path('incoming/research.duckdb')")
    blok = wf[wf.rfind("python - <<'PY'", 0, i):]
    blok = textwrap.dedent(blok[blok.index("\n") + 1:blok.index("\n          PY")])
    # PR-1: birleştirme bloğu artık 90 MB ile durdurmaz; sınır commit öncesi data-kapisi'nda (aşağıda sınanır).
    assert blok.count("90_000_000") == 0
    on = ("from app import consistency\n"
          "def _bozuk(*a, **k):\n    raise OSError('deneme: sikistirma')\n"
          "consistency.shrink_if_large = _bozuk\n")
    (tmp_path / "merge.py").write_text(on + blok)
    (tmp_path / "incoming").mkdir()
    (tmp_path / "memory-data/archive").mkdir(parents=True)
    hedef = tmp_path / "memory-data/archive/research.duckdb"
    for yol, n in ((hedef, 200), (tmp_path / "incoming/research.duckdb", 20)):
        with duckdb.connect(str(yol)) as db:
            db.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, "
                       "first_seen DATE, PRIMARY KEY(identity, digest))")
            db.execute("CREATE TABLE intake_sightings (identity VARCHAR, digest VARCHAR, observed DATE, "
                       "PRIMARY KEY(identity, digest, observed))")
            db.execute("INSERT INTO intake_versions SELECT 'k' || i, 'd1', '{}', DATE '2026-12-01' FROM range(?) t(i)", [n])
    once = _icerik(hedef)
    r = subprocess.run([sys.executable, "merge.py"], cwd=tmp_path, capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": str(KOK)})
    assert r.returncode == 0, r.stderr
    assert "Hazine sıkıştırılamadı: OSError" in r.stdout
    kapi = subprocess.run([sys.executable, "-P", "-m", "app.hazine_store", "data-kapisi", "memory-data/archive",
                           "--sinir", "1"], cwd=tmp_path, capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": str(KOK)})
    assert kapi.returncode != 0 and "SINIR_USTU" in kapi.stderr  # sıkıştırma hatası boyut kapısını atlatmaz
    assert _icerik(hedef)["intake_versions"] == once["intake_versions"]  # yerel kopyada eski kayıtlar aynen
    step = wf[wf.index("Merge research versions"):]
    sonraki = step[step.index("\n      - "):]
    assert "if: always()" not in sonraki[:sonraki.index("git push")]  # commit/push adımı başarısızlıkta koşmaz
