import json
from decimal import Decimal

import pytest

from app import cross_verify as cv


def fact(value, source, unit="kg/ha", region="Türkiye", period="2023", metric="crop_yield", subject="wheat", domain="indicator"):
    unit_n, v = cv._norm(unit, cv._num(value))
    return ((domain, metric, subject, cv._region(region), period, unit_n), v, cv.publisher(source), source)


def test_publisher_is_registrable_domain():
    assert cv.publisher("https://www.fao.org/faostat/x") == "fao.org"
    assert cv.publisher("https://data.tuik.gov.tr/a") == "tuik.gov.tr" and cv.publisher("https://arastirma.tarimorman.gov.tr/x") == "tarimorman.gov.tr"
    assert cv.publisher("https://ec.europa.eu/eurostat/x") == "europa.eu" and cv.publisher("https://agridata.ec.europa.eu/y") == "europa.eu"


def test_two_publishers_agree_after_unit_and_format_normalization():
    facts = [fact("3.482", "https://www.fao.org/a", unit="kg/ha"), fact("348,2", "https://data.tuik.gov.tr/b", unit="kg/da"),
             fact("3.5", "https://x.tarimorman.gov.tr/c", unit="t/ha")]  # 3500: %0,5 fark → uyuşur
    out = cv.verify(facts)
    assert len(out) == 1 and out[0]["status"] == "doğrulandı"
    assert out[0]["publishers"] == ["fao.org", "tarimorman.gov.tr", "tuik.gov.tr"] and Decimal(out[0]["value"]) == Decimal("3482")


def test_same_publisher_twice_is_not_verification():
    facts = [fact("3482", "https://www.fao.org/a"), fact("3482", "https://fao.org/b")]
    assert cv.verify(facts) == []  # tek yayıncı: aday kalır


def test_disagreement_is_conflict_not_verified():
    out = cv.verify([fact("3482", "https://www.fao.org/a"), fact("2900", "https://data.tuik.gov.tr/b")])
    assert out[0]["status"] == "çelişkili" and out[0]["value"] is None and set(out[0]["values"]) == {"fao.org", "tuik.gov.tr"}


def test_different_period_region_or_unit_never_grouped():
    out = cv.verify([fact("3482", "https://www.fao.org/a"), fact("3482", "https://data.tuik.gov.tr/b", period="2022"),
                     fact("3482", "https://x.tarimorman.gov.tr/c", region="İtalya"), fact("3482", "https://ec.europa.eu/d", unit="TL/da")])
    assert out == []


def test_run_persists_and_target_progress_counts(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import date
    from app.comparison.indicators import DDL as IDDL
    from app import target_progress as tp
    path = tmp_path / "a.duckdb"
    db = duckdb.connect(str(path))
    db.execute(IDDL)
    for i, (v, src) in enumerate((("3482", "https://www.fao.org/a"), ("3482", "https://data.tuik.gov.tr/b"),
                                  ("7791", "https://ec.europa.eu/c"), ("6100", "https://www.fao.org/d"))):
        p = {"metric": "crop_yield" if i < 2 else "milk_yield", "subject": "wheat" if i < 2 else "dairy", "region": "Türkiye",
             "period": "2023", "unit": "kg/ha" if i < 2 else "kg", "value": v, "source": src, "source_record": "t"}
        db.execute("INSERT INTO indicator_observations (identity, metric, region, period, payload) VALUES (?,?,?,?,?)",
                   [str(i), p["metric"], p["region"], p["period"], json.dumps(p)])
    db.close()
    assert cv.run(path) == {"doğrulandı": 1, "çelişkili": 1}
    assert cv.run(path) == {"doğrulandı": 1, "çelişkili": 1}  # tekrar çalıştırma çoğaltmaz
    with duckdb.connect(str(path)) as db:
        m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["verified_records"] == 1 and m["metrics"]["conflicts"] == 1


CROPS = {"wheat", "maize", "cotton"}


@pytest.mark.parametrize("period,subject,expected", [
    ("2023/24", "wheat", "2023"), ("2023", "wheat", "2023"), ("2023/2024", "maize", "2023"), ("2023-24", "cotton", "2023"),
    ("1999/00", "wheat", "1999"),
    ("2019-2023", "wheat", "2019-2023"),  # çok yıllı aralık eşlenmez
    ("2023/25", "wheat", "2023/25"),      # ardışık değil
    ("2023/24", "dairy", "2023/24"),      # izinli olmayan ürün (süt) eşlenmez
    ("Ocak 2023/24", "wheat", "Ocak 2023/24"), ("2023-01", "wheat", "2023-01")])
def test_normalize_period(period, subject, expected):
    assert cv.normalize_period(period, subject, CROPS) == expected


def test_config_allowlist_has_annual_crops_not_milk():
    crops = cv.harvest_crops()
    assert {"wheat", "maize", "barley", "cotton"} <= crops and "dairy" not in crops


def fact_p(value, source, period, unit="kg/ha", subject="wheat"):
    unit_n, v = cv._norm(unit, cv._num(value))
    return (("indicator", "crop_yield", subject, "türkiye", cv.normalize_period(period, subject, CROPS), unit_n), v,
            cv.publisher(source), source)


def test_marketing_year_matches_fao_within_tolerance_as_transfer_consistency():
    facts = [fact_p("7.623,5", "https://www.fao.org/faostat/x", "2023"),
             fact_p("7650", "https://arastirma.tarimorman.gov.tr/tepge/r.pdf", "2023/24")]  # %0,35
    out = cv.verify(facts)
    assert len(out) == 1 and out[0]["status"] == "doğrulandı" and out[0]["period"] == "2023"
    assert out[0]["evidence_kind"] == "aktarım tutarlılığı" and "bağımsız ölçüm" not in out[0]["evidence_kind"]


def test_two_percent_difference_is_conflict():
    facts = [fact_p("7.623,5", "https://www.fao.org/faostat/x", "2023"),
             fact_p("7776", "https://arastirma.tarimorman.gov.tr/tepge/r.pdf", "2023/24")]  # %2
    out = cv.verify(facts)
    assert out[0]["status"] == "çelişkili" and out[0]["evidence_kind"] is None


def test_milk_marketing_year_not_mapped_so_no_group():
    facts = [fact_p("3500", "https://www.fao.org/x", "2023", subject="dairy"),
             fact_p("3500", "https://arastirma.tarimorman.gov.tr/y", "2023/24", subject="dairy")]
    assert cv.verify(facts) == []


def test_independent_publishers_not_called_transfer():
    assert cv.evidence_kind({"usda.gov", "europa.eu"}) == "farklı yayıncı uyumu"
    assert cv.evidence_kind({"fao.org", "tuik.gov.tr"}) == "aktarım tutarlılığı"
    assert "bağımsız ölçüm tekrarını değil" in cv.METHOD


def test_pdf_candidate_values_verified_against_fao_but_not_estimates(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.comparison.indicators import DDL as IDDL
    from app.pdf_tables import VERIFY_DDL
    db = duckdb.connect(str(tmp_path / "a.duckdb"))
    db.execute(IDDL)
    db.execute(VERIFY_DDL)
    db.execute("ALTER TABLE indicator_verifications ADD COLUMN unit VARCHAR")
    for period, value in (("2022", "3200"), ("2023", "3100")):
        payload = {"metric": "crop_yield", "subject": "wheat", "region": "Türkiye", "period": period, "unit": "kg/ha", "value": value,
                   "source": "https://www.fao.org/faostat/en/#data/QCL"}
        db.execute("INSERT INTO indicator_observations (identity, metric, region, period, payload) VALUES (?,?,?,?,?)",
                   [period, "crop_yield", "Türkiye", period, json.dumps(payload)])
    v = "INSERT INTO indicator_verifications VALUES (?,?,?,?,?,?,?,?,?,?,?,?)"
    src = "https://arastirma.tarimorman.gov.tr/tepge/r.pdf"
    db.execute(v, [src, "crop_yield", "wheat", "Türkiye", "2022/23", "320", "aday", "s1", False, "t", "t", "kg/da"])
    db.execute(v, [src, "crop_yield", "wheat", "Türkiye", "2023/24", "310", "aday", "s2", True, "t", "t", "kg/da"])  # tahmin
    # FAO 2023 ile birebir uyuşan ama elle girilmiş gözlemle 'uyuşmuyor' değer: editör kontrolüne kadar girmez
    db.execute(v, [src + "?x", "crop_yield", "wheat", "Türkiye", "2023/24", "310", "uyuşmuyor", "s3", False, "t", "t", "kg/da"])
    out = cv.verify(cv.collect(db))
    db.close()
    assert [(r["period"], r["status"], r["evidence_kind"]) for r in out] == [("2022", "doğrulandı", "aktarım tutarlılığı")]


def test_tuik_table_and_fao_production_transfer_consistency():
    facts = [fact_p("22000000", "https://veriportali.tuik.gov.tr/tr/statistical-themes", "2023", unit="t"),
             fact_p("22000000", "https://www.fao.org/faostat/en/#data/QCL", "2023", unit="t")]
    out = cv.verify(facts)
    assert out[0]["status"] == "doğrulandı" and out[0]["evidence_kind"] == "aktarım tutarlılığı"
    assert out[0]["publishers"] == ["fao.org", "tuik.gov.tr"]


def test_preview_from_observation_files(tmp_path):
    a = tmp_path / "a.json"
    b = tmp_path / "b.json"
    a.write_text(json.dumps({"observations": [{"metric": "crop_production", "subject": "wheat", "region": "Türkiye", "period": "2023",
                                               "unit": "t", "value": "22000000", "source": "https://veriportali.tuik.gov.tr/x"}]}))
    b.write_text(json.dumps({"observations": [{"metric": "crop_production", "subject": "wheat", "region": "Türkiye", "period": "2023",
                                               "unit": "t", "value": "22000000", "source": "https://www.fao.org/faostat/x"}]}))
    s = cv.preview([str(a), str(b), str(tmp_path / "yok.json")])
    assert s["doğrulandı"] == 1 and s["aktarım_tutarlılığı"] == 1 and s["by_metric"] == {"crop_production": 1}
