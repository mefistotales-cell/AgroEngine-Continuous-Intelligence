"""İndirilen Meteostat örneği sıcaklık değeri taşımaz; sayılar kilitli."""
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]


def test_kapsam_sayimi_ham_deger_yok():
    data = json.loads((KOK / "datasets/iklim/meteostat_kapsam_ornek.json").read_text(encoding="utf-8"))
    assert "CC BY 4.0" in data["note"]
    by = {(k["istasyon"], k["yil"]): k for k in data["kayitlar"]}
    adana = by[("17352", 2024)]
    assert adana["http"] == 200 and adana["satir"] == 366
    assert adana["sutun"]["prcp"]["yalniz_model"] == 353
    assert adana["sutun"]["prcp"]["gozlem"] == 0
    assert adana["sha256"].startswith("048a81bfedd6")
    mersin = by[("17340", 2024)]
    assert mersin["sutun"]["temp"]["gozlem"] == 303
    assert mersin["sutun"]["rhum"]["yalniz_model"] == 355
    assert by[("17978", 2024)]["http"] == 404
    assert by[("17199", 2024)]["http"] == 404
    ham = json.dumps(data)
    assert "12.6" not in ham
