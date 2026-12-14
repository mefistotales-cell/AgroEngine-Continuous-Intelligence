import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _yukle(ad):
    spec = importlib.util.spec_from_file_location(ad, ROOT / "scripts" / f"{ad}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


ps = _yukle("pilot_science20")
pr = _yukle("pilot_science20_rapor")


def test_gorevler_20_ve_en_az_alti_dil():
    g = ps.gorevler()
    assert [x["no"] for x in g] == list(range(1, 21))
    for x in g:
        assert {"en", "tr", "de", "fr", "es", "pt"} <= set(x["terim"]) and x["cekirdek"]


def test_terim_sozlugu_motor_sozlugunu_degistirmez():
    g = ps.gorevler()[0]
    t, anahtar = ps.terim_sozlugu(g)
    assert t["sorunlar"][anahtar] == g["terim"]
    assert anahtar not in ps.ck.terimler()["sorunlar"]


def test_cc_lisans_ve_asama():
    assert ps.cc_mi("cc-by") and ps.cc_mi("https://creativecommons.org/licenses/by/4.0/")
    assert not ps.cc_mi(None) and not ps.cc_mi("other-oa") and not ps.cc_mi("publisher-specific-oa")
    assert ps.asama("A field trial over two seasons") == "saha"
    assert ps.asama("We developed a prototype sensor") == "prototip"
    assert ps.asama("In vitro assays") == "laboratuvar"
    assert ps.asama("Review of concepts") == "belirsiz"


def test_hiz_siniri_paralel_toplami_saniyede_bir():
    eski = dict(ps.mp.ARALIK)
    try:
        ps.hiz_siniri(3)
        assert all(v >= 3.0 for v in ps.mp.ARALIK.values())
    finally:
        ps.mp.ARALIK.clear()
        ps.mp.ARALIK.update(eski)


def test_sadelestir_ozet_saklamaz_alinti_kisa():
    uzun = "Inoculation increased yield by 23% compared with control. " * 20
    sonuc = {"adaylar": [{"anahtar": "doi:10.1/x", "doi": "10.1/x", "baslik": "Field trial of PGPR", "ozet": uzun, "yil": 2024,
                          "dil": "en", "cozumler": [{"cumle": uzun, "tur": "olculmus_etki"}], "ulkeler": ["TR"], "bulan": ["openalex:en"]}]}
    a = ps.sadelestir(sonuc)[0]
    assert "ozet" not in a and a["ozet_var"] and len(a["cozumler"][0]["cumle"]) <= ps.ALINTI
    assert a["turkiye"] and a["asama"] == "saha"


def test_puan_ve_durum_tam_metinsiz_kismi():
    r = {"adaylar": [{"anahtar": "a", "doi": "10.1/a", "dergi": "J", "bulan": ["openalex:en", "crossref:en"], "turkiye": False,
                      "cozumler": [{"cumle": "x", "tur": "olculmus_etki"}]}] * 8,
         "ozet": {"ilgili_yayin": 40}, "tam_metin": [], "denemeler": [{"dil": "en", "ilgili": 3}]}
    p, durum, ek = pr.puanla(r, {})
    assert p["bilimsel_kanit"] == 16 and durum == "kısmi" and p["ozgun_katki"] == 0
    r["tam_metin"] = [{"durum": "okundu", "orneklem": ["n = 40"], "yontem": ["randomized"]}]
    p, durum, _ = pr.puanla(r, {"hipotezler": ["h"], "projeler": ["p"]})
    assert durum == "tamamlandı" and p["ozgun_katki"] == 10 and p["toplam"] <= 100


def test_rapor_20_baslik_iceriyor():
    r = {"no": 1, "baslik": "T", "soru": "S?", "ts": "z", "adaylar": [], "ozet": {}, "tam_metin": [], "denemeler": [],
         "sure_sn": 1, "ram_mb_tepe": 1}
    p, durum, ek = pr.puanla(r, {})
    md = pr.rapor(r, {}, p, durum, ek)
    for i in range(1, 21):
        assert f"## {i}. " in md
    assert "Maliyet hesabı yapılmadı" in md and json.dumps(md)
