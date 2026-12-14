"""Resmî API kanalları ve Eurostat tarım süzgeci (ağsız)."""
import json

import pytest

from app import api_kanallari as ak
from app import robots_gate
from app import source_intake as si

GUN = "2026-12-13"
WB = {"total": 2, "documents": {
    "D1": {"docdt": "2026-12-10T00:00:00Z", "display_title": "Agricultural Productivity Report",
           "url": "http://documents.worldbank.org/curated/en/1", "abstracts": {"cdata!": "Farm output"}},
    "D2": {"docdt": "2025-01-01T00:00:00Z", "display_title": "Eski rapor", "url": "http://documents.worldbank.org/curated/en/2"},
    "facets": {}}}
OA = {"results": [{"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1/x", "display_name": "Wheat yield",
                   "publication_date": "2026-12-12"},
                  {"id": "https://openalex.org/W2", "doi": None, "display_name": "", "publication_date": "2026-12-12"}]}


def test_request_urls_are_bounded_and_keyless():
    wb = ak.istek("worldbank_wds", GUN)
    assert wb.startswith("https://search.worldbank.org/api/v3/wds?") and "strdate=2026-11-13" in wb
    oa = ak.istek("openalex", GUN)
    assert "from_publication_date:2026-12-06" in oa and "topics.field.id:11" in oa and "key" not in oa
    with pytest.raises(ValueError):
        ak.istek("bilinmeyen", GUN)


def test_rows_https_and_required_fields():
    wb = ak.satirlar("worldbank_wds", json.dumps(WB).encode())
    assert wb[0]["link"] == "https://documents.worldbank.org/curated/en/1" and wb[0]["summary"] == "Farm output"
    oa = ak.satirlar("openalex", json.dumps(OA).encode())
    assert [r["link"] for r in oa] == ["https://doi.org/10.1/x"]  # başlıksız kayıt atılır
    with pytest.raises(ValueError):
        ak.satirlar("openalex", b"<html>")


def test_read_api_uses_window_and_robots(monkeypatch):
    robots_gate.clear()
    monkeypatch.setattr(si, "fetch_robots", lambda u: (b"User-agent: *\nAllow: /\n", u))
    monkeypatch.setattr(si, "fetch", lambda url, hosts, accept=None, truncate=False: (json.dumps(WB).encode(), url))
    src = {"name": "World Bank", "region": "Dünya", "language": "en", "topics": ["economics"],
           "homepage": "https://worldbank.org/", "api": "worldbank_wds"}
    r = si.read_once(src, GUN)
    assert r["status"] == "ok" and r["method"] == "api" and [i["title"] for i in r["items"]] == ["Agricultural Productivity Report"]
    robots_gate.clear()
    monkeypatch.setattr(si, "fetch_robots", lambda u: (b"User-agent: *\nDisallow: /api/\n", u))
    assert si.read_once(src, GUN)["status"] == "failed"  # robots yasaklarsa istek gönderilmez
    robots_gate.clear()


def test_eurostat_filter_keeps_only_agriculture_datasets():
    src = {"name": "Eurostat", "region": "Avrupa", "language": "en", "topics": ["economics"], "filter": "eurostat_tarim"}
    tarim = si.build_item(src, GUN, "https://ec.europa.eu/eurostat/databrowser/product/page/APRO_CPSH1",
                          'APRO_CPSH1 - "Dataset: updated data"', "2026-12-12 11:00:00.0", "Crop production in EU standard humidity")
    assert tarim["title"] == "Eurostat veri güncellemesi: APRO_CPSH1 — Crop production in EU standard humidity"
    assert si.build_item(src, GUN, "https://ec.europa.eu/eurostat/databrowser/product/page/LFSQ_X",
                         'LFSQ_EGAN - "Dataset: updated data"', "2026-12-12 11:00:00.0", "Employment") is None


def test_openalex_turkiye_ve_turkce_kanallari():
    tr, turkce = ak.istek("openalex_tr", "2026-12-13"), ak.istek("openalex_turkce", "2026-12-13")
    assert "authorships.countries:TR," in tr and "language:tr," in turkce
    assert all("topics.field.id:11," in u and "from_publication_date:2026-12-06" in u for u in (tr, turkce))
    assert "countries" not in ak.istek("openalex", "2026-12-13")          # dünya kanalı değişmedi
    assert ak.satirlar("openalex_turkce", json.dumps(OA).encode())[0]["link"] == "https://doi.org/10.1/x"


def test_openalex_dergi_issn_ile_ve_zorunlu():
    u = ak.istek("openalex_dergi", GUN, {"issn": "1300-011X"})
    assert "primary_location.source.issn:1300-011X" in u and "from_publication_date:2026-11-13" in u and "topics.field" not in u
    for kotu in (None, {}, {"issn": "1300011X"}, {"issn": "1300-011X,language:tr"}):   # süzgece ek koşul sokulamaz
        with pytest.raises(ValueError):
            ak.istek("openalex_dergi", GUN, kotu)
    assert ak.istek("openalex", GUN, {"issn": "1300-011X"}) == ak.istek("openalex", GUN)  # diğer kanallar kaydı kullanmaz


def test_dergi_kayitlari_tekil_issn_ve_semada_zorunlu():
    import json as _j
    from pathlib import Path
    jsonschema = pytest.importorskip("jsonschema")
    kok = Path(__file__).resolve().parents[1]
    reg = _j.loads((kok / "config/global_sources.json").read_text(encoding="utf-8"))
    dergi = [s for s in reg if s.get("api") == "openalex_dergi"]
    assert len(dergi) >= 29 and len({s["issn"] for s in dergi}) == len(dergi)
    sema = _j.loads((kok / "config/schemas/global_sources.schema.json").read_text(encoding="utf-8"))
    eksik = {k: v for k, v in dergi[0].items() if k != "issn"}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate([eksik], sema)


def test_openalex_kurum_kimlik_ile_ve_zorunlu():
    u = ak.istek("openalex_kurum", GUN, {"openalex_kurum": "I55931168"})
    assert "authorships.institutions.lineage:I55931168," in u and "topics.field.id:11," in u
    assert "from_publication_date:2026-11-13" in u and "type:article" in u
    for kotu in (None, {}, {"openalex_kurum": "55931168"}, {"openalex_kurum": "I1,language:tr"}):  # süzgece ek koşul sokulamaz
        with pytest.raises(ValueError):
            ak.istek("openalex_kurum", GUN, kotu)
    assert ak.satirlar("openalex_kurum", json.dumps(OA).encode())[0]["link"] == "https://doi.org/10.1/x"


def test_universite_kayitlari_tekil_kurum_haftalik_ve_semada_zorunlu():
    import json as _j
    from pathlib import Path
    jsonschema = pytest.importorskip("jsonschema")
    kok = Path(__file__).resolve().parents[1]
    reg = _j.loads((kok / "config/global_sources.json").read_text(encoding="utf-8"))
    kurum = [s for s in reg if s.get("api") == "openalex_kurum"]
    assert len(kurum) >= 33 and len({s["openalex_kurum"] for s in kurum}) == len(kurum)
    assert all(s["okuma_gunu"] and s["homepage"] == f"https://openalex.org/{s['openalex_kurum']}" for s in kurum)
    sema = _j.loads((kok / "config/schemas/global_sources.schema.json").read_text(encoding="utf-8"))
    eksik = {k: v for k, v in kurum[0].items() if k != "openalex_kurum"}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate([eksik], sema)

def test_wp_json_kaydin_alan_adinda_ve_html_temizlenir():
    u = ak.istek("wp_json", GUN, {"homepage": "https://www.tzob.org.tr/"})
    assert u.startswith("https://www.tzob.org.tr/wp-json/wp/v2/posts?") and "after=2026-11-13T00%3A00%3A00" in u
    for kotu in (None, {}, {"homepage": "http://www.tzob.org.tr/"}, {"homepage": "https://u:p@x.org/"}):
        with pytest.raises(ValueError):
            ak.istek("wp_json", GUN, kotu)
    govde = json.dumps([{"date": "2026-12-10T18:33:50", "link": "https://www.tzob.org.tr/a/",
                         "title": {"rendered": "Manisa&#8217;da <b>zeytin</b>"}, "excerpt": {"rendered": "<p>Özet</p>"}},
                        {"date": "", "link": "https://www.tzob.org.tr/b/", "title": {"rendered": "Tarihsiz"}}]).encode()
    s = ak.satirlar("wp_json", govde)
    assert s == [{"link": "https://www.tzob.org.tr/a/", "title": "Manisa’da zeytin", "stamp": "2026-12-10T18:33:50",
                  "summary": "Özet"}]                                                # tarihsiz yazı alınmaz
    assert ak.satirlar("wp_json", b'{"code": "rest_forbidden"}') == []


def test_haftalik_kaynak_yalniz_okuma_gununde_istek_gonderir(monkeypatch):
    istek = []
    monkeypatch.setattr(si, "read_api", lambda s, d, h: istek.append(d) or {"name": s["name"], "status": "ok", "items": []})
    s = {"name": "Dergi", "homepage": "https://openalex.org/S1", "api": "openalex_dergi", "issn": "1300-011X", "okuma_gunu": "pazartesi"}
    r = si.read_once(s, "2026-12-13")                                              # pazar
    assert r["status"] == "ok" and r["items"] == [] and "pazartesi" in r["atlandi"] and istek == []
    assert si.read_once(s, "2026-12-14")["status"] == "ok" and istek == ["2026-12-14"]   # pazartesi okunur
    assert si.haftalik_atla({"name": "x"}, "2026-12-13") is None                   # alan yoksa her gün


RG_ORNEK = """<span style="font-weight: bold">YÖNETMELİKLER</span>
<p><a href="20261211-3.htm" style="text-decoration: none"><span class="Normal1"><font size="1">––&nbsp; </font></span>
<font size="1">5300 Sayılı Tarım Ürünleri Lisanslı
Depoculuk Kanununun Uygulanmasına Dair Yönetmelik</font></a></p>
<span style="font-weight: bold">TEBLİĞLER</span>
<p><a href="20261211-4.pdf"><font>––&nbsp; </font><font>Gıda Tebliği</font></a></p>
<a href="http://www.resmigazete.gov.tr/main.aspx?home=x">a - Yargı İlânları</a><a href="20261211.pdf">Tam metin</a>"""


def test_resmi_gazete_icindekiler_satirlari():
    from app import api_kanallari as ak
    assert ak.istek("resmi_gazete", "2026-12-11") == "https://www.resmigazete.gov.tr/eskiler/2026/12/20261211.htm"
    s = ak.satirlar("resmi_gazete", RG_ORNEK.encode("windows-1254"))
    assert [r["title"] for r in s] == ["5300 Sayılı Tarım Ürünleri Lisanslı Depoculuk Kanununun Uygulanmasına Dair Yönetmelik",
                                       "Gıda Tebliği"]  # ilân ve tam metin bağlantıları madde değil
    assert s[0] == {"link": "https://www.resmigazete.gov.tr/eskiler/2026/12/20261211-3.htm", "title": s[0]["title"],
                    "stamp": "2026-12-11", "summary": "YÖNETMELİKLER"}
    assert s[1]["summary"] == "TEBLİĞLER"


def test_gunluk_kaynak_gunde_tek_dongude_okunur():
    from app import source_intake as si
    s = {"name": "x", "okuma_gunu": "gunluk"}
    assert si.haftalik_atla(s, "2026-12-13", saat=4) is None and si.haftalik_atla(s, "2026-12-14", saat=7) is None
    for saat in (0, 3, 8, 12, 16, 20):
        r = si.haftalik_atla(s, "2026-12-13", saat=saat)
        assert r["status"] == "ok" and r["items"] == [] and r["method"] == "gunluk"


def test_nsf_odul_tarihi_ve_baglantisi():
    u = ak.istek("nsf_odul", GUN)
    assert u.startswith("https://api.nsf.gov/services/v1/awards.json?") and "dateStart=11/13/2026" in u
    assert "dateEnd=12/13/2026" in u and "api_key" not in u.lower()
    govde = json.dumps({"response": {"award": [
        {"id": "2612345", "title": "Soil microbiome and crop yield", "date": "12/09/2026"},
        {"id": "x1", "title": "Geçersiz kimlik", "date": "12/09/2026"},
        {"id": "2612346", "title": "Tarihsiz", "date": ""}]}}).encode()
    assert ak.satirlar("nsf_odul", govde) == [
        {"link": "https://www.nsf.gov/awardsearch/showAward?AWD_ID=2612345", "title": "Soil microbiome and crop yield",
         "stamp": "2026-12-09", "summary": ""}]
    assert ak.satirlar("nsf_odul", b'{"response": {}}') == []
