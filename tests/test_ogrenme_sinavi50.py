"""Öğrenme sınavı 50: görev ayarı ve sarmalayıcı (ağ isteği yok)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DILLER = {"tr", "en", "es", "pt", "fr", "de", "ja", "zh"}


def test_sinav_gorevleri_yeni_konular_ve_sekiz_dil():
    cfg = json.loads((ROOT / "config" / "ogrenme_sinavi50.json").read_text(encoding="utf-8"))
    nolar = [g["no"] for g in cfg["gorevler"]]
    assert nolar == list(range(21, 31))
    for g in cfg["gorevler"]:
        assert set(g["terim"]) == DILLER
        assert g["konu"] and g["cozum"]


def test_sarmalayici_ders_kaydini_degistirmeden_sinav_ayarini_baglar():
    ders_once = (ROOT / "config" / "arastirma_dersleri.json").read_bytes()
    spec = importlib.util.spec_from_file_location("ogrenme_sinavi50", ROOT / "scripts" / "ogrenme_sinavi50.py")
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    m = s.olcum_modulu()
    assert m.gc.GOREV == s.SINAV
    assert m.CIKTI == ROOT / "reports" / "learning-benchmark-50"
    assert len(m.HAM_CFG["gorevler"]) == 10
    assert (ROOT / "config" / "arastirma_dersleri.json").read_bytes() == ders_once
