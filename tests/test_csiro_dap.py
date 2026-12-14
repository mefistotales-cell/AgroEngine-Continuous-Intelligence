"""CSIRO DAP üstveri okuyucusu: yalnız üstveri, lisans ve atıf, kişi adı alanı yok, robots ve hız."""
import io
import json
import urllib.error
from email.message import Message

import pytest

from app import csiro_dap as m
from app.dis_kaynak_erisim import KibarIstemci

ROBOTS = (b"User-agent: *\nDisallow: /dap/\nAllow: /dap/ws/v2/\nDisallow: /dap/ws/v2/collections/*/data/\n"
          b"Disallow: /dap/ws/v2/collections/*downloadzip\nDisallow: /dap/api/v2/\nDisallow: /dap/ws/v2/domains/\n")


def oge(doi="10.25919/abcd-1234", baslik="Buğday verisi", lisans="Creative Commons Attribution 4.0 International Licence", **k):
    d = {"title": baslik, "description": "Kısa açıklama " * 40, "doi": doi, "licence": lisans,
         "licenceLink": {"href": "https://data.csiro.au/dap/ws/v2/licences/1"},
         "attributionStatement": f"Yazar, A. (2026): {baslik}. CSIRO. Data Collection. https://doi.org/{doi}",
         "published": "2026-11-11T10:32:56.643+11:00", "collectionType": "Data", "domainType": "Everything Else",
         "dataRestricted": "FALSE", "landingPage": {"href": "https://data.csiro.au/collection/csiro:1"},
         "leadResearcher": "Gizli Kişi", "contributors": ["Başka Kişi"]}
    d.update(k)
    return d


def sayfa(ogeler, toplam=None, sonraki=True):
    return json.dumps({"totalResults": str(toplam if toplam is not None else len(ogeler)), "dataCollections": ogeler,
                       "next": {"href": "https://data.csiro.au/dap/ws/v2/collections.json?p=2"} if sonraki else None})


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
        return 200, {}, c.encode()

    rf = (lambda u: (robots, u)) if robots is not None else None
    return KibarIstemci(aralik={m.HOST: 1.0}, ac=ac, robots_fetch=rf, uyku=saat.uyku, saat=saat), cagrilar, saat


def http(kod, ra=None):
    h = Message()
    if ra is not None:
        h["Retry-After"] = str(ra)
    return urllib.error.HTTPError("https://data.csiro.au/dap/ws/v2/collections", kod, "x", h, io.BytesIO(b""))


def test_url_yalniz_izinli_koleksiyon_yolu():
    u = m.url_kur("wheat", 2, 500)
    assert u.startswith("https://data.csiro.au/dap/ws/v2/collections.json?") and "q=wheat" in u and "rpp=50" in u and "p=2" in u
    for yasak in ("/data/", "download", "/mount", "/dap/api/", "/domains/"):
        assert yasak not in u


def test_bos_sorgu_reddedilir():
    with pytest.raises(ValueError):
        m.url_kur(" ")


def test_kayit_alanlari_ve_kisi_adi_yok():
    k = m.kayit(oge())
    assert set(k) == set(m.ALANLAR)
    assert k["doi"] == "10.25919/abcd-1234" and k["lisans_durumu"] == "belirtilmiş" and k["yayin"] == "2026-11-11"
    assert k["atif"].startswith("Yazar, A. (2026)") and k["adres"] == "https://data.csiro.au/collection/csiro:1"
    assert len(k["aciklama"]) <= 300 and k["kisitli"] is False
    assert "Gizli Kişi" not in repr(k) and "Başka Kişi" not in repr(k)


def test_lisansi_belirsiz_isaretlenir():
    k = m.kayit(oge(lisans=None, licenceLink=None))
    assert k["lisans"] == "lisans_belirsiz" and k["lisans_durumu"] == "lisans_belirsiz" and k["lisans_adres"] is None


def test_kisitli_koleksiyon_isaretlenir():
    assert m.kayit(oge(dataRestricted="TRUE"))["kisitli"] is True


def test_doisiz_ya_da_basliksiz_ogeler_sayilmaz():
    assert m.kayit(oge(doi="")) is None and m.kayit(oge(baslik="")) is None and m.kayit(None) is None


def test_ara_tekillestirir_ve_toplam_verir():
    ist, cagrilar, _ = istemci([sayfa([oge("10.25919/a"), oge("10.25919/a"), oge("10.25919/b")], toplam=94, sonraki=False)])
    r = m.ara("wheat", ist, en_cok_sayfa=3, boyut=25)
    assert [k["doi"] for k in r["kayitlar"]] == ["10.25919/a", "10.25919/b"]
    assert r["toplam"] == 94 and r["sayfa"] == 1 and r["hata"] is None and r["lisans_belirsiz"] == 0 and len(cagrilar) == 1
    assert "ai-train=no" in r["uyari"]


def test_ikinci_sayfa_en_az_bir_saniye_sonra():
    tam = [oge(f"10.25919/x{i}") for i in range(2)]
    ist, cagrilar, saat = istemci([sayfa(tam), sayfa(tam[:1], sonraki=False)])
    r = m.ara("a", ist, en_cok_sayfa=3, boyut=2)
    assert r["sayfa"] == 2 and len(cagrilar) == 2 and saat.uykular and min(saat.uykular) >= 0.99


def test_retry_after_beklenir():
    ist, _, saat = istemci([http(429, 9), sayfa([oge()], sonraki=False)])
    r = m.ara("a", ist)
    assert r["hata"] is None and max(saat.uykular) >= 9


def test_robots_indirme_yolunu_engeller():
    ist, cagrilar, _ = istemci([b"x"])
    with pytest.raises(Exception, match="robots"):
        ist.getir("https://data.csiro.au/dap/ws/v2/collections/79067/data/file.csv")
    with pytest.raises(Exception, match="robots"):
        ist.getir("https://data.csiro.au/dap/api/v2/collections")
    assert cagrilar == []


def test_izinli_yol_robotsla_gecer():
    ist, cagrilar, _ = istemci([sayfa([oge()], sonraki=False)])
    assert m.ara("wheat", ist)["kayitlar"] and len(cagrilar) == 1


def test_robots_tumunu_yasaklarsa_istek_atmaz():
    ist, cagrilar, _ = istemci([sayfa([oge()])], robots=b"User-agent: *\nDisallow: /\n")
    r = m.ara("wheat", ist)
    assert r["kayitlar"] == [] and "robots" in r["hata"] and cagrilar == []


def test_http_hatasi_kismi_sonuc_ve_metin_verir():
    ist, _, _ = istemci([http(403)])
    r = m.ara("a", ist)
    assert r["kayitlar"] == [] and "403" in r["hata"]


def test_json_olmayan_yanit():
    ist, _, _ = istemci(["<html>kabuk</html>"])
    assert m.ara("a", ist)["hata"] == "yanıt JSON değil"


def test_varsayilan_istemcide_robots_kapisi_acik():
    assert m._istemci().robots_fetch is not None
