import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tob_openalex as to  # noqa: E402

KURAL = {"kok_kurum": "I1", "alan_adlari": ["tarimorman.gov.tr", "tarim.gov.tr", "dsi.gov.tr"],
         "iliski_turleri": ["predecessor", "successor", "child"],
         "gruplar": {"tagem": ["arastirma.tarimorman.gov.tr"], "veteriner": ["vetkontrol."], "bagli_kurulus": ["dsi.gov.tr"]},
         "eski_adlar": ["Tarım ve Köyişleri Bakanlığı"],
         "adres_aramalari": [{"grup": "tmo", "ad": "TMO", "ifadeler": ["Toprak Mahsulleri Ofisi"]}]}
KOK = {"id": "https://openalex.org/I1", "display_name": "Ministry", "homepage_url": "https://www.tarimorman.gov.tr",
       "associated_institutions": [{"id": "https://openalex.org/I5", "relationship": "predecessor", "country_code": "TR"},
                                   {"id": "https://openalex.org/I9", "relationship": "related", "country_code": "TR"}]}
TR = [
    {**KOK, "works_count": 100, "lineage": ["https://openalex.org/I1"]},
    {"id": "https://openalex.org/I2", "display_name": "Enstitü", "works_count": 50, "homepage_url": "https://arastirma.tarimorman.gov.tr/zmmae",
     "lineage": ["https://openalex.org/I2"]},
    {"id": "https://openalex.org/I3", "display_name": "Vet", "works_count": 5, "homepage_url": "https://vetkontrol.tarim.gov.tr/pendik",
     "lineage": ["https://openalex.org/I3", "https://openalex.org/I1"]},
    {"id": "https://openalex.org/I4", "display_name": "TARSİM", "works_count": 6, "homepage_url": "https://www.tarsim.gov.tr", "lineage": []},
    {"id": "https://openalex.org/I5", "display_name": "Eski Bakanlık", "works_count": 7, "homepage_url": "https://www.ormansu.gov.tr", "lineage": []},
    {"id": "https://openalex.org/I6", "display_name": "DSİ", "works_count": 8, "homepage_url": "https://www.dsi.gov.tr", "lineage": []},
    {"id": "https://openalex.org/I9", "display_name": "Ticaret", "works_count": 9, "homepage_url": "https://ticaret.gov.tr", "lineage": []},
]


def work(i, kurumlar, doi=None, lic="cc-by", oa=True, pdf="https://x.org/a.pdf", yil=2020):
    return {"id": f"https://openalex.org/W{i}", "doi": f"https://doi.org/{doi}" if doi else None, "title": f"Başlık {i}",
            "publication_year": yil, "type": "article", "language": "tr",
            "primary_location": {"source": {"display_name": "Dergi"}}, "open_access": {"is_oa": oa, "oa_status": "gold"},
            "best_oa_location": {"license": lic, "pdf_url": pdf, "landing_page_url": "https://x.org/a"},
            "authorships": [{"author": {"display_name": "A. Yazar"}, "institutions": [{"id": f"https://openalex.org/{k}"} for k in kurumlar]}],
            "topics": [{"display_name": "Wheat"}], "is_retracted": False}


def test_kurum_secimi_alan_adi_soy_agaci_iliski_ve_ilgisiz_kurum_disarida():
    sec = {k["openalex"]: k for k in to.kurum_sec(TR, KOK, KURAL)}
    assert set(sec) == {"I1", "I2", "I3", "I5", "I6"}  # TARSİM (.tarsim.gov.tr) ve 'related' Ticaret alınmaz
    assert "kok" in sec["I1"]["secim"] and sec["I5"]["secim"] == ["iliskili_kurum"]
    assert sec["I3"]["secim"] == ["alan_adi", "soy_agaci"]
    assert (sec["I2"]["grup"], sec["I3"]["grup"], sec["I6"]["grup"], sec["I1"]["grup"]) == ("tagem", "veteriner", "bagli_kurulus", "bakanlik")


def test_uret_tekillestirir_adres_eslesmesi_eski_ad_kayit_yok_ve_nazik_istemci(tmp_path):
    istekler = []

    def opener(url):
        istekler.append(url)
        if "institutions/I1" in url:
            return KOK
        if "institutions?" in url and "search=" in url:
            return {"results": []}
        if "institutions?" in url:
            return {"results": TR}
        if "raw_affiliation_strings" in url:
            return {"meta": {"count": 2}, "results": [work(3, [], doi="10.1/c"), work(1, ["I2"], doi="10.1/a")]}
        if "publication_year%3A2020" in url or "publication_year:2020" in url:
            return {"meta": {"count": 3}, "results": [work(1, ["I1", "I2"], doi="10.1/a"), work(2, ["I6"], doi="10.1/A", lic=None),
                                                       work(4, ["I3"], oa=False, pdf=None, lic=None)]}
        return {"meta": {"count": 0}, "results": []}

    uyku = []
    ist = to.Istemci(opener=opener, uyku=uyku.append)
    c, kunyeler = to.uret(ist, {"aciklama": "x", "kural": KURAL}, "2026-12-13")
    assert all("mailto" not in u and "@" not in u for u in istekler)  # kişisel bilgi gönderilmez
    assert all("cursor" not in u for u in istekler)  # imleç (API anahtarı) kullanılmaz
    ids = {k["openalex"] for k in kunyeler}
    assert ids == {"W1", "W3", "W4"}  # W2 aynı DOI (büyük/küçük harf) → W1'e katıldı
    w1 = next(k for k in kunyeler if k["openalex"] == "W1")
    assert w1["kurumlar"] == ["I1", "I2", "I6"] and w1["ek_openalex"] == ["W2"] and w1["adres_eslesmesi"] == ["tmo"]
    w3 = next(k for k in kunyeler if k["openalex"] == "W3")
    assert w3["kurumlar"] == [] and w3["adres_eslesmesi"] == ["tmo"]
    assert c["eski_adlar_sonucu"] == [{"ad": "Tarım ve Köyişleri Bakanlığı", "sonuc": "kayıt yok"}]
    assert c["adres_aramalari_sonucu"] == [{"grup": "tmo", "ad": "TMO", "yayin": 2, "kurum_kaydinda_olmayan": 1}]
    o = c["ozet"]
    assert (o["benzersiz_kunye"], o["acik_pdf"], o["kapali"], o["cc_lisansli_pdf"], o["yalniz_adres_eslesmesi"]) == (3, 2, 1, 2, 1)
    to.yaz(c, kunyeler, tmp_path / "c.json", tmp_path / "k.jsonl.gz")
    assert to.oku(tmp_path / "k.jsonl.gz") == kunyeler
    assert gzip.open(tmp_path / "k.jsonl.gz").read() == gzip.open(tmp_path / "k.jsonl.gz").read()


def test_istemci_429_retry_after_ve_artan_bekleme():
    import urllib.error
    cagri = []

    def opener(url):
        cagri.append(url)
        if len(cagri) == 1:
            raise urllib.error.HTTPError(url, 429, "x", {"Retry-After": "7"}, None)
        if len(cagri) == 2:
            raise urllib.error.HTTPError(url, 503, "x", {}, None)
        return {"ok": 1}

    uyku = []
    assert to.Istemci(aralik=0, opener=opener, uyku=uyku.append).json("works") == {"ok": 1}
    assert uyku == [7.0, 4]


def test_depodaki_kunye_listesi_kaynakli_tarihli_ve_ozetle_tutarli():
    c = json.loads((ROOT / "config" / "tob_openalex.json").read_text(encoding="utf-8"))
    k = to.oku()
    assert c["kaynak"].startswith("https://api.openalex.org/") and c["uretildi"]
    assert c["ozet"]["benzersiz_kunye"] == len(k) == len({x["openalex"] for x in k})
    dois = [x["doi"].lower() for x in k if x["doi"]]
    assert len(dois) == len(set(dois))
    gruplar = {x["grup"] for x in c["kurumlar"]}
    assert {"bakanlik", "tagem", "bagli_kurulus", "veteriner"} <= gruplar
    assert {x["grup"] for x in c["adres_aramalari_sonucu"]} >= {"tmo", "tigem", "esk", "dsi"}
    assert not any("abstract" in x or "ozet" in x for x in k)  # özet metni depoya yazılmaz
