"""Dış kaynak erişimi: anahtar ortamdan, sızmaz; kibar istemci; OpenAlex imleci; Feedipedia tablosu; patent anahtar ortamı."""
import io
import json
import urllib.error

import pytest

from app import dis_kaynak_erisim as d
from app import patent_kanallari as pk


class Saat:
    def __init__(self):
        self.t = 0.0
        self.uykular = []

    def __call__(self):
        return self.t

    def uyku(self, s):
        self.uykular.append(s)
        self.t += s


def http_hata(kod, ra=None):
    from email.message import Message
    h = Message()
    if ra is not None:
        h["Retry-After"] = str(ra)
    return urllib.error.HTTPError("https://api.openalex.org/works", kod, "x", h, io.BytesIO(b""))


def test_anahtar_ortamdan_yoksa_none(tmp_path):
    assert d.anahtar("X_KEY", env={"X_KEY": " abc "}) == "abc"
    assert d.anahtar("X_KEY", env={}) is None
    f = tmp_path / "k"
    f.write_text("dosyadan\n")
    assert d.anahtar("X_KEY", dosya=str(f), env={}) == "dosyadan"


def test_openalex_url_anahtar_ve_mailto_yalniz_openalex():
    env = {"OPENALEX_API_KEY": "GIZLI123", "OPENALEX_MAILTO": "a@b.org"}
    u = d.openalex_url("https://api.openalex.org/works?filter=x:1", env=env)
    assert "api_key=GIZLI123" in u and "mailto=a%40b.org" in u
    assert d.openalex_url("https://api.crossref.org/works?q=1", env=env) == "https://api.crossref.org/works?q=1"
    assert d.openalex_url("https://api.openalex.org/works?filter=x:1", env={}) == "https://api.openalex.org/works?filter=x:1"


def test_gizle_anahtari_siler():
    m = d.gizle("hata https://x/?api_key=GIZLI123&a=1 GIZLI123", ["GIZLI123"])
    assert "GIZLI123" not in m


def test_retry_after_uyulur_ve_ust_sinirda_durulur():
    s = Saat()
    cagri = []

    def ac(req, timeout):
        cagri.append(req.full_url)
        if len(cagri) == 1:
            raise http_hata(429, 3)
        return 200, {}, b"{}"

    ist = d.KibarIstemci(ac=ac, uyku=s.uyku, saat=s)
    assert ist.getir("https://api.openalex.org/works") == b"{}"
    assert 3.0 in s.uykular

    def ac2(req, timeout):
        raise http_hata(429, 35977)

    ist2 = d.KibarIstemci(ac=ac2, uyku=s.uyku, saat=s)
    with pytest.raises(d.ErisimHatasi, match="beklenmedi"):
        ist2.getir("https://api.openalex.org/works")


def test_ust_sel_geri_cekilme_ve_403_hemen_hata():
    s = Saat()

    def ac(req, timeout):
        raise http_hata(503)

    ist = d.KibarIstemci(ac=ac, uyku=s.uyku, saat=s, deneme=3)
    with pytest.raises(d.ErisimHatasi, match="deneme bitti"):
        ist.getir("https://example.org/a")
    assert s.uykular[:2] == [2, 4]

    def ac403(req, timeout):
        raise http_hata(403)

    with pytest.raises(d.ErisimHatasi, match="HTTP 403"):
        d.KibarIstemci(ac=ac403, uyku=s.uyku, saat=s).getir("https://example.org/a")


def test_host_basina_hiz_ve_crawl_delay():
    s = Saat()
    robots = b"User-agent: *\nCrawl-delay: 10\nDisallow: /search/\n"
    ist = d.KibarIstemci(ac=lambda r, t: (200, {}, b"ok"), robots_fetch=lambda u: (robots, u), uyku=s.uyku, saat=s)
    ist.getir("https://www.feedipedia.org/node/1")
    ist.getir("https://www.feedipedia.org/node/2")
    assert s.uykular == [10.0]
    with pytest.raises(d.ErisimHatasi, match="robots"):
        ist.getir("https://www.feedipedia.org/search/x")


def test_openalex_imlec_anahtarsiz_tek_sayfa_anahtarla_surer(tmp_path):
    istekler = []

    class Ist:
        def getir(self, url, gizliler=(), **k):
            istekler.append(url)
            imlec = "c2" if "cursor=%2A" in url or "cursor=*" in url else None
            return json.dumps({"meta": {"count": 3, "next_cursor": imlec}, "results": [{"id": len(istekler)}]}).encode()

    r = d.openalex_sayfalar({"filter": "x:1"}, Ist(), env={}, en_cok_sayfa=5)
    assert r["sayfa"] == 1 and not r["anahtar"] and "cursor" not in istekler[0]
    dosya = tmp_path / "imlec.json"
    r = d.openalex_sayfalar({"filter": "x:1"}, Ist(), durum_dosyasi=dosya, env={"OPENALEX_API_KEY": "K"}, en_cok_sayfa=1)
    assert json.loads(dosya.read_text())["imlec"] == "c2" and "K" not in dosya.read_text()
    r = d.openalex_sayfalar({"filter": "x:1"}, Ist(), durum_dosyasi=dosya, env={"OPENALEX_API_KEY": "K"}, en_cok_sayfa=5)
    assert "cursor=c2" in istekler[-1] and r["bitti"]


FP = (b'<h3><a href="/node/11660">Maize grain, Europe</a></h3><table><tr class="tableheader"><td>Main analysis</td><td>Unit</td>'
      b'<td>Avg</td><td>SD</td><td>Min</td><td>Max</td><td>Nb</td><td></td></tr><tr><td><a href="8331">Dry matter</a></td>'
      b'<td>% as fed</td><td>86.3</td><td>1.0</td><td>81.8</td><td>90.5</td><td>11791</td><td></td></tr>'
      b'<tr><td>Gross energy</td><td>MJ/kg DM</td><td>18.7</td><td></td><td></td><td></td><td>*</td><td></td></tr></table>')


def test_feedipedia_tablosu_bos_hucre_bos_kalir():
    s = d.feedipedia_tablolar(FP, dugum="556")
    assert s[0]["yem"] == "Maize grain, Europe" and s[0]["parametre"] == "Dry matter" and s[0]["ort"] == "86.3"
    assert s[1]["sd"] == "" and s[1]["min"] == ""


def test_oa_tam_metin_anahtarsiz_kanallar_atlanir():
    class Ist:
        def getir(self, url, **k):
            assert "unpaywall" not in url and "core.ac.uk" not in url and "springernature" not in url
            return json.dumps({"resultList": {"result": [{"license": "cc by", "fullTextUrlList": {"fullTextUrl": [
                {"availabilityCode": "OA", "url": "https://europepmc.org/a", "documentStyle": "html"},
                {"availabilityCode": "S", "url": "https://paywall/a"}]}}]}}).encode()

    r = d.oa_tam_metin("10.1234/abc", Ist(), env={})
    assert [x["url"] for x in r["acik_erisim"]] == ["https://europepmc.org/a"]
    assert len(r["atlanan"]) == 3


def test_durum_raporunda_deger_yok():
    r = d.durum(env={"OPENALEX_API_KEY": "GIZLI999"})
    assert "GIZLI999" not in json.dumps(r) and r["yayin"] is False
    oa = next(k for k in r["kaynaklar"] if k["kaynak"] == "OpenAlex")
    assert {"ad": "OPENALEX_API_KEY", "var": True} == {k: oa["degiskenler"][0][k] for k in ("ad", "var")}


def test_patent_lens_ortam_degiskeni(monkeypatch):
    k = {"etkin": True, "lisans_dogrulandi": True, "bicim": "lens", "api_adresi": "https://api.lens.org/patent/search",
         "anahtar_dosyasi": "/etc/agroengine/yok-dosya", "anahtar_ortam": "LENS_API_TOKEN"}
    monkeypatch.delenv("LENS_API_TOKEN", raising=False)
    acik, neden = pk.acik_mi(k)
    assert not acik and "LENS_API_TOKEN" in neden
    monkeypatch.setenv("LENS_API_TOKEN", "TOK")
    assert pk.acik_mi(k)[0] and pk.kanal_anahtari(k) == "TOK"


def test_uspto_odp_ayristirici():
    veri = {"patentFileWrapperDataBag": [{"applicationNumberText": "17000001", "applicationMetaData": {
        "patentNumber": "12000000", "grantDate": "2026-12-01", "inventionTitle": "Seed drill",
        "cpcClassificationBag": ["A01C7/20"], "applicantBag": [{"applicantNameText": "Acme"}]}}]}
    kayit, gecersiz = pk.kayitlara_cevir("uspto_odp", veri)
    assert gecersiz == 0 and len(kayit) == 1


def test_kaynak_kesfi_tuik_es_adi():
    from app import robots_gate
    assert "veriportali.tuik.gov.tr" in robots_gate.hosts_with_aliases(["data.tuik.gov.tr"])
