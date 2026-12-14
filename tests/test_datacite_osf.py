"""DataCite üzerinden OSF üstverisi: yalnız üstveri, DOI ile tekilleştirme, hata senaryoları, robots ve hız."""
import io
import json
import urllib.error
from email.message import Message

from app import datacite_osf as m
from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci


def oge(doi, baslik="Başlık", **a):
    d = {"doi": doi, "titles": [{"title": baslik}], "types": {"resourceTypeGeneral": "StudyRegistration"},
         "publicationYear": 2026, "publisher": "OSF Registries", "url": "https://osf.io/abcde/",
         "creators": [{"name": "Kişi Adı"}], "subjects": [{"subject": "Agriculture"}], "rightsList": [{"rights": "CC BY 4.0"}]}
    d.update(a)
    return {"id": doi, "attributes": d}


class Saat:
    def __init__(self):
        self.t, self.uykular = 0.0, []

    def __call__(self):
        return self.t

    def uyku(self, s):
        self.uykular.append(s)
        self.t += s


def istemci(cevaplar, saat=None, robots=None):
    saat = saat or Saat()
    kuyruk = list(cevaplar)
    cagrilar = []

    def ac(req, timeout):
        cagrilar.append(req.full_url)
        c = kuyruk.pop(0)
        if isinstance(c, Exception):
            raise c
        return 200, {}, json.dumps(c).encode()

    ist = KibarIstemci(aralik={m.HOST: 1.0}, ac=ac, robots_fetch=robots, uyku=saat.uyku, saat=saat)
    return ist, cagrilar, saat


def http(kod, ra=None):
    h = Message()
    if ra is not None:
        h["Retry-After"] = str(ra)
    return urllib.error.HTTPError("https://api.datacite.org/dois", kod, "x", h, io.BytesIO(b""))


def test_url_oneki_ve_sorgu():
    u = m.url_kur("maize yield", 2, 500)
    assert "prefix=10.17605" in u and "query=maize+yield" in u and "page[size]=100" in u and "page[number]=2" in u


def test_bos_sorgu_reddedilir():
    import pytest
    with pytest.raises(ValueError):
        m.url_kur("  ")


def test_yalniz_ustveri_yazar_yok_dis_onek_atilir():
    k = m.kayit(oge("10.17605/OSF.IO/ABCDE"))
    assert k["doi"] == "10.17605/osf.io/abcde" and k["lisans"] == "CC BY 4.0" and "creators" not in json.dumps(k)
    assert "Kişi Adı" not in json.dumps(k, ensure_ascii=False)
    assert m.kayit(oge("10.5281/zenodo.1")) is None
    assert m.kayit(oge("10.17605/osf.io/x", titles=[])) is None


def test_doi_ile_tekillestirme_ve_toplam():
    ist, cagri, _ = istemci([{"meta": {"total": 3}, "data": [oge("10.17605/osf.io/a"), oge("10.17605/OSF.IO/A"), oge("10.17605/osf.io/b")]}])
    r = m.ara("agriculture", ist, en_cok_sayfa=2, boyut=25)
    assert [k["doi"] for k in r["kayitlar"]] == ["10.17605/osf.io/a", "10.17605/osf.io/b"]
    assert r["toplam"] == 3 and r["sayfa"] == 1 and r["hata"] is None and len(cagri) == 1  # kısa sayfa: durur


def test_sayfalar_arasi_en_az_1_sn():
    tam = [oge(f"10.17605/osf.io/a{i}") for i in range(2)]
    ist, cagri, saat = istemci([{"meta": {"total": 4}, "data": tam}, {"meta": {"total": 4}, "data": [oge("10.17605/osf.io/z1"), oge("10.17605/osf.io/z2")]}])
    r = m.ara("x", ist, en_cok_sayfa=2, boyut=2)
    assert len(r["kayitlar"]) == 4 and len(cagri) == 2
    assert saat.uykular and min(saat.uykular) >= 1.0


def test_429_retry_after_beklenir_sonra_devam():
    ist, cagri, saat = istemci([http(429, 5), {"meta": {"total": 1}, "data": [oge("10.17605/osf.io/a")]}])
    r = m.ara("x", ist)
    assert r["hata"] is None and len(r["kayitlar"]) == 1 and 5 in saat.uykular


def test_kalici_hata_kismi_sonucu_ve_hatayi_dondurur():
    ist, _, _ = istemci([http(403)])
    r = m.ara("x", ist)
    assert r["kayitlar"] == [] and "HTTP 403" in r["hata"]


def test_bozuk_json_hata_olarak_doner():
    ist = KibarIstemci(aralik={m.HOST: 1.0}, ac=lambda req, t: (200, {}, b"<html>"), uyku=lambda s: None, saat=Saat())
    assert m.ara("x", ist)["hata"] == "yanıt JSON değil"


def test_robots_yasagi_istek_atmaz():
    cagri = []
    robots = lambda u: (b"User-agent: *\nDisallow: /\n", u)  # noqa: E731
    ist = KibarIstemci(aralik={m.HOST: 1.0}, ac=lambda r, t: cagri.append(r) or (200, {}, b"{}"), robots_fetch=robots,
                       uyku=lambda s: None, saat=Saat())
    r = m.ara("x", ist)
    assert cagri == [] and "robots" in r["hata"]


def test_hiz_yapilandirmada_ve_varsayilan_en_az_1sn():
    from app.dis_kaynak_erisim import ayar
    assert ayar()["aralik_sn"][m.HOST] >= 1.0
    assert isinstance(ErisimHatasi("x"), Exception)


def test_varsayilan_istemcide_robots_kapisi_acik():
    ist = m._istemci()
    assert ist.robots_fetch is not None
