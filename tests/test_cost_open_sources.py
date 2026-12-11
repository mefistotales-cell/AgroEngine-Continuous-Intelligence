"""Açık ara kaynaklardan maliyet değerleri: alıntı, sayı, toplam tutarlılığı, rol ve kapsam kuralları."""
import json
from pathlib import Path
import pytest
from app import cost_open_sources as cos

ROOT = Path(__file__).resolve().parents[1]
DATA = cos.load()
CROPS_23 = {"wheat", "durum_wheat", "barley", "maize", "rice", "cotton", "sunflower", "soy", "peanut", "sugar_beet", "potato", "tomato", "watermelon", "melon",
            "onion", "pepper", "orange", "mandarin", "lemon", "grapefruit", "grape", "olive", "hazelnut", "pomegranate", "apple", "chickpea", "lentil"}


@pytest.mark.parametrize("text,expected", [
    ("7.093,08 TL", 7093.08), ("1,432.52", 1432.52), ("811.50", 811.5), ("15 bin lira", 15000.0), ("6 bin 140 lira", 6140.0),
    ("10 lira 87 kuruş", 10.87), ("31 lira", 31.0), ("800,0", 800.0), ("1836,5", 1836.5), ("1085.00", 1085.0), ("320,000", 320000.0),
    ("43,250", 43250.0), ("3 bin 500 TL", 3500.0), ("11 bin 400 lira", 11400.0), ("6 lira 68 kuruş", 6.68), ("1.690 TL", 1690.0), ("8615 TL", 8615.0), ("2,5", 2.5),
])
def test_parse_number(text, expected):
    assert cos.parse_number(text) == pytest.approx(expected)


@pytest.mark.parametrize("text", ["", "abc", "1,2,3", "12.34.5"])
def test_parse_number_refuses_unclear_text(text):
    with pytest.raises(ValueError):
        cos.parse_number(text)


def test_no_problems():
    assert cos.problems(DATA) == []


def test_values_quote_the_document_literally():
    for v in DATA["values"]:
        assert v["value_text"] in v["quote"], v["id"]
        assert cos.parse_number(v["value_text"]) == pytest.approx(v["value"]), v["id"]


def test_every_value_is_interim_and_unofficial():
    docs = {d["id"]: d for d in DATA["documents"]}
    for v in DATA["values"]:
        assert v["role"] == "ara kaynak" and v["official"] is False, v["id"]
        assert docs[v["document"]]["official"] is False and docs[v["document"]]["label"] == "resmî değil"
    assert DATA["publish_enabled"] is False


def test_press_reports_are_tagged():
    press = [d for d in DATA["documents"] if d["press_report"]]
    assert {d["id"] for d in press} == {"adana-bht-2026-bugday", "adana-dunya-2025-bugday", "adana-agrotv-2025-misir", "odatv-2025-amik", "gazetevatan-2025-pamuk",
                                    "agronews-2026-gemlik-zeytin", "tarimtr-2026-akcakoca-findik", "agronews-2026-karacabey-domates", "bigpara-2026-haliliye-pamuk"}
    assert all(d["label"] == "resmî değil" for d in press)


def test_each_value_has_required_metadata():
    docs = {d["id"]: d for d in DATA["documents"]}
    for v in DATA["values"]:
        d = docs[v["document"]]
        for k in ("url", "publisher", "published"):
            assert d[k], (v["id"], k)
        assert v["province"] and v["crop"] and v["unit"] and v["period"] and v["method"] and v["quote"], v["id"]


def test_crops_and_units():
    assert {v["crop_key"] for v in DATA["values"]} <= CROPS_23
    # kuru fasulye ve şeftali editör kararıyla dışarıda; 23 ürün listesinde yok
    assert not [v for v in DATA["values"] if v["crop"] in ("kuru fasulye", "şeftali")]
    # dönüm ve acre dekara çevrilmez, nota bağlanır
    for v in DATA["values"]:
        if v["unit"] in ("TL/dönüm", "TL/acre"):
            assert v["unit_note"] and ("dönüştürülmedi" in v["unit_note"] or "çevrilmedi" in v["unit_note"]), v["id"]


def test_table_sums_match_except_documented_inconsistencies():
    """Belgedeki toplamlar düzeltilmez: uyuşmayanlar known_inconsistencies içinde tek tek açıklanır, başkası olamaz."""
    declared = {i for inc in DATA["known_inconsistencies"] for i in inc["values"]}
    assert {m[0] for m in cos.sum_mismatches(DATA)} == declared
    assert declared == {"dergipark-1640889#008", "dergipark-1640889#045", "kadirli-2023-pamuk#020", "zmo-hatay-2019-pamuk#018",
                        "dergipark-5059013-limon#003", "dergipark-5059013-limon#006", "dergipark-5059013-limon#009", "dergipark-5059013-limon#012"}
    ids = {v["id"] for v in DATA["values"]}
    assert declared <= ids
    assert all(inc["description"] and inc["kind"] for inc in DATA["known_inconsistencies"])


def test_undocumented_mismatch_is_caught():
    bad = json.loads(json.dumps(DATA))
    next(v for v in bad["values"] if v["id"] == "adana-agrotv-2025-misir#001")["value"] += 5
    assert "adana-agrotv-2025-misir#013" in {m[0] for m in cos.sum_mismatches(bad)}
    assert cos.problems(bad)


def test_bad_value_text_is_caught():
    bad = json.loads(json.dumps(DATA))
    bad["values"][0]["value"] = 1.0
    assert cos.problems(bad)
    bad = json.loads(json.dumps(DATA))
    bad["values"][0]["role"] = "resmî"
    assert cos.problems(bad)


def test_known_counts():
    s = cos.summary(DATA)
    assert s["total"] == 173 and s["documents"] == 17
    assert s["by_province"] == {"Adana": 41, "Hatay": 23, "Mersin": 16, "Yozgat": 70, "Türkiye": 2, "Artvin": 5, "Bursa": 11, "Düzce": 2, "Konya": 1, "Şanlıurfa": 2}
    assert s["by_crop"]["pamuk"] == 46 and s["by_crop"]["limon"] == 16 and s["by_crop"]["mısır"] == 17 and s["by_crop"]["buğday"] == 15
    assert s["documents_without_cost_values"] == 21


def test_does_not_count_toward_province_coverage():
    assert cos.COUNTS_TOWARD_PROVINCE_COVERAGE is False
    assert cos.summary(DATA)["counts_toward_province_coverage"] is False
    # Kapsam ölçümü ve keşif motoru bu dosyalardan habersiz: ara kaynak değerleri cost_observations'a girmez.
    for name in ("target_progress.py", "cost_discovery.py", "cross_verify.py", "economics.py"):
        text = (ROOT / "app" / name).read_text(encoding="utf-8")
        assert "cost_open_sources" not in text and "agroengine_hesap" not in text, name
    mod = (ROOT / "app" / "cost_open_sources.py").read_text(encoding="utf-8")
    assert "duckdb" not in mod and "cost_observations" not in mod.replace("`cost_observations`", "") and "import app.target_progress" not in mod


def test_tepge_without_cost_values_listed():
    w = DATA["documents_without_cost_values"]
    assert len(w) == 21
    assert len({x["url"] for x in w}) == 21
    assert all(x["url"].startswith("https://arastirma.tarimorman.gov.tr/tepge/") for x in w)


def test_no_login_sources():
    for d in DATA["documents"]:
        assert "tamsis" not in d["url"].lower() and "tumsis" not in d["url"].lower()


def test_multi_year_amortization_kept_separate_and_paper_contradiction_recorded():
    """Çok yıllık üründe bahçe amortismanı ayrı kalem; özet sayfası ile PDF çelişkisi açık soruda (11 Aralık 2026)."""
    vals = {v["id"]: v for v in DATA["values"]}
    items = {v["item"] for v in DATA["values"] if v["document"] == "dergipark-5431391-butko"}
    assert {"orchard_amortization", "total_cost", "unit_cost"} <= items
    assert vals["dergipark-5431391-butko#004"]["value"] == 28.64
    assert any("18,62" in q and "28,64" in q for q in DATA["open_questions"])
    assert any("36.77" in q and "39.23" in q for q in DATA["open_questions"])


def test_gemlik_items_sum_and_press_values_are_labelled():
    """Gemlik çizelgesinin 7 kalemi ara toplamı verir; basın aktarımları 'resmî değil' (11 Aralık 2026)."""
    m = cos._by(DATA["values"], "agronews-2026-gemlik-zeytin")
    assert len(m) == 10 and abs(sum(v["value"] for k, v in m.items() if k not in ("subtotal", "total_cost", "unit_cost")) - m["subtotal"]["value"]) < 0.01
    bad = json.loads(json.dumps(DATA))
    for v in bad["values"]:
        if v["id"] == "agronews-2026-gemlik-zeytin#001":
            v["value"], v["value_text"], v["quote"] = 5600.0, "5 bin 600 TL", "Toprak işleme için 5 bin 600 TL"
    assert "agronews-2026-gemlik-zeytin#008" in {x[0] for x in cos.sum_mismatches(bad)}
    docs = {d["id"]: d for d in DATA["documents"]}
    for i in ("agronews-2026-gemlik-zeytin", "tarimtr-2026-akcakoca-findik", "agronews-2026-karacabey-domates", "bigpara-2026-haliliye-pamuk"):
        assert docs[i]["press_report"] and docs[i]["label"] == "resmî değil"
