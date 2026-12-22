"""Keşif motoru: gerçek ilişkiyi bulur, tesadüfü ve sahteyi eler, sonucu ve sorusunu bir kez kaydeder."""
from datetime import datetime, timezone
import csv
import gzip
import json
import random
import sqlite3

import duckdb
import pytest

from app import hafiza_raporu, kesif_motoru as km, knowledge

YILLAR = range(2004, 2026)
SIMDI = datetime(2026, 12, 22, 9, tzinfo=timezone.utc)
ILLER = ["Adana", "Konya", "Mersin", "Ankara", "Yozgat", "Tokat"]


def _iklim(tohum=1):
    r = random.Random(tohum)
    out = {}
    for y in range(2003, 2027):
        for a in range(1, 13):
            ortak = r.gauss(0, 1), r.gauss(0, 1)
            for il in ILLER:
                out["yağış", il, y, a] = 50 + 10 * ortak[0] + r.gauss(0, 2)
                out["sıcaklık", il, y, a] = 15 + 2 * ortak[1] + r.gauss(0, .3)
    return out


def _seri(iklim, etki, tohum=2):
    r = random.Random(tohum)
    ortak = {y: r.gauss(0, .05) for y in YILLAR}
    out = {}
    for il in ILLER:
        yon = -1 if il == "Tokat" else 1
        out["arpa", il] = {y: 1 + .02 * (y - 2004) + ortak[y] + r.gauss(0, .02)
                           + yon * etki * (km.mevsimlik(iklim, "yağış", il, y, "ilkbahar") - 150) for y in YILLAR}
    return out


def test_gercek_iliski_bulunur_uymayan_il_soru_olur():
    iklim = _iklim()
    r = km.ara(_seri(iklim, .01), iklim, karistirma=300)
    b = next(b for b in r["bulgular"] if (b["olcu"], b["mevsim"]) == ("yağış", "ilkbahar"))
    assert b["r"] > .4 and b["uymayan_iller"] == ["Tokat"] and b["tahmin_kazanci_yuzde"] > 0 and b["r_oteki_sabit"] > .3
    assert "neden kanıtı değildir" in km.cumle(b, r["yillar"])
    g = km.gorevler([b], {"arpa": "barley"})
    assert g[0]["kapsam"] == "Tokat" and len({x["gorev_id"] for x in g}) == 2


def test_iliski_yoksa_bulgu_yok():
    gecen = [km.ara(_seri(_iklim(t), 0, t + 50), _iklim(t), karistirma=200) for t in range(8)]
    assert sum(bool(r["bulgular"]) for r in gecen) <= 1, "ortak eşik, tesadüfen bulgu çıkma olasılığını yaklaşık %5'te tutar"


def test_az_ilde_yetisen_urun_sinanamadi_yazilir():
    iklim = _iklim()
    seri = _seri(iklim, .01)
    seri["muz", "Mersin"] = seri["arpa", "Mersin"]
    r = km.ara(seri, iklim, karistirma=50)
    assert r["sinanamayan"] == ["muz"]


@pytest.fixture
def ortam(tmp_path):
    iklim = _iklim()
    with gzip.open(tmp_path / "agera5_il_yillik.csv.gz", "wt", encoding="utf-8") as f:
        csv.writer(f).writerows([["il", "plaka"], *([il, i] for i, il in enumerate(ILLER))])
    with gzip.open(tmp_path / "chirps_il_aylik.csv.gz", "wt", encoding="utf-8") as f:
        csv.writer(f).writerows([["yil", "ay", "plaka", "yagis_mm_alan", "yagis_mm_tarim"],
                                 *([y, a, ILLER.index(il), "", v] for (o, il, y, a), v in iklim.items() if o == "yağış")])
    with gzip.open(tmp_path / "nasa_power_nokta_aylik.csv.gz", "wt", encoding="utf-8") as f:
        csv.writer(f).writerows([["il", "yil", "ay", "t2m_ort"], *([il, y, a, v] for (o, il, y, a), v in iklim.items() if o == "sıcaklık")])
    tuik = tmp_path / "tuik.duckdb"
    c = duckdb.connect(str(tuik))
    c.execute("CREATE TABLE regional_statistics (product_name VARCHAR, province VARCHAR, year VARCHAR, metric VARCHAR, value VARCHAR)")
    satir = []
    for (_, il), s in _seri(iklim, .01).items():
        for y, v in s.items():
            satir += [["Arpa (Diğer)", il, str(y), "harvested_area", "1000"],
                      ["Arpa (Diğer)", il, str(y), "crop_production", str(1000 * 2.718281828 ** v)]]
    c.executemany("INSERT INTO regional_statistics VALUES (?, ?, ?, ?, ?)", satir)
    c.close()
    return tmp_path, tuik, tmp_path / "hazine.duckdb", tmp_path / "durum.json", tmp_path / "gorev.sqlite3"


def _calistir(ortam, gun=22):
    d, tuik, hazine, durum, gorev = ortam
    return km.calistir(d, tuik, hazine, durum, gorev, iklim_dizin=d, karistirma=200, simdi=SIMDI.replace(day=gun))


def test_bulgu_hafizaya_soru_kuyruga_bir_kez_girer(ortam):
    r = _calistir(ortam)
    assert r["yeniden_hesaplandi"] and r["yeni_kayit"] == len(r["bulgular"]) >= 1 and r["yeni_soru"]
    assert r["publish_enabled"] is False and all(b["hafizada"] == 0 for b in r["bulgular"])
    k = knowledge.latest(ortam[2], kinds=["discovery"])
    assert k[0]["payload"]["evidence"] == km.ETIKET and k[0]["payload"]["reproduce"]["veri_ozeti"] == r["veri_ozeti"]
    with sqlite3.connect(ortam[4]) as db:
        ilk = db.execute("SELECT count(*) FROM gorevler WHERE gorev_id LIKE 'kesif-%'").fetchone()[0]
    assert ilk == len(r["yeni_soru"])
    ikinci = _calistir(ortam, 23)
    assert not ikinci["yeniden_hesaplandi"] and ikinci["yeni_kayit"] == 0
    assert not set(ikinci["yeni_soru"]) & set(r["yeni_soru"])
    assert ikinci["bulgular"] == r["bulgular"]


def test_ayni_veri_ayni_sonucu_verir(ortam):
    ilk = _calistir(ortam)
    ortam[3].unlink()
    assert _calistir(ortam)["bulgular"] == ilk["bulgular"]


def test_rapor_kendi_bulgusunu_ayri_sayar(ortam):
    r = _calistir(ortam)
    g = hafiza_raporu.rapor(ortam[2], SIMDI.replace(day=23).date())["gun"]
    assert g["bilgi"]["kendi_bulgusu"] == len(r["bulgular"]) and g["destek"]["destekli"] == 0
    assert g["uretim"]["ilişki keşfi"] == len(r["bulgular"]) and g["uretim"]["yeni araştırma gündemi"] >= 1


@pytest.mark.parametrize("olcu, baslik, konu", [
    ("yağış", "Impacts of temperature and precipitation variability on spring barley", True), ("yağış", "Agricultural drought and barley yields", True),
    ("yağış", "Fungicide treatments on spring barley grain yield", False), ("yağış", "Awns reduce grain number in rainfed wheat", False),
    ("sıcaklık", "Heat stress during grain filling", True), ("sıcaklık", "Nitrogen use of winter wheat", False),
])
def test_baglantili_yayin_basligi_ayni_iklim_olcusunu_anar(olcu, baslik, konu):
    assert bool(km.BASLIKTA[olcu].search(baslik)) is konu
