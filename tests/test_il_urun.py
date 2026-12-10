import csv
import gzip

import pytest

from app import il_urun


def _tablo():
    with open(il_urun.CIKTI, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_rehber_tablolari_butun():
    with gzip.open(il_urun.KC, "rt", encoding="utf-8") as f:
        assert sum(1 for _ in csv.DictReader(f)) == 12130
    with gzip.open(il_urun.ETC, "rt", encoding="utf-8") as f:
        etc = list(csv.DictReader(f))
    assert len(etc) == 9129
    with open(il_urun.EKIM / "tagem_dsi_2017_eto_dekad_mm.csv", encoding="utf-8") as f:
        assert sum(1 for _ in csv.DictReader(f)) == 259
    # Sayfa görüntüsüyle doğrulanan satır: Karataş pamuk, s. 264, toplam 740 mm
    assert any(r["istasyon"] == "Karataş" and r["urun"] == "Pamuk" and r["toplam"] == "740" for r in etc)


def test_her_rehber_urunu_eslemede_ve_medas_adlari_gercek():
    cfg = il_urun.eslesme()
    for _, _, urun, _ in il_urun.rehber_etc():
        il_urun.anahtar(urun, cfg)
    with pytest.raises(ValueError):
        il_urun.anahtar("Uydurma Ürün", cfg)
    adlar = {u for _, u in il_urun.medas_alanlari(cfg["medas_yili"])}
    assert {u for v in cfg["eslesme"].values() for u in v} <= adlar
    assert cfg["publish_enabled"] is False


def test_il_urun_tablosu_guncel_ve_kapsamli():
    satirlar, _ = il_urun.tablo()
    dosya = _tablo()
    assert [{k: str(v) for k, v in s.items()} for s in satirlar] == dosya
    assert len({s["il"] for s in dosya}) == 81
    assert all(any(s["il"] == il and s["rehberde_var"] == "1" for s in dosya) for il in {s["il"] for s in dosya})
    rize = {s["anahtar"]: s for s in dosya if s["il"] == "Rize"}
    assert rize["çay"]["durum"] == "ikisinde_var" and float(rize["çay"]["medas_alan_da"]) > 100000
    assert rize["fındık"]["etc_merkez_mm"] == "510"
    for s in dosya:
        if s["rehberde_var"] == "1":
            assert int(s["etc_il_min_mm"]) <= int(s["etc_il_max_mm"])
            if s["etc_merkez_mm"]:
                assert int(s["etc_il_min_mm"]) <= int(s["etc_merkez_mm"]) <= int(s["etc_il_max_mm"])
        else:
            assert s["etc_il_min_mm"] == "" and s["durum"] == "yalniz_medas"
    # Domates yer/sırık tek anahtarda: aynı MEDAS alanı iki kez sayılmaz
    for il in {s["il"] for s in dosya}:
        urunler = [u for s in dosya if s["il"] == il for u in s["medas_urunleri"].split("; ") if u]
        assert len(urunler) == len(set(urunler)), il
