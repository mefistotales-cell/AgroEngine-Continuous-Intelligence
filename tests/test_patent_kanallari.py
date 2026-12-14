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
    for k in cfg["kanallar"]:
        if k.get("anahtar_dosyasi"):  # anahtar isteyen kanallar lisans doğrulanıp anahtar konana kadar kapalı
            assert not pk.acik_mi(k, lambda y: True)[0], k["ad"]
        elif pk.acik_mi(k)[0]:  # açık kanal yalnız anahtarsız, lisansı doğrulanmış ve kararı yazılı olabilir
            assert k["lisans_dogrulandi"] and "Editör kararı" in k["not"] and k["bicim"] == "epo_acik"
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


# ---------- sunucu istemcisi (sahte ağ; gerçek anahtar yok) ----------
from datetime import datetime, timezone  # noqa: E402
import urllib.error  # noqa: E402

SIMDI = datetime(2026, 12, 14, tzinfo=timezone.utc)
SORGU = {"ipc_siniflari": ["A01B", "C05"], "son_gun": 30, "kanal_basina_en_cok": 50}
EPO_KANAL = {**KANAL, "bicim": "epo_ops", "api_adresi": "https://ops.example.org/3.2/rest-services"}


class Ag:
    def __init__(self, *yanitlar):
        self.yanitlar, self.istekler = list(yanitlar), []

    def __call__(self, req, timeout=60):
        self.istekler.append(req)
        y = self.yanitlar.pop(0)
        if isinstance(y, Exception):
            raise y
        return 200, {}, json.dumps(y).encode()


def test_epo_istemcisi_jeton_alir_ve_cql_ile_arar():
    ag = Ag({"access_token": "JETON123"}, EPO)
    veri = pk.sorgula(EPO_KANAL, SORGU, simdi=SIMDI, ac=ag, anahtar="kimlik:gizli")
    assert pk.kayitlara_cevir("epo_ops", veri)[0][0]["publication_number"] == "EP4000002A1"
    jeton, arama = ag.istekler
    assert jeton.full_url == "https://ops.example.org/3.2/auth/accesstoken" and jeton.get_method() == "POST"
    assert jeton.get_header("Authorization").startswith("Basic ")
    assert arama.get_header("Authorization") == "Bearer JETON123"
    q = pk.urllib.parse.parse_qs(pk.urllib.parse.urlsplit(arama.full_url).query)
    assert q["q"] == ['(ic=A01B or ic=C05) and pd within "20261114 20261214"'] and q["Range"] == ["1-50"]


def test_lens_istemcisi_post_govdesi():
    ag = Ag(LENS)
    veri = pk.sorgula(KANAL, SORGU, simdi=SIMDI, ac=ag, anahtar="BELIRTEC")
    req = ag.istekler[0]
    govde = json.loads(req.data)
    assert req.get_method() == "POST" and req.get_header("Authorization") == "Bearer BELIRTEC"
    assert govde["size"] == 50 and govde["query"]["bool"]["must"][1]["range"]["date_published"] == {"gte": "2026-11-14", "lte": "2026-12-14"}
    assert "A01B* OR C05*" in govde["query"]["bool"]["must"][0]["query_string"]["query"]
    assert len(pk.kayitlara_cevir("lens", veri)[0]) == 2


def test_hata_metninde_anahtar_ve_jeton_yok_429_yeniden_denenmez(tmp_path):
    from email.message import Message
    baslik = Message()
    baslik["Retry-After"] = "3600"
    h429 = urllib.error.HTTPError("https://api.example.org", 429, "Too Many", baslik, None)
    ag = Ag(h429)
    with pytest.raises(pk.KanalHatasi) as e:
        pk.sorgula(KANAL, SORGU, simdi=SIMDI, ac=ag, anahtar="GIZLI-BELIRTEC")
    assert "Retry-After 3600" in str(e.value) and len(ag.istekler) == 1
    ag = Ag({"access_token": "JETON-XYZ"}, ValueError("bozuk yanıt JETON-XYZ kimlik:gizli"))
    with pytest.raises(pk.KanalHatasi) as e:
        pk.sorgula(EPO_KANAL, SORGU, simdi=SIMDI, ac=ag, anahtar="kimlik:gizli")
    assert "JETON-XYZ" not in str(e.value) and "gizli" not in str(e.value)
    cfg = {"kanallar": [KANAL], "sorgu": SORGU}  # rapora da yalnız temiz metin girer
    r = pk.calistir(tmp_path, cfg=cfg, anahtar_var=lambda y: True,
                    sorgula=lambda k, s: pk.sorgula(k, s, simdi=SIMDI, ac=Ag(ValueError("x GIZLI")), anahtar="GIZLI"))
    assert "GIZLI" not in (tmp_path / pk.DOSYA).read_text() and r["kanallar"][0]["hata"]


def test_robots_api_adresini_yasaklarsa_istek_yok_ve_epo_anahtar_bicimi():
    ag = Ag()
    with pytest.raises(pk.KanalHatasi, match="robots"):
        pk.sorgula(KANAL, SORGU, simdi=SIMDI, ac=ag, anahtar="B", robots_fetch=lambda u: (b"User-agent: *\nDisallow: /\n", u))
    with pytest.raises(pk.KanalHatasi, match="istemci_kimligi"):
        pk.sorgula(EPO_KANAL, SORGU, simdi=SIMDI, ac=ag, anahtar="tekparca")
    assert ag.istekler == []


def test_main_istemciyi_baglar_ama_depodaki_kapali_kanallar_sorgulanmaz(tmp_path, monkeypatch):
    sorgulanan = []

    def sahte(kanal, sorgu, **k):
        if kanal["bicim"] != "epo_acik":
            pytest.fail("kapalı kanal sorgulandı: " + kanal["ad"])
        sorgulanan.append(kanal["ad"])
        return {"kayitlar": []}
    monkeypatch.setattr(pk, "sorgula", sahte)
    monkeypatch.setattr(pk, "kosul_olc", lambda url, **k: {"durum": "olculmedi"})
    import app.source_intake as si
    monkeypatch.setattr(si, "fetch_robots", lambda u: (b"", u))
    assert pk.main([str(tmp_path)]) == 0
    r = json.loads((tmp_path / pk.DOSYA).read_text())
    assert [k["ad"] for k in r["kanallar"] if k["acik"]] == sorgulanan and len(sorgulanan) == 1
    assert sum(not k["acik"] for k in r["kanallar"]) == 4 and r["kayitlar"] == []


# ---------- EPO açık kanal (anahtarsız): SPARQL + yayın sunucusu (sahte ağ) ----------
BELGE_XML = ('<?xml version="1.0"?><ep-patent-document date-publ="20261202" kind="B1"><SDOBI><B500>'
             '<classification-ipcr><text>A01K   5/00        20060101AFI</text></classification-ipcr>'
             '<classification-ipcr><text>B01F  27/00        20220101ALI</text></classification-ipcr>'
             '<B540><B541>de</B541><B542>FUTTERMISCHWAGEN</B542><B541>en</B541><B542>FEED MIXING WAGON</B542></B540>'
             '</B500><B700><B730><B731><snm>Strautmann &amp; Söhne</snm></B731></B730></B700></SDOBI>'
             '<claims lang="de"><claim><claim-text>Futtermischwagen mit Rädern</claim-text></claim></claims>'
             '<claims lang="en"><claim><claim-text>A feed mixing wagon comprising wheels.</claim-text></claim></claims>'
             '</ep-patent-document>')
SPARQL_YANIT = {"results": {"bindings": [{"no": {"value": "4666850"}, "tur": {"value": f"{pk._P}publicationKind_B1"},
                                           "aile": {"value": "http://data.epo.org/linked-data/data/simple-family/123"},
                                           "cpc": {"value": "A01K5-004 B01F27-00"}}]}}


def test_cpc_kodu_ve_carsambalar():
    assert pk.cpc_kodu("A01K5-004") == "A01K 5/004" and pk.cpc_kodu("bozuk") is None
    assert [d.isoformat() for d in pk.carsambalar(SIMDI, 14)] == ["2026-12-09", "2026-12-02"]


def test_epo_belge_ozeti_ingilizce_baslik_ve_istem_html_kodu_cozulur():
    oz = pk.epo_belge_ozeti(BELGE_XML.encode())
    assert oz["title"] == "FEED MIXING WAGON" and oz["ilk_istem"] == "A feed mixing wagon comprising wheels."
    assert oz["applicants"] == ["Strautmann & Söhne"] and oz["ipc"] == ["A01K", "B01F"]
    assert oz["publication_date"] == "2026-12-02"


def test_epo_acik_kanal_bulur_okur_kayda_cevirir():
    class Ag:
        def __init__(self):
            self.istekler = []

        def __call__(self, req, timeout=60):
            self.istekler.append(req.full_url)
            if "/linked-data/query" in req.full_url:
                return 200, {}, json.dumps(SPARQL_YANIT).encode()
            return 200, {}, BELGE_XML.encode()
    ag = Ag()
    veri = pk.epo_acik_topla({**SORGU, "kanal_basina_en_cok": 1}, SIMDI, ag, {"User-Agent": pk.AGENT}, uyku=lambda s: None)
    assert veri["bulunan"] == 1 and ag.istekler[-1].endswith("/patents/EP4666850NWB1/document.xml")
    q = pk.urllib.parse.parse_qs(pk.urllib.parse.urlsplit(ag.istekler[0]).query)["query"][0]
    assert '"2026-12-09"' in q and "def/cpc/A01B" in q and "def/cpc/C05" in q
    kayit, gecersiz = pk.kayitlara_cevir("epo_acik", veri)
    k = kayit[0]
    assert gecersiz == 0 and k["publication_number"] == "EP4666850B1" and k["patent_family"] == "123"
    assert k["legal_status"] == "tescil" and k["tarimla_ilgili"] is True and "A01K" in k["ipc_cpc"]
    assert k["source"].startswith("https://data.epo.org/publication-server/") and k["ihlal_onerisi"] == "üretilmez"


def test_epo_acik_robots_yasaklarsa_istek_yok():
    ag = Ag()
    with pytest.raises(pk.KanalHatasi, match="robots"):
        pk.epo_acik_topla(SORGU, SIMDI, ag, {}, robots_fetch=lambda u: (b"User-agent: *\nDisallow: /\n", u), uyku=lambda s: None)
    assert ag.istekler == []
