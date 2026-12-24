"""Açık dünya taraması: arama yoksa hüküm yok, alıntısı sayfada olmayan karar sayılmaz, iç ağa ve yasak sayfaya istek gitmez (ağ ve model yok)."""
import json

import pytest

from app import acik_kaynak as ak, robots_gate

DUSUNCE = {"hipotez": "Birlik her bahçenin sonucunu yazınca örtü seçimi iyileşir.", "uygulama": "Kirazda örtü sonucu defteri", "uygulama_arama": "orchard mulch record cooperative",
           "eksik_halka": {"halka": "kayıt", "tanim": "Sonuç aynı biçimde yazılınca kapanır."}, "halkalar": [{"aramalar": ["spain orchard mulch"]}]}
GENEL = lambda host, port, type=None: [(0, 0, 0, "", ("93.184.216.34", 443))]
METIN = "The orchard cooperative records every mulch result and shares the farm data each season."


def _yanit(*hostlar):
    return {"results": [{"url": f"https://{h}/orchard-farm", "title": f"Orchard farm {h}", "content": METIN, "engines": ["bing"]} for h in hostlar]}


def _rota(*sayfalar):
    def rota(p, system=None, validate=None):
        rota.istek = json.loads(p)
        metin = json.dumps({"sayfalar": list(sayfalar)}, ensure_ascii=False)
        assert validate(metin)
        return metin
    return rota


def _karar(no=1, **k):
    return {"no": no, "ayni_is": True, "halkalar": ["uygulama"], "kim": "Coop", "alinti": "records every mulch result and shares", **k}


def _tara(*kararlar, yanit=None):
    return ak.tara(DUSUNCE, _rota(*kararlar), fetcher=lambda url: yanit or _yanit("a.org", "b.org"), oku=lambda url: "")


def test_hukmu_sayfada_gorulen_halka_verir():
    assert _tara(_karar(halkalar=["uygulama", "kayıt", "uydurma"]))["hukum"] == ak.VAR
    r = _tara(_karar(), _karar(2, ayni_is=False, halkalar=["kayıt"]))
    assert r["hukum"] == ak.KISMEN and r["bakilan"] == 2 and "Coop (uygulama)" in ak.cumle(r)
    assert _tara(_karar(ayni_is=False))["hukum"] == ak.GORULMEDI


def test_alintisi_sayfada_olmayan_karar_sayilmaz():
    with pytest.raises(ValueError):
        _tara(_karar(alinti="bu cümle hiçbir sayfada geçmiyor, uydurma"), _karar(9), "bozuk", _karar(2, alinti="kısa"))


def test_arama_hizmeti_yoksa_benzeri_yok_denmez_sonucsuz_arama_ayridir():
    def kapali(url):
        raise OSError("connection refused")
    with pytest.raises(ak.AramaYok):
        ak.tara(DUSUNCE, _rota(), fetcher=kapali)
    assert _tara(yanit={"results": []}) == {"hukum": ak.SONUCSUZ, "sayfalar": [], "bakilan": 0}


def test_ongorude_yarini_yasayan_yer_de_aranir():
    assert ak.sorgular(DUSUNCE) == [("Kirazda örtü sonucu defteri", "tr"), ("orchard mulch record cooperative", "en"), ("orchard mulch record cooperative farmers cooperative service programme", "en")]
    assert ak.sorgular({**DUSUNCE, "ongoru": {"yer": "İspanya"}})[-1] == ("spain orchard mulch", "en")


def test_ic_aga_yasak_sayfaya_ve_kara_listeye_istek_gitmez():
    robots_gate.clear()
    gidilen = []
    getir = lambda url, hosts, accept, kes: gidilen.append((url, hosts)) or (f"<html><body><article><p>{METIN * 5}</p></article></body></html>".encode(), url)
    serbest, yasak = (lambda url: (b"User-agent: *\nDisallow:", url)), (lambda url: (b"User-agent: *\nDisallow: /", url))
    ic = lambda host, port, type=None: [(0, 0, 0, "", ("93.184.216.34", 443)), (0, 0, 0, "", ("10.0.0.5", 443))]
    oku = lambda url, robots=serbest, coz=GENEL: ak.sayfa_oku(url, getir, robots, coz)
    assert oku("https://acik.example/x") and gidilen == [("https://acik.example/x", {"acik.example"})]
    for bos in (oku("http://acik.example/x"), oku("https://ic.example/x", coz=ic), oku("https://acik.example:8443/x"), oku("https://u:p@acik.example/x"), oku("https://www.mgm.gov.tr/x"), oku("https://mgm.gov.tr/x"), oku("https://www.migros.com.tr/x"),
                oku("https://yasak.example/x", robots=yasak)):
        assert bos == ""
    assert len(gidilen) == 1
    robots_gate.clear()


def test_uzun_sayfadan_dusunceye_yakin_cumle_okunur():
    m = ak._parca("Unrelated text about weather. " * 300 + METIN, "orchard mulch records")
    assert METIN in m and len(m) <= ak.METIN + 200
