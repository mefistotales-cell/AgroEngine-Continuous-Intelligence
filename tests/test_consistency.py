"""Doğrulama fabrikası A1: kaynakla eşleşti ve tutarlı (app/consistency.py)."""
import pytest

from app import consistency as c


def rec(metric, value, unit, year="2023", province="Adana", code="01.11.12.00.00", name="Buğday"):
    return {"source": "TÜİK MEDAS", "province": province, "product_code": code, "product_name": name, "year": year,
            "metric": metric, "unit": unit, "value": value, "file_sha": "abc"}


def triplet(prod, area, yld, year="2023", **kw):
    return [rec("crop_production", prod, "Ton", year, **kw), rec("harvested_area", area, "Dekar", year, **kw),
            rec("crop_yield", yld, "Kg/Dekar", year, **kw)]


def by_metric(out):
    return {(r["metric"], r["year"]): r for r in out}


def test_ratio_pass_counts_all_three_values():
    out = c.evaluate(triplet("325", "1000", "325"))  # 325 t × 1000 / 1000 da = 325 kg/da
    assert {r["status"] for r in out} == {c.OK} and all(r["tests"] == ["oran"] for r in out)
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
                       [r["source"], "g", r["metric"], "m", r["unit"], r["product_code"], r["product_name"], "wheat", r["province"],
                        "1", r["year"], r["value"], "abc"])
    _, s = c.run(path)
    _, s2 = c.run(path)  # yeniden hesaplanır, çoğalmaz
    assert s["eşleşti_ve_tutarlı"] == 3 and s2 == s
    with duckdb.connect(str(path)) as db:
        assert db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0] == 3
