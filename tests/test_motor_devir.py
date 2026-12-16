"""Beş motor gerçek kayıt devri: zorunlu kenarlar, ret nedeni, atlanmayan sayım."""
import csv
import json

from app.motor_devir import ZORUNLU_KENAR, kos


def _kok(tmp_path):
    kok = tmp_path / "kok"
    (kok / "config").mkdir(parents=True)
    (kok / "datasets" / "pazar").mkdir(parents=True)
    (kok / "datasets" / "hayvancilik").mkdir(parents=True)
    (kok / "config" / "agroengine_girdi_fiyatlari.json").write_text(json.dumps({
        "documents": [{"id": "d1", "url": "https://ornek.example/fiyat"}],
        "prices": [{
            "id": "p1", "document": "d1", "item": "DAP gübresi", "key": "gubre:DAP",
            "value": 11400, "unit": "TL/ton", "region": "Adana",
        }],
    }), encoding="utf-8")
    with (kok / "datasets" / "pazar" / "borsa_fiyatlari.csv").open("w", encoding="utf-8", newline="") as fh:
        yaz = csv.DictWriter(fh, fieldnames=["kayit_id", "il", "urun_bultendeki", "ortalama", "en_az", "para_birimi", "kaynak_url"])
        yaz.writeheader()
        yaz.writerow({"kayit_id": "b1", "il": "Adana", "urun_bultendeki": "Ayçiçeği", "ortalama": "", "en_az": "32.5",
                      "para_birimi": "TL", "kaynak_url": "https://ornek.example/borsa"})
        yaz.writerow({"kayit_id": "b2", "il": "Adana", "urun_bultendeki": "Buğday", "ortalama": "", "en_az": "",
                      "para_birimi": "TL", "kaynak_url": "https://ornek.example/borsa"})
    (kok / "config" / "ekim_dikim_takvimi.json").write_text(json.dumps({
        "kaynaklar": [{"id": "tkk_csyc_2025", "url": "https://ornek.example/ekim"}],
        "tkk": [
            {"il": "Adana", "urun": "Mısır", "dikim_ay": "4-5"},
            {"il": "Mersin", "urun": "Domates", "dikim_ay": "3-4"},
        ],
        "fao": [], "akademik": [], "uzman_beyani": [],
    }), encoding="utf-8")
    with (kok / "datasets" / "hayvancilik" / "yem_besin_degerleri.csv").open("w", encoding="utf-8", newline="") as fh:
        yaz = csv.DictWriter(fh, fieldnames=["kayit_id", "yem_adi", "parametre", "birim", "ortalama", "il", "url"])
        yaz.writeheader()
        yaz.writerow({"kayit_id": "y1", "yem_adi": "Mısır silajı", "parametre": "KM", "birim": "%",
                      "ortalama": "30.32", "il": "Kayseri", "url": "https://ornek.example/yem"})
    return kok


def test_zorunlu_kenarlar_tuketilir_ve_sayim_tutar(tmp_path):
    rapor = kos(_kok(tmp_path), tmp_path / "cikti", kosu="t", es_zamanli=5, kilit_olc=False)
    assert rapor["tutar"] is True and rapor["atlanan_sayi"] == 0
    assert rapor["kapsam"]["sayi"] == 81
    for uretici, tuketen in ZORUNLU_KENAR:
        hucre = rapor["matris"][uretici][tuketen]
        assert hucre["tuketilen"] > 0, (uretici, tuketen, hucre)
        assert hucre["gonderilen"] == hucre["tuketilen"] + hucre["reddedilen"] + hucre["hata"]
    assert rapor["motorlar"]["ekonomik_veri"]["hata"] == 0
    assert rapor["motorlar"]["ortak_muhakeme"]["tuketilen"] > 0
    assert rapor["kilit"]["kilit_hata"] == 0
    metin = (tmp_path / "cikti" / "devir-matrisi.md").read_text(encoding="utf-8")
    assert "## Atlananlar" in metin and "yok, 0" in metin
    satirlar = (tmp_path / "cikti" / "devir-cikti.jsonl").read_text(encoding="utf-8").splitlines()
    yem = [json.loads(s) for s in satirlar if json.loads(s)["uretici"] == "hayvancilik_arastirmasi"]
    assert yem and all(s["talep_durumu"] == "olculemedi" for s in yem)
    assert all(s["kaynak"].startswith("http") for s in (json.loads(x) for x in satirlar))
