"""100 görev kaydı puan yazmaz; çekilmeyen görev ölçülemedi kalır."""
import json

from app.engine_registry import LAYERS
from app.sinav_100 import V2_KATMAN, katalog, kos


def test_katalog_on_bolum_onar_gorev():
    gorev = katalog()
    assert [g["no"] for g in gorev] == list(range(1, 101))
    say = {}
    for g in gorev:
        say[g["bolum"]] = say.get(g["bolum"], 0) + 1
    assert len(say) == 10 and set(say.values()) == {10}
    assert V2_KATMAN in LAYERS


def test_cekmesiz_puan_yok(tmp_path):
    md = kos(tmp_path, cekme=False)
    paket = json.loads((tmp_path / "sinav-100.json").read_text(encoding="utf-8"))
    assert paket["publish_enabled"] is False
    assert paket["puan"] is None
    assert "basarili" not in paket
    assert paket["gorev"] == 100
    assert paket["olculdu"] + paket["olculemedi"] == 100
    olculen = [s for s in paket["satirlar"] if s["durum"] == "olculdu"]
    assert {s["no"] for s in olculen} >= {3, 8, 36, 82}
    assert all(s["kosucu"] == "kanit" and s["olcum"] and "puan" not in s["olcum"] for s in olculen)
    edilmedi = [s for s in paket["satirlar"] if s["durum"] == "olculemedi"]
    assert edilmedi and all("editör" in s["neden"] or "çekme" in s["neden"] for s in edilmedi)
    assert "Puan verilmedi" in md
    assert "52/100" in md and "80" in md
    assert "kanıt incelemesi" in md


def test_ham_dosyasi_sayilir_puan_olmaz(tmp_path):
    ham = tmp_path / "ham"
    ham.mkdir()
    (ham / "41-ornek.json").write_text(json.dumps({
        "adaylar": [{"karar": "ilgili", "cumleler": [{"sinif": "bulgu"}]}],
        "tam_metin": [{"durum": "okundu"}],
    }), encoding="utf-8")
    (ham / "411-yanlis.json").write_text("{}", encoding="utf-8")
    kos(tmp_path, cekme=False)
    paket = json.loads((tmp_path / "sinav-100.json").read_text(encoding="utf-8"))
    assert paket["puan"] is None
    satir = next(s for s in paket["satirlar"] if s["no"] == 41)
    assert satir["durum"] == "olculdu" and satir["kosucu"] == "cekme"
    assert satir["olcum"] == {"ilgili": 1, "bulgu": 1, "tam_metin": 1, "hata": ""}
    assert paket["olculdu"] == 1 + sum(s["kosucu"] == "kanit" and s["durum"] == "olculdu" for s in paket["satirlar"])
    assert all(s["no"] == 41 or s["kosucu"] != "cekme" or s["durum"] == "olculemedi" for s in paket["satirlar"])
