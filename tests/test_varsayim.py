"""Varsayım motoru: fikri yapay zekâ verir, kod eler, kanıtı veri arar, sonuç yapay zekâya geri döner."""
import json

import pytest

from app import kesif_motoru as km, knowledge, varsayim as v
from tests import test_kesif_motoru as kt
from tests.test_kesif_motoru import ILLER, SIMDI, YILLAR, _iklim, _seri

ortam = kt.ortam
ONERI = {"urun": "arpa", "olcu": "yağış", "ilk_ay": 4, "son_ay": 5, "onceki_yil": False, "yon": "artar",
         "neden": "Tane dolumunda su isteği yüksektir."}


def _rota(*oneriler):
    cagri = []

    def rota(yuk, system=None, validate=None):
        cagri.append(json.loads(yuk))
        metin = json.dumps({"varsayimlar": list(oneriler)})
        assert validate(metin)
        return metin
    rota.cagri = cagri
    return rota


def _calis(ortam, rota, gun=22, **ek):
    d, tuik, hazine, _, _ = ortam
    return v.calistir(d, tuik, hazine, d / "varsayimlar.json", iklim_dizin=d, rota=rota, karistirma=300, simdi=SIMDI.replace(day=gun), **ek)


@pytest.mark.parametrize("degis, neden", [
    ({"urun": "ejder meyvesi"}, "Ürün"), ({"olcu": "rüzgâr"}, "tanımsız"), ({"yon": "belki"}, "tanımsız"), ({"neden": " "}, "tanımsız"),
    ({"son_ay": 9}, "Pencere"), ({"ilk_ay": 11, "son_ay": 2}, "Pencere"), ({"ilk_ay": "nisan"}, "Pencere"), ({"son_ay": 6}, "mevsim"),
    ({"neden": "Verim 20 kilo artar."}, "sayı"), ({"ilk_ay": 5, "son_ay": 5}, "daha önce"),
])
def test_kod_kapisi(degis, neden):
    gecmis = [v.suz({**ONERI, "ilk_ay": 5}, ["arpa"], [])[0]]
    assert neden in v.suz({**ONERI, **degis}, ["arpa"], gecmis)[1]


def test_ertesi_yila_tasan_pencere():
    p = v.pencere(11, 2, True)
    assert p == (-1, (11, 12, 13, 14)) and v.etiket(p) == "kasım–şubat"
    assert v.etiket(v.pencere(9, 11, True)) == "önceki yıl eylül–kasım" and v.etiket(v.pencere(5, 5, False)) == "mayıs"
    iklim = {("yağış", "Adana", y, a): 1000 * (y - 2000) + a for y in (2009, 2010) for a in range(1, 13)}
    assert km.mevsimlik(iklim, "yağış", "Adana", 2010, p) == 9011 + 9012 + 10001 + 10002


def test_tutan_varsayim_hafizaya_girer_tersi_isaretlenir(ortam):
    ters = {**ONERI, "ilk_ay": 5, "son_ay": 6, "yon": "azalır", "neden": "Yağış hastalığı artırır."}
    ilgisiz = {**ONERI, "olcu": "sıcaklık", "ilk_ay": 7, "son_ay": 8}
    r = _calis(ortam, _rota(ONERI, ters, ilgisiz, {**ONERI, "urun": "uzay marulu"}))
    assert [x["durum"] for x in r["yeni"]] == [v.DESTEK, v.TERS, v.DESTEK_YOK] and r["elenen"] == ["Ürün verilen listede yok"]
    assert (r["oneri"], r["toplam"], r["toplam_bulunan"], r["yeni_kayit"], r["publish_enabled"]) == (4, 3, 2, 2, False)
    k = {e["payload"]["measures"]["mevsim"]: e for e in knowledge.latest(ortam[2], kinds=["discovery"])}
    p = k["nisan–mayıs"]["payload"]
    assert k["nisan–mayıs"]["origin"] == "varsayim" and p["evidence"] == km.ETIKET and p["measures"]["aylar"] == [4, 5]
    assert p["proposed_reason"] == ONERI["neden"] and p["reason_tested"] is False and "neden kanıtı değildir" in p["finding"]
    assert "proposed_reason" not in k["mayıs–haziran"]["payload"] and "tersi çıktı" in k["mayıs–haziran"]["payload"]["hypothesis"]


def test_sonuclar_yapay_zekaya_doner_ve_ayni_fikir_yinelenmez(ortam):
    _calis(ortam, _rota(ONERI))
    kesif = ortam[0] / "kesif.json"
    kesif.write_text(json.dumps({"yillar": [2004, 2025], "bulgular": km.calistir(*ortam[:4], iklim_dizin=ortam[0], karistirma=100, simdi=SIMDI)["bulgular"]}))
    rota = _rota(ONERI)
    r = _calis(ortam, rota, 23, kesif_durumu=kesif)
    yuk = rota.cagri[0]
    assert yuk["sinananlar"][0].startswith("arpa: nisan–mayıs yağış artınca verim artar → desteklendi (yaklaşık yüzde ")
    assert yuk["urunler"] == ["arpa"] and "ilkbahar döneminde" in yuk["mevsim_bulgulari"][0]
    assert r["elenen"] == ["Bu varsayım daha önce sınandı"] and r["toplam"] == 1 and r["yeni_kayit"] == 0


def test_esik_butun_varsayimlara_gore_konur_tesaduf_elenir():
    adaylar = [v.suz({**ONERI, "olcu": o, "ilk_ay": a, "son_ay": b}, ["arpa"], [])[0] for o in km.OLCU for a in range(1, 7) for b in (a, a + 1)]
    gecen = 0
    for t in range(6):
        liste = [dict(x) for x in adaylar]
        gecen += bool(v.sina(liste, _seri(_iklim(t), 0, t + 50), _iklim(t), karistirma=300))
        assert {x["aile"] for x in liste} == {len(adaylar)}
    assert gecen == 0


def test_hasattan_sonraki_havayla_da_cikan_iliski_duser():
    # Her yıl tersine dönen hava: gelecek yılın yağışı da bu yılın verimini "açıklar", o hâlde ilişki havadan gelmiyor.
    iklim = {k: 50 + 20 * (-1) ** k[2] + x / 100 for k, x in _iklim().items()}
    seri = {("arpa", il): {y: 1 + .1 * (-1) ** y + .001 * i for y in YILLAR} for i, il in enumerate(ILLER)}
    x = v.suz(ONERI, ["arpa"], [])[0]
    assert v.sina([x], seri, iklim, karistirma=300) == [] and "hasattan sonraki" in x["neden_yok"]


def test_yapay_zeka_yoksa_ya_da_cevap_vermezse_adim_dusmez(ortam):
    def hata(metin):
        def rota(*a, **k):
            raise RuntimeError(metin)
        return rota
    assert _calis(ortam, hata("Model credentials or model ID not configured"))["durum"] == "yapay zekâ tanımlı değil"
    assert _calis(ortam, hata("HTTP 429"))["durum"] == "yapay zekâ cevap vermedi: HTTP 429"


def test_veri_degisince_eldeki_varsayimlar_yeniden_sinanir(ortam):
    _calis(ortam, _rota(ONERI))
    yol = ortam[0] / "varsayimlar.json"
    durum = json.loads(yol.read_text(encoding="utf-8"))
    durum["veri_ozeti"], durum["varsayimlar"][0]["durum"] = "eski", v.DESTEK_YOK
    yol.write_text(json.dumps(durum), encoding="utf-8")
    r = _calis(ortam, _rota(), 23)
    assert r["toplam_bulunan"] == 1 and r["yeni"] == [] and len(r["bulunan"]) == 1
