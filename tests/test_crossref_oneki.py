import io
import json
import urllib.error
from email.message import Message

import pytest

from app import crossref_oneki as m
from app.dis_kaynak_erisim import KibarIstemci

ROBOTS = b"User-agent: *\nDisallow: /private\n"


class Saat:
    def __init__(self):
        self.t, self.uykular = 0.0, []

    def __call__(self):
        return self.t

    def uyku(self, s):
        self.uykular.append(s)
        self.t += s


def istemci(cevaplar, robots=ROBOTS):
    saat, kuyruk, cagrilar = Saat(), list(cevaplar), []

    def ac(req, timeout):
        cagrilar.append(req.full_url)
        c = kuyruk.pop(0)
        if isinstance(c, Exception):
            raise c
        return 200, {}, c.encode() if isinstance(c, str) else json.dumps(c).encode()

    rf = (lambda u: (robots, u)) if robots is not None else None
    return KibarIstemci(aralik={m.HOST: 1.0}, ac=ac, robots_fetch=rf, uyku=saat.uyku, saat=saat), cagrilar, saat


def http(kod, ra=None):
    h = Message()
    if ra is not None:
        h["Retry-After"] = str(ra)
    return urllib.error.HTTPError("https://api.crossref.org/works", kod, "x", h, io.BytesIO(b""))


def oge(doi="10.13031/2013.1", baslik="Sulama çalışması", lisans=True, **k):
    d = {"DOI": doi, "title": [baslik], "container-title": ["Applied Engineering in Agriculture"], "issued": {"date-parts": [[2004]]},
         "publisher": "ASABE", "type": "journal-article", "author": [{"given": "Gizli", "family": "Kişi"}]}
    if lisans:
        d["license"] = [{"URL": "https://www.asabe.org/tdm", "content-version": "tdm"}]
    d.update(k)
    return d


def yanit(ogeler, toplam=None):
    return {"message": {"total-results": toplam if toplam is not None else len(ogeler), "items": ogeler}}


def test_url_asabe_oneki_ve_select_yazar_icermez():
    u = m.url_kur("ASABE", "irrigation", 50, 500)
    assert u.startswith("https://api.crossref.org/works?") and "filter=prefix:10.13031" in u and "rows=100" in u and "offset=50" in u
    assert "query=irrigation" in u and "author" not in u.split("select=")[1].lower()


def test_gecersiz_oneki_reddedilir():
    for kotu in ("abc", "10.13031/x"):
        with pytest.raises(ValueError):
            m.url_kur(kotu)


def test_kayit_alanlari_yazar_yok_ve_atif():
    k = m.kayit(oge())
    assert set(k) == set(m.ALANLAR) and k["yil"] == 2004 and k["lisans_durumu"] == "belirtilmiş"
    assert k["atif"] == "ASABE (2004) Sulama çalışması. Applied Engineering in Agriculture. https://doi.org/10.13031/2013.1"
    assert "Gizli" not in repr(k)


def test_lisans_yoksa_belirsiz_ve_bozuk_oge():
    assert m.kayit(oge(lisans=False))["lisans"] == "lisans_belirsiz"
    assert m.kayit(oge(baslik="")) is None and m.kayit({"title": ["x"]}) is None and m.kayit(None) is None


def test_ara_tekillestirir_ve_toplam():
    ist, cagrilar, _ = istemci([yanit([oge("10.13031/a"), oge("10.13031/a"), oge("10.13031/b")], 36949)])
    r = m.ara("asabe", istemci=ist, en_cok_sayfa=3, boyut=25)
    assert [k["doi"] for k in r["kayitlar"]] == ["10.13031/a", "10.13031/b"] and r["toplam"] == 36949 and len(cagrilar) == 1


def test_sayfalar_arasi_bir_saniye_ve_retry_after():
    tam = [oge("10.13031/x1"), oge("10.13031/x2")]
    ist, cagrilar, saat = istemci([http(429, 6), yanit(tam), yanit(tam[:1])])
    r = m.ara("asabe", istemci=ist, en_cok_sayfa=3, boyut=2)
    assert r["sayfa"] == 2 and len(cagrilar) == 3 and max(saat.uykular) >= 6 and r["hata"] is None


def test_robots_yasaksa_istek_atmaz():
    ist, cagrilar, _ = istemci([yanit([oge()])], robots=b"User-agent: *\nDisallow: /\n")
    r = m.ara("asabe", istemci=ist)
    assert r["kayitlar"] == [] and "robots" in r["hata"] and cagrilar == []


def test_varsayilan_istemcide_robots_acik():
    assert m._istemci().robots_fetch is not None


def test_http_hatasi_ve_json_olmayan():
    ist, _, _ = istemci([http(403)])
    assert "403" in m.ara("asabe", istemci=ist)["hata"]
    ist2, _, _ = istemci(["<html>"])
    assert m.ara("asabe", istemci=ist2)["hata"] == "yanıt JSON değil"
