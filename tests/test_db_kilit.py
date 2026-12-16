"""Beş yazıcı: önceki yolda kilit hatası, sonraki yolda sıfır hata ve kayıpsız satır."""
from app.db_kilit import onceki_yol, sonraki_yol
from app.eszaman_olcu import karsilastir_kilit_deseni


def test_bes_motor_yazici_kilit_hatasi_yok(tmp_path):
    once = onceki_yol(tmp_path / "once.sqlite")
    sonra = sonraki_yol(tmp_path / "sonra.sqlite", motorler=5, adet=20)
    assert once["kilit_hata"] > 0
    assert sonra["kilit_hata"] == 0
    assert sonra["zaman_asimi"] == 0
    assert sonra["kayip"] == 0
    assert sonra["duran_satir"] == 100
    assert sonra["bekleme_sayisi"] >= 0


def test_eszaman_ortalama_yukseliyor():
    k = karsilastir_kilit_deseni()
    assert k["sonra"]["calisan_ort"] > k["once"]["calisan_ort"]
    assert k["sonra"]["tamam"] > k["once"]["tamam"]
    assert k["sonra"]["verim_saat"] > k["once"]["verim_saat"]
