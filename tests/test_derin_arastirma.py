"""V7 §26 derin araştırma programı: gün → görev, günde bir kez, görev düşse de diğerleri sürer, hazineye yazmaz."""
import json
from datetime import datetime, timezone
from pathlib import Path

from app import derin_arastirma as da

KOK = Path(__file__).resolve().parents[1]


def test_plan_tum_gunler_ve_pilotlar():
    p = da.plan()
    assert set(p) == set(da.GUNLER) and p["pazar"] == [da.DENETIM]
    sorular = {s["id"] for s in json.loads((KOK / "config/arastirma_sorulari.json").read_text(encoding="utf-8"))["sorular"]}
    planli = {g for gs in p.values() for g in gs}
    assert planli - {da.DENETIM} <= sorular
    v7 = json.loads((KOK / "config/v7_gelistirme.json").read_text(encoding="utf-8"))
    assert {x["soru_id"] for x in v7["pilot_arastirmalar"]} <= planli  # her pilot haftada bir çalışır
    assert max(len(g) for g in p.values()) <= 6  # küçük sunucu: günde en çok 6 görev


def test_gun_adi_tsi():
    assert da.gun_adi(datetime(2026, 12, 13, 22, 30, tzinfo=timezone.utc)) == "pazartesi"  # TSİ 01.30 pazartesi
    assert da.gun_adi(datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)) == "pazar"


class Sahte:
    def __init__(self):
        self.yazilan = []

    def arastir(self, soru, simdi=None):
        if soru["id"] == "v7-besi-ekonomisi":
            raise RuntimeError("bozuk veri")
        return {"adimlar": [{"adim": "cerceve", "durum": "tamam"}, {"adim": "hazine", "durum": "atlandi"}],
                "sonuc": {"eksikler": {"eksikler": [1, 2]}}}

    def yaz(self, kayit, out):
        self.yazilan.append(Path(out).name)


def test_gorev_dusse_de_digerleri_surer(tmp_path):
    y = Sahte()
    oz = da.calistir(tmp_path, "carsamba", yurutucu=y, simdi=datetime(2026, 12, 16, 9, tzinfo=timezone.utc))
    durum = {g["gorev"]: g["durum"] for g in oz["gorevler"]}
    assert durum["v7-besi-ekonomisi"] == "basarisiz" and durum["v7-yerli-yem"] == "tamam"
    assert oz["basarisiz"] == 1 and oz["basarili"] == 4 and oz["yayin"] is False
    assert all(g["bellek_mb"] > 0 for g in oz["gorevler"])
    assert json.loads((tmp_path / da.OZET).read_text())["gun"] == "carsamba"
    assert "v7-besi-ekonomisi" not in y.yazilan


def test_pazar_denetimi_ve_gunde_bir_kez(tmp_path):
    son = tmp_path / "son.json"
    assert da.main([str(tmp_path / "o"), "--son", str(son), "--gun", "pazar"]) == 0
    d = json.loads((tmp_path / "o" / "derin-arastirma" / "v7-denetim.json").read_text())
    assert set(d["kategoriler"]) == {"tarim_teknolojisi", "hayvancilik_yem", "patent_arge", "ekonomi_piyasa"}
    bugun = json.loads(son.read_text())["tarih"]
    son.write_text(json.dumps({"tarih": bugun}))
    assert da.main([str(tmp_path / "o2"), "--son", str(son)]) == 0
    assert not (tmp_path / "o2" / da.OZET).exists()  # aynı gün ikinci kez çalışmaz
