"""Ekim takvimi: tarihi olan satırın kaynağı vardır; boş satır sayı taşımaz."""
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]


def test_tarih_kaynaksiz_degil_ve_cukurova_bos():
    data = json.loads((KOK / "config/ekim_takvimi.json").read_text(encoding="utf-8"))
    assert data["publish_enabled"] is False
    cukurova = [s for s in data["satirlar"] if s["bolge"] == "Çukurova"]
    assert cukurova and all(s["ekim"] is None and s["hasat"] is None for s in cukurova)
    for s in data["satirlar"]:
        if s["ekim"] or s["hasat"]:
            assert s["kaynak_adres"].startswith("https://"), s["urun"]
        else:
            assert "Kanıt gerekli" in s["not"]
