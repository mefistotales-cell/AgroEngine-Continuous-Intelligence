import json
from pathlib import Path

CFG = json.loads(Path("config/kc_fao56.json").read_text(encoding="utf-8"))


def _sayilar(v):
    return [float(x) for x in v.split("-")]


def test_kaynak_ve_yayin_kapali():
    assert CFG["publish_enabled"] is False
    assert CFG["kaynak"]["adres"].startswith("https://www.fao.org/")
    assert "Tablo 12" in CFG["kaynak"]["tablolar"]


def test_kc_aralik_ve_tekil():
    adlar = [k["ad_tr"] for k in CFG["kc"]]
    assert len(adlar) == len(set(adlar))
    for k in CFG["kc"]:
        for alan in ("kc_mid", "kc_end"):
            for x in _sayilar(k[alan]):
                assert 0.2 <= x <= 1.3, (k["ad_tr"], alan, x)
        if k["kc_ini"] is not None:
            assert 0.3 <= k["kc_ini"] <= 1.1


def test_bilinen_degerler():
    kc = {k["fao_satiri"]: k for k in CFG["kc"]}
    assert kc["Cotton"]["kc_mid"] == "1.15-1.20"
    assert kc["Maize, Field (grain) (field corn)"]["kc_mid"] == "1.20"
    assert kc["Citrus, no ground cover - 70% canopy"]["kc_mid"] == "0.65"


def test_evre_toplami_tutarli():
    for e in CFG["evre_sureleri_gun"]:
        assert e["ini"] + e["dev"] + e["mid"] + e["late"] == e["toplam"], e
