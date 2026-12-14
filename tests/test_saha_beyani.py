import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("saha_beyani", ROOT / "scripts" / "saha_beyani.py")
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)


def test_tarsus_misir_beyani_toplam_net_ve_basabas():
    b = json.loads((sb.GIRDI / "2025-mersin-tarsus-misir.json").read_text(encoding="utf-8"))
    assert b["kanit_sinifi"] == "uretici_beyani" and "@" not in json.dumps(b)  # kişisel bilgi yok
    h = sb.hesapla(b)
    assert h["damla"]["gider"] == (12791.5, 12891.5) and h["salma"]["gider"] == (13041.5, 13141.5)
    assert h["damla"]["gelir"] == (17500, 29000.0)
    assert h["damla"]["net"] == (4608.5, 16208.5) and h["salma"]["net"] == (4358.5, 15958.5)
    assert h["damla"]["basabas_kg"] == (882, 921)


def test_rapor_beyan_etiketi_varsayim_ve_eksik_kalemler():
    b = json.loads((sb.GIRDI / "2025-mersin-tarsus-misir.json").read_text(encoding="utf-8"))
    r = sb.rapor(b)
    assert "**üretici beyanı**" in r and "Varsayım:" in r and "- nakliye" in r
    assert "| **Toplam** | **12.791,50–12.891,50** | **13.041,50–13.141,50** |" in r



def test_adana_ciftciler_birligi_bugday_tablosu_kendi_degerleriyle_tutarli():
    b = json.loads((sb.GIRDI / "2026-adana-ciftciler-birligi-bugday.json").read_text(encoding="utf-8"))
    ara = sum(k["tablo"][0] for k in b["giderler"][:10])
    assert ara == 6222 and round(ara * 0.05, 2) == 311.1 and round(ara * 0.09, 2) == 559.98
    h = sb.hesapla(b)["tablo"]
    assert h["gider"] == (7093.08, 7093.08)  # tablodaki brüt maliyet
    net_maliyet = h["gider"][0] - sum(x["tutar"] for x in b["diger_gelir"])
    assert round(net_maliyet, 2) == 5867.08 and round(net_maliyet / 480, 2) == 12.22
    assert h["net"] == (2052.92, 2052.92) and h["basabas_kg"] == (356, 356)
    r = sb.rapor(b)
    assert "**üretici örgütü hesabı**" in r and "piyasa fiyatı değildir" in r


def test_tarsus_karpuz_beyani_toplam_net_ve_basabas():
    b = json.loads((sb.GIRDI / "2026-mersin-tarsus-karpuz.json").read_text(encoding="utf-8"))
    assert b["kanit_sinifi"] == "uretici_beyani" and "@" not in json.dumps(b)
    h = sb.hesapla(b)["damla"]
    assert h["gider"] == (35925, 37010) and h["gelir"] == (40000, 100000)
    assert h["net"] == (2990, 64075) and h["basabas_kg"] == (3592, 7402)
    r = sb.rapor(b)
    assert r.count("Varsayım:") == 2 and "tüccar" in r and "- TARSİM primi" in r
