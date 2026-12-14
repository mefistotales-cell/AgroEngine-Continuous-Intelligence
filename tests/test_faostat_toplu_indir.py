import csv
import gzip
import io
import json
import zipfile
from pathlib import Path

import pytest
import yaml

from scripts import faostat_toplu_indir as f


def _zip(satirlar):
    b = io.StringIO()
    w = csv.writer(b)
    w.writerow(["Area Code", "Area Code (M49)", "Area", "Item", "Element", "Year", "Unit", "Value", "Flag"])
    w.writerows(satirlar)
    z = io.BytesIO()
    with zipfile.ZipFile(z, "w") as zz:
        zz.writestr("Prices_E_All_Data_(Normalized).csv", b.getvalue().encode("latin-1"))
        zz.writestr("Prices_E_Flags.csv", "Flag,Description\n")
    return z.getvalue()


SATIR = [["223", "'792", "Türkiye", "Wheat", "Price", "2023", "LCU", "7000", "A"],
         ["84", "'300", "Greece", "Wheat", "Price", "2023", "LCU", "250", "A"],
         ["231", "'840", "United States", "Wheat", "Price", "2023", "LCU", "300", "A"]]


def test_ayikla_ulkeler_ve_m49():
    baslik, satirlar, ad = f.ayikla(_zip(SATIR))
    assert ad.endswith("(Normalized).csv") and "Area Code (M49)" in baslik
    assert [r[2] for r in satirlar] == ["Türkiye", "Greece"]
    assert f.m49("'040") == "40" and f.m49("792") == "792"


def test_katalog_yalniz_izinli_adres():
    ham = json.dumps({"Datasets": {"Dataset": [
        {"DatasetCode": "PP", "FileLocation": "https://bulks-faostat.fao.org/production/Prices_E_All_Data_(Normalized).zip"},
        {"DatasetCode": "XX", "FileLocation": "https://baska.ornek/x.zip"}]}}).encode()
    assert list(f.katalog(ham)) == ["PP"]
    with pytest.raises(RuntimeError):
        f._getir("https://baska.ornek/x.zip")


def test_indir_sahte(tmp_path):
    kat = json.dumps({"Datasets": {"Dataset": [
        {"DatasetCode": "PP", "DatasetName": "Prices", "DateUpdate": "2026-10-09",
         "FileLocation": "https://bulks-faostat.fao.org/production/Prices_E_All_Data_(Normalized).zip"}]}}).encode()
    m = f.indir(tmp_path, kodlar=("PP", "RP"), getir=lambda u: kat if u == f.KATALOG else _zip(SATIR))
    durum = {k["kod"]: k["durum"] for k in m["veri_setleri"]}
    assert durum == {"PP": "tamam", "RP": "katalogda_yok"}
    pp = m["veri_setleri"][0]
    assert pp["ayiklanan_satir"] == 2 and pp["ulke_satir"] == {"Türkiye": 1, "Yunanistan": 1}
    with gzip.open(tmp_path / pp["ayiklanan_dosya"], "rt", encoding="utf-8") as g:
        assert len(list(csv.reader(g))) == 3
    assert m["publish_enabled"] is False


def test_is_akisi():
    yol = Path(".github/workflows/faostat-toplu.yml")
    wf = yaml.safe_load(yol.read_text(encoding="utf-8"))
    tetik = wf.get("on") or wf.get(True)
    assert set(tetik) == {"schedule", "workflow_dispatch"}
    assert wf["permissions"] == {"contents": "read"} and wf["jobs"]["faostat"]["permissions"] == {"contents": "write"}
    assert all(len(s["uses"].split("@")[1]) == 40 for s in wf["jobs"]["faostat"]["steps"] if "uses" in s)
    metin = yol.read_text(encoding="utf-8")
    assert "git push" not in metin and "secrets." not in metin


def test_is_akisi_haftalik():
    """Editör kararı (11 Aralık 2026): FAOSTAT toplu dosyaları haftalık yenilenir (pazartesi 04.23 UTC)."""
    wf = yaml.safe_load(Path(".github/workflows/faostat-toplu.yml").read_text(encoding="utf-8"))
    tetik = wf.get("on") or wf.get(True)
    assert [s["cron"] for s in tetik["schedule"]] == ["23 4 * * 1"]
