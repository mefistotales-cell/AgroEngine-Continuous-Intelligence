"""Uygulanabilirlik dosyası: benzer denemeler, hazinedeki bilgi, Türkiye üretimi ve iklimi (ağ yok, gerçek TÜİK verisi)."""
from __future__ import annotations

import re

import pytest

from app import knowledge, multilingual_pilot as mp, uygulanabilirlik as u
from app.engine_registry import LAYERS
from app.hafiza import Hafiza

SONUC = "Drip irrigation of cotton was tested in field plots over two seasons in a dry region with sandy soil and saline water. " * 2 + \
        "Drip irrigation increased cotton yield by 12% compared with furrow irrigation."


def _yayin(doi, baslik, ozet=SONUC, **ek):
    return {"baslik": baslik, "ozet": ozet, "doi": doi, "kimlik": doi, "ulkeler": ["ES"], "acik_kopyalar": [], "acik_erisim": True,
            "dil": "en", "yil": 2022, "dergi": "Irrigation Science", "lisans": None, "url": None, **ek}


def _saglayici(monkeypatch, *yayinlar):
    monkeypatch.setattr(mp, "SAGLAYICILAR", {"openalex": lambda ist, q, n, dil=None: list(yayinlar), "europepmc": lambda ist, q, n, dil=None: []})


def test_arama_metni_genel_sozcukleri_atar():
    assert u.V2_KATMAN in LAYERS
    assert u.arama_metni("Effects of Subsurface Drip Irrigation on Cotton Yield: A Field Study") == "subsurface drip irrigation cotton yield"


@pytest.mark.parametrize("metin, beklenen", [
    ("applied 35 kg N ha-1", "hektara 35 kg = dekara 3,5 kg"),
    ("from 240 to 340 kg ha⁻¹", "hektara 240 kg = dekara 24 kg; hektara 340 kg = dekara 34 kg"),
    ("38.7 ± 20.8 kg N ha-1", "hektara 38,7 kg = dekara 3,87 kg"),
    ("yield rose by 4.6 Mg ha−1", "hektara 4,6 ton = dekara 460 kg"),
    ("1,250 kg/ha of grain", "hektara 1250 kg = dekara 125 kg"),
    ("12 kg per plant", ""),
])
def test_hektar_dekara_cevrilir(metin, beklenen):
    assert u.dekar_karsiligi(metin) == beklenen


def test_urunler_turkce_ve_ingilizce_adla_bulunur():
    assert u.urunler("maize and cotton") == ["mısır", "pamuk"] and u.urunler("Silajlık mısır tarlası") == ["silajlık mısır"]
    assert u.urunler("Citrus orchards") == ["narenciye"] and u.urunler("süt sığırı") == []


def test_turkiye_haritasi_resmi_veriden():
    uretim, yagis = u.turkiye_haritasi("cotton fields")
    assert uretim["kaynak"] == u.TUIK and "Şanlıurfa yüzde" in uretim["metin"] and "ortalama verim dekara" in uretim["metin"]
    assert "Çukurova illerinin" in uretim["metin"] and re.search(r"\d,\d milyon ton pamuk", uretim["metin"])
    assert yagis["kaynak"] == u.CHIRPS and re.search(r"Şanlıurfa \d{3} mm", yagis["metin"])
    assert "Çukurova" not in u.turkiye_haritasi("tea leaves")[0]["metin"], "üretilmeyen bölge yazılmaz"
    assert u.turkiye_haritasi("salmon farming") == []
    assert [u.buyukluk(v) for v in (8_500_000, 2_000_000, 84_300, 950)] == ["8,5 milyon ton", "2 milyon ton", "84 bin ton", "950 ton"]


def test_benzer_deneme_konuya_yakin_ve_sonuc_bildiren_yayindir(monkeypatch):
    _saglayici(monkeypatch, _yayin("10.1/a", "Drip irrigation for cotton in Spain"), _yayin("10.1/ana", "Drip irrigation in cotton"),
               _yayin("10.1/b", "Hyperspectral imaging of wheat"), _yayin("10.1/c", "Drip irrigation of cotton: a protocol", ozet="Too short."),
               _yayin("10.1/d", "Drip irrigation of cotton: a survey", ozet="This paper describes the drip irrigation of cotton in general terms. " * 6))
    b = u.benzer_denemeler("drip irrigation cotton", object(), {"https://doi.org/10.1/ana"})
    assert [x["kaynak"] for x in b] == ["https://doi.org/10.1/a"] and b[0]["ulkeler"] == "ES" and b[0]["tur"] == "bağlantılı araştırma"
    assert u.benzer_denemeler("cotton", object()) == []


def test_uzun_aramada_uc_ortak_sozcuk_aranir(monkeypatch):
    _saglayici(monkeypatch, _yayin("10.1/a", "Drip irrigation of cotton with saline water"), _yayin("10.1/b", "Cotton response to drip lines"))
    b = u.benzer_denemeler("subsurface drip irrigation cotton saline water yield", object())
    assert [x["kaynak"] for x in b] == ["https://doi.org/10.1/a"]


def test_uzun_metnin_basi_ve_sonu_kalir():
    m = u._metin("Konu pamuk sulamasıdır. " + "Ara bilgi verildi. " * 200 + "Verim arttı.", 600)
    assert m.startswith("Konu pamuk") and m.endswith("Verim arttı.") and "[…]" in m and len(m) < 700


def test_dosya_numarali_ve_ag_hatasina_dayanikli(monkeypatch, tmp_path):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [knowledge.entry("research", f"doi:{i}", {"title": f"Cotton drip irrigation {i}", "subjects": ["cotton"], "year": 2020, "finding": f, "location": "-",
                                                                  "design": "d"}, [f"https://doi.org/10.5/{i}"], "science")
                         for i, f in enumerate(("Drip irrigation increased cotton yield by 9%.", "künye: bulgu metni okunmadı"))], "2026-12-22")
    ana = [u.ana_arastirma({"baslik": "Drip irrigation in cotton", "yil": 2026, "ozet": "We applied 120 kg N ha-1.", "ulkeler": "TR"}, "https://doi.org/10.1/ana")]
    assert "dekara 12 kg" in ana[0]["metin"] and ana[0]["ulkeler"] == "TR" and "dergi" not in ana[0]

    def kopuk(*a, **k):
        raise OSError("ağ yok")
    monkeypatch.setattr(u.cozum_kesfi, "kesfet", kopuk)
    d = u.dosya(ana, "pamuk", "drip irrigation cotton", Hafiza.ac(db))
    assert [k["no"] for k in d] == [1, 2, 3, 4]
    assert [k["tur"] for k in d] == ["ana araştırma", "bağlantılı araştırma", "Türkiye üretimi", "Türkiye iklimi"]
    assert d[1]["kaynak"] == "https://doi.org/10.5/0", "bulgusu okunmamış künye yazıya girmez"
