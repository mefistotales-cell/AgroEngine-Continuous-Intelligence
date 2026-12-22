"""Atıf verilebilir mısır veri seti: tutarlılık, kaynak ve dürüst durum bilgisi (ağ yok)."""
from __future__ import annotations

import csv
import json
import shutil

from scripts import atif_paketi as ap


def _oku(ad):
    with open(ap.PAKET / ad, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_paket_saglam_ve_taslak():
    p = json.loads((ap.PAKET / "datapackage.json").read_text(encoding="utf-8"))
    assert ap.denetle() == []
    assert p["durum"] == "taslak" and p["doi"] is None and p["publish_enabled"] is False and "uzman onayı" in p["eksikler"]
    assert all(k["lisans"] and k["url"].startswith("https://") for k in p["kaynaklar"])
    assert all(t["satir"] == len(_oku(t["dosya"])) for t in p["tablolar"])


def test_uretim_dort_il_yirmi_iki_yil_tekil_ve_tutarli():
    r = _oku("uretim.csv")
    dane = [x for x in r if x["urun"] == "dane"]
    assert len(dane) == 4 * 22 and {x["il"] for x in dane} == set(ap.ILLER.values())
    assert len({(x["il"], x["yil"], x["urun"]) for x in r}) == len(r)
    assert not [x for x in r if x["verim_tutarli"] == "hayır"]


def test_belgedeki_sayilar_tablodan_cikar():
    metin = (ap.PAKET / "README.md").read_text(encoding="utf-8")
    dane = [x for x in _oku("uretim.csv") if x["urun"] == "dane"]

    def verim(yil):
        s = [x for x in dane if x["yil"] == str(yil)]
        return round(sum(float(x["uretim_t"]) for x in s) * 1000 / sum(float(x["hasat_alani_da"]) for x in s))
    bic = lambda n: f"{n:,}".replace(",", ".")
    assert f"2004'te {verim(2004)}, 2013'te {bic(verim(2013))}, 2025'te {bic(verim(2025))} kg/da" in metin
    son = [verim(y) for y in range(2014, 2026)]
    assert f"{bic(min(son))}-{bic(max(son))} kg/da" in metin


def test_degisen_dosya_yakalanir(tmp_path):
    shutil.copytree(ap.PAKET, tmp_path / "p")
    with open(tmp_path / "p" / "uretim.csv", "a", encoding="utf-8") as f:
        f.write("Adana,1,2026,dane,1,1,1,1,1,evet\n")
    assert ap.denetle(tmp_path / "p") == ["SHA-256 tutmuyor: uretim.csv"]
