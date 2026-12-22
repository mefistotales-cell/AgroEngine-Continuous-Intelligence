import gzip
import json

import pytest

from app import bulgu_kapisi as bk
from app import cozum_kesfi, knowledge, soru_talimati


def test_sinav_alt_sinirin_altina_dusmez():
    r = bk.sinav()
    assert r["gecti"], r
    assert r["hepsi"]["isabet"] - r["hepsi"]["kapisiz_isabet"] > 0.15, "kapı, kapısız seçimden belirgin iyi olmalı"


@pytest.mark.parametrize("cumle, sinif", [
    ("Drip irrigation increased cotton yield by 18% compared with furrow irrigation.", "bulgu"),
    ("Disease severity caused by R. solani was reduced by 45% in treated plots.", "bulgu"),
    ("Grain yield was calculated as 7.2 t ha-1 in the control plots of both years.", "bulgu"),
    ("Farmers should apply 120 kg N ha-1 to increase maize yield in this region.", "öneri"),
    ("The aim of this study was to evaluate the effect of 3 irrigation levels on yield.", None),
    ("Experiments were conducted to determine whether 5 rates of compost increased yield.", None),
    ("Leaf area was measured using a portable meter at 30 days after sowing.", None),
    ("Previous studies suggest that compost increased yield by 20% in dry years.", None),
    ("solani was reduced by 45% in the treated plots of the experiment.", None),
    ("Partial root-zone drying saves 50% of irrigation water in banana cv.", None),
    ("Poultry Science, 99(1), 2-10.", None),
    ("Yields increased by 12% (Smith, 2019) in similar soils of the region.", None),
])
def test_cumle_turu(cumle, sinif):
    assert bk.sinifla(cumle)[0] == sinif
    assert sinif is None or bk.tur(cumle) == ("oneri" if sinif == "öneri" else "nitel_etki")


@pytest.mark.parametrize("metin, adet", [
    ("Damping-off caused by R. solani was reduced by 45% in soil. Yield also increased by 12% in both years.", 2),
    ("Partial drying saves 50% of water in banana cv. Grande Naine under field conditions in the region.", 1),
    ("Mortality was 36.7% vs. 12.1% in the control group of the feeding experiment.", 1),
    ("Compost increased the amount of residual soil N. The effect lasted for three seasons in the field.", 2),
])
def test_bolucu_kisaltmada_kesmez(metin, adet):
    assert len(cozum_kesfi.cumleler(metin)) == adet


def test_sonuc_cumlesi_oneriden_once_secilir():
    c = [{"cumle": "Farmers should apply 120 kg N ha-1 in this region.", "tur": "oneri"},
         {"cumle": "Maize yield increased by 14% with 120 kg N ha-1.", "tur": "olculmus_etki"}]
    assert bk.sec(c)["tur"] == "olculmus_etki" and bk.sec(c[:1])["tur"] == "oneri" and bk.sec([]) is None


def test_hafizaya_yazan_yollar_kapidan_gecer(tmp_path):
    kotu = "The aim of this study was to evaluate 3 irrigation levels."
    iyi = "Drip irrigation increased cotton yield by 18% over furrow irrigation."
    veri = [{"baslik": "a", "bulgu": c, "doi": f"10.1/{i}", "olculmus": 1, "sorular": [1], "ulkeler": ["TR"], "yil": 2020}
            for i, c in enumerate((kotu, iyi))]
    (tmp_path / "bulgular.jsonl.gz").write_bytes(gzip.compress("\n".join(json.dumps(v) for v in veri).encode()))
    k = soru_talimati.kayitlar(tmp_path)
    assert [e["payload"]["finding"] for e in k] == [iyi] and k[0]["payload"]["revision"] >= 1

    g = tmp_path / "kuyruk-kesfi" / "gorev"
    g.mkdir(parents=True)
    (g / "cozum-kesfi.json").write_text(json.dumps({"konu": "sulama", "adaylar": [
        {"baslik": "b", "doi": "10.1/x", "cozumler": [{"cumle": kotu, "tur": "olculmus_etki"}, {"cumle": iyi, "tur": "olculmus_etki"}]},
        {"baslik": "c", "doi": "10.1/y", "cozumler": [{"cumle": kotu, "tur": "olculmus_etki"}]}]}), encoding="utf-8")
    assert [e["payload"]["finding"] for e in knowledge.from_cozum_kesfi(tmp_path)] == [iyi]


def test_yuklu_veri_seti_kapidan_gecer():
    k = soru_talimati.kayitlar()
    veri = gzip.decompress((soru_talimati.VERI / "bulgular.jsonl.gz").read_bytes()).decode("utf-8").splitlines()
    assert len(k) > 0.99 * len(veri), "kapı değiştiyse veri seti yeniden derlenmeli"
