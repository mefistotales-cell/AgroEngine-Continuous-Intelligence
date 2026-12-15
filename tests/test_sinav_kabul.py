"""Kabul koşusu 100 görevi çalıştırır. Kanıtsız başarı yazmaz."""
from app.sinav_kabul import DURUMLAR, gorev_listesi, kos


def test_yuz_gorev_calisir_ve_basari_kanit_ister(tmp_path):
    assert len(gorev_listesi()) == 100
    paket = kos(tmp_path, canli=False)
    assert paket["publish_enabled"] is False and paket["puan"] is None
    assert paket["gorev"] == 100 and paket["kostu"] == 100
    assert sum(paket["sayim"].values()) == 100
    assert set(paket["sayim"]) == set(DURUMLAR)
    assert paket["sayim"]["atlandi"] > 0
    assert paket["sayim"]["engel"] == 0
    grup = {}
    for s in paket["satirlar"]:
        assert s["kostu"] is True and s["durum"] in DURUMLAR
        assert s["sure_ms"] >= 0
        if s["durum"] == "basarili":
            assert s["kanit"]
        if s["durum"] == "engel":
            assert s["neden"]
        grup[s["grup"]] = grup.get(s["grup"], 0) + 1
    assert len(grup) == 10 and set(grup.values()) == {10}
    assert paket["sayim"]["basarili"] > 0
    assert all(s["durum"] != "engel" or (s.get("kanit") or {}).get("cagri") for s in paket["satirlar"])
