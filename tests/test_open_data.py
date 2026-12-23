import io
import json
import zipfile
from datetime import datetime, timedelta, timezone

import pytest

from app import open_data as od
from app import robots_gate


@pytest.fixture(autouse=True)
def _yerel_psd_kapali(monkeypatch, tmp_path):
    """Birim testleri depodaki gerçek USDA kopyasına düşmesin; yerel yedek ayrı sınanır."""
    monkeypatch.setattr(od, "YEREL_KLASOR", tmp_path / "yerel-yok")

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


def test_parse_psd_canli_csv_bicimi():
    """23 Aralık 2026 resmi dosya: CRLF, tırnaklı virgül, baştaki sıfırlı kod, ondalık değer."""
    csv = ("Commodity_Code,Commodity_Description,Country_Code,Country_Name,Market_Year,Calendar_Year,Month,Attribute_ID,"
           "Attribute_Description,Unit_ID,Unit_Description,Value\r\n"
           '0410000,"Wheat, Durum",TU,"Turkey",2026,2026,12,028,Production,8,(1000 MT),23500.0000\r\n'
           "0410000,Wheat,TU,Turkey,2026,2026,12,004,Area Harvested,4,(1000 HA),6900.0000\r\n"
           "0410000,Wheat,TU,Turkey,2026,2026,12,184,Yield,26,(MT/HA),3.0400\r\n")
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("psd_alldata.csv", csv)
    rows = od.parse_psd(b.getvalue(), "2026-12-23")
    assert {(r["subject"], r["measure"], r["period"], r["value"]) for r in rows} == {
        ("wheat", "Production", "2026/27", "23500.0000"), ("wheat", "Area Harvested", "2026/27", "6900.0000"),
        ("wheat", "Yield", "2026/27", "3.0400")}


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


def test_okumasi_birakilan_kaynak_sessiz_alarmi_uretmez(tmp_path):
    """Arşivde eski satırı olan ama artık okunmayan kaynak (borsa okuması siteye taşındı) her gün alarm açmaz."""
    pytest.importorskip("duckdb")
    t0 = datetime(2026, 12, 1, tzinfo=timezone.utc)
    a = tmp_path / "a.duckdb"
    for kaynak in ("birakilan", "psd"):
        od.persist({"source": kaynak, "run_at": t0.strftime("%Y%m%dT%H%M%SZ"), "status": "ok", "records": [], "note": ""}, a)
    assert od.report(a, now=t0 + timedelta(days=9))["silent"] == ["psd"]


MGM_XML = ("﻿<?xml version=\"1.0\" encoding=\"utf-8\"?><SOA><Kemo><Tarih>13.12.2026</Tarih><YayinNo>1039</YayinNo>"
           "<PeryotBaslama>13.12.2026-06:00</PeryotBaslama><PeryotBitis>14.12.2026-06:00</PeryotBitis>"
           "<GenelDurum>Ülkemiz genelinin çok bulutlu  geçeceği tahmin ediliyor.</GenelDurum><Uyari1></Uyari1>"
           "<Uyari4>KUVVETLİ YAĞIŞ UYARISI: Sakarya ve Antalya çevrelerinde yerel kuvvetli yağış bekleniyor.</Uyari4>"
           "<Uyari8>Hava Durumu: Parçalı ve çok bulutlu.</Uyari8></Kemo><sehirler><ili>ADANA</ili></sehirler></SOA>").encode()


def test_parse_mgm_soa_metin_yazildigi_gibi():
    rows = od.parse_mgm_soa(MGM_XML, "2026-12-13")
    assert [(r["series"], r["subject"], r["measure"]) for r in rows] == [
        ("soa|GenelDurum", "GenelDurum", "MGM alanı GenelDurum"),
        ("soa|Uyari4", "KUVVETLİ YAĞIŞ UYARISI", "MGM alanı Uyari4"),
        ("soa|Uyari8", "Hava Durumu", "MGM alanı Uyari8")]                     # boş Uyari1 kayıt değildir
    assert rows[0]["value"] == "Ülkemiz genelinin çok bulutlu geçeceği tahmin ediliyor."
    assert {r["period"] for r in rows} == {"2026-12-13T06:00+03:00/2026-12-14T06:00+03:00"}
    assert all(r["region"] == "Türkiye" and "yayın 1039" in r["citation"] for r in rows)
    assert od.parse_mgm_soa(MGM_XML.replace(b"13.12.2026-06:00", b"bilinmiyor"), "2026-12-13") == []  # dönem yoksa kayıt yok


def test_uyari_degismeyen_bulten_yeniden_yazilmaz(tmp_path, monkeypatch):
    pytest.importorskip("duckdb")
    robots_gate.clear()
    monkeypatch.setattr(od, "pdf_metni", lambda raw, duzen=True: raw.decode())
    xml, pdf = server(MGM_XML, etag='"m1"'), server(ZIRAI_METIN.encode(), etag='"z1"')

    def opener(url, headers):
        return (pdf if url.endswith(".pdf") else xml)(url, headers)
    a = tmp_path / "a.duckdb"
    ilk = od.uyari(a, tmp_path / "o", opener=opener)
    assert ilk["mgm"]["durum"] == "ok" and ilk["mgm"]["dosya"] == "yeni" and ilk["mgm"]["new"] == 3
    assert ilk["mgm_zirai"]["durum"] == "ok" and ilk["mgm_zirai"]["new"] == 5 + 7 * 5
    again = od.uyari(a, tmp_path / "o", opener=opener)
    assert again["mgm"]["dosya"] == "değişmedi" and again["mgm"]["kayit"] == 0
    assert again["mgm_zirai"]["dosya"] == "değişmedi" and again["mgm_zirai"]["new"] == 0


_B = [("MARMARA", "Marmara", "127.0", "72.0", "99.8", "15.9", "15.7"), ("EGE", "Ege", "80.1", "47.2", "71.4", "17.3", "16.4"),
      ("AKDENİZ", "Akdeniz", "154.2", "48.7", "55.7", "19.4", "18.3"),
      ("İÇ ANADOLU", "İç Anadolu", "49.1", "31.5", "27.0", "12.7", "12.6"),
      ("KARADENİZ", "Karadeniz", "74.1", "74.5", "83.2", "14.5", "14.9"),
      ("DOĞU ANADOLU", "Doğu Anadolu", "112.7", "45.5", "40.5", "12.0", "12.2"),
      ("GÜNEYDOĞU ANADOLU", "Güneydoğu Anadolu", "106.6", "33.8", "18.5", "19.5", "18.9")]


def _iki_sutun(baslik, govde):
    # pdftotext (düzensiz) iki sütunlu sayfayı başlık çifti + paragraf çifti sırasıyla verir
    out = []
    for i in range(0, 7, 2):
        par = _B[i:i + 2]
        out += [baslik(p) for p in par] + [govde(p) for p in par]
    return "\n".join(out)


ZIRAI_METIN = ("Zirai Meteoroloji Bülteni\nEkim 2026\nSayı: 249\nYAĞIŞ DEĞERLENDİRMESİ\nTürkiye genelinde 2026 yılı Ekim ayında "
               "ortalama 96.4 mm yağış kaydedilmiştir. Ekim ayı\nnormali 49.4 mm (1991-2020) ve geçen yıl ekim ayı yağışı 53.5 mm’dir. "
               "Karadeniz Bölgesi’nde normali civarında.\nBÖLGESEL DEĞERLENDİRME\n"
               + _iki_sutun(lambda p: f"{p[0]} BÖLGESİ", lambda p: f"Bölgenin ekim ayı yağışı {p[2]} mm,\nnormali {p[3]} mm ve 2025 "
                            f"yılı Ekim ayı yağışı {p[4]} mm'dir.")
               + "\nSICAKLIK DEĞERLENDİRMESİ\n1991-2020 normalleri Ekim ayı ortalama sıcaklığı 15.6 °C olup 2026 yılı Ekim ayı "
               "sıcaklığı\nda 15.3 °C olarak gerçekleşmiştir.\n"
               + _iki_sutun(lambda p: f"{p[1]} Bölgesi", lambda p: f"Bölgenin Ekim ayı uzun yıllar ortalama sıcaklığı {p[5]} °C "
                            f"iken, 2026 Ekim ayı {p[6]} °C olarak gerçekleşmiştir.")
               + "\nEKSTREM SICAKLIK DEĞERLENDİRMESİ\n")


def test_parse_mgm_zirai_bolgeler_sirayla_eslesir():
    rows = od.parse_mgm_zirai(ZIRAI_METIN, "2026-12-13")
    v = {(r["region"], r["measure"]): r["value"] for r in rows}
    assert len(rows) == 40 and {r["period"] for r in rows} == {"2026-10"}
    assert v[("Türkiye", "aylık yağış")] == "96.4" and v[("Türkiye", "aylık yağış normali 1991-2020")] == "49.4"
    for _, ad, yag, nor, gecen, snor, sic in _B:
        assert (v[(ad, "aylık yağış")], v[(ad, "aylık yağış normali")], v[(ad, "geçen yıl aynı ay yağışı")]) == (yag, nor, gecen)
        assert (v[(ad, "aylık ortalama sıcaklık")], v[(ad, "uzun yıllar ortalama sıcaklığı")]) == (sic, snor)
    assert all("kontrolden geçmemiş" in r["unit"] and "sayı 249" in r["citation"] for r in rows)


def test_parse_mgm_zirai_bolge_sayisi_tutmazsa_bolge_degeri_yok():
    eksik = ZIRAI_METIN.replace("EGE BÖLGESİ", "EGE")                         # bir başlık okunamadı
    rows = od.parse_mgm_zirai(eksik, "2026-12-13")
    assert not [r for r in rows if r["measure"] == "aylık yağış" and r["region"] != "Türkiye"]   # yanlış bölgeye yazmaz
    assert len([r for r in rows if r["measure"] == "aylık ortalama sıcaklık"]) == 8        # sıcaklık bölümü etkilenmez
    assert od.parse_mgm_zirai("künyesiz metin", "2026-12-13") == []

AB_TAHIL = [{"memberStateCode": "IT", "memberStateName": "Italy", "beginDate": "30/11/2026", "endDate": "06/12/2026",
             "price": "€235,00", "unit": "TONNES", "weekNumber": 23, "productName": "Milling wheat", "marketName": "Firenze",
             "stageName": "Price at farm gate", "referencePeriod": "10/12/2026"},
            {"memberStateCode": "IT", "memberStateName": "Italy", "beginDate": "30/11/2026", "endDate": "06/12/2026",
             "price": "", "unit": "TONNES", "productName": "Durum wheat"}]                       # fiyatsız satır kayıt değil
AB_GUBRE = [{"year": 2026, "quarter": "Q4", "month": "Nov", "memberStateName": "European Commission",
             "product": "K (Potash)", "price": 365.0, "unit": "€/tonne"},
            {"year": 2026, "product": "Urea", "price": 400.0, "unit": "€/tonne"}]               # dönemi okunamaz


def test_ab_piyasa_yazildigi_gibi_kaydedilir():
    r = od.parse_ab_piyasa("cereal", AB_TAHIL, "u", "2026-12-13")
    assert len(r) == 1
    k = r[0]
    assert k["value"] == "€235,00" and k["period"] == "2026-11-30/2026-12-06" and k["region"] == "Italy (Firenze)"
    assert k["subject"] == "Milling wheat" and "Price at farm gate" in k["measure"] and "fiziksel" in k["measure"]
    assert k["unit"].startswith("TONNES") and k["series"] == "cereal|IT|Milling wheat|Price at farm gate|Firenze"
    g = od.parse_ab_piyasa("fertiliser", AB_GUBRE, "u", "2026-12-13")
    assert [(x["period"], x["value"], x["subject"]) for x in g] == [("2026-11", "365.0", "K (Potash)")]
    assert od.parse_ab_piyasa("sugar", {"hata": 1}, "u", "d") == []


def test_piyasa_yalniz_cuma_haftada_bir(tmp_path):
    pytest.importorskip("duckdb")
    robots_gate.clear()
    istek = []

    def opener(url, headers):
        istek.append(url)
        if url.endswith("robots.txt"):
            return 404, {}, b""
        if "/cereal/" in url:
            return 200, {}, json.dumps(AB_TAHIL).encode()
        raise OSError("uç nokta kapalı")                                            # bir ürün düşerse diğerleri okunur
    a, son = tmp_path / "a.duckdb", tmp_path / "piyasa-son.json"
    cumartesi = datetime(2026, 12, 12, 8, tzinfo=timezone.utc)
    assert od.piyasa(a, tmp_path / "o", son, now=cumartesi, opener=opener) is None and not istek
    cuma = datetime(2026, 12, 11, 8, tzinfo=timezone.utc)
    r = od.piyasa(a, tmp_path / "o", son, now=cuma, opener=opener)
    assert r["ab_piyasa"]["durum"] == "ok" and r["ab_piyasa"]["new"] == 1 and "okunamayan" in r["ab_piyasa"]["not"]
    assert son.exists() and "beginDate=" in next(u for u in istek if "/cereal/" in u)
    n = len(istek)
    assert od.piyasa(a, tmp_path / "o", son, now=cuma + timedelta(hours=4), opener=opener) is None and len(istek) == n


def test_piyasa_hic_okunamazsa_damga_yazilmaz(tmp_path):
    robots_gate.clear()

    def opener(url, headers):
        if url.endswith("robots.txt"):
            return 404, {}, b""
        raise OSError("kapalı")
    son = tmp_path / "piyasa-son.json"
    r = od.piyasa(None, tmp_path / "o", son, now=datetime(2026, 12, 11, 8, tzinfo=timezone.utc), opener=opener)
    assert r["ab_piyasa"]["durum"] == "erişilemedi" and not son.exists()


def test_kuresel_acik_veri_sunucuda_araligina_gore_okunur(tmp_path, monkeypatch):
    """Sunucu ilkesi: USDA PSD günlük, FAOSTAT haftalık, Eurostat aylık, dış ticaret 6 saatte bir; damga yalnız başarıda, kaynak başına."""
    cagri = []

    def collect(k, archive, out, opener=None, now=None):
        cagri.append(k)
        return {"source": k, "status": "failed" if k == "eurostat" else "ok", "records": [1], "note": ""}
    monkeypatch.setattr(od, "collect", collect)
    yazilan = []
    monkeypatch.setattr(od, "persist", lambda rep, archive: yazilan.append((rep["source"], rep["status"])) or {"new": 1, "total": 1})
    t0 = datetime(2026, 12, 13, 8, tzinfo=timezone.utc)
    r = od.kuresel(tmp_path / "a.duckdb", None, tmp_path, now=t0)
    assert cagri == ["psd", "fao", "eurostat", "ticaret"] and r["psd"]["new"] == 1 and r["eurostat"]["durum"] == "failed"
    assert not (tmp_path / "acik-veri-eurostat-son.json").exists()  # başarısız: sonraki döngü yeniden dener
    assert ("eurostat", "failed") in yazilan  # okunamayan kaynak da iz bırakır
    cagri.clear()
    r = od.kuresel(tmp_path / "a.duckdb", None, tmp_path, now=t0 + timedelta(hours=25))
    assert cagri == ["psd", "eurostat", "ticaret"] and r["fao"]["durum"] == "atlandi"  # FAOSTAT haftada bir


def test_ticaret_payi_arsivdeki_okuma_sayisindan_ilerler(tmp_path, monkeypatch):
    """Her okuma listenin sıradaki bölümünü alır; hiçbir şey okunamazsa kaynak "erişilemedi" olur ve sıra ilerlemez."""
    db, gorulen = tmp_path / "a.duckdb", []

    def topla(getir, konular, yillar, erisim, bekle=None):
        gorulen.append((tuple(konular), yillar))
        return ([] if len(gorulen) == 2 else [{**od.ticaret_aynasi._kayit(konular[0], yillar[0], "b", "ö", 5, "n", "https://x", erisim)}]), ["limon: HTTPError 429"]
    monkeypatch.setattr(od.ticaret_aynasi, "topla", topla)
    now = datetime(2026, 12, 23, tzinfo=timezone.utc)
    durum = []
    for i in range(4):
        rep = od.collect("ticaret", db, now=now + timedelta(hours=6 * i))
        durum.append(rep["status"])
        if rep["status"] == "ok":
            assert od.persist(rep, db)["new"] == 1 and "429" in rep["note"]
    assert durum == ["ok", "erişilemedi", "ok", "ok"]
    assert gorulen[1] == gorulen[2] and len({k for k, _ in gorulen}) == 3 and {y for _, y in gorulen} == {(2024, 2025)}


def _yedekli(kunye, zip_=None):
    """USDA cevap vermiyor; GitHub'daki kopya duruyor."""
    istek = []

    def opener(url, headers):
        istek.append(url)
        if "usda.gov" in url:
            raise TimeoutError("timed out")
        return 200, {}, json.dumps(kunye).encode() if url.endswith("-kunye.json") else (zip_ or psd_zip())
    opener.istek = istek
    return opener


def test_kaynak_cevap_vermezse_github_kopyasi_okunur(tmp_path, monkeypatch):
    """13-23 Aralık 2026: USDA sunucuya cevap vermedi, adım "ok" göründü. Artık günlük kopya okunur; kayıt asıl kaynağa aittir."""
    robots_gate.clear()
    now = datetime(2026, 12, 23, 9, tzinfo=timezone.utc)
    kunye = od.yedekle("psd", tmp_path / "y", opener=server(psd_zip()), now=now - timedelta(hours=5))
    assert kunye["kayit"] == 3 and (tmp_path / "y" / "psd_alldata_csv.zip").read_bytes() == psd_zip()
    robots_gate.clear()
    db = tmp_path / "a.duckdb"
    rep = od.collect("psd", db, opener=_yedekli(kunye), now=now)
    assert rep["status"] == "ok" and rep["file_status"] == "yeni" and len(rep["records"]) == 3 and "GitHub" in rep["note"]
    assert {r["source_url"] for r in rep["records"]} == {od.PSD_URL} and rep["file"]["url"] == od.PSD_URL
    od.persist(rep, db)
    robots_gate.clear()
    ikinci = _yedekli(kunye)
    rep = od.collect("psd", db, opener=ikinci, now=now + timedelta(hours=25))
    assert rep["status"] == "ok" and rep["file_status"] == "değişmedi" and not rep["records"]
    assert not any(u.endswith(".zip") for u in ikinci.istek if "github" in u)  # değişmeyen dosya indirilmez
    robots_gate.clear()


@pytest.mark.parametrize("bozuk, neden", [({"okundu": "2026-12-18T09:00+00:00"}, "18.12.2026"), ({"sha256": "0" * 64}, "özeti"),
                                          ({"url": "https://ornek.org/x.zip"}, "ornek.org")])
def test_bayat_ya_da_ozeti_tutmayan_kopya_kullanilmaz(tmp_path, bozuk, neden):
    robots_gate.clear()
    now = datetime(2026, 12, 23, 9, tzinfo=timezone.utc)
    kunye = {**od.yedekle("psd", tmp_path, opener=server(psd_zip()), now=now), **bozuk}
    robots_gate.clear()
    rep = od.collect("psd", opener=_yedekli(kunye), now=now)
    robots_gate.clear()
    assert rep["status"] == "erişilemedi" and neden in rep["note"] and not rep["records"]


def test_okunamayan_kaynak_iz_birakir(tmp_path, monkeypatch):
    """Hiç okunamayan kaynak da source_yield'a nedeniyle girer: motor bekçisi sessiz kaynağı böyle görür."""
    def dusuk(k, archive, out, opener=None, now=None):
        return {"source": k, "run_at": now.strftime("%Y%m%dT%H%M%SZ"), "status": "erişilemedi", "file": None, "records": [], "note": "TimeoutError: timed out"}
    monkeypatch.setattr(od, "collect", dusuk)
    db = tmp_path / "a.duckdb"
    od.kuresel(db, None, tmp_path, now=datetime(2026, 12, 23, tzinfo=timezone.utc))
    with od.open_archive_db(str(db), read_only=True) as c:
        satir = c.execute("SELECT source, status, note FROM source_yield ORDER BY source").fetchall()
    assert [r[0] for r in satir] == ["eurostat", "fao", "psd", "ticaret"] and {r[1:] for r in satir} == {("erişilemedi", "TimeoutError: timed out")}
    assert not list(tmp_path.glob("acik-veri-*-son.json"))


def test_yedek_is_akisi_yalniz_mainden_yazar():
    import yaml
    from pathlib import Path
    metin = (Path(__file__).resolve().parents[1] / ".github/workflows/acik-veri-yedek.yml").read_text(encoding="utf-8")
    adimlar = yaml.safe_load(metin)["jobs"]["yedek"]["steps"]
    koy = next(a for a in adimlar if "gh release" in a.get("run", ""))
    assert "refs/heads/main" in koy["if"] and "pull_request" in koy["if"] and "--latest=false" in koy["run"]
    assert "git push" not in metin and "secrets." not in metin and all(len(a["uses"].split("@")[1].split()[0]) == 40 for a in adimlar if "uses" in a)
    assert all(ad in koy["run"] for _, ad in od.YEDEK.values()) and od.YEDEK_TABAN.endswith("/veri-acik/")


def test_birincil_yol_dusunce_diger_resmi_adres_okunur():
    """Asıl zip yolu cevap vermezse aynı dosyanın diğer resmi yolu denenir."""
    robots_gate.clear()
    govde = psd_zip()

    def opener(url, headers):
        if url.endswith("robots.txt"):
            return 200, {}, b"User-agent: *\nAllow: /\n"
        if url == od.PSD_URL:
            raise TimeoutError("timed out")
        if url == od.PSD_URL_YEDEK:
            return 200, {"ETag": '"e2"'}, govde
        raise AssertionError(url)
    rep = od.collect("psd", opener=opener)
    robots_gate.clear()
    assert rep["status"] == "ok" and len(rep["records"]) == 3 and not rep["note"]


def test_release_yokken_depodaki_kopya_okunur(tmp_path, monkeypatch):
    """23 Aralık 2026: sunucu USDA'ya ulaşamadı, veri-acik Release 404 verdi. Depodaki kopya o boşluğu kapatır."""
    robots_gate.clear()
    klasor = tmp_path / "usda"
    kunye = od.yedekle("psd", klasor, opener=server(psd_zip()), now=datetime(2026, 12, 23, 9, tzinfo=timezone.utc))
    monkeypatch.setattr(od, "YEREL_KLASOR", klasor)

    def opener(url, headers):
        if url.endswith("robots.txt"):
            return 404, {}, b""
        if "usda.gov" in url:
            raise TimeoutError("timed out")
        err = OSError("HTTP Error 404: Not Found")
        err.code = 404
        raise err
    rep = od.collect("psd", opener=opener, now=datetime(2026, 12, 23, 16, tzinfo=timezone.utc))
    robots_gate.clear()
    assert kunye["kayit"] == 3 and rep["status"] == "ok" and len(rep["records"]) == 3
    assert "depodaki USDA kopyasından" in rep["note"] and "404" in rep["note"]
    assert {r["source_url"] for r in rep["records"]} == {od.PSD_URL}


def test_yedek_404_asil_hatayi_gizlemez(tmp_path):
    """Release 404 ve depoda kopya yoksa not hem USDA hatasını hem yedek 404'ü yazar."""
    robots_gate.clear()

    def opener(url, headers):
        if url.endswith("robots.txt"):
            return 404, {}, b""
        if "usda.gov" in url:
            raise TimeoutError("timed out")
        err = OSError("Not Found")
        err.code = 404
        raise err
    rep = od.collect("psd", opener=opener, now=datetime(2026, 12, 23, 16, tzinfo=timezone.utc))
    robots_gate.clear()
    assert rep["status"] == "erişilemedi" and not rep["records"]
    assert "TimeoutError" in rep["note"] and "404" in rep["note"]


def test_depodaki_psd_kopyasi_ayristirilir():
    """Depodaki kopya resmi zip'tir; Türkiye kaydı çıkar, sayı uydurulmaz."""
    from pathlib import Path
    klasor = Path(__file__).resolve().parents[1] / "datasets" / "usda"
    kunye = json.loads((klasor / "psd-kunye.json").read_text(encoding="utf-8"))
    raw = (klasor / "psd_alldata_csv.zip").read_bytes()
    import hashlib
    assert hashlib.sha256(raw).hexdigest() == kunye["sha256"] and kunye["url"] == od.PSD_URL
    assert kunye["publish_enabled"] is False
    rows = od.parse_psd(raw, "2026-12-23")
    assert len(rows) == kunye["kayit"] >= 3000
    assert {r["subject"] for r in rows} == set(od.PSD_COMMODITIES.values())
