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


def test_ticari_sayfa_kaydi_gelirsiz_celiskiler_korunur():
    b = json.loads((sb.GIRDI / "2026-maralfalfa-misir-silaji.json").read_text(encoding="utf-8"))
    h = sb.hesapla(b)
    assert h["sayfa"] == {"gider": (12000, 12000)}  # gelir beyanı yok: net/başabaş üretilmez
    r = sb.rapor(b)
    assert "**ticari satıcı sayfası**" in r and "500–800 TL" in r and "600–900" in r and "## Gelir" not in r
