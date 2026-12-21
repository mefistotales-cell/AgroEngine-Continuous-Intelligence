"""Yenilik takibi: özet getirme, kaynak bağlı yapay zekâ çıkarımı, öneri taslağı, kuyruk ve hazine kaydı."""
from __future__ import annotations

import io
import json

import pytest

from app import knowledge, yenilik_takibi as yt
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


def _opener(ozet=OZET):
    def ac(istek, timeout=30):
        assert "api.openalex.org/works/doi:" in istek.full_url
        return _Yanit(json.dumps({"title": "Drip irrigation in cotton", "publication_year": 2026,
                                  "abstract_inverted_index": _ters_dizin(ozet)}).encode())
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
         "olumsuz_sonuclar": "bilinmiyor",
         "sonuclar": [{"iddia": "su kullanımı azaldı", "sayi": "38", "birim": "%"},
                      {"iddia": "kütlü verimi arttı", "sayi": "12", "birim": "%"}]}
ONERI = {"cevaplar": {"why_not": {"cevap": "kanıt gerekli", "gerekli": "kurulum maliyeti ve destek bilgisi"},
                      "farmer_gain": {"cevap": "Su kullanımında yüzde 38 azalma, verimde yüzde 12 artış", "gerekli": ""}},
         "cukurova_pilot_onerisi": "Adana'da karık ile karşılaştırmalı tarla denemesi"}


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


def test_yenilik_hazineye_oneriyle_yazilir_ve_alti_soru_atlanmaz(tmp_path):
    db = _hazine(tmp_path)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_rota(CIKTI, ONERI), opener=_opener(), gun=None)
    assert rapor["yenilik"] == 1 and rapor["oneri"] == 1 and rapor["publish_enabled"] is False
    tek = [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK]
    assert len(tek) == 1
    p = tek[0]["payload"]
    assert p["record"]["area"] == "Akıllı sulama" and p["record"]["claim_class"].startswith("yapay zekâ")
    assert p["cukurova_ilgisi"] is True and p["sonuclar"][0]["sayi"] == "38"
    cevaplar = p["oneri_taslagi"]["cevaplar"]
    assert len(cevaplar) == 6, "altı sorunun hepsi yazılır"
    assert cevaplar["why_not"]["cevap"] == "kanıt gerekli"
    assert cevaplar["investment"]["cevap"] == "kanıt gerekli", "modelin atladığı soru 'kanıt gerekli' olur"
    assert p["oneri_taslagi"]["durum"] == "editör onayı bekliyor"
    assert tek[0]["sources"] == ["https://doi.org/10.1234/drip.0"]


def test_ozette_olmayan_sayi_reddedilir_ve_kuyrukta_bekler(tmp_path):
    db = _hazine(tmp_path)
    uydurma = {**CIKTI, "sonuclar": [{"iddia": "verim", "sayi": "45", "birim": "%"}]}
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_rota(uydurma), opener=_opener())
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
    rota = _kayitci(cikti, ONERI)
    rapor = yt.calistir(tmp_path / "out", db, db, rota=rota, opener=_opener())
    verilen = [k["anahtar"] for k in rota.yukler[0]["onceki_bilgi"]["kayitlar"]]
    assert "agtech-pilot-07" in verilen, "model önce hafızadaki eski kaydı görür"
    p = [e for e in knowledge.latest(db, kinds=["technology"]) if e["origin"] == yt.KAYNAK][0]["payload"]
    assert p["onceki_ile_iliski"]["durum"] == "destekliyor"
    assert p["onceki_ile_iliski"]["ilgili"] == ["agtech-pilot-07"], "hafızada olmayan anahtar yazılmaz"
    assert rapor["iliski"] == {"destekliyor": 1}


def test_ayni_yenilik_tekrarsa_yeni_oneri_uretilmez(tmp_path):
    db = _onceki_hazine(tmp_path)
    cikti = {**CIKTI, "onceki_ile_iliski": {"durum": "tekrar", "ilgili": ["agtech-pilot-07"], "aciklama": "aynı yöntem"}}
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_kayitci(cikti), opener=_opener())
    assert rapor["oneri"] == 0 and rapor["iliski"] == {"tekrar": 1}


def test_hafizadaki_kaynakli_sayi_aktarilabilir(tmp_path):
    db = _hazine(tmp_path)
    eski = knowledge.entry("technology", "agtech-pilot-09",
                           {"name": "Damla sulama pamuk 2024", "description": "verim 4200 kg/da ölçüldü",
                            "countries": ["Türkiye"], "stage": "TRL bilinmiyor"}, ["https://ornek.org/p9"], "agtech")
    knowledge.store(db, [eski], "2026-12-20")
    cikti = {**CIKTI, "onceki_ile_iliski": {"durum": "destekliyor", "ilgili": ["agtech-pilot-09"],
                                            "aciklama": "Önceki pilotta 4200 kg/da ölçülmüştü"}}
    rapor = yt.calistir(tmp_path / "out", db, db, rota=_kayitci(cikti, ONERI), opener=_opener())
    assert rapor["yenilik"] == 1 and rapor["hata"] == 0, "hafızadan gelen kaynaklı sayı uydurma sayılmaz"
