"""Dış cevabın bozuk biçimi motoru düşürmez (23 Aralık 2026, yerel prova bulgusu)."""
import json

import pytest

from app import multilingual_pilot as mp, yanit

BOZUK = [None, 1, "x", {}, {"primary_location": None, "locations": [None], "authorships": [None, {"countries": None}], "abstract_inverted_index": {"a": None}}]
SAGLAM = {"openalex": {"results": [*BOZUK, {"doi": "https://doi.org/10.1/a", "title": "Buğday"}]},
          "crossref": {"message": {"items": [*BOZUK, {"DOI": "10.1/a", "title": ["Buğday"], "license": [None]}]}},
          "europepmc": {"resultList": {"result": [*BOZUK, {"doi": "10.1/a", "title": "Buğday"}]}},
          "doaj": {"results": [*BOZUK, {"bibjson": {"identifier": [None, {"type": "doi", "id": "10.1/a"}], "link": None, "title": "Buğday"}}]},
          "semanticscholar": {"data": [*BOZUK, {"externalIds": {"DOI": "10.1/a"}, "title": "Buğday"}]}}


def _ist(govde):
    return mp.Istemci(get=lambda u: govde, robots_get=lambda u: b"User-agent: *\nAllow: /\n", sleep=lambda s: None)


def test_kayitlar_yolu_izler_bozugu_atlar():
    assert yanit.kayitlar({"a": {"b": [None, {"x": 1}, "y"]}}, "a", "b") == [{"x": 1}]
    assert all(yanit.kayitlar(v, "a", "b") == [] for v in (None, [], {}, {"a": None}, {"a": {"b": None}}, {"a": {"b": {"x": 1}}}))


@pytest.mark.parametrize("ad", sorted(mp.SAGLAYICILAR))
def test_bozuk_kayit_atlanir_saglam_kayit_okunur(ad):
    r = mp.SAGLAYICILAR[ad](_ist(json.dumps(SAGLAM[ad]).encode()), "wheat")
    assert [x["baslik"] for x in r if x["doi"]] == ["Buğday"]


@pytest.mark.parametrize("ad", sorted(mp.SAGLAYICILAR))
@pytest.mark.parametrize("govde", [b"", b"<html>bakim</html>", b'{"results": [{"id"', b"[1, null]", b"null"])
def test_okunamayan_cevap_erisim_hatasidir_cokme_degil(ad, govde):
    with pytest.raises(mp.Erisilemedi):
        mp.SAGLAYICILAR[ad](_ist(govde), "wheat")


def test_alanlari_bos_cevap_bos_liste_doner():
    assert all(ara(_ist(b'{"results": null, "message": null, "data": null, "resultList": null}'), "wheat") == [] for ara in mp.SAGLAYICILAR.values())


def test_bozuk_baglanti_sayfayi_dusurmez():
    from app import kaynak_kesfi, liste_okuyucu, tob_envanter  # noqa: F401 — üçü de aynı işlevi kullanır
    assert yanit.birlestir("https://a.gov.tr/x/", "b.pdf") == "https://a.gov.tr/x/b.pdf"
    assert [yanit.birlestir("https://a.gov.tr/", h) for h in ("//[x", "http://a:kapi/")] == ["", ""]
    sayfa = "<a href='//[x'>bozuk</a><a href='http://a:kapi/'>bozuk</a><a href='/rapor.pdf'>Rapor</a>"
    assert tob_envanter.baglantilar(sayfa, "https://adana.tarimorman.gov.tr/") == [("https://adana.tarimorman.gov.tr/rapor.pdf", "Rapor")]
