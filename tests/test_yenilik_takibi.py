"""Yenilik takibi: özet getirme, kaynak bağlı yapay zekâ çıkarımı, kuyruk ve hazine kaydı."""
from __future__ import annotations

import io
import json
import threading

import pytest

from app import knowledge, yenilik_takibi as yt
from app.analysis_queue import Queue
from app.engine_registry import LAYERS

OZET = ("We evaluated subsurface drip irrigation in cotton fields in Adana, Turkey, over two seasons. Compared with "
        "furrow irrigation, drip irrigation reduced water use by 38 percent and increased seed cotton yield by 12 "
        "percent. Results suggest that drip systems can improve water productivity in Mediterranean cotton production.")


def _ters_dizin(metin):
    d = {}
    for i, w in enumerate(metin.split(" ")):
        d.setdefault(w, []).append(i)
    return d


class _Yanit(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _opener(ozet=OZET, **ek):
    def ac(istek, timeout=30):
        assert "api.openalex.org/works/doi:" in istek.full_url and "is_retracted" in istek.full_url
        return _Yanit(json.dumps({"title": "Drip irrigation in cotton", "publication_year": 2026, "is_retracted": False,
                                  "abstract_inverted_index": _ters_dizin(ozet), "primary_location": {"source": {"display_name": "Irrigation Science"}},
                                  "authorships": [{"institutions": [{"display_name": "Çukurova Üniversitesi", "country_code": "TR"}]}], **ek}).encode())
    return ac


def _hazine(tmp_path, n=1):
    db = tmp_path / "research.duckdb"
    kayitlar = [knowledge.entry("research", f"doi:10.1234/drip.{i}",
                                {"title": f"Drip irrigation {i}", "subjects": ["cotton"],
                                 "finding": "künye: bulgu metni okunmadı", "location": "belirtilmedi",
                                 "design": "hakemli makale", "doi": f"10.1234/drip.{i}"},
                                [f"https://doi.org/10.1234/drip.{i}"], "test") for i in range(n)]
    knowledge.store(db, kayitlar, "2026-12-21")
    return db


CIKTI = {"yenilik": True, "neden": "yeni sulama yöntemi", "ad": "Pamukta toprak altı damla sulama", "alan_no": 7,
         "problem": "Karık sulamada su kaybı", "ilke": "Suyu kök bölgesine borularla verir", "ulke": "Türkiye",
         "kullanim_alani": "pamuk tarlası", "tur_urun": "pamuk", "saha_denemesi": "iki sezon tarla denemesi",
         "kanit_duzeyi": "saha denemesi", "turkiye_uygunlugu": "Adana'da denendi", "belirsizlikler": "maliyet yok",
         "olumsuz_sonuclar": "bilinmiyor", "fayda": "Su ve enerji gideri azalır", "cozdugu_sorunlar": ["Sulama suyu yetersizliği"],
         "nasil_uygulanir": "Boru ekimden önce serilir", "arama": "subsurface drip irrigation cotton yield",
         "sonuclar": [{"iddia": "su kullanımı azaldı", "sayi": "38", "birim": "%"},
                      {"iddia": "kütlü verimi arttı", "sayi": "12", "birim": "%"}]}


def _rota(*cevaplar):
    sira = list(cevaplar)

    def rota(yuk, system=None, validate=None):
        metin = json.dumps(sira.pop(0), ensure_ascii=False)
        assert validate(metin)
        return metin
    return rota


def test_katman_kayitli():
    assert yt.V2_KATMAN in LAYERS


def test_ozet_ters_dizinden_kurulur():
    assert yt.ozet_metni(_ters_dizin("a b a c")) == "a b a c"
    assert yt.ozet_metni(None) == ""


def test_yenilik_hazineye_faydasi_ve_uygulanisiyla_yazilir(tmp_path):
    db = _hazine(tmp_path)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_rota(CIKTI), opener=_opener(), gun=None)
    assert rapor["yenilik"] == 1 and rapor["publish_enabled"] is False, "makale başına tek yapay zekâ çağrısı"
    tek = [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK]
    assert len(tek) == 1
    p = tek[0]["payload"]
    assert p["record"]["area"] == "Akıllı sulama" and p["record"]["claim_class"].startswith("yapay zekâ")
    assert p["cukurova_ilgisi"] is True and p["sonuclar"][0]["sayi"] == "38"
    assert (p["fayda"], p["nasil_uygulanir"], p["cozdugu_sorunlar"], p["arama"]) == (
        CIKTI["fayda"], CIKTI["nasil_uygulanir"], CIKTI["cozdugu_sorunlar"], CIKTI["arama"])
    assert "oneri_taslagi" not in p, "soru-cevap taslağı üretilmez; yazıyı yazı masası yazar"
    assert tek[0]["sources"] == ["https://doi.org/10.1234/drip.0"]


def test_ozet_kunyesi_ve_geri_cekilen_yayin(tmp_path):
    o = yt.ozet_getir("10.1234/drip.0", opener=_opener())
    assert (o["dergi"], o["kurumlar"], o["ulkeler"], o["yil"]) == ("Irrigation Science", "Çukurova Üniversitesi", "TR", 2026)
    db = _hazine(tmp_path)

    def patlar(*a, **k):
        raise AssertionError("geri çekilen yayın modele gitmez")
    for _ in range(2):
        r = yt.calistir(None, db, db, rota=patlar, opener=_opener(is_retracted=True))
    assert r["aday"] == 0, "geri çekilen yayın yeniden denenmez"


UYDURMA = {**CIKTI, "sonuclar": [{"iddia": "verim", "sayi": "45", "birim": "%"}]}


def test_geri_cevrilen_cevap_nedeniyle_birlikte_bir_kez_duzelttirilir(tmp_path):
    db, sirali, yukler = _hazine(tmp_path), _rota(UYDURMA, CIKTI), []

    def rota(yuk, **ek):
        yukler.append(json.loads(yuk))
        return sirali(yuk, **ek)
    assert yt.calistir(tmp_path / "out", db, db, rota=rota, opener=_opener())["yenilik"] == 1
    assert "duzeltmeler" not in yukler[0] and "45" in yukler[1]["duzeltmeler"][0] and yukler[1]["onceki_cevap"]["ad"] == CIKTI["ad"]


def test_ozette_olmayan_sayi_reddedilir_ve_kuyrukta_bekler(tmp_path):
    db = _hazine(tmp_path)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_rota(UYDURMA, UYDURMA), opener=_opener())
    assert rapor["yenilik"] == 0 and rapor["hata"] == 1
    assert not [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK]
    from app.analysis_queue import Queue
    t = Queue.load(db).get("yenilik", "doi:10.1234/drip.0")
    assert t["status"] == "pending" and "45" in t["last_error"]


def test_islenen_makale_icin_model_ikinci_kez_cagrilmaz(tmp_path):
    db = _hazine(tmp_path)
    yt.calistir(tmp_path / "out", db, db, rota=_rota({"yenilik": False, "neden": "gözlem çalışması"}), opener=_opener())

    def patlar(*a, **k):
        raise AssertionError("model yeniden çağrıldı")
    rapor = yt.calistir(tmp_path / "out", db, db, rota=patlar, opener=_opener())
    assert rapor["aday"] == 0


def test_hazine_kaydi_varken_kuyruk_bos_olsa_da_yeniden_yazilmaz(tmp_path):
    """Kuyruk unutulunca aynı 9 yenilik kaydı model yeniden yazdığı için çoğalıyordu."""
    db = _hazine(tmp_path)
    yt.calistir(tmp_path / "out", db, db, rota=_rota(CIKTI), opener=_opener())
    from app.consistency import open_archive_db
    with open_archive_db(str(db)) as con:
        con.execute("DELETE FROM analysis_queue")
        n1 = con.execute("SELECT count(*) FROM knowledge_entries WHERE kind = 'technology'").fetchone()[0]

    def patlar(*a, **k):
        raise AssertionError("hazine kaydı varken model çağrıldı")
    rapor = yt.calistir(tmp_path / "out", db, db, rota=patlar, opener=_opener())
    with open_archive_db(str(db)) as con:
        n2 = con.execute("SELECT count(*) FROM knowledge_entries WHERE kind = 'technology'").fetchone()[0]
    assert rapor["aday"] == 0 and n1 == n2 == 1


def test_bos_sorun_alani_yeni_surum_yazmaz(tmp_path):
    db = _hazine(tmp_path)
    yt.calistir(tmp_path / "out", db, db, rota=_rota(CIKTI), opener=_opener())
    mevcut = [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK][0]
    ayni = knowledge.entry("technology", mevcut["key"], {**mevcut["payload"], "sorun": None}, mevcut["sources"], yt.KAYNAK)
    assert yt.degismeyenleri_ayikla(db, [ayni]) == []
    knowledge.store(db, yt.degismeyenleri_ayikla(db, [ayni]), "2026-12-23")
    from app.consistency import open_archive_db
    with open_archive_db(str(db), read_only=True) as con:
        assert con.execute("SELECT count(*) FROM knowledge_entries WHERE kind = 'technology'").fetchone()[0] == 1


def test_kisa_ozetten_cikarim_yapilmaz(tmp_path):
    db = _hazine(tmp_path)

    def patlar(*a, **k):
        raise AssertionError("kısa özette model çağrılmamalı")
    rapor = yt.calistir(tmp_path / "out", db, db, rota=patlar, opener=_opener("Too short."))
    assert rapor["ozet_yok"] == 1


def test_saglayici_yoksa_kesinti_sayilmaz(tmp_path):
    db = _hazine(tmp_path, n=3)

    def yok(*a, **k):
        raise RuntimeError("Model credentials or model ID not configured")
    rapor = yt.calistir(tmp_path / "out", db, db, rota=yok, opener=_opener())
    assert rapor["bekleyen"] == 1 and rapor["yenilik"] == 0, "ilk denemede durur, kalanları harcamaz"


def test_kaynaksiz_sayi_denetimi_turkce_ve_ingilizce_bicimleri_tanir():
    assert yt.kaynaksiz_sayilar({"a": "yüzde 38", "alan_no": 7}, "reduced by 38 percent") == []
    assert yt.kaynaksiz_sayilar({"a": "3.482 ton"}, "3,482 tonnes") == []
    assert yt.kaynaksiz_sayilar({"a": "45"}, "38") == ["45"]


def _onceki_hazine(tmp_path):
    """Hazinede bir araştırma + aynı konuda önceden kayıtlı bir teknoloji."""
    db = _hazine(tmp_path)
    eski = knowledge.entry("technology", "agtech-pilot-07",
                           {"name": "Pamukta damla sulama pilotu", "description": "Karık sulamada su kaybı",
                            "countries": ["Türkiye"], "stage": "TRL bilinmiyor"}, ["https://ornek.org/pilot"], "agtech")
    knowledge.store(db, [eski], "2026-12-20")
    return db


def _kayitci(*cevaplar):
    """Modele giden yükleri saklayan sahte rota."""
    sira, yukler = list(cevaplar), []

    def rota(yuk, system=None, validate=None):
        yukler.append(json.loads(yuk))
        metin = json.dumps(sira.pop(0), ensure_ascii=False)
        assert validate(metin)
        return metin
    rota.yukler = yukler
    return rota


def test_once_hafizaya_bakar_iliski_yazar_uydurma_anahtari_atar(tmp_path):
    db = _onceki_hazine(tmp_path)
    cikti = {**CIKTI, "onceki_ile_iliski": {"durum": "destekliyor", "ilgili": ["agtech-pilot-07", "uydurma-anahtar"],
                                            "aciklama": "Pilotun sonucunu saha verisiyle destekliyor"}}
    rota = _kayitci(cikti)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=rota, opener=_opener())
    verilen = [k["anahtar"] for k in rota.yukler[0]["onceki_bilgi"]["kayitlar"]]
    assert "agtech-pilot-07" in verilen, "model önce hafızadaki eski kaydı görür"
    p = [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK][0]["payload"]
    assert p["onceki_ile_iliski"]["durum"] == "destekliyor"
    assert p["onceki_ile_iliski"]["ilgili"] == ["agtech-pilot-07"], "hafızada olmayan anahtar yazılmaz"
    assert rapor["iliski"] == {"destekliyor": 1}


def test_ayni_yenilik_tekrarsa_iliski_yazilir(tmp_path):
    db = _onceki_hazine(tmp_path)
    cikti = {**CIKTI, "onceki_ile_iliski": {"durum": "tekrar", "ilgili": ["agtech-pilot-07"], "aciklama": "aynı yöntem"}}
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_kayitci(cikti), opener=_opener())
    p = [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK][0]["payload"]
    assert rapor["iliski"] == {"tekrar": 1} and p["cukurova_ilgisi"] is False


def test_hafizadaki_kaynakli_sayi_aktarilabilir(tmp_path):
    db = _hazine(tmp_path)
    eski = knowledge.entry("technology", "agtech-pilot-09",
                           {"name": "Damla sulama pamuk 2024", "description": "verim 4200 kg/da ölçüldü",
                            "countries": ["Türkiye"], "stage": "TRL bilinmiyor"}, ["https://ornek.org/p9"], "agtech")
    knowledge.store(db, [eski], "2026-12-20")
    cikti = {**CIKTI, "onceki_ile_iliski": {"durum": "destekliyor", "ilgili": ["agtech-pilot-09"],
                                            "aciklama": "Önceki pilotta 4200 kg/da ölçülmüştü"}}
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_kayitci(cikti), opener=_opener())
    assert rapor["yenilik"] == 1 and rapor["hata"] == 0, "hafızadan gelen kaynaklı sayı uydurma sayılmaz"


def test_adaylar_ayni_anda_degerlendirilir_ve_sonuclar_karismaz(tmp_path):
    """23 Aralık 2026: tek tek işlenince her döngüde 100 adayın 46'sı süreye yetişmiyordu."""
    db, bulusma, kilit, sira = _hazine(tmp_path, n=6), threading.Barrier(3, timeout=20), threading.Lock(), []

    def rota(yuk, system=None, validate=None):
        bulusma.wait()  # üç çağrı aynı anda sürmüyorsa sınama hata verir
        with kilit:
            sira.append(yuk)
            n = len(sira)
        return json.dumps(CIKTI if n % 2 else {"yenilik": False, "neden": "gözlem"}, ensure_ascii=False)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=rota, opener=_opener(), isci=3)
    assert (rapor["yenilik"], rapor["yenilik_degil"], rapor["hata"], rapor["sure_doldu"]) == (3, 3, 0, 0)
    gorevler = [t for t in Queue.load(db).tasks.values() if t["kind"] == "yenilik"]
    assert len(gorevler) == 6 and all(t["status"] == "done" for t in gorevler)
    kayitli = {e["payload"]["kaynak_arastirma"] for e in knowledge.latest(db, kinds=["technology"])}
    assert kayitli == {t["subject"] for t in gorevler if t["result"]["yenilik"]} and len(kayitli) == 3


def test_beklenmedik_hata_oteki_adaylari_durdurmaz(tmp_path):
    db, kilit, sayac = _hazine(tmp_path, n=4), threading.Lock(), []

    def rota(yuk, system=None, validate=None):
        with kilit:
            sayac.append(1)
            n = len(sayac)
        if n == 1:
            raise KeyError("beklenmedik")
        return json.dumps(CIKTI, ensure_ascii=False)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=rota, opener=_opener(), isci=2)
    assert (rapor["yenilik"], rapor["hata"]) == (3, 1)
    durum = sorted(t["status"] for t in Queue.load(db).tasks.values())
    assert durum == ["done", "done", "done", "pending"]


def test_hepsi_beklenmedik_hatayla_biterse_adim_basarisiz_gorunur(tmp_path):
    db = _hazine(tmp_path, n=2)

    def rota(*a, **k):
        raise KeyError("genel arıza")
    with pytest.raises(KeyError):
        yt.calistir(tmp_path / "out", db, db, rota=rota, opener=_opener(), isci=2)
    assert {t["status"] for t in Queue.load(db).tasks.values()} == {"pending"}  # görev kaybolmaz


def test_kesintide_kalan_adaylara_dokunulmaz(tmp_path):
    """24 Aralık 2026: iki sağlayıcı da kapalıyken bir döngüde 72 aday boşuna denenip bekletme cezası aldı."""
    from app.ai_kopru import KESINTI
    db = _hazine(tmp_path, n=KESINTI + 4)

    def kapali(*a, **k):
        raise RuntimeError("Tüm sağlayıcılar başarısız")
    rapor = yt.calistir(tmp_path / "out", db, db, rota=kapali, opener=_opener())
    assert rapor["hata"] == KESINTI
    assert sum(t["kind"] == "yenilik" for t in Queue.load(db).tasks.values()) == KESINTI
