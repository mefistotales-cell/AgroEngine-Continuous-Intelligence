"""MGM ham dosyası izin bayrağı kapalıyken depoya giremez."""
import json
from pathlib import Path

import pytest

from app.mgm_istasyon import GUNLUK_ALAN, ISTASYON_ALAN, depoda_ham_var, dogrula, ham_izin, sablon, yukle

KOK = Path(__file__).resolve().parents[1]


def test_izin_kapali_ve_depoda_ham_yok():
    assert ham_izin() is False
    assert depoda_ham_var(KOK) == []
    kayit = sablon()
    assert kayit["publish_enabled"] is False
    assert kayit["ham_veri_yok"] is True
    assert kayit["istasyonlar"] == [] and kayit["gunluk"] == []
    dogrula(kayit)


def test_satir_izinsiz_yuklenmez(tmp_path):
    istasyon = {alan: "" for alan in ISTASYON_ALAN}
    istasyon["istasyon_no"] = "17978"
    istasyon["ad"] = "Tarsus"
    gun = {alan: "" for alan in GUNLUK_ALAN}
    gun.update({"istasyon_no": "17978", "tarih": "2025-04-10", "kalite": "kaynakta yok", "eksik_kod": "kaynakta yok"})
    yol = tmp_path / "mgm.json"
    yol.write_text(json.dumps({
        "note": "deneme", "publish_enabled": False, "ham_veri_yok": False,
        "istasyonlar": [istasyon], "gunluk": [gun],
    }), encoding="utf-8")
    with pytest.raises(PermissionError):
        yukle(yol)


def test_kalite_kodu_bos_olamaz():
    gun = {alan: "" for alan in GUNLUK_ALAN}
    gun.update({"istasyon_no": "1", "tarih": "2024-01-01"})
    with pytest.raises(ValueError):
        dogrula({"note": "x", "publish_enabled": False, "ham_veri_yok": False, "istasyonlar": [], "gunluk": [gun]})


def test_sablon_sema():
    jsonschema = pytest.importorskip("jsonschema")  # üretim intake işinde kurulu değil; şema testi PR testlerinde koşar
    sema = json.loads((KOK / "config/schemas/mgm_istasyon.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(sablon(), sema)
