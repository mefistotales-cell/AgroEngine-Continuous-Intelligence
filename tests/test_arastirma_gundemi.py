"""V7 talimat 1 araştırma gündemi: ağırlıklar, ayrı kayıt alanları ve beş program."""

import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "arastirma_gundemi.json").read_text(encoding="utf-8"))
SCHEMA = json.loads((ROOT / "config" / "schemas" / "arastirma_gundemi.schema.json").read_text(encoding="utf-8"))
KAYIT = {**SCHEMA["$defs"]["arastirma_kaydi"], "$defs": SCHEMA["$defs"]}


def test_agirliklar_talimatla_ayni_ve_toplam_100():
    a = {x["id"]: x["agirlik_yuzde"] for x in CFG["alanlar"]}
    assert a == {"tarim_teknolojisi": 30, "hayvancilik_yem": 30, "uretim_maliyetleri": 10, "patent_arge": 15, "iklim_su_toprak": 15}
    assert sum(a.values()) == 100


def test_hasat_sonrasi_ayri_agirlik_almaz_ve_bes_alana_bagli():
    (h,) = CFG["yatay_konular"]
    assert h["id"] == "hasat_sonrasi" and h["agirlik_yuzde"] is None
    assert set(h["bagli_alanlar"]) == {x["id"] for x in CFG["alanlar"]}


def test_v7_alanlari_mevcut_yapilandirmada():
    v7 = {x["id"] for x in json.loads((ROOT / "config" / "v7_gelistirme.json").read_text(encoding="utf-8"))["alanlar"]}
    for x in CFG["alanlar"]:
        assert x["v7_alan"] is None or x["v7_alan"] in v7


def test_yedi_ayri_kayit_alani():
    assert [x["id"] for x in CFG["kayit_alanlari"]] == ["sorun", "yontem", "kanit", "karsit_bulgu", "ekonomik_etki", "turkiye_kosullari", "belirsizlikler"]


def test_bes_program_kuyruga_bagli():
    assert {p["id"] for p in CFG["programlar"]} == {"basarisiz_teknoloji_arsivi", "turkiye_uyarlama_atlasi", "yatirim_fizibilitesi", "yan_urun_ekonomisi", "bilimsel_celiski_analizi"}
    assert all(p["durum"] == "bagli" and p["anahtar_kelimeler"] for p in CFG["programlar"])


def _kayit(**degis):
    k = {"alan": "hayvancilik_yem", "yatay": ["hasat_sonrasi"], "sorun": "s", "yontem": "y",
         "kanit": [{"bulgu": "b", "kaynak": "https://doi.org/10.0000/ornek", "birim": None}],
         "karsit_bulgu": "bulunamadı", "ekonomik_etki": "ölçülmedi", "turkiye_kosullari": "veri yok", "belirsizlikler": "u"}
    k.update(degis)
    return k


def test_gecerli_kayit():
    jsonschema.validate(_kayit(), KAYIT)


@pytest.mark.parametrize("eksik", ["sorun", "yontem", "kanit", "karsit_bulgu", "ekonomik_etki", "turkiye_kosullari", "belirsizlikler"])
def test_her_alan_zorunlu(eksik):
    k = _kayit()
    del k[eksik]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(k, KAYIT)


def test_kaynaksiz_kanit_ve_bilinmeyen_alan_reddedilir():
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(_kayit(kanit=[{"bulgu": "b"}]), KAYIT)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(_kayit(alan="hasat_sonrasi"), KAYIT)
