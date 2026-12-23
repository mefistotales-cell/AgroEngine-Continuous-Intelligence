"""Saha denemesi: kura, plan, form ve sonuç hesabı (ağ ve model yok)."""
from __future__ import annotations

import csv
import json

import pytest

from app import saha_denemesi as sd

PLAN = dict(sorun="domates-verim-acigi", il="Adana", yeni="Basınç ayarlı damla sulama", alisilmis="Bugünkü sulama", olcu="satılabilir verim", birim="kg/da")


def _form(*ikililer, masraf=None):
    return [{"tekrar": i, "uygulama": u, "olcum": v, "masraf_tl_da": m} for i, (y, a) in enumerate(ikililer, 1)
            for u, v, m in ((sd.YENI, y, masraf[0] if masraf else ""), (sd.ALISILMIS, a, masraf[1] if masraf else ""))]


def test_kura_ayni_kimlikte_degismez_her_tekrarda_iki_uygulama_vardir():
    d = sd.dizilis("deneme-1", 6)
    assert d == sd.dizilis("deneme-1", 6) and len(d) == 12
    assert all({x["uygulama"] for x in d if x["tekrar"] == t} == {sd.YENI, sd.ALISILMIS} for t in range(1, 7))
    assert len({tuple(x["uygulama"] for x in sd.dizilis(f"d-{i}", 6)) for i in range(20)}) > 5, "yeni uygulama hep aynı yere düşmez"
    with pytest.raises(ValueError):
        sd.dizilis("deneme-1", 2)


def test_plan_ve_form_dosyasi_ayni_dizilisi_tasir(tmp_path, capsys):
    sd.main(["plan", "--kimlik", "deneme-1", "--cikti", str(tmp_path), *[y for k, v in PLAN.items() for y in (f"--{k}", v)]])
    metin = (tmp_path / "deneme-1-plan.md").read_text(encoding="utf-8")
    with open(tmp_path / "deneme-1-form.csv", encoding="utf-8-sig", newline="") as f:
        satirlar = list(csv.DictReader(f, delimiter=";"))
    assert tuple(satirlar[0]) == sd.SUTUNLAR and len(satirlar) == 8
    assert all(f"| {s['tekrar']} | {s['parsel']} | {s['uygulama']} |" in metin for s in satirlar)
    assert "ruhsatlı" in metin and "yayımlanmaz" in metin
    with pytest.raises(ValueError):
        sd.plan("deneme-1", **{**PLAN, "sorun": "olmayan-sorun"})
    capsys.readouterr()
    assert sd.main(["degerlendir", str(tmp_path / "deneme-1-form.csv")])["sonuc"] == "yetersiz", "boş form sonuç vermez"


def test_sonuc_yalniz_fark_belirsizliginden_buyukse_soylenir():
    r = sd.degerlendir(_form((110, 100), (112, 100), (111, 101), (113, 100)))
    assert r["sonuc"] == "artış" and r["fark"] == 11.25 and r["yuzde"] == 11.2 and 0 < r["alt"] < r["fark"] < r["ust"]
    assert "genellenmez" in r["cumle"]
    # Elle: fark 10, 12, 10, 13; ortalama 11,25; standart sapma 1,5; pay 3,182 * 1,5 / 2 = 2,39
    assert (r["alt"], r["ust"]) == (8.86, 13.64)
    assert sd.degerlendir(_form((130, 100), (90, 100), (115, 100)))["sonuc"] == "kesin değil"
    assert sd.degerlendir(_form((80, 100), (82, 100), (81, 100)))["sonuc"] == "azalış"


def test_eksik_ve_bozuk_olcum():
    r = sd.degerlendir(_form((110, 100), ("", 100), (112, 100)))
    assert r["sonuc"] == "yetersiz" and (r["olculen"], r["eksik"]) == (2, 1), "boş ölçüm tahminle doldurulmaz"
    with pytest.raises(ValueError, match="okunamadı"):
        sd.degerlendir(_form(("çok iyi", 100), (1, 1), (1, 1)))
    with pytest.raises(ValueError, match="bir kez"):
        sd.degerlendir(_form((1, 1)) + [{"tekrar": 1, "uygulama": sd.YENI, "olcum": 5}])
    assert sd._sayi("1.234,5") == 1234.5 and sd._sayi("1234.5") == 1234.5 and sd._sayi(" ") is None


def test_kazanc_yalniz_masraf_ve_fiyat_varsa_hesaplanir():
    f = [(110, 100), (112, 100), (111, 101)]
    assert "net_tl" not in sd.degerlendir(_form(*f), fiyat=10) and "net_tl" not in sd.degerlendir(_form(*f, masraf=(300, 250)))
    r = sd.degerlendir(_form(*f, masraf=(300, 250)), fiyat=10)
    assert r["net_tl"]["ortalama"] == 56.67  # ortalama fark 10,667 kg * 10 TL - 50 TL ek masraf


def test_ozet_yalniz_baslamis_denemenin_ortagini_sayar(tmp_path):
    yol = tmp_path / "d.json"
    yol.write_text(json.dumps({"denemeler": [{"durum": "plan", "ortak": "ortak-1"}, {"durum": "suruyor", "ortak": "ortak-2"},
                                             {"durum": "bitti", "ortak": "ortak-2"}]}), encoding="utf-8")
    assert sd.ozet(yol) == {"planlanan": 1, "suren": 1, "biten": 1, "ortak": 1}
