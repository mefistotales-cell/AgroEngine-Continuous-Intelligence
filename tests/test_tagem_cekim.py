"""TAGEM sürekli veri/yayın çekimi, OpenAlex anahtar bağlama ve TOB/TAGEM PDF yol sertleştirme testleri."""
import json
import urllib.error
from pathlib import Path

import jsonschema
import pytest

from app import api_kanallari, source_intake, tob_envanter

ROOT = Path(__file__).resolve().parents[1]

EXPECTED_TAGEM_INSTITUTES = {
    "I4210105427",  # TAGEM
    "I4405262793",  # ZMMAE
    "I4405255127",  # SUMAE
    "I4405253952",  # KTAE
    "I4405272623",  # Atatürk Bahçe Kültürleri (Yalova)
    "I4405263252",  # Ege ETAE
    "I4405257798",  # Alata
    "I4405258191",  # DAGTEM
    "I4405259273",  # Koyunculuk
    "I4405290913",  # Bursa Gıda ve Yem Kontrol
}

EXPECTED_TAGEM_JOURNAL_ISSNS = {
    "1300-0225",  # Anadolu Ege TAE Dergisi
    "2687-2765",  # Tarım Ekonomisi Araştırmaları Dergisi (TEPGE)
    "1016-3573",  # Etlik Veteriner Mikrobiyoloji Dergisi
    "2148-8770",  # Meyve Bilimi (MAREM)
}

EXPECTED_NEW_TOB_INSTITUTES = {
    "tagem-bahridagdas",
    "tagem-gktaem",
    "tagem-gaptaem",
    "tagem-toprakgubre",
    "tagem-manisabagcilik",
    "tagem-datae",
    "tagem-tokatarastirma",
    "tagem-afistik",
    "tagem-incir",
    "tagem-aricilik",
}


def test_tagem_ve_enstituleri_global_sources_aktif_ve_sema_uyumlu():
    sources = json.loads((ROOT / "config/global_sources.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "config/schemas/global_sources.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(sources, schema)

    by_name = {s["name"]: s for s in sources}
    tagem = by_name["TAGEM"]
    assert tagem["enabled"] is True
    assert tagem["status"] == "ok"
    assert tagem["api"] == "openalex_kurum"
    assert tagem["openalex_kurum"] == "I4210105427"
    assert "/tagem" not in tagem["homepage"].lower()

    oa_ids = {s.get("openalex_kurum") for s in sources if s.get("api") == "openalex_kurum" and s.get("enabled")}
    assert EXPECTED_TAGEM_INSTITUTES <= oa_ids

    issns = {s.get("issn") for s in sources if s.get("api") == "openalex_dergi" and s.get("enabled")}
    assert EXPECTED_TAGEM_JOURNAL_ISSNS <= issns

    # Her eklenen TAGEM kaynağı geçerli API isteği üretebilmeli
    for s in sources:
        if s.get("openalex_kurum") in EXPECTED_TAGEM_INSTITUTES or s.get("issn") in EXPECTED_TAGEM_JOURNAL_ISSNS:
            url = api_kanallari.istek(s["api"], "2026-12-21", s)
            assert url.startswith("https://api.openalex.org/works?")


def test_tob_kurumlari_yeni_tagem_enstituleri_sema_ve_adres_uyumlu():
    data = json.loads((ROOT / "config/tob_kurumlari.json").read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "config/schemas/tob_kurumlari.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)

    by_id = {k["id"]: k for k in data["kurumlar"]}
    for kid in EXPECTED_NEW_TOB_INSTITUTES:
        assert kid in by_id
        k = by_id[kid]
        assert k["tur"] == "enstitu" and k["ust"] == "tagem"
        assert k["adresler"][0].startswith("https://arastirma.tarimorman.gov.tr/")
        assert k["bilinen_erisim"] == "olculmedi"


def test_source_candidates_tagem_404_adresi_kaldirildi():
    sc = json.loads((ROOT / "config/source_candidates.json").read_text(encoding="utf-8"))
    tagem = next(c for c in sc["candidates"] if c["name"] == "TAGEM")
    assert tagem["homepage"] == "https://www.tarimorman.gov.tr/TAGEM"


def test_read_api_openalex_anahtarini_istekte_ekler_ama_rapora_sizdirmaz(monkeypatch):
    monkeypatch.setenv("OPENALEX_API_KEY", "SUPER_SECRET_OA_KEY_123")
    monkeypatch.setenv("OPENALEX_MAILTO", "ops@example.invalid")
    seen_urls = []

    class FakeRP:
        reason = ""

        def can_fetch(self, agent, url):
            return True

    payload = json.dumps({
        "results": [{
            "id": "https://openalex.org/W99999",
            "doi": "https://doi.org/10.1234/tagem.2026.1",
            "display_name": "Çukurova buğday verim denemesi",
            "publication_date": "2026-12-18",
        }]
    }).encode("utf-8")

    def fake_fetch(url, hosts, accept=None, truncate=False):
        seen_urls.append(url)
        return payload, url

    monkeypatch.setattr(source_intake, "fetch", fake_fetch)
    from app import robots_gate
    monkeypatch.setattr(robots_gate, "rules_for", lambda url, fetcher: FakeRP())

    src = {
        "name": "TAGEM",
        "region": "Türkiye",
        "language": "tr",
        "homepage": "https://openalex.org/I4210105427",
        "topics": ["crops", "science"],
        "api": "openalex_kurum",
        "openalex_kurum": "I4210105427",
    }
    res = source_intake.read_api(src, "2026-12-21", {"openalex.org"})
    assert res["status"] == "ok"
    assert len(res["items"]) == 1
    assert "api_key=SUPER_SECRET_OA_KEY_123" in seen_urls[0]
    assert "SUPER_SECRET_OA_KEY_123" not in res["feed_url"]
    assert "ops@example.invalid" not in res["feed_url"]


def test_read_api_hata_mesajindan_openalex_anahtarini_temizler(monkeypatch):
    monkeypatch.setenv("OPENALEX_API_KEY", "SECRET_KEY_XYZ")

    class FakeRP:
        reason = ""

        def can_fetch(self, agent, url):
            return True

    def failing_fetch(url, hosts, accept=None, truncate=False):
        raise urllib.error.HTTPError(url, 429, "Too Many Requests (api_key=SECRET_KEY_XYZ)", {}, None)

    monkeypatch.setattr(source_intake, "fetch", failing_fetch)
    from app import robots_gate
    monkeypatch.setattr(robots_gate, "rules_for", lambda url, fetcher: FakeRP())

    src = {
        "name": "TAGEM",
        "region": "Türkiye",
        "language": "tr",
        "homepage": "https://openalex.org/I4210105427",
        "topics": ["crops", "science"],
        "api": "openalex_kurum",
        "openalex_kurum": "I4210105427",
    }
    with pytest.raises(urllib.error.HTTPError) as exc:
        source_intake.read_api(src, "2026-12-21", {"openalex.org"})
    assert exc.value.code == 429
    assert "SECRET_KEY_XYZ" not in str(exc.value)
    assert "SECRET_KEY_XYZ" not in str(exc.value.url)


def test_tob_envanter_turkce_pdf_yolu_yuzde_kodlar_ve_cift_kodlamaz():
    raw = "https://www.tarimorman.gov.tr/TAGEM/Belgeler/Faaliyet Raporları/2024 Yılı Raporu.pdf"
    fixed = tob_envanter.adres_duzelt(raw)
    assert fixed == "https://www.tarimorman.gov.tr/TAGEM/Belgeler/Faaliyet%20Raporlar%C4%B1/2024%20Y%C4%B1l%C4%B1%20Raporu.pdf"
    assert tob_envanter.adres_duzelt(fixed) == fixed  # çift kodlama yok


def test_tob_envanter_belge_mi_kucuk_harf_ve_klasor_elemesi():
    uz = {"pdf", "xlsx", "csv"}
    assert tob_envanter.belge_mi("https://arastirma.tarimorman.gov.tr/tepge/belgeler/rapor", uz) == "belge"
    assert tob_envanter.belge_mi("https://cdniys.tarimorman.gov.tr/api/file/123", uz) == "belge"
    assert tob_envanter.belge_mi("https://arastirma.tarimorman.gov.tr/tepge/Belgeler/", uz) is None
    assert tob_envanter.belge_mi("https://arastirma.tarimorman.gov.tr/tepge/Belgeler/Yayinlar/", uz) is None
