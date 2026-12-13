"""Neden kaynak kataloğu: şema, kilitli kararlar, ağsız erişim sınaması."""
import csv
import json
import ssl
import urllib.error
import urllib.request
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit

import pytest

jsonschema = pytest.importorskip("jsonschema")
from app import cause_sources as cs

ROOT = Path(__file__).resolve().parents[1]
CATALOG = cs.load()
SCHEMA = json.loads((ROOT / "config/schemas/cause_sources.schema.json").read_text(encoding="utf-8"))
LOGIN = {"cds.climate.copernicus.eu", "data.tuik.gov.tr", "veriportali.tuik.gov.tr"}
FIRST_BATCH = {
    "1": ("2025", "Kiraz"),
    "3": ("2025", "Kayısı"),
    "4": ("2025", "Şeftali"),
    "11": ("2010", "Yonca"),
    "14": ("2020", "Bezelye"),
    "15": ("2022", "Ayçiçeği"),
    "20": ("2025", "Mercimek"),
    "27": ("2010", "Korunga"),
    "28": ("2025", "Arpa"),
    "30": ("2022", "Arpa"),
}


def _allow(url, timeout):
    if url.endswith("/robots.txt"):
        return 200, b"User-agent: *\nAllow: /\n", url
    return 200, b"ok", url


def test_catalog_matches_locked_rules():
    assert cs.problems(CATALOG) == []
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    jsonschema.validate(CATALOG, SCHEMA)
    assert CATALOG["publish_enabled"] is False
    assert CATALOG["rules"]["ai_writes_causes"] is False
    assert CATALOG["rules"]["explained_confidence"] == ["G3", "G4"]
    assert CATALOG["rules"]["news_max_confidence"] == "G1"
    assert CATALOG["rules"]["no_source_sentence"] == "neden bilinmiyor"
    assert CATALOG["rules"]["copernicus_account"] is False
    assert CATALOG["rules"]["cimer_send"] is False
    assert {s["id"] for s in CATALOG["sources"]} >= {
        "mgm-yillik-iklim-2025", "nasa-power", "copernicus-era5-land", "open-meteo-historical",
        "bakanlik-bitkisel-uretim-2025", "tuik-gecmis-yil-revizyonlari", "tuik-bilgi-edinme",
    }


def test_no_measurements_login_portals_or_cause_fields():
    assert "duckdb" not in (ROOT / "app/cause_sources.py").read_text(encoding="utf-8")
    climate = {s["origin_id"] for s in CATALOG["sources"] if "iklim_ozet" in s["uses"]}
    assert climate == {"mgm", "nasa"}
    for src in CATALOG["sources"]:
        assert "quote" not in src
        host = (urlsplit(src["url"]).hostname or "") if src["url"] else ""
        assert host not in {"data.tuik.gov.tr", "veriportali.tuik.gov.tr"}
        if host in LOGIN:
            assert src["probe"] is False
        if src["news"]:
            assert src["confidence_ceiling"] in {"G0", "G1"}
    by_id = {s["id"]: s for s in CATALOG["sources"]}
    assert by_id["copernicus-era5-land"]["uses"] == ["hesap_yok"]
    assert by_id["open-meteo-historical"]["uses"] == ["kullanilmaz"]
    assert by_id["faostat"]["origin_id"] == "tuik"
    assert by_id["bakanlik-bitkisel-uretim-2025"]["origin_id"] == "tuik"
    assert by_id["turk-tarim-tmo-soylesi-2025"]["origin_id"] == "tmo"


def test_origins_differ_does_not_grant_confidence():
    assert cs.origins_differ("mgm", "nasa", CATALOG) is True
    assert cs.origins_differ("tuik", "tuik", CATALOG) is False
    assert cs.origins_differ("open-meteo", "ecmwf", CATALOG) is False
    assert cs.origins_differ("dogrulanmadi", "mgm", CATALOG) is False
    assert cs.origins_differ("tmo", "mgm", CATALOG) is True
    assert cs.counts_as_origin("dogrulanmadi") is False
    assert cs.counts_as_origin("mgm") is True


def test_policy_rejections():
    data = deepcopy(CATALOG)
    data["sources"][0]["note"] = "kayıp yüzde 70"
    assert any("ölçüm" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["sources"][0]["url"] = "http://ornek.test/a"
    assert any("https" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["sources"][0]["url"] = "https://user:pass@ornek.test/a"
    assert any("https" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["sources"][0]["url"] = "https://ornek.test/a?token=gizli"
    assert any("https" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["sources"][0]["confidence_ceiling"] = "G3"
    assert any("G2" in m or "G3" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["publish_enabled"] = True
    assert any("publish_enabled" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["rules"] = {**data["rules"], "explained_confidence": ["G2", "G4"]}
    assert any("kilitli" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["sources"][0]["id"] = data["sources"][1]["id"]
    assert any("tekil" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    hit = next(s for s in data["sources"] if s["id"] == "open-meteo-historical")
    hit["uses"] = ["iklim_ozet"]
    hit["probe"] = True
    hit["confidence_ceiling"] = "G2"
    hit["primary"] = True
    assert any("iklim özeti" in m for m in cs.problems(data))
    data = deepcopy(CATALOG)
    data["sources"].append({**data["sources"][0], "id": "haber-ornek", "news": True, "primary": True,
                            "confidence_ceiling": "G1", "uses": ["atif"], "origin_id": "haber",
                            "publisher_id": "haber", "url": "https://haber.example/yazi"})
    assert any("haber birincil" in m for m in cs.problems(data))


def test_schema_rejects_loose_records():
    data = deepcopy(CATALOG)
    data["sources"][0]["license_note"] = "kamu malı"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, SCHEMA)
    data = deepcopy(CATALOG)
    data["sources"][0]["extra"] = "yok"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, SCHEMA)
    data = deepcopy(CATALOG)
    data["rules"]["news_max_confidence"] = "G2"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(data, SCHEMA)


def test_access_skips_closed_sources_and_records_reachability():
    calls = []

    def opener(url, timeout):
        calls.append(url)
        return _allow(url, timeout)

    rows = {r["id"]: r for r in cs.check_access(CATALOG, opener, timeout=5)}
    hosts = {(urlsplit(u).hostname or "") for u in calls}
    assert hosts.isdisjoint(LOGIN)
    assert "open-meteo.com" not in hosts
    assert rows["copernicus-era5-land"]["result"] == "yoklanmaz"
    assert rows["open-meteo-historical"]["result"] == "yoklanmaz"
    assert rows["tubitak"]["result"] == "yoklanmaz"
    assert rows["tuik-bilgi-edinme"]["result"] == "yoklanmaz"
    assert rows["nasa-power"] == {"id": "nasa-power", "result": "erişildi", "detail": "200"}
    assert all(set(r) == {"id", "result", "detail"} for r in rows.values())
    assert not any(len(str(r["detail"])) > 80 for r in rows.values())


def test_robots_block_stops_the_document_request():
    calls = []

    def opener(url, timeout):
        calls.append(url)
        if url.endswith("/robots.txt"):
            return 200, b"User-agent: *\nDisallow: /FILES/\n", url
        return 200, b"olmamali", url

    rows = {r["id"]: r for r in cs.check_access(CATALOG, opener, timeout=5)}
    assert rows["mgm-yillik-iklim-2025"]["result"] == "robots yasak"
    assert rows["mgm-afet-2025"]["result"] == "robots yasak"
    assert rows["mgm-kuraklik-analizi"]["result"] == "erişildi"
    assert not any("/FILES/" in u and not u.endswith("/robots.txt") for u in calls)


def test_html_robots_and_unreachable_robots_do_not_fetch_the_page():
    def html(url, timeout):
        if url.endswith("/robots.txt"):
            return 200, b"<!DOCTYPE html><html>Erisim engellendi</html>", url
        raise AssertionError(url)

    rows = cs.check_access(CATALOG, html, timeout=5, only=["nasa-power"])
    assert rows == [{"id": "nasa-power", "result": "robots yasak", "detail": "robots.txt yerine HTML sayfası (engel/giriş sayfası)"}]

    # Aşama 4.1: engel izi taşımayan HTML (soft 404, ana sayfaya yönlendirme) robots.txt'nin yokluğudur, engel değil.
    def soft404(url, timeout):
        if url.endswith("/robots.txt"):
            return 200, b"<!DOCTYPE html><html><body>Haberler</body></html>", url
        return 200, b"<html>sayfa</html>", url

    rows = cs.check_access(CATALOG, soft404, timeout=5, only=["nasa-power"])
    assert rows[0]["result"] != "robots yasak"

    def down(url, timeout):
        if url.endswith("/robots.txt"):
            raise TimeoutError("slow")
        raise AssertionError(url)

    rows = cs.check_access(CATALOG, down, timeout=5, only=["nasa-power"])
    assert rows[0]["result"] == "erişilemedi" and rows[0]["detail"] == "robots"


def test_http_timeout_redirect_and_forbidden():
    def opener(url, timeout):
        if url.endswith("/robots.txt"):
            return 200, b"User-agent: *\nAllow: /\n", url
        host = urlsplit(url).hostname or ""
        if host == "power.larc.nasa.gov":
            raise TimeoutError("slow")
        if host == "www.tmo.gov.tr":
            return 403, b"", url
        if host == "www.fao.org":
            return 200, b"", "https://cds.climate.copernicus.eu/login"
        if host == "www.tuik.gov.tr":
            return 200, b"", "https://baska.example/yol"
        if host == "www.resmigazete.gov.tr":
            raise urllib.error.HTTPError(url, 404, "yok", None, None)
        return 200, b"", url

    rows = {r["id"]: r for r in cs.check_access(CATALOG, opener, timeout=5)}
    assert rows["nasa-power"]["result"] == "erişilemedi" and rows["nasa-power"]["detail"] == "TimeoutError"
    assert rows["tmo"]["result"] == "giriş veya yasak"
    assert rows["faostat"]["result"] == "giriş veya yasak"
    assert rows["tuik-fiyat"]["result"] == "yönlendi" and rows["tuik-fiyat"]["detail"] == "baska.example"
    assert rows["resmi-gazete"]["result"] == "http" and rows["resmi-gazete"]["detail"] == "404"
    assert "login" not in rows["faostat"]["detail"]


def test_server_errors_are_not_counted_as_reached():
    def opener(url, timeout):
        if url.endswith("/robots.txt"):
            if "power.larc.nasa.gov" in url:
                return 503, b"kapali", url
            return 200, "User-agent: *\nAllow: /\n", url
        if "mgm.gov.tr" in url:
            return 500, b"", url
        return 200, b"", url

    rows = {r["id"]: r for r in cs.check_access(
        CATALOG, opener, timeout=5, only=["nasa-power", "mgm-kuraklik-analizi"])}
    assert rows["nasa-power"]["result"] == "erişilemedi" and rows["nasa-power"]["detail"] == "robots"
    assert rows["mgm-kuraklik-analizi"] == {"id": "mgm-kuraklik-analizi", "result": "http", "detail": "500"}


def test_bad_catalog_and_bounds_make_no_request():
    calls = []

    def opener(url, timeout):
        calls.append(url)
        return _allow(url, timeout)

    data = deepcopy(CATALOG)
    data["publish_enabled"] = True
    with pytest.raises(cs.CauseCatalogError):
        cs.check_access(data, opener, timeout=5)
    assert calls == []
    with pytest.raises(cs.CauseCatalogError):
        cs.check_access(CATALOG, opener, timeout=5, only=["yok-boyle-bir-kaynak"])
    with pytest.raises(ValueError):
        cs.check_access(CATALOG, opener, timeout=0)
    with pytest.raises(ValueError):
        cs.check_access(CATALOG, opener, timeout=61)


def test_default_opener_uses_tls_and_caps_the_body(monkeypatch):
    seen = {}

    class Resp:
        status = 200

        def read(self, n):
            seen["n"] = n
            return b"govde" * 100

        def geturl(self):
            return "https://ornek.test/sayfa"

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def urlopen(req, timeout):
        seen["timeout"] = timeout
        seen["agent"] = req.get_header("User-agent")
        return Resp()

    def banned(*args, **kwargs):
        raise AssertionError("doğrulamasız urlopen")

    monkeypatch.setattr("app.tls.urlopen", urlopen)
    monkeypatch.setattr(urllib.request, "urlopen", banned)
    status, body, final = cs.default_opener("https://ornek.test/sayfa", 5)
    assert status == 200 and body == b"govde" * 100 and final.endswith("/sayfa")
    assert seen["n"] == cs.BODY_CAP and seen["timeout"] == 5
    assert "AgroEngineResearch" in seen["agent"]
    ctx = __import__("app.tls", fromlist=["context"]).context()
    assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname


def test_default_opener_reports_http_status_without_raising(monkeypatch):
    def urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 503, "dolu", None, None)

    monkeypatch.setattr("app.tls.urlopen", urlopen)
    status, body, final = cs.default_opener("https://ornek.test/sayfa", 5)
    assert status == 503 and body == b"" and final == "https://ornek.test/sayfa"


def test_cli_validate_and_check_access(monkeypatch, capsys):
    assert cs.main(["validate"]) == 0
    assert "katalog geçerli:" in capsys.readouterr().out
    monkeypatch.setattr(cs, "default_opener", _allow)
    assert cs.main(["check-access", "--timeout", "5", "--id", "nasa-power"]) == 0
    out = capsys.readouterr().out
    assert "nasa-power\terişildi\t200" in out
    assert cs.main(["check-access", "--id", "yok"]) == 2
    assert cs.main(["validate", "--catalog", str(ROOT / "config/research.json")]) == 2


def test_access_command_is_not_wired_into_workflows():
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        assert "cause_sources" not in text
        assert "neden-arastirmasi" not in text


def test_ranking_file_keeps_the_first_batch():
    with (ROOT / "docs/neden/55_yaygin_gruplar_siralama.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 55
    by_rank = {row["sira"]: row for row in rows}
    for rank, (year, name) in FIRST_BATCH.items():
        assert by_rank[rank]["yil"] == year
        assert name in by_rank[rank]["urun"]
        assert by_rank[rank]["anahtar"].startswith("`doğru: grup:")
