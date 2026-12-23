"""Editörün 44 yazılık incelemesinde (23 Aralık 2026) gösterdiği kusurlar kod denetimine takılır; onayladığı anlatım takılmaz."""
from __future__ import annotations

import json

import pytest

from app import makale as m
from app import yazi_kurallari as k
from tests.ornek_yazi import UYGUN, yazi

KAYNAK = [{"no": 1, "tur": "ana araştırma", "baslik": "Drip irrigation in cotton", "yil": 2026, "metin": "Water use fell by 38 percent.", "kaynak": "https://doi.org/10.1/a"}]


def _sorun(y, son=False):
    return " | ".join(m.suzgec(m.coz(json.dumps(y)), "arastirma", KAYNAK))


def _ekli(tur, cumle, **degis):
    y = yazi(**degis)
    b = next(b for b in y["bolumler"] if b["tur"] == tur)
    b["metin"] += " " + cumle
    return y


def _kopuk(*paragraflar, giris="Tarla kurudu."):
    return k.kopukluk({"giris": giris, "bolumler": [{"tur": "neden", "metin": "\n\n".join(paragraflar)}], "sonuc": "Su yeter."})


@pytest.mark.parametrize("paragraf, beklenen", [
    ("Zincirin ilk halkası sudur. İkinci halka yem fiyatıdır; çiftçi yemi dışarıdan alır. Dördüncü halkada besleme yönetimi gelir ve kayıp büyür.", "üçüncü halka yazıda yok"),
    ("Dördüncü çözüm destek sulamadır. Son olarak çeşit ıslahı uzun vadede verimi korur.", "açıklaması olmayan madde: Dördüncü çözüm"),
    ("Seraya tuzak asıldı. Üçüncü çözüm, biyolojik mücadele ajanlarının birlikte salımıdır.", "açıklaması olmayan madde: Üçüncü çözüm"),
    ("Ardından veteriner hekimle birlikte aşılama programını planlayabilir.", "öncülü olmayan başlangıç: Ardından"),
    ("Sonuçlar, tohum ilaçlamasının ilk günlerde koruduğunu gösterdi.", "öncülü olmayan başlangıç: Sonuçlar"),
    ("Depo soğuktu. Projede hasat süresi ve kayıp oranı ölçülmelidir.", "anlatılmamış projeye bağlanan"),
])
def test_silinen_cumlenin_izi_bulunur(paragraf, beklenen):
    assert beklenen in " | ".join(_kopuk(paragraf))


def test_oncul_isteyen_giris_kopuktur_paragraf_gecisi_degildir():
    assert _kopuk("Su azaldı.", giris="Oysa doğru koşullarda bu filmler verimi artırır.")
    assert _kopuk("Oysa eskiler aynı toprağı daha az suyla işlerdi.") == []


def test_saglam_anlati_kopuk_sayilmaz():
    assert k.kopukluk(m.coz(json.dumps(yazi()))) == []
    assert _kopuk("Zincirin ilk halkası sudur. Kuyu derine indi. İkinci halka pazardır. Çiftçi ürününü hasatta satar. Üçüncü halka depodur; ürün bekleyemez.",
                  "Örnek bir proje kurulabilir. Projede iki parsel karşılaştırılır.") == []


def test_silme_akisi_koparacaksa_yazar_duzeltir_son_turda_silinir():
    """42 yazıda cümle silinmiş, "üçüncü halka" kaybolmuştu: silme akışı koparıyorsa yazar yeniden yazar."""
    y = yazi()
    y["bolumler"][0]["metin"] += " İkinci halka pompadır, geceleri de çalışır. Üçüncü halka borçtur ve yüzde 77 büyüdü. Dördüncü halka göçtür, tarla boş kalır."
    saglam = yazi()
    istekler = []

    def rota(istem, system="", validate=None):
        istekler.append(json.loads(istem))
        return json.dumps(y if len(istekler) == 1 else saglam)
    s = m.yaz("arastirma", KAYNAK, {}, rota, denetci=lambda *a, **b: json.dumps(UYGUN))
    assert len(istekler) == 2 and "Kaynaklarda geçmeyen sayı: 77" in " ".join(istekler[1]["duzeltmeler"]) and s["cikan"] == []


def test_yani_ile_baglanan_cumle_onculuyle_birlikte_cikar():
    y = m.coz(json.dumps(_ekli("cozum", "Sulama yüzde 77 kısıldı. Yani suyu ayarlamak kaybı sınırlıyor.")))
    _, cikan = m.onar(y, "arastirma", KAYNAK)
    assert cikan == ["Sulama yüzde 77 kısıldı.", "Yani suyu ayarlamak kaybı sınırlıyor."]


@pytest.mark.parametrize("bolum, cumle, beklenen", [
    ("neden", "Uygulayıcılar: çiftçi, kooperatif.", "Rapor kalıbı"),
    ("uygulama", "Ölçülecek göstergeler: su tüketimi ve verim.", "Rapor kalıbı"),
    ("neden", "Bu yazıda sulamanın etkisi ele alınıyor.", "Rapor kalıbı"),
    ("cozum", "Boğalar 60 kalemde beslendi.", "Çeviri hatası"),
    ("cozum", "Kırılma ve pembe olgunluk aşamasındaki domatesler dayandı.", "Çeviri hatası"),
    ("cozum", "Rapeseed expeller yeme katıldı.", "Çeviri hatası"),
    ("cozum", "Suyun ETc düzeyi düştü.", "Kısaltma var"),
    ("cozum", "Tuzaklara (Z)-3-HP konuldu.", "Kısaltma var"),
    ("cozum", "Kamera T. evanescens arısını da gördü.", k.KISA_TUR),
    ("uygulama", "Yeme 0,2 mg/kg krom propiyonat katılabilir.", "dozu verilmiş"),
    ("uygulama", "Ruhsatlı odun sirkesi günde 40 mililitre verilebilir.", "dozu verilmiş"),
    ("turkiye", "Ege'de kahve posası yeme katılabilir.", "tarımı yapılmayan bitki"),
    ("uygulama", "Tohum imidacloprid ile kaplanabilir.", k.UYARI),
    ("uygulama", "Badem kabuğu sodyum hidroksit ile yumuşatılabilir.", k.UYARI),
    ("uygulama", "Posa üre ile işlenerek yeme katılabilir.", k.UYARI),
])
def test_editorun_gosterdigi_kusur_yazara_doner(bolum, cumle, beklenen):
    assert beklenen in _sorun(_ekli(bolum, cumle))


@pytest.mark.parametrize("bolum, cumle", [
    ("uygulama", "Tohum, yalnız ruhsatlı bir imidacloprid ürünüyle ve etiketine göre kaplanabilir."),
    ("cozum", "Brezilya'da kahve posası yeme katıldı."),
    ("neden", "Bu yazı kurak geçiren çiftçi borçlandı."),
    ("cozum", "Tuta absoluta güvesine karşı salınan T. absoluta avcısı iş gördü."),
    ("uygulama", "Örnek bir proje iki komşu parselde kurulabilir."),
])
def test_dogru_anlatim_takilmaz(bolum, cumle):
    assert _sorun(_ekli(bolum, cumle)) == ""


def test_basliktaki_oran_yazida_gecmeli():
    assert k.BASLIK_IDDIASI in _sorun(yazi(baslik="Suyun yarısı kaybolurken tarlayı ayakta tutmak"))
    y = _ekli("neden", "Suyun yarısı köke varmadan kaybolur.", baslik="Suyun yarısı kaybolurken tarlayı ayakta tutmak")
    assert _sorun(y) == ""


def test_uyarisiz_madde_son_turda_editore_not_olur_doz_cikar():
    """Yazar üç turda düzeltmezse: doz cümlesi çıkar, eksik uyarı yazıyı düşürmez ama panelde editöre söylenir."""
    y = _ekli("uygulama", "Tohum imidacloprid ile kaplanabilir. Yeme 0,2 mg/kg krom propiyonat katılabilir.")
    kaynak = [{**KAYNAK[0], "metin": "Water use fell by 38 percent. 0.2 mg/kg"}]
    s = m.yaz("arastirma", kaynak, {}, lambda *a, **b: json.dumps(y), denetci=lambda *a, **b: json.dumps(UYGUN))
    assert s["tur"] == m.EN_COK_TUR and s["cikan"] == ["Yeme 0,2 mg/kg krom propiyonat katılabilir."] and s["uslup"][0].startswith(k.UYARI)
    kayit = m.sonuc_kaydi(s, kaynak)
    assert "0,2 mg" not in kayit["govde"] and kayit["editor_notlari"] == ["Türkiye'deki ruhsat ve güvenlik durumuna bakın: imidacloprid"]


def test_ceviri_sozlugu_ve_yuzde_yazimi():
    assert k.cevir("Çekirdek pamuk verimi 0,1% arttı, lysin eklendi, Supermarket tolerans edilebilir buldu.") == \
        "kütlü pamuk verimi %0,1 arttı, lizin eklendi, süpermarket kabul edilebilir buldu."


@pytest.mark.parametrize("ham, duz", [
    ("Mısırda Kısıntılı Sulama: Suyu Azaltırken Verimi Korumak İçin Yöntem", "Mısırda kısıntılı sulama: Suyu azaltırken verimi korumak için yöntem"),
    ("Biberde Antraknoza Karşı Trichoderma ile Adana'da Koruma", "Biberde antraknoza karşı Trichoderma ile Adana'da koruma"),
    ("Kaolin kaplama Ege bağlarında güneş yanığını azaltıyor", "Kaolin kaplama Ege bağlarında güneş yanığını azaltıyor")])
def test_baslik_cumle_duzeninde_yazilir(ham, duz):
    assert k.baslik_duzeni(ham, "Bitkiyi koruyan Trichoderma mantarı toprağa verildi.") == duz


def test_kaynakcada_etiket_ve_kayit_kodu_yok_on_baski_yazili():
    satir = lambda ad, adres="https://doi.org/10.1/a": m.kunye({"baslik": ad, "yil": 2020, "kaynak": adres})
    assert satir("&lt;i&gt;Short communication&lt;/i&gt;: Beef feed") == "Short communication: Beef feed, 2020. https://doi.org/10.1/a"
    assert satir("Saha denemesi DEN-006: soya, damla / karık").startswith("Saha denemesi: soya, damla / karık")
    assert k.ON_BASKI_NOTU in satir("Deficit irrigation", "https://doi.org/10.21203/rs.3.rs-1/v1") and k.ON_BASKI_NOTU not in satir("Deficit irrigation")


def test_yonerge_yazara_ve_denetciye_gider():
    for plan in m.PLANLAR:
        assert k.YONERGE in m.sistem(plan)
    assert k.DENETIM_EKI in m.DENETIM
