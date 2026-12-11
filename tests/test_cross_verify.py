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
    # Üç yayıncı da Türkiye verisinde TÜİK kökenli: uyuşma aktarım tutarlılığıdır, doğrulandı değil.
    assert len(out) == 1 and out[0]["status"] == "aktarım tutarlılığı" and out[0]["origins"] == ["TÜİK"]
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
    # FAO–TÜİK buğday: aynı köken → aktarım tutarlılığı (doğrulanmış sayısına girmez)
    expected = {"doğrulandı": 0, "aktarım tutarlılığı": 1, "çelişkili": 1, "karşılaştırılamaz (tanım farkı)": 0}
    assert cv.run(path) == expected
    assert cv.run(path) == expected  # tekrar çalıştırma çoğaltmaz
    with duckdb.connect(str(path)) as db:
        m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["verified_records"] == 0 and m["metrics"]["conflicts"] == 1 and m["metrics"]["cross_transfer"] == 1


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
    assert len(out) == 1 and out[0]["status"] == "aktarım tutarlılığı" and out[0]["period"] == "2023"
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
    assert "doğrulanmış sayısına girmez" in cv.METHOD and "Bağımsız köken" in cv.METHOD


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
    assert [(r["period"], r["status"], r["evidence_kind"]) for r in out] == [("2022", "aktarım tutarlılığı", "aktarım tutarlılığı")]


def test_tuik_table_and_fao_production_transfer_consistency():
    facts = [fact_p("22000000", "https://veriportali.tuik.gov.tr/tr/statistical-themes", "2023", unit="t"),
             fact_p("22000000", "https://www.fao.org/faostat/en/#data/QCL", "2023", unit="t")]
    out = cv.verify(facts)
    assert out[0]["status"] == "aktarım tutarlılığı" and out[0]["evidence_kind"] == "aktarım tutarlılığı"
    assert out[0]["publishers"] == ["fao.org", "tuik.gov.tr"]


def test_preview_from_observation_files(tmp_path):
    a = tmp_path / "a.json"
    b = tmp_path / "b.json"
    a.write_text(json.dumps({"observations": [{"metric": "crop_production", "subject": "wheat", "region": "Türkiye", "period": "2023",
                                               "unit": "t", "value": "22000000", "source": "https://veriportali.tuik.gov.tr/x"}]}))
    b.write_text(json.dumps({"observations": [{"metric": "crop_production", "subject": "wheat", "region": "Türkiye", "period": "2023",
                                               "unit": "t", "value": "22000000", "source": "https://www.fao.org/faostat/x"}]}))
    s = cv.preview([str(a), str(b), str(tmp_path / "yok.json")])
    assert s["doğrulandı"] == 0 and s["aktarım_tutarlılığı"] == 1 and s["by_metric"] == {}


# ---- Doğrulama fabrikası A2 (editör kararı, 8 Aralık 2026): köken, tahmin kurumu toleransı, üç sınıf
USDA = "https://apps.fas.usda.gov/psdonline/downloads/psd_alldata_csv.zip"


def test_usda_within_five_percent_is_independent_verification_with_tolerance_written():
    facts = [fact_p("2734", "https://data.tuik.gov.tr/b", "2023"), fact_p("2.85", USDA, "2023/24", unit="(MT/HA)")]  # %4,1
    out = cv.verify(facts)
    assert out[0]["status"] == "doğrulandı" and out[0]["evidence_kind"] == "bağımsız kaynak uyumu"
    assert out[0]["origins"] == ["TÜİK", "USDA FAS (ataşe tahmini)"] and out[0]["tolerance_pct"] == 5.0


def test_usda_beyond_tolerance_and_default_one_percent_elsewhere():
    out = cv.verify([fact_p("2734", "https://data.tuik.gov.tr/b", "2023"), fact_p("2.95", USDA, "2023/24", unit="(MT/HA)")])  # %7,3
    assert out[0]["status"] == "çelişkili"
    # USDA olmayan çiftte tolerans %1 kalır
    assert cv.tolerance_for({"fao.org", "tuik.gov.tr"}, "wheat") == 1 and cv.tolerance_for({"usda.gov", "tuik.gov.tr"}, "wheat") == 5


def test_transfer_plus_usda_agreement_counts_as_verified():
    facts = [fact_p("2734", "https://data.tuik.gov.tr/b", "2023"), fact_p("2734", "https://www.fao.org/x", "2023"),
             fact_p("2.80", USDA, "2023/24", unit="(MT/HA)")]
    out = cv.verify(facts)
    assert out[0]["status"] == "doğrulandı" and set(out[0]["publishers"]) == {"tuik.gov.tr", "fao.org", "usda.gov"}


def test_eurostat_turkey_is_compiled_from_tuik_but_eu_total_is_eurostat():
    assert cv.origin("europa.eu", "Türkiye") == "TÜİK" and cv.origin("europa.eu", "AB-27") == "Eurostat"
    assert cv.origin("fao.org", "İtalya") == "ISTAT" and cv.origin("usda.gov", "Türkiye") == "USDA FAS (ataşe tahmini)"
    assert cv.origin("usda.gov", "ABD") == "USDA NASS"
    # TEPGE'nin başka ülke verisi kendi ölçümü değildir: o ülkenin resmî istatistiği kökenli (FAO ile bağımsız sayılmaz)
    assert cv.origin("tarimorman.gov.tr", "İtalya") == cv.origin("fao.org", "İtalya")
    out = cv.verify([fact_p("3000", "https://ec.europa.eu/eurostat/x", "2023"), fact_p("3000", "https://data.tuik.gov.tr/b", "2023")])
    assert out[0]["status"] == "aktarım tutarlılığı"


def test_tepge_table_with_own_survey_source_is_independent_and_noted():
    unit_n, v = cv._norm("kg/ha", cv._num("2734"))
    key = ("indicator", "crop_yield", "wheat", "türkiye", "2023", unit_n)
    tepge = (key, v, "tarimorman.gov.tr", "https://arastirma.tarimorman.gov.tr/tepge/r.pdf", "TEPGE saha anketi")
    out = cv.verify([fact_p("2734", "https://data.tuik.gov.tr/b", "2023"), tepge])
    assert out[0]["status"] == "doğrulandı" and out[0]["notes"] == ["tarimorman.gov.tr: köken kayıtta yazılı (TEPGE saha anketi)"]


def test_psd_and_eurostat_open_data_records_are_collected(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.open_data import DDL as ODDL
    db = duckdb.connect(str(tmp_path / "a.duckdb"))
    db.execute(ODDL)
    rows = [("USDA PSD", "psd_alldata", "410000|184|Yield", "wheat", "Türkiye", "2023/24", "Yield", "2.85", "(MT/HA)", USDA, "c", "t"),
            ("USDA PSD", "psd_alldata", "410000|28|Production", "wheat", "Türkiye", "2023/24", "Production", "21500", "(1000 MT)", USDA, "c", "t"),
            ("USDA PSD", "psd_alldata", "410000|176|Ending Stocks", "wheat", "Türkiye", "2023/24", "Ending Stocks", "1", "(1000 MT)", USDA, "c", "t"),
            ("Eurostat", "apro_cpsh1", "C1110|YI_HU_EU", "wheat", "Türkiye", "2023", "YI_HU_EU", "2.73", "t/ha",
             "https://ec.europa.eu/eurostat/api/x", "c", "t")]
    db.executemany("INSERT INTO open_data_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    facts = cv.collect(db)
    db.close()
    keys = sorted((f[0][1], f[0][4], f[0][5], str(f[1]), f[2]) for f in facts)
    assert ("crop_yield", "2023", "kg/ha", "2850.00", "usda.gov") in keys and ("crop_production", "2023", "t", "21500000", "usda.gov") in keys
    assert ("crop_yield", "2023", "kg/ha", "2730.00", "europa.eu") in keys and len(keys) == 3  # stok kalemi alınmaz


def test_independent_origin_outside_tolerance_is_conflict_even_if_same_origin_agrees():
    """FAO ve TÜİK uyuşsa da USDA toleransın dışındaysa aktarım değil, çelişkili. Neden kayda yazılır."""
    facts = [fact_p("9500000", "https://www.fao.org/x", "2005", unit="t", subject="barley"),
             fact_p("9500000", "https://veriportali.tuik.gov.tr/y", "2005", unit="t", subject="barley"),
             fact_p("7600", USDA, "2005", unit="(1000 MT)", subject="barley")]
    out = cv.verify(facts)
    assert len(out) == 1 and out[0]["status"] == "çelişkili" and out[0]["evidence_kind"] is None
    assert set(out[0]["publishers"]) == {"fao.org", "tuik.gov.tr", "usda.gov"}
    note = " ".join(out[0]["notes"])
    assert "USDA FAS (ataşe tahmini)" in note and "TÜİK" in note and "sapma %" in note and "tolerans %5" in note
    assert out[0]["spread_pct"] == pytest.approx(20.0, abs=0.01)


def test_same_origin_agreement_without_independent_source_stays_transfer():
    facts = [fact_p("9500000", "https://www.fao.org/x", "2005", unit="t", subject="barley"),
             fact_p("9500000", "https://veriportali.tuik.gov.tr/y", "2005", unit="t", subject="barley")]
    out = cv.verify(facts)
    assert out[0]["status"] == "aktarım tutarlılığı" and out[0]["notes"] == []


def _area(value, source, metric, basis, subject="wheat", period="2015", unit="ha"):
    unit_n, v = cv._norm(unit, cv._num(value))
    return (("indicator", metric, subject, "türkiye", period, unit_n, basis), v, cv.publisher(source), source, None)


def test_harvested_area_is_not_compared_with_sown_area():
    """USDA hasat alanı ile TÜİK ekilen alanı aynı grup değildir; hasat serisi yoksa karşılaştırılamaz."""
    sown = _area("7866887.4", "https://veriportali.tuik.gov.tr/x", "sown_area", cv.SOWN, unit="ha")
    harvested = _area("7860", USDA, "crop_area", cv.HARVEST, unit="(1000 HA)")
    assert cv.verify([sown, harvested]) == []
    gap = cv.incomparable_areas([sown, harvested])
    assert len(gap) == 1 and gap[0]["status"] == "karşılaştırılamaz (tanım farkı)"
    assert gap[0]["metric"] == "crop_area" and "ekilen alan" in gap[0]["notes"][0] and "doğrulanmış sayılmaz" in gap[0]["notes"][0]
    # İki hasat alanı varsa tanım farkı üretilmez; verify kıyaslar.
    other = _area("7860", "https://www.fao.org/faostat/x", "crop_area", cv.HARVEST, unit="(1000 HA)")
    assert cv.incomparable_areas([sown, harvested, other]) == []
    compared = cv.verify([harvested, other])
    assert compared[0]["status"] == "doğrulandı"


def test_eighty_one_province_harvest_area_is_compared_and_sown_area_is_not(tmp_path):
    """81 il hasat alanı USDA ile kıyaslanır; ekilen alan yasağı durur; 3 il ulusal sayılmaz."""
    duckdb = pytest.importorskip("duckdb")
    from app.official_tables import MEDAS_DDL, national_harvest_observations
    db = duckdb.connect(str(tmp_path / "a.duckdb"))
    db.execute(MEDAS_DDL)
    from app.open_data import DDL as ODDL
    db.execute(ODDL)
    rows = []
    for i in range(1, 82):
        prov = f"İl{i}"
        db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   ["TÜİK MEDAS", "Tahıllar", "harvested_area", "Hasat Edilen Alan", "Dekar", "w",
                    "Buğday, Durum Buğdayı Hariç", "wheat", prov, str(i), "2015", "1000", "sha"])
        db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   ["TÜİK MEDAS", "Tahıllar", "harvested_area", "Hasat Edilen Alan", "Dekar", "d",
                    "Durum Buğdayı", "durum_wheat", prov, str(i), "2015", "1000", "sha"])
        rows.append(prov)
    # USDA 16.200 ha = 16,2 bin ha. MEDAS 162.000 dekar.
    db.execute("INSERT INTO open_data_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               ["USDA PSD", "psd_alldata", "410000|4|Area Harvested", "wheat", "Türkiye", "2015/16", "Area Harvested",
                "16.2", "(1000 HA)", USDA, "c", "t"])
    facts = cv.collect(db)
    db.close()
    compared = [r for r in cv.verify(facts) if r["metric"] == "crop_area"]
    assert len(compared) == 1 and compared[0]["status"] == "doğrulandı"
    assert set(compared[0]["publishers"]) == {"tuik.gov.tr", "usda.gov"}
    assert cv.incomparable_areas(facts) == []
    assert national_harvest_observations([
        {"product": "wheat", "product_code": "w", "metric": "harvested_area", "unit": "Dekar",
         "province": p, "year": "2015", "value": "1"} for p in ("Adana", "Hatay", "Mersin")]) == []


def test_usda_yield_groups_only_with_harvested_area_yield():
    fao = (("indicator", "crop_yield", "wheat", "türkiye", "2017", "kg/ha", cv.HARVEST), cv._num("2806"), "fao.org",
           "https://www.fao.org/faostat/x", None)
    usda = (("indicator", "crop_yield", "wheat", "türkiye", "2017", "kg/ha", cv.HARVEST), cv._num("2690"), "usda.gov", USDA, None)
    tepge = (("indicator", "crop_yield", "wheat", "türkiye", "2017", "kg/ha", ""), cv._num("2806"), "tarimorman.gov.tr",
             "https://arastirma.tarimorman.gov.tr/tepge/r.pdf", None)
    out = cv.verify([fao, usda, tepge])
    assert len(out) == 1 and out[0]["status"] == "doğrulandı" and set(out[0]["publishers"]) == {"fao.org", "usda.gov"}
    assert cv.yield_basis("FAOSTAT QCL verim (üretim / hasat alanı); element=5412") == cv.HARVEST
    assert cv.yield_basis("TEPGE buğday piyasa raporu: üretim / alan (pazarlama yılı)") == ""


USDA = "https://apps.fas.usda.gov/psdonline/x"
TUIK = "https://data.tuik.gov.tr/x"


def _neden(facts):
    return {(r["metric"], r["period"]): r for r in cv.neden_sinifla(cv.verify(facts), facts) if r["status"] == "çelişkili"}


def test_neden_sistematik_yontem_farki_ve_turetilmis_verim():
    facts = []
    for y in range(2010, 2016):  # USDA alanı her yıl %20 düşük: sistematik; verim çelişkisi alan farkından türetilmiş
        facts += [fact(str(1000 + 50 * y), TUIK, unit="ha", period=str(y), metric="crop_area"),
                  fact(str((1000 + 50 * y) * 0.8), USDA, unit="ha", period=str(y), metric="crop_area"),
                  fact("3000", TUIK, period=str(y)), fact("3600", USDA, period=str(y))]
    out = _neden(facts)
    assert {r["neden"] for (m, _), r in out.items() if m == "crop_area"} == {cv.NEDEN_YONTEM}
    assert {r["neden"] for (m, _), r in out.items() if m == "crop_yield"} == {cv.NEDEN_TURETILMIS}
    assert "aynı yönde" in out[("crop_area", "2012")]["neden_kanit"]


def test_neden_donem_kaymasi_ve_aciklanamadi():
    facts = [fact("3000", TUIK, period="2020"), fact("3400", TUIK, period="2021"), fact("3410", USDA, period="2020"),
             fact("3000", TUIK, period="2022"), fact("2500", USDA, period="2022")]
    out = _neden(facts)
    assert out[("crop_yield", "2020")]["neden"] == cv.NEDEN_DONEM and "2021" in out[("crop_yield", "2020")]["neden_kanit"]
    assert out[("crop_yield", "2022")]["neden"] == cv.NEDEN_ACIKLANAMADI  # tek yıl: sistematik sayılmaz


def test_neden_ayni_koken_derleyici_farki_ve_degerler_degismez():
    facts = [fact("1414000", "https://www.fao.org/a", unit="t", metric="crop_production", subject="tea", period="2024"),
             fact("1450034", TUIK, unit="t", metric="crop_production", subject="tea", period="2024")]
    once = cv.verify(facts)
    out = cv.neden_sinifla(cv.verify(facts), facts)
    assert out[0]["neden"] == cv.NEDEN_DERLEYICI and out[0]["status"] == "çelişkili" and out[0]["value"] is None
    assert [{k: v for k, v in r.items() if not k.startswith("neden")} for r in out] == once


def test_neden_seri_kirilmasi_kesintisiz_dizi_sistematik_disindaki_yil_aciklanamadi():
    facts = [fact("100000", TUIK, unit="ha", period="2010", metric="crop_area"),
             fact("107000", USDA, unit="ha", period="2010", metric="crop_area"),
             fact("100000", TUIK, unit="ha", period="2008", metric="crop_area"),
             fact("108000", USDA, unit="ha", period="2008", metric="crop_area")]  # dizi dışı, ters yön (2 yıl)
    for y in range(2012, 2018):  # 2012'den sonra USDA %15 düşük: 6 kesintisiz yıl; genel oran 6/8 = %75 < %80
        facts += [fact("120000", TUIK, unit="ha", period=str(y), metric="crop_area"),
                  fact("102000", USDA, unit="ha", period=str(y), metric="crop_area")]
    out = _neden(facts)
    assert out[("crop_area", "2014")]["neden"] == cv.NEDEN_YONTEM and "kesintisiz" in out[("crop_area", "2014")]["neden_kanit"]
    assert out[("crop_area", "2010")]["neden"] == cv.NEDEN_ACIKLANAMADI
    assert cv._kesintisiz_dizi([(str(y), False) for y in range(2012, 2018)] + [("2010", True)], "2014") == [str(y) for y in range(2012, 2018)]
    assert cv._kesintisiz_dizi([("2010", True)], "2011") == [] and cv._kesintisiz_dizi([("x", True)], "2011") == []
