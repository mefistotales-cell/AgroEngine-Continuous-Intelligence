import json

import pytest

from scripts import nasa_power_ek_temizle as t

MAN = {"dosya": "nasa_power_gunluk_1981_2026.csv.gz", "bayt": 100, "nokta": 141, "basarili": 141, "donem": [1981, 2026]}
ASSETS = [{"id": 1, "name": "nasa_power_gunluk_1981_2025.csv.gz", "size": 90, "state": "uploaded"},
          {"id": 2, "name": "nasa_power_gunluk_1981_2026.csv.gz", "size": 100, "state": "uploaded"},
          {"id": 3, "name": "nasa_power_manifest.json", "size": 5, "state": "uploaded"},
          {"id": 4, "name": "baska_veri.csv.gz", "size": 5, "state": "uploaded"}]


def test_only_stale_daily_files_are_deleted():
    assert [a["id"] for a in t.silinecekler(MAN, ASSETS)] == [1]


@pytest.mark.parametrize("bozuk", [
    [a for a in ASSETS if a["id"] != 2],                                   # yeni ek yüklenmemiş
    [{**a, "size": 7} if a["id"] == 2 else a for a in ASSETS],             # boyut uyuşmuyor
    [{**a, "state": "starter"} if a["id"] == 2 else a for a in ASSETS],    # yükleme yarım
])
def test_nothing_deleted_when_new_asset_unverified(bozuk):
    with pytest.raises(ValueError):
        t.silinecekler(MAN, bozuk)


@pytest.mark.parametrize("degisiklik", [{"basarili": 140}, {"donem": [2000, 2010]}])
def test_nothing_deleted_when_points_missing_or_partial_range(degisiklik):
    with pytest.raises(ValueError):
        t.silinecekler({**MAN, **degisiklik}, ASSETS)


def test_main_deletes_via_api(tmp_path):
    m = tmp_path / "m.json"
    m.write_text(json.dumps(MAN))
    cagri = []

    def gh(*args):
        cagri.append(args)
        return json.dumps({"assets": ASSETS}) if args[0].endswith("veri-nasa-power") else ""

    assert t.main(["--manifest", str(m), "--repo", "o/r"], gh=gh) == 0
    assert cagri[1] == ("-X", "DELETE", "repos/o/r/releases/assets/1") and len(cagri) == 2
