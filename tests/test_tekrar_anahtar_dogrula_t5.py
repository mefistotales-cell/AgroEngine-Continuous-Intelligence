"""T5 ikinci koşu denetiminin negatif/pozitif senaryoları (issue #511).

t5_ikinci_kosu gerçek kod olarak çağrılır; ortak_sinif.calistir yerine sentetik SQLite yazan sahte kullanılır.
Önceki bağımsız harness'teki senaryolar ve ek senaryolar (DROP, UPDATE, kosu +0/+2/+5, benzer adlı tablo,
+1 ile birlikte içerik değişimi) burada pytest olarak yer alır."""
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tekrar_anahtar_dogrula as t  # noqa: E402

from app import ortak_sinif as o  # noqa: E402

TABAN = {
    "sinif_gecmisi": "CREATE TABLE sinif_gecmisi (anahtar TEXT, surum INTEGER, kosu TEXT, durum TEXT, depo TEXT)",
    "inceleme_kuyrugu": "CREATE TABLE inceleme_kuyrugu (anahtar TEXT PRIMARY KEY, durum TEXT)",
    "anahtar_eslesme": "CREATE TABLE anahtar_eslesme (eski_anahtar TEXT, yeni_anahtar TEXT)",
    "gorulme_gecmisi": "CREATE TABLE gorulme_gecmisi (anahtar TEXT, gorulme TEXT)",
    "gelis_gecmisi": "CREATE TABLE gelis_gecmisi (anahtar TEXT, kayit_ozeti TEXT, kosu TEXT, adet INTEGER)",
    "gelis_ozeti": "CREATE TABLE gelis_ozeti (anahtar TEXT, kayit_ozeti TEXT, gelis INTEGER, kosu_sayisi INTEGER, "
                   "ilk_kosu TEXT, son_kosu TEXT)",
    "gelis_kosulari": "CREATE TABLE gelis_kosulari (sira INTEGER PRIMARY KEY AUTOINCREMENT, kosu TEXT UNIQUE)",
    "kosu": "CREATE TABLE kosu (kosu TEXT PRIMARY KEY, baslangic TEXT)",
    "ai_is": "CREATE TABLE ai_is (icerik_ozeti TEXT PRIMARY KEY, anahtarlar TEXT, durum TEXT, guncelleme TEXT)",
}
GK1 = "INSERT INTO gelis_kosulari (kosu) VALUES ('t5_2')"


def _kos(tmp_path, ikinci_sql, gelis_cifti=2, katman=True):
    calisma = tmp_path / "c"
    calisma.mkdir()
    rapor = tmp_path / "r"
    rapor.mkdir()
    cagri = {"n": 0}

    def sahte(kayitlar, cikti, sozluk=None, kosu="", kimlik=None):
        cagri["n"] += 1
        con = sqlite3.connect(cikti)
        if cagri["n"] == 1:
            for ddl in TABAN.values():
                con.execute(ddl)
            con.execute("INSERT INTO sinif_gecmisi VALUES ('a',1,'t5_1','atandi','d')")
            con.execute("INSERT INTO anahtar_eslesme VALUES ('e','y')")
            con.execute("INSERT INTO gorulme_gecmisi VALUES ('a','g1')")
            con.executemany("INSERT INTO gelis_gecmisi VALUES (?,?,?,1)", [("a", "o1", "t5_1"), ("b", "o2", "t5_1")])
            con.executemany("INSERT INTO gelis_ozeti VALUES (?,?,1,1,'t5_1','t5_1')", [("a", "o1"), ("b", "o2")])
            con.execute("INSERT INTO gelis_kosulari (kosu) VALUES ('t5_1')")
            con.execute("INSERT INTO ai_is VALUES ('h1','[\"a\"]','bekliyor','2026-01-01')")
            con.execute("INSERT INTO kosu VALUES ('onceki','2026-01-01')")  # mevcut satır: silme/UPDATE sınanır
        else:
            con.executemany("INSERT INTO gelis_gecmisi VALUES (?,?,?,1)", [("a", "o1", "t5_2"), ("b", "o2", "t5_2")])
            con.execute("UPDATE gelis_ozeti SET gelis=gelis+1, kosu_sayisi=kosu_sayisi+1, son_kosu='t5_2'")
            con.execute("UPDATE ai_is SET guncelleme='2026-01-02'")
            for sql in ikinci_sql:
                con.execute(sql)
        con.commit()
        con.close()
        sonuc = {"kosu": kosu, "kararlar": [{"anahtar": "a", "durum": "atandi"}], "atlanan": [],
                 "yazim": {"kural": {"yeni_surum": 1 if cagri["n"] == 1 else 0, "ayni": 0},
                           "son": {"yeni_surum": 0, "ayni": 1}}}
        if katman:
            sonuc["kimlik"] = {"gelis_cifti": gelis_cifti}
        return sonuc

    mp = pytest.MonkeyPatch()
    mp.setattr(o, "calistir", sahte)
    mp.setattr(t, "kayitlar", lambda db, kok, yeni: iter([]))
    try:
        ek = t.t5_ikinci_kosu(None, calisma, None, None, rapor)
        return "gecti", ek
    except t.Tutarsizlik as e:
        return "basarisiz", e
    finally:
        mp.undo()
        shutil.rmtree(calisma, ignore_errors=True)


# (ad, ikinci koşu SQL, beklenen sonuç)
SENARYOLAR = [
    # pozitif
    ("pozitif: gelis_kosulari +1, icerik ayni", [GK1], "gecti"),
    ("pozitif: kosu +0", [GK1], "gecti"),
    # önceki harness senaryoları
    ("gelis_kosulari +0", [], "basarisiz"),
    ("gelis_kosulari +2", [GK1, "INSERT INTO gelis_kosulari (kosu) VALUES ('t5_2b')"], "basarisiz"),
    ("gelis_kosulari -1", ["DELETE FROM gelis_kosulari WHERE kosu='t5_1'"], "basarisiz"),
    ("gelis_kosulari +1 ve mevcut satir icerigi degismis",
     ["UPDATE gelis_kosulari SET kosu='degisti' WHERE kosu='t5_1'", GK1], "basarisiz"),
    ("anahtar_eslesme +1", [GK1, "INSERT INTO anahtar_eslesme VALUES ('e2','y2')"], "basarisiz"),
    ("gorulme_gecmisi +1", [GK1, "INSERT INTO gorulme_gecmisi VALUES ('a','g2')"], "basarisiz"),
    ("gelis_ozeti +1", [GK1, "INSERT INTO gelis_ozeti VALUES ('c','o3',1,1,'t5_2','t5_2')"], "basarisiz"),
    ("inceleme_kuyrugu +1", [GK1, "INSERT INTO inceleme_kuyrugu VALUES ('z','bekliyor')"], "basarisiz"),
    ("gelis_kosulari +2 ve gizli baska artis",
     [GK1, "INSERT INTO gelis_kosulari (kosu) VALUES ('x')", "INSERT INTO anahtar_eslesme VALUES ('e3','y3')"],
     "basarisiz"),
    ("gelis_kosulari +1 ve gizli anahtar_eslesme +1", [GK1, "INSERT INTO anahtar_eslesme VALUES ('e3','y3')"],
     "basarisiz"),
    ("kosu +5", [GK1] + [f"INSERT INTO kosu VALUES ('k{i}','z')" for i in range(5)], "basarisiz"),
    ("yeni tablo +1", [GK1, "CREATE TABLE yeni_tablo (a)", "INSERT INTO yeni_tablo VALUES (1)"], "basarisiz"),
    ("anahtar_eslesme satiri silindi", [GK1, "DELETE FROM anahtar_eslesme"], "basarisiz"),
    ("gelis_gecmisi beklenenden farkli artis", [GK1, "DELETE FROM gelis_gecmisi WHERE kosu='t5_2' AND anahtar='b'"],
     "basarisiz"),
    ("benzer adli tablo gelis_kosulari_yedek +1",
     [GK1, "CREATE TABLE gelis_kosulari_yedek (a)", "INSERT INTO gelis_kosulari_yedek VALUES (1)"], "basarisiz"),
    ("DROP inceleme_kuyrugu", [GK1, "DROP TABLE inceleme_kuyrugu"], "basarisiz"),
    ("UPDATE anahtar_eslesme ayni satir sayisi", [GK1, "UPDATE anahtar_eslesme SET yeni_anahtar='degisti'"],
     "basarisiz"),
    # ek senaryolar
    ("kosu +2", [GK1, "INSERT INTO kosu VALUES ('k1','z')", "INSERT INTO kosu VALUES ('k2','z')"], "basarisiz"),
    ("kosu satiri silindi (-1)", [GK1, "DELETE FROM kosu WHERE kosu='onceki'"], "basarisiz"),
    ("UPDATE kosu", [GK1, "UPDATE kosu SET baslangic='x'"], "basarisiz"),
    ("UPDATE gelis_ozeti beklenmeyen", [GK1, "UPDATE gelis_ozeti SET ilk_kosu='baska'"], "basarisiz"),
    ("UPDATE gelis_ozeti sayac fazla", [GK1, "UPDATE gelis_ozeti SET gelis=gelis+5"], "basarisiz"),
    ("UPDATE ai_is guncelleme disi", [GK1, "UPDATE ai_is SET durum='bitti'"], "basarisiz"),
    ("UPDATE sinif_gecmisi", [GK1, "UPDATE sinif_gecmisi SET durum='bekliyor'"], "basarisiz"),
    ("DROP kosu", [GK1, "DROP TABLE kosu"], "basarisiz"),
    ("benzer adli tablo kosu_yedek", [GK1, "CREATE TABLE kosu_yedek (a)"], "basarisiz"),
    ("bos yeni tablo", [GK1, "CREATE TABLE bos_tablo (a)"], "basarisiz"),
    ("gelis_gecmisi mevcut satir UPDATE", [GK1, "UPDATE gelis_gecmisi SET adet=9 WHERE kosu='t5_1'"], "basarisiz"),
]


@pytest.mark.parametrize("ad,sql,beklenen", SENARYOLAR, ids=[s[0] for s in SENARYOLAR])
def test_t5_senaryolari(tmp_path, ad, sql, beklenen):
    sonuc, _ = _kos(tmp_path, sql)
    assert sonuc == beklenen, ad


def test_t5_kosu_beklenen_artis_sifir():
    assert t.T5_KOSU_BEKLENEN_ARTIS == 0
    assert "kosu" not in t.T5_ARTISI_BEKLENEN


def test_t5_gelis_kosulari_artisi_negatif_yakalanir(tmp_path):
    sonuc, e = _kos(tmp_path, ["DELETE FROM gelis_kosulari WHERE kosu='t5_1'", GK1,
                               "INSERT INTO gelis_kosulari (kosu) VALUES ('x')"])
    assert sonuc == "basarisiz"


def test_t5_icerik_butunlugu_raporlanir(tmp_path):
    sonuc, ek = _kos(tmp_path, [GK1])
    assert sonuc == "gecti"
    assert ek["icerik_butunlugu"]["sorunlar"] == []
    assert ek["zorunlu_artis_olculen"] == {"gelis_gecmisi": 2, "kosu": 0, "gelis_kosulari": 1}


# ------------------------------------------------ istisna sınırları: istisna tablo genelinde kontrolü kapatmamalı
ISTISNA_SINIRLARI = [
    # ai_is: yalnız guncelleme değişebilir
    ("ai_is guncelleme degisti (izinli)", [GK1], "gecti"),
    ("ai_is anahtarlar degisti", [GK1, "UPDATE ai_is SET anahtarlar='[\"b\"]'"], "basarisiz"),
    ("ai_is icerik_ozeti degisti", [GK1, "UPDATE ai_is SET icerik_ozeti='h2'"], "basarisiz"),
    ("ai_is satir silindi", [GK1, "DELETE FROM ai_is"], "basarisiz"),
    ("ai_is satir eklendi", [GK1, "INSERT INTO ai_is VALUES ('h9','[]','bekliyor','x')"], "basarisiz"),
    # gelis_ozeti: yalnız tanımlı sayaç kuralı
    ("gelis_ozeti kurala uygun sayac (izinli)", [GK1], "gecti"),
    ("gelis_ozeti ilk_kosu degisti", [GK1, "UPDATE gelis_ozeti SET ilk_kosu='baska' WHERE anahtar='a'"], "basarisiz"),
    ("gelis_ozeti anahtar degisti", [GK1, "UPDATE gelis_ozeti SET anahtar='zz' WHERE anahtar='a'"], "basarisiz"),
    ("gelis_ozeti kayit_ozeti degisti", [GK1, "UPDATE gelis_ozeti SET kayit_ozeti='zz' WHERE anahtar='a'"], "basarisiz"),
    ("gelis_ozeti sayac eksik", [GK1, "UPDATE gelis_ozeti SET gelis=gelis-1 WHERE anahtar='a'"], "basarisiz"),
    ("gelis_ozeti sayac hic artmadi", [GK1, "UPDATE gelis_ozeti SET gelis=gelis-1"], "basarisiz"),
    ("gelis_ozeti kosu_sayisi fazla", [GK1, "UPDATE gelis_ozeti SET kosu_sayisi=kosu_sayisi+1 WHERE anahtar='a'"],
     "basarisiz"),
    ("gelis_ozeti kosu_sayisi artmadi", [GK1, "UPDATE gelis_ozeti SET kosu_sayisi=kosu_sayisi-1 WHERE anahtar='a'"],
     "basarisiz"),
    ("gelis_ozeti son_kosu yanlis", [GK1, "UPDATE gelis_ozeti SET son_kosu='t5_1' WHERE anahtar='a'"], "basarisiz"),
    ("gelis_ozeti satir silindi", [GK1, "DELETE FROM gelis_ozeti WHERE anahtar='a'"], "basarisiz"),
    ("gelis_ozeti satir eklendi", [GK1, "INSERT INTO gelis_ozeti VALUES ('c','o3',1,1,'t5_2','t5_2')"], "basarisiz"),
    ("gelis_ozeti satir silindi ve yerine baska cift eklendi",
     [GK1, "DELETE FROM gelis_ozeti WHERE anahtar='a'", "INSERT INTO gelis_ozeti VALUES ('c','o3',2,2,'t5_1','t5_2')"],
     "basarisiz"),
    # sqlite_sequence: istisna başka tabloya sızmamalı
    ("sqlite_sequence ilerledi (izinli)", [GK1], "gecti"),
    ("sqlite_sequence ilerledi ve anahtar_eslesme UPDATE",
     [GK1, "UPDATE sqlite_sequence SET seq=seq+7", "UPDATE anahtar_eslesme SET yeni_anahtar='degisti'"], "basarisiz"),
]


@pytest.mark.parametrize("ad,sql,beklenen", ISTISNA_SINIRLARI, ids=[s[0] for s in ISTISNA_SINIRLARI])
def test_t5_istisna_sinirlari(tmp_path, ad, sql, beklenen):
    sonuc, _ = _kos(tmp_path, sql)
    assert sonuc == beklenen, ad


def test_t5_sqlite_sequence_gercekten_ilerliyor(tmp_path):
    """Pozitif senaryoda sqlite_sequence değişir; istisna yalnız bu tabloya uygulanır."""
    import sqlite3
    sonuc, ek = _kos(tmp_path, [GK1])
    assert sonuc == "gecti"
    assert "sqlite_sequence" in ek["icerik_butunlugu"]["tablo_sonra"]
    assert "sqlite_sequence" not in ek["icerik_butunlugu"]["olcum"]


def _iki_db(tmp_path, once_sql, sonra_sql):
    """sqlite_sequence sınırını doğrudan bütünlük işleviyle sınamak için iki küçük veritabanı."""
    yollar = []
    for ad, sql in (("once.sqlite", once_sql), ("sonra.sqlite", sonra_sql)):
        yol = tmp_path / ad
        con = sqlite3.connect(yol)
        for q in sql:
            con.execute(q)
        con.commit()
        con.close()
        yollar.append(yol)
    return yollar


_SEQ_TABAN = ["CREATE TABLE gelis_kosulari (sira INTEGER PRIMARY KEY AUTOINCREMENT, kosu TEXT)",
              "INSERT INTO gelis_kosulari (kosu) VALUES ('t5_1')",
              "CREATE TABLE sequence_benzeri (name TEXT, seq INTEGER)",
              "INSERT INTO sequence_benzeri VALUES ('gelis_kosulari', 1)",
              "CREATE TABLE anahtar_eslesme (eski_anahtar TEXT, yeni_anahtar TEXT)",
              "INSERT INTO anahtar_eslesme VALUES ('e', 'y')"]


def test_t5_sqlite_sequence_icerigi_denetim_disi(tmp_path):
    once, sonra = _iki_db(tmp_path, _SEQ_TABAN, _SEQ_TABAN + ["UPDATE sqlite_sequence SET seq=99"])
    assert t.t5_icerik_butunlugu(once, sonra)["sorunlar"] == []


def test_t5_sqlite_sequence_istisnasi_benzer_adli_tabloya_sizmaz(tmp_path):
    once, sonra = _iki_db(tmp_path, _SEQ_TABAN,
                          _SEQ_TABAN + ["UPDATE sqlite_sequence SET seq=99",
                                        "UPDATE sequence_benzeri SET seq=99"])
    sorunlar = t.t5_icerik_butunlugu(once, sonra)["sorunlar"]
    assert {x["tablo"] for x in sorunlar} == {"sequence_benzeri"} and sorunlar, sorunlar


def test_t5_sqlite_sequence_istisnasi_baska_tabloya_sizmaz(tmp_path):
    once, sonra = _iki_db(tmp_path, _SEQ_TABAN,
                          _SEQ_TABAN + ["UPDATE sqlite_sequence SET seq=99",
                                        "UPDATE anahtar_eslesme SET yeni_anahtar='degisti'"])
    sorunlar = t.t5_icerik_butunlugu(once, sonra)["sorunlar"]
    assert {x["tablo"] for x in sorunlar} == {"anahtar_eslesme"}, sorunlar


def test_t5_sqlite_sequence_kaybolursa_yakalanir(tmp_path):
    sonra_sql = [q for q in _SEQ_TABAN if "AUTOINCREMENT" not in q and "gelis_kosulari (kosu)" not in q]
    sonra_sql = ["CREATE TABLE gelis_kosulari (sira INTEGER PRIMARY KEY, kosu TEXT)",
                 "INSERT INTO gelis_kosulari (kosu) VALUES ('t5_1')"] + sonra_sql
    once, sonra = _iki_db(tmp_path, _SEQ_TABAN, sonra_sql)
    sorunlar = t.t5_icerik_butunlugu(once, sonra)["sorunlar"]
    assert {"tablo": "sqlite_sequence", "sorun": "tablo_silindi"} in sorunlar, sorunlar
