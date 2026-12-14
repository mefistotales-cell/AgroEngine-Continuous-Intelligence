"""AgroEngine hesabı: kaynaklı fiyat × kaynaklı miktar, kaynaklı dönüşümler, endeksleme, aralık, kısmi toplam, hata vermeyen motor, resmî değil etiketi."""
import json
from pathlib import Path
import pytest
from app import agroengine_hesap as ah

ROOT = Path(__file__).resolve().parents[1]
DATA = ah.load()
PRICES = ah.load_prices()
CONV = ah.load_conversions()
SRC = {"id": "test-kaynak", "url": "https://example.org/x", "title": "T", "publisher": "Y", "published": "2026-01-01",
       "province": "Adana", "crop": "pamuk", "crop_key": "cotton"}


def entry(i, comp, vt, unit, source="test-kaynak", period="2026"):
    return {"id": i, "source": source, "component": comp, "key": "kira:tarla" if comp == "kira" else f"{comp}:x", "item": comp, "value": float(vt.replace(",", ".")), "value_text": vt, "unit": unit,
            "period": period, "quote": f"{comp} {vt} {unit}", "note": None, "province": "Adana", "crop": "pamuk", "region": "Adana", "year": 2026, "document": source}


def synthetic():
    data = json.loads(json.dumps(DATA))
    data["sources"] = [dict(SRC)]
    data["quantities"], data["prices"] = [], []
    return data





def test_prices_have_source_date_region_unit_and_quote():
    docs = {d["id"]: d for d in PRICES["documents"]}
    assert len(PRICES["prices"]) == 470  # 25 + 21 dekar bedeli (10 Aralık) + 14 EPDK motorin + 410 TÜİK il ücreti (11 Aralık)
    for p in PRICES["prices"]:
        d = docs[p["document"]]
        assert d["url"].startswith("https://") and d["publisher"] and d["published"] and d["official"] is False
        assert p["region"] and p["date"] and p["year"] and p["unit"] and p["quote"] and p["official"] is False
        assert p["value_text"] in p["quote"]
    # basın aktarımı etiketli (TÜİK ücret istatistiği basından)
    assert docs["tuik-ucret-2021-gazette"]["press_report"] is True


def test_known_price_values():
    byid = {p["id"]: p for p in PRICES["prices"]}
    assert byid["tzob-2021-11:01"]["value"] == 11400 and byid["tzob-2021-11:01"]["unit"] == "TL/ton"
    assert byid["tzob-2021-11:02"]["value"] == 12450
    assert (byid["tzob-2022-01:03"]["value"], byid["tzob-2022-01:04"]["value"]) == (6.68, 11.56)
    assert byid["tzob-2022-01:05"]["value"] == 86 and byid["tzob-2022-01:05"]["unit"] == "kuruş/kWh"
    wages = {(p["region"], p["year"], p["key"]): p["value"] for p in PRICES["prices"] if p["document"] == "tuik-ucret-2021-gazette"}
    assert wages[("Adana", 2021, "işçilik:gün_erkek")] == 113 and wages[("Mersin", 2021, "işçilik:gün_kadın")] == 96
    assert wages[("Hatay", 2021, "işçilik:gün_kadın")] == 75


def test_price_years_helper():
    assert ah.years("2020-2021") == {2020, 2021} and ah.years("2016") == {2016}
    assert ah.years("belirtilmedi (Sağlam 2000)") is None



def test_every_quantity_has_source_quote_and_unit():
    src = {s["id"]: s for s in DATA["sources"]}
    for q in DATA["quantities"]:
        assert ah.has_source(q, src), q["id"]
        ah.per_da(q)


def test_hectare_converted_to_decare_by_definition():
    q = next(q for q in DATA["quantities"] if q["unit"] == "lt/ha")
    assert ah.per_da(q) == (pytest.approx(q["value"] / 10), "lt")



def test_incomplete_case_flagged_by_problems():
    data = json.loads(json.dumps(DATA))
    data["cases"] = [{"province": "Adana", "crop": "pamuk"}]
    assert any("tamamlanmamış" in e for e in ah.problems(data))


def test_not_wired_to_province_coverage():
    assert ah.COUNTS_TOWARD_PROVINCE_COVERAGE is False
    text = (ROOT / "app" / "agroengine_hesap.py").read_text(encoding="utf-8")
    assert "duckdb" not in text and "import app.target_progress" not in text and "from app.cost_discovery" not in text


SPEC = {"gübre": ("30", "TL/kg", "20", "kg/da"), "mazot": ("2", "TL/lt", "5", "lt/da"), "ilaç": ("10", "TL/lt", "1", "lt/da"),
        "tohum": ("4", "TL/kg", "2", "kg/da"), "işçilik": ("5", "TL/saat", "3", "saat/da"), "sulama": ("7", "TL/defa", "3", "defa/da"),
        "kira": ("100", "TL/da", "1", "da/da")}


def full(period="2026", skip=(), **over):
    data = synthetic()
    for n, (comp, (pv, pu, qv, qu)) in enumerate(SPEC.items()):
        if comp not in skip:
            data["prices"].append(entry(f"p{n}", comp, pv, pu))
        data["quantities"].append(entry(f"q{n}", comp, qv, qu, period=period))
    return data


def calc(data, **kw):
    return ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=kw.pop("conversions", {}), **kw)


def gap(r, comp):
    return next(g for g in r["gaps"] if g["component"] == comp)["reasons"]


def test_repository_configs_are_clean():
    assert ah.problems(DATA) == [] and ah.price_problems(PRICES) == [] and ah.conversion_problems(CONV) == []
    assert DATA["label"] == "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)" == ah.LABEL
    assert DATA["publish_enabled"] is False and CONV["publish_enabled"] is False
    assert [c["id"] for c in DATA["components"]] == list(ah.COMPONENTS)


def test_conversion_entries_have_source_quote_and_date():
    src = {s["id"]: s for s in CONV["sources"]}
    for coll in ("fertilizers", "unit_conversions", "index_steps"):
        for e in CONV[coll]:
            assert ah.has_source(e, src), e["id"]
            assert src[e["source"]]["url"].startswith("https://") and src[e["source"]]["published"]
    assert all(s["official"] is False for s in CONV["sources"])
    assert CONV["irrigation"]["kwh_per_watering"] is None  # kaynaksız sulama dönüşümü uydurulmadı


def test_complete_synthetic_case_sums_price_times_quantity():
    r = calc(full())
    assert r["gaps"] == [] and r["complete"] is True
    assert r["total"] == pytest.approx(30 * 20 + 2 * 5 + 10 * 1 + 4 * 2 + 5 * 3 + 7 * 3 + 100 * 1)
    assert r["total_range"] == [r["total"], r["total"]]
    assert r["label"] == "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)" and r["counts_toward_province_coverage"] is False and r["official"] is False


def test_missing_price_gives_gap_and_partial_total_only():
    r = calc(full(skip=("ilaç",)))
    assert r["total"] is None and r["total_range"] is None and r["complete"] is False
    assert any("fiyat yok" in x for x in gap(r, "ilaç"))
    assert r["partial_total_range"][0] == pytest.approx(30 * 20 + 2 * 5 + 4 * 2 + 5 * 3 + 7 * 3 + 100)


def test_wrong_unit_gives_gap_not_exception():
    data = full()
    data["prices"][1]["unit"] = "TL/kg"  # mazot fiyatı kg, miktar lt
    r = calc(data)
    assert r["complete"] is False and any("birim uyumsuz" in x for x in gap(r, "mazot"))
    data = full()
    data["prices"][1]["unit"] = "USD/lt"
    assert any("geçersiz fiyat" in i["reason"] for i in calc(data)["issues"])


def test_no_index_for_year_gives_gap():
    data = full(period="2016")
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions={}, indexing=True)  # fiyat yılı 2026, miktar 2016, endeks yok
    assert r["complete"] is False
    assert any("dönem uyuşmuyor" in x and "Tarım-GFE değişimi yok" in x for x in gap(r, "mazot"))
    assert r["components"] == {} or "mazot" not in r["components"]


def test_index_adjusts_price_and_keeps_original():
    conv = {"index_steps": [{"group": "genel", "from_year": 2021, "to_year": 2026, "change_pct": 100.0}], "component_index_group": {}}
    data = full(period="2026")
    for p in data["prices"]:
        p["year"] = 2021
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=conv, indexing=True)
    assert r["complete"] is True and r["total"] == pytest.approx((30 * 20 + 2 * 5 + 10 + 8 + 15 + 21) * 2 + 100)  # kira: dönemsiz, endekslenmez
    cand = r["components"]["mazot"]["lines"][0]["candidates"][0]
    assert cand["adjusted"] is True and "türetilmiş / tahmin" in cand["labels"] and cand["orig"]["year"] == 2021 and cand["orig"]["low"] == pytest.approx(2.0)


def test_index_can_be_applied_backwards():
    conv = {"index_steps": [{"group": "genel", "from_year": 2020, "to_year": 2021, "change_pct": 100.0}]}
    ratio, why = ah._index_ratio("gübre", 2021, 2020, conv)
    assert ratio == pytest.approx(0.5) and "genel" in why
    assert ah._index_ratio("genel", 2021, 2019, conv)[0] is None


def test_sub_index_preferred_over_general():
    conv = {"index_steps": [{"group": "genel", "from_year": 2020, "to_year": 2021, "change_pct": 10.0},
                            {"group": "gübre", "from_year": 2020, "to_year": 2021, "change_pct": 100.0}]}
    assert ah._index_ratio("gübre", 2020, 2021, conv)[0] == pytest.approx(2.0)
    assert ah._index_ratio("mazot", 2020, 2021, conv)[0] == pytest.approx(1.1)  # alt endeks yok → genel
    assert ah._index_ratio("genel", 2020, 2021, conv)[0] == pytest.approx(1.1)


def test_two_candidate_prices_give_range_not_silent_pick():
    data = full()
    other = entry("p-alt", "mazot", "3", "TL/lt")
    data["prices"].append(other)
    r = calc(data)
    z = r["components"]["mazot"]
    assert z["low"] == pytest.approx(2 * 5) and z["high"] == pytest.approx(3 * 5)
    assert z["lines"][0]["multiple_candidates"] is True
    assert r["total"] is None and r["complete"] is True and r["total_range"][1] - r["total_range"][0] == pytest.approx(5)


def test_empty_and_garbage_inputs_never_raise():
    for data in (None, {}, [], "x", 5, {"sources": "x", "quantities": 3, "prices": None}):
        r = ah.calculate(data, "Adana", "pamuk", prices=[], conversions={})
        assert r["complete"] is False and r["total"] is None and len(r["gaps"]) == 7 and r["label"] == ah.LABEL
    assert ah.calculate(DATA, None, None)["gaps"]
    assert ah.calculate(DATA, "", "pamuk")["complete"] is False
    assert ah.calculate(DATA, "Adana", "pamuk", prices=["x", None, {"id": 3}, {"value": "a"}], conversions=[1])["complete"] is False
    assert ah.problems({}) == ["yapılandırma boş ya da okunamadı"]
    assert ah.price_problems(None) and ah.conversion_problems([])
    assert ah.gap_report(None, ["Adana"], ["cotton"])["cotton"]["Adana"]["complete"] is False
    assert ah.load(ROOT / "yok.json") == {} and ah.load_conversions(ROOT / "yok.json") == {}


def test_zero_negative_nan_and_bad_values_are_rejected_not_divided():
    for bad in (0, -3, float("nan"), float("inf"), True, "5", None):
        data = full()
        data["prices"][0]["value"] = bad
        r = calc(data)
        assert r["complete"] is False
        data = full()
        data["quantities"][0]["value"] = bad
        assert "gübre" not in calc(data)["components"]
    conv = {"unit_conversions": [{"id": "x", "from_per": "gün", "to_per": "saat", "divide_by": 0}]}
    assert ah._per_factor("gün", "saat", conv) is None
    assert ah.per_da({"value": 3, "unit": "lt/dönüm"}) is None


def test_fertilizer_nutrient_prices_from_commercial_prices():
    conv = {"fertilizers": [{"id": "üre", "n_pct": 46.0, "p2o5_pct": 0.0, "k2o_pct": 0.0}, {"id": "DAP", "n_pct": 18.0, "p2o5_pct": 46.0, "k2o_pct": 0.0}]}
    data = synthetic()
    data["quantities"] += [entry("qn", "gübre", "18", "kg saf besin/da", period="2021"), entry("qp", "gübre", "10", "kg saf besin/da", period="2021")]
    data["quantities"][0]["key"], data["quantities"][1]["key"] = "gübre:saf_azot", "gübre:saf_fosfor"
    for pid, k, v in (("a", "gübre:üre", "12450"), ("b", "gübre:DAP", "11400")):
        pr = entry(pid, "gübre", v, "TL/ton", period="2021")
        pr["key"], pr["year"] = k, 2021
        data["prices"].append(pr)
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=conv)
    g = r["components"]["gübre"]
    n_cost = 12.45 / 0.46
    p_high = 11.4 / 0.46
    p_low = (11.4 - 0.18 * n_cost) / 0.46
    assert g["low"] == pytest.approx(18 * n_cost + 10 * p_low) and g["high"] == pytest.approx(18 * n_cost + 10 * p_high)
    assert all("türetilmiş / tahmin" in m["labels"] for ln in g["lines"] for m in ln["candidates"])


def test_real_adana_pamuk_gubre_and_rent_range_from_repository_data():
    r = ah.calculate(DATA, "Adana", "pamuk")
    assert r["error"] is None and r["complete"] is False and r["total"] is None
    n, p_high = 12450 / 1000 / 0.46, 11400 / 1000 / 0.46
    p_low = (11.4 - 0.18 * n) / 0.46
    g = r["components"]["gübre"]
    assert g["low"] == pytest.approx(18 * n + 10 * p_low) and g["high"] == pytest.approx(18 * n + 10 * p_high)
    k = r["components"]["kira"]
    assert (k["low"], k["high"]) == (800.0, 1000.0)
    assert r["partial_total_range"] == [pytest.approx(g["low"] + 800 + 42.5 + 150), pytest.approx(g["high"] + 1000 + 68 + 199)]  # + kaynaklı dekar bedeli: tohum ve ilaç
    assert {x["component"] for x in r["gaps"]} == {"mazot", "işçilik", "sulama"}
    assert all(x["reasons"] for x in r["gaps"])


def test_labour_hours_use_day_conversion_alias_when_period_known():
    data = synthetic()
    q = entry("q", "işçilik", "40", "saat/da", period="2021")
    q["key"] = "işçilik:saat"
    data["quantities"].append(q)
    for pid, k, v in (("e", "işçilik:gün_erkek", "160"), ("k", "işçilik:gün_kadın", "80")):
        pr = entry(pid, "işçilik", v, "TL/gün", period="2021")
        pr["key"], pr["year"] = k, 2021
        data["prices"].append(pr)
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=CONV)
    w = r["components"]["işçilik"]
    assert (w["low"], w["high"]) == (pytest.approx(40 * 80 / 8), pytest.approx(40 * 160 / 8))
    # gün→saat dönüşümü yoksa aynı veri birim uyuşmazlığı olarak raporlanır
    r2 = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions={"key_aliases": CONV["key_aliases"]})
    assert any("birim uyumsuz" in x for x in gap(r2, "işçilik"))


def test_real_labour_quantity_without_period_is_gap_with_reason():
    r = ah.calculate(DATA, "Adana", "pamuk")
    assert any("dönemi belirsiz" in x for x in gap(r, "işçilik"))


def test_other_province_price_is_not_used():
    data = full()
    data["prices"][0]["region"] = "Mersin"
    assert any("bölge uyumsuz" in x for x in gap(calc(data), "gübre"))
    data["prices"][0]["region"] = "Türkiye geneli"
    r = calc(data)
    assert r["complete"] is True and any("bölge" in n for n in r["components"]["gübre"]["lines"][0]["candidates"][0]["notes"])


def test_generic_for_all_23_crops_and_any_province_from_config():
    keys = ah.crop_keys()
    # 23 ürünle başladı; V7 ürünleri AGROVOC kavram dosyası yeniden üretilince eklenir (motor geneldir, sabit liste yok)
    assert len(keys) >= 23 and "cotton" in keys and "honey" in keys
    rep = ah.gap_report(DATA)
    assert set(rep) == set(keys)
    provs = {s["province"] for s in DATA["sources"] if s.get("province")}
    for k in keys:
        assert set(rep[k]) == provs
        for pv, cell in rep[k].items():
            assert cell["complete"] is False and (cell["gaps"] or cell["partial_total_range"])
    # ürün anahtarı ya da adıyla aynı hesap
    assert list(ah.calculate(DATA, "Adana", "cotton")["components"]) == list(ah.calculate(DATA, "Adana", "pamuk")["components"])
    # yapılandırmadaki herhangi bir il ve ürün (kodda sabit yok)
    data = full()
    data["sources"][0].update(province="Konya", crop="buğday", crop_key="wheat")
    for p in data["prices"]:
        p["region"] = "Konya"
        p.pop("crop", None)  # ürün yazılı olmayan fiyat her ürüne uygulanır
    r = ah.calculate(data, "Konya", "wheat", prices=data["prices"], conversions={})
    assert r["complete"] is True


def test_cli_check_calculate_and_gaps(capsys):
    assert ah.main(["check"]) == 0
    assert ah.main(["calculate", "--province", "Adana", "--crop", "pamuk"]) == 0
    assert json.loads(capsys.readouterr().out.split("temiz\n", 1)[1])["label"] == ah.LABEL
    assert ah.main(["gaps", "--province", "Adana"]) == 0
    assert ah.main([]) == 2


def test_indexing_is_off_by_default_and_only_opt_in():
    assert ah.INDEXING_DEFAULT is False and ah.load_conversions()["indexing_enabled"] is False
    conv = {"index_steps": [{"group": "genel", "from_year": 2021, "to_year": 2026, "change_pct": 100.0}], "component_index_group": {}}
    data = full(period="2026")
    for p in data["prices"]:
        p["year"] = 2021
    r = calc(data, conversions=conv)
    assert r["indexing_enabled"] is False and r["contains_indexed_estimates"] is False
    assert all("mazot" not in r["components"] for _ in [0]) and any("endeksleme kapalı" in x for x in gap(r, "mazot"))
    # yapılandırmadaki anahtar ve açık argüman: yalnız True açar
    assert ah.indexing_enabled({"indexing_enabled": True}) is True and ah.indexing_enabled({"indexing_enabled": "true"}) is False
    assert ah.indexing_enabled(conv, False) is False and ah.indexing_enabled(conv, "yes") is False


def test_enabled_indexing_is_labeled_estimate_separately():
    conv = {"index_steps": [{"group": "genel", "from_year": 2021, "to_year": 2026, "change_pct": 100.0}], "component_index_group": {}}
    data = full(period="2026")
    for p in data["prices"]:
        p["year"] = 2021
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=conv, indexing=True)
    assert r["indexing_enabled"] is True and r["contains_indexed_estimates"] is True
    cand = r["components"]["mazot"]["lines"][0]["candidates"][0]
    assert "türetilmiş / tahmin" in cand["labels"] and "endekslenmiş" not in cand["labels"]


def test_every_result_has_internal_label_formula_sources_and_no_publish():
    for r in (ah.calculate(DATA, "Adana", "pamuk"), ah.calculate(None, None, None), ah.calculate([], 1, {}), calc(full())):
        assert r["label"] == "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)"
        assert r["formula"].startswith("dekar başına maliyet = Σ")
        assert isinstance(r["sources"], list)
        assert r["internal_only"] is True and r["publish_enabled"] is False and r["site_visible"] is False
        assert r["official"] is False and r["counts_toward_province_coverage"] is False
    r = ah.calculate(DATA, "Adana", "pamuk")
    assert r["sources"] and all(x["url"] and x["publisher"] and x["published"] for x in r["sources"])
    rep = ah.gap_report(DATA, ["Adana"], ["cotton"])
    assert "cotton" in rep


def test_no_site_publish_or_coverage_module_reads_agroengine_hesap():
    import re
    # iç analiz modülleri (editör onayı bekler): aşağıda ayrıca denetlenir; sayıma, yayına ve siteye bağlanmaz
    ic_analiz = ("agroengine_hesap.py", "maliyet_kapsam.py", "arastirma_yurutucu.py")
    offenders = []
    for path in list((ROOT / "app").glob("*.py")) + list((ROOT / "scripts").glob("*.py")):
        if path.name in ic_analiz:
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r"agroengine_hesap", text) and re.search(r"publish|site|coverage|kapsam", text, re.I):
            offenders.append(path.name)
    assert offenders == []
    kapsam = ROOT / "scripts" / "maliyet_kapsam.py"
    if kapsam.exists():
        # kapsam matrisi: çıktısı hiçbir uygulama modülünde ya da iş akışında okunmaz, sayıma girmediğini kendisi yazar
        for path in list((ROOT / "app").glob("*.py")) + list((ROOT / ".github" / "workflows").glob("*.yml")):
            t = path.read_text(encoding="utf-8")
            assert "datasets/maliyet" not in t and "il_urun_maliyet" not in t and "maliyet_kapsam" not in t, path.name
        src = kapsam.read_text(encoding="utf-8")
        assert '"counts_toward_province_coverage": ah.COUNTS_TOWARD_PROVINCE_COVERAGE' in src and "publish" not in src
    yurutucu = ROOT / "app" / "arastirma_yurutucu.py"
    if yurutucu.exists():
        # araştırma yürütücüsü: çıktısı iç analizdir; hiçbir iş akışı onu çağırmaz, bayraklar sabit kapalıdır
        src = yurutucu.read_text(encoding="utf-8")
        assert '"yayin": False, "site_gorunur": False, "ic_analiz": True' in src and "publish" not in src.lower()
        for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
            assert "arastirma_yurutucu" not in wf.read_text(encoding="utf-8"), wf.name
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert "agroengine_hesap" not in wf.read_text(encoding="utf-8"), wf.name
    # fiyat tazeleme / endeks güncelleme için zamanlanmış iş akışı yok
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        assert not re.search(r"price[-_]refresh|index[-_]update|fiyat[-_]tazele|endeks[-_]guncelle", wf.name, re.I), wf.name


def test_missing_components_have_plain_turkish_explanation_and_headline():
    r = ah.calculate(DATA, "Adana", "pamuk")
    assert r["partial_total_range"] is not None and r["complete"] is False
    assert r["headline"] == "Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik"
    assert "Mazot: kullanım miktarı kaynağı bulunamadı" in r["explanations"]
    assert "İşçilik: miktarın dönemi belgede yok" in r["explanations"]
    assert "Sulama: kaynaklı fiyat bulunamadı" in r["explanations"]
    assert all(g.get("explanation") for g in r["gaps"])
    h = ah.calculate(DATA, "Hatay", "pamuk")
    assert h["headline"] == "Tam maliyet hesaplanamadı: 7 kalemden 6'sı eksik"
    assert any(e.startswith("Mazot: 2016 miktarı ile 2015, 2017-2021 fiyatının yılı farklı") and "endeksleme kapalı" in e for e in h["explanations"])
    e = ah.calculate(DATA, None, None)
    assert e["headline"] == "Maliyet hesaplanamadı: 7 kalemden 7'si eksik"
    # tam hesap: cümle "hesaplandı"
    full_r = calc(full())
    assert full_r["complete"] is True and full_r["headline"] == "Tam maliyet hesaplandı" and full_r["explanations"] == []


def test_partial_total_never_without_headline():
    for r in (ah.calculate(DATA, "Adana", "pamuk"), ah.calculate(DATA, "Hatay", "pamuk"), ah.calculate(None, "Adana", "pamuk"), ah.calculate({}, "X", "y")):
        if r["partial_total_range"] is not None and not r["complete"]:
            assert r["headline"].startswith("Tam maliyet hesaplanamadı")
        if not r["complete"]:
            assert r["headline"] and r["explanations"], r["headline"]


def _wage_data(regions=("Adana",), period="2021"):
    data = synthetic()
    q = entry("q", "işçilik", "40", "saat/da", period=period)
    q["key"] = "işçilik:saat"
    data["quantities"].append(q)
    for n, reg in enumerate(regions):
        pr = entry(f"w{n}", "işçilik", "160", "TL/gün", period="2021")
        pr["key"], pr["year"], pr["region"] = "işçilik:gün_erkek", 2021, reg
        data["prices"].append(pr)
    return data


def test_superseded_price_is_kept_but_not_a_candidate():
    data = _wage_data(("Adana", "Adana"))
    data["prices"][1]["value"], data["prices"][1]["value_text"], data["prices"][1]["quote"] = 161.0, "161", "işçilik 161 TL/gün"
    data["prices"][0]["superseded_by"] = "w1"
    r = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=CONV)
    cands = r["components"]["işçilik"]["lines"][0]["candidates"]
    assert [c["price_id"] for c in cands] == ["w1"] and r["superseded"] == [{"price_id": "w0", "superseded_by": "w1"}]
    # hedef geçersizse eski kayıt aday kalır (sessizce kaybolmaz)
    data["prices"][0]["superseded_by"] = "yok"
    r2 = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=CONV)
    assert len(r2["components"]["işçilik"]["lines"][0]["candidates"]) == 2 and r2["superseded"] == []


def test_price_problems_checks_superseded_target():
    pf = json.loads(json.dumps(PRICES))
    pf["prices"][0]["superseded_by"] = "yok"
    assert any("superseded_by" in e for e in ah.price_problems(pf))
    press = {p["id"]: p for p in PRICES["prices"] if p.get("superseded_by")}
    assert len(press) == 10 and all(p["document"] == "tuik-ucret-2021-gazette" for p in press.values())


def test_other_region_prices_collapse_to_one_reason_and_same_reasons_group():
    r = ah.calculate(_wage_data(("Mersin", "Hatay", "İzmir")), "Adana", "pamuk", prices=_wage_data(("Mersin", "Hatay", "İzmir"))["prices"], conversions=CONV)
    reasons = gap(r, "işçilik")
    assert len(reasons) == 1 and "bölge uyumsuz" in reasons[0] and "3 fiyat başka 3 bölgeye" in reasons[0]
    data = _wage_data(("Adana", "Adana"), period="belirtilmedi")
    r2 = ah.calculate(data, "Adana", "pamuk", prices=data["prices"], conversions=CONV)
    reasons2 = gap(r2, "işçilik")
    assert len(reasons2) == 1 and reasons2[0].startswith("w0 ve 1 fiyat daha: ") and "dönemi belirsiz" in reasons2[0]


def test_year_runs_do_not_hide_gaps():
    assert ah._year_runs([2015, 2017, 2018, 2019]) == "2015, 2017-2019" and ah._year_runs([2021]) == "2021"
    assert ah._year_runs([2019, 2020, 2021]) == "2019-2021"


def test_rent_from_a_crop_cost_table_applies_only_to_that_crop():
    """Bir ürünün maliyet tablosundaki kira başka ürüne (ör. pamuktan avokadoya) taşınmaz."""
    rents = [p for p in PRICES["prices"] if p["component"] == "kira"]
    assert rents and all(p.get("crop") for p in rents)
    assert "kira" not in ah.calculate(DATA, "Hatay", "avocado")["components"]
    assert "kira" in ah.calculate(DATA, "Hatay", "pamuk")["components"]


def test_gfe_steps_from_tuik_sdmx_chain_to_index_ratio():
    """2020→2025 Tarım-GFE adımları tek bazdır: TÜİK SDMX (2020=100) gözlemleri (11 Aralık 2026; eski 2015=100
    bülten adımları editör kararıyla yerine geçti). Aralık→Aralık zinciri aynı serinin endeks oranını verir
    (genel: 854,25/111,02; gübre: 1095,25/113,6; tohum: 817,21/102,73). Endeksleme yine varsayılan olarak kapalıdır."""
    assert CONV["indexing_enabled"] is False
    for group, ratio in (("genel", 854.25 / 111.02), ("gübre", 1095.25 / 113.6)):
        r, why = ah._index_ratio(group, 2020, 2025, CONV)
        assert abs(r - ratio) / ratio < 1e-3 and group in why
    r, why = ah._index_ratio("tohum", 2020, 2025, CONV)
    assert abs(r - 817.21 / 102.73) / (817.21 / 102.73) < 1e-3 and "tohum" in why
    assert CONV["component_index_group"]["tohum"] == "tohum"
    # 2026 Aralık yayımlanmadı: adım uydurulmaz
    assert ah._index_ratio("genel", 2025, 2026, CONV)[0] is None
    new = [s for s in CONV["index_steps"] if s["source"] == "tuik-sdmx-tarim-gfe-2020"]
    assert len(new) == 15 == len(CONV["index_steps"]) and all(s["value_text"] in s["quote"] and "DEGISIM=4" in s["quote"] for s in new)
