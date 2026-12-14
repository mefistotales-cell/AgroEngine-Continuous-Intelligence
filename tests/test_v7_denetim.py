"""V7 denetimi: talimat eşlemesi mevcut motorlarla tutarlı, mükerrer kayıt ve çakışan sınıflandırma yok."""
import importlib.util
import json
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("v7_denetim", KOK / "scripts/v7_denetim.py")
v7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v7)


@pytest.fixture(scope="module")
def sonuc():
    return v7.denetle()


@pytest.fixture(scope="module")
def cfg():
    return json.loads((KOK / "config" / "v7_gelistirme.json").read_text(encoding="utf-8"))


def test_kanit_eslemesi_cakismasiz(sonuc, cfg):
    assert sonuc["kanit_sorunlari"] == []
    assert v7.v7_duzeyi(cfg, "B3") == "B3" and v7.v7_duzeyi(cfg, "B1") == "B2" and v7.v7_duzeyi(cfg, "B6") == "B5"
    assert v7.v7_duzeyi(cfg, None) == "B0"


def test_standartlar_motorda_karsilikli(sonuc):
    assert all(x["var"] for x in sonuc["standartlar"]["teknoloji"])
    assert all(x["var"] for x in sonuc["standartlar"]["patent"])
    assert all(sonuc["standartlar"]["patent_siniflari"].values())
    assert all(not k["sorun"] for k in sonuc["standartlar"]["konular"])
    assert all(g["var"] for g in sonuc["hayvancilik"])
    assert sonuc["senaryolar"]["uyumlu"]


def test_talimat_kaynaklari_mukerrersiz_ve_bulunur(sonuc, cfg):
    hedef = json.loads((KOK / "config" / "kuresel_1000.json").read_text(encoding="utf-8"))
    adlar = [k["ad"].casefold() for k in hedef["kaynaklar"]]
    assert len(adlar) == len(set(adlar))
    for alan, v in sonuc["talimat_kaynaklari"].items():
        yok = [r["ad"] for r in v["satirlar"] if r["yer"] == "yok"]
        assert not yok, (alan, yok)
        assert v["talimat"] == len(cfg["talimat_kaynaklari"][alan])


def test_urunler_ve_pilotlar(sonuc):
    u = sonuc["urunler"]
    assert len(u["satirlar"]) == 23 and "Buğday" not in u["eksik"] and "Mercimek" in u["eksik"]
    assert "rice" in u["motorda_talimat_disi"]  # mevcut kayıt silinmez, ayrı raporlanır
    assert not [p for p in sonuc["pilotlar"] if p["durum"] == "soru bulunamadı"]
    assert sum(p["durum"] == "soru tanımlı" for p in sonuc["pilotlar"]) >= 10


def test_rapor_uretilir(sonuc):
    metin = v7.md(sonuc)
    for baslik in ("## 1.", "## 3.", "## 5.", "## 6.", "## 11. Kalan eksikler"):
        assert baslik in metin
    assert set(sonuc["kategoriler"]) == {"tarim_teknolojisi", "hayvancilik_yem", "patent_arge", "ekonomi_piyasa"}
    assert sum(v["v7_hedef"] for v in sonuc["kategoriler"].values()) == 240
    assert sum(v["son_bildirilen"] for v in sonuc["kategoriler"].values()) == 23
