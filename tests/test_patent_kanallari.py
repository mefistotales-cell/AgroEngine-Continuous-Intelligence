"""Patent kanalları: lisans kapısı, ayrıştırıcılar (sentetik yanıt), kapalı kanalda yalnız koşul sayfası ölçümü."""
import json

import pytest

from app import patent_kanallari as pk

KANAL = {"ad": "X", "bicim": "lens", "api_adresi": "https://api.example.org", "anahtar_dosyasi": "/etc/agroengine/x",
         "etkin": True, "lisans_dogrulandi": True, "kosullar_adresi": "https://example.org/terms"}

LENS = {"data": [
    {"lens_id": "001-002", "date_published": "2026-11-20",
     "biblio": {"publication_reference": {"jurisdiction": "EP", "doc_number": "4000001", "kind": "A1"},
                "invention_title": [{"text": "Robotic weeding device for crop rows", "lang": "en"}],
                "classifications_ipcr": {"classifications": [{"symbol": "A01B39/18"}, {"symbol": "B25J 11/00"}]},
                "parties": {"applicants": [{"extracted_name": {"value": "Örnek Tarım AŞ"}}]}},
     "families": {"simple_family": {"id": 555}}, "legal_status": {"patent_status": "PENDING"}},
    {"lens_id": "001-003", "date_published": "2026-11-21",
     "biblio": {"publication_reference": {"jurisdiction": "US", "doc_number": "2026000001", "kind": "A1"},
                "invention_title": [{"text": "Robotic weeding device", "lang": "en"}],
                "classifications_ipcr": {"classifications": [{"symbol": "A01B39/18"}]}},
     "families": {"simple_family": {"id": 555}}, "legal_status": {"patent_status": "ACTIVE"}},
    {"lens_id": "bozuk", "biblio": {}}]}

EPO = {"ops:world-patent-data": {"ops:biblio-search": {"ops:search-result": {"exchange-documents": [
    {"exchange-document": {"@country": "EP", "@doc-number": "4000002", "@kind": "A1", "@family-id": "777",
                           "bibliographic-data": {
                               "publication-reference": {"document-id": [{"@document-id-type": "docdb", "date": {"$": "20261115"}}]},
                               "invention-title": [{"@lang": "en", "$": "Feed composition for dairy cattle"}],
                               "classifications-ipcr": {"classification-ipcr": [{"text": {"$": "A23K  50/10        A I"}}]},
                               "parties": {"applicants": {"applicant": [
                                   {"@data-format": "epodoc", "applicant-name": {"name": {"$": "FEEDCO"}}},
                                   {"@data-format": "original", "applicant-name": {"name": {"$": "FeedCo GmbH"}}}]}}}}}]}}}}


def test_kapi_uc_kosul_birlikte():
    var = lambda yol: True  # noqa: E731
    assert pk.acik_mi(KANAL, var) == (True, "")
    assert "etkin" in pk.acik_mi({**KANAL, "etkin": False}, var)[1]
    assert "koşulları" in pk.acik_mi({**KANAL, "lisans_dogrulandi": False}, var)[1]
    assert "anahtar" in pk.acik_mi(KANAL, lambda yol: False)[1]
    assert "ayrıştırıcı" in pk.acik_mi({**KANAL, "bicim": None}, var)[1]


def test_depodaki_tum_kanallar_kapali_ve_kuresel_listede():
    cfg = pk.yukle()
    assert all(not pk.acik_mi(k, lambda y: True)[0] for k in cfg["kanallar"])  # lisans doğrulanana kadar
    adlar = {s["ad"] for s in json.loads((pk.ROOT / "config/kuresel_1000.json").read_text())["kaynaklar"]}
    assert {k["kuresel_ad"] for k in cfg["kanallar"]} <= adlar  # kanal kayıtlı kaynaktır, yeni liste açılmaz


def test_lens_ayristirici_aile_tekillestirir():
    kayit, gecersiz = pk.kayitlara_cevir("lens", LENS)
    assert gecersiz == 0 and len(kayit) == 2  # bozuk satır ayrıştırıcıda atlanır
    assert kayit[0]["publication_number"] == "EP4000001A1" and kayit[0]["legal_status"] == "başvuru"
    assert kayit[0]["tarimla_ilgili"] is True and kayit[0]["ihlal_onerisi"] == "üretilmez"
    assert kayit[0]["source"].startswith("https://www.lens.org/")
    s = pk.agtech_ip.aile_sayimi(kayit)
    assert s["aile"] == 1 and s["yayin"] == 2


def test_epo_ops_ayristirici():
    kayit, _ = pk.kayitlara_cevir("epo_ops", EPO)
    k = kayit[0]
    assert k["publication_number"] == "EP4000002A1" and k["patent_family"] == "777"
    assert k["publication_date"] == "2026-11-15" and k["applicants"] == ["FEEDCO"] and "A23K" in k["ipc_cpc"]


def test_kapali_kanalda_yalniz_kosul_sayfasi_olculur(tmp_path):
    istek = []

    def get(url):
        istek.append(url)
        return 200, b"<html><title>Terms of use</title></html>"
    cfg = {"kanallar": [{**KANAL, "lisans_dogrulandi": False}], "sorgu": {"kanal_basina_en_cok": 5}}
    sorgu = pytest.fail  # kapalı kanalda API çağrılmaz
    r = pk.calistir(tmp_path, cfg=cfg, get=get, anahtar_var=lambda y: True, sorgula=sorgu)
    assert istek == ["https://example.org/terms"]
    assert r["kanallar"][0]["kosul_sayfasi"]["baslik"] == "Terms of use" and r["kayitlar"] == []
    assert json.loads((tmp_path / pk.DOSYA).read_text())["yayin"] is False


def test_acik_kanal_sorgulanir_ve_sinirlanir(tmp_path):
    cfg = {"kanallar": [KANAL], "sorgu": {"kanal_basina_en_cok": 1}}
    r = pk.calistir(tmp_path, cfg=cfg, anahtar_var=lambda y: True, sorgula=lambda k, s: LENS)
    assert r["kanallar"][0]["kayit"] == 1 and len(r["kayitlar"]) == 1
