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
    assert paket["gorev"] == 100
    assert paket["olculemedi"] == 100
    assert paket["olculdu"] == 0
    assert "Puan verilmedi" in md
    assert "52/100" in md and "80" in md
    assert "kanıt incelemesi" in md
    assert all(s["durum"] == "olculemedi" for s in paket["satirlar"])
    assert all(b["gorev"] == 10 and b["olculdu"] == 0 for b in paket["bolum"].values())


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
    assert paket["olculdu"] == 1
    satir = next(s for s in paket["satirlar"] if s["no"] == 41)
    assert satir["durum"] == "olculdu"
    assert satir["olcum"] == {"ilgili": 1, "bulgu": 1, "tam_metin": 1, "hata": ""}
    assert paket["olculemedi"] == 99
