import csv

from app import don_takvimi as dt
from app.ekim_dikim import il_tablosu


def test_tablo_81_il_ve_sayfa_ile_karsilastirilan_satirlar():
    t = dt.tablo()
    assert set(t) == set(il_tablosu())
    # Tab. 1, sayfa görüntüsüyle karşılaştırıldı
    assert t["Adana"]["ilkbahar_hava_0_son"] == "11/04" and t["Adana"]["sonbahar_hava_m4_ilk"] == ""
    assert t["Mersin"]["kaynak_ad"] == "ÇEL" and t["Mersin"]["ilkbahar_hava_m4_son"] == ""
    assert t["Osmaniye"]["sonbahar_ort5_ilk"] == "" and t["Osmaniye"]["sonbahar_ort5_son"] == "31/12"
    assert t["Erzurum"]["ilkbahar_cim_0_son"] == "30/06"
    for r in t.values():
        for k, v in r.items():
            if k.startswith(("ilkbahar", "sonbahar")) and v:
                assert dt.gun(v) is not None


def test_kaynak_celiskileri_hesaba_girmez():
    el = dt.takvim("Elazığ")
    assert el["tarihler"]["sonbahar_ort5_ilk"] is None and "29/01" in el["kaynak_notu"]
    assert dt.takvim("Şırnak")["gizli_don_ilkbahar"]["en_gec"] is None
    assert dt.takvim("Uydurma") is None
    adana = dt.takvim("Adana")
    assert adana["en_guvenli_gun"] == dt.gun("14/11") - dt.gun("11/04")


def test_ekim_don_kontrolu_durumlari():
    assert dt.ekim_don_kontrolu("Adana", "12-04")["durum"] == "hic_bir_yil_sonrasinda_don_yok"
    assert dt.ekim_don_kontrolu("Adana", "11-04")["durum"] == "bazi_yillarda_sonrasinda_don"
    assert dt.ekim_don_kontrolu("Adana", "01-02")["durum"] == "her_yil_sonrasinda_don"
    assert dt.ekim_don_kontrolu("Uydurma", "01-05")["durum"] == "kanit_gerekli"


def test_karsilastirma_dosyasi_guncel():
    with open(dt.KARSILASTIRMA, encoding="utf-8") as f:
        dosya = list(csv.DictReader(f))
    assert [{k: str(v) for k, v in r.items()} for r in dt.karsilastirma()] == dosya
    assert len({r["il"] for r in dosya}) == 81
    assert {r["durum"] for r in dosya} <= set(dt.DURUMLAR) | {"kanit_gerekli"}
