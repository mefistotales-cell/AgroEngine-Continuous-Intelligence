import io
import json
import urllib.error
from email.message import Message

import pytest

from app import gbif_veri as m
from app.dis_kaynak_erisim import KibarIstemci

ROBOTS = b"User-agent: *\nDisallow: /admin\n"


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
    return urllib.error.HTTPError("https://api.gbif.org/x", kod, "x", h, io.BytesIO(b""))


def test_varsayilan_istemcide_robots_kapisi_acik():
    assert m._istemci().robots_fetch is not None


def test_robots_tumunu_yasaklarsa_istek_atmaz():
    ist, cagrilar, _ = istemci([{}], robots=b"User-agent: *\nDisallow: /\n")
    r = m.ara(*ARGS, istemci=ist)
    assert r["kayitlar"] == [] and "robots" in r["hata"] and cagrilar == []


def test_retry_after_beklenir_ve_hata_metni():
    ist, _, saat = istemci([http(429, 8), YANIT])
    r = m.ara(*ARGS, istemci=ist)
    assert r["hata"] is None and max(saat.uykular) >= 8
    ist2, _, _ = istemci([http(403)])
    r2 = m.ara(*ARGS, istemci=ist2)
    assert r2["kayitlar"] == [] and "403" in r2["hata"]


def test_json_olmayan_yanit():
    ist, _, _ = istemci(["<html>kabuk</html>"])
    assert m.ara(*ARGS, istemci=ist)["hata"]


def test_bos_sorgu_reddedilir():
    with pytest.raises(ValueError):
        m.url_kur(" ")


def oge(anahtar="k1", baslik="Buğday koleksiyonu", lisans="http://creativecommons.org/licenses/by/4.0/legalcode", **k):
    d = {"key": anahtar, "title": baslik, "doi": "10.15468/abc", "type": "OCCURRENCE", "license": lisans, "recordCount": 12,
         "publishingOrganizationTitle": "Enstitü A", "modified": "2017-11-07T11:22:47.008+00:00",
         "contacts": [{"firstName": "Gizli", "email": ["gizli@ornek.org"]}]}
    d.update(k)
    return d


ARGS = ("wheat",)
YANIT = {"count": 1, "endOfRecords": True, "results": [oge()]}


def test_url():
    u = m.url_kur("wheat", 100, 500)
    assert u.startswith("https://api.gbif.org/v1/dataset/search?") and "limit=100" in u and "offset=100" in u
    assert "species/search" in m.url_kur("Triticum", 0, 1, "species/search")


def test_kayit_alanlari_kisi_yok_ve_atif():
    k = m.kayit(oge())
    assert set(k) == set(m.ALANLAR) and k["lisans_durumu"] == "belirtilmiş" and k["kayit_sayisi"] == 12
    assert k["atif"] == "Enstitü A (2017) Buğday koleksiyonu. GBIF. https://doi.org/10.15468/abc"
    assert k["adres"] == "https://www.gbif.org/dataset/k1" and "Gizli" not in repr(k) and "@" not in repr(k)


@pytest.mark.parametrize("lic", ["unspecified", "", None])
def test_lisansi_belirsiz_isaretlenir(lic):
    assert m.kayit(oge(lisans=lic))["lisans"] == "lisans_belirsiz"


def test_ara_sayfalar_ve_tekillestirir():
    s1 = {"count": 3, "endOfRecords": False, "results": [oge("a"), oge("a")]}
    s2 = {"count": 3, "endOfRecords": True, "results": [oge("b")]}
    ist, cagrilar, saat = istemci([s1, s2])
    r = m.ara("wheat", ist, en_cok_sayfa=5, boyut=2)
    assert [k["anahtar"] for k in r["kayitlar"]] == ["a", "b"] and r["toplam"] == 3 and r["sayfa"] == 2
    assert len(cagrilar) == 2 and min(saat.uykular) >= 0.99


def test_sayim_yalniz_count_okur():
    ist, cagrilar, _ = istemci([{"count": 432, "results": [oge()]}, {"count": 77, "results": []}])
    r = m.sayim("wheat", ist)
    assert r["sayim"] == {"veri_seti": 432, "takson_adi": 77} and r["hata"] is None
    assert all("limit=1" in c for c in cagrilar)


def test_sayim_hata_metni():
    ist, _, _ = istemci([http(403), {"count": 5}])
    r = m.sayim("wheat", ist)
    assert r["sayim"]["veri_seti"] is None and "403" in r["hata"]["veri_seti"] and r["sayim"]["takson_adi"] == 5
