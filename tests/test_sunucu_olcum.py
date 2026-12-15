"""Kayıtlı ölçüm verilen sayılardır. Bellek tavanı 20G üstüne çıkmaz."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_olcum_verilen_sayilar_ve_tavan_20g():
    veri = json.loads((ROOT / "config" / "sunucu_olcum.json").read_text(encoding="utf-8"))
    assert veri["publish_enabled"] is False
    assert veri["bellek_tavan"] == "20G"
    assert veri["vcpu"] == 12
    assert veri["ram_toplam_mb"] == 24030
    assert veri["ram_kullanilan_mb"] == 932
    assert veri["ram_available_mb"] == 23098
    assert veri["disk_toplam_g"] == 242 and veri["disk_kullanilan_g"] == 20 and veri["disk_yuzde"] == 9
    assert veri["code_version"].startswith("2ec895a")
    assert veri["dongu"] == "activating" and veri["agtech"] == "yok" and veri["stres"] == "inactive"
    assert "hostname" not in veri and "ph95" not in json.dumps(veri)
