"""Tekrar anahtarı T1–T6 doğrulama altyapısının kendi testleri (issue #511). Kimlik fonksiyonu değiştirilmez."""
import csv
import json
import os
import stat
import sys
from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tekrar_anahtar_dogrula as t  # noqa: E402

from app import ortak_sinif as o  # noqa: E402


def _arsiv(yol):
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE intake_sightings (identity VARCHAR, digest VARCHAR, observed DATE, "
                   "PRIMARY KEY (identity, digest, observed))")
        db.execute("INSERT INTO intake_sightings VALUES ('h1','d1','2026-12-01'), ('h1','d1','2026-12-02'), "
                   "('h1','d1','2026-12-03'), ('h2','d9','2026-12-01')")
        db.execute("CREATE TABLE turkey_candidates (gap_id VARCHAR, url VARCHAR, domain VARCHAR, title VARCHAR, "
                   "query VARCHAR, turkish_domain BOOLEAN, first_seen DATE, last_seen DATE, PRIMARY KEY (gap_id, url))")
        db.execute("INSERT INTO turkey_candidates VALUES "
                   "('g1','https://a.org/1','a.org','Kuraklık ve sulama','q',true,'2026-12-01','2026-12-01'), "
                   "('g1','https://b.org/2','b.org','Hayvan yemi fiyatları','q',true,'2026-12-01','2026-12-01'), "
                   "('g2','https://c.org/3','c.org','Gübre','q',true,'2026-12-01','2026-12-01')")
    return yol


def yeni_ornek(depo, ham):
    """Yalnız test için örnek tasarım: adayda url kimliğe girer. (Asıl tasarım ayrı onayla kodlanacak.)"""
    if depo in ("turkey_candidates", "world_candidates"):
        return f"{depo}|{ham['gap_id']}|{ham['url']}"
    return ham["anahtar"]


def test_kimlik_fonksiyonu_degismedi():
    import inspect
    kaynak = inspect.getsource(o._kararli_anahtar)
    assert '("identity", "kayit_id", "gap_id", "task_id", "id")' in kaynak  # altyapı mevcut fonksiyonu aynen kullanır
    assert "tekrar_anahtar_dogrula" not in Path(o.__file__).read_text(encoding="utf-8")


def test_korunan_kopya_salt_okunur_envanter_ve_sha(tmp_path):
    a = _arsiv(tmp_path / "kaynak.duckdb")
    sha = t.sha256(a)
    k = t.koru(a, tmp_path / "korunan")
    try:
        assert stat.S_IMODE(k.stat().st_mode) == 0o444 and stat.S_IMODE(k.parent.stat().st_mode) == 0o555
        assert t.sha256(k) == sha
        env = t.envanter(k)
        assert env["intake_sightings"]["satir"] == 4 and env["intake_sightings"]["birincil_anahtar"] == ["identity", "digest", "observed"]
        assert env["turkey_candidates"]["birincil_anahtar"] == ["gap_id", "url"]
        assert t.sha256(k) == sha  # envanter okuması kaynağı değiştirmez
    finally:
        k.parent.chmod(0o755)


def test_yetkili_surecte_hicbir_senaryo_baslamaz(tmp_path, monkeypatch):
    monkeypatch.setattr(t, "surec_kimligi", lambda: {"uid": 0, "yetkisiz": False})
    monkeypatch.setattr(t, "yazma_denemeleri", lambda k: [])
    r = t.isci(tmp_path / "x.duckdb", tmp_path / "c", tmp_path / "r", "", ["T1"])
    assert r["durum"] == "durduruldu" and "senaryolar" not in r


def test_yazma_kabul_edilirse_durur_ve_kaydedilir(tmp_path, monkeypatch):
    hedef = tmp_path / "yazilabilir.duckdb"
    hedef.write_bytes(b"x")
    d = t.yazma_denemeleri(hedef)  # yazılabilir dosya: denemeler KABUL edilir ve öyle raporlanır
    assert {x["islem"] for x in d} == {"ekleme", "uzerine_yazma", "yeniden_adlandirma", "yeni_dosya"}
    assert any(x["sonuc"] == "KABUL_EDILDI" for x in d)
    monkeypatch.setattr(t, "surec_kimligi", lambda: {"uid": 65534, "yetkisiz": True})
    monkeypatch.setattr(t, "yazma_denemeleri", lambda k: d)
    r = t.isci(hedef, tmp_path / "c", tmp_path / "r", "", ["T1"])
    assert r["durum"] == "durduruldu" and r["neden"] == "korunan_kaynaga_yazma_kabul_edildi"


@pytest.mark.skipif(os.getuid() == 0, reason="root dosya izinlerini aşar; yetkisiz süreçte (CI) koşar")
def test_yetkisiz_surecte_salt_okunur_kaynaga_yazma_reddedilir(tmp_path):
    a = _arsiv(tmp_path / "kaynak.duckdb")
    k = t.koru(a, tmp_path / "korunan")
    try:
        assert all(x["sonuc"] == "reddedildi" for x in t.yazma_denemeleri(k))
    finally:
        k.parent.chmod(0o755)


def test_t1_mevcut_anahtarda_gorulme_gecmisi_kaybi_kimlikleriyle_durur(tmp_path):
    a = _arsiv(tmp_path / "k.duckdb")
    (tmp_path / "c").mkdir()
    with pytest.raises(t.Tutarsizlik) as e:
        t.t1_haber_gorulmesi(a, tmp_path / "c", None, o.Sozluk.yukle())
    assert e.value.kontrol == "gorulme_gecmisi_kaybi"
    assert e.value.kimlikler == ["intake_sightings|h1:d1@2026-12-02", "intake_sightings|h1:d1@2026-12-03"]


def test_t2_mevcut_anahtar_farkli_adaylari_birlestirir_yeni_ornek_ayirir(tmp_path):
    a = _arsiv(tmp_path / "k.duckdb")
    for d in ("c1", "c2"):
        (tmp_path / d).mkdir()
    with pytest.raises(t.Tutarsizlik) as e:
        t.t2_farkli_aday(a, tmp_path / "c1", None, o.Sozluk.yukle())
    assert e.value.kontrol == "yanlis_birlestirme" and e.value.kimlikler == ["turkey_candidates|g1:"]
    assert t.t2_farkli_aday(a, tmp_path / "c2", yeni_ornek, o.Sozluk.yukle()) == {"aday": 3}


def test_t4_eslesme_kalici_uzerine_yazilmaz_ve_eski_gecmis_degismez(tmp_path):
    a = _arsiv(tmp_path / "k.duckdb")
    for d in ("c", "c2", "r"):
        (tmp_path / d).mkdir()
    sonuc = t.t4_eslesme(a, tmp_path / "c", yeni_ornek, o.Sozluk.yukle(), tmp_path / "r")
    satir = list(csv.DictReader(open(tmp_path / "r" / "eslesme.csv", encoding="utf-8")))
    aday = [s for s in satir if s["tablo"] == "turkey_candidates"]
    assert len(aday) == 3 and {s["eski_anahtar"] for s in aday} == {"turkey_candidates|g1:", "turkey_candidates|g2:"}
    assert len({s["yeni_anahtar"] for s in aday}) == 3 and sonuc["inceleme"] >= 1
    inc = list(csv.DictReader(open(tmp_path / "r" / "eslesme_inceleme.csv", encoding="utf-8")))
    assert any(r["eski_anahtar"] == "turkey_candidates|g1:" and r["durum"] == "inceleme_otomatik_karar_yok" for r in inc)
    with pytest.raises(t.Tutarsizlik) as e:  # kalıcı rapor ikinci kez yazılmaz
        t.t4_eslesme(a, tmp_path / "c2", yeni_ornek, o.Sozluk.yukle(), tmp_path / "r")
    assert e.value.kontrol == "eslesme_raporu_zaten_var"


def test_t4_yeni_anahtar_yoksa_basari_sayilmaz(tmp_path):
    a = _arsiv(tmp_path / "k.duckdb")
    for d in ("c", "r"):
        (tmp_path / d).mkdir()
    with pytest.raises(t.Tutarsizlik) as e:
        t.t4_eslesme(a, tmp_path / "c", None, o.Sozluk.yukle(), tmp_path / "r")
    assert e.value.kontrol == "yeni_anahtar_yok" and (tmp_path / "r" / "eslesme.csv").exists()


def test_senaryolar_ayri_kopyada_kimlik_dosyasi_tam_ve_genel_sonuc(tmp_path):
    a = _arsiv(tmp_path / "k.duckdb")
    for d in ("c", "r"):
        (tmp_path / d).mkdir()
    s = o.Sozluk.yukle()
    r1 = t.senaryo_kos("T1", a, tmp_path / "c", tmp_path / "r", None, s)
    r2 = t.senaryo_kos("T2", a, tmp_path / "c", tmp_path / "r", yeni_ornek, s)
    assert (tmp_path / "c" / "T1" / "research.duckdb").exists() and (tmp_path / "c" / "T2" / "research.duckdb").exists()
    assert r1["durum"] == "basarisiz" and r1["durdu"] == "gorulme_gecmisi_kaybi" and r1["kimlik_sayisi"] == 2
    assert (tmp_path / "r" / r1["kimlik_dosyasi"]).read_text(encoding="utf-8").count("\n") == 2
    assert r2["durum"] == "gecti"
    with pytest.raises(FileExistsError):  # aynı senaryo aynı çalışma dizininde ikinci kez koşmaz (karışmaz)
        t.senaryo_kos("T1", a, tmp_path / "c", tmp_path / "r", None, s)


def _ana_kos(tmp_path, monkeypatch, isci_davranisi, ek=(), cikti="kosu", kaynak=None):
    """ana() çalıştırılır; işçi alt süreci yerine verilen davranış uygulanır (yetkisiz kullanıcı gerektirmeden)."""
    import subprocess

    def sahte(komut, **kw):
        if isci_davranisi == "calismaz":  # yorumlayıcı/erişim hatası: sonuç dosyası yazılmaz
            return subprocess.CompletedProcess(komut, 2, "", "Permission denied (deneme)")
        betik = str(Path(t.__file__).resolve())
        t.ana(komut[komut.index(betik) + 1:])  # aynı işçi kodu süreç içinde
        return subprocess.CompletedProcess(komut, 0, "", "")

    monkeypatch.setattr(t.subprocess, "run", sahte)
    if isci_davranisi == "kosar":
        monkeypatch.setattr(t, "surec_kimligi", lambda: {"uid": 65534, "gid": 65534, "CapEff": "0" * 16, "yetkisiz": True})
        monkeypatch.setattr(t, "yazma_denemeleri", lambda k: [{"islem": "ekleme", "hedef": str(k), "sonuc": "reddedildi"}])
    elif isci_davranisi == "durdurur":
        monkeypatch.setattr(t, "surec_kimligi", lambda: {"uid": 0, "yetkisiz": False})
        monkeypatch.setattr(t, "yazma_denemeleri", lambda k: [])
    a = kaynak or tmp_path / "k.duckdb"
    if not a.exists():
        _arsiv(a)
    sha = t.sha256(a)
    donus = t.ana(["--kaynak", str(a), "--cikti", str(tmp_path / cikti), *(ek or ("--senaryo", "T1", "T2"))])
    rapor = json.loads((tmp_path / cikti / "rapor" / "rapor.json").read_text(encoding="utf-8"))
    (tmp_path / cikti / "korunan").chmod(0o755)
    assert t.sha256(a) == sha and rapor["T6"]["kaynak_degismedi"] and rapor["T6"]["korunan_kaynak_degismedi"]
    return donus, rapor


def _sahte_senaryolar(monkeypatch, davranis):
    """Zorunlu T1–T5 için denetlenebilir sahte senaryolar: 'gecer' | 'atlar' | 'kalir'. Her biri kendi çalışma
    kopyasını görür; kopyanın korunan kaynakla bayt bayt aynı başladığı da kaydedilir."""
    izler = {}

    def yap(ad):
        def f(db, calisma, yeni, sozluk, *rapor):
            izler[ad] = {"kopya_sha": t.sha256(db), "dizin_icerigi": sorted(p.name for p in Path(calisma).iterdir())}
            d = davranis.get(ad, "gecer")
            if d == "atlar":
                raise t.Atlandi(f"{ad}: deneme amaçlı atlandı")
            if d == "kalir":
                Path(calisma, "kirli.txt").write_text("hata kalıntısı")  # kendi dizinine iz bırakır
                raise t.Tutarsizlik("deneme_hatasi", [f"{ad}|kimlik-1", f"{ad}|kimlik-2"])
            return {"ad": ad}
        return f

    monkeypatch.setattr(t, "SENARYOLAR", {ad: yap(ad) for ad in t.ZORUNLU})
    return izler


ZORUNLU_ARG = ("--senaryo", *t.ZORUNLU)


def test_genel_sonuc_saf_karar_tablosu():
    g = {"durum": "gecti"}
    t6 = {"durum": "gecti"}
    hepsi = {a: g for a in t.ZORUNLU}
    assert t.genel_sonuc("senaryolar_kostu", hepsi, t6) == ("PASS", [], [])
    atl = dict(hepsi, T3={"durum": "atlandi", "neden": "kaynakta kayıt yok"})
    assert t.genel_sonuc("senaryolar_kostu", atl, t6) == ("EKSIK", [], [{"senaryo": "T3", "neden": "kaynakta kayıt yok"}])
    eksik = {a: g for a in t.ZORUNLU if a != "T5"}
    assert t.genel_sonuc("senaryolar_kostu", eksik, t6)[0] == "EKSIK"  # koşulmayan zorunlu senaryo PASS değildir
    kal = dict(atl, T1={"durum": "basarisiz", "durdu": "kayip_kayit"})
    assert t.genel_sonuc("senaryolar_kostu", kal, t6)[0:2] == ("FAIL", ["T1:kayip_kayit"])  # FAIL atlamadan önce gelir
    assert t.genel_sonuc("senaryolar_kostu", hepsi, {"durum": "basarisiz"})[0] == "FAIL"  # T6 zorunlu
    assert t.genel_sonuc("isci_durdurdu", hepsi, t6)[0] == "FAIL"
    assert t.genel_sonuc("senaryolar_kostu", dict(hepsi, T2={"durum": "?"}), t6)[0] == "FAIL"  # bilinmeyen durum geçmez


def test_uctan_uca_pass_tum_zorunlu_kontroller_gecerse(tmp_path, monkeypatch):
    izler = _sahte_senaryolar(monkeypatch, {})
    donus, r = _ana_kos(tmp_path, monkeypatch, "kosar", ek=ZORUNLU_ARG)
    assert (r["genel_sonuc"], donus, r["basarisiz"], r["atlanan"]) == ("PASS", 0, [], [])
    assert set(izler) == set(t.ZORUNLU) and r["T6"]["durum"] == "gecti"


def test_uctan_uca_atlanan_test_pass_vermez_ve_raporlanir(tmp_path, monkeypatch):
    _sahte_senaryolar(monkeypatch, {"T4": "atlar"})
    donus, r = _ana_kos(tmp_path, monkeypatch, "kosar", ek=ZORUNLU_ARG)
    assert r["genel_sonuc"] == "EKSIK" and donus == 3 and r["basarisiz"] == []
    assert r["atlanan"] == [{"senaryo": "T4", "neden": "T4: deneme amaçlı atlandı"}]
    assert r["isci"]["senaryolar"]["T4"]["durum"] == "atlandi"
    donus2, r2 = _ana_kos(tmp_path, monkeypatch, "kosar", ek=("--senaryo", "T1", "T2"), cikti="kosu_alt")
    assert r2["genel_sonuc"] == "EKSIK" and {x["senaryo"] for x in r2["atlanan"]} == {"T3", "T4", "T5"}
    assert all(x["neden"] == "kosulmadi" for x in r2["atlanan"])


def test_uctan_uca_herhangi_bir_fail_genel_fail(tmp_path, monkeypatch):
    for kalan in t.ZORUNLU:
        davranis = {"T4": "atlar"} if kalan != "T4" else {"T3": "atlar"}  # FAIL, bir atlama varken de önce gelir
        davranis[kalan] = "kalir"
        _sahte_senaryolar(monkeypatch, davranis)
        donus, r = _ana_kos(tmp_path, monkeypatch, "kosar", ek=ZORUNLU_ARG, cikti=f"kosu_{kalan}")
        assert r["genel_sonuc"] == "FAIL" and donus == 1, kalan
        assert r["basarisiz"] == [f"{kalan}:deneme_hatasi"]
        assert r["isci"]["senaryolar"][kalan]["kimlik_sayisi"] == 2  # kimlikler raporda


def test_basarisiz_senaryo_sonraki_basariliyi_kirletmez(tmp_path, monkeypatch):
    """Aynı koşuda T1 kalır (dizinine iz bırakır), T2–T5 sonra koşar: kendi temiz kopyalarıyla başlar ve geçer.
    Ardından yeni bir koşu, önceki FAIL'den etkilenmeden PASS verir."""
    izler = _sahte_senaryolar(monkeypatch, {"T1": "kalir"})
    donus, r = _ana_kos(tmp_path, monkeypatch, "kosar", ek=ZORUNLU_ARG, cikti="ilk")
    korunan_sha = r["T6"]["korunan_sha256_once"]
    assert r["genel_sonuc"] == "FAIL" and r["basarisiz"] == ["T1:deneme_hatasi"]
    for ad in ("T2", "T3", "T4", "T5"):
        assert r["isci"]["senaryolar"][ad]["durum"] == "gecti"
        assert izler[ad]["kopya_sha"] == korunan_sha  # kopya korunan kaynakla bayt bayt aynı başladı
        assert izler[ad]["dizin_icerigi"] == ["research.duckdb"]  # önceki hatanın kalıntısı yok
    assert (tmp_path / "ilk" / "calisma" / "T1" / "kirli.txt").exists()  # kalıntı yalnız T1'in kendi dizininde
    izler2 = _sahte_senaryolar(monkeypatch, {})
    donus2, r2 = _ana_kos(tmp_path, monkeypatch, "kosar", ek=ZORUNLU_ARG, cikti="ikinci")
    assert (r2["genel_sonuc"], donus2, r2["basarisiz"]) == ("PASS", 0, [])
    assert all(v["dizin_icerigi"] == ["research.duckdb"] for v in izler2.values())


def test_gercek_senaryo_kaynakta_kayit_yoksa_atlandi_gecti_degil(tmp_path):
    a = tmp_path / "bos.duckdb"
    with duckdb.connect(str(a)) as db:
        db.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, PRIMARY KEY (identity, digest))")
    for d in ("c", "r"):
        (tmp_path / d).mkdir()
    r = t.senaryo_kos("T2", a, tmp_path / "c", tmp_path / "r", None, o.Sozluk.yukle())
    assert r["durum"] == "atlandi" and "kaynakta sınanacak kayıt yok" in r["neden"]


def test_sonuc_a_isci_calismadi_fail_ve_hata_saklanir(tmp_path, monkeypatch):
    donus, r = _ana_kos(tmp_path, monkeypatch, "calismaz")
    assert donus == 1 and r["genel_sonuc"] == "FAIL" and r["basarisiz"][0] == "isci:isci_calismadi"
    assert r["isci_durumu"] == "isci_calismadi" and r["isci"]["neden"] == "isci_sonuc_yazmadi"
    assert "Permission denied" in r["isci"]["stderr"] and "senaryolar" not in r["isci"]


def test_sonuc_b_isci_guvenlik_kosulunda_durdu_fail(tmp_path, monkeypatch):
    donus, r = _ana_kos(tmp_path, monkeypatch, "durdurur")
    assert donus == 1 and r["genel_sonuc"] == "FAIL"
    assert r["isci_durumu"] == "isci_durdurdu" and r["isci"]["durum"] == "durduruldu"
    assert r["isci"]["surec"]["uid"] == 0 and "senaryolar" not in r["isci"]


def test_sonuc_c_gercek_senaryolar_mevcut_anahtarda_fail(tmp_path, monkeypatch):
    donus, r = _ana_kos(tmp_path, monkeypatch, "kosar")
    assert r["isci_durumu"] == "senaryolar_kostu"
    assert r["isci"]["surec"]["uid"] == 65534 and r["isci"]["yazma_denemeleri"][0]["sonuc"] == "reddedildi"
    s = r["isci"]["senaryolar"]
    assert s["T1"]["durum"] == "basarisiz" and s["T1"]["durdu"] == "gorulme_gecmisi_kaybi"  # mevcut anahtar: beklenen
    assert s["T2"]["durum"] == "basarisiz" and s["T2"]["durdu"] == "yanlis_birlestirme"
    assert donus == 1 and r["genel_sonuc"] == "FAIL"


# ---------------------------------------------------------------- T6 depo bazında hesap, T5 iki koşu

def _korunan(tmp_path, kurucu=None):
    a = _arsiv(tmp_path / "k.duckdb")
    if kurucu:
        with duckdb.connect(str(a)) as db:
            kurucu(db)
    k = t.koru(a, tmp_path / "korunan")
    return k, t.envanter(k)


def test_t6_depo_hesabi_normal_karantina_aciklanamayan_ayri_ve_kimlikli(tmp_path):
    def kur(db):
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload VARCHAR, "
                   "sources VARCHAR, PRIMARY KEY (kind, key, digest))")
        db.execute("""INSERT INTO knowledge_entries VALUES ('bulgu','k1','d1','{"title":"Buğday verimi"}','[]'),
                      ('bulgu','k2','d2','{"title":"x","geri_cekildi":"true"}','[]')""")
        db.execute("CREATE TABLE hazine_indeks (anahtar VARCHAR PRIMARY KEY)")
        db.execute("INSERT INTO hazine_indeks VALUES ('i1')")
    k, env = _korunan(tmp_path, kur)
    (tmp_path / "r").mkdir()
    try:
        m = t.mantiksal_esitlik(k, env, tmp_path / "r")
    finally:
        k.parent.chmod(0o755)
    ke = m["depo"]["knowledge_entries"]
    assert (ke["kaynak"], ke["normal"], ke["karantina"], ke["aciklanamayan"], ke["akis_okunan"]) == (2, 1, 1, 0, 1)
    assert ke["tutuyor"]
    dis = {(d["depo"], d["durum"]): d for d in m["karsilastirma_disi"]["kayitlar"]}
    kar = dis[("knowledge_entries", "karantina")]
    assert kar["kimlik"] == '["bulgu", "k2", "d2"]' and kar["gerekce"].startswith("geri_cekildi")  # gerekçe + kimlik
    ind = dis[("hazine_indeks", "okuma_disi")]
    assert ind["kimlik"] == '["i1"]' and "okumaz" in ind["gerekce"]
    assert m["depo"]["hazine_indeks"]["okuma_disi"] == 1 and m["depo"]["hazine_indeks"]["tutuyor"]
    assert m["karantina_sayaci"]["tutuyor"] and m["karantina_sayaci"]["bagimsiz"]["geri_cekildi"] == 1
    assert m["karsilastirma_disi"]["kirilim"]["knowledge_entries"] == {"karantina:geri_cekildi:payload.geri_cekildi": 1}
    # Dosya kayıtları kendi deposuna açıkça eşlenir ve hesaba girer (filtreyle düşmez)
    assert m["dosya_depo_eslemesi"] and all(e["depo"] == f"dosya:{e['dosya']}" for e in m["dosya_depo_eslemesi"])
    for e in m["dosya_depo_eslemesi"]:
        d = m["depo"][e["depo"]]
        assert d["kaynak_turu"] == "dosya" and d["kaynak"] == sum(v for v in e["listeler"].values() if v)
        assert d["kaynak"] == d["normal"] + d["karantina"] and d["tutuyor"]
    satir = list(csv.reader((tmp_path / "r" / "T6_kayit_hesabi.csv").open(encoding="utf-8")))
    assert len(satir) - 1 == sum(v["kaynak"] for v in m["depo"].values())  # her kaynak kayıt tek satır
    assert not m["tutmayan_depo"]


def test_t6_aciklanamayan_tablo_ve_akis_uyusmazligi_fail(tmp_path, monkeypatch):
    def kur(db):
        db.execute("CREATE TABLE gizli_tablo (id VARCHAR PRIMARY KEY)")
        db.execute("INSERT INTO gizli_tablo VALUES ('g1'), ('g2')")
    k, env = _korunan(tmp_path, kur)
    from app import hazine_duzen as hd
    asil = hd._tablo_satirlari

    def gizle(db):  # okuma yolu bir tabloyu sessizce atlarsa: açıklanamayan
        for h in asil(db):
            if h.get("_depo") != "gizli_tablo":
                yield h
    monkeypatch.setattr(hd, "_tablo_satirlari", gizle)
    try:
        m = t.mantiksal_esitlik(k, env)
    finally:
        k.parent.chmod(0o755)
    assert m["depo"]["gizli_tablo"]["aciklanamayan"] == 2 and "gizli_tablo" in m["tutmayan_depo"]
    monkeypatch.setattr(hd, "_tablo_satirlari", asil)

    asil_akis = o.hazine_kayitlari

    def eksik_akis(*a, **kw):  # akış bir normal kaydı düşürürse: kimliğiyle açıklanamayan
        for i, h in enumerate(asil_akis(*a, **kw)):
            if i != 0:
                yield h
    monkeypatch.setattr(o, "hazine_kayitlari", eksik_akis)
    k2 = t.koru(tmp_path / "k.duckdb", tmp_path / "korunan2")
    env2 = t.envanter(k2)
    try:
        m2 = t.mantiksal_esitlik(k2, env2)
    finally:
        k2.parent.chmod(0o755)
    bozuk = [d for d, v in m2["tutmayan_depo"].items() if v["akis_anahtar_uyusmayan"]]
    assert bozuk and m2["tutmayan_depo"][bozuk[0]]["kimlik_ornek"]


def test_t6_calisma_kopyasi_kimlik_ve_icerik_karsilastirmasi(tmp_path):
    k, env = _korunan(tmp_path)
    kopya = tmp_path / "kopya.duckdb"
    import shutil
    shutil.copyfile(k, kopya)
    kopya.chmod(0o644)
    try:
        assert t.kopya_karsilastir(k, kopya, env) == {}
        with duckdb.connect(str(kopya)) as db:
            db.execute("UPDATE turkey_candidates SET title='değişti' WHERE url='https://a.org/1'")
            db.execute("DELETE FROM intake_sightings WHERE observed='2026-12-03'")
        f = t.kopya_karsilastir(k, kopya, env)
    finally:
        k.parent.chmod(0o755)
    assert f["turkey_candidates"]["icerik_farkli"] == 1 and f["turkey_candidates"]["eksik"] == 0
    assert f["intake_sightings"]["eksik"] == 1 and '"2026-12-03"' in f["intake_sightings"]["kimlik_ornek"][0]


def _yalniz_aday_arsivi(yol):
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE turkey_candidates (gap_id VARCHAR, url VARCHAR, domain VARCHAR, title VARCHAR, "
                   "query VARCHAR, turkish_domain BOOLEAN, first_seen DATE, last_seen DATE, PRIMARY KEY (gap_id, url))")
        db.execute("INSERT INTO turkey_candidates VALUES "
                   "('g1','https://a.org/1','a.org','Kuraklık ve sulama','q',true,'2026-12-01','2026-12-01'), "
                   "('g1','https://b.org/2','b.org','Hayvan yemi fiyatları','q',true,'2026-12-01','2026-12-01')")
    return yol


def test_t5_iki_kosu_envanterleri_ayri_ve_anahtar_tekilse_gecer(tmp_path):
    a = _yalniz_aday_arsivi(tmp_path / "a.duckdb")
    for d in ("c", "r"):
        (tmp_path / d).mkdir()
    r = t.senaryo_kos("T5", a, tmp_path / "c", tmp_path / "r", yeni_ornek, o.Sozluk.yukle())
    assert r["durum"] == "gecti", r
    assert r["ikinci_kosu_yeni_surum"] == {"sinif_gecmisi_tablosuna_gore": 0, "yazim_sayacina_gore": 0}
    assert r["karar_karsilastirma"]["farkli_anahtar"] == 0 and r["ilk_kosu_gecmisi"]["degismedi"]
    env = json.loads((tmp_path / "r" / "T5_envanter.json").read_text(encoding="utf-8"))
    assert list(env) == ["kosu_1_baslangic", "kosu_1_bitis", "kosu_2_baslangic", "kosu_2_bitis"]
    assert env["kosu_1_baslangic"]["dosya_var"] is False
    assert env["kosu_1_bitis"]["sinif_gecmisi_kosu_depo"]["t5_1"]["turkey_candidates"] == 2  # + dosya deposu kayıtları
    assert "t5_2" not in env["kosu_2_bitis"]["sinif_gecmisi_kosu_depo"]
    assert r["kosu_1"]["karar"] == r["kosu_2"]["karar"] == 2 + 553  # 2 aday + takvim dosyası kayıtları
    assert set(r["ikinci_kosu_tablo_artisi"]) <= set(t.T5_ARTISI_BEKLENEN)


def test_t5_mevcut_anahtarda_ikinci_kosu_yeni_surum_kimlikleriyle_fail(tmp_path):
    a = _yalniz_aday_arsivi(tmp_path / "a.duckdb")
    for d in ("c", "r"):
        (tmp_path / d).mkdir()
    r = t.senaryo_kos("T5", a, tmp_path / "c", tmp_path / "r", None, o.Sozluk.yukle())
    assert r["durum"] == "basarisiz" and r["durdu"] == "ikinci_kosuda_yeni_surum"
    assert r["ek"]["ikinci_kosu_yeni_surum"]["sinif_gecmisi_tablosuna_gore"] > 0
    assert r["ek"]["ilk_kosu_gecmisi"]["degismedi"]  # eski geçmiş silinmez; yalnız yeni sürüm eklenir
    assert (tmp_path / "r" / r["kimlik_dosyasi"]).read_text(encoding="utf-8").strip()


def test_t5_iki_kosunun_kararlari_farkliysa_degisen_kayitlar_raporlanir(tmp_path, monkeypatch):
    a = _yalniz_aday_arsivi(tmp_path / "a.duckdb")
    for d in ("c", "r"):
        (tmp_path / d).mkdir()
    asil, sayac = o.calistir, {"n": 0}

    def degisen(*args, **kw):
        r = asil(*args, **kw)
        sayac["n"] += 1
        if sayac["n"] == 2:
            r["kararlar"][0] = dict(r["kararlar"][0], sinif="baska_sinif")
        return r
    monkeypatch.setattr(o, "calistir", degisen)
    r = t.senaryo_kos("T5", a, tmp_path / "c", tmp_path / "r", yeni_ornek, o.Sozluk.yukle())
    assert r["durum"] == "basarisiz" and r["durdu"] == "iki_kosunun_kararlari_farkli" and r["kimlik_sayisi"] == 1
    fark = list(csv.DictReader((tmp_path / "r" / "T5_karar_farklari.csv").open(encoding="utf-8")))
    assert len(fark) == 1 and "baska_sinif" in fark[0]["kosu_2"] and "baska_sinif" not in fark[0]["kosu_1"]
