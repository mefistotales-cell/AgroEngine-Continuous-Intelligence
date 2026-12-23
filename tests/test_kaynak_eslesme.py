"""Sayı doğru, sahibi yanlış: 23 Aralık 2026'da siteye giden taslaklarda elle bulunan gerçek hatalar (yayın özetlerindeki cümlelerle)."""
import json
from pathlib import Path

import pytest

from app import arastirma_havuzu, kaynak_eslesme as e, makale as m, uygulanabilirlik as u, yazi_kurallari

DELTA = {"no": 1, "tur": "ana araştırma", "baslik": "Yield and water productivity of maize and wheat under deficit and raised bed irrigation practices in Egypt", "yil": 2012,
         "kaynak": "https://doi.org/10.1/a", "metin":
         "This work aims at evaluating the performance of deficit irrigation (DI) and raised bed techniques (RB) of maize and wheat as compared to farmers' practice (FT) and full irrigation "
         "(FWR) in the Nile Delta of Egypt. In maize, results showed that the application of FWR as compared to the FT reduced water application by 640 and 460 m 3 /ha with yields decreases of "
         "7 and 8% in the first and second seasons, respectively. Water saving due to DI was accompanied by a yield reduction of 8.8% in maize, but with no effect on wheat."}
KISLIK = {"no": 2, "tur": "bağlantılı araştırma", "baslik": "Water-Saving Potential of Subsurface Drip Irrigation For Winter Wheat", "yil": 2019, "kaynak": "https://doi.org/10.1/b", "metin":
          "Wheat follows maize in the North China Plain. Subsurface drip irrigation reduced ET by 26% compared to flood irrigation, and 15% compared to surface drip irrigation."}
KONU = "Mısırda suyu kök bölgesine vermek: nem sensörü ve damla sulama ile tasarruf"


@pytest.mark.parametrize("cumle, kaynak, beklenen", [
    ("Mısırda kısıntılı sulama, tam sulamaya göre hektarda 640 ve 460 metreküp daha az su kullanırken verimde yüzde 7 ve 8 düşüşe yol açtı.", DELTA, "tam sulama için verilmiş"),
    ("Yüzey altı damla sulama buharlaşmayı salma sulamaya göre yüzde 26, yüzey damla sulamaya göre yüzde 15 azaltıyor.", KISLIK, "buğday için ölçülmüş, cümle bunu söylemiyor"),
    ("Mısırda yüzey altı damla sulama buharlaşmayı yüzde 26 azaltıyor.", KISLIK, "buğday için ölçülmüş, cümle mısır diyor"),
    # Doğru yazılmış hâlleri geçer.
    ("Kışlık buğdayda yüzey altı damla sulama su kaybını yüzde 26 azalttı.", KISLIK, ""),
    ("Mısırda kısıntılı sulama verimi yüzde 8,8 düşürdü.", DELTA, ""),
    ("Tam sulama, çiftçinin alıştığı sulamaya göre hektarda 640 ve 460 metreküp su kazandırdı.", DELTA, ""),
    # Emin olunmayan yerde susar: sayı yok, sayı bu kaynakta yok, sayılar iki kaynaktan derlenmiş.
    ("Mısırda yüzey altı damla sulama buharlaşmayı azaltıyor.", KISLIK, ""), ("Mısırda su yüzde 41 azaldı.", KISLIK, ""), ("Mısırda su yüzde 26 ve yüzde 640 azaldı.", KISLIK, "")])
def test_sayinin_urunu_ve_uygulamasi(cumle, kaynak, beklenen):
    h = e.kusur(cumle, [kaynak], KONU)
    assert beklenen in h if beklenen else h == ""


def test_kiyasin_tabani_sonucun_sahibi_degildir():
    """Sonucu ters yönden anlatmak hata değildir: kaynak iki uygulamayı da anıyorsa hüküm verilmez."""
    k = {"baslik": "Maize irrigation", "metin": "Grain yield of maize was 7% higher under full irrigation than under deficit irrigation. Compared with full irrigation, water use fell by 31%."}
    assert e.kusur("Mısırda kısıntılı sulamada verim tam sulamaya göre yüzde 7 düştü.", [k]) == ""
    assert e.kusur("Mısırda kısıntılı sulama suyu yüzde 31 azalttı.", [k]) == ""


def test_turkce_ek_alan_urun_adi_ve_misir_ulkesi():
    assert set(e.cumledeki_urunler("Mısırda ve kabağın yanında, buğdayın ardından yer fıstığı ekildi.")) == {"yer fıstığı", "buğday", "kabak", "mısır"}
    assert e.cumledeki_urunler("Mısır'ın Nil Deltası'nda ölçüldü; elmas ve çayır ürün değildir, mantar burada hastalıktır.") == []


def test_onceki_cumlede_soylenen_urun_yeter():
    cumle = "Bu yöntem buharlaşmayı yüzde 26 azalttı."
    assert e.kusur(cumle, [KISLIK], KONU) and e.kusur(cumle, [KISLIK], KONU, "Deneme kışlık buğdayda yapıldı.") == ""


def _yazi(cumle):
    d = json.loads((Path(__file__).parent / "fixtures" / "makale_ornek.json").read_text(encoding="utf-8"))
    kaynaklar = [*d["kaynaklar"], {**KISLIK, "no": 7}]
    y = d["yazi"]
    y["bolumler"][1]["metin"] += f" {cumle}"
    return m.coz(json.dumps(y)), kaynaklar


def test_suzgec_yazara_soyler_son_turda_cumle_cikar():
    y, kaynaklar = _yazi("Yüzey altı damla sulama topraktan uçan suyu yüzde 26 azalttı [7].")
    assert any("uyuşmuyor" in s and "buğday" in s for s in m.suzgec(y, "arastirma", kaynaklar))
    assert m.onar(y, "arastirma", kaynaklar)[1] == [], "önce yazar düzeltir"
    yeni, cikan = m.onar(y, "arastirma", kaynaklar, son=True)
    assert len(cikan) == 1 and "yüzde 26" in cikan[0] and m.suzgec(yeni, "arastirma", kaynaklar) == []
    y, kaynaklar = _yazi("Kışlık buğdayda yüzey altı damla sulama su kaybını yüzde 26 azalttı [7].")
    assert m.suzgec(y, "arastirma", kaynaklar) == []


def test_turkiye_verisindeki_sayi_arastirma_sonucu_sayilmaz():
    y, kaynaklar = _yazi("")
    kaynaklar = [*kaynaklar, {"no": 8, "tur": "Türkiye üretimi", "baslik": "TÜİK", "yil": 2025, "metin": "Önde gelen iller: Konya yüzde 26.", "kaynak": "https://data.tuik.gov.tr"}]
    assert m._eslesmeyen("Mısır üretiminin yüzde 26 kadarı Konya'dan gelir.", "", y["baslik"], [], kaynaklar) == ""


def test_denetciler_eslesmeyi_alti_noktada_arar():
    for yonerge in (m.DENETIM, arastirma_havuzu.DENETIM):
        assert yazi_kurallari.ESLESME_DENETIMI in yonerge
    for soz in ("disease", "arm of the trial", "direction", "no significant difference", "most effective"):
        assert soz in yazi_kurallari.ESLESME_DENETIMI


def test_turkiye_bugday_uretimi_makarnalik_bugdayi_da_sayar():
    """#204'te yalnız "Durum Buğdayı Hariç" satırı (14,2 milyon ton) Türkiye'nin buğday üretimi diye yazılmıştı; toplam yaklaşık 18 milyon tondur."""
    h = u._harita(str(u.MEDAS))
    durum = h["makarnalık buğday"]["toplam"]
    assert h["buğday"]["yil"] == h["makarnalık buğday"]["yil"] and durum > 3_000_000 and h["buğday"]["toplam"] - durum > 10_000_000


def test_ozette_gecmeyen_deneme_yeri_yakalanir():
    """#208: Çanakkale yazarın üniversitesiydi, deneme yeri diye yazılmıştı."""
    k = [{"baslik": "Strip Tillage in Mediterranean Cotton", "metin": "Soil moisture loss in cotton was lower under strip tillage (43% in 2024 and 52% in 2025)."}]
    cumle = "{}pamukta şeritsel işlemede nem kaybı 2024'te %43, 2025'te %52 daha az ölçüldü."
    assert "Çanakkale" in e.kusur(cumle.format("Çanakkale'de "), k, "Pamukta şeritsel toprak işleme")
    assert e.kusur(cumle.format(""), k, "Pamukta şeritsel toprak işleme") == ""
    k[0]["metin"] += " The trial was run in Canakkale."
    assert e.kusur(cumle.format("Çanakkale'de "), k, "Pamukta şeritsel toprak işleme") == ""


def test_uygulama_onerisindeki_il_deneme_yeri_sayilmaz():
    k = [{"baslik": "Strip tillage in cotton", "metin": "Strip tillage in cotton reduced fuel use by 66%."}]
    assert e.kusur("Pamukta şeritsel işleme Şanlıurfa'da uygulanırsa yakıt %66 azalabilir.", k, "Pamuk") == ""


def test_ornek_proje_kalibi_yaziya_girmez():
    for c in ("Örnek proje kapsamında deneme alanları kurulabilir.", "Örnek bir proje kapsamında ırklar belirlenir.", "Örnek proje, Konya'da seçilecek tarlalarda başlar."):
        assert yazi_kurallari.cumle_kusurlu(c), c
    assert not yazi_kurallari.cumle_kusurlu("Kooperatif sulama projesine başvurabilir.")
