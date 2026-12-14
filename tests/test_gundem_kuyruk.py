"""Araştırma gündemi → kuyruk seçicisi: eşleme, puanın değişmediği regresyon, eşit puanda gündem sırası, geçiş."""
import json
import sqlite3
from datetime import datetime, timezone

from app import arastirma_gundemi as g
from app import arastirma_kuyrugu as aq
from app import knowledge

T0 = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
ESKI_SUTUNLAR = {"envanter_onceligi", "veri_eksikligi", "talep", "ekonomik_onem"}


def tan(gid, konu, eksik="x", oncelik="P2", eksiklik="kismi"):
    return {"gorev_id": gid, "kaynak": "envanter", "kaynak_kimligi": gid, "konu": konu, "urun": None, "kapsam": "Türkiye",
            "eksik": eksik, "gerekce": "g", "oncelik": oncelik, "eksiklik": eksiklik, "onerilen_kaynaklar": [],
            "basari_olcutu": "b", "talep_eden": "envanter"}


def test_konu_eslemesi_ve_agirliklar():
    assert g.siniflandir("teknoloji")["gundem_puani"] == 25
    assert g.siniflandir("hayvancilik")["alan"] == "hayvancilik_yem"
    assert g.siniflandir("thi")["alan"] == "hayvancilik_yem"
    assert g.siniflandir("ekonomi")["alan"] == "uretim_maliyetleri"
    assert g.siniflandir("su") == {"alan": "iklim_su_toprak", "gundem_puani": 10, "program": None, "hasat_sonrasi": False}


def test_eslesmeyen_gorevde_alan_bos_puan_sifir():
    for konu in ("pazar", "politika", "bilim", ""):
        s = g.siniflandir(konu, "genel bilgi eksik")
        assert s["alan"] is None and s["gundem_puani"] == 0


def test_anahtar_kelimeyle_alan_program_ve_hasat_sonrasi():
    s = g.siniflandir("bilim", "patent ailesi ve prototip bilgisi yok")
    assert s["alan"] == "patent_arge" and s["gundem_puani"] == 15
    assert g.siniflandir("pazar", "başarısız ve etkisiz uygulama kaydı")["program"] == "basarisiz_teknoloji_arsivi"
    assert g.siniflandir("pazar", "yatırım için geri ödeme ve NPV")["program"] == "yatirim_fizibilitesi"
    assert g.siniflandir("pazar", "silo ve mikotoksin kaybı")["hasat_sonrasi"] is True
    assert g.siniflandir("pazar", "silo")["gundem_puani"] == 0  # hasat sonrası ayrı ağırlık almaz


def test_puan_ve_bilesenleri_eski_formulle_ayni(tmp_path):
    db = str(tmp_path / "k.sqlite")
    ornek = [tan("a", "ekonomi", oncelik="P0", eksiklik="baslanmadi"), tan("b", "su"), tan("c", "pazar", oncelik="P3"),
             tan("d", "teknoloji", oncelik="P1", eksiklik="devam_ediyor"), tan("e", "hayvancilik", "maliyet")]
    aq.uret(db, ornek, T0)
    with aq.baglan(db) as c:
        for r in c.execute("SELECT * FROM gorevler").fetchall():
            d = next(x for x in ornek if x["gorev_id"] == r["gorev_id"])
            p, b = aq.puanla(d["oncelik"], d["eksiklik"], 1, d["konu"] + " " + d["eksik"])
            assert r["puan"] == p and json.loads(r["puan_bilesenleri"]) == b
            assert set(b) == ESKI_SUTUNLAR


def _siralar(db):
    with aq.baglan(db) as c:
        eski = [r["gorev_id"] for r in c.execute("SELECT gorev_id FROM gorevler ORDER BY puan DESC, olusturma, gorev_id")]
        yeni = [r["gorev_id"] for r in c.execute(
            "SELECT gorev_id FROM gorevler ORDER BY puan DESC, COALESCE(gundem_puani,0) DESC, olusturma, gorev_id")]
        puan = {r["gorev_id"]: r["puan"] for r in c.execute("SELECT gorev_id, puan FROM gorevler")}
    return eski, yeni, puan


def test_yuksek_puan_gundem_agirligina_yenilmez(tmp_path):
    db = str(tmp_path / "k.sqlite")
    # c (pazar, P0): gündem 0 ama puanı yüksek; a (su, P3): gündem 10
    aq.uret(db, [tan("a", "su", oncelik="P3", eksiklik="devam_ediyor"), tan("c", "pazar", oncelik="P0", eksiklik="baslanmadi")], T0)
    assert aq.al(db, "s1", T0)["gorev_id"] == "c"


def test_esit_puanda_gundem_alan_agirligi_siralar(tmp_path):
    db = str(tmp_path / "k.sqlite")
    # üçü de P2+kismi = aynı puan; politika(0), su(10), teknoloji(25)
    aq.uret(db, [tan("a-pazar", "politika"), tan("b-su", "su"), tan("c-tek", "teknoloji")], T0)
    eski, yeni, puan = _siralar(db)
    assert len(set(puan.values())) == 1
    assert eski == ["a-pazar", "b-su", "c-tek"] and yeni == ["c-tek", "b-su", "a-pazar"]
    assert aq.al(db, "s1", T0)["gorev_id"] == "c-tek"


def test_gundem_yoksa_siralama_eskisiyle_ayni(tmp_path):
    db = str(tmp_path / "k.sqlite")
    aq.uret(db, [tan("z", "pazar", oncelik="P1"), tan("y", "pazar", oncelik="P3"), tan("x", "politika", oncelik="P1")], T0)
    eski, yeni, _ = _siralar(db)
    assert eski == yeni


def test_program_filtresi(tmp_path):
    db = str(tmp_path / "k.sqlite")
    aq.uret(db, [tan("a", "pazar", "genel eksik"), tan("b", "pazar", "başarısız teknoloji kaydı yok")], T0)
    assert aq.al(db, "s1", T0, program="basarisiz_teknoloji_arsivi")["gorev_id"] == "b"
    assert aq.al(db, "s2", T0, program="yatirim_fizibilitesi") is None


def test_eski_veritabani_gocu_puanlar_degismez(tmp_path):
    db = str(tmp_path / "eski.sqlite")
    c = sqlite3.connect(db)
    c.executescript(aq.DDL)  # yeni DDL sütunsuz: gundem sütunları _goc ile eklenir
    c.execute("INSERT INTO gorevler(gorev_id,kaynak,kaynak_kimligi,konu,urun,kapsam,eksik,gerekce,oncelik,puan,puan_bilesenleri,"
              "basari_olcutu,olusturma,guncelleme) VALUES('eski','envanter','e','teknoloji',NULL,'TR','x','g','P1',37,'{}','b','t','t')")
    c.commit()
    c.close()
    with aq.baglan(db) as c:
        assert {"gundem_alani", "gundem_puani", "program"} <= {r["name"] for r in c.execute("PRAGMA table_info(gorevler)")}
        assert c.execute("SELECT gundem_alani FROM gorevler").fetchone()[0] is None
        aq.gundem_doldur(c)
        r = c.execute("SELECT puan, gundem_alani, gundem_puani FROM gorevler").fetchone()
        assert (r["puan"], r["gundem_alani"], r["gundem_puani"]) == (37, "tarim_teknolojisi", 25)
    with aq.baglan(db) as c:  # ikinci açılış: sütun yeniden eklenmez, hata yok
        assert c.execute("SELECT count(*) FROM gorevler").fetchone()[0] == 1


def test_gercek_envanter_kuyrugunda_puan_sirasi_korunur(tmp_path):
    """Gerçek bilgi hazinesi eksik envanteri (depodaki config): puan dizisi eski sıralamayla birebir aynı."""
    db = str(tmp_path / "k.sqlite")
    tanimlar = aq.envanter_gorevleri(knowledge.queue())
    assert len(tanimlar) > 10
    aq.uret(db, tanimlar, T0)
    eski, yeni, puan = _siralar(db)
    assert sorted(eski) == sorted(yeni)
    assert [puan[x] for x in eski] == [puan[x] for x in yeni]
    assert all(puan[yeni[i]] >= puan[yeni[i + 1]] for i in range(len(yeni) - 1))
