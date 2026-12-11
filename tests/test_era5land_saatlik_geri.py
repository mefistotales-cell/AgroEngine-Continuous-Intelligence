from pathlib import Path

import yaml

from scripts import era5land_saatlik_geri as g


def test_aylar_geri_ve_istek():
    a = g.aylar_geri("2025-02", "2024-11")
    assert a == [(2025, 2), (2025, 1), (2024, 12), (2024, 11)]
    i = g.istek(2024, 2)
    assert len(i["day"]) == 29 and len(i["time"]) == 24 and i["area"] == [42.2, 25.5, 35.8, 44.9]
    assert len(i["variable"]) == 7 and i["data_format"] == "netcdf" and g.ay_adi(2025, 3) == "era5land_tr_2025_03.zip"


def test_karar_bulusma_ve_tampon():
    dal = {"era5land_tr_2022_07.zip", "era5land_tr_2022_08.zip"}
    assert g.karar(2025, 12, set(), dal) == "indir"
    assert g.karar(2022, 11, set(), dal) == "indir"
    assert g.karar(2022, 10, set(), dal) == "dur:tampon"      # 2022-08 + 2 ay
    assert g.karar(2022, 8, set(), dal) == "dur:var"
    assert g.karar(2025, 12, {"era5land_tr_2025_12.zip"}, dal) == "dur:var"
    assert g.karar(2025, 12, set(), set()) == "indir"


def test_is_akisi():
    yol = Path(".github/workflows/era5-land-saatlik-geri.yml")
    wf = yaml.safe_load(yol.read_text(encoding="utf-8"))
    assert list(wf.get("on") or wf.get(True)) == ["workflow_dispatch"]
    assert wf["permissions"] == {"contents": "read"} and wf["jobs"]["geri"]["permissions"] == {"contents": "write"}
    assert all(len(s["uses"].split("@")[1]) == 40 for s in wf["jobs"]["geri"]["steps"] if "uses" in s)
    metin = yol.read_text(encoding="utf-8")
    assert "git push" not in metin and "--clobber" not in metin


def test_anahtar_sonundaki_bosluk_atilir(monkeypatch):
    import sys
    import types
    gelen = {}
    sahte = types.SimpleNamespace(Client=lambda **k: gelen.update(k) or "istemci")
    monkeypatch.setitem(sys.modules, "cdsapi", sahte)
    monkeypatch.setenv("CDSAPI_KEY", "abc-123\n\n")
    monkeypatch.setenv("CDSAPI_URL", "https://cds.climate.copernicus.eu/api\n")
    assert g.istemci() == "istemci" and gelen["key"] == "abc-123" and gelen["url"].endswith("/api")


def test_kalici_hata_yeniden_denenmez(monkeypatch, tmp_path):
    import pytest
    bekleme = []
    monkeypatch.setattr(g.time, "sleep", lambda s: bekleme.append(s))

    class C:
        def retrieve(self, *a):
            raise ValueError("Invalid leading whitespace in header value")

    with pytest.raises(RuntimeError, match="kalıcı"):
        g.indir(C(), 2025, 12, tmp_path / "x.zip")
    assert bekleme == []
