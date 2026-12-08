import io
import json
import zipfile
from datetime import datetime, timedelta, timezone

import pytest

from app import open_data as od
from app import robots_gate

PSD_CSV = ("Commodity_Code,Commodity_Description,Country_Code,Country_Name,Market_Year,Calendar_Year,Month,Attribute_ID,"
           "Attribute_Description,Unit_ID,Unit_Description,Value\n"
           "0410000,Wheat,TU,Turkey,2023,2024,11,28,Production,8,(1000 MT),21000\n"
           "0410000,Wheat,TU,Turkey,2023,2024,0,4,Area Harvested,4,(1000 HA),6900\n"
           "0410000,Wheat,TU,Turkey,2023,2024,0,184,Yield,26,(MT/HA),3.04\n"
           "0410000,Wheat,SP,Spain,2023,2024,0,28,Production,8,(1000 MT),6000\n"        # Türkiye değil
           "0410000,Wheat,TU,Turkey,2023,2024,0,99,Total Distribution,8,(1000 MT),30000\n"  # seçili kalem değil
           "0711100,Coffee,TU,Turkey,2023,2024,0,28,Production,8,(1000 MT),0\n")       # seçili ürün değil
EURO_CSV = ("DATAFLOW,LAST UPDATE,freq,crops,strucpro,geo,TIME_PERIOD,OBS_VALUE,OBS_FLAG\n"
            "ESTAT:APRO_CPSH1(1.0),01/12/26,A,C1100,PR_HU_EU,TR,2023,22000.00,\n"
            "ESTAT:APRO_CPSH1(1.0),01/12/26,A,C1100,AR,TR,2023,6900.00,\n"
            "ESTAT:APRO_CPSH1(1.0),01/12/26,A,C1100,YI_HU_EU,TR,2023,,:\n").encode()   # değer yok: alınmaz


def psd_zip():
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("psd_alldata.csv", PSD_CSV)
    return b.getvalue()


def test_parse_psd_turkey_selected_items():
    rows = od.parse_psd(psd_zip(), "2026-12-08")
    assert {(r["subject"], r["measure"], r["period"], r["value"], r["unit"]) for r in rows} == {
        ("wheat", "Production", "2023/24", "21000", "(1000 MT)"), ("wheat", "Area Harvested", "2023/24", "6900", "(1000 HA)"),
        ("wheat", "Yield", "2023/24", "3.04", "(MT/HA)")}
    assert all("USDA FAS" in r["citation"] for r in rows)


def test_parse_eurostat_turkey_rows():
    rows = od.parse_eurostat(EURO_CSV, "2026-12-08")
    assert [(r["series"], r["value"], r["unit"]) for r in rows] == [("C1100|PR_HU_EU", "22000.00", "1000 t"), ("C1100|AR", "6900.00", "1000 ha")]


def server(body, etag='"e1"'):
    def opener(url, headers):
        if url.endswith("robots.txt"):
            return 200, {}, b"User-agent: *\nAllow: /\n"
        if headers.get("If-None-Match") == etag:
            return 304, {}, b""
        return 200, {"ETag": etag}, body
    return opener


def test_collect_change_detection(monkeypatch):
    robots_gate.clear()
    rep = od.collect("psd", opener=server(psd_zip()))
    assert rep["status"] == "ok" and rep["file_status"] == "yeni" and len(rep["records"]) == 3
    monkeypatch.setattr("app.source_files.load_meta", lambda a: {od.PSD_URL: rep["file"]})
    again = od.collect("psd", archive="x", opener=server(psd_zip()))
    assert again["file_status"] == "değişmedi" and again["records"] == []  # yeniden ayrıştırılmaz


def test_robots_disallow_means_no_download():
    robots_gate.clear()
    calls = []

    def opener(url, headers):
        calls.append(url)
        return (200, {}, b"User-agent: *\nDisallow: /\n") if url.endswith("robots.txt") else (200, {}, b"x")
    rep = od.collect("eurostat", opener=opener)
    assert rep["status"] == "erişilemedi" and "robots" in rep["note"] and all(u.endswith("robots.txt") for u in calls)


def test_fao_head_only():
    robots_gate.clear()
    seen = []

    def opener(url, headers):
        seen.append(url)
        if url.endswith("robots.txt"):
            return 404, {}, b""
        return 200, {"ETag": '"f"', "Content-Length": "123"}, b""
    rep = od.collect("fao", opener=opener)
    assert rep["file_status"] == "yeni" and rep["records"] == [] and rep["file"]["size"] == 123


def test_persist_report_and_silent_source(tmp_path):
    pytest.importorskip("duckdb")
    robots_gate.clear()
    a = tmp_path / "a.duckdb"
    t0 = datetime(2026, 12, 1, tzinfo=timezone.utc)
    rep = od.collect("psd", opener=server(psd_zip()), now=t0)
    assert od.persist(rep, a) == {"new": 3, "total": 3}
    later = {**rep, "run_at": (t0 + timedelta(hours=1)).strftime("%Y%m%dT%H%M%SZ")}
    assert od.persist(later, a)["new"] == 0  # aynı kayıt yeniden yazılmaz
    bad = {"source": "eurostat", "run_at": t0.strftime("%Y%m%dT%H%M%SZ"), "status": "erişilemedi", "records": [], "note": "x"}
    od.persist(bad, a)
    r = od.report(a, now=t0 + timedelta(days=3))
    assert r["silent"] == ["eurostat", "psd"]  # 2 günden uzun süredir başarılı okuma yok
    r2 = od.report(a, now=t0 + timedelta(hours=12))
    assert r2["week"]["psd"]["new_records"] == 3 and r2["silent"] == [] and r2["totals"] == {"USDA PSD": 3}

    class Api:
        def __init__(self):
            self.calls = []

        def request(self, m, path, payload=None):
            self.calls.append((m, path, payload))
            if m == "GET" and path.startswith("/issues"):
                return []
            return {"number": 9}
    api = Api()
    assert od.sync_issue(r, api) == 9 and any(c[0] == "POST" and c[1] == "/issues" for c in api.calls)
    assert "Sessiz kaynak" in od.render(r)
