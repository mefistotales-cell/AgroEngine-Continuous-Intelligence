"""V7 sunucu doğrulaması: eksik ürünlerin AGROVOC kavramı ve talimat dergilerinin OpenAlex kaydı (ağsız, sahte yanıt)."""
import json
import types

from app import v7_dogrulama as vd


def test_eksik_urunler_agrovoc_terimiyle_eslenir():
    eksik = dict(vd.eksik_urunler())
    assert {"Elma": "apple", "Nohut": "chickpea", "Yonca": "alfalfa"}.items() <= eksik.items()
    ab = vd._agrovoc_build()
    assert all(k in ab.TERMS for k in eksik.values())  # her V7 ürününün aranacak terimi var


def test_agrovoc_olcumu_bulunan_bulunamayan_ve_hata_ayri():
    ab = types.SimpleNamespace(TERMS={"apple": ["apples"], "cherry": ["cherries"], "alfalfa": ["lucerne"]})

    def find(t, opener=None):
        if t == "lucerne":
            raise OSError("ağ")
        return "http://aims.fao.org/aos/agrovoc/c_541" if t == "apples" else None
    ab.find = find
    ab.labels = lambda uri, opener=None: {"tr": {"pref": "elma"}, "en": {"pref": "apples"}}
    r = vd.agrovoc_olc([("Elma", "apple"), ("Kiraz", "cherry"), ("Yonca", "alfalfa"), ("X", "yok")], ab=ab)
    assert [x["durum"] for x in r] == ["bulundu", "bulunamadi", "hata", "terim_yok"]
    assert r[0]["id"] == "c_541" and r[0]["tr"] == "elma"


def test_dergi_ad_tam_eslesmesiyle_bulunur():
    def getir(url):
        if "Translational" in url:
            return {"results": [{"display_name": "Translational Animal Science", "id": "https://openalex.org/S1",
                                 "issn_l": "2573-2102", "host_organization_name": "Oxford", "is_oa": True}]}
        return {"results": [{"display_name": "Journal of Dairy Science"}]}
    r = vd.dergi_olc(["Translational Animal Science", "Journal of Dairy Research"], getir=getir)
    assert r[0]["durum"] == "bulundu" and r[0]["openalex"] == "S1" and r[0]["issn_l"] == "2573-2102"
    assert r[1]["durum"] == "bulunamadi" and r[1]["ilk_sonuclar"] == ["Journal of Dairy Science"]  # benzer ad eşlenmez


def test_rapor_kucuk_ve_yayin_kapali(tmp_path):
    ab = types.SimpleNamespace(TERMS={}, find=None, labels=None)
    r = vd.calistir(tmp_path, ab=ab, getir=lambda u: {"results": []})
    d = json.loads((tmp_path / vd.DOSYA).read_text())
    assert d["yayin"] is False and d == r and (tmp_path / vd.DOSYA).stat().st_size < 400_000
