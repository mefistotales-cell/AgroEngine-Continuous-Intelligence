"""Parquet 2. adım PR-2: cycle.sh / bootstrap.sh hazineyi Parquet + MANIFEST.json'dan tazeler.

Yerel HTTP sunucusu data dalının archive/ klasörünü taklit eder; gerçek curl ve gerçek hazine_store kur kullanılır.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts" / "server"))
from app import hazine_store, toplama_paketi  # noqa: E402
import hazine_indir  # noqa: E402

CYCLE = ROOT / "scripts/server/cycle.sh"
BOOT = ROOT / "scripts/server/bootstrap.sh"


class _Sessiz(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Sunucu:
    def __init__(self, kok):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Sessiz, directory=str(kok)))
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _research_db(path, paketler=(), ek_satir=0):
    con = duckdb.connect(str(path))
    con.execute("CREATE TABLE intake_versions (id INTEGER PRIMARY KEY, v VARCHAR)")
    con.execute("INSERT INTO intake_versions VALUES (1, 'a'), (2, NULL)")
    con.execute("CREATE TABLE intake_sightings (id INTEGER PRIMARY KEY, kaynak VARCHAR)")
    con.execute("INSERT INTO intake_sightings VALUES (1, 'x')")
    for i in range(ek_satir):
        con.execute("INSERT INTO intake_sightings VALUES (?, 'yeni')", [10 + i])
    con.execute(toplama_paketi.PKG_DDL)
    for z in paketler:
        con.execute("INSERT INTO server_packages (paket_id, tur, sha256) VALUES (?, ?, ?)",
                    [z["paket_id"], z["tur"], z["sha256"]])
    con.execute("CHECKPOINT")
    con.close()


def _icerik(db):
    con = duckdb.connect(str(db), read_only=True)
    try:
        return {t: con.execute(f'SELECT * FROM "{t}" ORDER BY ALL').fetchall()
                for (t,) in con.execute("SHOW TABLES").fetchall()}
    finally:
        con.close()


def _gecici_kalmadi(d):
    return not [p for p in Path(d).iterdir() if ".hazine-indir-" in p.name]


@pytest.fixture
def ortam(tmp_path):
    kok = tmp_path / "uzak" / "archive"
    kok.mkdir(parents=True)
    s = Sunucu(tmp_path / "uzak")
    yield tmp_path, kok, s
    s.close()


def _indir(s, hedef):
    return subprocess.run([sys.executable, str(ROOT / "scripts/server/hazine_indir.py"), "--taban-url",
                           f"{s.url}/archive", "--hedef", str(hedef), "--ad", "research"],
                          capture_output=True, text=True, cwd=ROOT)


def _cycle_refresh(tmp, s):
    """cycle.sh'nin gerçek tazeleme bloğunu (refresh_archive + FAIL/yerel kopya) çalıştırır."""
    cycle = CYCLE.read_text(encoding="utf-8")
    blok = cycle[cycle.index("valid_archive() {"):cycle.index("# Yerel hazineye düşüldüğünde")]
    state = tmp / "state"
    state.mkdir(exist_ok=True)
    yerel = state / "research.duckdb"
    if not yerel.exists():
        _research_db(yerel, ek_satir=7)
    out = tmp / "run-out"
    out.mkdir(exist_ok=True)
    (out / "log.txt").write_text("")
    (out / "steps.txt").unlink(missing_ok=True)
    script = (f'set -uo pipefail\nAPP="{ROOT}"; ARCHIVE="{yerel}"; PY="{sys.executable}"\n'
              f'ARCHIVE_BASE_URL="{s.url}/archive"; HAZINE_INDIR="{ROOT}/scripts/server/hazine_indir.py"\n'
              f'OUT="{out}"; RUN="{out}"; failed=()\nsleep() {{ :; }}\n' + blok)
    rc = subprocess.run(["bash", "-c", script], capture_output=True, text=True).returncode
    return rc, (out / "steps.txt").read_text(), (out / "log.txt").read_text(), out, yerel


# --- 1. Mutlu yol -------------------------------------------------------------------------------------------

def test_mutlu_yol_parquet_kurulur_ve_outbox_ack_guncel_paketleri_gorur(ortam):
    tmp, kok, s = ortam
    z = toplama_paketi.zarf("haber", "sunucu", [{"baslik": "buğday"}], "2026-12-21", "test", "1")
    kaynak = tmp / "kaynak.duckdb"
    _research_db(kaynak, paketler=[z], ek_satir=2)
    hazine_store.yaz(kaynak, kok / "hazine", "research")
    # Eski research.duckdb donmuş geri dönüş kopyası: paketi içermez. Parquet yolu bunu kullanmamalı.
    _research_db(kok / "research.duckdb")

    state = tmp / "state"
    out = state / "runs" / "r" / "pilot-output"
    out.mkdir(parents=True)
    toplama_paketi.kutuya_koy(state, z)
    hedef = out / "research.duckdb"

    r = _indir(s, hedef)
    assert r.returncode == 0, r.stderr
    rapor = json.loads(r.stdout.split("HAZINE_INDIR ", 1)[1])
    assert rapor["kaynak"] == "parquet" and rapor["parquet_dosya"] == 3
    assert _icerik(hedef) == _icerik(kaynak)
    assert _gecici_kalmadi(out)

    a = subprocess.run([sys.executable, "-m", "app.toplama_paketi", "onay", "--state", str(state),
                        "--arsiv", str(hedef)], cwd=ROOT, capture_output=True, text=True)
    assert a.returncode == 0, a.stderr
    assert json.loads(a.stdout)["onaylanan_silindi"] == 1
    assert not list((state / "outbox").glob("*.json.gz"))

    # Karşılaştırma: donmuş eski DuckDB ile aynı onay yapılsaydı paket silinmezdi.
    state2 = tmp / "state2"
    toplama_paketi.kutuya_koy(state2, z)
    assert toplama_paketi.onaylari_uygula(state2, kok / "research.duckdb") == 0


def test_cycle_refresh_archive_parquet_ile_basarili(ortam):
    tmp, kok, s = ortam
    kaynak = tmp / "kaynak.duckdb"
    _research_db(kaynak, ek_satir=1)
    hazine_store.yaz(kaynak, kok / "hazine", "research")
    rc, steps, log, out, yerel = _cycle_refresh(tmp, s)
    assert rc == 0 and "ok archive_refresh" in steps and "FAIL" not in steps, log
    assert _icerik(out / "research.duckdb") == _icerik(kaynak)


# --- 2. Manifest 404: eski research.duckdb -------------------------------------------------------------------

def test_manifest_404_eski_duckdb_yedegine_duser(ortam):
    tmp, kok, s = ortam
    _research_db(kok / "research.duckdb", ek_satir=3)
    hedef = tmp / "out" / "research.duckdb"
    hedef.parent.mkdir()
    r = _indir(s, hedef)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout.split("HAZINE_INDIR ", 1)[1])["kaynak"] == "eski_duckdb"
    assert _sha(hedef) == _sha(kok / "research.duckdb")
    rc, steps, log, out, yerel = _cycle_refresh(tmp, s)
    assert "ok archive_refresh" in steps, log


def test_manifest_404_ve_eski_duckdb_de_yoksa_hedef_degismez(ortam):
    tmp, kok, s = ortam
    hedef = tmp / "research.duckdb"
    _research_db(hedef)
    once = _sha(hedef)
    r = _indir(s, hedef)
    assert r.returncode != 0 and _sha(hedef) == once


# --- 3. Hatalar: yerel dosya bayt bayt korunur, FAIL archive_refresh -----------------------------------------

def _boz_eksik_parquet(kok):
    next((kok / "hazine" / "research").glob("*.parquet")).unlink()


def _boz_icerik(kok):
    next((kok / "hazine" / "research").glob("*.parquet")).write_bytes(b"bozuk parquet")


def _boz_ozet(kok):
    m = json.loads((kok / "hazine" / "MANIFEST.json").read_text())
    m["veritabanlari"]["research"]["tablolar"]["intake_sightings"]["satir"] += 1
    (kok / "hazine" / "MANIFEST.json").write_text(json.dumps(m))


def _boz_gecersiz_json(kok):
    (kok / "hazine" / "MANIFEST.json").write_text("{bozuk")


@pytest.mark.parametrize("boz", [_boz_eksik_parquet, _boz_icerik, _boz_ozet, _boz_gecersiz_json])
def test_hata_yerel_arsivi_bayt_bayt_korur_ve_fail_kaydeder(ortam, boz):
    tmp, kok, s = ortam
    kaynak = tmp / "kaynak.duckdb"
    _research_db(kaynak, ek_satir=1)
    hazine_store.yaz(kaynak, kok / "hazine", "research")
    _research_db(kok / "research.duckdb")  # eski kopya var ama manifest varken ona düşülmez
    boz(kok)
    rc, steps, log, out, yerel = _cycle_refresh(tmp, s)
    once = _sha(yerel)
    assert "FAIL archive_refresh" in steps, log
    assert log.count("başarısız") == 3
    assert _sha(out / "research.duckdb") == once  # döngü bayt bayt yerel kopyayla sürer
    assert _gecici_kalmadi(out)


def test_manifest_varken_hata_eski_duckdb_yedegine_dusmez(ortam):
    tmp, kok, s = ortam
    kaynak = tmp / "kaynak.duckdb"
    _research_db(kaynak)
    hazine_store.yaz(kaynak, kok / "hazine", "research")
    _research_db(kok / "research.duckdb", ek_satir=4)
    _boz_icerik(kok)
    hedef = tmp / "h.duckdb"
    r = _indir(s, hedef)
    assert r.returncode != 0 and not hedef.exists()
    assert "kur başarısız" in r.stderr


def test_boyut_siniri_cikis_63(tmp_path, monkeypatch):
    kok = tmp_path / "archive"
    kok.mkdir()
    _research_db(kok / "research.duckdb")
    s = Sunucu(tmp_path)
    try:
        monkeypatch.setattr(hazine_indir, "SINIR", 10)
        with pytest.raises(hazine_indir.IndirmeHatasi) as e:
            hazine_indir.indir(f"{s.url}/archive/research.duckdb", tmp_path / "x")
        assert e.value.kod == 63
    finally:
        s.close()


# --- 4. Yol aşımı / bozuk manifest reddi ----------------------------------------------------------------------

def _manifest(dosya):
    return {"surum": 1, "veritabanlari": {"research": {"tablolar": {
        "intake_versions": {"dosya": dosya, "satir": 1, "ozet": "x", "ddl": "CREATE TABLE intake_versions(i INT)"}}}}}


@pytest.mark.parametrize("dosya", [
    "../research.duckdb", "research/../../etc/passwd.parquet", "/etc/passwd", "research/..%2f..%2fx.parquet",
    "research\\x.parquet", "consistency/x.parquet", "research/alt/x.parquet", "research/x.parquet?y=1",
    "research/x.csv", "", 5,
])
def test_yol_asimi_ve_gecersiz_yol_reddedilir(dosya):
    with pytest.raises(ValueError):
        hazine_indir.parquet_yollari(_manifest(dosya), "research")


@pytest.mark.parametrize("m", [[], {}, {"veritabanlari": []}, {"veritabanlari": {}},
                               {"veritabanlari": {"research": {"tablolar": {}}}},
                               {"veritabanlari": {"research": {"tablolar": {"t": "x"}}}}])
def test_bozuk_manifest_yapisi_reddedilir(m):
    with pytest.raises(ValueError):
        hazine_indir.parquet_yollari(m, "research")


def test_gecerli_yol_kabul_edilir():
    assert hazine_indir.parquet_yollari(_manifest("research/intake_versions.parquet"), "research") == [
        "research/intake_versions.parquet"]


def test_yol_asimli_manifest_indirilmez_ve_hedef_korunur(ortam):
    tmp, kok, s = ortam
    kaynak = tmp / "kaynak.duckdb"
    _research_db(kaynak)
    hazine_store.yaz(kaynak, kok / "hazine", "research")
    m = json.loads((kok / "hazine" / "MANIFEST.json").read_text())
    m["veritabanlari"]["research"]["tablolar"]["intake_versions"]["dosya"] = "../research.duckdb"
    (kok / "hazine" / "MANIFEST.json").write_text(json.dumps(m))
    hedef = tmp / "h.duckdb"
    _research_db(hedef, ek_satir=2)
    once = _sha(hedef)
    r = _indir(s, hedef)
    assert r.returncode != 0 and "güvenli olmayan" in r.stderr
    assert _sha(hedef) == once and _gecici_kalmadi(tmp)


# --- 5. Betik denetimleri ve sözleşme -------------------------------------------------------------------------

def test_bash_sozdizimi():
    for f in (CYCLE, BOOT):
        subprocess.run(["bash", "-n", str(f)], check=True)


def test_shellcheck_yeni_uyari_yok():
    sc = shutil.which("shellcheck") or str(Path.home() / ".local/bin/shellcheck")
    if not Path(sc).exists():
        pytest.skip("shellcheck yok")
    r = subprocess.run([sc, "-S", "warning", "-f", "json", str(CYCLE), str(BOOT)], capture_output=True, text=True)
    bulgular = json.loads(r.stdout or "[]")
    # Taban (dca9f9e) zaten bu önceden var olan uyarıları taşıyor; yenisi eklenmemeli.
    yeni = [b for b in bulgular if b["code"] not in {2164, 2337}]
    assert not yeni, yeni


def test_cycle_ve_bootstrap_parquet_sozlesmesi():
    c = CYCLE.read_text(encoding="utf-8")
    b = BOOT.read_text(encoding="utf-8")
    for metin in (c, b):
        assert "hazine_indir.py" in metin and "ARCHIVE_BASE_URL=" in metin
        assert "/data/archive/research.duckdb" not in metin
    assert "FAIL archive_refresh" in c
    assert c.index("FAIL archive_refresh") < c.index("skip outbox_ack")
    src = (ROOT / "scripts/server/hazine_indir.py").read_text(encoding="utf-8")
    assert '"--max-filesize"' in src and "SINIR = 90_000_000" in src and "hazine_store.kur" in src


def test_haber_disi_veritabanlari_da_iner(ortam):
    """22 Aralık 2026: haber tabloları TÜİK ve tutarlılık dosyasında da arandığı için ikisi hiç kurulamıyordu."""
    tmp, kok, s = ortam
    for ad, tablolar in (("tuik", ("regional_statistics", "tuik_observations")), ("consistency", ("consistency_checks",))):
        con = duckdb.connect(str(kok / f"{ad}.duckdb"))
        for tablo in tablolar:
            con.execute(f"CREATE TABLE {tablo} (a INTEGER)")
        con.close()
        assert hazine_indir.tazele(f"{s.url}/archive", tmp / f"yeni-{ad}.duckdb", ad)["tablo"] == len(tablolar)
        con = duckdb.connect(str(kok / f"{ad}.duckdb"))
        con.execute(f"ALTER TABLE {tablolar[0]} RENAME TO baska")
        con.close()
        with pytest.raises(ValueError, match="zorunlu tablolar yok"):
            hazine_indir.tazele(f"{s.url}/archive", tmp / f"yeni-{ad}.duckdb", ad)


@pytest.mark.parametrize("dosya_var,hipotez", [(True, 0), (True, 1), (False, 0)])
def test_tuik_dosyasi_motorlardan_once_iner_yoksa_atlama_kayda_duser(tmp_path, dosya_var, hipotez):
    """Dört motor $STATE/tuik.duckdb okuyordu, dosyayı sunucuya getiren adım yoktu ve atlandıkları hiçbir yerde görünmüyordu."""
    cycle = CYCLE.read_text(encoding="utf-8")
    blok = cycle[cycle.index("periyot tuik_tazele"):cycle.index("# Resmî belge okuyucu")]
    indirme = 'touch "$STATE/tuik.duckdb"' if dosya_var else "false"
    script = (f'set -uo pipefail; STATE="{tmp_path}"; RUN="{tmp_path}"; OUT="{tmp_path}"; PY=python; HAZINE_INDIR=x; ARCHIVE_BASE_URL=y; HIPOTEZ={hipotez}\n'
              f'periyot() {{ echo "kos $1" >>"$RUN/steps.txt"; if [ "$1" = tuik_tazele ]; then {indirme}; fi; }}\n' + blok)
    subprocess.run(["bash", "-c", script], check=False)
    motorlar = ["kesif_motoru", "varsayim", "bulgu_dogrulama", "ongoru_defteri", "hipotez_kesfi"]
    beklenen = [f"kos {m}" for m in motorlar] if dosya_var else [f"skip {m} (tuik.duckdb yok)" for m in motorlar]
    if dosya_var and not hipotez:  # editör kararı, 24 Aralık 2026: hipotez işleri kapalı, atlama kayda düşer
        beklenen[-1] = "skip hipotez_kesfi (kapalı: HIPOTEZ=0)"
    assert (tmp_path / "steps.txt").read_text(encoding="utf-8").splitlines() == ["kos tuik_tazele", *beklenen]
