"""100 görev koşucusu puan yazmaz; çekilmeyen görev ölçülemedi kalır."""
import json

from app.sinav_100 import katalog, kos


def test_katalog_100():
    nolar = [g["no"] for g in katalog()]
    assert nolar == list(range(1, 101))


def test_cekmesiz_puan_yok_ve_seksen_olculemedi(tmp_path):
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
    cekme = [s for s in paket["satirlar"] if s["kosucu"] == "cekme"]
    assert [s["no"] for s in cekme] == list(range(41, 61))
    assert all(s["durum"] == "olculemedi" for s in paket["satirlar"])


def test_ham_dosyasi_sayilir_puan_olmaz(tmp_path):
    ham = tmp_path / "ham"
    ham.mkdir()
    (ham / "41-ornek.json").write_text(json.dumps({
        "adaylar": [{"karar": "ilgili", "cumleler": [{"sinif": "bulgu"}]}],
        "tam_metin": [{"durum": "okundu"}],
    }), encoding="utf-8")
    kos(tmp_path, cekme=False)
    paket = json.loads((tmp_path / "sinav-100.json").read_text(encoding="utf-8"))
    assert paket["puan"] is None
    assert paket["olculdu"] == 1
    satir = next(s for s in paket["satirlar"] if s["no"] == 41)
    assert satir["durum"] == "olculdu"
    assert satir["olcum"] == {"ilgili": 1, "bulgu": 1, "tam_metin": 1, "hata": ""}
    assert paket["olculemedi"] == 99
