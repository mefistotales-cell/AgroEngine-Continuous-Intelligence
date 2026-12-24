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


def test_retry_after_http_tarihi_ve_devre_kesici():
    import io
    import urllib.error as ue
    from datetime import datetime, timedelta, timezone
    from email.utils import format_datetime

    import pytest
    from app import multilingual_pilot as mp
    from app import robots_gate
    robots_gate.clear()
    ileri = format_datetime(datetime.now(timezone.utc) + timedelta(seconds=12), usegmt=True)
    assert 10 <= mp.retry_after_sn(ileri, 2) <= 12 and mp.retry_after_sn("7", 2) == 7 and mp.retry_after_sn("bozuk", 2) == 2
    istek = []

    def get(url):
        istek.append(url)
        raise ue.HTTPError(url, 429, "Too Many", {"Retry-After": "1"}, io.BytesIO(b""))
    ist = mp.Istemci(get=get, robots_get=lambda u: b"User-agent: *\nAllow: /\n", sleep=lambda s: None, clock=lambda: 0.0)
    for _ in range(mp.KESICI_ESIK):
        with pytest.raises(mp.Erisilemedi, match="sürdü"):
            ist.json("https://api.example.org/a")
    n = len(istek)
    with pytest.raises(mp.Erisilemedi, match="devre kesici"):
        ist.json("https://api.example.org/b")
    assert len(istek) == n  # kesici açıkken hosta istek gitmez


def test_uzun_bekletilen_dizin_beklenmez_dinlenince_donulur():
    """24 Aralık 2026: otuz saniyelik beklemeler döngünün süresini yedi, 38 hipotezin hiçbiri sınanamadı."""
    import io
    import urllib.error as ue

    import pytest
    from app import multilingual_pilot as mp
    from app import robots_gate
    robots_gate.clear()
    saat, uyku, istek = [0.0], [], []

    def get(url):
        istek.append(url)
        if saat[0] < 30:
            raise ue.HTTPError(url, 429, "Too Many", {"Retry-After": "30"}, io.BytesIO(b""))
        return b"{}"
    ist = mp.Istemci(get=get, robots_get=lambda u: b"User-agent: *\nAllow: /\n", sleep=uyku.append, clock=lambda: saat[0], sabir=4)
    for _ in range(3):
        with pytest.raises(mp.Erisilemedi):
            ist.json("https://api.example.org/a")
    assert len(istek) == 1 and not uyku, "bekletme süresince ne beklenir ne istek gider"
    saat[0] = 31.0
    assert ist.json("https://api.example.org/a") == {}
