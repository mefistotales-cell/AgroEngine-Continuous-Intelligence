"""Sunucu dosyalarının yedeği (scripts/server/sunucu_yedek.py) ve iş akışı.

`python tests/test_sunucu_yedek.py ornek <klasör>`: iş akışının PR denemesi için örnek sunucu dosyaları kurar."""
import importlib.util
import io
import json
import re
import sqlite3
import subprocess
import sys
import tarfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb

KOK = Path(__file__).resolve().parents[1]
BETIK = KOK / "scripts/server/sunucu_yedek.py"
_s = importlib.util.spec_from_file_location("sunucu_yedek", BETIK)
sy = importlib.util.module_from_spec(_s)
_s.loader.exec_module(sy)
OZET = "scrypt$16384$8$1$aabbccddeeff$0011223344556677"


def ornek(kok):
    d, p = Path(kok) / "durum", Path(kok) / "panel"
    for k in (d / "outbox", d / "runs/20261222T010000Z", d / "stamps", d / "stres-1", p):
        k.mkdir(parents=True)
    with duckdb.connect(str(d / "research.duckdb")) as c:
        c.execute("CREATE TABLE analysis_queue (k VARCHAR PRIMARY KEY)")
        c.execute("INSERT INTO analysis_queue SELECT range::VARCHAR FROM range(500)")
    (d / "tuik.duckdb").write_bytes(b"x")
    c = sqlite3.connect(d / "arastirma-kuyrugu.sqlite3")
    c.execute("CREATE TABLE gorevler (id INTEGER PRIMARY KEY)")
    c.executemany("INSERT INTO gorevler VALUES (?)", [(i,) for i in range(40)])
    c.commit()
    c.close()
    (d / "uptime.log").write_text('{"ts": "20261222T010000Z"}\n')
    (d / "outbox/a.json.gz").write_bytes(b"paket")
    (d / "yeni-motor-durumu.json").write_text("{}")
    (d / "runs/20261222T010000Z/log.txt").write_text("gecici")
    (d / "x.tmp").write_text("gecici")
    c = sqlite3.connect(p / "panel_rbac.sqlite3")
    c.executescript("PRAGMA journal_mode=WAL; CREATE TABLE users (id TEXT PRIMARY KEY, username TEXT, password_hash TEXT NOT NULL);"
                    "CREATE TABLE sessions (token_hash TEXT PRIMARY KEY); CREATE TABLE login_attempts (seq INTEGER PRIMARY KEY, username TEXT);"
                    "CREATE TABLE contents (id TEXT PRIMARY KEY); CREATE TABLE audit_log (seq INTEGER PRIMARY KEY, reason TEXT);")
    c.execute("INSERT INTO users VALUES ('1', 'editor', ?)", (OZET,))
    c.execute("INSERT INTO sessions VALUES ('oturum-belirteci-ozeti')")
    c.execute("INSERT INTO login_attempts VALUES (1, 'yanlis-yazilan-parola')")
    c.executemany("INSERT INTO contents VALUES (?)", [(str(i),) for i in range(25)])
    c.executemany("INSERT INTO audit_log(reason) VALUES (?)", [("onay",)] * 60)
    c.commit()
    return d, p, c


def _paket(ad, kaynak, hedef):
    akis = io.BytesIO()
    sy.topla(ad, akis, kaynak)
    akis.seek(0)
    with tarfile.open(fileobj=akis, mode="r:gz") as t:
        t.extractall(hedef, filter="data")
    return hedef


def _hata(f, *a):
    try:
        f(*a)
    except ValueError as h:
        return str(h)
    raise AssertionError("hata bekleniyordu")


def test_yedek_bos_klasore_acilir_satir_sayilari_tutar(tmp_path):
    d, p, acik_baglanti = ornek(tmp_path / "s")
    once = {f: f.read_bytes() for f in [*d.rglob("*"), p / "panel_rbac.sqlite3"] if f.is_file()}
    m = sy.geri_yukle(_paket("durum", d, tmp_path / "y"), tmp_path / "hedef")
    assert m["dosyalar"]["research.duckdb"]["tablolar"] == {"analysis_queue": 500}
    assert m["dosyalar"]["arastirma-kuyrugu.sqlite3"]["tablolar"] == {"gorevler": 40}
    geri = {str(x.relative_to(tmp_path / "hedef")) for x in (tmp_path / "hedef").rglob("*") if x.is_file()}
    assert geri == {"research.duckdb", "arastirma-kuyrugu.sqlite3", "uptime.log", "outbox/a.json.gz", "yeni-motor-durumu.json"}
    assert set(m["atlanan"]) == {"runs", "stres-1", "tuik.duckdb", "x.tmp"} and all(v["neden"] for v in m["atlanan"].values())
    # panel açıkken ve son kayıtlar henüz WAL dosyasındayken de eksiksiz
    m = sy.geri_yukle(_paket("panel", p, tmp_path / "yp"), tmp_path / "hedefp")
    assert m["dosyalar"]["panel_rbac.sqlite3"]["tablolar"] == {"audit_log": 60, "contents": 25, "login_attempts": 0, "sessions": 0, "users": 1}
    acik_baglanti.close()
    assert all(f.read_bytes() == b for f, b in once.items() if f.suffix != ".sqlite3" or f.parent == d)  # kaynak değişmedi


def test_parola_ve_oturum_yedege_girmez(tmp_path):
    _, p, c = ornek(tmp_path / "s")
    y = _paket("panel", p, tmp_path / "y")
    ham = (y / "panel_rbac.sqlite3").read_bytes()
    for gizli in (OZET, "0011223344556677", "oturum-belirteci-ozeti", "yanlis-yazilan-parola"):
        assert gizli.encode() not in ham
    assert c.execute("SELECT password_hash FROM users").fetchone() == (OZET,)  # canlı panel değişmedi
    from app.panel_rbac import verify_password
    assert verify_password("", sy.PAROLA_YOK) is False and verify_password(sy.PAROLA_YOK, sy.PAROLA_YOK) is False
    c.close()


def test_eksik_bozuk_ve_dolu_hedef_reddedilir(tmp_path):
    d, p, c = ornek(tmp_path / "s")
    c.close()
    y = _paket("durum", d, tmp_path / "y")
    (tmp_path / "dolu").mkdir()
    (tmp_path / "dolu/canli.db").write_text("x")
    assert "hedef boş değil" in _hata(sy.geri_yukle, y, tmp_path / "dolu") and (tmp_path / "dolu/canli.db").read_text() == "x"
    (y / "uptime.log").write_text("degisti")
    (y / "outbox/a.json.gz").unlink()
    s = _hata(sy.dogrula, y, "durum")
    assert "özet tutmuyor: uptime.log" in s and "eksik: outbox/a.json.gz" in s
    assert "beklenmeyen yedek" in _hata(sy.dogrula, y, "panel")
    (d / "arastirma-kuyrugu.sqlite3").unlink()
    onceki = set(Path("/var/tmp").glob("agroengine-yedek-*"))
    assert "zorunlu dosya yok: arastirma-kuyrugu.sqlite3" in _hata(sy.topla, "durum", io.BytesIO(), d)
    assert set(Path("/var/tmp").glob("agroengine-yedek-*")) == onceki  # hata olsa da geçici kopya kalmaz


def test_bozuk_yan_dosya_yedegi_dusurmez_zorunlu_dosya_dusurur(tmp_path):
    d, p, c = ornek(tmp_path / "s")
    c.close()
    bozuk = b"SQLite format 3\x00" + b"bozuk" * 900
    (d / "eski.sqlite3").write_bytes(bozuk)
    (p / "eski.sqlite3").write_bytes(bozuk)
    m = sy.geri_yukle(_paket("durum", d, tmp_path / "y"), tmp_path / "h")
    assert m["dosyalar"]["eski.sqlite3"]["tur"] == "acilamayan-veritabani" and (tmp_path / "h/eski.sqlite3").read_bytes() == bozuk
    m = sy.dogrula(_paket("panel", p, tmp_path / "yp"), "panel")
    assert "eski.sqlite3" not in m["dosyalar"] and "alınamadı" in m["atlanan"]["eski.sqlite3"]["neden"]
    (d / "arastirma-kuyrugu.sqlite3").write_bytes(bozuk)
    try:
        sy.topla("durum", io.BytesIO(), d)
    except sqlite3.DatabaseError:
        return
    raise AssertionError("bozuk zorunlu dosya yedeklenmiş sayıldı")


def test_betik_kurulmadan_standart_girdiden_calisir(tmp_path):
    d, _, c = ornek(tmp_path / "s")
    c.close()
    r = subprocess.run([sys.executable, "-I", "-", "topla", "durum", str(d)], stdin=BETIK.open("rb"), capture_output=True, cwd="/")
    assert r.returncode == 0 and tarfile.open(fileobj=io.BytesIO(r.stdout)).getnames() and b"SUNUCU_YEDEGI" in r.stderr
    (d / "uptime.log").unlink()
    r = subprocess.run([sys.executable, "-I", "-", "topla", "durum", str(d)], stdin=BETIK.open("rb"), capture_output=True, cwd="/")
    assert r.returncode == 1 and r.stdout == b"" and b"uptime.log" in r.stderr


def test_is_akisi_yalniz_okur_sifreler_ve_kendi_yedegini_siler():
    t = (KOK / ".github/workflows/sunucu-yedegi.yml").read_text(encoding="utf-8")
    assert "github.ref == 'refs/heads/main'" in t and "check_host_fingerprint.py" in t and "--cipher-algo AES256" in t
    assert not re.search(r"systemctl|upload-artifact|git push|scp ", t) and "runuser -u $kullanici" in t
    yukle = t[t.index("gh release create"):t.index("Geri yükleme testi")]
    assert "sunucu-yedegi.tar.gpg" in yukle and ".tar.gz" not in yukle and "--latest=false" in yukle
    sil = t[t.index("Eski yedekleri sil"):]
    assert "grep '^sunucu-yedek-'" in sil and t.index("geri-yukle") < t.index("gh release delete")
    from scripts.server.yayin_kapisi import KOD_ETIKETI
    assert not KOD_ETIKETI.match("sunucu-yedek-20261222-0317")  # yedek kod yayını sayılmaz


def test_saglik_denetimi_eski_yedegi_bildirir():
    from scripts import health_check as hc
    simdi = datetime(2026, 12, 22, 12, tzinfo=timezone.utc)
    et = lambda saat: (simdi - timedelta(hours=saat)).strftime("sunucu-yedek-%Y%m%d-%H%M")  # noqa: E731
    assert hc.yedek_problems(["v0.7.3", et(30), et(80), None], simdi) == []
    assert "60 saat" in hc.yedek_problems([et(60), "archive-20261222-0100"], simdi)[0]
    assert "bulunamadı" in hc.yedek_problems(["v0.7.3"], simdi)[0]


if __name__ == "__main__" and sys.argv[1:2] == ["ornek"]:
    ornek(sys.argv[2])[2].close()
    print(json.dumps({"ornek": sys.argv[2]}))
