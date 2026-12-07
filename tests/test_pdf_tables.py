import json

import pytest

from app import pdf_tables as pt

URL = "https://arastirma.tarimorman.gov.tr/tepge/rapor.pdf"
SPEC = {"id": "tepge-bugday", "publisher": "TEPGE", "url": URL, "metric": "crop_yield", "subject": "wheat", "region": "Türkiye",
        "unit": "kg/da", "method": "TEPGE", "row_keywords": ["verim", "yield"], "unit_keywords": ["kg/da"]}
TABLE = {"page": 3, "index": 2, "rows": [
    ["", "2021/22", "2022/23", "2023/24", "2024/25*"],
    ["Ekim Alanı/Area (1000 da)", "67.000", "68.900", "70.150", "67.000"],
    ["Üretim/Production (1000 ton)", "17.650", "19.750", "22.500", "19.000"],
    ["Verim/Yield (kg/da)", "263", "298", "322", "284"],
]}


def test_period_and_number_parsing():
    assert pt.period("2023/24") == ("2023/24", False) and pt.period("2023/2024") == ("2023/24", False)
    assert pt.period("2024/25*") == ("2024/25", True) and pt.period("Verim") is None and pt.period("2023") == ("2023", False)
    assert pt.number("322") == "322" and pt.number("3.219,9") == "3219.9" and pt.number("1.234") == "1234"
    assert pt.number("12,5") == "12.5" and pt.number("300,0") == "300" and pt.number("—") is None and pt.number("12a") is None


def test_find_values_rows_and_transposed():
    vals = pt.find_values(TABLE, SPEC)
    assert [(v["period"], v["value"], v["estimate"]) for v in vals] == [
        ("2021/22", "263", False), ("2022/23", "298", False), ("2023/24", "322", False), ("2024/25", "284", True)]
    assert "sayfa 3, tablo 2" in vals[2]["source_record"] and "2023/24" in vals[2]["source_record"]
    transposed = {"page": 1, "index": 1, "rows": [["Yıl", "Verim (kg/da)"], ["2022/23", "298"], ["2023/24", "322"]]}
    assert [(v["period"], v["value"]) for v in pt.find_values(transposed, SPEC)] == [("2022/23", "298"), ("2023/24", "322")]


def test_no_unit_no_value():
    table = {"page": 1, "index": 1, "rows": [["", "2022/23"], ["Verim", "298"]]}
    assert pt.find_values(table, SPEC) == []  # birim yazmıyorsa değer alınmaz


def test_review_verified_mismatch_candidate_and_missing():
    obs = [dict(metric="crop_yield", subject="wheat", region="Türkiye", period="2023/24", value="322", source=URL),
           dict(metric="crop_yield", subject="wheat", region="Türkiye", period="2022/23", value="299", source=URL),
           dict(metric="crop_yield", subject="wheat", region="Türkiye", period="2019/20", value="250", source=URL)]
    out = {r["period"]: r for r in pt.review(pt.find_values(TABLE, SPEC), SPEC, obs)}
    assert out["2023/24"]["status"] == "doğrulandı"
    assert out["2022/23"]["status"] == "uyuşmuyor" and out["2022/23"]["manual_value"] == "299"
    assert out["2021/22"]["status"] == "aday" and out["2019/20"]["status"] == "pdf'te bulunamadı"


def test_run_reports_errors_per_source_and_renders(tmp_path):
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC, dict(SPEC, id="bozuk", url="https://x.example/b.pdf")]}))
    obs = tmp_path / "o.json"
    obs.write_text(json.dumps({"observations": [dict(metric="crop_yield", subject="wheat", region="Türkiye",
                                                     period="2023/24", value="322", source=URL)]}))
    opener = lambda url: b"%PDF-1.4 fixture" if url == URL else b"<html>not pdf</html>"
    report = pt.run(tmp_path, sources, obs, extract=lambda path: [TABLE], opener=opener)
    assert report["counts"] == {"aday": 3, "doğrulandı": 1} and report["errors"][0]["source_id"] == "bozuk"
    body, needs = pt.render(report)
    assert needs and "Editör bekleyenler" in body and "wheat 2023/24 = 322 kg/da" in body and "bozuk" in body
    assert json.loads((tmp_path / "pdf-tables.json").read_text())["publish_enabled"] is False


def test_download_rejects_non_https_and_non_pdf(tmp_path):
    with pytest.raises(ValueError):
        pt.download("http://x.example/a.pdf", tmp_path / "a.pdf", lambda u: b"%PDF")
    with pytest.raises(ValueError):
        pt.download("https://x.example/a.pdf", tmp_path / "a.pdf", lambda u: b"<html>")


class FakeAPI:
    def __init__(self, open_issue=None):
        self.calls, self.open_issue = [], open_issue

    def request(self, method, path, payload=None):
        self.calls.append((method, path, payload))
        if method == "GET" and path.startswith("/issues"):
            return [self.open_issue] if self.open_issue else []
        if method == "POST" and path == "/issues":
            return {"number": 7}
        if method == "PATCH":
            return {"number": int(path.rsplit("/", 1)[1])}
        return {}


def test_issue_opened_updated_and_closed():
    need = {"counts": {"aday": 1}, "errors": [], "results": [dict(status="aday", subject="wheat", period="2021/22",
                                                                   value="263", unit="kg/da", source=URL, source_record="s")]}
    assert pt.sync(need, FakeAPI()) == 7
    existing = {"number": 5, "title": pt.TITLE}
    assert pt.sync(need, FakeAPI(existing)) == 5
    clean = {"counts": {"doğrulandı": 1}, "errors": [], "results": [dict(status="doğrulandı", subject="wheat", period="2023/24",
                                                                         value="322", unit="kg/da", source=URL)]}
    api = FakeAPI(existing)
    assert pt.sync(clean, api) is None and api.calls[-1][2]["state"] == "closed"


def test_persist_and_annotate_indicator_gaps(tmp_path):
    pytest.importorskip("duckdb")
    from app.comparison.indicators import store
    archive = tmp_path / "research.duckdb"
    rows = [dict(SPEC, status="doğrulandı", period="2023/24", value="322", source=URL, source_record="s1"),
            dict(SPEC, status="aday", period="2021/22", value="262", source=URL, source_record="s2"),
            {"status": "pdf'te bulunamadı", "source": URL, "metric": "crop_yield", "subject": "wheat", "region": "Türkiye", "period": "2019/20"}]
    first = pt.persist({"retrieved": "2026-12-08T04:37", "results": rows}, archive)
    assert (first["rows"], first["new"]) == (2, 2)
    assert pt.persist({"retrieved": "2026-12-11T04:37", "results": rows}, archive)["new"] == 0  # tekrar: çoğalmaz
    # Arşivde aynı dönem için iki farklı değer (kaynak düzeltmesi) → value_revisions
    obs = dict(metric="crop_yield", unit="kg/da", region="Türkiye", period="2022/23", method="TEPGE", source=URL,
               source_record="r", subject="wheat")
    store(archive, [dict(obs, value="298"), dict(obs, value="301")])
    gap = {"id": "g", "type": "indicator_behind", "metric": "crop_yield", "subjects": ["wheat"], "weak_evidence": False,
           "turkey_corroboration": [{"source": URL, "period": "2023/24", "value": "322"},
                                    {"source": URL, "period": "2022/23", "value": "298"}]}
    other = dict(gap, id="h", turkey_corroboration=[{"source": URL, "period": "2023/24", "value": "330"}])
    out = tmp_path / "out"
    out.mkdir()
    (out / "gaps-report.json").write_text(json.dumps({"gaps": [gap, other, {"id": "p", "type": "practice_absent"}]}))
    summary = pt.annotate(out, archive)
    assert summary == {"annotated": 2, "mismatched": 1, "value_revisions": 1}
    g, h, _ = json.loads((out / "gaps-report.json").read_text())["gaps"]
    assert g["turkey_pdf_check"] == "doğrulandı" and g["weak_evidence"] is False
    assert g["turkey_corroboration"][0]["pdf_check"]["status"] == "doğrulandı"
    assert g["turkey_corroboration"][1]["value_revisions"] == ["298", "301"]
    assert h["turkey_pdf_check"] == "uyuşmuyor" and h["weak_evidence"] is True
    assert h["turkey_corroboration"][0]["pdf_check"]["pdf_values"] == ["322"]
