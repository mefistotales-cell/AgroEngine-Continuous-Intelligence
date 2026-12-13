import importlib.util
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("turkiye_250_sayim", KOK / "scripts/turkiye_250_sayim.py")
sayim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sayim)


def test_hedef_listesi_250_ve_tekil():
    hedef, _ = sayim.yukle()
    assert sum(k["hedef"] for k in hedef["kategoriler"]) == 250
    adlar = [s["ad"] for s in hedef["kaynaklar"]]
    assert len(adlar) == len(set(adlar))                                         # mükerrer kurum yok
    kat = {k["id"]: k["hedef"] for k in hedef["kategoriler"]}
    for k, n in kat.items():
        assert sum(s["kategori"] == k for s in hedef["kaynaklar"]) <= n            # hedefi aşan kategori yok
    kayit_adlari = [a for s in hedef["kaynaklar"] for a in s["kayit"]]
    assert len(kayit_adlari) == len(set(kayit_adlari))                           # bir kayıt tek kuruma sayılır


def test_sayim_kayitla_eslesir_ve_sunucu_durumunu_ayirir():
    hedef, kayitlar = sayim.yukle()
    rap = sayim.say(hedef, kayitlar)                                             # bilinmeyen kayıt adı olsa ValueError
    t = rap["toplam"]
    assert t["kanalda"] + t["sunucuda_okunamadi"] + t["eksik"] == t["listede"] and t["sunucuda_okunamadi"] == 0
    tarimturk = next(s for s in rap["kaynaklar"] if s["ad"] == "TarımTürk")
    assert len(tarimturk["kayit"]) == 4 and tarimturk["durum"] == "kanalda"     # 4 akış, 1 benzersiz kaynak
    rap2 = sayim.say(hedef, kayitlar, basarisiz=["DSİ", "TÜİK"])
    durum = {s["ad"]: s["durum"] for s in rap2["kaynaklar"]}
    assert durum["DSİ"] == "sunucuda_okunamadi" and durum["TÜİK"] == "kanalda"   # TÜİK'in SDMX kanalı ayrı


def test_bilinmeyen_kayit_adi_reddedilir():
    hedef, kayitlar = sayim.yukle()
    hedef["kaynaklar"][0] = {**hedef["kaynaklar"][0], "kayit": ["Böyle bir kayıt yok"]}
    with pytest.raises(ValueError):
        sayim.say(hedef, kayitlar)


def test_il_mudurlukleri_sunucu_kesfi_adaylarinda():
    import json
    hedef, _ = sayim.yukle()
    adaylar = json.loads((KOK / "config/kaynak_adaylari.json").read_text(encoding="utf-8"))["adaylar"]
    il = {a["name"]: a for a in adaylar if a["kategori"] == "il_mudurlugu"}
    beklenen = [s["ad"] for s in hedef["kaynaklar"] if s["kategori"] == "il_mudurlugu" and not s["kayit"] and not s["kanal"]]
    assert beklenen and all(ad in il for ad in beklenen)
    assert all(a["homepage"].endswith(".tarimorman.gov.tr/") and a["homepage"].isascii() for a in il.values())
