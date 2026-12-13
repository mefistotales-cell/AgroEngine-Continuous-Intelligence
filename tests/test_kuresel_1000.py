import importlib.util
import json
from collections import Counter
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("kuresel_1000_envanter", KOK / "scripts/kuresel_1000_envanter.py")
k = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(k)


@pytest.fixture(scope="module")
def hedef():
    return json.loads((KOK / "config" / "kuresel_1000.json").read_text(encoding="utf-8"))


def test_hedef_listesi_tutarli(hedef):
    kat = {c["id"] for c in hedef["kategoriler"]}
    assert sum(c["hedef"] for c in hedef["kategoriler"]) == 1000
    adlar = [x["ad"] for x in hedef["kaynaklar"]]
    assert len(adlar) == len(set(adlar)), "aynı ad iki kez"
    turler = {"kurum", "veri_seti", "kanal", "platform", "dergi", "haber", "firma", "savunuculuk"}
    for x in hedef["kaynaklar"]:
        assert x["kategori"] in kat and x["tur"] in turler
        assert x["adres"] is None or ("://" not in x["adres"] and " " not in x["adres"])
    adresler = [x["adres"] for x in hedef["kaynaklar"] if x["adres"]]
    assert len(adresler) == len(set(adresler)), "aynı adres iki kez"


def test_adres_eslesir():
    assert k.adres_eslesir("cornell.edu", "https://cals.cornell.edu/news/rss")
    assert not k.adres_eslesir("cornell.edu", "https://notcornell.edu/")
    assert k.adres_eslesir("gob.mx/inifap", "https://www.gob.mx/inifap/prensa")
    assert not k.adres_eslesir("gob.mx/inifap", "https://www.gob.mx/sader")


def _hedef(*kaynaklar):
    return {"kategoriler": [{"id": "a", "ad": "A", "hedef": 10}], "kaynaklar": list(kaynaklar)}


def test_durumlar_ve_turkiye_disarida():
    h = _hedef({"ad": "X Kurumu", "kategori": "a", "tur": "kurum", "adres": "x.org"},
               {"ad": "Y", "kategori": "a", "tur": "kurum", "adres": "y.org"},
               {"ad": "Z", "kategori": "a", "tur": "kurum", "adres": None},
               {"ad": "W", "kategori": "a", "tur": "kurum", "adres": "w.org"},
               {"ad": "PSD", "kategori": "a", "tur": "veri_seti", "adres": None})
    kayit = [{"name": "X kayıt", "region": "Dünya", "homepage": "https://www.x.org/", "enabled": True},
             {"name": "W kayıt", "region": "Dünya", "homepage": "https://w.org/", "enabled": True},
             {"name": "TR", "region": "Türkiye", "homepage": "https://y.org/", "enabled": True}]
    ogeler = {"global_sources": [], "source_candidates": [{"yol": "c", "ad": None, "urller": ["https://y.org/a"]}]}
    r = k.say(h, kayit, ogeler, {"X kayıt": "ok", "W kayıt": "failed"},
              Counter({"x.org": 3}), Counter({"PSD": 7}), sunucu_bilgisi=True)
    d = {x["ad"]: x for x in r["satirlar"]}
    assert d["X Kurumu"]["durum"] == "okunuyor" and d["X Kurumu"]["besleme"] == {"bilgi_kaydi": 3, "acik_veri": 0}
    assert d["Y"]["durum"] == "yalniz_yapilandirma"  # Türkiye kaydı sayılmaz
    assert d["Z"]["durum"] == "eksik"
    assert d["W"]["durum"] == "kayitli_okunamiyor"
    assert d["PSD"]["durum"] == "okunuyor" and d["PSD"]["besleme"]["acik_veri"] == 7
    assert "TR" not in d and r["toplam"]["listede"] == 5


def test_listede_olmayan_kayit_kaynagi_sayilir():
    kayit = [{"name": "Haber", "region": "Avrupa", "kind": "media", "homepage": "https://h.eu/"},
             {"name": "Dergi", "region": "Dünya", "kind": "research", "api": "openalex_dergi", "issn": "1234-5678",
              "homepage": "https://openalex.org/S1"}]
    h = {"kategoriler": [{"id": "haber_sektorel", "ad": "H", "hedef": 1}, {"id": "dergi", "ad": "D", "hedef": 1}],
         "kaynaklar": []}
    r = k.say(h, kayit, {}, {}, sunucu_bilgisi=False)
    assert r["kategoriler"]["haber_sektorel"]["okunuyor"] == 1
    assert r["kategoriler"]["dergi"]["listede"] == 1


def test_gercek_yapilandirmalarla_calisir(hedef, tmp_path):
    kayit = json.loads((KOK / "config" / "global_sources.json").read_text(encoding="utf-8"))
    ogeler = k.yapilandirma_ogeleri()
    r = k.say(hedef, kayit, ogeler, {}, sunucu_bilgisi=False)
    assert r["toplam"]["hedef"] == 1000
    assert r["toplam"]["listede"] >= len(hedef["kaynaklar"])
    metin = k.md(r, ogeler, k.motorlar(), "test")
    assert "## Toplam" in metin and "## Motorlar" in metin


def test_haftalik_program_kayitla_uyumlu(hedef):
    """Kayda eklenen her küresel hedef kaynak, kategorisinin haftalık gününde okunur (talimat §42)."""
    gunler = hedef["haftalik_program"]["gunler"]
    assert set(gunler) == {c["id"] for c in hedef["kategoriler"]}
    assert set(gunler.values()) <= {"pazartesi", "sali", "carsamba", "persembe", "cuma", "cumartesi", "pazar", "gunluk"}
    kategori = {x["ad"]: x["kategori"] for x in hedef["kaynaklar"]}
    kayit = json.loads((KOK / "config" / "global_sources.json").read_text(encoding="utf-8"))
    for s in kayit:
        if s.get("region") == "Türkiye" or s["name"] not in kategori:
            continue
        assert s.get("okuma_gunu") == gunler[kategori[s["name"]]], s["name"]
    # Editör kararı: Küresel 1000 ile eklenen her kaynak haftada bir gün ya da (haber) günde bir okunur; 4 saatte bir yok.
    for s in kayit:
        if "Küresel 1000" in (s.get("access_note") or ""):
            assert s.get("okuma_gunu"), s["name"]
