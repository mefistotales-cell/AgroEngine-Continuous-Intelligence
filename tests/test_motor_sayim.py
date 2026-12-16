"""Döngü adımlarından motor sayımı: boş alan yok, ölçülmeyen çıktı uydurulmaz."""
import json

from app import motor_sayim as ms
from app.stres_yurutucu import MOTORLAR


def test_adim_sayimi_bos_kalmaz_ve_cikti_uydurmaz(tmp_path):
    metin = "ok science\nFAIL science_fulltext\nskip turkey_search\nskip bilinmeyen_adim (neden)\n"
    (tmp_path / "science-fulltext.json").write_text(json.dumps({"processed": 2}), encoding="utf-8")
    paket = ms.say(ms.adim_satirlari(metin), tmp_path, "kosu-1")
    assert [m["motor"] for m in paket["motorlar"]] == list(MOTORLAR)
    bilimsel = next(m for m in paket["motorlar"] if m["motor"] == "bilimsel")
    assert bilimsel["kosu"] == 2 and bilimsel["hata"] == 1 and bilimsel["cikti"] == 2
    assert bilimsel["dogrulama"] == "olculemedi"
    toprak = next(m for m in paket["motorlar"] if m["motor"] == "toprak_sulama")
    assert toprak["kosu"] == 0 and toprak["neden"] == "bu_dongude_adim_yok" and toprak["cikti"] == "olculemedi"
    assert paket["eslesmeyen_adim"] == [{"adim": "bilinmeyen_adim", "durum": "skip", "neden": "adim_motor_eslemesi_yok"}]
    for satir in paket["motorlar"]:
        assert all(str(v).strip() != "" for v in satir.values())
    yazilan = ms.yaz(tmp_path, metin, "kosu-1")
    assert yazilan["publish_enabled"] is False
    assert (tmp_path / "motor-sayim.json").is_file()
