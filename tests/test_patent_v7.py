"""V7 §13-14 patent kayıt standardı ve aile sayımı."""
import pytest

from app.agtech_ip import aile_sayimi, ipc_sinifi, patent_record, tarimla_ilgili

SRC = "https://worldwide.espacenet.com/patent/search?q=pn%3DEP1234567"


def _raw(**kw):
    base = {"source": SRC, "publication_number": "EP1234567A1", "patent_family": "F-1", "ipc": ["A01J 5/017"],
            "legal_status": "başvuru", "title": "Milking robot"}
    base.update(kw)
    return base


def test_ipc_ve_genis_sinif_filtresi():
    assert ipc_sinifi("a01b 79/00") == "A01B" and ipc_sinifi("C05F 11/08") == "C05"
    with pytest.raises(ValueError):
        ipc_sinifi("XYZ")
    assert tarimla_ilgili(["A23K"]) and not tarimla_ilgili(["G06V"], "face recognition for phones")
    assert tarimla_ilgili(["G06V"], "Crop disease detection from leaf images")


def test_kayit_asamalari_ayri_tutulur():
    r = patent_record(_raw())
    assert r["asama"] == "başvuru" and r["application_number"] == "bilinmiyor" and r["ihlal_onerisi"] == "üretilmez"
    assert r["siniflar"] == {"A01J": "Süt üretim ekipmanları"}
    assert patent_record(_raw(legal_status="tescil"))["asama"] == "tescil"
    assert patent_record(_raw(prototype_evidence="https://example.org/trial"))["asama"] == "prototip kanıtı"
    with pytest.raises(ValueError):
        patent_record(_raw(patent_family=""))
    with pytest.raises(ValueError):
        patent_record(_raw(legal_status="kesin"))
    with pytest.raises(ValueError):
        patent_record(_raw(commercial_evidence="firma söyledi"))


def test_aile_ulke_tekrarini_tek_sayar():
    recs = [patent_record(_raw()), patent_record(_raw(publication_number="US999B2")),
            patent_record(_raw(publication_number="CN1", patent_family="F-2", ipc=["G06V 20/00"], title="Selfie"))]
    s = aile_sayimi(recs)
    assert s["aile"] == 1 and s["yayin"] == 2 and s["tarimla_ilgisiz_aile"] == 1
