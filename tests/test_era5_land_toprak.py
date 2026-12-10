"""ERA5-Land istek, il ortalaması, lisans ve eksik değer. Ağ yok."""
import os

import pytest

from scripts import era5_land_toprak as era


def test_istek_sema_alanlari():
    govde = era.istek(["volumetric_soil_water_layer_1"], 2024, [4], [15], "daily_mean", era.DUMAN_ALAN)
    assert govde["daily_statistic"] == "daily_mean"
    assert govde["frequency"] == "1_hourly"
    assert govde["time_zone"] == "utc+00:00"
    assert govde["variable"] == ["volumetric_soil_water_layer_1"]
    assert "skin_temperature" in era.KABUK
    with pytest.raises(ValueError):
        era.istek(["volumetric_soil_water_layer_1"], 2024, [4], [15], "daily_min", era.DUMAN_ALAN)


def test_sicaklik_kelvin_nem_aynen():
    assert era.sicaklik_cevir("soil_temperature_level_1", 273.15) == 0
    assert era.sicaklik_cevir("skin_temperature", 290.15) == pytest.approx(17.0)
    assert era.sicaklik_cevir("volumetric_soil_water_layer_1", 0.31) == 0.31
    assert era.sicaklik_cevir("volumetric_soil_water_layer_1", None) is None


def test_il_ortalamasi_eksik_hucre_bos_kalir():
    # 2 hücre. İl 1 her ikisini de tutar; ikincisi eksik.
    enlem, boylam = [36.5, 36.6], [35.3]
    deger = [[0.2], [0.8]]
    eksik = [[False], [True]]
    agirlik = {1: [(36.5, 35.3, 2.0, 2.0), (36.6, 35.3, 2.0, 0.0)]}
    merkez = {1: (36.5, 35.3)}
    satir, eksik_n = era.il_satirlari(
        enlem, boylam, deger, eksik, agirlik, merkez, "volumetric_soil_water_layer_1")
    assert eksik_n == 0
    assert satir[0]["tek_hucre"] == 0.2
    assert satir[0]["il_alan"] == 0.2  # eksik hücre ağırlıktan çıktı
    assert satir[0]["kapsama_alan"] == 0.5
    assert satir[0]["il_tarim"] == 0.2


def test_izgara_uyusmazsa_deger_uydurulmaz():
    enlem, boylam = [1.0], [1.0]
    agirlik = {1: [(36.5, 35.3, 4.0, 1.0)]}
    satir, eksik_n = era.il_satirlari(enlem, boylam, [[0.4]], [[False]], agirlik, {}, "volumetric_soil_water_layer_1")
    assert eksik_n == 1
    assert satir[0]["il_alan"] == ""
    assert satir[0]["kapsama_alan"] == 0.0


def test_manifest_lisans_ve_sha_zorunlu():
    with pytest.raises(ValueError):
        era.manifest_denetle({"url": "https://cds.climate.copernicus.eu/x", "sha256": "abc", "eksik_hucre": 0})
    kayit = era.manifest_denetle({
        "url": "https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics",
        "sha256": "a" * 64, "lisans": "CC-BY", "eksik_hucre": 0,
    })
    assert kayit["lisans"] == "CC-BY"


def test_yil_istekleri_dort_parca_ve_turkiye_kutusu():
    istekler = era.yil_istekleri(1981)
    assert len(istekler) == 4
    assert istekler[0]["area"] == list(era.AREA)
    assert "skin_temperature" in istekler[-1]["variable"]
    assert istekler[-1]["daily_statistic"] == "daily_minimum"


def test_worldcover_agirligi_81_il():
    tablo = era.agirlik_tablosu()
    assert set(tablo) == set(range(1, 82))
    assert tablo[1] and tablo[33]


def test_anahtar_satir_sonu_temizlenir_ve_yazdirilmaz(monkeypatch, tmp_path, capsys):
    """Sahte anahtar. CDS'e çıkılmaz."""
    monkeypatch.setenv("CDSAPI_KEY", "sahte-anahtar\n\n")
    monkeypatch.setenv("CDSAPI_URL", " https://ornek.example/api \n")
    hedef = tmp_path / "duman.nc"

    class Sahte:
        def retrieve(self, veri, govde, yol):
            assert os.environ["CDSAPI_KEY"] == "sahte-anahtar"
            assert os.environ["CDSAPI_URL"] == "https://ornek.example/api"
            with open(yol, "wb") as f:
                f.write(b"nc")

    yol, sha = era.indir(hedef, era.duman_istegi(), istemci=Sahte())
    assert yol == hedef and len(sha) == 64
    cikti = capsys.readouterr()
    assert "sahte-anahtar" not in cikti.out and "sahte-anahtar" not in cikti.err

    class Patlar:
        def retrieve(self, *args):
            raise RuntimeError("yanit sahte-anahtar")

    with pytest.raises(SystemExit) as exc:
        era.indir(tmp_path / "yok.nc", era.duman_istegi(), istemci=Patlar())
    assert "sahte-anahtar" not in str(exc.value) and "***" in str(exc.value)


def test_anahtar_bos_ise_acik_hata(monkeypatch, tmp_path):
    monkeypatch.setenv("CDSAPI_KEY", " \n\n")
    monkeypatch.delenv("CDSAPI_URL", raising=False)
    with pytest.raises(SystemExit, match="CDSAPI_KEY tanımlı değil"):
        era.indir(tmp_path / "x.nc", era.duman_istegi(), istemci=object())

    monkeypatch.setenv("CDSAPI_KEY", "sahte-anahtar")
    monkeypatch.setenv("CDSAPI_URL", "\n")
    with pytest.raises(SystemExit, match="CDSAPI_URL tanımlı değil") as exc:
        era.indir(tmp_path / "x.nc", era.duman_istegi(), istemci=object())
    assert "sahte-anahtar" not in str(exc.value)


def test_ay_istekleri_parca_ve_ay():
    hepsi = era.ay_istekleri(2024)
    assert len(hepsi) == 48 and {n for n, _, _ in hepsi} == {1, 2, 3, 4}
    bir = era.ay_istekleri(2024, parca=3)
    assert len(bir) == 12 and all(n == 3 for n, _, _ in bir)
    assert [g["month"] for _, _, g in bir] == [[f"{m:02d}"] for m in range(1, 13)]
    assert bir[0][2]["daily_statistic"] == "daily_minimum" and bir[0][2]["day"][-1] == "31"


def test_yil_var_olan_ay_atlanir(monkeypatch, tmp_path):
    cagri = []

    def sahte_indir(hedef, govde):
        cagri.append(hedef.name)
        hedef.write_bytes(b"x")
        return hedef, "0" * 64

    monkeypatch.setattr(era, "indir", sahte_indir)
    monkeypatch.setattr(era, "manifest_yaz", lambda yol, kayit: None)
    monkeypatch.setattr(era.time, "sleep", lambda s: None)
    (tmp_path / "era5_land_2024_2_01.nc").write_bytes(b"var")
    assert era.main(["yil", "--yil", "2024", "--parca", "2", "--cikti", str(tmp_path)]) == 0
    assert len(cagri) == 11 and "era5_land_2024_2_01.nc" not in cagri
