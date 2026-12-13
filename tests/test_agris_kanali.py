"""AGRIS izinli kanalı: site haritası + kayıt sayfası (ağsız)."""
import pytest

from app import agris_kanali as ak
from app import robots_gate
from tests.test_erisim_onarim import AGRIS_ROBOTS

KAYIT = "https://agris.fao.org/search/en/providers/122535/records/65df0cc54c5aef494fdf419c"
SAYFA = """<html><head><meta name="citation_title" content="Wheat yield under deficit irrigation">
<meta name="citation_author" content="Yılmaz, A."><meta name="citation_author" content="Kaya, B.">
<meta name="citation_publication_date" content="2021"><meta name="citation_journal_title" content="Agric Water Manag">
<meta name="citation_issn" content="0378-3774"></head><body><div>Advanced Search</div><h1>Wheat yield under deficit irrigation</h1>
<div>2021</div><div>Yılmaz, A. | Kaya, B.</div><p>%s</p><div>Show more [+]</div><div>AGROVOC Keywords</div><ul><li>wheat</li>
<li>deficit irrigation</li></ul><div>Bibliographic information</div><div>Language</div><div>English</div><div>Type</div>
<div>Article</div><div>In AGRIS since:</div><div>2024-02-28</div><div>This bibliographic record has been provided by</div>
<div>National Agricultural Library</div><a href="https://dx.doi.org/10.1016/j.agwat.2021.1">DOI</a></body></html>""" % ("Ozet " * 60)


class SahteAg:
    def __init__(self, yanitlar):
        self.yanitlar, self.istenen = yanitlar, []

    def __call__(self, url, max_bytes, ilk_bayt=False):
        self.istenen.append(url)
        return self.yanitlar[url]


@pytest.fixture(autouse=True)
def robots(monkeypatch):
    robots_gate.clear()
    from app import source_intake
    monkeypatch.setattr(source_intake, "fetch_robots", lambda u: (AGRIS_ROBOTS, u))
    yield
    robots_gate.clear()


def test_record_parse_takes_only_what_page_says():
    k = ak.kayit_ayristir(KAYIT, SAYFA.encode())
    assert k["baslik"] == "Wheat yield under deficit irrigation" and k["yazarlar"] == ["Yılmaz, A.", "Kaya, B."]
    assert k["doi"] == "10.1016/j.agwat.2021.1" and k["agrovoc"] == ["wheat", "deficit irrigation"]
    assert k["dil"] == "English" and k["agris_tarihi"] == "2024-02-28" and k["saglayici"] == "National Agricultural Library"
    assert k["ozet"].startswith("Ozet") and k["kanit_degil"] and k["durum"] == "aday"
    bos = ak.kayit_ayristir(KAYIT, b"<html><body>Advanced Search</body></html>")
    assert bos["baslik"] is None and bos["doi"] is None and bos["agrovoc"] == []


def test_sitemap_parsing_and_incremental_harvest():
    idx = (b'<sitemapindex><sitemap><loc>https://agris.fao.org/sitemaps/agris_sitemap_122535_1.xml</loc></sitemap>'
           b'<sitemap><loc>https://agris.fao.org/sitemaps/agris_sitemap_122535_0.xml</loc></sitemap></sitemapindex>')
    harita = (f'<urlset><url><loc>{KAYIT}</loc><lastmod>2024-02-28T10:00:00Z</lastmod></url>'
              f'<url><loc>{KAYIT[:-1]}d</loc><lastmod>2026-12-01T10:00:00Z</lastmod></url><url><loc>kesik').encode()
    ag = SahteAg({ak.KOK + "/sitemap.xml": idx, "https://agris.fao.org/sitemaps/agris_sitemap_122535_0.xml": harita,
                  "https://agris.fao.org/sitemaps/agris_sitemap_122535_1.xml": b"<urlset></urlset>",
                  KAYIT[:-1] + "d": SAYFA.encode()})
    ist = ak.Istemci(ag=ag, uyku=lambda s: None)
    h = ak.site_haritalari(ist)
    assert list(h) == ["122535"] and h["122535"][0].endswith("_0.xml")
    kayitlar, hatalar = ak.hasat(ist, h, "122535", sonra="2025-01-01")
    assert [k["url"] for k in kayitlar] == [KAYIT[:-1] + "d"] and hatalar == []  # eski kayıt okunmadı (artımlı)


def test_search_is_never_requested_and_challenge_stops():
    ag = SahteAg({KAYIT: b"<html><title>Just a moment...</title></html>"})
    ist = ak.Istemci(ag=ag, uyku=lambda s: None)
    with pytest.raises(ak.Engellendi):
        ist.getir(KAYIT, 1000)
    with pytest.raises(ak.Engellendi):
        ist.getir("https://agris.fao.org/agris_ods/dump.zip", 1000)  # robots izin vermiyor: istek gönderilmez
    with pytest.raises(ValueError):
        ist.getir("https://example.org/x", 1000)
    assert ag.istenen == [KAYIT]


def test_interval_between_requests():
    uykular, t = [], [0.0]
    ag = SahteAg({KAYIT: SAYFA.encode()})
    ist = ak.Istemci(ag=ag, uyku=uykular.append, saat=lambda: t[0])
    ist.getir(KAYIT, 10**6)
    ist.getir(KAYIT, 10**6)
    assert uykular and uykular[-1] == pytest.approx(ak.ARALIK)
