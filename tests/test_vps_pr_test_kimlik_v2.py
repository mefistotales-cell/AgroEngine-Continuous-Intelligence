"""PR VPS test altyapısına eklenen kimlik-v2 senaryosunun testleri (issue #511)."""
import copy
import json
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app import vps_pr_test as v  # noqa: E402

YML = (KOK / ".github" / "workflows" / "pr-vps-test.yml").read_text(encoding="utf-8")
SH = (KOK / "scripts" / "server" / "pr_vps_test.sh").read_text(encoding="utf-8")

GECERLI = {
    "durum": "gecti",
    "adimlar": {
        "v1": {"kosu": 0, "aday_anahtar": 263, "gelis_kosulari": None, "inceleme_aday_satir": 258},
        "v2_1": {"kosu": 0, "eslesme_inceleme": 263, "gelis_kosulari": 1, "karar_aktarildi_sifirdan_farkli": 0,
                 "v1_inceleme_aday_korunan": 258, "v1_inceleme_aday_toplam": 258},
        "v2_2": {"kosu": 0, "eslesme_inceleme": 263, "gelis_kosulari": 2, "karar_aktarildi_sifirdan_farkli": 0,
                 "v1_inceleme_aday_korunan": 258, "v1_inceleme_aday_toplam": 258},
    },
    "v2_kosulari": {"v2_1": {"yeni_surum_kural": 2107, "yeni_surum_son": 0},
                    "v2_2": {"yeni_surum_kural": 0, "yeni_surum_son": 0}},
    "yinelenen_anahtar_mutabakati": {"mutabakat_tutar": True},
    "gorev": {"gorev_eslesme": {"eslenemeyen_eski_gorev": 0, "otomatik_devir": 0}},
    "t5": {"durum": "gecti", "zorunlu_artis_olculen": {"gelis_gecmisi": 10, "kosu": 0, "gelis_kosulari": 1},
           "icerik_butunlugu_sorunlar": []},
}


def _boz(yol, deger):
    d = copy.deepcopy(GECERLI)
    hedef = d
    for a in yol[:-1]:
        hedef = hedef[a]
    hedef[yol[-1]] = deger
    return d


def test_kimlik_v2_acik_secenek_ve_v1_varsayilan_korunur():
    assert "kimlik-v2" in v.SENARYOLAR
    assert v.SENARYOLAR[:-1] == ("hepsi", "motor-tek", "motor-ortak", "senaryolar", "sinav-80", "durum",
                                 "temizle-degil", "siniflandirma", "eksik")
    assert "  - kimlik-v2\n" in YML
    assert "default: hepsi" in YML
    kaynak = (KOK / "app" / "vps_pr_test.py").read_text(encoding="utf-8")
    # v2 yalnız yeni senaryoda; mevcut siniflandirma/eksik çağrıları kimlik sürümü vermez (varsayılan v1)
    assert "kimlik_surumu=1)" in kaynak
    assert 'ortak_sinif.karsilastir(hedef, db=kopya, jsonl=jsonl, ai_butce=0, kosu=hedef.parent.name)' in kaynak
    assert '"tara", "--db", kopya, "--cikti", str(hedef), "--kuyruk", str(hedef / "kuyruk.sqlite"), "--en-cok", "500"' in kaynak


def test_hepsi_senaryosu_kimlik_v2_calistirmaz(tmp_path, monkeypatch):
    cagrildi = []
    monkeypatch.setattr(v, "kimlik_v2", lambda c: cagrildi.append(c) or {"durum": "gecti"})
    monkeypatch.setattr(v, "motor_tek", lambda *a, **k: [])
    monkeypatch.setattr(v, "sinav_80", lambda: [])
    monkeypatch.setattr(v, "il_listesi", lambda: [])
    v.kos(tmp_path / "h", "durum", iller=[])
    assert cagrildi == []


def test_gecerli_mutabakat_tutarsizlik_uretmez():
    assert v.kimlik_v2_kontrolleri(GECERLI) == []


@pytest.mark.parametrize("ad,yol,deger", [
    ("kosu sifir degil", ["adimlar", "v2_1", "kosu"], 1),
    ("karar aktarildi", ["adimlar", "v2_2", "karar_aktarildi_sifirdan_farkli"], 1),
    ("inceleme korunmadi", ["adimlar", "v2_1", "v1_inceleme_aday_korunan"], 257),
    ("eslesme_inceleme 263 degil", ["adimlar", "v2_1", "eslesme_inceleme"], 262),
    ("gelis_kosulari +0", ["adimlar", "v2_2", "gelis_kosulari"], 1),
    ("gelis_kosulari +2", ["adimlar", "v2_1", "gelis_kosulari"], 2),
    ("v2_2 yeni surum", ["v2_kosulari", "v2_2", "yeni_surum_kural"], 3),
    ("yinelenen mutabakat", ["yinelenen_anahtar_mutabakati", "mutabakat_tutar"], False),
    ("gorev eslenemeyen", ["gorev", "gorev_eslesme", "eslenemeyen_eski_gorev"], 1),
    ("gorev otomatik devir", ["gorev", "gorev_eslesme", "otomatik_devir"], 2),
    ("T5 basarisiz", ["t5", "durum"], "basarisiz"),
    ("T5 gelis_kosulari +0", ["t5", "zorunlu_artis_olculen", "gelis_kosulari"], 0),
    ("T5 kosu +1", ["t5", "zorunlu_artis_olculen", "kosu"], 1),
    ("T5 icerik sorunu", ["t5", "icerik_butunlugu_sorunlar"], [{"tablo": "kosu"}]),
])
def test_mutabakat_tutarsizligi_yakalanir(ad, yol, deger):
    assert v.kimlik_v2_kontrolleri(_boz(yol, deger)), ad


def _db_kayit(d, ad, **degis):
    kayit = {"db_sha256": "a" * 64, "db_kimlik": "10 20 30 40", "wal_var": False, "wal_sha256": None, "wal_kimlik": None}
    kayit.update(degis)
    (d / f"uretim-db-{ad}.json").write_text(json.dumps(kayit), encoding="utf-8")


def test_uretim_db_once_sonra_esit(tmp_path):
    _db_kayit(tmp_path, "once")
    _db_kayit(tmp_path, "sonra")
    assert v.uretim_db_karsilastir(tmp_path)["durum"] == "degismedi"


@pytest.mark.parametrize("degis,alan", [
    ({"db_sha256": "b" * 64}, "db_sha256"),
    ({"db_kimlik": "10 21 30 40"}, "db_kimlik"),
    ({"wal_var": True, "wal_sha256": "c" * 64, "wal_kimlik": "1 2 3 4"}, "wal_var"),
])
def test_uretim_db_once_sonra_farkli(tmp_path, degis, alan):
    _db_kayit(tmp_path, "once")
    _db_kayit(tmp_path, "sonra", **degis)
    r = v.uretim_db_karsilastir(tmp_path)
    assert r["durum"] == "degisti" and alan in r["farkli_alanlar"]


def test_uretim_db_kaydi_yoksa_olculemedi(tmp_path):
    assert v.uretim_db_karsilastir(tmp_path)["durum"] == "olculemedi"
    _db_kayit(tmp_path, "once", db_sha256="olculemedi")
    _db_kayit(tmp_path, "sonra", db_sha256="olculemedi")
    assert v.uretim_db_karsilastir(tmp_path)["durum"] == "olculemedi"


def _kapi(dizin):
    import subprocess
    return subprocess.run([sys.executable, "-m", "app.vps_pr_test", "--kapi", str(dizin)], cwd=KOK,
                          capture_output=True, text=True)


def _govde(**ek):
    g = {"senaryo": "kimlik-v2", "durum": "olculdu", "tutar": True, "giren": 1, "islenen": 1, "atlanan_sayi": 0,
         "kimlik_v2": {"durum": "gecti"}, "publish_enabled": False}
    g.update(ek)
    return g


def test_kapi_kimlik_v2_yesil_ve_db_farki_kirmizi(tmp_path):
    iyi = tmp_path / "iyi"
    iyi.mkdir()
    (iyi / "vps-test.json").write_text(json.dumps(_govde()), encoding="utf-8")
    _db_kayit(iyi, "once")
    _db_kayit(iyi, "sonra")
    r = _kapi(iyi)
    assert r.returncode == 0 and "kapi=yesil" in r.stdout, r.stdout
    kotu = tmp_path / "kotu"
    kotu.mkdir()
    (kotu / "vps-test.json").write_text(json.dumps(_govde()), encoding="utf-8")
    _db_kayit(kotu, "once")
    _db_kayit(kotu, "sonra", db_sha256="b" * 64)
    r = _kapi(kotu)
    assert r.returncode == 1 and "uretim DB degisti" in r.stdout
    yok = tmp_path / "yok"
    yok.mkdir()
    (yok / "vps-test.json").write_text(json.dumps(_govde()), encoding="utf-8")
    assert _kapi(yok).returncode == 1


def test_kimlik_v2_kopya_yoksa_olculemedi(tmp_path, monkeypatch):
    monkeypatch.delenv("HAZINE_KOPYA", raising=False)
    g = v.kos(tmp_path / "k", "kimlik-v2", iller=[])
    assert g["durum"] == "olculemedi" and g["publish_enabled"] is False
    assert g["kimlik_v2"]["neden"] == "hazine kopyası yok"


def _adim(ad):
    bas = YML.index(ad)
    return YML[bas:YML.index("\n      - ", bas + 1)]


def test_workflow_kimlik_v2_rapor_dalina_yazmaz_ve_ayri_yapit():
    assert "if: inputs.senaryo != 'kimlik-v2'" in _adim("- name: test/pr-vps-test dalına yaz")
    i = YML.index("path: rapor-dal")
    assert "if: inputs.senaryo != 'kimlik-v2'" in YML[YML.rindex("      - uses:", 0, i):i]
    yapit = _adim("- name: Yapıt")
    assert "pr-vps-test-kimlik-v2-{0}-{1}', github.run_id, github.sha)" in yapit
    assert "|| 'pr-vps-test' }}" in yapit


def test_yayin_kapali_ve_systemctl_lint_korunur():
    assert '"publish_enabled": False' in (KOK / "app" / "vps_pr_test.py").read_text(encoding="utf-8")
    assert "systemctl (stop|restart).*agroengine-(cycle|stres|watch)" in YML
    for yasak in ("systemctl stop", "systemctl restart", "systemctl enable", "systemctl disable"):
        assert yasak not in SH
    assert 'if [ "$SENARYO" = "kimlik-v2" ]; then\n  uretim_db_kayit once' in SH
    assert "duckdb.connect" not in SH[SH.index("uretim_db_kayit() {"):SH.index("EK_ORTAM=()")]


# --- ek kanıt: eski satır korunması, belirsiz eşleşme, yeni satır görev ilişkisi, tekrar koşusu ---
KANIT_GECERLI = {
    "inceleme_kaniti": {
        "eski_aday_satir": 2, "birebir_ayni_satir": 2, "full_outer_uyusmazlik": 0, "hash_esit": True,
        "karar_aktarildi_sifirdan_farkli": 0, "yeni_aday_karar_verilmis": 0, "yeni_aday_satir": 3,
        "yeni_aday_eslesmeye_bagli": 3, "eslesme_inceleme_durum": {"inceleme_otomatik_birlestirme_yok": 3}},
    "yeni_satir_gorev_iliskisi": {
        "yeni_aday_satir": 3, "yetim_yeni_satir": 0, "gorevsiz_yeni_satir": 0, "iliskisiz_gorev": 0,
        "mukerrer_gorev_alan": 0, "mukerrer_gorev_alan_kayit": 0, "mukerrer_inceleme_anahtari": 0,
        "otomatik_devir": 0},
    "kuyruk_anlik": {k: {"kuyruk": 5, "kuyruk_hash": "h"} for k in ("v2_1", "v2_2", "v2_3")},
    "v2_kosulari": {"v2_3": {"yeni_surum_kural": 0, "yeni_surum_son": 0}},
}


def test_ek_kanit_gecerli_tutarsizlik_uretmez():
    assert v.kimlik_v2_kanit_kontrolleri(copy.deepcopy(KANIT_GECERLI)) == []


EK_BOZUK = [("kanıt yok", None), ("uyusmazlik", "inceleme_kaniti.full_outer_uyusmazlik.1"),
           ("karar aktarımı", "inceleme_kaniti.karar_aktarildi_sifirdan_farkli.1"),
           ("yeni satırda karar", "inceleme_kaniti.yeni_aday_karar_verilmis.1"),
           ("bağsız yeni satır", "inceleme_kaniti.yeni_aday_eslesmeye_bagli.2"),
           ("yetim", "yeni_satir_gorev_iliskisi.yetim_yeni_satir.1"),
           ("ilişkisiz", "yeni_satir_gorev_iliskisi.iliskisiz_gorev.1"),
           ("mükerrer görev+alan", "yeni_satir_gorev_iliskisi.mukerrer_gorev_alan.1"),
           ("otomatik devir", "yeni_satir_gorev_iliskisi.otomatik_devir.1"),
           ("v2_3 yeni sürüm", "v2_kosulari.v2_3.yeni_surum_kural.1")]


@pytest.mark.parametrize("ad,boz", EK_BOZUK)
def test_ek_kanit_tutarsizligi_yakalanir(ad, boz):
    d = copy.deepcopy(KANIT_GECERLI)
    if boz is None:
        d.pop("inceleme_kaniti")
    else:
        *yol, deger = boz.split(".")
        hedef = d
        for a in yol[:-1]:
            hedef = hedef[a]
        hedef[yol[-1]] = int(deger)
    assert v.kimlik_v2_kanit_kontrolleri(d), ad


def test_ek_kanit_belirsiz_eslesme_insan_incelemesinde_degilse_yakalanir():
    d = copy.deepcopy(KANIT_GECERLI)
    d["inceleme_kaniti"]["eslesme_inceleme_durum"] = {"otomatik_birlesti": 3}
    assert v.kimlik_v2_kanit_kontrolleri(d)




@pytest.mark.parametrize("adim", ["v2_2", "v2_3"])
def test_ek_kanit_tekrar_kosusunda_kuyruk_degisimi_yakalanir(adim):
    d = copy.deepcopy(KANIT_GECERLI)
    d["kuyruk_anlik"][adim] = {"kuyruk": 6, "kuyruk_hash": "baska"}
    assert v.kimlik_v2_kanit_kontrolleri(d)
    d = copy.deepcopy(KANIT_GECERLI)
    d["kuyruk_anlik"].pop(adim)
    assert v.kimlik_v2_kanit_kontrolleri(d)


def _kuyruk_db(yol, satirlar):
    import sqlite3
    c = sqlite3.connect(yol)
    c.execute("CREATE TABLE inceleme_kuyrugu (anahtar TEXT PRIMARY KEY, kosu TEXT, neden TEXT, aday_motor TEXT,"
              " aday_konu TEXT, guven REAL, ai_gerekce TEXT, yeni_kavramlar TEXT, durum TEXT, tarih TEXT)")
    c.executemany("INSERT INTO inceleme_kuyrugu VALUES (?,?,?,?,?,?,?,?,?,?)", satirlar)
    c.execute("CREATE TABLE inceleme_eslesme (eski_anahtar TEXT, yeni_anahtar TEXT, eski_durum TEXT, yeni_durum TEXT,"
              " karar_aktarildi INTEGER, ilk_kosu TEXT)")
    c.execute("CREATE TABLE eslesme_inceleme (eski_anahtar TEXT, yeni_anahtar_sayisi INTEGER, yeni_anahtarlar TEXT,"
              " durum TEXT, kosu TEXT)")
    c.commit()
    c.close()
    return yol


ESKI = [("turkey_candidates|a:", "v1", "yetersiz_baglam", None, None, 0.1, None, None, "bekliyor", "t1"),
        ("world_candidates|b:", "v1", "dusuk_guven", None, None, 0.2, None, None, "bekliyor", "t1"),
        ("knowledge_entries|x", "v1", "eksik_aciklama", None, None, 0.3, None, None, "bekliyor", "t1")]
YENI = [("turkey_candidates|a|u1", "v2_1", "eksik_aciklama", None, None, 0.4, None, None, "bekliyor", "t2")]


def _eslesme_ekle(yol, karar=0, durum="inceleme_otomatik_birlestirme_yok"):
    import sqlite3
    c = sqlite3.connect(yol)
    c.execute("INSERT INTO inceleme_eslesme VALUES (?,?,?,?,?,?)",
              ("turkey_candidates|a:", "turkey_candidates|a|u1", "bekliyor", "bekliyor", karar, "v2_1"))
    c.execute("INSERT INTO eslesme_inceleme VALUES (?,?,?,?,?)", ("turkey_candidates|a:", 2, "x", durum, "v2_1"))
    c.commit()
    c.close()


def test_inceleme_kaniti_korunan_eski_satirlar(tmp_path):
    v1 = _kuyruk_db(tmp_path / "v1.sqlite", ESKI)
    v2 = _kuyruk_db(tmp_path / "v2.sqlite", ESKI + YENI)
    _eslesme_ekle(v2)
    k = v.kimlik_v2_inceleme_kaniti(v1, v2)
    assert k["eski_aday_satir"] == 2 and k["birebir_ayni_satir"] == 2
    assert k["full_outer_uyusmazlik"] == 0 and k["hash_esit"] is True
    assert k["yeni_aday_satir"] == 1 and k["yeni_aday_eslesmeye_bagli"] == 1
    assert k["karar_aktarildi_sifirdan_farkli"] == 0 and k["yeni_aday_karar_verilmis"] == 0
    assert v._kv2_kuyruk_anlik(v2)["kuyruk"] == 4




@pytest.mark.parametrize("degis", ["durum", "neden", "tarih", "silindi"])
def test_inceleme_kaniti_degisen_eski_satiri_yakalar(tmp_path, degis):
    v1 = _kuyruk_db(tmp_path / "v1.sqlite", ESKI)
    satirlar = [list(r) for r in ESKI]
    if degis == "durum":
        satirlar[0][8] = "onaylandi"
    elif degis == "neden":
        satirlar[0][2] = "baska"
    elif degis == "tarih":
        satirlar[0][9] = "t9"
    else:
        satirlar.pop(0)
    v2 = _kuyruk_db(tmp_path / "v2.sqlite", [tuple(r) for r in satirlar] + YENI)
    _eslesme_ekle(v2)
    k = v.kimlik_v2_inceleme_kaniti(v1, v2)
    assert k["full_outer_uyusmazlik"] >= 1 and k["hash_esit"] is False
    d = copy.deepcopy(KANIT_GECERLI)
    d["inceleme_kaniti"].update({x: k[x] for x in ("full_outer_uyusmazlik", "hash_esit", "birebir_ayni_satir",
                                                   "eski_aday_satir")})
    assert v.kimlik_v2_kanit_kontrolleri(d)


def test_inceleme_kaniti_karar_aktarimini_sayar(tmp_path):
    v1 = _kuyruk_db(tmp_path / "v1.sqlite", ESKI)
    v2 = _kuyruk_db(tmp_path / "v2.sqlite", ESKI + YENI)
    _eslesme_ekle(v2, karar=1)
    assert v.kimlik_v2_inceleme_kaniti(v1, v2)["karar_aktarildi_sifirdan_farkli"] == 1
