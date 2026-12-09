"""Meteostat: tahmin doldurması gözlem sayılmaz. Ağ yok."""
from app.istasyon_meteostat import ayar, gozlem_satirlari, ham_depoya_yazilabilir, kapsam_say

ORNEK = """year,month,day,temp,temp_source,prcp,prcp_source,rhum,rhum_source
2024,4,10,12.0,isd_lite,0.0,metno_forecast,70,isd_lite
2024,4,11,,isd_lite,3.0,isd_lite,60,metar isd_lite
"""


def test_tahmin_yagisi_bosaltilir_isi_kalir():
    gun = gozlem_satirlari(ORNEK, ["forecast"])
    assert gun[0]["temp"] == "12.0" and gun[0]["temp_gozlem"] is True
    assert gun[0]["prcp"] == "" and gun[0]["prcp_gozlem"] is False
    assert gun[1]["prcp"] == "3.0"
    assert gun[1]["temp"] == ""
    say = kapsam_say(ORNEK, ["forecast"])
    assert say["sutun"]["prcp"]["yalniz_model"] == 1
    assert say["sutun"]["prcp"]["gozlem"] == 1
    assert say["sutun"]["temp"]["bos"] == 1


def test_ham_depo_kapali_ve_lisans_cc_by():
    assert ham_depoya_yazilabilir() is False
    a = ayar()
    assert "CC BY 4.0" in a["lisans"]
    assert a["lisans_adresi"].startswith("https://meteostat.net/docs/license")
    assert a["ham_yeniden_dagitim"] is True
