"""KRO 1. parça — alan bazlı eksik dedektörü kabul testleri (talimat §13'ün bu parçaya düşen maddeleri)."""
import copy
import json

import pytest

from app import arastirma_kuyrugu as aq
from app import eksik_dedektoru as ed
from app import ortak_sinif as o


@pytest.fixture(scope="module")
def soz():
    return o.Sozluk.yukle()


def _deg(ham, soz):
    k = o.siniflandir(ham, soz)
    kayit = k.pop("_kayit", None) or o.kayit_hazirla(ham)
    return ed.degerlendir(k, kayit, o.payload_coz(ham)[0])


TAM = {"anahtar": "t1", "baslik": "Buğday pası Adana'da yayılıyor, fungisit uygulaması öneriliyor",
       "aciklama": "Sarı pas buğday tarlalarında görüldü; fungisit ve dayanıklı çeşit önerildi.",
       "icerik": "Adana Çukurova'da buğday sarı pası. Dekara 50 ml fungisit. Verim kaybı yüzde 20.",
       "kaynak": "Çukurova Üniversitesi", "url": "https://example.edu.tr/bugday-pasi", "tarih": "2026-12-01",
       "dogrulama": "verified"}


def test_her_alan_tek_durumda_ve_tutar(soz):
    s = _deg(TAM, soz)
    assert set(s["alanlar"]) == {a for a, _ in ed.ALANLAR}
    assert all(v in ed.DURUMLAR for v in s["alanlar"].values())


def test_eksik_ozet_tespit(soz):
    s = _deg({**TAM, "anahtar": "t2", "aciklama": ""}, soz)
    # özet yoksa açıklama da yok: ozet_yok; içerik ayrıca sayılır
    assert s["alanlar"]["ozet"] == "yok" and "ozet_yok" in s["nedenler"] and "ozet" in s["arastirilacak"]
    assert s["alanlar"]["icerik"] == "var"


def test_eksik_kaynak_ve_adres(soz):
    s = _deg({**TAM, "anahtar": "t3", "kaynak": "", "url": ""}, soz)
    assert {"kaynak_yok", "kaynak_adresi_yok"} <= set(s["nedenler"])
    assert {"kaynak_adi", "kaynak_adresi"} <= set(s["arastirilacak"])


def test_eksik_tarih(soz):
    s = _deg({**TAM, "anahtar": "t4", "tarih": ""}, soz)
    assert "tarih_yok" in s["nedenler"] and s["alanlar"]["yayin_tarihi"] == "yok"


def test_bilimsel_kanit_yalniz_ilgili_motorda(soz):
    ar = {"anahtar": "t5", "baslik": "Precision agriculture drone sensor yield mapping study",
          "aciklama": "Drone and sensor based precision farming technology for variable rate application.",
          "kaynak": "Agri News", "url": "https://news.example.com/drone"}
    s = _deg(ar, soz)
    assert s["motor"] == "agtech_arastirma"
    assert s["alanlar"]["bilimsel_dayanak"] == "yok" and "bilimsel_kanit_yok" in s["nedenler"]
    # DOI ile bilimsel dayanak var sayılır
    s2 = _deg({**ar, "anahtar": "t5b", "doi": "10.1000/xyz"}, soz)
    assert s2["alanlar"]["bilimsel_dayanak"] == "var"


def test_ekonomik_veri_arastirma_gorevi(soz):
    eko = {"anahtar": "t6", "baslik": "Gübre fiyatları ve üretici maliyeti artışı",
           "aciklama": "Üre ve DAP gübre fiyatları yükseldi; çiftçi girdi maliyeti ve kredi faizi tartışılıyor.",
           "kaynak": "Haber", "url": "https://news.example.com/gubre", "tarih": "2026-12-01"}
    s = _deg(eko, soz)
    assert "ekonomik_veri" in s["alanlar"]
    if s["motor"] == "ekonomik_veri" or "ekonomik_veri" in s["ikincil_motorlar"]:
        assert s["alanlar"]["ekonomik_veri"] == "yok" and "ekonomik_veri" in s["arastirilacak"]
        g = next(g for g in ed.gorev_tanimlari(s) if json.loads(g["gerekce"].split("; ", 1)[1])["alan"] == "ekonomik_veri")
        assert g["konu"] == "ekonomi" and "tuik" in g["onerilen_kaynaklar"] and g["oncelik"] == "P1"
        assert "ekonomi" in json.loads(g["gerekce"].split("; ", 1)[1])["uzmanlik"]
    else:
        pytest.fail(f"ekonomik kayıt ekonomi motoruna gitmedi: {s['motor']}")
    # sayı + para birimi varsa ekonomik veri var
    s2 = _deg({**eko, "anahtar": "t6b", "icerik": "Üre gübresinin tonu 18.500 TL oldu, geçen yıla göre %35 arttı."}, soz)
    assert s2["alanlar"]["ekonomik_veri"] == "var"


def test_ilgisiz_motorda_ekonomik_teknik_uygulanmaz(soz):
    s = _deg(TAM, soz)
    if s["motor"] not in ("ekonomik_veri",) and "ekonomik_veri" not in s["ikincil_motorlar"]:
        assert s["alanlar"]["ekonomik_veri"] == "uygulanmaz"
        assert "ekonomik_veri_yok" not in s["nedenler"]


def test_kapsam_disi_kayitta_hepsi_uygulanmaz(soz):
    k = {"anahtar": "op", "depo": "server_runs", "baslik": "", "durum": "ok"}
    s = _deg(k, soz)
    assert s["durum"] == "kapsam_disi" and set(s["alanlar"].values()) == {"uygulanmaz"}
    assert not s["nedenler"] and not s["arastirilacak"] and not ed.gorev_tanimlari(s)


def test_siniflandirma_eksigi_arastirma_gorevi_olmaz_ai_kuyruguna_yonlenir(soz):
    s = _deg({"anahtar": "t7", "baslik": "Toplantı notları", "kaynak": "x", "url": "https://x.example"}, soz)
    assert s["alanlar"]["siniflandirma"] == "yok"
    assert "siniflandirma" not in s["arastirilacak"] and "motor_atamasi" not in s["arastirilacak"]
    assert s["yonlendirilen"]["siniflandirma"] == "ortak_sinif_ai_ve_inceleme_kuyrugu"


def test_kaynak_dogrulanamadi_ile_dogrulama_yok_ayrilir(soz):
    assert "kaynak_dogrulanamadi" in _deg({**TAM, "anahtar": "d1", "dogrulama": "conflict"}, soz)["nedenler"]
    assert "kaynak_dogrulama_yok" in _deg({**TAM, "anahtar": "d2", "dogrulama": ""}, soz)["nedenler"]
    assert _deg(TAM, soz)["alanlar"]["kaynak_dogrulama"] == "var"


def test_yonlendirme_uzmanlik_ve_motor(soz):
    s = _deg({**TAM, "anahtar": "y1", "aciklama": ""}, soz)
    g = ed.gorev_tanimlari(s)[0]
    soru = json.loads(g["gerekce"].split("; ", 1)[1])
    assert soru["kayit"] == s["kimlik"] and soru["alan"] in ed.ARASTIRMA and soru["motorlar"] == [s["motor"]]
    assert "bilim" in soru["uzmanlik"] and g["onerilen_kaynaklar"][0] == TAM["url"]
    for alan in ("gorev_id", "kaynak", "kaynak_kimligi", "konu", "kapsam", "eksik", "gerekce", "oncelik", "eksiklik",
                 "onerilen_kaynaklar", "talep_eden", "basari_olcutu"):
        assert alan in g


def test_tekrar_gorev_engellenir_ve_kuyruk_tekil(tmp_path, soz):
    hamlar = [{**TAM, "anahtar": "r1", "aciklama": "", "tarih": ""}]
    son, say = ed.tara(hamlar, soz)
    r, secilen = ed.rapor(son, say, None)
    db = str(tmp_path / "k.sqlite")
    ilk = aq.uret(db, secilen)
    assert ilk["yeni"] == len(secilen) >= 2
    son2, say2 = ed.tara(hamlar, soz)
    _, secilen2 = ed.rapor(son2, say2, None)
    assert aq.uret(db, secilen2)["yeni"] == 0
    with aq.baglan(db) as c:
        assert c.execute("SELECT count(*) FROM gorevler WHERE kaynak='kayit_eksigi'").fetchone()[0] == len(secilen)
        assert c.execute("SELECT count(DISTINCT durum) FROM gorevler").fetchone()[0] == 1


def test_ayni_haberin_surumleri_tek_gorev(soz):
    """Aynı identity'nin üç sürümü: tek kimlik, iki tekrar sürümü, eksik başına tek görev; son sürüm esas alınır."""
    def surum(i, gun):
        return {"anahtar": f"intake_versions|h1:{i}", "depo": "intake_versions", "identity": "h1", "digest": f"d{i}",
                "first_seen": f"2026-12-0{gun}", "title": "Buğday pası Adana'da fungisit", "url": "https://n.example/1"}
    son, say = ed.tara([surum(1, 1), surum(3, 3), surum(2, 2)], soz)
    assert len(son) == 1 and say["tekrar_surumu"] == 2 and say["kayit"] == 3
    assert next(iter(son.values()))["anahtar"] == "intake_versions|h1:3"
    r, secilen = ed.rapor(son, say, None)
    assert len({g["gorev_id"] for g in secilen}) == len(secilen)


def test_girdi_degismez_ve_ai_cagrilmaz(monkeypatch, soz):
    def yasak(*a, **k):
        raise AssertionError("yapay zekâ çağrılmamalı")
    monkeypatch.setattr(o, "varsayilan_cagir", yasak)
    ham = [copy.deepcopy(TAM), {"anahtar": "z", "payload": json.dumps({"title": "Süt fiyatı", "summary": ""})}]
    once = copy.deepcopy(ham)
    son, say = ed.tara(ham, soz)
    assert ham == once and say["kayit"] == 2


def test_teknik_hata_kaydi_kaybetmez(monkeypatch, soz):
    gercek = o.siniflandir

    def bozuk(ham, sozluk=None):
        if ham.get("anahtar") == "bozuk":
            raise RuntimeError("deneme")
        return gercek(ham, sozluk)
    monkeypatch.setattr(o, "siniflandir", bozuk)
    son, say = ed.tara([TAM, {"anahtar": "bozuk"}], soz)
    assert say["kayit"] == 1 and say["teknik_hata"] == 1
    r, _ = ed.rapor(son, say, None)
    assert r["teknik_hata"] == 1


def test_rapor_mutabakat_ve_sinir(soz):
    hamlar = [{**TAM, "anahtar": f"m{i}", "aciklama": "", "tarih": ""} for i in range(5)]
    son, say = ed.tara(hamlar, soz)
    r, secilen = ed.rapor(son, say, 3)
    assert r["tutar"] and r["kayit"] == 5 and r["eksik_bilgili_kayit"] == 5
    assert r["kuyruga_verilecek"] == 3 and r["sonraki_kosuya_kalan"] == r["gorev_adayi"] - 3
    assert sum(r["alan"]["ozet"].values()) == 5


def test_uretim_yoluna_yazmaz(tmp_path):
    with pytest.raises(ValueError):
        ed.main(["tara", "--db", str(tmp_path / "yok.duckdb"), "--cikti", "/var/lib/agroengine/kro"])


def _hv(i, kume="ulusal-resmi-brezilya"):
    return {"anahtar": f"livestock_records|hv-{i}", "depo": "livestock_records", "kayit_id": f"hv-{i}",
            "kaynak_url": "https://www.fao.org/faostat/en/#data/QCL", "yayin_tarihi": "2025-12-31", "ulke": "Brezilya",
            "kalem": "Barley", "gosterge": "fao_uretim", "donem": "2000", "deger": "282826", "birim": "t",
            "koken_id": kume, "sha256": f"s{i}", "_metin_alanlari": ["kalem", "gosterge", "tur"]}


def test_veri_satiri_tablo_alanlarindan_okunur_ve_kumede_toplanir(soz):
    son, say = ed.tara([_hv(i) for i in range(50)] + [_hv(99, "baska-kume")], soz)
    s = next(iter(son.values()))
    assert s["kayit_turu"] == "veri"
    r, secilen = ed.rapor(son, say, None)
    # başlık/özet/içerik/bilimsel veri satırında aranmaz; kaynak adresi ve tarih tablo alanlarından bulunur
    for a in ("baslik", "ozet", "icerik", "bilimsel_dayanak", "teknik_veri"):
        assert r["alan"][a]["uygulanmaz"] == 51
    assert r["alan"]["kaynak_adresi"]["var"] == 51 and r["alan"]["yayin_tarihi"]["var"] == 51
    assert r["alan"]["kaynak_adi"]["var"] == 51
    # 51 satır iki veri kümesine iner; doğrulama satır başına araştırma değil çapraz doğrulamaya gider
    assert r["tekil_kimlik"] == 2 and r["veri_kumesinde_toplanan_satir"] == 49
    assert r["yonlendirilen"].get("cross_verify") == 51
    assert not any(json.loads(g["gerekce"].split("; ", 1)[1])["alan"] == "kaynak_dogrulama" for g in secilen)


def test_islem_kaydi_denetlenmez_ve_url_kaynak_adresidir(soz):
    rel = {"anahtar": "knowledge_entries|source_reliability:x", "depo": "knowledge_entries", "tur": "source_reliability",
           "kind": "source_reliability", "source": "Iowa State Extension", "observed": "2026-12-01", "eski":
           {"sinif": "kaynak_guvenilirligi", "motor": "ortak_muhakeme", "neden": "x"}}
    k = o.siniflandir(rel, soz)
    if k.get("tur") == "source_reliability" and k["durum"] != "kapsam_disi":
        s = ed.degerlendir(k, k.pop("_kayit", None) or o.kayit_hazirla(rel))
        assert set(s["alanlar"].values()) == {"uygulanmaz"} and s["kayit_turu"] == "islem"
    gel = {"anahtar": "knowledge_entries|development:y", "depo": "knowledge_entries", "tur": "development",
           "title": "Buğday pası Adana'da fungisit", "kaynak": "https://www-origin.nass.usda.gov/newsroom/2026/a",
           "publisher": "USDA NASS", "published": "2026-12-01", "status": "unverified"}
    s = _deg(gel, soz)
    assert s["alanlar"]["kaynak_adresi"] == "var" and s["alanlar"]["kaynak_adi"] == "var"
    assert s["alanlar"]["yayin_tarihi"] == "var"
    assert "kaynak_dogrulama_yok" in s["nedenler"] and "kaynak_dogrulanamadi" not in s["nedenler"]
