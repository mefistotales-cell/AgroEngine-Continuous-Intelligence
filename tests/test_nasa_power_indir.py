import csv
import gzip
import json
from pathlib import Path

import yaml

from scripts import nasa_power_indir as n

ORNEK = json.dumps({"geometry": {"coordinates": [36.82, 37.59, 512.3]}, "properties": {"parameter": {
    "T2M_MAX": {"20200701": 33.1, "20200702": -999.0}, "RH2M": {"20200701": 40.2, "20200702": 38.0}}}}).encode()


def test_noktalar_ve_istek():
    ns = n.noktalar()
    turler = [x["nokta_turu"] for x in ns]
    assert turler.count("il_agirlik_merkezi") == 81 and turler.count("saha") == 1
    assert turler.count("noaa_istasyon") >= 50
    url = n.istek_url(ns[-1], 2020, 2021)
    assert url.startswith(n.API) and "start=20200101" in url and "end=20211231" in url and "community=AG" in url


def test_ayristir_eksik_degeri_bos_birakir():
    rakim, g = n.ayristir(ORNEK)
    assert rakim == 512.3
    assert g["2020-07-01"]["T2M_MAX"] == 33.1 and g["2020-07-02"]["T2M_MAX"] is None
    assert g["2020-07-02"]["RH2M"] == 38.0


def test_indir_sahte_yanit(tmp_path):
    m = n.indir(tmp_path, 2020, 2020, bekle=0, getir=lambda url: (200, ORNEK))
    assert m["basarili"] == m["nokta"] and m["publish_enabled"] is False
    with gzip.open(tmp_path / m["dosya"], "rt", encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    assert len(satirlar) == 2 * m["nokta"]
    assert satirlar[1]["T2M_MAX"] == "" and satirlar[0]["power_rakim_m"] == "512.3"


def test_is_akisi():
    yol = Path(".github/workflows/nasa-power-indir.yml")
    wf = yaml.safe_load(yol.read_text(encoding="utf-8"))
    assert list(wf.get("on") or wf.get(True)) == ["workflow_dispatch"]
    assert wf["permissions"] == {"contents": "read"} and wf["jobs"]["indir"]["permissions"] == {"contents": "write"}
    assert all(len(s["uses"].split("@")[1]) == 40 for s in wf["jobs"]["indir"]["steps"] if "uses" in s)
    metin = yol.read_text(encoding="utf-8")
    assert "git push" not in metin and "secrets." not in metin


def test_bitis_gunu_gelecek_tarih_sormaz():
    import datetime as dt
    assert n.bitis_gunu(2025, dt.date(2026, 12, 11)) == "20251231"
    assert n.bitis_gunu(2026, dt.date(2026, 12, 11)) == "20261210"
    assert n.bitis_gunu(2027, dt.date(2027, 1, 1)) == "20261231"


def test_aylik_is_akisi():
    yol = Path(".github/workflows/nasa-power-aylik.yml")
    wf = yaml.safe_load(yol.read_text(encoding="utf-8"))
    tetik = wf.get("on") or wf.get(True)
    assert set(tetik) == {"schedule", "workflow_dispatch"} and tetik["schedule"][0]["cron"] == "41 3 8 * *"
    assert wf["permissions"] == {"contents": "read"} and wf["jobs"]["aylik"]["permissions"] == {"contents": "write"}
    assert all(len(s["uses"].split("@")[1]) == 40 for s in wf["jobs"]["aylik"]["steps"] if "uses" in s)
    metin = yol.read_text(encoding="utf-8")
    assert "git push" not in metin and "secrets." not in metin and "--clobber" in metin


def test_beklenmeyen_bicim_acik_hata_verir():
    import pytest
    for ham in (b"[]", b"null", b'{"properties": null}'):
        with pytest.raises(ValueError):
            n.ayristir(ham)
    assert n.ayristir(json.dumps({"geometry": None, "properties": {"parameter": {}}}).encode()) == (None, {})
