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
