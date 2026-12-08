"""Doğrulama fabrikası A1: kaynakla eşleşti ve tutarlı (app/consistency.py)."""
import pytest

from app import consistency as c


def rec(metric, value, unit, year="2023", province="Adana", code="01.11.12.00.00", name="Buğday", product="wheat"):
    return {"source": "TÜİK MEDAS", "province": province, "product_code": code, "product_name": name, "product": product,
            "year": year, "metric": metric, "unit": unit, "value": value, "file_sha": "abc"}


def triplet(prod, area, yld, year="2023", **kw):
    return [rec("crop_production", prod, "Ton", year, **kw), rec("harvested_area", area, "Dekar", year, **kw),
            rec("crop_yield", yld, "Kg/Dekar", year, **kw)]


def by_metric(out):
    return {(r["metric"], r["year"]): r for r in out}


def test_ratio_pass_counts_all_three_values():
    out = c.evaluate(triplet("325", "1000", "325"))  # 325 t × 1000 / 1000 da = 325 kg/da
    assert {r["status"] for r in out} == {c.OK} and all(r["tests"] == ["türetme"] for r in out)
    assert c.summary(out)["eşleşti_ve_tutarlı"] == 3


def test_ratio_fail_sends_all_three_to_editor_with_reason():
    out = c.evaluate(triplet("325", "1000", "340"))  # %4,4 fark
    assert {r["status"] for r in out} == {c.FAILED}
    assert "yayımlanan verim 340" in by_metric(out)[("crop_yield", "2023")]["reason"]


def test_integer_rounding_of_published_yield_is_tolerated():
    # 33 t × 1000 / 10000 ağaç = 3,3 kg/ağaç; TÜİK 3 yayımlar (%10 ama 0,5 birim yuvarlama içinde)
    rows = [rec("crop_production", "33", "Ton", code="01.24"), rec("bearing_trees", "10000", "Adet Sayısı", code="01.24"),
            rec("crop_yield", "3", "Kg/Meyve Veren Ağaç", code="01.24")]
    assert {r["status"] for r in c.evaluate(rows)} == {c.OK}


def test_jump_is_flagged_not_counted():
    rows = triplet("100", "1000", "100", year="2022") + triplet("400", "1000", "400", year="2023")  # verim ×4
    out = by_metric(c.evaluate(rows))
    assert out[("crop_yield", "2023")]["status"] == c.JUMP and "izin aralığı 0.5–2.0" in out[("crop_yield", "2023")]["reason"]
    assert out[("harvested_area", "2023")]["status"] == c.OK and out[("crop_yield", "2022")]["status"] == c.OK


def test_untested_zero_and_missing_values():
    rows = [rec("sown_area", "500", "Dekar"), rec("crop_production", "0", "Ton"), rec("crop_yield", "", "Kg/Dekar")]
    out = c.evaluate(rows)
    assert [(r["metric"], r["status"]) for r in out] == [("sown_area", c.UNTESTED)]  # sıfır ve boş alınmaz


def test_province_sum_only_with_full_coverage():
    cfg = c.rules() | {"province_sum": {"tolerance_pct": 1.0, "min_provinces": 2}}
    rows = [rec("crop_production", "100", "Ton", province="A"), rec("crop_production", "50", "Ton", province="B"),
            rec("crop_production", "150", "Ton", province="Türkiye")]
    out = c.evaluate(rows, cfg)
    assert {r["status"] for r in out} == {c.OK} and all("il toplamı" in r["tests"] for r in out)
    rows[2]["value"] = "170"
    assert {r["status"] for r in c.evaluate(rows, cfg)} == {c.FAILED}
    assert c.summary(c.evaluate(rows))["il_toplamı_testi"].startswith("uygulanamadı")  # varsayılan 81 il


def test_render_lists_failures_first_and_keys():
    rows = triplet("325", "1000", "340") + triplet("100", "1000", "100", year="2021", code="X") + triplet("300", "1000", "300", year="2022", code="X")
    out = c.evaluate(rows)
    body, needed = c.render(out)
    assert needed and body.index(c.FAILED + " |") < body.index(c.JUMP + " |") and "`TÜİK MEDAS|Adana|01.11.12.00.00|2023|crop_yield|Kg/Dekar`" in body
    assert "A1 'kaynakla eşleşti ve tutarlı' sayısına girmez" in body
    assert c.render(c.evaluate(triplet("325", "1000", "325")))[1] is False


def test_sync_issue_opens_updates_and_closes():
    calls = []

    class Api:
        def __init__(self, existing):
            self.existing = existing

        def request(self, method, path, payload=None):
            calls.append((method, path, payload))
            if method == "GET" and path.startswith("/issues"):
                return self.existing
            if method == "POST" and path == "/issues":
                return {"number": 7}
            return {}
    assert c.sync_issue(Api([]), "gövde", True) == 7
    assert c.sync_issue(Api([{"number": 7, "title": c.TITLE, "body": "eski"}]), "yeni", True) == 7
    assert ("PATCH", "/issues/7", {"body": "yeni"}) in calls
    assert c.sync_issue(Api([{"number": 7, "title": c.TITLE, "body": "x"}]), "", False) is None
    assert calls[-1] == ("PATCH", "/issues/7", {"state": "closed"})


def test_run_persists_table(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.official_tables import MEDAS_DDL
    path = tmp_path / "a.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(MEDAS_DDL)
        for r in triplet("325", "1000", "325"):
            db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       [r["source"], "g", r["metric"], "m", r["unit"], r["product_code"], r["product_name"], r["product"], r["province"],
                        "1", r["year"], r["value"], "abc"])
    _, s = c.run(path)
    _, s2 = c.run(path)  # yeniden hesaplanır, çoğalmaz
    assert s["eşleşti_ve_tutarlı"] == 3 and s2 == s
    with duckdb.connect(str(path)) as db:
        assert db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0] == 3
        rows = c.stored(db)
    assert {r["product"] for r in rows} == {"wheat"} and c.summary(rows)["kapsam"]["hücre"]["kapsanan"] == 1


def test_unit_errors_are_classified():
    # verim hektar başına yazılmış (3250 kg/ha), alan dekar: oran 0,1 → dekar/hektar karışıklığı
    out = by_metric(c.evaluate(triplet("325", "1000", "3250")))
    assert out[("crop_yield", "2023")]["status"] == c.FAILED and out[("crop_yield", "2023")]["reason"].startswith("dekar/hektar karışıklığı")
    out = by_metric(c.evaluate(triplet("0.325", "1000", "325")))  # üretim ton yerine bin ton
    assert out[("crop_yield", "2023")]["reason"].startswith("ton/kg karışıklığı")
    out = by_metric(c.evaluate(triplet("325", "1000", "340")))
    assert out[("crop_yield", "2023")]["reason"].startswith("yuvarlama/aktarım hatası")
    assert c.summary(c.evaluate(triplet("325", "1000", "3250")))["kalma_nedenleri"] == {"dekar/hektar karışıklığı": 3}


def test_coverage_is_the_a1_target_not_record_count():
    rows = (triplet("325", "1000", "325", year="2020") + triplet("330", "1000", "330", year="2021")
            + triplet("100", "1000", "100", year="2020", province="Mersin") + triplet("400", "1000", "400", year="2021", province="Mersin")
            + triplet("50", "100", "500", year="2010"))  # 2015 öncesi: kapsam dışı
    cov = c.summary(c.evaluate(rows))["kapsam"]
    # Mersin 2021 sıçrama işaretli → hücre kapsanmaz; Adana tam
    assert cov["hücre"] == {"üretimi_olan": 4, "kapsanan": 3, "yüzde": 75.0}
    assert cov["il"]["tam_kapsanan"] == 1 and cov["il_başına"] == {"Adana": 100.0, "Mersin": 50.0}
    assert cov["ürün_başına"] == {"buğday": 75.0} and cov["ürün"]["tam_kapsanan"] == 0 and cov["ürün"]["toplam"] == 23
    assert cov["il"]["yüzde_81"] == round(100 / 81, 1)


def test_citrus_subtypes_form_one_product_group():
    rows = [rec(m, v, u, code="01.23.13.00.01", name="Portakal (Washington)", product="orange")
            for m, v, u in (("crop_production", "33", "Ton"), ("bearing_trees", "10000", "Adet Sayısı"), ("crop_yield", "3", "Kg/Meyve Veren Ağaç"))]
    cov = c.summary(c.evaluate(rows))["kapsam"]
    assert cov["ürün_başına"] == {"narenciye": 100.0}


def test_national_province_sum_with_definition_groups():
    """MEDAS'ta Türkiye satırı yok: 81 il toplamı TÜİK ulusal tablosuyla karşılaştırılır (ürün kapsamı eşlemesiyle)."""
    rows = [rec("crop_production", "100", "Ton", province="A", code="y", product="sunflower"),
            rec("crop_production", "20", "Ton", province="B", code="c", product="sunflower_confectionery"),
            rec("crop_production", "30", "Ton", province="B", code="y", product="sunflower")]
    nat = [{"subject": "sunflower", "metric": "crop_production", "year": "2023", "value": "150", "source_record": "TD 6.1_2"}]
    # Varsayılan 81 il: 2 ille test uygulanmaz (8 Aralık 2026 hatası: 3 il toplamı ulusal değerle kıyaslanıp 1.726 yanlış 'kaldı')
    assert all("il toplamı" not in r["tests"] for r in c.evaluate(rows, national=nat))
    cfg = c.rules()
    cfg["province_sum"] = {**cfg["province_sum"], "min_provinces": 2}
    out = c.evaluate(rows, cfg, national=nat)
    assert {r["status"] for r in out} == {c.OK} and all("il toplamı" in r["tests"] for r in out)
    nat[0]["value"] = "130"  # yalnız yağlık toplamı: tanım farkı yakalanır
    out = c.evaluate(rows, cfg, national=nat)
    assert {r["status"] for r in out} == {c.FAILED} and "TÜİK Türkiye 130" in out[0]["reason"]
