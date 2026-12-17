"""Kayıt kimliği sürüm 2 (app.kayit_kimligi) ve geçiş katmanı: üç olay, kalıcı eşleme, geriye uyumluluk."""
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import duckdb

from app import kayit_kimligi as kk
from app import ortak_sinif as o

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tekrar_anahtar_dogrula as t  # noqa: E402

SOZ = o.Sozluk.yukle()


def _gorulme(identity, digest, observed):
    return {"depo": "intake_sightings", "anahtar": f"intake_sightings|{identity}:{digest}", "identity": identity,
            "digest": digest, "observed": observed, "eski": {"sinif": "eski_yok", "motor": "eski_yok"}}


def _aday(gap, url, title="Kuraklık ve sulama"):
    return {"depo": "turkey_candidates", "anahtar": f"turkey_candidates|{gap}:", "gap_id": gap, "url": url,
            "title": title, "eski": {"sinif": "eski_yok", "motor": "eski_yok"}}


def _surum(yol):
    con = sqlite3.connect(yol)
    try:
        return dict(con.execute("SELECT anahtar, COUNT(*) FROM sinif_gecmisi GROUP BY 1").fetchall())
    finally:
        con.close()


def _sorgu(yol, sql):
    con = sqlite3.connect(yol)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def test_kararli_anahtar_uretim_davranisi_aynen_korunur():
    base = subprocess.run(["git", "show", "origin/claude/ortak-sinif:app/ortak_sinif.py"], cwd=ROOT,
                          capture_output=True, text=True)
    import inspect
    kaynak = inspect.getsource(o._kararli_anahtar)
    if base.returncode == 0:  # dal tabanı erişilebilirse fonksiyon metni birebir aynı olmalı
        assert kaynak in base.stdout
    assert o._kararli_anahtar({"depo": "turkey_candidates", "payload": {"gap_id": "g1", "url": "u"}, "key": "x"}) \
        == "turkey_candidates|g1:"
    assert o._kararli_anahtar({"depo": "intake_sightings", "payload": {"identity": "h", "digest": "d"}, "key": "x"}) \
        == "intake_sightings|h:d"


def test_yeni_anahtar_kurallari_ve_idempotens():
    a = _aday("g1", "https://a.org/1")
    assert kk.yeni_anahtar("turkey_candidates", a) == "turkey_candidates|g1|https://a.org/1"
    ikinci = dict(a, _eski_anahtar=a["anahtar"], anahtar=kk.yeni_anahtar("turkey_candidates", a))
    assert kk.yeni_anahtar("turkey_candidates", ikinci) == "turkey_candidates|g1|https://a.org/1"  # yeniden uygulama
    g = _gorulme("h1", "d1", "2026-12-01")
    assert kk.yeni_anahtar("intake_sightings", g) == "intake_sightings|h1:d1"  # haber kimliği korunur
    eksik = _aday("g1", "")
    assert kk.yeni_anahtar("turkey_candidates", eksik) == "turkey_candidates|g1:"  # eksik alan tahminle doldurulmaz
    k = {"depo": "knowledge_entries", "anahtar": "knowledge_entries|a:b:c"}
    assert kk.yeni_anahtar("knowledge_entries", k) == "knowledge_entries|a:b:c"  # kuralı olmayan tablo aynen


def test_katmansiz_calistir_eski_davranis_ve_sema_aynen(tmp_path):
    kayit = [_aday("g1", "https://a.org/1"), _aday("g1", "https://b.org/2", "Hayvan yemi")]
    r = o.calistir(iter(kayit), tmp_path / "a.sqlite", sozluk=SOZ, kosu="k")
    assert "kimlik" not in r and {k["anahtar"] for k in r["kararlar"]} == {"turkey_candidates|g1:"}
    tablolar = {x[0] for x in _sorgu(tmp_path / "a.sqlite", "SELECT name FROM sqlite_master WHERE type IN ('table','view')")}
    assert not tablolar & {"anahtar_eslesme", "gorulme_gecmisi", "gelis_gecmisi", "gelis_sayaci", "eslesme_inceleme"}


def test_haber_gorulmesi_tek_bilgi_kaydi_her_gorulme_ayri_olay(tmp_path):
    kayit = [_gorulme("h1", "d1", g) for g in ("2026-12-01", "2026-12-02", "2026-12-03")]
    yol = tmp_path / "t.sqlite"
    r = o.calistir(iter(kayit), yol, sozluk=SOZ, kosu="k1", kimlik=kk.KimlikKatmani())
    assert _surum(yol) == {"intake_sightings|h1:d1": 1}  # yeni bilgi kaydı/sürüm yok
    assert sorted(x[0] for x in _sorgu(yol, "SELECT gorulme FROM gorulme_gecmisi")) == \
        ["2026-12-01", "2026-12-02", "2026-12-03"]
    assert r["kimlik"]["gorulme"] == 3
    o.calistir(iter(kayit), yol, sozluk=SOZ, kosu="k2", kimlik=kk.KimlikKatmani())
    assert len(_sorgu(yol, "SELECT * FROM gorulme_gecmisi")) == 3  # aynı görülme ikinci kez olay açmaz
    assert _surum(yol) == {"intake_sightings|h1:d1": 1}


def test_farkli_adaylar_ayri_kimlik_eski_birlesik_anahtar_incelemeye(tmp_path):
    kayit = [_aday("g1", "https://a.org/1"), _aday("g1", "https://b.org/2", "Hayvan yemi fiyatları")]
    yol = tmp_path / "t.sqlite"
    r = o.calistir(iter(kayit), yol, sozluk=SOZ, kosu="k1", kimlik=kk.KimlikKatmani())
    assert set(_surum(yol)) == {"turkey_candidates|g1|https://a.org/1", "turkey_candidates|g1|https://b.org/2"}
    es = _sorgu(yol, "SELECT eski_anahtar, yeni_anahtar, olay, kimlik_surumu FROM anahtar_eslesme ORDER BY 2")
    assert [e[0] for e in es] == ["turkey_candidates|g1:"] * 2 and {e[2] for e in es} == {"farkli_aday"}
    inc = _sorgu(yol, "SELECT eski_anahtar, yeni_anahtar_sayisi, durum FROM eslesme_inceleme")
    assert inc == [("turkey_candidates|g1:", 2, "inceleme_otomatik_birlestirme_yok")]
    assert r["kimlik"]["inceleme_eski_anahtar"] == 1 and r["kimlik"]["degisen_anahtarli_kayit_cifti"] == 2


def test_birebir_tekrar_surum_acmaz_gelis_sayilir_ayni_kosu_ikiye_katlamaz(tmp_path):
    k = {"depo": "intake_versions", "anahtar": "intake_versions|v1:d1", "identity": "v1", "digest": "d1",
         "title": "Pamuk ekimi", "eski": {"sinif": "eski_yok", "motor": "eski_yok"}}
    yol = tmp_path / "t.sqlite"
    r = o.calistir(iter([k, dict(k)]), yol, sozluk=SOZ, kosu="k1", kimlik=kk.KimlikKatmani())
    assert _surum(yol) == {"intake_versions|v1:d1": 1} and r["kimlik"]["birebir_tekrar_bu_kosuda"] == 1
    assert _sorgu(yol, "SELECT anahtar, gelis, kosu_sayisi FROM gelis_sayaci") == [("intake_versions|v1:d1", 2, 1)]
    o.calistir(iter([k, dict(k)]), yol, sozluk=SOZ, kosu="k1", kimlik=kk.KimlikKatmani())  # aynı koşu yeniden
    assert _sorgu(yol, "SELECT gelis FROM gelis_sayaci") == [(2,)]
    o.calistir(iter([k]), yol, sozluk=SOZ, kosu="k2", kimlik=kk.KimlikKatmani())  # yeni koşu = yeni geliş
    assert _sorgu(yol, "SELECT gelis, kosu_sayisi FROM gelis_sayaci") == [(3, 2)]
    assert _surum(yol) == {"intake_versions|v1:d1": 1}
    degisik = dict(k, title="Pamuk ekimi (güncel)")  # içerik değişirse ayrı içerik özeti: tekrar sayılmaz
    o.calistir(iter([degisik]), yol, sozluk=SOZ, kosu="k3", kimlik=kk.KimlikKatmani())
    assert len(_sorgu(yol, "SELECT * FROM gelis_sayaci")) == 2


def test_katman_kayit_dusurmez_uretmez(tmp_path):
    kayit = [_aday("g1", "u1"), _gorulme("h", "d", "2026-12-01"), {"depo": "x", "anahtar": "x|1"}]
    k = kk.KimlikKatmani()
    cikan = list(k.uygula(iter(kayit)))
    assert len(cikan) == 3 and [c["_eski_anahtar"] for c in cikan] == [x["anahtar"] for x in kayit]
    assert all(c["_kimlik_surumu"] == 2 for c in cikan) and kayit[0]["anahtar"] == "turkey_candidates|g1:"  # girdi değişmez


# ---------------------------------------------------------------- doğrulama altyapısıyla uçtan uca

def _tam_arsiv(yol):
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE intake_sightings (identity VARCHAR, digest VARCHAR, observed DATE, "
                   "PRIMARY KEY (identity, digest, observed))")
        db.execute("INSERT INTO intake_sightings VALUES ('h1','d1','2026-12-01'), ('h1','d1','2026-12-02'), "
                   "('h2','d9','2026-12-01')")
        db.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE, "
                   "PRIMARY KEY (identity, digest))")
        db.execute("""INSERT INTO intake_versions VALUES ('h1','d1','{"title":"Pamuk ekimi"}','2026-12-01'),
                      ('h2','d9','{"title":"Buğday hasadı"}','2026-12-01')""")
        db.execute("CREATE TABLE turkey_candidates (gap_id VARCHAR, url VARCHAR, domain VARCHAR, title VARCHAR, "
                   "query VARCHAR, turkish_domain BOOLEAN, first_seen DATE, last_seen DATE, PRIMARY KEY (gap_id, url))")
        db.execute("INSERT INTO turkey_candidates VALUES "
                   "('g1','https://a.org/1','a.org','Kuraklık ve sulama','q',true,'2026-12-01','2026-12-01'), "
                   "('g1','https://b.org/2','b.org','Hayvan yemi fiyatları','q',true,'2026-12-01','2026-12-01')")
    return yol


def _kos(tmp_path, monkeypatch, ek, cikti):
    def sahte(komut, **kw):
        betik = str(Path(t.__file__).resolve())
        t.ana(komut[komut.index(betik) + 1:])
        return subprocess.CompletedProcess(komut, 0, "", "")
    monkeypatch.setattr(t.subprocess, "run", sahte)
    monkeypatch.setattr(t, "surec_kimligi", lambda: {"uid": 65534, "gid": 65534, "CapEff": "0" * 16, "yetkisiz": True})
    monkeypatch.setattr(t, "yazma_denemeleri", lambda k: [{"islem": "ekleme", "hedef": str(k), "sonuc": "reddedildi"}])
    a = tmp_path / "k.duckdb"
    if not a.exists():
        _tam_arsiv(a)
    sha = t.sha256(a)
    donus = t.ana(["--kaynak", str(a), "--cikti", str(tmp_path / cikti), *ek])
    (tmp_path / cikti / "korunan").chmod(0o755)
    assert t.sha256(a) == sha
    return donus, json.loads((tmp_path / cikti / "rapor" / "rapor.json").read_text(encoding="utf-8"))


YENI = ["--yeni-anahtar", "app.kayit_kimligi:yeni_anahtar", "--kimlik-katmani", "app.kayit_kimligi:KimlikKatmani"]


def test_uctan_uca_yeni_kimlikle_t1_t6_pass(tmp_path, monkeypatch):
    donus, r = _kos(tmp_path, monkeypatch, YENI, "yeni")
    s = r["isci"]["senaryolar"]
    assert {a: v["durum"] for a, v in s.items()} == {a: "gecti" for a in t.ZORUNLU}, s
    assert r["T6"]["durum"] == "gecti" and r["genel_sonuc"] == "PASS" and donus == 0
    assert s["T5"]["ikinci_kosu_yeni_surum"] == {"sinif_gecmisi_tablosuna_gore": 0, "yazim_sayacina_gore": 0}
    assert s["T5"]["ikinci_kosu_tablo_artisi"].get("gelis_gecmisi") == s["T5"]["kimlik_katmani"]["kosu_2"]["gelis_cifti"]
    assert s["T3"]["gelis"] == 4 and s["T4"]["kayip_kayit"] == 0 and s["T4"]["servis_eslesme_tablosu"]["inceleme"] == 1
    assert s["T4"]["tablo_karsilastirma"]["turkey_candidates"] == {"kayit": 2, "eski_farkli_anahtar": 1,
                                                                   "yeni_farkli_anahtar": 2, "degisen_kayit": 2}


def test_uctan_uca_ayni_veride_eski_kimlik_fail(tmp_path, monkeypatch):
    donus, r = _kos(tmp_path, monkeypatch, [], "eski")
    assert r["genel_sonuc"] == "FAIL" and donus == 1


def test_gelis_yanlis_sayilirsa_t3_fail_genel_fail(tmp_path, monkeypatch):
    class Bozuk(kk.KimlikKatmani):
        def uygula(self, kayitlar):
            for i, h in enumerate(super().uygula(kayitlar)):
                if i % 2:  # her ikinci gelişi saymaz
                    self.gelis[(h["anahtar"], kk.kayit_ozeti(h))] -= 1
                yield h
    monkeypatch.setattr(kk, "Bozuk", Bozuk, raising=False)
    ek = ["--yeni-anahtar", "app.kayit_kimligi:yeni_anahtar", "--kimlik-katmani", "app.kayit_kimligi:Bozuk"]
    donus, r = _kos(tmp_path, monkeypatch, ek, "bozuk")
    s = r["isci"]["senaryolar"]
    assert s["T3"]["durum"] == "basarisiz" and s["T3"]["durdu"] == "gelis_sayisi_yanlis"
    assert r["genel_sonuc"] == "FAIL" and donus == 1
