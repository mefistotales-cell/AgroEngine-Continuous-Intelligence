import json
from decimal import Decimal
from pathlib import Path

from app.comparison import tuik

HTML = (Path(__file__).parent / "fixtures/tuik/bulten.html").read_text(encoding="utf-8")
URL = "https://data.tuik.gov.tr/Bulten/Index?p=Bitkisel-Uretim-Istatistikleri-2023"
CFG = tuik.config(enabled=True)
ALLOW = b"User-agent: *\nAllow: /\n"


def test_parse_requires_measure_unit_and_exact_product():
    facts = tuik.parse(HTML, URL, CFG, set(range(2019, 2025)))
    got = {(f["product"], f["measure"], f["year"], f["value"], f["unit"]) for f in facts}
    assert ("wheat", "yield", "2023", "324", "kg/da") in got and ("maize", "yield", "2023", "1045", "kg/da") in got
    assert not any(v == "5100" for *_, v, _ in got)  # 'Mısır silajı' mısır değil
    assert not any(p == "tomato" for p, *_ in got)    # Tablo 1'de değer yok ('-', '..'); Tablo 4'te birim yok
    assert ("cotton", "production", "2023", "2150", "bin ton") in got and ("cotton", "harvested_area", "2023", "4300000", "dekar") in got
    assert all(f["source"] == URL and "tablo" in f["location"] and "satır" in f["location"] for f in facts)


def test_yield_direct_or_derived_from_harvested_area_only():
    facts = tuik.parse(HTML, URL, CFG, set(range(2019, 2025)))
    ys = {(y["product"], y["year"]): y for y in tuik.yields(facts)}
    assert ys[("wheat", "2023")]["value"] == "324" and not ys[("wheat", "2023")]["derived"]
    assert ys[("cotton", "2023")]["derived"] and Decimal(ys[("cotton", "2023")]["value"]) == Decimal("500.0")  # 2,15 Mt / 4,3 M da
    assert ("peanut", "2023") not in ys  # ekilen alan verim hesabına girmez


def test_observation_has_citation_terms_and_method():
    facts = tuik.parse(HTML, URL, CFG, {2023})
    obs = [tuik.observation(y, CFG, "2026-12-08") for y in tuik.yields(facts)]
    cotton = next(o for o in obs if o["subject"] == "cotton")
    assert cotton["region"] == "Türkiye" and cotton["unit"] == "kg/da" and cotton["status"] == "aday"
    assert "hesaplanan" in cotton["method"] and URL in cotton["citation"] and "yalnız sayı + atıf" in cotton["terms"]
    from app import policy
    assert all(policy.observation(o) for o in obs)


def test_unreadable_robots_means_no_request(tmp_path, monkeypatch):
    monkeypatch.setattr("app.cost_discovery.RETRY_WAIT_S", 0)
    calls = []

    def opener(url):
        calls.append(url)
        raise TimeoutError("timed out")
    rep = tuik.run(tmp_path, opener=opener, cfg=CFG)
    assert rep["status"] == "unavailable" and rep["observations"] == []
    assert all(u.endswith("robots.txt") for u in calls)  # robots okunamadı: sayfaya istek yok
    assert json.loads((tmp_path / "tuik-observations.json").read_text())["terms"]


def test_run_end_to_end_only_allowed_host(tmp_path, monkeypatch):
    seed = CFG["seed"]
    index = (f'<a href="{URL}">Bitkisel Üretim İstatistikleri, 2023</a><a href="https://evil.example/Bitkisel-Uretim-Istatistikleri">x</a>'
             ).encode()
    pages = {seed: index, URL: HTML.encode()}
    calls = []

    def opener(url):
        calls.append(url)
        return ALLOW if url.endswith("robots.txt") else pages[url]
    monkeypatch.setattr("app.cost_discovery.RETRY_WAIT_S", 0)
    rep = tuik.run(tmp_path, opener=opener, accessed="2026-12-08", cfg=CFG)
    assert rep["status"] == "ok" and {o["subject"] for o in rep["observations"]} == {"wheat", "maize", "cotton"}
    assert not any("evil.example" in u for u in calls)


def test_disabled_sends_no_request_and_names_alternatives(tmp_path):
    calls = []
    rep = tuik.run(tmp_path, opener=lambda u: calls.append(u) or b"")
    assert rep["status"] == "kapalı" and calls == [] and any("TEPGE" in a for a in rep["alternatives"])
    assert "401" in rep["reason"]
