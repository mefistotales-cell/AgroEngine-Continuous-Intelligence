"""Makale yazarı: haber niteliğinde yazı, kod süzgeci, bağımsız denetim ve düzeltme turları (ağ ve model yok)."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import time

import pytest

from app import makale as m
from app.engine_registry import LAYERS
from tests.ornek_yazi import UYGUN, yazi

ORNEK = json.loads((Path(__file__).parent / "fixtures" / "makale_ornek.json").read_text(encoding="utf-8"))
KAYNAK = [{"no": 1, "tur": "ana araştırma", "baslik": "Drip irrigation in cotton", "yil": 2026, "metin": "Water use fell by 38 percent.", "kaynak": "https://doi.org/10.1/a"},
          {"no": 2, "tur": "Türkiye üretimi", "baslik": "TÜİK pamuk", "yil": 2025, "metin": "Şanlıurfa yüzde 42.", "kaynak": "https://data.tuik.gov.tr"}]
DUZELT = {"verdict": "düzeltilmeli", "issues": ["Nebraska sonucu Idaho'ya yazılmış"]}


def _sorun(yazi_, kaynaklar=KAYNAK, plan="arastirma", notlar=""):
    return " | ".join(m.suzgec(m.coz(json.dumps(yazi_)), plan, kaynaklar, notlar))


def test_elle_yazilmis_ornek_gecer_ve_kaynaklari_bagli():
    """Editörün istediği biçim: gerçek araştırmalardan yazılmış örnek yazı süzgeçten değişmeden geçer."""
    assert m.V2_KATMAN in LAYERS
    assert _sorun(ORNEK["yazi"], ORNEK["kaynaklar"]) == ""
    y = m.coz(json.dumps(ORNEK["yazi"]))
    s = m.sonuc_kaydi({"yazi": y, "denetim": UYGUN, "tur": 1}, ORNEK["kaynaklar"], kategori="Araştırma yazısı")
    assert s["bicim"] == m.BICIM and s["publish_enabled"] is False and s["kategori"] == "Araştırma yazısı"
    assert "?" not in s["govde"] and "[1]" not in s["govde"] and "yapay zek" not in s["govde"].lower()
    assert "Kaynaklar\nPrecision Nitrogen Management" in s["govde"] and "https://data.tuik.gov.tr" in s["kaynaklar"]
    assert s["bolum_kaynaklari"][2] == ["Kurak mısırdan sulu patatese aynı yön", [ORNEK["kaynaklar"][i]["kaynak"] for i in (2, 3)]]


def test_ortak_yazi_iki_planda_gecer():
    assert _sorun(yazi()) == "" and _sorun(yazi("sorun"), plan="sorun") == ""


def test_soru_cevap_bicimi_gecmez():
    """22 Aralık 2026'da panele düşen eski biçim: soru başlıkları, "kanıt gerekli", "Kaynaklarda yer almıyor"."""
    eski = yazi(baslik="Çiftçi verisi kimin")
    for b, baslik in zip(eski["bolumler"], ("Sorun ne, neden oluyor", "Türkiye'de neden uygulanmıyor", "Çiftçiye ne kazandırır",
                                            "Hangi kurumlar sorumlu", "Çukurova'da nasıl denenir")):
        b["ara_baslik"] = baslik
    eski["bolumler"][1]["metin"] += " Türkiye'de neden uygulanmadığı bilinmiyor; kanıt gerekli. Yatırım maliyeti özette yer almıyor."
    eski["sonuc"] += " Bu yöntem Türkiye'de işe yarar mı?"
    s = _sorun(eski)
    assert all(x in s for x in ("Soru gibi başlık", "Yazıda soru var", "Eksik bilgiden", "Türkiye hakkında kesin hüküm"))


@pytest.mark.parametrize("cumle, beklenen", [
    ("Gelir yüzde 77 arttı.", "Kaynaklarda geçmeyen sayı: 77"),
    ("Üretimin yüzde 42'si tek ilden geliyor.", "2 numaralı kaynağı ekle"),
    ("Bu yöntem çiftçi için mucize niteliğinde.", "Abartılı ifade"),
    ("The method worked.", "İngilizce sözcük"),
    ("Bu yazıyı yapay zekâ hazırladı.", "yapay zekâ"),
    ("\n- birinci adım", "Madde işareti"),
    ("Türkiye'de verimi artıracaktır.", "kesin hüküm"),
    ("Deneme 水 ile yapıldı.", "Yabancı alfabe"),
    ("Fark özellikle yazın en sıcak haftalarında belirginleşti.", "birden çok kez"),
])
def test_kod_suzgeci(cumle, beklenen):
    assert beklenen in _sorun(yazi(ek=cumle))


NOT = "İkisinin birlikte değişmesi, yağışın bu artışa neden olduğunu tek başına göstermez."


@pytest.mark.parametrize("cumle, beklenen", [
    (NOT, None),
    ("Bu bir neden-sonuç bulgusu değil, birlikte değişimdir.", None),
    (NOT + " Nisanı yağışlı geçen yıllarda verim de yüksek çıktı.", None),
    ("Nisanı yağışlı geçen yıllarda verim de yüksek çıktı.", "neden olmadığını"),
    (NOT + " Nisan yağmuru arpada verimi artırdı.", "İlişki neden gibi"),
    (NOT + " Sıcak hava verimi düşürüyor.", "İlişki neden gibi"),
    (NOT + " Yağış verimi artırabilir.", None),
    (NOT + " Çözümleme bunu kanıtladı.", "İlişki neden gibi"),
])
def test_kesif_yazisinda_iliski_neden_gibi_yazilmaz(cumle, beklenen):
    s = _sorun(yazi("kesif", ek=cumle), plan="kesif")
    assert (beklenen in s) if beklenen else s == "", s
    assert "bir deneme değil" in m.sistem("kesif") and "bir deneme değil" not in m.sistem("arastirma")


def test_yapay_zeka_konulu_arastirma_yazilabilir():
    kaynak = [{**KAYNAK[0], "metin": "A deep learning model detected leaf disease."}, KAYNAK[1]]
    assert _sorun(yazi(ek="Yapay zekâ modeli yaprak hastalığını fotoğraftan tanıdı."), kaynak) == ""


def test_yazi_konulari_baglar(monkeypatch):
    iki = [KAYNAK[0], {**KAYNAK[0], "no": 2, "tur": "bağlantılı araştırma", "kaynak": "https://doi.org/10.1/b"}]
    assert "tek araştırmaya dayanıyor" in _sorun(yazi(), iki) and _sorun(yazi(kaynak=(1, 2)), iki) == ""
    y = yazi(kaynak=(1, 2))
    y["bolumler"] = [b for b in y["bolumler"] if b["tur"] != "baglanti"]
    assert "Eksik bölüm türü: baglanti" in _sorun(y, iki)
    y["bolumler"] = [b for b in y["bolumler"] if b["tur"] != "uygulama"]
    assert "uygulama, baglanti" in _sorun(y, iki)
    monkeypatch.setattr(m, "EN_AZ_YAZI", 1500)
    y = yazi(ilgisiz_kaynak=[2])
    y["bolumler"] = [b for b in y["bolumler"] if b["tur"] != "baglanti"]
    assert _sorun(y, iki) == "", "konuyla ilgisi olmayan yayın zorla bağlanmaz"


def test_turkiye_bolumu_olasilik_kipinde_olmali():
    y = yazi()
    y["bolumler"][-1]["metin"] = "Yöntem ovalarda uygulanır ve suyu korur. Boruyu sulama birliği serer, çiftçi yalnız vanayı açar. " * 2 + "Ziraat odası makineyi verir."
    assert "olasılık kipiyle" in _sorun(y)
    assert "turkiye_ozeti" in _sorun(yazi(turkiye_ozeti="Kısa."))
    y = yazi()
    y["bolumler"][0]["kaynak"] = []
    assert "kaynak listesi boş" in _sorun(y)
    y["bolumler"][0]["kaynak"] = [9]
    assert "Verilmeyen kaynak numarası" in _sorun(y)


def test_uzunluk_ve_bicim():
    y = yazi()
    y["bolumler"][1]["metin"] = "Kısa."
    assert "Çok kısa bölüm" in _sorun(y) and "Başlık 20-110" in _sorun(yazi(baslik="Kısa"))
    assert m.coz("bozuk") is None and m.coz(json.dumps({**y, "bolumler": []})) is None and m.coz(json.dumps({**y, "giris": ""})) is None
    assert m.coz(json.dumps({**y, "bolumler": [{"tur": "fayda"}]})) is None


def _rota(*yazilar):
    sira, cagri = list(yazilar), []

    def rota(yuk, system=None, validate=None):
        cagri.append((json.loads(yuk), system))
        metin = json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
        assert validate(metin)
        return metin
    rota.cagri = cagri
    return rota


def _denetci(*kararlar):
    sira, cagri = list(kararlar), []

    def denetci(yuk, system, validate):
        cagri.append((yuk, system))
        return json.dumps(sira.pop(0))
    denetci.cagri = cagri
    return denetci


def test_duzeltme_turu_sorunlari_yazara_verir():
    rota, denetci = _rota(yazi(ek="Gelir yüzde 77 arttı."), yazi(), yazi()), _denetci(DUZELT, UYGUN)
    c = m.yaz("arastirma", KAYNAK, {"fayda": "su"}, rota, denetci)
    assert c["tur"] == 3 and c["denetim"]["verdict"] == "uygun"
    assert "77" in rota.cagri[1][0]["duzeltmeler"][0] and rota.cagri[1][0]["onceki_yazi"]["bolumler"]
    assert rota.cagri[2][0]["duzeltmeler"] == DUZELT["issues"]
    ilk, sistem = rota.cagri[0]
    assert "kaynak" not in ilk["kaynaklar"][0] and "soru sormaz" in sistem and "arastirma, fayda, uygulama" in sistem
    yuk, denetim_sistemi = denetci.cagri[0]
    assert denetim_sistemi == m.DENETIM and "they are allowed" in denetim_sistemi
    assert yuk["sources"][0]["excerpt"].startswith("[1] Drip irrigation") and yuk["sources"][1]["excerpt"].startswith("[2] TÜİK")


def test_uc_turda_duzelmeyen_yazi_editore_gitmez():
    with pytest.raises(ValueError, match="Idaho"):
        m.yaz("arastirma", KAYNAK, {}, _rota(yazi()), _denetci(DUZELT, DUZELT, DUZELT))


def test_saglayici_kesintisi_ve_sure_siniri_yaziyi_bekletir():
    def kesinti(*a):
        raise RuntimeError("HTTP 429")
    with pytest.raises(RuntimeError, match="bağımsız denetim yapılamadı"):
        m.yaz("arastirma", KAYNAK, {}, _rota(yazi()), kesinti)
    rota = _rota(yazi(ek="Gelir yüzde 77 arttı."))
    with pytest.raises(RuntimeError, match="süre doldu"):
        m.yaz("arastirma", KAYNAK, {}, rota, _denetci(), bitis=time.monotonic() - 1)
    assert len(rota.cagri) == 1


def test_uzun_ozetin_sonu_da_denetlenir():
    uzun = [{**KAYNAK[0], "metin": "Water. " * 600 + "Yield rose."}, KAYNAK[1], {**KAYNAK[0], "no": 3, "kaynak": "https://doi.org/10.1/c"}]
    parca = m._kanit(m.coz(json.dumps(yazi())), uzun)["sources"]
    assert len(parca) == 4 and "Yield rose." in parca[2]["excerpt"] and all(len(p["excerpt"]) < 2000 for p in parca), "anılmayan kaynak gönderilmez"


def test_notlarin_kaynak_numarasi_sayi_izni_vermez():
    notlar = {"cozumler": [{"ad": "Ortak depo", "aciklama": "Satış yayılır", "dayanak": [77]}]}
    assert "77" not in m._sayi_metni(notlar)
    y = copy.deepcopy(yazi(ek="Gelir yüzde 77 arttı."))
    assert "77" in _sorun(y, notlar=m._sayi_metni(notlar))
