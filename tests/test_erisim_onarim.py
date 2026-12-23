"""Aşama 4.1 erişim rehabilitasyonu: düzeltilen her hatanın geri gelmemesi için ağsız regresyon testleri."""
import io
import json
import urllib.request

import pytest

from app import erisim_denetimi as ed
from app import erisim_onarim as eo
from app import robots_gate as g
from app import source_intake as si

A = "AgroEngineResearch"
AGRIS_ROBOTS = b"""User-agent: *
Disallow: /

User-agent: *
Allow: /search/*/records/
Allow: /search/*?fields=*
Allow: /search/*?query=*
Allow: /sitemaps/
Allow: /sitemap.xml

Sitemap: https://agris.fao.org/sitemap.xml
"""


# --- RFC 9309 ayrıştırıcı -------------------------------------------------------------------------------------------

def test_rfc9309_merges_same_agent_groups_agris():
    r = g.evaluate(200, AGRIS_ROBOTS)
    assert r.can_fetch(A, "https://agris.fao.org/search/en?query=wheat")
    assert r.can_fetch(A, "https://agris.fao.org/search/en/providers/1/records/65df0cc54c5aef494fdf419c")
    assert r.can_fetch(A, "https://agris.fao.org/sitemaps/agris_sitemap_1_0.xml")
    assert not r.can_fetch(A, "https://agris.fao.org/")
    assert not r.can_fetch(A, "https://agris.fao.org/agris_ods/dump.zip")
    assert r.site_maps() == ["https://agris.fao.org/sitemap.xml"]


def test_rfc9309_wildcards_end_anchor_longest_match_and_tie():
    r = g.evaluate(200, b"User-agent: *\nDisallow: /*.pdf$\nDisallow: /ozel\nAllow: /ozel/acik\nDisallow: /esit\nAllow: /esit\n")
    assert not r.can_fetch(A, "https://a.org/belge.pdf")
    assert r.can_fetch(A, "https://a.org/belge.pdf?s=1")  # $ sonu bağlar
    assert not r.can_fetch(A, "https://a.org/ozel/x")
    assert r.can_fetch(A, "https://a.org/ozel/acik/x")  # en uzun eşleşme
    assert r.can_fetch(A, "https://a.org/esit")  # eşitlikte Allow
    assert r.can_fetch(A, "https://a.org/robots.txt")


def test_rfc9309_agent_specific_group_replaces_star():
    r = g.evaluate(200, b"User-agent: *\nDisallow: /\n\nUser-agent: AgroEngineResearch\nDisallow: /gizli\n")
    assert r.can_fetch(A, "https://a.org/haber")
    assert not r.can_fetch(A, "https://a.org/gizli/1")
    assert not r.can_fetch("BaskaBot", "https://a.org/haber")


def test_robots_empty_and_soft404_html_allow_but_block_page_denies():
    assert g.evaluate(200, b"", "text/html").can_fetch(A, "https://k.gov.tr/x")  # Kalkınma Kütüphanesi
    soft = g.evaluate(200, b"<!doctype html><html><head><title>EPDK</title></head><body>Haberler</body></html>", "text/html")
    assert soft.can_fetch(A, "https://www.epdk.gov.tr/x") and soft.kind == g.ALLOW_ALL
    for engel in (b"<html><title>Just a moment...</title></html>", b"<html>Erisim engellendi</html>",
                  b"<html><body>Access Denied</body></html>"):
        assert not g.evaluate(200, engel, "text/html").can_fetch(A, "https://a.org/")


def test_robots_unreachable_still_denies_all():
    assert not g.evaluate(None, detail="TimeoutError").can_fetch(A, "https://a.org/")
    assert not g.evaluate(503).can_fetch(A, "https://a.org/")
    assert g.evaluate(404).can_fetch(A, "https://a.org/")


# --- source_intake düzeltmeleri ------------------------------------------------------------------------------------

def test_https_upgrade():
    assert si.https_upgrade("http://www.argentina.gob.ar/inta") == "https://www.argentina.gob.ar/inta"
    assert si.https_upgrade("https://a.org/x") == "https://a.org/x"
    assert si.https_upgrade("http://u:p@a.org/") == "http://u:p@a.org/"
    assert si.https_upgrade("http://a.org:8080/") == "http://a.org:8080/"


def test_redirect_upgrades_http_on_approved_host_and_names_target():
    h = si.Redirect({"a.org"})
    req = urllib.request.Request("https://a.org/x")
    new = h.redirect_request(req, io.BytesIO(), 301, "Moved", {}, "http://a.org/y")
    assert new.full_url == "https://a.org/y"
    with pytest.raises(ValueError, match="https://b.org/z"):
        h.redirect_request(req, io.BytesIO(), 301, "Moved", {}, "https://b.org/z")


def test_robots_redirect_follows_other_host_per_rfc():
    h = si.RobotsRedirect()
    req = urllib.request.Request("https://allaboutfeed.net/robots.txt")
    new = h.redirect_request(req, io.BytesIO(), 301, "Moved", {}, "https://www.foodagribusiness.world/robots.txt")
    assert new.full_url == "https://www.foodagribusiness.world/robots.txt"
    assert h.max_redirections == 5


def test_fetch_sends_accept_header_and_truncates_only_when_asked(monkeypatch):
    seen = {}

    class Yanit(io.BytesIO):
        url = "https://a.org/"

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class Acici:
        def open(self, req, timeout):
            seen["accept"], seen["timeout"] = req.get_header("Accept"), timeout
            return Yanit(b"x" * 2_000_010)

    monkeypatch.setattr(si.urllib.request, "build_opener", lambda *a: Acici())
    raw, _ = si.fetch("https://a.org/", {"a.org"}, accept=si.ACCEPT_HTML, truncate=True)
    assert len(raw) == 2_000_000 and "text/html" in seen["accept"] and seen["timeout"] == si.TIMEOUT
    with pytest.raises(ValueError, match="too large"):
        si.fetch("https://a.org/", {"a.org"})
    assert "rss" in seen["accept"]  # Drovers: başlıksız istek 403 alıyordu


def test_truncated_feed_recovers_complete_items_mpob():
    raw = (b'<?xml version="1.0"?><rss><channel><item><title>Palm oil</title><link>https://m.gov.my/a</link>'
           b'<pubDate>Sun, 13 Dec 2026 10:00:00 GMT</pubDate></item><item><title><![CDATA[kesik')
    root = si.feed_root(raw)
    assert [e.findtext("title") for e in root.iter("item")] == ["Palm oil"]
    with pytest.raises(Exception):
        si.feed_root(b"<html>bozuk")


def test_guessed_feed_needs_robots_permission(monkeypatch):
    g.clear()
    monkeypatch.setattr(si, "fetch_robots", lambda u: (b"User-agent: *\nDisallow: /rss.xml\n", u))
    monkeypatch.setattr(si, "fetch", lambda *a, **k: (_ for _ in ()).throw(AssertionError("istenmemeli")))
    r = si.read_once({"name": "X", "homepage": "https://a.org/", "feed_url": "https://a.org/rss.xml", "_robots_kontrol": True,
                      "topics": ["production"], "language": "en", "region": "Dünya"}, "2026-12-13")
    assert r["status"] == "failed" and "robots" in r["error"]
    g.clear()


# --- onarım zinciri ------------------------------------------------------------------------------------------------

SRC = {"name": "X", "homepage": "https://maff.go.jp/", "feed_url": None, "topics": ["production"], "language": "en",
       "region": "Asya"}


def _okuyucu(calisan):
    calls = []

    def oku(k, day):
        calls.append((k["homepage"], k.get("feed_url")))
        if (k["homepage"], k.get("feed_url")) in calisan:
            return {"name": k["name"], "status": "ok", "feed_url": k.get("feed_url"), "items": [{"t": 1}]}
        return {"name": k["name"], "status": "failed", "error": "HTTP Error 404", "items": []}
    return oku, calls


def test_name_problem_tries_alternate_host_paths_first():
    ilk = {"status": "robots_unavailable_or_disallowed", "error": "robots disallows homepage: erişilemez (bağlantı yok: "
           "gaierror: [Errno -5] No address associated with hostname)"}
    oku, calls = _okuyucu({("https://www.maff.go.jp/", "https://www.maff.go.jp/rss.xml")})
    r = eo.onar(SRC, "2026-12-13", ilk, oku, bilinen={}, uyku=lambda s: None)
    assert r["status"] == "ok" and r["onarim"]["yol"] == "akis_yolu"
    assert r["onarim"]["oneri"] == {"name": "X", "degisiklik": {"homepage": "https://www.maff.go.jp/",
                                                                 "feed_url": "https://www.maff.go.jp/rss.xml"}}
    assert all("//maff.go.jp" not in (f or "") for _, f in calls[1:])  # bozuk ada yol denenmedi
    assert r["homepage"] == "https://www.maff.go.jp/"


def test_transient_error_retries_once_then_stops_on_same_server():
    ilk = {"status": "failed", "error": "The read operation timed out"}
    oku, calls = _okuyucu(set())
    uykular = []
    r = eo.onar({**SRC, "homepage": "https://www.tuik.gov.tr/"}, "d", ilk, oku, bilinen={}, uyku=uykular.append)
    assert [c[0] for c in calls] == ["https://www.tuik.gov.tr/"] and uykular == [3]
    assert r["status"] == "failed" and r["cozum"]["sinif"] == "zaman_asimi" and "sunucu" in r["cozum"]["oneri"].lower()


def test_real_disallow_is_respected_no_guessing():
    ilk = {"status": "robots_unavailable_or_disallowed", "error": "robots disallows homepage: robots.txt okundu"}
    oku, calls = _okuyucu(set())
    r = eo.onar(SRC, "d", ilk, oku, bilinen={})
    assert calls == [] and r["cozum"]["sinif"] == "robots"


def test_moved_publisher_and_known_good_feed():
    ilk = {"status": "robots_unavailable_or_disallowed",
           "error": "robots disallows homepage: erişilemez (bağlantı yok: ValueError: Redirect outside approved publisher: "
                    "https://www.foodagribusiness.world/dairy)"}
    oku, _ = _okuyucu({("https://www.foodagribusiness.world/dairy", None)})
    r = eo.onar({**SRC, "homepage": "https://dairyglobal.net/"}, "d", ilk, oku, bilinen={})
    assert r["onarim"]["yol"] == "tasinmis"
    oku, _ = _okuyucu({("https://a.org/", "https://a.org/eski.xml")})
    r = eo.onar({**SRC, "homepage": "https://a.org/"}, "d", {"status": "no_feed_discovered"}, oku,
                bilinen={"X": "https://a.org/eski.xml"})
    assert r["onarim"]["yol"] == "bilinen_iyi"


def test_attempt_limit_and_report_never_changes_registry():
    oku, calls = _okuyucu(set())
    r = eo.onar({**SRC, "homepage": "https://a.org/", "feed_url": "https://a.org/f"}, "d",
                {"status": "failed", "error": "HTTP Error 404"}, oku, bilinen={})
    assert len(calls) <= eo.EN_COK_DENEME and r["onarim_denemeleri"]
    rap = eo.rapor([r, {"name": "Y", "status": "ok", "onarim": {"yol": "akis_yolu", "onceki_hata": "x",
                                                               "oneri": {"name": "Y", "degisiklik": {"feed_url": "f"}}}}], "d")
    assert rap["kayit_degistirildi"] is False and rap["calisan"] == 1 and rap["kayit_onerileri"][0]["name"] == "Y"
    assert rap["cozumsuz"][0]["cozum"]["sinif"] == "http_404"


def test_memory_streaks_and_known_good(tmp_path, monkeypatch):
    import duckdb
    db_path = tmp_path / "research.duckdb"
    with duckdb.connect(str(db_path)) as db:
        eo.hafiza_yaz(db, [{"name": "A", "status": "ok", "feed_url": "https://a.org/rss", "homepage": "https://a.org/"},
                           {"name": "B", "status": "failed", "error": "HTTP Error 403"}], "2026-12-13 00:00:00")
        eo.hafiza_yaz(db, [{"name": "A", "status": "failed", "error": "timeout"},
                           {"name": "B", "status": "failed", "error": "HTTP Error 403"}], "2026-12-13 01:00:00")
        rows = dict((r[0], r[1:]) for r in db.execute("SELECT name, feed_url, ok_streak, fail_streak FROM erisim_hafizasi").fetchall())
    assert rows["A"] == ("https://a.org/rss", 0, 1)  # son çalışan akış unutulmaz
    assert rows["B"] == (None, 0, 2)
    assert eo.bilinen_iyi(str(db_path)) == {"A": "https://a.org/rss"}


# --- erişim denetimi sınıflandırması -------------------------------------------------------------------------------

def test_block_detection_and_classification():
    assert ed.engel_mi({"durum": 403, "baslik": {"cf-mitigated": "challenge"}, "govde": b""}) == "Cloudflare bot doğrulaması"
    assert ed.engel_mi({"durum": 200, "baslik": {}, "govde": b"<html>ok</html>"}) is None
    o = ed._sinifla({"ad": "X", "ana_sayfa": "https://x.org/", "hat": {"durum": "failed"}, "dns": {"ok": False},
                     "dns_alt": {"ok": False}})
    assert o["taraf"] == "karsi_taraf" and "DNS" in o["teshis"]


def test_data_addresses_cover_inventory_and_mark_api():
    adresler = ed.veri_adresleri()
    assert any("power.larc.nasa.gov" in u for u in adresler)
    assert ed.kanal("https://quickstats.nass.usda.gov/api") == "api_veri" and ed.kanal("https://www.tmo.gov.tr/") == "sayfa"


# --- kayıt düzeltmeleri geri alınmasın -----------------------------------------------------------------------------

def test_verified_registry_fixes_stay():
    reg = {s["name"]: s for s in json.load(open("config/global_sources.json"))}
    assert reg["USDA AMS"]["feed_url"] == "https://www.ams.usda.gov/rss.xml"  # ams.usda.gov sertifikası süresi dolmuş
    assert reg["MAFF Japan"]["homepage"] == "https://www.maff.go.jp/"  # maff.go.jp DNS yok
    assert reg["ICAR India"]["homepage"] == "https://icar.org.in/"
    assert reg["WATT Poultry"]["feed_url"] == "https://www.wattagnet.com/rss"
    # Genel hükümet akışı yerine kurumun kendi listesi (23 Aralık 2026): süzgeç ancak liste INTA'nınsa kalkabilir.
    assert reg["INTA"].get("filter") == "agri_only" or reg["INTA"]["liste_url"] == "https://www.argentina.gob.ar/inta/noticias"
    assert reg["INTA"]["feed_url"] is None
