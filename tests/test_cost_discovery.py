import json

import pytest

from app import cost_discovery as cd

SEED = "https://arastirma.tarimorman.gov.tr/tepge/Menu/36/Durum-Ve-Tahmin-Raporlari"
SPEC = {"id": "tepge", "institution": "TEPGE", "region": "Türkiye", "seed": SEED, "hosts": ["arastirma.tarimorman.gov.tr"],
        "link_pattern": "Durum.{0,4}Tahmin.*\\.pdf$", "formats": ["pdf"], "max_documents": 2}
HTML = b"""<html><a href="/tepge/Belgeler/PDF Durum-Tahmin Raporlari/Pamuk Durum Tahmin Raporu 2024.pdf">Pamuk</a>
<a href="https://evil.example/Durum Tahmin.pdf">dis</a><a href="/tepge/iletisim">iletisim</a>
<a href="/tepge/Belgeler/Bugday Durum Tahmin 2025.pdf">Bugday</a><a href="/tepge/Belgeler/Misir Durum Tahmin 2025.pdf">Misir</a></html>"""
ERS = (b'"Commodity","Category","Item","Units","Size","Region","Country","Year","Value","Survey base year"\n'
       b'"Wheat","Operating costs","Fertilizer  ","dollars per planted acre","No specific size","U.S. total","United States","2024","58.1","2022"\n'
       b'"Wheat","Operating costs","Fertilizer  ","dollars per planted acre","No specific size","Heartland","United States","2024","103.7","2022"\n'
       b'"Wheat","Gross value of production","Yield","bushels per planted acre","No specific size","U.S. total","United States","2024","51.7","2022"\n'
       b'"Wheat","Net value","Value of production less total costs listed","dollars per planted acre","No specific size","U.S. total","United States","2024","-120.5","2022"\n')
TABLE = {"page": 37, "index": 20, "caption": "Ek Tablo 20. Birim pamuk maliyeti", "rows": [
    ["", "2021", "2022", "2023"],
    ["Birim maliyet (TL/kg)", "6,10", "11,85", "19,40"],
    ["Mazot desteği (TL/da)", "22", "75", "103"],
    ["Kütlü verim", "480", "490", "500"],  # birim yok: alınmaz
]}


def test_discover_only_allowed_hosts_and_pattern():
    docs = cd.discover(SPEC, opener=lambda url: HTML)
    assert [d["url"].rsplit("/", 1)[1] for d in docs] == ["Pamuk%20Durum%20Tahmin%20Raporu%202024.pdf", "Bugday%20Durum%20Tahmin%202025.pdf"]
    assert all(d["url"].startswith("https://arastirma.tarimorman.gov.tr/") for d in docs)  # en çok 2, dış alan adı yok


def test_ers_csv_us_total_only_with_units():
    vals = cd.from_ers_csv(ERS, {})
    assert [(v["item"], v["value"], v["unit"]) for v in vals] == [
        ("fertilizer", "58.1", "dollars per planted acre"), ("yield", "51.7", "bushels per planted acre"),
        ("net_return", "-120.5", "dollars per planted acre")]
    with pytest.raises(ValueError):
        cd.from_ers_csv(b'"a","b"\n1,2\n', {})


def test_tables_need_explicit_unit_and_separate_support():
    vals = cd.from_tables([TABLE], {})
    items = {(v["item"], v["period"], v["value"]) for v in vals}
    assert ("total_cost", "2023", "19.4") in items and ("support", "2022", "75") in items
    assert not any(v["item"] == "yield" for v in vals)  # birimsiz verim satırı alınmadı
    assert "sayfa 37, tablo 20" in vals[0]["record"]


def test_run_end_to_end_with_errors_reported(tmp_path):
    sources = tmp_path / "s.json"
    broken = dict(SPEC, id="kapali", seed="https://arastirma.tarimorman.gov.tr/yok")
    sources.write_text(json.dumps({"note": "", "sources": [SPEC, broken]}))

    def opener(url):
        if url.endswith("robots.txt"):
            return b"User-agent: *\nAllow: /\n"
        if url == SEED:
            return HTML
        if url.endswith("/yok"):
            raise OSError("404")
        return b"%PDF-1.4 fixture"
    report = cd.run(tmp_path, sources, opener=opener, tables_of=lambda path: [TABLE])
    src = {s["source_id"]: s for s in report["sources"]}
    assert src["tepge"]["documents"] == 2 and src["kapali"]["errors"]
    assert {v["products"][0] for v in report["values"]} == {"cotton", "wheat"}  # ürün belge adından
    assert all(v["status"] == "aday" for v in report["values"])
    body, needed = cd.render(report)
    assert needed and "Adaydır" in body and "kapali" in body


def test_robots_disallow_respected(tmp_path):
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC]}))
    report = cd.run(tmp_path, sources, opener=lambda url: b"User-agent: *\nDisallow: /\n" if url.endswith("robots.txt") else HTML)
    assert "robots" in report["sources"][0]["errors"][0] and report["values"] == []


def test_persist_and_attach_economics_evidence(tmp_path):
    pytest.importorskip("duckdb")
    from app import knowledge
    archive = tmp_path / "research.duckdb"
    report = {"retrieved": "2026-12-08T05:00", "values": [
        {"source": "https://www.ers.usda.gov/media/4978/wheat.csv", "institution": "USDA ERS", "region": "ABD", "products": ["wheat"],
         "item": "fertilizer", "label": "Fertilizer", "period": "2024", "value": "58.1", "unit": "dollars per planted acre", "record": "r"},
        {"source": "https://arastirma.tarimorman.gov.tr/x.pdf", "institution": "TEPGE", "region": "Türkiye", "products": ["wheat"],
         "item": "support", "label": "Mazot desteği (TL/da)", "period": "2024", "value": "103", "unit": "TL/da", "record": "r"}]}
    assert cd.persist(report, archive)["new"] == 2 and cd.persist(report, archive)["new"] == 0
    knowledge.store(archive, [knowledge.entry("production_cost", "wheat|Çukurova|2024",
                                              {"subject": "wheat", "region": "Çukurova", "period": "2024", "value": "5083", "unit": "TL/da",
                                               "currency": "TRY"}, ["https://kaynak.example/maliyet"], origin="curated")], "2026-12-08")
    out = tmp_path / "out"
    out.mkdir()
    (out / "gaps-report.json").write_text(json.dumps({"gaps": [{"id": "g1", "subjects": ["wheat"]}]}))
    (out / "recommendations.json").write_text(json.dumps({"cards": [{"gap_id": "g1"}]}))
    assert cd.attach(out, archive) == 1
    ev = json.loads((out / "recommendations.json").read_text())["cards"][0]["economics_evidence"]
    assert ev["approved_costs"][0]["value"] == "5083" and ev["cost_candidates_total"] == 1  # destek maliyet sayılmaz
    assert ev["cost_candidates"][0]["status"] == "aday" and "onaylı" in ev["rule"]


def test_time_budget_reports_skipped_documents(tmp_path):
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC]}))
    opener = lambda url: b"User-agent: *\nAllow: /\n" if url.endswith("robots.txt") else (HTML if url == SEED else b"%PDF-1.4")
    report = cd.run(tmp_path, sources, opener=opener, tables_of=lambda p: [TABLE], budget=-1)
    s = report["sources"][0]
    assert s["documents"] == 0 and all("süre bütçesi" in e for e in s["errors"]) and len(s["errors"]) == 2
