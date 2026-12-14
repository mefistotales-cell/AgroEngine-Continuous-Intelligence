import io
import json
import urllib.error
from email.message import Message

import pytest

from app import rda_kayitlari as m
from app.dis_kaynak_erisim import KibarIstemci

ROBOTS = b"User-agent: *\nDisallow: /cgi-bin/\nDisallow: /registry/\nDisallow: /view/\n"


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
    return urllib.error.HTTPError("https://researchdata.edu.au/x", kod, "x", h, io.BytesIO(b""))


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


def oge(no=1, baslik="Buğday spektrumu", sinif="collection", **k):
    d = {"registry_object_id": no, "key": f"https://ornek.edu.au/{no}", "class": sinif, "type": "dataset", "title": baslik,
         "status": "APPROVED", "group": "Üniversite A", "record_owner": "SYSTEM", "modified_at": "2024-08-27 00:30:12",
         "created_at": "2023-05-23 03:42:02", "deleted_at": None}
    d.update(k)
    return d


ARGS = ("wheat",)
YANIT = [oge()]


def test_url_title_ve_sinif_kullanir_query_degil():
    u = m.url_kur("wheat", "collection", 5)
    assert u.startswith("https://researchdata.edu.au/api/registry/records?") and "title=wheat" in u and "class=collection" in u
    assert "query=" not in u and "/registry/records" in u
    with pytest.raises(ValueError):
        m.url_kur("wheat", "x")


def test_kayit_lisans_belirsiz_ve_atif():
    k = m.kayit(oge())
    assert set(k) == set(m.ALANLAR) and k["lisans"] == "lisans_belirsiz" and k["lisans_durumu"] == "lisans_belirsiz"
    assert k["atif"].startswith("Üniversite A (2024) Buğday spektrumu. Research Data Australia")
    assert "SYSTEM" not in repr(k)


def test_silinmis_ya_da_basliksiz_sayilmaz():
    assert m.kayit(oge(deleted_at="2025-01-01")) is None and m.kayit(oge(baslik="")) is None and m.kayit(None) is None


def test_ara_tekillestirir():
    ist, cagrilar, _ = istemci([[oge(1), oge(1), oge(2)]])
    r = m.ara("wheat", istemci=ist)
    assert [k["kayit_no"] for k in r["kayitlar"]] == [1, 2] and r["lisans_belirsiz"] == 2 and len(cagrilar) == 1


def test_liste_olmayan_yanit():
    ist, _, _ = istemci([{"hata": 1}])
    assert m.ara("wheat", istemci=ist)["hata"] == "yanıt liste değil"
