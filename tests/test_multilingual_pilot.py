from app import multilingual_pilot as m
def test_language_not_inferred(monkeypatch):
    monkeypatch.setattr(m,"fetch_json",lambda *a:{"message":{"items":[{"DOI":"10.1/A","title":["Farm"],"language":"en"},{"DOI":"10.1/B","title":["Unknown"]}]}})
    r=m.discover("tr","tarım")
    assert r[0]["language_match"] is False
    assert r[1]["language_match"] is None
    assert all(not x["publishable"] for x in r)


def test_ham_get_kabul_basligi_xml_ve_json_kabul_eder(monkeypatch):
    """Europe PMC fullTextXML yalnız JSON kabul eden istekte HTTP 406 döndürür (13 Aralık 2026)."""
    from app import multilingual_pilot as mp
    gorulen = {}

    class Yanit:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, n):
            return b"<article/>"

    def sahte(req, timeout):
        gorulen["accept"], gorulen["ua"], gorulen["timeout"] = req.get_header("Accept"), req.get_header("User-agent"), timeout
        return Yanit()

    monkeypatch.setattr(mp._ureq, "urlopen", sahte)
    assert mp._ham_get("https://www.ebi.ac.uk/europepmc/webservices/rest/PMC1/fullTextXML") == b"<article/>"
    assert gorulen["accept"].startswith("application/json") and "application/xml" in gorulen["accept"]
    assert gorulen["ua"] == mp.AGENT and gorulen["timeout"] == 90  # Europe PMC yavaş yanıt veriyor
    mp._ham_get("https://api.openalex.org/works")
    assert gorulen["timeout"] == 45
