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


GTB_SAYFA = """<h3> 11.12.2026 -  Günlük Bülten Endeksi</h3><table><tr><th>Ürün Adı</th><th>En Az</th></tr>
<tr><td>BUĞDAY</td><td>17,635</td><td>17,906</td><td>17,887</td><td>4.078.500</td><td>KG</td><td>72.954.168,000</td>
<td>HTS HAZIR TACİR SATIŞI</td><td>2</td><td>Günlük İstatistik</td></tr>
<tr><td>ANTEP FIS.(SIRA İÇ)</td><td>1,175</td><td>1,175</td><td>1,175</td><td>1.000</td><td>KG</td><td>1.175.000,000</td>
<td>HTS HAZIR TACİR SATIŞI</td><td>1</td><td>Günlük İstatistik</td></tr>
<tr><td>BUZAĞI (DİŞİ)</td><td>40,750</td><td>87,800</td><td>79,233</td><td>21</td><td>ADET</td><td>1.663.900,000</td>
<td>HMS HAZIR MÜSTAHSİL SATIŞI</td><td>3</td><td>Günlük İstatistik</td></tr>
<tr><td>UYUŞMAYAN</td><td>5,000</td><td>5,000</td><td>5,000</td><td>10</td><td>KG</td><td>999.000,000</td>
<td>HMS</td><td>1</td><td>x</td></tr></table>"""
PTB_JSON = {"Bulten": [
    {"UrunAdi": "HUBUBAT", "MinFiyat": "0", "MaxFiyat": "0", "OrtFiyat": "0", "Miktar": "1107000", "IslTut": "19970059",
     "Satis": "HMS", "Birimi": "Kg"},
    {"UrunAdi": "KIRMIZI EKMEKLİK BUĞDAY (2.DERECE)", "MinFiyat": "19,96", "MaxFiyat": "19,96", "OrtFiyat": "19,96",
     "Miktar": "31000", "IslTut": "618760", "Satis": "HMS", "Birimi": "Kg"}]}


def _deger(rows, seri):
    return next((r["value"], r["unit"]) for r in rows if r["series"] == seri)


def test_borsa_fiyati_satis_tutariyla_dogrulanir():
    assert od.fiyat_okumasi("17,887", "4.078.500", "72.954.168,000") == "ondalık"
    assert od.fiyat_okumasi("79,233", "21", "1.663.900,000") == "binlik"       # aynı biçim, başka anlam
    assert od.fiyat_okumasi("5,000", "10", "999.000,000") is None
    rows = od.parse_gtb(GTB_SAYFA, "u", "2026-12-13")
    assert {r["period"] for r in rows} == {"2026-12-11"} and {r["region"] for r in rows} == {"Gaziantep"}
    assert _deger(rows, "BUĞDAY|HTS HAZIR TACİR SATIŞI|ortalama") == ("17.887", "TL/KG (satış tutarıyla doğrulandı)")
    assert _deger(rows, "ANTEP FIS.(SIRA İÇ)|HTS HAZIR TACİR SATIŞI|ortalama")[0] == "1175"
    assert _deger(rows, "BUZAĞI (DİŞİ)|HMS HAZIR MÜSTAHSİL SATIŞI|ortalama") == ("79233", "TL/ADET (satış tutarıyla doğrulandı)")
    v, b = _deger(rows, "UYUŞMAYAN|HMS|ortalama")
    assert v == "5,000" and "doğrulanamadı" in b                                  # tahmin yok: yazıldığı gibi
    assert _deger(rows, "BUZAĞI (DİŞİ)|HMS HAZIR MÜSTAHSİL SATIŞI|miktar") == ("21", "ADET")
    assert od.parse_gtb(GTB_SAYFA.replace("11.12.2026", "x"), "u", "d") == []


def test_polatli_json_grup_toplamlari_atlanir():
    rows = od.parse_ptb(PTB_JSON, "2026-12-11", "u", "2026-12-13")
    assert {r["series"].split("|")[0] for r in rows} == {"KIRMIZI EKMEKLİK BUĞDAY (2.DERECE)"}
    assert _deger(rows, "KIRMIZI EKMEKLİK BUĞDAY (2.DERECE)|HMS|ortalama") == ("19.96", "TL/KG (satış tutarıyla doğrulandı)")
    assert {r["region"] for r in rows} == {"Ankara (Polatlı)"} and {r["subject"] for r in rows} == {"wheat"}


def test_borsa_gunde_bir_okunur_ve_arsive_yazilir(tmp_path, monkeypatch):
    pytest.importorskip("duckdb")
    robots_gate.clear()
    istek = []

    def opener(url, headers):
        istek.append(url)
        if url.endswith("robots.txt"):
            return 404, {}, b""
        if "gtb.org.tr" in url:
            return 200, {}, GTB_SAYFA.encode()
        if "polatliborsa" in url:
            return 200, {}, json.dumps(PTB_JSON if "11.12.2026" in url else {"Bulten": []}).encode()
        raise OSError("adanatb kapalı")                                            # bir borsa erişilemez
    a, son = tmp_path / "a.duckdb", tmp_path / "borsa-son.json"
    t0 = datetime(2026, 12, 13, 8, tzinfo=timezone.utc)
    r = od.borsa(a, tmp_path / "o", son, now=t0, opener=opener)
    assert r["adanatb"]["durum"] == "erişilemedi" and r["gtb"]["new"] == 20 and r["ptb"]["new"] == 5
    assert son.exists()
    n = len(istek)
    assert od.borsa(a, tmp_path / "o", son, now=t0 + timedelta(hours=5), opener=opener) is None and len(istek) == n
    again = od.borsa(a, tmp_path / "o", son, now=t0 + timedelta(hours=25), opener=opener)
    assert again["gtb"]["new"] == 0 and again["ptb"]["new"] == 0                 # tekrar kayıt yok


def test_borsalar_hic_okunamazsa_damga_yazilmaz(tmp_path):
    robots_gate.clear()

    def opener(url, headers):
        raise OSError("ağ yok")
    son = tmp_path / "s.json"
    od.borsa(tmp_path / "a.duckdb", None, son, now=datetime(2026, 12, 13, tzinfo=timezone.utc), opener=opener)
    assert not son.exists()                                                        # sonraki döngü yeniden dener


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

MTB_PARCA = """<input type="submit" onclick="Export('11-12-2026')" value="PDF" />
<table><tr><th>Ürün Cinsi</th><th>En Az</th></tr>
<tr><td colspan="4"><b>BAKLİYAT VE MAMULLERİ</b></td><td><b>4,33 TL</b></td><td><b>135,53 TL</b></td><td><b>30,15 TL</b></td>
<td><b>11.985.567,00</b></td><td><b></b></td><td><b>361.339.041,43 TL</b></td><td><b></b></td><td><b>216</b></td></tr>
<tr class=" "><td colspan="4"><b>&nbsp;&nbsp;BEZELYE KEPEĞİ </b></td><td><b>9,75 TL</b></td><td><b>11,6 TL</b></td>
<td><b>10,35 TL</b></td><td><b>64.080,00</b></td><td><b>Kg</b></td><td><b>662.927,00 TL</b></td><td><b>TAC&#x130;R</b></td>
<td><b>3</b></td></tr>
<tr class=" text-success"><td colspan="4"><b>GENEL TOPLAM</b></td><td><b></b></td><td><b></b></td><td><b></b></td>
<td><b>31.362.809,00 Toplam</b></td><td><b></b></td><td><b>756.852.673,87 TL</b></td><td><b></b></td><td><b></b></td></tr></table>"""


def test_mersin_yalniz_yaprak_satir_ve_belge_tarihi():
    from datetime import date
    rows = od.parse_mtb(MTB_PARCA, date(2026, 12, 11), "u", "2026-12-13")
    assert {r["series"].split("|")[0] for r in rows} == {"BEZELYE KEPEĞİ"}          # grup ve genel toplam atlanır
    assert _deger(rows, "BEZELYE KEPEĞİ|TACİR|ortalama") == ("10.35", "TL/KG (satış tutarıyla doğrulandı)")
    assert _deger(rows, "BEZELYE KEPEĞİ|TACİR|miktar") == ("64080.00", "KG")
    assert {r["region"] for r in rows} == {"Mersin"} and {r["period"] for r in rows} == {"2026-12-11"}
    assert od.parse_mtb(MTB_PARCA, date(2026, 12, 12), "u", "d") == []                # belge tarihi istenen gün değil


def test_mersin_post_robots_ve_alan_denetimi():
    robots_gate.clear()
    istek = []

    def opener(url, headers):
        istek.append((url, headers.get("X-Yontem")))
        return (404, {}, b"") if url.endswith("robots.txt") else (200, {}, MTB_PARCA.encode())
    assert od._post("https://mersintb.org.tr/SecilenTarih/11-12-2026", od.HOSTS["mtb"], opener) == MTB_PARCA.encode()
    assert ("https://mersintb.org.tr/SecilenTarih/11-12-2026", "POST") in istek
    with pytest.raises(ValueError):
        od._post("https://baska.example/SecilenTarih/11-12-2026", od.HOSTS["mtb"], opener)
    robots_gate.clear()

    def yasak(url, headers):
        return (200, {}, b"User-agent: *\nDisallow: /") if url.endswith("robots.txt") else (200, {}, b"x")
    with pytest.raises(PermissionError):
        od._post("https://mersintb.org.tr/SecilenTarih/11-12-2026", od.HOSTS["mtb"], yasak)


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
    """Sunucu ilkesi: USDA PSD günlük, FAOSTAT haftalık, Eurostat aylık; damga yalnız başarıda, kaynak başına."""
    cagri = []

    def collect(k, archive, out, opener=None, now=None):
        cagri.append(k)
        return {"source": k, "status": "failed" if k == "eurostat" else "ok", "records": [1], "note": ""}
    monkeypatch.setattr(od, "collect", collect)
    monkeypatch.setattr(od, "persist", lambda rep, archive: {"new": 1, "total": 1})
    t0 = datetime(2026, 12, 13, 8, tzinfo=timezone.utc)
    r = od.kuresel(tmp_path / "a.duckdb", None, tmp_path, now=t0)
    assert cagri == ["psd", "fao", "eurostat"] and r["psd"]["new"] == 1 and r["eurostat"]["durum"] == "failed"
    assert not (tmp_path / "acik-veri-eurostat-son.json").exists()  # başarısız: sonraki döngü yeniden dener
    cagri.clear()
    r = od.kuresel(tmp_path / "a.duckdb", None, tmp_path, now=t0 + timedelta(hours=25))
    assert cagri == ["psd", "eurostat"] and r["fao"]["durum"] == "atlandi"  # FAOSTAT haftada bir
