import re
import ssl
import urllib.error
from pathlib import Path

import pytest

from app import robots_gate as rg

ROOT = Path(__file__).resolve().parents[1]
AGENT = "AgroEngineResearch"


def err(code):
    return urllib.error.HTTPError("https://x/robots.txt", code, "x", {}, None)


@pytest.fixture(autouse=True)
def fresh():
    rg.clear()


def gate(response):
    def fetch(url):
        if isinstance(response, Exception):
            raise response
        return response
    return rg.rules_for("https://a.gov.tr/sayfa", fetch)


def test_4xx_allows_all():
    r = gate(err(404))
    assert r.can_fetch(AGENT, "https://a.gov.tr/her-sey") and "404" in r.reason
    assert gate(err(403)).can_fetch(AGENT, "https://a.gov.tr/x")  # RFC 9309: 4xx = robots yok


def test_5xx_and_unreachable_deny_all():
    assert not gate(err(503)).can_fetch(AGENT, "https://a.gov.tr/x")
    assert not gate(TimeoutError("zaman aşımı")).can_fetch(AGENT, "https://a.gov.tr/x")
    assert not gate(ssl.SSLCertVerificationError("zincir")).can_fetch(AGENT, "https://a.gov.tr/x")


def test_unreachable_keeps_real_cause_in_reason():
    """V4 §18: 11 Aralık'ta 18 kaynağın tamamı "erişilemez (bağlantı yok)" yazıyordu; gerçek neden kayboluyordu.
    Karar aynı kalır (tümü yasak), yalnız neden kaydedilir."""
    cases = {
        TimeoutError("The read operation timed out"): "TimeoutError: The read operation timed out",
        ValueError("Redirect outside approved publisher"): "ValueError: Redirect outside approved publisher",
        urllib.error.URLError(ssl.SSLCertVerificationError("zincir")): "SSLCertVerificationError",
        urllib.error.URLError("Tunnel connection failed"): "URLError",
    }
    for exc, expected in cases.items():
        rg.clear()
        r = gate(exc)
        assert r.kind == rg.DENY_ALL and not r.can_fetch(AGENT, "https://a.gov.tr/x")
        assert r.reason.startswith("erişilemez (bağlantı yok: ") and expected in r.reason
        assert "\n" not in r.reason and len(r.reason) < 160
    rg.clear()
    assert gate(err(503)).reason == "erişilemez (HTTP Error 503)"


def test_html_block_page_denies_all():
    r = gate(b"<!DOCTYPE html><html><body>Erisim engellendi</body></html>")
    assert not r.can_fetch(AGENT, "https://a.gov.tr/x") and "HTML" in r.reason


def test_rules_parsed_and_sitemaps():
    r = gate((b"User-agent: *\nDisallow: /gizli\nSitemap: https://a.gov.tr/sm.xml\n", "https://a.gov.tr/robots.txt"))
    assert r.can_fetch(AGENT, "https://a.gov.tr/acik") and not r.can_fetch(AGENT, "https://a.gov.tr/gizli/x")
    assert r.site_maps() == ["https://a.gov.tr/sm.xml"]


def test_tuik_alias_uses_one_rule_source():
    asked = []

    def fetch(url):
        asked.append(url)
        return b"User-agent: *\nAllow: /\n"
    assert rg.allowed("https://data.tuik.gov.tr/Bulten", AGENT, fetch)
    assert rg.allowed("https://veriportali.tuik.gov.tr/tr", AGENT, fetch)
    assert asked == ["https://veriportali.tuik.gov.tr/robots.txt"]  # eşlemeyle tek kaynak, tek istek
    assert rg.same_site("data.tuik.gov.tr", "veriportali.tuik.gov.tr")
    assert set(rg.hosts_with_aliases(["data.tuik.gov.tr"])) == {"data.tuik.gov.tr", "veriportali.tuik.gov.tr"}


def test_no_scattered_robots_code():
    """robots.txt kararı yalnız robots_gate'te: diğer modüller robotparser kullanmaz."""
    users = [p.relative_to(ROOT).as_posix() for p in (ROOT / "app").rglob("*.py")
             if "robotparser" in p.read_text(encoding="utf-8") and p.name != "robots_gate.py"]
    assert users == []


def test_tls_verification_never_disabled():
    bad = re.compile(r"verify\s*=\s*False|CERT_NONE|check_hostname\s*=\s*False|_create_unverified_context")
    hits = [f"{p.relative_to(ROOT)}" for d in ("app", "scripts") for p in (ROOT / d).rglob("*.py")
            if bad.search(p.read_text(encoding="utf-8"))]
    assert hits == []


def test_intermediate_bundle_is_strict():
    from app import tls
    ctx = tls.context()
    assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname
    assert not ctx.verify_flags & getattr(ssl, "VERIFY_X509_PARTIAL_CHAIN", 0)  # ara sertifika güven çapası değil
    text = tls.BUNDLE.read_text()
    pems = re.findall(r"-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----", text, re.S)
    assert len(pems) == 3
    import hashlib
    for pem, fp in zip(pems, re.findall(r"# SHA-256: ([0-9A-F:]+)", text)):
        assert hashlib.sha256(ssl.PEM_cert_to_DER_cert(pem)).hexdigest().upper() == fp.replace(":", "")
    for site in ("www.tmo.gov.tr", "www.tzob.org.tr", "www.tobb.org.tr"):
        assert f"# Site: {site}" in text
