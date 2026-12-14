"""Online Farm Trials okuyucusu: yalnız üstveri, lisans ve atıf, kişi adı yok, robots ve hız."""
import io
import os
import urllib.error
from email.message import Message

import pytest

from app import oft_arama as m
from app.dis_kaynak_erisim import KibarIstemci

ORNEK = os.path.join(os.path.dirname(__file__), "fixtures", "oft_arama_ornek.html")
ROBOTS = (b"User-agent: *\nDisallow: /admin\nDisallow: /error\nDisallow: /utils\nDisallow: /*export.php\nCrawl-delay: 1\n")


def sayfa():
    return open(ORNEK, encoding="utf-8").read()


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
        return 200, {}, c if isinstance(c, bytes) else c.encode()

    rf = (lambda u: (robots, u)) if robots is not None else None
    return KibarIstemci(aralik={m.HOST: 1.0}, ac=ac, robots_fetch=rf, uyku=saat.uyku, saat=saat), cagrilar, saat


def http(kod, ra=None):
    h = Message()
    if ra is not None:
        h["Retry-After"] = str(ra)
    return urllib.error.HTTPError("https://www.farmtrials.com.au/Advanced-Search", kod, "x", h, io.BytesIO(b""))


def test_url_yalniz_arama_sayfasi():
    u = m.url_kur("cotton", 50, 25)
    assert u.startswith("https://www.farmtrials.com.au/Advanced-Search?") and "query=cotton" in u and "offset=50" in u
    assert "trial_data_explorer" not in u and "export.php" not in u


def test_bos_sorgu_reddedilir():
    with pytest.raises(ValueError):
        m.url_kur("  ")


def test_ornek_sayfa_alanlari():
    kayitlar, toplam = m.ayristir(sayfa())
    assert toplam == 2 and [k["deneme_no"] for k in kayitlar] == ["40134", "41556"]
    k = {x["deneme_no"]: x for x in kayitlar}
    assert k["41556"]["lisans"] == "CC BY 4.0" and k["41556"]["lisans_durumu"] == "belirtilmiş"
    assert k["41556"]["kurumlar"] == ["Hart Field Site Group"] and k["41556"]["yil"] == 2025 and k["41556"]["yer"] == "Hart, SA"
    assert k["41556"]["adres"] == "https://www.farmtrials.com.au/trial/41556"
    assert any("Wheat" in u for u in k["41556"]["urun"])
    assert k["40134"]["fonlayanlar"] == ["Grains Research and Development Corporation"]
    assert set(m._ALANLAR) == set(k["41556"])


def test_lisansi_belirsiz_isaretlenir():
    k = {x["deneme_no"]: x for x in m.ayristir(sayfa())[0]}["40134"]
    assert k["lisans"] == m.LISANS_BELIRSIZ == "lisans_belirsiz" and k["lisans_durumu"] == "lisans_belirsiz"


def test_atif_sitenin_bicimini_izler():
    k = {x["deneme_no"]: x for x in m.ayristir(sayfa())[0]}["41556"]
    assert k["atif"].startswith("Hart Field Site Group (2025) ")
    assert "Online Farm Trials. Federation University Australia & GRDC. Available at: https://www.farmtrials.com.au/trial/41556 [report]" in k["atif"]
    assert m.atif([], None, "T", "1").startswith("Katkıcı kurum belirtilmemiş (s.t.) T.")


def test_kisi_adi_ve_eposta_alinmaz():
    html = sayfa().replace(
        '<div class="trial-aim">',
        '<span class="trial_authors"><a href="x">Dr Ayşe Örnek ayse@ornek.org</a></span><div class="trial-aim">', 1)
    assert "Örnek" in html
    kayitlar, _ = m.ayristir(html)
    duz = repr(kayitlar)
    assert "Ayşe" not in duz and "ayse@" not in duz and "@" not in duz


def test_ara_tekillestirir_ve_toplam_verir():
    ist, cagrilar, _ = istemci([sayfa()])
    r = m.ara("wheat", ist, en_cok_sayfa=3, boyut=25)
    assert [k["deneme_no"] for k in r["kayitlar"]] == ["40134", "41556"]
    assert r["toplam"] == 2 and r["sayfa"] == 1 and r["hata"] is None and r["lisans_belirsiz"] == 1
    assert len(cagrilar) == 1 and "trial_data_explorer" not in cagrilar[0]


def test_robots_yasagi_istek_atmaz():
    ist, cagrilar, _ = istemci([sayfa()], robots=b"User-agent: *\nDisallow: /\n")
    r = m.ara("wheat", ist)
    assert r["kayitlar"] == [] and "robots" in r["hata"] and cagrilar == []


def test_robots_export_ve_explorer_yolu():
    # robots.txt export.php'yi yasaklar; okuyucu bu yola hiç gitmez, istemci de izin vermez
    ist, cagrilar, _ = istemci([b"x"])
    with pytest.raises(Exception, match="robots"):
        ist.getir("https://www.farmtrials.com.au/foo/export.php?x=1", kabul="text/html")
    assert cagrilar == [] or all("export.php" not in c for c in cagrilar)


def test_en_az_bir_saniye_ara_ve_retry_after():
    ist, cagrilar, saat = istemci([http(429, 7), sayfa(), sayfa()])
    m.ara("a", ist)
    assert saat.uykular and max(saat.uykular) >= 7
    m.ara("b", ist)
    assert len(cagrilar) == 3


def test_hata_kismi_sonuc_ve_metin_verir():
    ist, _, _ = istemci([http(403)])
    r = m.ara("a", ist)
    assert r["kayitlar"] == [] and "403" in r["hata"]


def test_hizli_ikinci_istek_beklenir():
    ist, cagrilar, saat = istemci([sayfa(), sayfa()])
    m.ara("a", ist)
    m.ara("b", ist)
    assert saat.uykular and min(saat.uykular) >= 0.99


def test_varsayilan_istemcide_robots_kapisi_acik():
    ist = m._istemci()
    assert ist.robots_fetch is not None
