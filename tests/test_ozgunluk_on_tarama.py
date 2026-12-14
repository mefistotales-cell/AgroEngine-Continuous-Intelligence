import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ozgunluk_on_tarama", ROOT / "scripts" / "ozgunluk_on_tarama.py")
oz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oz)


def test_yakin_calisma_her_kavram_grubunu_ister():
    g = [["alternate furrow"], ["nitrogen"], ["wheat"]]
    assert oz.yakin_mi("Alternate furrow irrigation and nitrogen rates in winter wheat", g) == ["alternate furrow", "nitrogen", "wheat"]
    assert oz.yakin_mi("Alternate furrow irrigation in maize", g) is None


def test_karar_ozgunluk_iddia_etmez():
    assert "Türkiye'de yakın" in oz.karar({"dunya": {"durum": "tamam", "yakin": 3}, "turkiye": {"durum": "tamam", "yakin": 1}})
    yok = oz.karar({"dunya": {"durum": "tamam", "yakin": 0}, "turkiye": {"durum": "tamam", "yakin": 0}})
    assert "özgünlük kanıtı değildir" in yok and "özgün" not in yok.replace("özgünlük kanıtı değildir", "")
    assert oz.karar({"dunya": {"durum": "erisilemedi"}, "turkiye": {"durum": "tamam", "yakin": 0}}).startswith("ölçülemedi")


def test_ayar_12_proje_ve_patent_taramasi_olmadigini_soyler():
    import json
    cfg = json.loads(oz.AYAR.read_text(encoding="utf-8"))
    assert [p["no"] for p in cfg["projeler"]] == list(range(1, 13)) and "Patent taraması DEĞİLDİR" in cfg["aciklama"]
    assert all(len(p["gruplar"]) >= 2 for p in cfg["projeler"])
