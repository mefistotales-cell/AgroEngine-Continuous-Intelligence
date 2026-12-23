"""Yazı ustası: akıcı anlatı, kod süzgeci, bağımsız denetim ve düzeltme turları (ağ ve model yok)."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import time

import pytest

from app import arastirma_havuzu, makale as m
from app.engine_registry import LAYERS
from tests.ornek_yazi import COK_UYDURMA, UYGUN, yazi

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
    assert "?" not in s["govde"] and "yapay zek" not in s["govde"].lower() and "[" not in s["govde"] and "turkiye" not in s
    satirlar = s["govde"].split("\n\nKaynaklar\n")[0].split("\n")
    assert all(x == "" or len(x) > 90 and x[-1] in ".…" for x in satirlar), "yazı ara başlıksız akar"
    metin, kaynakca = s["govde"].split("\n\nKaynaklar\n")
    assert metin.startswith("Mısır haziranda") and "http" not in metin and "Precision" not in metin, "kaynaklar yalnız en sonda durur"
    assert [x[:2] for x in kaynakca.split("\n")] == ["1.", "2.", "3.", "4.", "5.", "6."] and "\n5. TÜİK" in kaynakca
    assert s["bolum_kaynaklari"][1] == ["Çözüm", [2, 3, 4]]


def test_ayni_kaynak_kaynakcada_bir_kez_durur():
    """Editör (22 Aralık 2026): "Kaynaklar sayfanın ortasında ve tekrar edip durmuş"."""
    ayni = [KAYNAK[0], {**KAYNAK[1], "metin": "Şanlıurfa yüzde 42."}, {**KAYNAK[1], "no": 3, "baslik": "TÜİK pamuk alanı"}]
    s = m.sonuc_kaydi({"yazi": m.coz(json.dumps(yazi(kaynak=(1, 2, 3)))), "denetim": UYGUN, "tur": 1}, ayni)
    assert s["govde"].count("https://data.tuik.gov.tr") == 1 and s["kaynaklar"] == ["https://doi.org/10.1/a", "https://data.tuik.gov.tr"]
    assert s["bolum_kaynaklari"][0] == ["Sorunun nedenleri", [1, 2]]


@pytest.mark.parametrize("cumle, beklenen", [
    ("Borulu parsellerde su tüketimi azaldı, hasat miktarı ise yerinde kaldı.", "Aynı bilgi birden çok kez"),
    ("Bu makalede sulama ele alındı.", "Rapor dili"), ("Bir çalışmada su azaldı.", "Rapor dili"), ("Araştırmacılara göre su azaldı.", "Rapor dili")])
def test_tekrar_ve_rapor_dili_gecmez(cumle, beklenen):
    assert beklenen in _sorun(yazi(ek=cumle))


def test_kuru_rapor_kipi_gecmez():
    y = yazi()
    assert _sorun(yazi(ek="Ark onarılmıştır.")) == "", "tek tük geçmesi yazıyı bozmaz"
    y["bolumler"][1]["metin"] = "Su azalmıştır [1]. Ürün korunmuştur. Pompa daha az çalışmıştır. Kuyu düzeyi yükselmiştir. Toprak nemi artmıştır. " \
                                "Yaprak canlı kalmıştır. Meyve irileşmiştir. Hasat erkene alınmıştır. Depo dolmuştur. Gelir artmaktadır."
    assert "yalın dille yaz" in _sorun(y)


def test_ortak_yazi_her_planda_gecer():
    assert _sorun(yazi()) == "" and _sorun(yazi("sorun"), plan="sorun") == "" and _sorun(yazi("kesif", ek=NOT), plan="kesif") == ""


def test_kaynak_numarasi_kaynakcaya_gore_verilir():
    """Yazıda anılmayan kaynak kaynakçaya girmez; bölümlerin kaynak kaydı yeni sıraya göredir."""
    kaynak = [KAYNAK[0], {**KAYNAK[0], "no": 2, "tur": "bağlantılı araştırma", "baslik": "Unused", "kaynak": "https://doi.org/10.1/b"},
              {**KAYNAK[0], "no": 3, "tur": "bağlantılı araştırma", "baslik": "Saline water", "kaynak": "https://doi.org/10.1/c"}, {**KAYNAK[1], "no": 4}]
    y = yazi(kaynak=(1, 3))
    y["bolumler"][2]["metin"] += " Üretimin yüzde 42'si Şanlıurfa'dadır [4]."
    assert _sorun(y, kaynak) == ""
    s = m.sonuc_kaydi({"yazi": m.coz(json.dumps(y)), "denetim": UYGUN, "tur": 1}, kaynak)
    assert "Şanlıurfa'dadır." in s["govde"] and "Unused" not in s["govde"] and s["bolum_kaynaklari"][2] == ["Türkiye'de uygulanırsa", [3]]
    assert s["govde"].endswith("2. Saline water, 2026. https://doi.org/10.1/c\n3. TÜİK pamuk, 2025. https://data.tuik.gov.tr")
    assert m.atiflar("a [2-4], b [1; 6]") == [1, 2, 3, 4, 6] and m.atifsiz("Su azalmıştır [1, 3].") == "Su azalmıştır."


def test_soru_cevap_bicimi_gecmez():
    """22 Aralık 2026'da panele düşen eski biçim: soru başlıkları, "kanıt gerekli", "Kaynaklarda yer almıyor"."""
    eski = yazi(baslik="Çiftçi verisi kimin")
    eski["bolumler"][1]["metin"] += " Türkiye'de neden uygulanmadığı bilinmiyor; kanıt gerekli. Yatırım maliyeti özette yer almıyor."
    eski["sonuc"] += " Bu yöntem Türkiye'de işe yarar mı?"
    s = _sorun(eski)
    assert all(x in s for x in ("Soru gibi başlık", "Yazıda soru var", "yokluğundan", "Türkiye hakkında kesin hüküm"))


@pytest.mark.parametrize("cumle", [
    "Bu konuda kaynak yok.", "Yönteme ilişkin kanıt bulunmamaktadır.", "Kanıtı yok.", "Türkiye'de uygulanmasına ilişkin veri yoktur.", "Bu konuda yeterli çalışma yapılmamıştır.",
    "Yöntem yerel koşullarda araştırılmamıştır.", "Daha fazla araştırmaya ihtiyaç vardır.", "Etkinin süresi bilinmemektedir.", "Yerel uyumu belirsizdir.",
    "Sonuçlar doğrudan genellenemez.", "Veriler sınırlıdır.", "Sonucun yerel denemelerle doğrulanması gerekir.", "Yatırım maliyeti belirtilmemiştir.",
    "Araştırmanın sınırlılıkları vardır.", "Eldeki kaynaklarda ekonomik sonuç geçmemektedir.", "Çalışmalar az sayıdadır."])
def test_kaynak_ya_da_kanit_yoklugu_makalede_gecmez(cumle):
    """Editör isteği (22 Aralık 2026): "kaynak yok ya da kanıtı yok diye makalede bir şey geçmesin"."""
    assert "yokluğundan" in _sorun(yazi(ek=cumle))
    assert "yokluğundan" in _sorun(yazi(sonuc=yazi()["sonuc"] + " " + cumle))


@pytest.mark.parametrize("cumle", [
    "Tarlaların çoğunda verim kaybı görülmemiştir.", "İki yöntem arasında anlamlı bir fark bulunmamıştır.", "Denemede fark bulunmamıştır.",
    "Çalışma sınırlı sulama koşullarında yürütülmüştür.", "Çalışmada eksik sulama uygulanmıştır.", "Yöntem teknik bilgi gerektirir.",
    "Fiyat belirsizliği üreticiyi zorlamaktadır.", "Yakında su kaynağı bulunması uygulamayı kolaylaştırır.", "Veriler tarla kayıtlarından alınmıştır."])
def test_arastirmanin_olumsuz_sonucu_bilgidir_gecer(cumle):
    assert _sorun(yazi(ek=cumle)) == ""


@pytest.mark.parametrize("cumle, beklenen", [
    ("Gelir yüzde 77 arttı.", "Kaynaklarda geçmeyen sayı: 77"),
    ("Üretimin yüzde 42'si tek ilden geliyor.", "sayının geçtiği cümleye [2] ekle"),
    ("Ürün iyi gelişti!", "Ünlem var"),
    ("Bu yöntem çiftçi için mucize niteliğinde.", "Abartılı ifade"),
    ("The method worked.", "İngilizce sözcük"),
    ("Bu yazıyı yapay zekâ hazırladı.", "yapay zekâ"),
    ("\n- birinci adım", "Madde işareti"),
    ("Türkiye'de verimi artıracaktır.", "kesin hüküm"),
    ("Deneme 水 ile yapıldı.", "Yabancı alfabe"),
    ("Geri kalanın bir kısmı da köklerin yetişemediği derinliğe iner.", "birden çok kez"),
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
    kaynak = [{**KAYNAK[0], "metin": "A deep learning model detected 38 percent more leaf disease."}, KAYNAK[1]]
    assert _sorun(yazi(ek="Yapay zekâ modeli yaprak hastalığını fotoğraftan tanıdı."), kaynak) == ""


def test_yazi_konulari_baglar(monkeypatch):
    iki = [KAYNAK[0], {**KAYNAK[0], "no": 2, "tur": "bağlantılı araştırma", "kaynak": "https://doi.org/10.1/b"}]
    assert "tek araştırmaya dayanıyor" in _sorun(yazi(), iki) and _sorun(yazi(kaynak=(1, 2)), iki) == ""
    assert _sorun(yazi(ilgisiz_kaynak=[2]), iki) == "", "konuyla ilgisi olmayan yayın zorla bağlanmaz"
    monkeypatch.setattr(m, "EN_AZ_YAZI", 1000)
    y = yazi()
    y["bolumler"] = [b for b in y["bolumler"] if b["tur"] not in ("neden", "uygulama")]
    assert _sorun(y) == "Eksik bölüm türü: neden, uygulama"


def _bolum(tur, **degis):
    y = yazi()
    b = next(b for b in y["bolumler"] if b["tur"] == tur)
    b["metin"] = degis.get("metin") or b["metin"].replace(degis["eski"], degis["yeni"])
    return y


def test_turkiye_bolumu_beklenen_sonucla_baslar():
    """Editör isteği (22 Aralık 2026): "uygulansa böyle olur ya da böyle gelişir diye olsun"."""
    ilk = "Aynı düzen Türkiye'de suyu kısıtlı ovalarda uygulanırsa ürün korunurken sulama suyunun azalması beklenir."
    for baslangic in ("Türkiye geniş ovalara sahiptir.", "Uygulama suyu azaltır."):
        assert "ilk cümlesi beklenen sonucu söylemeli" in _sorun(_bolum("turkiye", eski=ilk, yeni=baslangic + " " + ilk))
    for baslangic in ("Yöntem Türkiye'de uygulanırsa sulama suyu azalır.", "Türkiye'de sulu ovalarda benimsenmesi durumunda su kullanımı düşer."):
        assert _sorun(_bolum("turkiye", eski=ilk, yeni=baslangic + " Ürünün korunması beklenir. Kazanç kurak ovada büyür.")) == ""
    gelisme = "İlk yıl fark sayaçta okunur; izleyen yıllarda kuyudaki düşüşün yavaşlaması beklenir. Yöntem yaygınlaştıkça"
    assert "nasıl gelişeceğini de anlat" in _sorun(_bolum("turkiye", eski=gelisme, yeni="Enerji giderinin azalması beklenir. Böylece"))
    duz = "Yöntem ovalarda uygulanır ve suyu korur. Boruyu sulama birliği serer, çiftçi yalnız vanayı açar. Çizelgeyi il müdürlüğü verir. Ziraat odası makineyi getirir, " \
          "komşu üreticiler sırayla kullanır ve hasatta ürün tartılır."
    assert "olasılık kipiyle yaz" in _sorun(_bolum("uygulama", metin=duz))


def test_arastirma_bolumu_atifsiz_olmaz():
    assert "olmayan bölüm: cozum" in _sorun(_bolum("cozum", eski=" [1]", yeni=""))
    assert "Verilmeyen kaynak numarası" in _sorun(_bolum("cozum", eski="[1]", yeni="[9]"))


def test_uzunluk_ve_bicim():
    y = yazi()
    y["bolumler"][1]["metin"] = "Kısa."
    assert "Çok kısa bölüm" in _sorun(y) and "Başlık 20-160" in _sorun(yazi(baslik="Kısa"))
    assert m.coz("bozuk") is None and m.coz(json.dumps({**y, "bolumler": []})) is None and m.coz(json.dumps({**y, "giris": ""})) is None
    assert m.coz(json.dumps({**y, "bolumler": [{"tur": "turkiye"}]})) is None
    y["bolumler"][0]["baslik"] = "Sorun ne, neden oluyor"
    assert "Sorun ne" not in m.govde(m.coz(json.dumps(y))), "bölüm başlığını model değil kod koyar"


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
    rota, denetci = _rota(yazi(ek=COK_UYDURMA), yazi(), yazi()), _denetci(DUZELT, UYGUN)
    c = m.yaz("arastirma", KAYNAK, {"fayda": "su"}, rota, denetci)
    assert c["tur"] == 3 and c["denetim"]["verdict"] == "uygun"
    assert "77" in rota.cagri[1][0]["duzeltmeler"][0] and rota.cagri[1][0]["onceki_yazi"]["bolumler"]
    assert rota.cagri[2][0]["duzeltmeler"] == DUZELT["issues"]
    ilk, sistem = rota.cagri[0]
    assert "kaynak" not in ilk["kaynaklar"][0] and ilk["kaynaklar"][0]["tur"] == "ana deneme" and "hikâye gibi akan" in sistem and "- turkiye: Yöntemin Türkiye'de uygulanması hâlinde çiftçinin tarlasında" in sistem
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
    rota = _rota(yazi(ek=COK_UYDURMA))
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


# --- Onarım: birkaç kusurlu cümle bütün yazıyı düşürmez ------------------------------------------------------------------

@pytest.mark.parametrize("cumle", ["Gelir yüzde 77 arttı.", "Peki bu iş nasıl olur?", "Bu konuda yeterli veri yoktur.", "Yöntem Türkiye'de henüz uygulanmıyor."])
def test_kusurlu_cumle_cikarilir_yazi_bastan_yazilmaz(cumle):
    """22 Aralık 2026: tek cümle yüzünden yazı geri çevriliyor, 15 cevabın 12'si çöpe gidiyordu."""
    rota = _rota(yazi(ek=cumle))
    c = m._yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(rota.cagri) == 1 and c["cikan"] == [cumle]
    kayit = m.sonuc_kaydi(c, KAYNAK)
    assert cumle not in kayit["govde"] and kayit["cikarilan_cumleler"] == [cumle] and "arktan gelir" in kayit["govde"]


def test_onarim_saglam_cumleyi_degistirmez():
    y = m.coz(json.dumps(yazi()))
    assert m.onar(y, "arastirma", KAYNAK) == (y, [])


def test_sayinin_kaynagi_tekse_numarasi_eklenir():
    y = m.coz(json.dumps(yazi(ek="Payı yüzde 42 oldu.")))
    assert "[2]" in m._kaynak_sorunlari(y, KAYNAK, "")[0]
    yeni, cikan = m.onar(y, "arastirma", KAYNAK)
    assert not cikan and "Payı yüzde 42 oldu [2]." in yeni["bolumler"][0]["metin"] and yeni["bolumler"][0]["kaynak"] == [1, 2]
    assert m.suzgec(yeni, "arastirma", KAYNAK) == []


def test_denetcinin_gosterdigi_cumle_cikar_gosteremedigi_yazara_gider():
    hatali = "Fark en çok Nebraska'da açıldı."
    rota = _rota(yazi(ek=hatali))
    c = m._yaz("arastirma", KAYNAK, {}, rota, _denetci({**DUZELT, "sentences": [hatali]}))
    assert len(rota.cagri) == 1 and c["cikan"] == [hatali] and c["denetim"]["verdict"] == "uygun" and c["denetim"]["giderilen"] == DUZELT["issues"]
    rota = _rota(yazi(ek=hatali), yazi())
    m._yaz("arastirma", KAYNAK, {}, rota, _denetci({**DUZELT, "sentences": ["Yazıda olmayan bir cümle burada duruyor."]}, UYGUN))
    assert rota.cagri[1][0]["duzeltmeler"] == DUZELT["issues"]


def test_yazarin_duzeltmedigi_rapor_cumlesi_son_turda_cikar():
    """Editör (23 Aralık 2026): "Bu derleme ... inceleyen araştırmaları, böyle yazıyor"."""
    rota = _rota(yazi(ek="Bu derleme, kısıntılı sulamanın etkilerini inceleyen araştırmaları özetledi. Bu makalede hasat korundu. Bu çalışmada masraf geriledi."))
    c = m._yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(rota.cagri) == m.EN_COK_TUR and len(c["cikan"]) == 3 and not m.RAPOR_DILI.search(m.govde(c["yazi"]).lower())


def test_uslup_kusuru_son_turda_yaziyi_dusurmez():
    kuru = " ".join(f"{x} artmıştır." for x in ("Nem", "Verim", "Gölge", "Hasat", "Kök", "Yaprak", "Gelir", "Ürün", "Tane", "Çiçek", "Sap", "Meyve", "Başak", "Filiz", "Tohum"))
    rota = _rota(yazi(ek=kuru))
    c = m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(rota.cagri) == m.EN_COK_TUR and "yalın dille yaz" in c["uslup"][0]


@pytest.mark.parametrize("ham, duz", [
    ("Film çözüldü [1]. Anahtar kelimeler: biyobozunur malç filmi, depolama, verim\nVerim korundu.", "Film çözüldü [1].\nVerim korundu."),
    ("GİRİŞ\nTarla kurudu.", "Tarla kurudu."), ("1. Materyal ve Yöntem\nİki parsel kuruldu.", "İki parsel kuruldu."),
    ("**Türkiye'de uygulanırsa**\n\nVerim artar.", "Verim artar."), ("Giriş: tarla kurudu. Öneriler: iki köşe ayrılır.", "Tarla kurudu. İki köşe ayrılır."),
    ("Sonuç olarak su azaldı. Çözüm suyu damlatmak oldu.", "Sonuç olarak su azaldı. Çözüm suyu damlatmak oldu."),
    ("Bunun iki nedeni var: su ve ilaç.", "Bunun iki nedeni var: su ve ilaç."), ("Keywords: mulch, yield", "")])
def test_baslik_etiket_ve_anahtar_kelime_yaziya_girmez(ham, duz):
    assert m.basliksiz(ham) == duz and m.basliksiz(duz) == duz


def test_modelin_yazdigi_baslik_okura_gitmez():
    y = yazi()
    y["giris"] = "Giriş\n" + y["giris"]
    y["bolumler"][0]["metin"] += "\nAnahtar kelimeler: malç, su"
    y["bolumler"][-1]["metin"] = "Öneriler\n" + y["bolumler"][-1]["metin"]
    assert m.coz(json.dumps(y)) == m.coz(json.dumps(yazi()))
    assert "Tez kalıbı" in _sorun(yazi(ek="Materyal ve yöntem bölümünde iki parsel anlatıldı."))
    assert m.coz(json.dumps(yazi(giris="Giriş"))) is None


def test_buyuk_yazi_kesilmeden_parca_parca_denetlenir(monkeypatch):
    """İstek dakikalık kotaya sığmayınca yazının kendisi ilk 1.500 karaktere kesiliyor, denetçi okumadığı yazıya karar veriyordu."""
    buyuk = [{**KAYNAK[0], "metin": "Water use fell by 38 percent. " * 120}, KAYNAK[1], {**KAYNAK[0], "no": 3, "metin": "Yield kept. " * 300, "kaynak": "https://doi.org/10.1/c"}]
    y = m.coz(json.dumps(yazi(kaynak=(1, 3))))
    monkeypatch.setattr(m, "DENETIM_BOYU", 7000)
    parcalar = m._denetim_parcalari(y, buyuk)
    assert len(parcalar) > 1
    birlesik = "\n\n".join(p for p, _ in parcalar)
    assert all(b["metin"] in birlesik for b in y["bolumler"]) and y["giris"] in birlesik and y["sonuc"] in birlesik
    denetci = _denetci(*[UYGUN] * (len(parcalar) - 1), DUZELT)
    d = m._denetle(y, buyuk, {}, denetci, "deepseek", None)
    assert d["verdict"] == "düzeltilmeli" and d["issues"] == DUZELT["issues"] and len(denetci.cagri) == len(parcalar)


@pytest.mark.parametrize("cumle", ["Türkiye bu alanda İspanya'nın gerisinde kaldı.", "Verim öteki ülkelere göre düşük kaldı.", "Bu değer dünya ortalamasını aştı."])
def test_ulke_karsilastirmasi_yaziya_girmez(cumle):
    assert "Ülke karşılaştırması" in _sorun(yazi(ek=cumle))
    yeni, cikan = m.onar(m.coz(json.dumps(yazi(ek=cumle))), "arastirma", KAYNAK)
    assert cikan == [cumle] and m.suzgec(yeni, "arastirma", KAYNAK) == []


def test_cikan_cumleye_baglanan_cumle_de_cikar():
    y = {"giris": "Gelir yüzde 40 arttı. Bu, yayımın gücünü gösterir. Toprak suyu tutar.", "bolumler": [], "sonuc": "Bu, bir başlangıçtır."}
    yeni, cikan = m._cikar(y, lambda alan, c: "" if "40" in c else c)
    assert yeni["giris"] == "Toprak suyu tutar." and yeni["sonuc"] == "Bu, bir başlangıçtır." and len(cikan) == 2


# --- Boşluk: onarım yazıda delik bırakırsa yazar tamamlar --------------------------------------------------------------------

YARIM = "Bir de sürü yönetimi vardır."


def _yarim():
    y = yazi()
    y["bolumler"][1]["metin"] += "\n\n" + YARIM
    return y


def test_yarim_kalan_paragraf_yazara_tamamlatilir_ve_yeniden_denetlenir():
    """22 Aralık 2026: denetçi cümleleri çıkarınca geriye tek başına "Üçüncü çözüm sürü yönetimidir." kalıyordu."""
    rota, denetci = _rota(_yarim(), yazi()), _denetci(UYGUN, UYGUN)
    c = m.yaz("arastirma", KAYNAK, {}, rota, denetci)
    assert YARIM in rota.cagri[1][0]["duzeltmeler"][0] and len(denetci.cagri) == 2
    assert YARIM not in m.govde(c["yazi"]) and m.sonuc_kaydi(c, KAYNAK)["tamamlandi"] is True


def test_cumlesi_cikan_yazi_tamamlanir_cikmayan_oldugu_gibi_kalir():
    y = m.coz(json.dumps(yazi()))
    assert m.bosluk(y, ["a"] * m.EN_COK_BOSLUK) == [] and "boşluğu" in m.bosluk(y, ["a"] * (m.EN_COK_BOSLUK + 1))[-1]
    rota = _rota(yazi())
    assert "tamamlandi" not in m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN)) and len(rota.cagri) == 1


@pytest.mark.parametrize("yeni, sonuc", [
    ({}, True), ({"cikan": ["a", "b"]}, False), ({"uslup": ["Üslup: x"]}, False), ({"yazi": _yarim()}, False)])
def test_tamamlanan_yazi_yalniz_gercekten_iyilestiyse_secilir(yeni, sonuc):
    ilk = {"yazi": yazi(), "cikan": ["a", "b"], "uslup": []}
    assert m._daha_dolu({"yazi": yazi(), "cikan": [], "uslup": [], **yeni}, ilk) is sonuc
    assert m._daha_dolu({**ilk, "uslup": ["Üslup: x"]}, {**ilk, "yazi": _yarim()}), "kapanan delik üslup notundan önemlidir"


def test_tek_cumlesi_cikan_yazi_tamamlanir_editore_notsuz_gider():
    """23 Aralık 2026: 65 yazının 36'sı "çıkarılan cümle, geçişleri kontrol edin" notuyla panele gidiyordu."""
    cumle = "Verim öteki ülkelere göre düşük kaldı."
    rota, denetci = _rota(yazi(ek=cumle), yazi()), _denetci(UYGUN, UYGUN)
    c = m.yaz("arastirma", KAYNAK, {}, rota, denetci)
    assert cumle in rota.cagri[1][0]["duzeltmeler"][-1] and len(denetci.cagri) == 2, "tamamlanan yazı yeniden denetlenir"
    kayit = m.sonuc_kaydi(c, KAYNAK)
    assert kayit["tamamlandi"] is True and kayit["cikarilan_cumleler"] == [] and cumle not in m.govde(c["yazi"])
    # Yazar aynı hatayı yineliyorsa ilk hâl durur ve editör notu görmeyi sürdürür; az boşluk için tek tur harcanır.
    rota = _rota(yazi(ek=cumle))
    c = m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(rota.cagri) == 2
    assert m.sonuc_kaydi(c, KAYNAK)["cikarilan_cumleler"] == [cumle] and "tamamlandi" not in c


def test_tamamlama_olmazsa_denetlenmis_yazi_durur_yarim_paragraf_okura_gitmez():
    def kesilen(yuk, system=None, validate=None):
        if "duzeltmeler" in json.loads(yuk):
            raise RuntimeError("sağlayıcı yok")
        return json.dumps(_yarim())
    for rota, denetci in ((kesilen, _denetci(UYGUN)), (_rota(_yarim(), yazi(ek=COK_UYDURMA)), _denetci(UYGUN))):
        c = m.yaz("arastirma", KAYNAK, {}, rota, denetci)
        assert c["denetim"]["verdict"] == "uygun" and YARIM not in m.govde(c["yazi"]) and "77" not in m.govde(c["yazi"]) and "tamamlandi" not in c
    tek = {"tur": "cozum", "metin": YARIM, "kaynak": []}
    assert m._dolu_bolum(tek) == tek, "bölümün tek paragrafı silinmez"


# --- Üslup: kısaltma, aynı düşüncenin yinelenmesi, büyük harfli yayın adı (editör, 22 Aralık 2026) -------------------------------

def test_kisaltma_yaziya_girmez():
    """Editör (23 Aralık 2026): "WP, RB" gibi kısaltmalar yazıda çıkıyordu; Türkçe adı verilmiş olsa da geçmez."""
    assert "WP, RB" in _sorun(yazi(ek="Mısırda WP arttı, RB suyu tuttu."))
    assert _sorun(yazi(ek="ABD'de ve TÜİK kayıtlarında da geçer.")) == "" and m.kisaltmalar("Havadaki CO2 arttı.") == []
    acik = yazi(ek="Kısıntılı sulama (DI) ve yükseltilmiş sırt (RB) suyu korudu (WP, RB). Avrupa Birliği (AB) destek verdi.")
    metin = m.govde(m.yaz("arastirma", KAYNAK, {}, _rota(acik), _denetci(UYGUN))["yazi"])
    assert "Kısıntılı sulama ve yükseltilmiş sırt suyu korudu. Avrupa Birliği (AB) destek verdi." in metin
    rota = _rota(yazi(ek="Mısırda WP arttı."), yazi())
    assert m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))["tur"] == 2 and "WP" in rota.cagri[1][0]["duzeltmeler"][0]
    kalan = m.yaz("arastirma", KAYNAK, {}, _rota(yazi(ek="Mısırda WP arttı.")), _denetci(UYGUN))
    assert kalan["cikan"] == ["Mısırda WP arttı."], "yazar düzeltmezse son turda cümle çıkar"


@pytest.mark.parametrize("ad, beklenen", [
    ("LAW RELATING TO CONTRACT FARMING: RIGHTS AND PROTECTION OF THE FARMER", "Law Relating to Contract Farming: Rights and Protection of the Farmer"),
    ("FARMERS’ PERCEPTION IN TURKEY: THE CASE OF MERSIN", "Farmers’ Perception in Turkey: The Case of Mersin"),
    ("ISPARTA İLİNDE ELMA ÜRETİMİ VE SORUNLARI", "Isparta İlinde Elma Üretimi ve Sorunları"),
    ("Performance evaluation of NSPRI parabolic solar dryer", "Performance evaluation of NSPRI parabolic solar dryer"), ("PLOS ONE", "PLOS ONE")])
def test_buyuk_harfli_yayin_adi_olagan_yazilir(ad, beklenen):
    assert m.baslik_bicimi(ad) == beklenen
    assert m.kunye({"baslik": ad, "yil": 2020, "kaynak": "https://doi.org/10.1/A"}) == beklenen + ", 2020. https://doi.org/10.1/A"


def test_ayni_dusunceyi_yineleyen_cumleyi_denetci_gosterir_kod_cikarir():
    """Sözcük benzerliği sağlam cümleyi de yakalıyordu (mısır ve buğday rakamları); tekrarı anlamdan okuyan denetçi bulur."""
    assert "only repeats" in m.DENETIM and "tek cümlede birleştir" in m.sistem("arastirma")
    tekrar = "Boruyla sulanan tarla aynı ürünü daha az suyla verdi."
    c = m.yaz("arastirma", KAYNAK, {}, _rota(yazi(ek=tekrar)), _denetci({"verdict": "düzeltilmeli", "issues": ["Aynı düşünce yinelenmiş"], "sentences": [tekrar]}))
    assert c["cikan"] == [tekrar] and c["denetim"]["verdict"] == "uygun"


# --- Yinelenen cümleyi kod çıkarır (23 Aralık 2026: en sık ret nedeni; her biri yazara yeniden yazdırılıyordu) ---------------------
AYNI = ("Borulu parsellerde su tüketimi azaldı, hasat miktarı ise yerinde kaldı.", "Borulu parsellerde tüketim azaldı, hasat ise o yıl yerinde kaldı.")


def _bolume(tur, ek):
    y = yazi()
    next(b for b in y["bolumler"] if b["tur"] == tur)["metin"] += " " + ek
    return y


def test_yinelenen_cumle_yazara_donmeden_cikar():
    y = _bolume("uygulama", f"{AYNI[0]} {AYNI[1]} {AYNI[0]}")  # üç cümle: onarım sınırının (2) üstünde
    assert "Aynı bilgi birden çok kez" in _sorun(y)
    rota = _rota(y)
    c = m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(rota.cagri) == 1 and c["tur"] == 1 and len(c["yinelenen"]) == 3 and c["cikan"] == []
    assert m.govde(c["yazi"]) == m.govde(m.coz(json.dumps(yazi()))), "yazının geri kalanı aynen durur"
    assert len(m.sonuc_kaydi(c, KAYNAK)["yinelenen_cumleler"]) == 3


def test_yeni_sayi_tasiyan_cumle_yineleme_diye_silinmez():
    ilk = "Damla sulanan pamuk tarlasında verim dekara 500 kilograma, su ise 400 milimetreye geldi."
    y = m.coz(json.dumps(_bolume("uygulama", f"{ilk} {ilk.replace('500', '620')}")))
    assert m.tekrarlar(m.govde(y)) and m.tekrarsiz(y) == (y, [])


def test_turkiye_bolumunun_ilk_cumlesi_durur_yineleyen_cikar():
    y = m.coz(json.dumps(yazi()))
    ilk = m.sentences(next(b["metin"] for b in y["bolumler"] if b["tur"] == "turkiye"))[0]
    y["giris"] += " " + ilk
    yeni, cikan = m.tekrarsiz(y)
    assert cikan == [ilk] and ilk not in yeni["giris"] and ilk in m.govde(yeni)


def test_cikarma_baska_cumleyi_dusurecekse_ya_da_bolumu_bosaltacaksa_yaziya_dokunulmaz():
    bagli = m.coz(json.dumps(_bolume("uygulama", f"{AYNI[0]} Bu sayede köy ikinci ürünü konuşmaya başladı.")))
    assert m.tekrarsiz(bagli) == (bagli, [])
    bos = m.coz(json.dumps(yazi(sonuc=AYNI[0])))
    assert m.tekrarsiz(bos) == (bos, [])


def test_saglam_yazida_hicbir_sey_silinmez():
    for y in (ORNEK["yazi"], yazi(), yazi("kesif")):
        y = m.coz(json.dumps(y))
        assert m.tekrarsiz(y) == (y, [])


def test_yazar_yonergesi_rapor_dilini_ornekle_yasaklar():
    """Süzgeç rapor dilini geri çevirir; yazar yönergesi kalıbı ve doğru karşılığını baştan verir. Denetim kuralı değişmez."""
    y = m.sistem("arastirma")
    assert "RAPOR DİLİ YASAĞI" in y and "bu derleme" in y and "meta-analiz" in y and "this study" in y
    assert "Borulu parsellerde su yüzde 38 azaldı" in y and "Bu çalışmada damla sulama incelenmiş" in y
    assert m.RAPOR_DILI.search("bu çalışmada damla sulama incelendi") and "Rapor dili" in _sorun(yazi(ek="Bu çalışmada su azaldı."))
    assert m.yazar_kaynaklari(KAYNAK)[0]["tur"] == "ana deneme" and "kaynak" not in m.yazar_kaynaklari(KAYNAK)[0]
    assert KAYNAK[0]["tur"] == "ana araştırma"


@pytest.mark.parametrize("plan", list(m.PLANLAR))
def test_yonerge_uretimin_nerede_artip_nerede_azalacagini_ister(plan):
    """Editör (23 Aralık 2026): Türkiye'den yayın olmasa da nasıl uygulanacağı, faydası, üretimin nerede artıp nerede azalacağı ve sulamanın etkisi yazılır."""
    y = m.sistem(plan)
    assert "hangi koşulda artacağı ve nerede etkisiz kalacağı ya da azalacağı" in m.PLANLAR[plan]["turkiye"]
    assert "sulu tarımda ve kuru tarımda" in y and "azalma uydurma" in y and "serada, ahırda ve kümeste kuru tarım" in y and "deneme olmaması bu bölümü kısaltmaz" in y
    assert "sulama düzeninde" in arastirma_havuzu.URET and "azalma uydurma" in arastirma_havuzu.URET
