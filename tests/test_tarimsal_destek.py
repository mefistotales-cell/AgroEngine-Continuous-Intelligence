"""Destek tutarları Resmî Gazete katsayılarından hesaplanır; TEPGE aktarımları buna karşı denetlenir."""
import json

from app import tarimsal_destek as td


def test_katsayi_degeri_yerine_gecen_kullanilmaz():
    assert float(td.katsayi_degeri(2026)[0]) == 367
    assert td.katsayi_degeri(2026)[1] == "rg-11781"
    assert float(td.katsayi_degeri(2025)[0]) == 244
    assert td.katsayi_degeri(2030) is None


def test_tutar_birincil_kaynaktan():
    assert td.tutar("Soya", 2026)["tl_da"] == 550.5
    assert td.tutar("Patates", 2026, "sertifikali_tohum")["tl_da"] == 807.4
    assert td.tutar("Mısır (dane)", 2025)["katsayi"] == 1.0
    assert td.tutar("Mısır (dane)", 2026)["katsayi"] == 1.3


def test_diger_urunler_yalniz_temel_destekte():
    assert td.tutar("Domates", 2026)["kategori"].endswith("(diğer ürünler)")
    assert td.tutar("Domates", 2026, "sertifikali_tohum")["tl_da"] is None


def test_tepge_eski_deger_isaretlenir():
    rows = {(r["urun"], r["destek"], r["yil"]): r for r in td.capraz_kontrol()}
    assert rows[("Fasulye (kuru)", "temel", 2026)]["durum"] == "uyumlu"
    assert rows[("Soya", "temel", 2026)]["durum"].startswith("eski değer")
    assert rows[("Patates", "sertifikali_tohum", 2026)]["durum"].startswith("eski değer")
    assert not [r for r in rows.values() if r["durum"] == "farklı"]


def test_farkli_aktarim_yakalanir(tmp_path):
    veri = json.loads(td.TEPGE.read_text(encoding="utf-8"))
    veri["destek_aktarimlari"] = [{"belge": "x", "pdf_sayfa": 1, "urun": "Soya", "destek": "temel", "yil": 2026, "tl_da": 500.0}]
    p = tmp_path / "t.json"
    p.write_text(json.dumps(veri), encoding="utf-8")
    assert td.capraz_kontrol(p)[0]["durum"] == "farklı"


def test_agroengine_hesabina_destek_eklenir_maliyetten_dusulmez():
    from app import agroengine_hesap as a
    r = a.calculate(a.load(), "Adana", "cotton")
    temel = {s["yil"]: s["tl_da"] for s in r["destek"]["satirlar"] if s["destek"] == "temel"}
    assert r["destek"]["urun"] == "Pamuk (kütlü)" and temel == {2025: 549.0, 2026: 825.75, 2027: 994.5}
    assert "maliyetten düşülmez" in r["destek"]["not"]
    assert a.calculate(a.load(), "Adana", "maize")["destek"]["satirlar"][0]["katsayi"] == 1.0  # 2025 K1, 2026'da K2
    assert a.calculate(a.load(), "Adana", "soy")["destek"]["urun"] == "Soya"


def test_hayvansal_urune_destek_yok_bilinmeyen_bitki_diger_urunler():
    from app import agroengine_hesap as a
    assert a.calculate(a.load(), "Adana", "cattle")["destek"]["uygulanir"] is False
    d = td.agroengine_destek({"domates"})
    assert d["diger_urunler"] and d["urun"] == td.DIGER
    assert {s["destek"] for s in d["satirlar"]} == {"temel"}
