"""TAGEM/TOB alternatif resmî portal taraması (sp.gov.tr, 2014–2025) ve 2023 doğrulama testleri."""

from __future__ import annotations

import json
import re
from pathlib import Path

import jsonschema

from scripts import tagem_idare_faaliyet as mod

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports/tagem-faaliyet-raporlari"
REPORT_JSON = REPORT_DIR / "TAGEM_IDARE_FAALIYET_2014_2025.json"
REPORT_MD = REPORT_DIR / "ALTERNATIF_TARAMA_2014_2025.md"


def test_sp_gov_tr_global_sources_ve_tob_kurumlari_sema_uyumlu():
    sources = json.loads((ROOT / "config/global_sources.json").read_text(encoding="utf-8"))
    gs_schema = json.loads((ROOT / "config/schemas/global_sources.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(sources, gs_schema)

    sp_entries = [s for s in sources if "sp.gov.tr" in (s.get("feed_url") or "")]
    assert len(sp_entries) == 1
    sp = sp_entries[0]
    assert sp["enabled"] is True
    assert sp["status"] == "ok"
    assert sp["discovery_method"] == "rss"
    assert sp["filter"] == "agri_only"
    assert sp["feed_url"] == "https://www.sp.gov.tr/faaliyet_raporu/feed/"

    tob = json.loads((ROOT / "config/tob_kurumlari.json").read_text(encoding="utf-8"))
    tob_schema = json.loads((ROOT / "config/schemas/tob_kurumlari.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(tob, tob_schema)

    by_id = {k["id"]: k for k in tob["kurumlar"]}
    assert "sp-gov-tr-tob" in by_id
    assert by_id["sp-gov-tr-tob"]["bilinen_erisim"] == "liste_okunabilir"


def test_rapor_json_ve_md_butunlugu():
    assert REPORT_JSON.exists()
    assert REPORT_MD.exists()
    # Depoda ham PDF/DOCX tutulmaz
    ham_dosyalar = [p for p in REPORT_DIR.iterdir() if p.suffix.lower() in {".pdf", ".docx"}]
    assert ham_dosyalar == []

    data = json.loads(REPORT_JSON.read_text(encoding="utf-8"))
    assert data["publish_enabled"] is False

    belgeler = data["belgeler"]
    yillar = [b["yil"] for b in belgeler]
    assert yillar == list(range(2014, 2026))
    for b in belgeler:
        assert b["http_durum"] == 200
        assert re.fullmatch(r"[0-9a-f]{64}", b["sha256"])
        assert b["url"].startswith("https://www.sp.gov.tr/")
        assert b["tagem_sayfa_sayisi"] >= 10
        assert b["tagem_gecis_sayisi"] >= 15

    # 2023 doğrulama: 17/17 gösterge çözülmüş olmalı
    d23 = data["dogrulama_2023"]
    assert len(d23) == 17
    assert all(row["idare_2023_dogrulanan"] is not None for row in d23)
    by_kod = {row["kod"]: row for row in d23}
    pg114 = by_kod["1.1.4"]
    assert pg114["durum"] == "duzeltildi_idare_2023"
    assert pg114["idare_2023_dogrulanan"]["hedef_B"] == 454
    assert pg114["idare_2023_dogrulanan"]["gerceklesme_C"] == 472
    assert pg114["idare_2023_dogrulanan"]["sayfa"] == 278

    # Sıfır e-posta/PII kontrolü
    ham_metin = REPORT_JSON.read_text(encoding="utf-8") + REPORT_MD.read_text(encoding="utf-8")
    assert not mod.EMAIL_RE.search(ham_metin)


def test_yardimci_fonksiyonlar():
    assert mod.sayi_coz("104,7") == 104.7
    assert mod.sayi_coz("472") == 472
    assert mod.sayi_coz("1.234,5") == 1234.5
    assert "[e-posta-maskelendi]" in mod.metin_temizle("iletisim ornek@tarim.gov.tr metin")

    ornek_sayfa = "PG 1.1.4 Bitkisel üretim için           20              68                454                472            104,7"
    cozulen = mod.pg_satiri_coz([ornek_sayfa], "1.1.4")
    assert cozulen == {
        "sayfa": 1,
        "hedefe_etki_yuzde": 20,
        "baslangic_A": 68,
        "hedef_B": 454,
        "gerceklesme_C": 472,
        "performans_yuzde": 104.7,
    }
