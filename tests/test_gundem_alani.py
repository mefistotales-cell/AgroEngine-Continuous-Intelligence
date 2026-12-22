"""Gündem alanı etiketi: sabit liste, boş ya da serbest metin yok; 'belirsiz' ayrı sayılır (ağırlıkların ölçümü için)."""
import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import arastirma_gundemi as g
from app import arastirma_kuyrugu as k
from app import stres_yurutucu as sy

ROOT = Path(__file__).resolve().parents[1]
BEKLENEN = ["tarim_teknolojisi", "hayvancilik_yem", "uretim_maliyetleri", "patent_arge", "iklim_su_toprak", "diger", "belirsiz"]


def test_etiket_listesi_sabit_ve_ayri_belirsiz():
    assert g.etiketler() == BEKLENEN
    assert g.hedef_yuzdeleri() == {"tarim_teknolojisi": 30, "hayvancilik_yem": 30, "uretim_maliyetleri": 10, "patent_arge": 15,
                                   "iklim_su_toprak": 15}
    assert g.etiket_gecerli("belirsiz") and not g.etiket_gecerli("") and not g.etiket_gecerli("tarim") and not g.etiket_gecerli(None)


def test_alan_etiketi_uc_durum():
    assert g.alan_etiketi("teknoloji") == "tarim_teknolojisi"
    assert g.alan_etiketi("hayvancilik") == "hayvancilik_yem"
    assert g.alan_etiketi("bilim") == "diger" and g.alan_etiketi("pazar") == "diger"  # konusu bildirilmiş, ağırlıksız
    assert g.alan_etiketi("bilinmeyen_konu") == "belirsiz"
    assert g.alan_etiketi("") == "belirsiz" and g.alan_etiketi(None) == "belirsiz"
    assert g.alan_etiketi("bilinmeyen_konu", "dekar başına maliyet hesabı") == "uretim_maliyetleri"  # metin anahtar kelimesi


def test_diger_konulari_tanimli():
    for d in g.yukle()["diger_konulari"]:
        assert d["konu"] and len(d["tanim"]) >= 20


def _gorev(gid, konu, eksik="x"):
    return {"gorev_id": gid, "kaynak": "envanter", "kaynak_kimligi": gid, "konu": konu, "urun": None, "kapsam": "Türkiye",
            "eksik": eksik, "gerekce": "deneme", "oncelik": "P1", "eksiklik": "baslanmadi", "onerilen_kaynaklar": [],
            "basari_olcutu": "deneme", "talep_eden": "envanter"}


def test_kuyruk_gundem_alani_asla_bos_ve_belirsiz_ayri_sayilir(tmp_path):
    db = str(tmp_path / "k.sqlite")
    k.uret(db, [_gorev("a", "teknoloji"), _gorev("b", "bilim"), _gorev("c", "bilinmeyen_konu"), _gorev("d", "bilinmeyen_konu")])
    with sqlite3.connect(db) as c:
        degerler = [r[0] for r in c.execute("SELECT gundem_alani FROM gorevler")]
    assert all(v in g.etiketler() for v in degerler) and "" not in degerler
    say = k.durum(db)["gundem_alani"]
    assert set(say) == set(BEKLENEN)
    assert say["tarim_teknolojisi"] == 1 and say["diger"] == 1 and say["belirsiz"] == 2


def test_eski_bos_etiketler_doldurulur(tmp_path):
    db = str(tmp_path / "k.sqlite")
    k.uret(db, [_gorev("a", "bilim"), _gorev("b", "bilinmeyen_konu")])
    with sqlite3.connect(db) as c:
        c.execute("UPDATE gorevler SET gundem_alani=''")
        c.execute("UPDATE gorevler SET gundem_alani=NULL WHERE gorev_id='b'")
    k.uret(db, [_gorev("a", "bilim")])  # yeniden açılışta gundem_doldur çalışır
    with sqlite3.connect(db) as c:
        v = dict(c.execute("SELECT gorev_id, gundem_alani FROM gorevler"))
    assert v == {"a": "diger", "b": "belirsiz"}


def test_alan_dagilimi_pencere_ve_eski_veritabani(tmp_path):
    db = str(tmp_path / "k.sqlite")
    k.uret(db, [_gorev("a", "teknoloji"), _gorev("b", "bilinmeyen_konu")])
    simdi = datetime.now(timezone.utc)
    k.al(db, "sunucu", simdi=simdi)
    bas = (simdi - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    bit = (simdi + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    pencere = k.alan_dagilimi(db, bas, bit)
    assert sum(pencere.values()) == 1 and set(pencere) == set(BEKLENEN)
    assert sum(k.alan_dagilimi(db, "2000-01-01T00:00:00Z", "2000-01-02T00:00:00Z").values()) == 0
    # alan sütunu olmayan eski veritabanı: hepsi 'belirsiz'
    eski = tmp_path / "eski.sqlite"
    with sqlite3.connect(eski) as c:
        c.execute("CREATE TABLE gorevler(gorev_id TEXT, konu TEXT)")
        c.execute("INSERT INTO gorevler VALUES('x','ekonomi')")
    assert k.alan_dagilimi(str(eski))["belirsiz"] == 1
    assert k.alan_dagilimi(str(tmp_path / "yok.sqlite")) is None  # okunamıyorsa ölçülemedi, 0 yazılmaz


def test_stres_gorevleri_sabit_listeden_etiketli():
    cfg = sy.yukle()
    for gorev in cfg["gorevler"]:
        assert gorev["gundem_alani"] in BEKLENEN, gorev["ad"]
    say = {e: sum(1 for x in cfg["gorevler"] if x["gundem_alani"] == e) for e in BEKLENEN}
    assert say["patent_arge"] >= 1 and say["belirsiz"] >= 1
    assert sy.gundem_etiketi({}) == "belirsiz" and sy.gundem_etiketi({"gundem_alani": "serbest metin"}) == "belirsiz"


def test_gundem_dagilimi_belirsiz_ayri_ve_hedef_yanda():
    gor = [{"gundem_alani": "patent_arge", "sure_sn": "10"}, {"gundem_alani": "belirsiz", "sure_sn": "30"},
           {"gundem_alani": "", "sure_sn": "20"}, {"gundem_alani": "uydurma", "sure_sn": "0"}]
    s = {(r["olcu"], r["alan"]): r for r in sy.gundem_dagilimi(gor, {e: 0 for e in BEKLENEN})}
    assert s[("gorev", "patent_arge")]["sayi"] == 1 and s[("gorev", "patent_arge")]["hedef_yuzde"] == 15
    assert s[("gorev", "belirsiz")]["sayi"] == 3 and s[("gorev", "belirsiz")]["pay_yuzde"] == 75.0  # boş ve geçersiz de belirsiz
    assert s[("gorev", "belirsiz")]["hedef_yuzde"] == "hedef_yok"
    assert len([r for r in s if r[0] == "kuyruk"]) == 7  # her etiket satırı var, sıfır da yazılır


def test_csv_baslik_degisince_eski_satirlar_korunur(tmp_path):
    yol = tmp_path / "g.csv"
    sy.csv_ekle(yol, {"a": "1", "b": "2"})
    sy.csv_ekle(yol, {"a": "3", "b": "4", "gundem_alani": "belirsiz"})
    r = sy.csv_oku(yol)
    assert [x["a"] for x in r] == ["1", "3"] and r[0]["gundem_alani"] == "" and r[1]["gundem_alani"] == "belirsiz"


def test_saatlik_rapor_gundem_bolumu_ve_csv(tmp_path):
    from tests.test_stres_yurutucu import kisa_cfg
    cfg = kisa_cfg()
    for gorev, e in zip(cfg["gorevler"], ("iklim_su_toprak", "belirsiz", "patent_arge")):
        gorev["gundem_alani"] = e
    y = sy.Yurutucu(cfg, tmp_path)
    assert y.kos() == 0
    gor = sy.csv_oku(tmp_path / "stres" / "reports" / "gorevler.csv")
    assert {r["gundem_alani"] for r in gor} <= set(BEKLENEN) and all(r["gundem_alani"] for r in gor)
    bas = datetime.now(timezone.utc) - timedelta(hours=1)
    sy.saatlik_rapor(y, bas, 1)
    rap = tmp_path / "stres" / "reports"
    md = (rap / "HOURLY_REPORTS" / "saat-01.md").read_text()
    assert "## Gündem alanı dağılımı" in md and "| gorev | belirsiz |" in md
    for i in range(1, 12):
        assert f"{i}. **" in md  # 11 maddelik düzen bozulmadı
    satirlar = sy.csv_oku(rap / "GUNDEM_ALANI.csv")
    assert {r["alan"] for r in satirlar} == set(BEKLENEN)
    assert "Gündem alanı dağılımı" in (rap / "FINAL_REPORT.md").read_text()


def test_gercek_envanterde_belirsiz_yok_ve_patent_alani_gorev_alir(tmp_path):
    from app import knowledge
    db = str(tmp_path / "k.sqlite")
    k.uret(db, k.envanter_gorevleri(knowledge.queue()))
    say = k.durum(db)["gundem_alani"]
    assert say["belirsiz"] == 0, say  # her envanter maddesinin alanı ya bulundu ya 'diger' olarak bildirildi
    assert say["patent_arge"] >= 3 and sum(say.values()) == len(knowledge.queue())
