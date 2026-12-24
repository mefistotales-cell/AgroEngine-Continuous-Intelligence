"""Yapılandırma dosyaları şemalarına uymalı; bozuk kaynak kaydı birleştirilemez."""
import json
from pathlib import Path
import pytest

jsonschema = pytest.importorskip("jsonschema")
ROOT = Path(__file__).resolve().parents[1]
CONFIGS = ["global_sources", "research", "engine_candidates", "visual_engine_candidates", "indicators", "fairs", "scenario_assumptions", "indicator_observations", "gap_status", "consistency_rules", "source_provenance", "pilot_targets", "knowledge_entries", "source_candidates", "golden_set", "agrovoc_concepts", "agrovoc_hafiza", "pdf_sources", "engines", "cost_sources", "targets", "cross_verify", "official_tables", "tuik_sdmx", "medas_files", "consistency_checks", "cost_source_catalog", "cause_sources", "cause_evidence", "zirai_don_2025", "source_inventory", "cost_open_sources", "agroengine_hesap", "agroengine_girdi_fiyatlari", "agroengine_donusumler", "il_merkezleri", "iklim_katmani", "su_toprak", "kc_fao56", "iklim_ham_veri", "mgm_istasyon", "ekim_takvimi", "agtech", "ekim_dikim_takvimi", "hayvancilik", "hayvancilik_taksonomi", "rehber_medas_eslesme", "bilim_tam_metin", "teknoloji_eksik", "bilgi_hazinesi_eksikleri", "tuik_sdmx_setleri", "arastirma_sorulari", "kusurlar", "hazine_geri_cekme", "hazine_sinif", "tarimsal_destekler", "tepge_raporlari", "staging_tablolari", "agris_pilot", "kaynak_adaylari", "ziraat_odalari", "kuresel_kesif", "v7_gelistirme", "patent_kanallari", "kaynak_onarim_adaylari", "tob_kurumlari", "tob_openalex", "stres_testi", "dis_kaynak_erisim", "kaynak_envanteri_v7", "arastirma_gundemi", "sinav_100", "sorunlar", "soru_talimati", "sebep_sonuc", "ulkeler", "yazi_suzgeci"]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

CONFIGS.append("sunucu_olcum")
CONFIGS.append("mza_read_bridge")


CONFIGS.append("motor_sozlesmesi")
CONFIGS.append("sinif_sozlugu")
CONFIGS.append("oz_onarim")
CONFIGS.append("turkey_search_filters")
CONFIGS.append("onarim_kuyrugu")
CONFIGS.append("bulgu_sinavi")
CONFIGS.append("arsiv_azalma_izni")
CONFIGS.append("ai_paylari")
CONFIGS.append("arastirma_havuzu")
CONFIGS.append("hipotez_evreni")
CONFIGS.append("uygulama_evreni")
CONFIGS.append("dusunme_yollari")
CONFIGS.append("gelecek_evreni")
CONFIGS.append("alanlar")
CONFIGS.append("konu_sinavi")
CONFIGS.append("veri_takvimi")
CONFIGS.append("saha_denemeleri")
CONFIGS.append("turkey_search_engines")
CONFIGS.append("kesif_alanlari")
CONFIGS.append("kesif_hipotezleri")

@pytest.mark.parametrize("name", CONFIGS)
def test_config_matches_schema(name):
    schema = load(ROOT / "config" / "schemas" / f"{name}.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(load(ROOT / "config" / f"{name}.json"), schema)


def test_source_names_unique():
    names = [s["name"] for s in load(ROOT / "config" / "global_sources.json")]
    assert len(names) == len(set(names))


def test_enabled_source_without_endpoint_rejected():
    schema = load(ROOT / "config" / "schemas" / "global_sources.schema.json")
    bad = [{"name": "Örnek", "region": "Türkiye", "language": "tr", "kind": "media",
            "homepage": "https://example.org/", "topics": ["crops"], "status": "ok",
            "feed_url": None, "enabled": True}]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)


def test_publication_cannot_be_enabled_by_config():
    schema = load(ROOT / "config" / "schemas" / "research.schema.json")
    data = load(ROOT / "config" / "research.json")
    data["publish_enabled"] = True
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, schema)


def test_jump_group_threshold_rejects_below_two():
    schema = load(ROOT / "config" / "schemas" / "consistency_checks.schema.json")
    data = load(ROOT / "config" / "consistency_checks.json")
    assert data["jump"]["group_min_provinces"] >= 2
    data["jump"]["group_min_provinces"] = 1
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, schema)


def test_indicator_ids_unique():
    ids = [i["id"] for i in load(ROOT / "config" / "indicators.json")["indicators"]]
    assert len(ids) == len(set(ids))


def test_fair_dates_ordered_and_ids_unique():
    fairs = load(ROOT / "config" / "fairs.json")["fairs"]
    assert len({f["id"] for f in fairs}) == len(fairs)
    for f in fairs:
        if f["next_start"]:
            assert f["next_start"] <= f["next_end"], f["id"]


def test_coverage_threshold_is_bounded():
    schema = load(ROOT / "config" / "schemas" / "consistency_checks.schema.json")
    data = load(ROOT / "config" / "consistency_checks.json")
    assert data["coverage"]["cell_share_min"] == 0.9
    data["coverage"]["cell_share_min"] = 0
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, schema)
    data["coverage"]["cell_share_min"] = 1.1
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, schema)


def test_scenario_assumptions_require_currency_period_source():
    schema = load(ROOT / "config" / "schemas" / "scenario_assumptions.schema.json")
    good = {"assumptions": {"0123456789abcdef": {"scenario": {"cost": 1000, "share": 40, "reduction": {"low": 5, "mid": 10, "high": 20},
            "currency": "TRY", "unit": "da", "period": "2026", "source": "https://kaynak.example/x"}}}}
    jsonschema.validate(good, schema)
    bad = json.loads(json.dumps(good))
    del bad["assumptions"]["0123456789abcdef"]["scenario"]["currency"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)


def test_sistem_denetci_raporu_schema_valid_and_blocks_publish():
    from app import sistem_denetci

    schema = load(ROOT / "config" / "schemas" / "sistem_denetci_raporu.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    sample = sistem_denetci.denetle(ROOT / "olmayan-gecici-denetci-klasoru", heal=False)
    jsonschema.validate(sample, schema)
    bad = json.loads(json.dumps(sample))
    bad["publish_enabled"] = True
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)


def test_auto_inventory_schema_valid_and_blocks_publish():
    from app import auto_inventory

    schema = load(ROOT / "config" / "schemas" / "auto_inventory.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    sample = auto_inventory.build_auto_inventory(
        sources_path=ROOT / "config" / "global_sources.json",
        knowledge_file=ROOT / "config" / "knowledge_entries.json",
        reviewed_dir=ROOT / "reviewed-evidence",
    )
    jsonschema.validate(sample, schema)
    bad = json.loads(json.dumps(sample))
    bad["publish_enabled"] = True
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)
