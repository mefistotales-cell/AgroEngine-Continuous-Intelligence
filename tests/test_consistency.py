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


# data dalı 77d5c35 consistency.duckdb: türetme testinden kalan 15 kayıt (5 üçlü).
# İma edilen üretim = yayımlanan verim × alan / 1000; tam tona half-up yuvarlanınca yayımlanan üretim olur.
PUBLISHED_ROUNDING = (
    ("Afyonkarahisar", "01.15.10.00.00", "Tütün, İşlenmemiş", "2012", "15", "347", "42", "14.574"),
    ("Afyonkarahisar", "01.16.19.00.01", "Keten, Lif", "2015", "1", "15", "40", "0.6"),
    ("Antalya", "01.28.30.00.17", "Isırgan Otu", "2016", "1", "5", "100", "0.5"),
    ("Samsun", "01.11.99.00.01", "Kenevir Tohumu", "2016", "1", "25", "50", "1.25"),
    ("Trabzon", "01.15.10.00.00", "Tütün, İşlenmemiş", "2012", "2", "38", "51", "1.938"),
)


def test_rounding_intervals_of_production_and_area_pass_the_fifteen_records():
    from decimal import Decimal
    half = Decimal(str(c.rules()["ratio"]["rounding_half_unit"]))
    assert len(PUBLISHED_ROUNDING) == 5
    rows = []
    for province, code, name, year, prod, area, yld, implied in PUBLISHED_ROUNDING:
        got = Decimal(yld) * Decimal(area) / Decimal(1000)
        assert got == Decimal(implied)
        assert c.rounds_half_up(got, half) == Decimal(prod)
        rows += triplet(prod, area, yld, year=year, province=province, code=code, name=name)
    out = c.evaluate(rows)
    assert len(out) == 15 and {r["status"] for r in out} == {c.OK}
    # Antalya 2016 ısırgan otu: ima edilen üretim tam 0,500; half-up 1'e gider (çift-e-yuvarlama 0'a giderdi)
    assert c.rounds_half_up(Decimal("0.5"), half) == Decimal(1)
    assert round(0.5) == 0


def test_half_up_yield_boundary_and_zero_lower_bound():
    from decimal import Decimal
    half = Decimal("0.5")
    # Verim aralığının alt ucu (V−0,5) half-up ile V'ye gider; üst uç (V+0,5) bir üst birime gider.
    # y_max = 99,5: üretim 0,495, alan 10,5, verim 100
    assert c.derivation_matches(Decimal("0.495"), Decimal("10.5"), Decimal("100"), half)
    # y_min = 100,5: üretim 1,505, alan 9,5, verim 100 — 100,5 half-up ile 101'dir, geçmez
    assert not c.derivation_matches(Decimal("1.505"), Decimal("9.5"), Decimal("100"), half)
    # Alt sınır sıfır: 0,2 − 0,5 negatif olmaz
    assert c._nonneg_interval(Decimal("0.2"), half) == (Decimal(0), Decimal("0.7"))
    # Alan aralığı 0'a değerse payda 0 sayılmaz; verim yukarıdan sınırsız olabilir
    assert c.derivation_matches(Decimal("0.4"), Decimal("0.4"), Decimal("2000"), half)


def test_genuinely_inconsistent_derivation_still_fails():
    out = by_metric(c.evaluate(triplet("10", "5", "100")))  # ima edilen üretim 0,5; yayımlanan 10
    assert out[("crop_yield", "2023")]["status"] == c.FAILED
    assert out[("crop_production", "2023")]["status"] == c.FAILED
    assert "yayımlanan verim 100" in out[("crop_yield", "2023")]["reason"]
    # Yarım tonluk yuvarlama, 2 tonluk farkı geçirmez (0,500 half-up 1'dir, 2 değil)
    assert {r["status"] for r in c.evaluate(triplet("2", "5", "100"))} == {c.FAILED}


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
        assert "consistency_checks" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    with duckdb.connect(str(c.consistency_file(path))) as db:
        assert db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0] == 3
        assert db.execute("SELECT n FROM consistency_counts WHERE status = ?", [c.UNTESTED]).fetchone()[0] == 0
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
    assert cov["hücre"] == {"üretimi_olan": 4, "kapsanan": 3, "yüzde": 75.0, "alan_ve_üretimle": 0}
    assert cov["il"]["tam_kapsanan"] == 1 and cov["il_başına"] == {"Adana": 100.0, "Mersin": 50.0}
    assert cov["ürün_başına"] == {"buğday": 75.0} and cov["ürün"]["tam_kapsanan"] == 0 and cov["ürün"]["toplam"] == 23
    assert cov["il"]["yüzde_81"] == round(100 / 81, 1)
    assert cov["eşik"] == {"oran": 0.9, "il": 1, "ürün": 0}  # Mersin %50 ve buğday %75 eşiğin altında


def test_threshold_count_includes_partial_provinces_without_replacing_full_coverage():
    rows = []
    for year in range(2015, 2026):
        rows += triplet("325", "1000", "325", year=str(year), province="Adana")
        if year < 2025:
            rows += triplet("325", "1000", "325", year=str(year), province="Hatay")
        else:
            rows += triplet("325", "1000", "340", year=str(year), province="Hatay")
    rows += triplet("325", "1000", "325", year="2015", province="Mersin")
    rows += triplet("325", "1000", "340", year="2016", province="Mersin")
    cov = c.summary(c.evaluate(rows))["kapsam"]
    assert cov["il"]["tam_kapsanan"] == 1 and cov["il"]["yüzde_81"] == round(100 / 81, 1)
    assert cov["ürün"]["tam_kapsanan"] == 0
    assert cov["eşik"] == {"oran": 0.9, "il": 2, "ürün": 1}  # Hatay 10/11 ve buğday eşiği geçer, tam kapsama girmez
    cfg = c.rules()
    cfg["coverage"] = {**cfg["coverage"], "cell_share_min": 0.95}
    tighter = c.summary(c.evaluate(rows), cfg)["kapsam"]
    assert tighter["il"]["tam_kapsanan"] == 1 and tighter["eşik"] == {"oran": 0.95, "il": 1, "ürün": 0}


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


def jump(province, year="2008", product="wheat", name="Buğday", metric="crop_yield", unit="Kg/Dekar",
         prev="100", value="40", code="01"):
    from decimal import Decimal
    ratio = Decimal(str(value)) / Decimal(str(prev))
    return {"source": "TÜİK MEDAS", "province": province, "product_code": code, "product_name": name, "product": product,
            "year": str(year), "metric": metric, "unit": unit, "value": str(value), "status": c.JUMP, "tests": ["türetme"],
            "reason": f"yıldan yıla oran {ratio:.2f} ({prev} → {value}); izin aralığı 0.5–2.0",
            "key": f"TÜİK MEDAS|{province}|{code}|{year}|{metric}|{unit}"}


PROVINCES = ["Adana", "Ankara", "Antalya", "Aydın", "Balıkesir", "Bursa", "Denizli", "Edirne", "Erzurum", "Eskişehir",
             "Gaziantep", "Hatay"]


def test_widespread_jump_is_one_line_without_an_event_name():
    rows = [jump(p) for p in PROVINCES]
    grouped = c.group_jumps(rows)
    assert grouped["jumps"] == 12 and grouped["groups"] == 1 and grouped["individual"] == []
    group = grouped["widespread"][0]
    assert group["province_count"] == 12 and group["direction"] == "düşüş" and f"{group['median']:.2f}" == "0.40"
    assert group["examples"] == ["Adana", "Ankara", "Antalya"] and group["row_count"] == 12
    named = [jump(p, product="barley", name="Arpa (Diğer)" if i % 2 == 0 else "Arpa (Biralık)") for i, p in enumerate(PROVINCES)]
    named_body, _ = c.render(named)
    assert "Arpa (Diğer)" in named_body and "Arpa (Biralık)" in named_body and "(barley)" in named_body
    body, needed = c.render(rows)
    assert needed and "aynı yıl 12 ilde" in body and "oran 0.40" in body and "Buğday (wheat)" in body
    assert "verim (crop_yield)" in body and "düşüş" in body and f"`doğru: grup:{group['id']}`" in body
    assert "Hatay" not in body and "kurak" not in body.lower()
    assert "`doğru: <anahtar>`" in body and "doğru: grup:<kimlik>" in body
    report = c.render_report(rows)
    assert "Hatay" in report and all(row["key"] in report for row in rows)
    assert sum(g["row_count"] for g in grouped["widespread"] + grouped["individual"]) == grouped["jumps"]


def test_below_threshold_stays_province_product_summary():
    rows = [jump(p) for p in PROVINCES[:9]]
    grouped = c.group_jumps(rows)
    assert grouped["widespread"] == [] and grouped["groups"] == 9 and all(g["year_count"] == 1 for g in grouped["individual"])
    # Eşik config'de yoksa da varsayılan 10'dur
    assert c.group_jumps([jump(f"P{i:02d}") for i in range(10)], {"jump": {}})["groups"] == 1
    assert c.rules()["jump"]["group_min_provinces"] == 10


def test_direction_splits_and_province_median_is_not_row_median():
    downs = [jump(p, value="40") for p in PROVINCES]
    ups = [jump(p, value="400") for p in PROVINCES[:3]]  # oran 4.00, artış
    grouped = c.group_jumps(downs + ups)
    assert len(grouped["widespread"]) == 1 and grouped["widespread"][0]["direction"] == "düşüş"
    assert grouped["widespread"][0]["province_count"] == 12 and len(grouped["individual"]) == 3
    cfg = {"jump": {"group_min_provinces": 2, "example_provinces": 2}}
    rows = [jump("Adana", value="20"), jump("Adana", value="40", code="02"), jump("Bursa", value="80")]
    group = c.group_jumps(rows, cfg)["widespread"][0]
    assert group["province_count"] == 2 and group["row_count"] == 3 and f"{group['median']:.2f}" == "0.55"
    body, _ = c.render(downs + ups)
    assert "aynı yıl 12 ilde" in body and "aynı yıl 3 ilde" not in body and "düşüş" in body


def test_individual_summary_counts_years_and_largest_deviation():
    rows = [jump("Adana", year="2019", value="40"), jump("Adana", year="2021", value="20"),
            jump("Adana", year="2021", value="50", metric="crop_production", unit="Ton", code="09")]
    group = c.group_jumps(rows)["individual"][0]
    assert group["year_count"] == 2 and group["extreme"].startswith("2021") and "oran 0.20" in group["extreme"]
    bare = jump("Mersin")
    bare["reason"] = "metin yok"
    assert c.group_jumps([bare])["individual"][0]["extreme"] == "oran okunamadı"
    # Aynı il, ürün, yıl ve oranda iki satır: karşılaştırma satır sözlüğüne düşmez
    tied = c.group_jumps([jump("Adana", code="01"), jump("Adana", code="02")])["individual"][0]
    assert tied["row_count"] == 2 and "oran 0.40" in tied["extreme"]
    flat = jump("Mersin", value="100")  # oran 1.00: yaygın sayıma girmez
    many = [jump(f"P{i:02d}") for i in range(10)] + [flat]
    grouped = c.group_jumps(many, {"jump": {}})
    assert grouped["widespread"][0]["row_count"] == 10
    assert any(g["extreme"] == "oran okunamadı" for g in grouped["individual"])


def test_turkey_row_does_not_count_as_a_province():
    rows = [jump(p) for p in PROVINCES[:9]] + [jump("Türkiye")]
    assert c.group_jumps(rows)["widespread"] == []
    rows = [jump(p) for p in PROVINCES[:10]] + [jump("Türkiye")]
    group = c.group_jumps(rows)["widespread"][0]
    assert group["province_count"] == 10 and "Türkiye" not in group["provinces"]


def test_group_decision_expands_to_member_keys_and_row_key_stays():
    rows = [jump(p) for p in PROVINCES]
    grouped = c.group_jumps(rows)
    gid = grouped["widespread"][0]["id"]
    opened = c.parse_decision(f"doğru: grup:{gid}", grouped["index"])
    assert opened["verdict"] == "doğru" and opened["keys"] == grouped["widespread"][0]["keys"]
    one = opened["keys"][0]
    assert c.parse_decision(f"doğru: {one}", grouped["index"])["keys"] == [one]
    single = c.parse_decision(f"hatalı: `{one}` birim şüphesi", grouped["index"])
    assert single["keys"] == [one] and single["reason"] == "birim şüphesi" and single["verdict"] == "hatalı"
    assert c.parse_decision("doğru: grup:yok-boyle-grup", grouped["index"])["keys"] == []
    assert c.parse_decision("olur", grouped["index"]) is None
    # Aynı kısa ada düşen iki ürün kimliği çakışmasın
    twin = [jump(p, product="a/b", name="Bir") for p in ("Adana", "Ankara")]
    twin += [jump(p, product="a b", name="İki") for p in ("Adana", "Ankara")]
    ids = [g["id"] for g in c.group_jumps(twin, {"jump": {"group_min_provinces": 2}})["widespread"]]
    assert len(ids) == 2 and len(set(ids)) == 2 and any(i.endswith("_2") for i in ids)


def test_issue_body_stays_under_github_limit_and_grouping_is_fast():
    import time
    rows = [jump(f"Il{p:02d}", year=2000 + year, product=f"urun{product}", name=f"Ürün {product}", code=f"c{product}")
            for product in range(20) for year in range(15) for p in range(12)]
    rows += [jump("Tek", year=2000 + i, product=f"tek{i}", name=f"Tek {i}", code=f"t{i}") for i in range(800)]
    started = time.perf_counter()
    grouped = c.group_jumps(rows)
    assert time.perf_counter() - started < 1.5
    assert grouped["jumps"] == len(rows)
    assert sum(g["row_count"] for g in grouped["widespread"] + grouped["individual"]) == grouped["jumps"]
    body, needed = c.render(rows)
    assert needed and len(body) < 65536 and len(body) <= c.GITHUB_BODY_MAX
    assert "consistency_checks" in body and "--review RAPOR.md" in body
    assert f"sıçrama işaretli {grouped['jumps']}, {grouped['groups']} grupta" in body
    short, _ = c.render(rows, body_limit=8000)
    assert len(short) <= 8000 and "Kısaltma" in short and "tam raporda" in short


def test_untested_rows_are_counted_and_coverage_stays(tmp_path):
    """test edilemedi satırı yazılmaz; sayı ve kapsam yüzdesi tam listeyle aynı kalır."""
    duckdb = pytest.importorskip("duckdb")
    rows = (triplet("325", "1000", "325", year="2020")
            + [rec("sown_area", "10", "Dekar", year="2020", province="Mersin")]
            + [rec("crop_production", "10", "Ton", year="2018", province="Hatay", code="zz")])
    full = c.evaluate(rows)
    before = c.summary(full)
    assert before["test_edilemedi"] >= 2
    path = c.consistency_file(tmp_path / "research.duckdb")
    c.write_store(path, full)
    with duckdb.connect(str(path)) as db:
        assert db.execute("SELECT count(*) FROM consistency_checks WHERE status = ?", [c.UNTESTED]).fetchone()[0] == 0
        assert db.execute("SELECT n FROM consistency_counts WHERE status = ?", [c.UNTESTED]).fetchone()[0] == before["test_edilemedi"]
        assert db.execute("SELECT count(*) FROM consistency_untested_cells").fetchone()[0] >= 1
        after = c.store_summary(db)
        body, _ = c.render(c.stored(db), after)
    assert after["test_edilemedi"] == before["test_edilemedi"]
    assert after["eşleşti_ve_tutarlı"] == before["eşleşti_ve_tutarlı"]
    assert after["sıçrama_işaretli"] == before["sıçrama_işaretli"]
    assert after["testten_kaldı"] == before["testten_kaldı"]
    assert after["il_toplamı_testi"] == before["il_toplamı_testi"]
    assert after["kapsam"] == before["kapsam"]
    assert f"test edilemedi {before['test_edilemedi']}" in body


def test_legacy_table_moves_out_and_research_file_shrinks(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    path = tmp_path / "research.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(c.DDL)
        db.execute("CREATE TABLE keep_me (id INTEGER PRIMARY KEY, note VARCHAR)")
        db.execute("INSERT INTO keep_me VALUES (1, 'durur')")
        # 4000 satır tek DuckDB ifadesiyle üretilir (#261 ile aynı). Satır satır executemany CI'da 50–94 sn sürüp
        # faulthandler_timeout=90'ı aşıyordu; zaman aşımı dökümü sırasında süreç çöküyordu (çıkış 139).
        db.execute("INSERT INTO consistency_checks SELECT 'k' || i::VARCHAR, 's', 'Adana', 'c', 'n', 'wheat', '2020', "
                   "'sown_area', 'Dekar', '1', ?, '[]', repeat('x', 120), 'sha', NULL FROM range(4000) AS rows(i)",
                   [c.UNTESTED])
        db.execute("CHECKPOINT")
    before = path.stat().st_size
    assert c.migrate_legacy(path) is True
    assert path.stat().st_size < before
    assert c.migrate_legacy(path) is False
    with duckdb.connect(str(path), read_only=True) as db:
        names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        assert "consistency_checks" not in names and db.execute("SELECT note FROM keep_me").fetchone()[0] == "durur"
    with duckdb.connect(str(c.consistency_file(path)), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM consistency_checks").fetchone()[0] == 0
        assert db.execute("SELECT n FROM consistency_counts WHERE status = ?", [c.UNTESTED]).fetchone()[0] == 4000


def test_vegetables_without_yield_are_covered_by_area_and_production():
    """Editör kararı (8 Aralık 2026): verimi yayımlanmayan sebzede alan ve üretim yeterli; tahıl üçlüsü yine gerekir."""
    tomato = dict(code="01.13.34.00.00", name="Domates (Sofralık)", product="tomato")
    rows = [rec("crop_production", "5000", "Ton", "2020", **tomato), rec("harvested_area", "1000", "Dekar", "2020", **tomato),
            rec("crop_production", "5000", "Ton", "2021", **tomato),  # alan yok → kapsanmaz
            rec("crop_production", "325", "Ton", "2020"), rec("harvested_area", "1000", "Dekar", "2020")]  # buğday, verim yok
    cov = c.summary(c.evaluate(rows))["kapsam"]
    assert cov["hücre"] == {"üretimi_olan": 3, "kapsanan": 1, "yüzde": 33.3, "alan_ve_üretimle": 1}
    assert cov["ürün_başına"] == {"buğday": 0.0, "domates": 50.0}


def test_area_production_groups_are_coverage_groups():
    cov = c.rules()["coverage"]
    assert set(cov["area_production_groups"]) <= set(cov["products"])


def _stored_path_coverage(full):
    """coverage_inputs(db) ile aynı girdi, duckdb olmadan: saklanan ayrıntı + test edilemedi hücre satırları."""
    detail = [r for r in full if r["status"] != c.UNTESTED]
    extra = [{"province": p, "product": prod, "year": y, "metric": m, "status": c.UNTESTED, "product_code": ""}
             for (p, prod, y, m) in c._untested_cells(full)]
    return c.coverage(detail + extra)


def test_stored_path_keeps_vegetable_area_and_production_coverage():
    """8 Aralık 2026: eşitleme %92,0, hedef raporu %64,7 gördü; sebze alan satırları saklanmıyordu.
    Saklanan yoldan hesaplanan kapsam bellekteki kapsamla aynı olmalı."""
    tomato = dict(code="01.13.34.00.00", name="Domates (Sofralık)", product="tomato")
    rows = ([rec("crop_production", "5000", "Ton", "2020", **tomato), rec("sown_area", "1000", "Dekar", "2020", **tomato),
             rec("crop_production", "5000", "Ton", "2021", **tomato)]
            + triplet("325", "1000", "325", year="2020"))
    full = c.evaluate(rows)
    assert _stored_path_coverage(full) == c.coverage(full)
    assert c.coverage(full)["hücre"]["alan_ve_üretimle"] == 1


def test_vegetable_coverage_survives_write_store(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    tomato = dict(code="01.13.34.00.00", name="Domates (Sofralık)", product="tomato")
    rows = [rec("crop_production", "5000", "Ton", "2020", **tomato), rec("sown_area", "1000", "Dekar", "2020", **tomato)]
    full = c.evaluate(rows)
    path = c.consistency_file(tmp_path / "research.duckdb")
    c.write_store(path, full)
    with duckdb.connect(str(path)) as db:
        assert c.coverage(c.coverage_inputs(db)) == c.coverage(full)


def _editor_comment(body, at="2026-12-08T12:00:00Z", login="mefistotales-cell", assoc="OWNER", kind="User", url=None):
    return {"body": body, "author_association": assoc, "user": {"login": login, "type": kind},
            "created_at": at, "updated_at": at,
            "html_url": url or "https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/issues/170#issuecomment-1"}


def test_editor_gate_matches_draft_feedback_and_only_the_owner_counts():
    from app.comparison.editor_feedback import TRUSTED
    assert c.EDITOR_TRUSTED == TRUSTED and c.EDITOR_LOGIN == "mefistotales-cell" and c.REVIEW_ISSUE == 170
    assert c.comment_authorized(_editor_comment("doğru: k"))
    assert not c.comment_authorized(_editor_comment("doğru: k", login="baska"))
    assert not c.comment_authorized(_editor_comment("doğru: k", assoc="NONE"))
    assert not c.comment_authorized(_editor_comment("doğru: k", kind="Bot"))


def test_decisions_expand_groups_and_later_comment_wins():
    index = {"gid": ["k1", "k2"]}
    comments = [
        _editor_comment("doğru: grup:gid", at="2026-12-08T10:00:00Z", url="https://example.test/c3"),
        _editor_comment("hatalı: `k1` birim şüphesi", at="2026-12-08T11:00:00Z", url="https://example.test/c2"),
        _editor_comment("doğru: grup:yok", at="2026-12-08T13:00:00Z"),
        _editor_comment("doğru: gizli", login="yabanci", assoc="NONE"),
        _editor_comment("konu dışı"),
    ]
    rows = c.decisions_from_comments(comments, index)
    by = {r["key"]: r for r in rows}
    assert set(by) == {"k1", "k2"}
    assert by["k1"]["verdict"] == "hatalı" and by["k1"]["reason"] == "birim şüphesi"
    assert by["k1"]["comment_url"] == "https://example.test/c2" and by["k1"]["author"] == "mefistotales-cell"
    assert by["k2"]["verdict"] == "doğru" and by["k2"]["comment_url"] == "https://example.test/c3"
    again = c.decisions_from_comments(comments, index)
    assert again == rows


def test_empty_decisions_leave_metrics_unchanged_and_verdicts_move_counts():
    base = c.evaluate(triplet("325", "1000", "340"))
    assert c.summary(base) == c.summary(c.apply_decisions(base, []))
    assert "editör_doğru" not in c.summary(base) and c.summary(base)["testten_kaldı"] == 3
    dogru = c.apply_decisions([dict(r) for r in base],
                              [{"key": r["key"], "verdict": "doğru", "reason": ""} for r in base])
    sd = c.summary(dogru)
    assert sd["eşleşti_ve_tutarlı"] == 3 and sd["testten_kaldı"] == 0 and sd["editör_doğru"] == 3
    assert sd["kapsam"]["hücre"]["kapsanan"] == 1
    hatali = c.apply_decisions([dict(r) for r in base],
                               [{"key": r["key"], "verdict": "hatalı", "reason": "birim"} for r in base])
    sh = c.summary(hatali)
    assert sh["eşleşti_ve_tutarlı"] == 0 and sh["testten_kaldı"] == 0 and sh["sıçrama_işaretli"] == 0
    assert sh["editör_hatalı"] == 3 and sh["kapsam"]["hücre"] == {"üretimi_olan": 1, "kapsanan": 0, "yüzde": 0.0, "alan_ve_üretimle": 0}
    body, needed = c.render(hatali, sh)
    assert needed and "Editör hatalı saydı" in body and "birim" in body
    body_ok, needed_ok = c.render(dogru, sd)
    assert needed_ok is False and "Editör kararı" in body_ok


def test_decisions_table_is_idempotent_and_absent_when_empty(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    path = tmp_path / "research.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE keep_me (id INTEGER)")
        db.execute("CHECKPOINT")
    before = path.stat().st_size
    assert c.save_decisions(path, []) == 0
    with duckdb.connect(str(path), read_only=True) as db:
        assert "decisions" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    assert path.stat().st_size == before
    row = {"key": "TÜİK MEDAS|Adana|01|2023|crop_yield|Kg/Dekar", "verdict": "doğru", "reason": "",
           "comment_url": "https://example.test/c", "author": "mefistotales-cell", "decided_at": "2026-12-08 12:00:00"}
    assert c.save_decisions(path, [row]) == 1
    assert c.save_decisions(path, [row]) == 1
    assert c.save_decisions(path, [dict(row, verdict="hatalı", reason="birim şüphesi", decided_at="2026-12-08 13:00:00")]) == 1
    loaded = c.load_decisions(path)
    assert len(loaded) == 1 and loaded[0]["verdict"] == "hatalı" and loaded[0]["reason"] == "birim şüphesi"
    assert loaded[0]["author"] == "mefistotales-cell" and "example.test/c" in loaded[0]["comment_url"]
    assert path.stat().st_size < 90_000_000 and path.stat().st_size - before < 1_000_000


def test_sync_decisions_only_gets_and_run_applies_them(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.official_tables import MEDAS_DDL
    path = tmp_path / "research.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(MEDAS_DDL)
        for r in triplet("325", "1000", "340"):
            db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       [r["source"], "g", r["metric"], "m", r["unit"], r["product_code"], r["product_name"], r["product"],
                        r["province"], "1", r["year"], r["value"], "abc"])
    calls = []
    key = "TÜİK MEDAS|Adana|01.11.12.00.00|2023|crop_yield|Kg/Dekar"

    class Api:
        def request(self, method, path, payload=None):
            calls.append(method)
            assert payload is None
            if path == "/issues/170":
                return {"title": c.TITLE, "labels": [{"name": c.LABEL}]}
            if path.startswith("/issues/170/comments"):
                return [_editor_comment(f"doğru: {key}")]
            raise AssertionError(path)

    assert c.sync_decisions(path, Api())[0]["key"] == key
    assert set(calls) == {"GET"}
    # Eşleşmeyen issue tabloyu silmez
    class Other:
        def request(self, method, path, payload=None):
            return {"title": "başka", "labels": []}
    assert c.sync_decisions(path, Other(), issue_number=170) == []
    assert c.load_decisions(path)[0]["verdict"] == "doğru"
    results, s = c.run(path)
    got = {r["metric"]: r["status"] for r in results}
    assert got["crop_yield"] == c.OK and got["crop_production"] == c.FAILED
    assert s["editör_doğru"] == 1 and s["eşleşti_ve_tutarlı"] == 1 and s["testten_kaldı"] == 2


def _medas_archive(path, rows):
    import duckdb
    from app.official_tables import MEDAS_DDL
    with duckdb.connect(str(path)) as db:
        db.execute(MEDAS_DDL)
        codes = {}
        for r in rows:
            code = codes.setdefault(r["province"], str(len(codes) + 1))
            db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       [r["source"], "g", r["metric"], "m", r["unit"], r["product_code"], r["product_name"], r["product"],
                        r["province"], code, r["year"], r["value"], "abc"])
        db.execute("CHECKPOINT")
    return path


def _decision(key, verdict, reason=""):
    return {"key": key, "verdict": verdict, "reason": reason, "comment_url": "https://example.test/c",
            "author": "mefistotales-cell", "decided_at": "2026-12-08 12:00:00"}


def test_decisions_applied_before_write_store_sync_and_target_report_show_same_count(tmp_path):
    """Yorum (PR #183): kararlar write_store'dan önce uygulanır; eşitlemedeki CONSISTENCY özeti ile
    consistency.duckdb'den okunan hedef raporu aynı karar uygulanmış listeyi, aynı sayıyı görür.
    Sebze kuralında alan satırına ret kararı verilen hücre iki yolda da kapsanmaz."""
    duckdb = pytest.importorskip("duckdb")
    tomato = dict(code="01.13.34.00.00", name="Domates (Sofralık)", product="tomato")
    rows = (triplet("325", "1000", "340", year="2020")  # buğday: türetmeden kalır, editör doğru der
            + [rec("crop_production", "5000", "Ton", "2020", **tomato),  # Adana domates: alana ret
               rec("sown_area", "1000", "Dekar", "2020", **tomato),
               rec("crop_production", "4000", "Ton", "2020", province="Mersin", **tomato),  # Mersin domates: kararsız
               rec("sown_area", "900", "Dekar", "2020", province="Mersin", **tomato)])
    path = _medas_archive(tmp_path / "research.duckdb", rows)
    plain = c.evaluate([dict(r) for r in rows])
    wheat_keys = [r["key"] for r in plain if r["product"] == "wheat"]
    bad_area = next(r["key"] for r in plain if r["product"] == "tomato" and r["province"] == "Adana"
                    and r["metric"] == "sown_area")
    assert c.coverage(plain)["hücre"]["kapsanan"] == 2  # karar yokken: iki domates hücresi, buğday değil
    c.save_decisions(path, [_decision(k, "doğru") for k in wheat_keys] + [_decision(bad_area, "hatalı", "alan şüphesi")])

    results, s = c.run(path)
    assert s["kapsam"]["hücre"] == {"üretimi_olan": 3, "kapsanan": 2, "yüzde": 66.7, "alan_ve_üretimle": 1}
    assert s["editör_doğru"] == 3 and s["editör_hatalı"] == 1
    with duckdb.connect(str(c.consistency_file(path)), read_only=True) as db:
        assert c.coverage(c.coverage_inputs(db)) == s["kapsam"] == c.coverage(results)
        assert c.store_summary(db) == s
    saved, _rows = c.read_saved(archive=path)  # hedef raporunun (target_progress) okuduğu yol
    assert saved["kapsam"]["hücre"]["kapsanan"] == s["kapsam"]["hücre"]["kapsanan"] == 2
    assert saved["toplam"] == s["toplam"] == len(results)


def test_group_decision_survives_the_next_sync_after_run(tmp_path):
    """Grup kimliği karar uygulanmamış sıçramalardan kurulur; run sonrası ikinci okuma grubu düşürmez."""
    pytest.importorskip("duckdb")
    rows = []
    for i in range(12):
        prov = f"İl{i:02d}"
        rows += triplet("100", "1000", "100", year="2022", province=prov)
        rows += triplet("1000", "1000", "1000", year="2023", province=prov)
    path = _medas_archive(tmp_path / "research.duckdb", rows)
    index = c.group_jumps(c.evaluate([dict(r) for r in rows]))["index"]
    gid = next(g for g, keys in index.items() if len(keys) >= 10)

    class Api:
        def request(self, method, path_, payload=None):
            if path_ == "/issues/170":
                return {"title": c.TITLE, "labels": [{"name": c.LABEL}]}
            return [_editor_comment(f"doğru: grup:{gid}")]

    first = c.sync_decisions(path, Api())
    assert len(first) == len(index[gid])
    _results, s1 = c.run(path)
    assert c.sync_decisions(path, Api()) == first
    _results, s2 = c.run(path)
    assert s1 == s2 and s1["editör_doğru"] == len(index[gid])


def test_area_order_makes_sown_area_testable_and_flags_harvested_above_sown():
    """9 Aralık 2026: ekilen alan hiçbir teste girmiyordu; hasat edilen alan ekilen alanı aşamaz."""
    rows = [rec("sown_area", "1200", "Dekar", "2020"), rec("harvested_area", "1000", "Dekar", "2020"),
            rec("sown_area", "900", "Dekar", "2021"), rec("harvested_area", "1000", "Dekar", "2021"),
            rec("sown_area", "800", "Dekar", "2022")]  # hasat alanı yok → test edilemedi
    out = {(r["year"], r["metric"]): r for r in c.evaluate(rows)}
    assert out[("2020", "sown_area")]["status"] == c.OK and "alan sırası" in out[("2020", "sown_area")]["tests"]
    assert out[("2020", "harvested_area")]["status"] == c.OK
    assert out[("2021", "sown_area")]["status"] == c.FAILED
    assert out[("2021", "harvested_area")]["reason"].startswith("alan sırası: hasat edilen alan 1000 > ekilen alan 900")
    assert out[("2022", "sown_area")]["status"] == c.UNTESTED
    assert c.summary(list(out.values()))["kalma_nedenleri"] == {"alan sırası": 2}


def test_untested_reasons_explain_the_untested_count_in_both_paths(tmp_path):
    tomato = dict(code="01.13.34.00.00", name="Domates (Sofralık)", product="tomato")
    apple = dict(code="01.24.10.00.01", name="Elma", product="apple")
    rows = [rec("sown_area", "800", "Dekar", "2022"),
            rec("crop_production", "5000", "Ton", "2020", **tomato),
            rec("non_bearing_trees", "40", "Adet Sayısı", "2020", **apple),
            rec("crop_production", "325", "Ton", "2012"),
            rec("crop_production", "325", "Ton", "2020", code="01.11.99.00.00", name="Kapsam dışı", product="other")]
    full = c.evaluate(rows)
    s = c.summary(full)
    assert s["test_edilemedi_nedenleri"] == {"meyve vermeyen ağaç": 1, "ekilen alan": 1, "sebze": 1,
                                             "kapsam dışı ürün": 1, "kapsam dışı yıl": 1}
    assert sum(s["test_edilemedi_nedenleri"].values()) == s["test_edilemedi"]
    duckdb = pytest.importorskip("duckdb")
    path = c.consistency_file(tmp_path / "research.duckdb")
    c.write_store(path, full)
    with duckdb.connect(str(path)) as db:
        assert c.store_summary(db)["test_edilemedi_nedenleri"] == s["test_edilemedi_nedenleri"]
