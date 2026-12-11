"""TÜİK aylık üretici fiyatı dönüştürücüsü: yalnız fiyat, birim korunur, boş gözlem yazılmaz, mükerrer ve SHA hatası durur."""
import csv
import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BASLIK = ("DATAFLOW,INDICATOR: Statistical indicator,UNIT_MEASURE: Unit of measure,FREQ: Frequency of observation,"
          "REF_AREA: Reference area,DEGISIM: Index-Change,BAZ_YIL: Base Year,TAORBA_2008_2_678: TAORBA_2008_2_678,"
          "TIME_PERIOD: Time period,OBS_VALUE,OBS_STATUS: Observation status,ONDALIK: Decimals,ZAMAN_BICIMI: Time format,"
          "BIRIM_CARPANI: Unit multiplier,GIZLILIK: Confidentiality - status,DUZELTME: Adjustment")


def _mod():
    spec = importlib.util.spec_from_file_location("tuf", ROOT / "scripts" / "tuik_uretici_fiyat.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _satir(madde, birim, donem, deger, degisim="21: Price"):
    return f'x,F_TARUMF: Item Prices,{birim},M: Monthly,TR: Türkiye,{degisim},2020: 2020,"{madde}",{donem},{deger},,,,,,'


def _paket(tmp_path, satirlar, sha_boz=False):
    ham = (BASLIK + "\n" + "\n".join(satirlar) + "\n").encode("utf-8")
    z = tmp_path / "tuik_sdmx_2026-12.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("veri/DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2.csv", ham)
    sha = "0" * 64 if sha_boz else hashlib.sha256(ham).hexdigest()
    m = tmp_path / "manifest.json"
    m.write_text(json.dumps({"indirme_zamani": "2026-12-11T07:38:20+00:00", "veri_setleri": [
        {"id": "DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2", "sonuc": "tamam", "sha256": sha,
         "dosya": "veri/DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2.csv"}]}), encoding="utf-8")
    return z, m


def test_only_prices_units_kept_and_empty_not_zero(tmp_path):
    m = _mod()
    z, man = _paket(tmp_path, [
        _satir("01_23_13: Oranges", "TRY_KG: Turkish Lira/Kilogram", "2026-04", "17.94"),
        _satir("01_23_13: Oranges", "TRY_KG: Turkish Lira/Kilogram", "2026-05", ""),          # sezon dışı: boş
        _satir("01_23_13: Oranges", "TRY_KG: Turkish Lira/Kilogram", "2026-04", "3.1", "3: Change"),  # değişim oranı
        _satir("01_47_21_00_00: Hen eggs in shell, fresh", "TRY_PN: Turkish Lira/Piece", "2026-10", "3.68"),
        _satir("01_41_10: Dairy cattle, live", "TRY_HD: Turkish Lira/Head", "2026-10", "170991.53"),
        _satir("01_11_1: Wheat", "TRY_KG: Turkish Lira/Kilogram", "2026-10", "16.43"),
    ])
    s, kunye = m.donustur(z, man)
    assert [(x["madde_kodu"], x["donem"], x["birim"], x["deger"]) for x in s] == [
        ("01_11_1", "2026-10", "TL/kg", "16.43"), ("01_23_13", "2026-04", "TL/kg", "17.94"),
        ("01_41_10", "2026-10", "TL/baş", "170991.53"), ("01_47_21_00_00", "2026-10", "TL/adet", "3.68")]
    by = {x["madde_kodu"]: x for x in s}
    assert by["01_23_13"]["urun_anahtari"] == "orange" and by["01_11_1"]["urun_anahtari"] == ""
    assert "durum" in by["01_11_1"]["eslesme_notu"] and by["01_47_21_00_00"]["eslesme_notu"] == "MEDAS ürün anahtarı yok"
    assert kunye["kapsam"] == "Türkiye" and kunye["publish_enabled"] is False and kunye["lisans"].startswith("kanit_gerekli")


def test_duplicate_and_sha_mismatch_stop(tmp_path):
    m = _mod()
    r = _satir("01_23_13: Oranges", "TRY_KG: Turkish Lira/Kilogram", "2026-04", "17.94")
    z, man = _paket(tmp_path, [r, r])
    with pytest.raises(SystemExit, match="mükerrer"):
        m.donustur(z, man)
    z, man = _paket(tmp_path, [r], sha_boz=True)
    with pytest.raises(SystemExit, match="SHA-256"):
        m.donustur(z, man)


def test_committed_dataset_is_clean():
    yol = ROOT / "datasets" / "pazar" / "tuik_uretici_fiyat_aylik.csv"
    rows = list(csv.DictReader(io.open(yol, encoding="utf-8")))
    kunye = json.loads((yol.with_name("tuik_uretici_fiyat_manifest.json")).read_text(encoding="utf-8"))
    assert len(rows) == kunye["satir"] and kunye["publish_enabled"] is False
    assert all(float(r["deger"]) > 0 for r in rows)
    assert {r["birim"] for r in rows} <= {"TL/kg", "TL/baş", "TL/adet", "TL/m³", "TL/ster"}
    assert len({(r["madde_kodu"], r["donem"]) for r in rows}) == len(rows)
    # bir ürün anahtarı tek maddeye ve tek birime bağlı
    eslesme = {}
    for r in rows:
        if r["urun_anahtari"]:
            eslesme.setdefault(r["urun_anahtari"], set()).add((r["madde_kodu"], r["birim"]))
    assert all(len(v) == 1 for v in eslesme.values())
    assert ("01_41_20_00_01", "TL/kg") in eslesme["raw_cow_milk"] and ("01_11_20_00_00", "TL/kg") in eslesme["maize"]
