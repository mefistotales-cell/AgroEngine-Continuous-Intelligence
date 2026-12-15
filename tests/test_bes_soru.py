"""Beş soru kaynak yoksa kanıt gerekli kalır ve tutar hesaplamaz."""
import json

from app.bes_soru import SORULAR, uret


def test_yirmi_teknoloji_bes_soru(tmp_path):
    paket = uret(tmp_path)
    assert paket["publish_enabled"] is False
    assert paket["teknoloji"] == 20
    assert paket["sorular"] == list(SORULAR)
    for k in paket["kayitlar"]:
        assert set(k["sorular"]) == set(SORULAR)
        for ad in SORULAR:
            assert k["sorular"][ad]["durum"] in ("kaynaklı", "kanıt gerekli")
        assert k["sorular"]["turkiye"]["durum"] == "kanıt gerekli"
        assert k["sorular"]["neden"]["durum"] == "kanıt gerekli"
        assert k["sorular"]["maliyet_getiri"]["durum"] == "kanıt gerekli"
        assert "npv" not in k["sorular"]["maliyet_getiri"]
    yazilan = json.loads((tmp_path / "bes-soru.json").read_text(encoding="utf-8"))
    assert yazilan["teknoloji"] == 20
