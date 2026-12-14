import io
import json
import urllib.error
from email.message import Message

import pytest

from app import data_gov_au as m
from app.dis_kaynak_erisim import KibarIstemci

ROBOTS = b"User-agent: *\nDisallow: /admin/\n"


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
    return urllib.error.HTTPError("https://data.gov.au/x", kod, "x", h, io.BytesIO(b""))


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


def paket(i="1", baslik="Tahıl verisi", lisans="cc-by", **k):
    d = {"id": i, "name": "tahil-" + i, "title": baslik, "license_title": lisans, "notes": "Açıklama " * 60,
         "metadata_modified": "2025-06-23T08:08:45", "organization": {"title": "Kurum A"},
         "author": "Gizli Kişi", "author_email": "gizli@ornek.org", "maintainer": "Bakım Kişi", "maintainer_email": "bakim@ornek.org"}
    d.update(k)
    return d


def yanit(ogeler, toplam=None):
    return {"success": True, "result": {"count": toplam if toplam is not None else len(ogeler), "results": ogeler}}


ARGS = ("Grains Research and Development Corporation",)
YANIT = yanit([paket()])


def test_url_tam_ad_ve_sayfalama():
    u = m.url_kur(boyut=500, ofset=50)
    assert "q=Grains+Research+and+Development+Corporation" in u and "rows=50" in u and "start=50" in u
    assert "GRDC" not in u


def test_kayit_alanlari_kisi_yok_ve_atif():
    k = m.kayit(paket())
    assert set(k) == set(m.ALANLAR) and k["lisans_durumu"] == "belirtilmiş" and len(k["aciklama"]) <= 300
    assert k["adres"] == "https://data.gov.au/data/dataset/tahil-1" and k["atif"].startswith("Kurum A (2025) Tahıl verisi")
    d = repr(k)
    assert "Gizli" not in d and "Bakım" not in d and "@" not in d


@pytest.mark.parametrize("lic", ["notspecified", "", None, "other"])
def test_lisansi_belirsiz_isaretlenir(lic):
    k = m.kayit(paket(license_title=lic, license_id=None))
    assert k["lisans"] == "lisans_belirsiz" and k["lisans_durumu"] == "lisans_belirsiz"


def test_ara_tekillestirir_toplam_verir():
    ist, cagrilar, _ = istemci([yanit([paket("1"), paket("1"), paket("2")], 7)])
    r = m.ara(istemci=ist, en_cok_sayfa=3, boyut=25)
    assert [k["kimlik"] for k in r["kayitlar"]] == ["1", "2"] and r["toplam"] == 7 and len(cagrilar) == 1
    assert r["lisans_belirsiz"] == 0


def test_success_false_hata_sayilir():
    ist, _, _ = istemci([{"success": False}])
    assert m.ara(istemci=ist)["hata"] == "success=false"
