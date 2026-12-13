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


ATB_METIN = """                               11 ARALIK 2026 – GÜNLÜK İŞLEM FİYATLARI
             Ürün Adı                        En Düşük (TL)                  En Yüksek (TL)
Buğday (1.Sınıf Serbest Piyasa Fiyatı)    İşlem gerçekleşmemiştir        İşlem gerçekleşmemiştir
Mısır (1.Sınıf Serbest Piyasa Fiyatı)             14,700                         15,500
 Ayçiçeği (40 Rand. Serbest Piyasa
                                                  32,500                         33,500
               Fiyatı)
          Soya Fasulyesi                     27,000 – 28,000                28,000 – 29,000
             Kütlü Pamuk
                                                  38,000                         39,500
     (40 Rand. Makine Toplama)
      Roll. Çuk. Std. Eks.(41R)                   95,000                         96,000
                             2026 TMO BUĞDAY ALIM FİYATLARI
     Ekmeklik Buğday (1.Sınıf)              16,750                               16,750
"""


def test_parse_adanatb_belgedeki_gibi():
    rows = od.parse_adanatb(ATB_METIN, "https://adanatb.org.tr/wp-content/uploads/2026/12/11122026.pdf", "2026-12-13")
    got = {(r["series"], r["value"]) for r in rows}
    assert ("Serbest piyasa|Mısır (1.Sınıf Serbest Piyasa Fiyatı)|en_dusuk", "14,700") in got
    assert ("Serbest piyasa|Ayçiçeği (40 Rand. Serbest Piyasa Fiyatı)|en_yuksek", "33,500") in got   # bölünmüş ad birleşir
    assert ("Serbest piyasa|Soya Fasulyesi|en_dusuk", "27,000 – 28,000") in got                        # aralık olduğu gibi
    assert ("Serbest piyasa|Kütlü Pamuk (40 Rand. Makine Toplama)|en_dusuk", "38,000") in got
    assert ("2026 TMO BUĞDAY ALIM FİYATLARI|Ekmeklik Buğday (1.Sınıf)|en_yuksek", "16,750") in got
    assert not any("Buğday (1.Sınıf Serbest" in s for s, _ in got)                                    # işlem yok: kayıt değil
    assert len(rows) == 12 and {r["period"] for r in rows} == {"2026-12-11"} and {r["region"] for r in rows} == {"Adana"}
    assert {r["subject"] for r in rows} == {"maize", "sunflower", "soy", "cotton", "wheat"}
    assert all(r["unit"].startswith("TL (belgede ölçü birimi yazmıyor") for r in rows)                   # birim tahmin edilmez
    assert od.parse_adanatb(ATB_METIN.replace("11 ARALIK 2026", "tarihsiz"), "u", "d") == []           # tarih yoksa kayıt yok


def test_collect_adanatb_akis_sayfa_pdf(monkeypatch):
    robots_gate.clear()
    feed = b"""<?xml version="1.0"?><rss version="2.0"><channel>
<item><title>11.12.2026</title><link>https://adanatb.org.tr/bultenler/gunluk-islem/11-12-2026/?utm_source=rss</link></item>
<item><title>yabanci</title><link>https://baska.org/bultenler/gunluk-islem/x/</link></item></channel></rss>"""
    sayfa = b'<a href="https://adanatb.org.tr/wp-content/uploads/2026/12/11122026.pdf">PDF</a>'
    istek = []

    def opener(url, headers):
        istek.append(url)
        if url.endswith("robots.txt"):
            return 200, {}, b"User-agent: *\nDisallow:\n"
        if headers.get("If-None-Match") == '"p"':
            return 304, {}, b""
        if url == od.ADANATB_FEED:
            return 200, {}, feed
        if url.endswith("/11-12-2026/"):
            return 200, {}, sayfa
        return 200, {"ETag": '"p"'}, b"%PDF-1.6"
    monkeypatch.setattr(od, "pdf_metni", lambda raw: ATB_METIN)
    rep = od.collect("adanatb", opener=opener)
    assert rep["status"] == "ok" and len(rep["records"]) == 12 and rep["file_status"] == "1 PDF"
    assert not any("baska.org" in u or "utm_source" in u for u in istek)
    pdf = "https://adanatb.org.tr/wp-content/uploads/2026/12/11122026.pdf"
    monkeypatch.setattr("app.source_files.load_meta", lambda a: {pdf: rep["files"][0]})
    again = od.collect("adanatb", archive="x", opener=opener)
    assert again["records"] == []                                                                  # değişmeyen PDF ayrıştırılmaz
