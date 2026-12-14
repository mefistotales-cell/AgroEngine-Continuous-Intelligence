import io
import json
import urllib.error
from email.message import Message

import pytest

from app import openaire_arama as m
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
    return urllib.error.HTTPError("https://api.openaire.eu/x", kod, "x", h, io.BytesIO(b""))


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


def oge(kimlik="id1", baslik="Buğday silajı", lisans=True, doi=True, **k):
    inst = {"accessright": {"@classid": "OPEN"}}
    if lisans:
        inst["license"] = {"@classid": "CC BY", "@classname": "CC BY 4.0"}
    r = {"title": [{"@classid": "alternative title", "$": "Diğer"}, {"@classid": "main title", "$": baslik}],
         "dateofacceptance": {"$": "2022-12-22"}, "publisher": {"$": "Yayınevi A"},
         "bestaccessright": {"@classid": "OPEN"}, "children": {"instance": inst},
         "creator": [{"@name": "Gizli", "@surname": "Kişi", "$": "Kişi, Gizli"}], "fulltext": {"$": "https://ornek.org/tam.pdf"}}
    if doi:
        r["pid"] = {"@classid": "doi", "$": "10.1234/ABC"}
    r.update(k)
    return {"header": {"dri:objIdentifier": {"$": kimlik}}, "metadata": {"oaf:entity": {"oaf:result": r}}}


def yanit(ogeler, toplam=None):
    return {"response": {"header": {"total": {"$": toplam if toplam is not None else len(ogeler)}},
                         "results": {"result": ogeler if ogeler else None}}}


ARGS = ("wheat",)
YANIT = yanit([oge()])


def test_url_eski_arama_ucu_json():
    u = m.url_kur("wheat", 2, 500)
    assert u.startswith("https://api.openaire.eu/search/publications?") and "format=json" in u and "size=100" in u and "page=2" in u
    assert "graph" not in u


def test_kayit_alanlari_kisi_ve_tam_metin_yok():
    k = m.kayit(oge())
    assert set(k) == set(m.ALANLAR) and k["baslik"] == "Buğday silajı" and k["yil"] == 2022 and k["doi"] == "10.1234/abc"
    assert k["lisans"] == "CC BY 4.0" and k["lisans_durumu"] == "belirtilmiş" and k["erisim"] == "OPEN"
    assert k["atif"] == "Yayınevi A (2022) Buğday silajı. OpenAIRE. https://doi.org/10.1234/abc"
    d = repr(k)
    assert "Gizli" not in d and "tam.pdf" not in d


def test_lisans_ve_doi_yoksa_belirsiz():
    k = m.kayit(oge(lisans=False, doi=False))
    assert k["lisans"] == "lisans_belirsiz" and k["doi"] is None and k["adres"] is None


def test_doi_ve_adres_ornek_alanlarindan():
    o = oge(lisans=False, doi=False)
    inst = o["metadata"]["oaf:entity"]["oaf:result"]["children"]["instance"]
    inst["alternateidentifier"] = {"@classid": "doi", "$": "10.9/XYZ"}
    inst["url"] = {"$": "https://ornek.org/makale/1"}
    k = m.kayit(o)
    assert k["doi"] == "10.9/xyz" and k["adres"] == "https://doi.org/10.9/xyz"
    del inst["alternateidentifier"]
    assert m.kayit(o)["adres"] == "https://ornek.org/makale/1"


def test_basliksiz_ya_da_bozuk_oge_sayilmaz():
    assert m.kayit({"metadata": {}}) is None and m.kayit(None) is None
    assert m.kayit(oge(title=[])) is None


def test_ara_tekillestirir_ve_toplam():
    ist, cagrilar, _ = istemci([yanit([oge("a"), oge("a"), oge("b")], 377790)])
    r = m.ara("wheat", ist, en_cok_sayfa=3, boyut=25)
    assert [k["kimlik"] for k in r["kayitlar"]] == ["a", "b"] and r["toplam"] == 377790 and len(cagrilar) == 1


def test_sayim_tek_kayit_ister():
    ist, cagrilar, _ = istemci([yanit([oge()], 42)])
    r = m.sayim("wheat", ist)
    assert r["yayin"] == 42 and "size=1" in cagrilar[0]
