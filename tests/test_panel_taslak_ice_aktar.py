"""Panel: Editör Çalışma Alanı "Taslak İçe Aktar (.json / .md)" (ön yüz, 21 Aralık 2026).

İçe aktarma yalnız app/dashboard.html içindedir; API/RBAC uçları ve rol kuralları değişmez.
Ayrıştırıcı (parseDraftImport) node ile gerçekten çalıştırılır; node yoksa bu testler atlanır.
Gerçek taslak dosyaları depoda tutulmaz (kişisel yol içerir); yapıları sentetik örneklerle sınanır.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "app" / "dashboard.html").read_text(encoding="utf-8")
NODE = shutil.which("node")


def _import_block() -> str:
    js = HTML.split("<script>", 1)[1].split("</script>", 1)[0]
    start = js.index("const DRAFT_IMPORT_MAX_BYTES")
    end = js.index("function setImportStatus")
    return js[start:end]


def run_parser(cases: list[dict]) -> list[dict]:
    if not NODE:
        pytest.skip("node yok")
    kod = (
        _import_block()
        + "\nconst cases = "
        + json.dumps(cases, ensure_ascii=False)
        + ";\nconst out = cases.map(c => { try { return { ok: true, r: parseDraftImport(c.text, c.name || '') }; }"
        " catch (e) { return { ok: false, error: e.message }; } });\nconsole.log(JSON.stringify(out));"
    )
    betik = Path(tempfile.mkdtemp(prefix="zey99-")) / "parser_test.js"  # büyük girdiler argv sınırını aşmasın diye dosyadan
    betik.write_text(kod, encoding="utf-8")
    proc = subprocess.run([NODE, str(betik)], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


YEM_MD = """# Dünyada yem Ar-Ge'si ve rasyon çalışmaları: Türkiye nerede duruyor?

**Spot:** Türkiye 2025'te örnek karma yem üretti. Yem ham maddesi değişkenliği sahada belgelendi.

---

## Masadaki tablo

Yem maliyeti ve rasyon örnek paragrafı.

4. **Çukurova yerel rasyon denemeleri:** Çukurova için güncel rasyon denemesi örnek satırı.

## Kaynakça

| DEN-1 | https://doi.org/10.1234/ornek.1 |
"""

SULAMA_MD = """# Tarlaya Giden Suyu Ölçmeden Kuraklığa Hazırlanamayız: Sulama ve Kuraklık

**Spot:** Sulama denemeleri su tasarrufu gösteriyor.

---

## Ana Metin

Dünya literatürüyle yapılan karşılaştırma Çukurova kelimesini de geçiren uzun bir giriş satırıdır burada.

**Çukurova (Tarsus-Adana / Seyhan-Ceyhan Havzası):** Debimetre ve esnek dağıtım saati önerisi örnek paragrafı.

| **1. Pilot** | Çukurova | tablo satırı uzun olsun diye ek kelimeler |

## Kaynakça

| DEN-007 | https://dergipark.org.tr/en/download/article-file/264121 |
"""


def yem_json(**over) -> str:
    payload = {
        "title": "Dünyada yem Ar-Ge'si ve rasyon çalışmaları: Türkiye nerede duruyor?",
        "country": "Türkiye",
        "source_org": "AgroEngine arşivi (FAOSTAT, YEMBİRLİĞİ)",
        "source_url": "https://doi.org/10.34108/eujhs.460877",
        "published_date": "2026-12-21",
        "category": "hayvancılık",
        "screen": "research",
        "source_verification": "bekliyor",
        "status": "taslak",
        "summary": "Spot: örnek\n\n---\n\n" + YEM_MD,
        "tr_cukurova_eval": "Çukurova özelinde güncel hayvan besleme denemesi eksik.",
        "source_verification_note": "İç denetim: PASS.",
        "note": "Taslak içe aktarıldı (publish_enabled=false; dış yayın yok)",
    }
    payload.update(over.pop("payload", {}))
    meta = {
        "hedef_uc": "POST /api/rbac/contents",
        "panel_sekmesi": "Editör Çalışma Alanı",
        "kaynak_sha256": "0" * 64,
        "publish_enabled": False,
        "kaynak_url_sayisi": 35,
    }
    meta.update(over.pop("meta", {}))
    return json.dumps({"_meta": meta, "payload": payload}, ensure_ascii=False, indent=2)


def sulama_json() -> str:
    return json.dumps(
        {
            "_meta": {"hedef_uc": "POST /api/rbac/contents", "publish_enabled": False},
            "payload": {
                "title": "Tarlaya Giden Suyu Ölçmeden Kuraklığa Hazırlanamayız: Sulama ve Kuraklık",
                "country": "Türkiye",
                "source_org": "AgroEngine arşivi",
                "source_url": "https://dergipark.org.tr/en/download/article-file/264121",
                "published_date": "2026-12-21",
                "category": "sulama",
                "screen": "research",
                "source_verification": "bekliyor",
                "status": "taslak",
                "summary": "Spot: örnek\n\n---\n\n" + SULAMA_MD,
                "tr_cukurova_eval": "**Çukurova (Tarsus-Adana / Seyhan-Ceyhan Havzası):** örnek.",
                "source_verification_note": "İç denetim: PASS.",
                "note": "Taslak içe aktarıldı (publish_enabled=false; dış yayın yok)",
            },
        },
        ensure_ascii=False,
        indent=2,
    )


def test_import_ui_present_in_editor_workspace():
    section = HTML.split('id="tab-editor-workspace"', 1)[1].split("</section>", 1)[0]
    assert 'id="draft-import-box"' in section
    assert "Taslak İçe Aktar (.json / .md)" in section
    assert re.search(r'id="ed-import-file"[^>]*accept="[^"]*\.json[^"]*\.md', section)
    assert 'id="ed-import-text"' in section
    assert 'id="ed-import-save"' in section
    assert 'id="ed-verification-note"' in section
    # Kutu formdan önce gelir
    assert section.index('id="draft-import-box"') < section.index('id="editor-form"')


def test_import_is_frontend_only_and_uses_existing_session_flow():
    block = HTML.split("$('ed-import-save').onclick", 1)[1].split("$('ed-import-clear')", 1)[0]
    assert "api('/api/rbac/contents', 'POST', payload)" in block
    assert "status: 'taslak'" in block
    assert "/publish" not in block
    # Durum metni yalnız textContent ile yazılır (XSS yok)
    status_fn = HTML.split("function setImportStatus", 1)[1].split("\n}", 1)[0]
    assert "textContent" in status_fn and "innerHTML" not in status_fn
    assert "innerHTML" not in _import_block()
    assert "insertAdjacentHTML" not in _import_block()


def test_json_import_matches_panel_draft_schema():
    yem, sulama = run_parser(
        [{"text": yem_json(), "name": "yem-arge-panel-taslak.json"}, {"text": sulama_json(), "name": "01-sulama-kuraklik-panel-taslak.json"}]
    )
    assert yem["ok"] and sulama["ok"]
    f = yem["r"]["fields"]
    assert yem["r"]["format"] == "json" and yem["r"]["ignoredKeys"] == []
    assert f["title"].startswith("Dünyada yem Ar-Ge")
    assert f["category"] == "hayvancılık" and f["screen"] == "research"
    assert f["source_verification"] == "bekliyor"
    assert f["source_url"] == "https://doi.org/10.34108/eujhs.460877"
    assert f["published_date"] == "2026-12-21"
    assert f["source_verification_note"] == "İç denetim: PASS."
    assert "publish_enabled=false" in f["note"]
    g = sulama["r"]["fields"]
    assert g["category"] == "sulama" and g["screen"] == "research"
    assert g["source_url"].startswith("https://dergipark.org.tr/")
    assert g["tr_cukurova_eval"].startswith("**Çukurova (Tarsus-Adana")


def test_markdown_import_for_feed_and_irrigation_drafts():
    yem, sulama = run_parser(
        [{"text": YEM_MD, "name": "yem-arge-rasyon-taslak.md"}, {"text": SULAMA_MD, "name": "01-sulama-kuraklik-taslak.md"}]
    )
    assert yem["ok"] and sulama["ok"]
    f = yem["r"]["fields"]
    assert yem["r"]["format"] == "markdown"
    assert f["title"] == "Dünyada yem Ar-Ge'si ve rasyon çalışmaları: Türkiye nerede duruyor?"
    assert f["summary"].startswith("Spot: Türkiye 2025'te")
    assert YEM_MD.strip() in f["summary"]
    assert f["country"] == "Türkiye" and f["category"] == "hayvancılık"
    assert f["source_url"] == "https://doi.org/10.1234/ornek.1"
    assert f["screen"] == "research" and f["source_verification"] == "bekliyor"
    assert f["tr_cukurova_eval"].startswith("4. **Çukurova yerel rasyon denemeleri:**")
    g = sulama["r"]["fields"]
    assert g["title"].startswith("Tarlaya Giden Suyu")
    assert g["category"] == "sulama"
    # Tablo satırı değil, Çukurova başlıklı paragraf seçilir
    assert g["tr_cukurova_eval"].startswith("**Çukurova (Tarsus-Adana")
    assert g["published_date"] == ""


def test_pasted_json_without_filename_is_detected():
    (res,) = run_parser([{"text": "\ufeff  " + yem_json(), "name": ""}])
    assert res["ok"] and res["r"]["format"] == "json"


def test_publish_enabled_true_and_non_draft_status_rejected():
    a, b, c = run_parser(
        [
            {"text": yem_json(meta={"publish_enabled": True}), "name": "a.json"},
            {"text": yem_json(payload={"publish_enabled": True}), "name": "b.json"},
            {"text": yem_json(payload={"status": "yayimlandi"}), "name": "c.json"},
        ]
    )
    assert not a["ok"] and "publish_enabled" in a["error"]
    assert not b["ok"] and "publish_enabled" in b["error"]
    assert not c["ok"] and "taslak" in c["error"]


def test_size_limit_and_invalid_inputs():
    big = json.dumps({"title": "x", "summary": "a" * (512 * 1024 + 10)})
    a, b, c, d = run_parser(
        [
            {"text": big, "name": "big.json"},
            {"text": "{bozuk json", "name": "bozuk.json"},
            {"text": "[1, 2]", "name": "liste.json"},
            {"text": "   ", "name": ""},
        ]
    )
    assert not a["ok"] and "512 KB" in a["error"]
    assert not b["ok"] and "JSON" in b["error"]
    assert not c["ok"]
    assert not d["ok"]


def test_unknown_fields_dropped_and_unsafe_urls_rejected():
    payload = json.loads(yem_json())
    payload["payload"]["role"] = "yonetici"
    payload["payload"]["editor"] = "baskasi"
    payload["payload"]["id"] = "cnt_zorla"
    (res,) = run_parser([{"text": json.dumps(payload, ensure_ascii=False), "name": "x.json"}])
    assert res["ok"]
    assert sorted(res["r"]["ignoredKeys"]) == ["editor", "id", "role"]
    assert "role" not in res["r"]["fields"] and "id" not in res["r"]["fields"]
    for bad in ("javascript:alert(1)", "data:text/html,<script>alert(1)</script>", "file:///etc/passwd"):
        (r,) = run_parser([{"text": yem_json(payload={"source_url": bad}), "name": "u.json"}])
        assert not r["ok"], bad


def test_xss_payload_kept_as_plain_text_and_fields_bounded():
    xss = "<img src=x onerror=alert(1)><script>alert(2)</script>"
    (res,) = run_parser(
        [{"text": yem_json(payload={"title": xss + "T" * 400, "summary": xss, "screen": "<b>", "source_verification": "dogrulandi<script>"}), "name": "xss.json"}]
    )
    assert res["ok"]
    f = res["r"]["fields"]
    # Metin olduğu gibi (kaçış gerekmeden) form value/textContent'e yazılır; uzunluk sınırlanır
    assert f["summary"] == xss
    assert len(f["title"]) <= 300
    assert f["screen"] == "research"
    assert f["source_verification"] == "bekliyor"
    apply_fn = HTML.split("function applyImportedDraft", 1)[1].split("\n}", 1)[0]
    assert ".value = " in apply_fn and "innerHTML" not in apply_fn

GERCEK_DOSYALAR = Path("/workspace/tarim-yazi-masasi")


@pytest.mark.skipif(not (GERCEK_DOSYALAR / "yem-arge-panel-taslak.json").is_file(), reason="yerel taslak dosyaları yok (CI)")
def test_real_local_drafts_import_cleanly():
    adlar = [
        "yem-arge-panel-taslak.json",
        "yem-arge-rasyon-taslak.md",
        "01-sulama-kuraklik-panel-taslak.json",
        "01-sulama-kuraklik-taslak.md",
    ]
    if not all((GERCEK_DOSYALAR / a).is_file() for a in adlar):
        pytest.skip("yerel taslak dosyalarının tümü yok")
    sonuc = run_parser([{"text": (GERCEK_DOSYALAR / a).read_text(encoding="utf-8"), "name": a} for a in adlar])
    for ad, res in zip(adlar, sonuc, strict=True):
        assert res["ok"], (ad, res.get("error"))
        f = res["r"]["fields"]
        assert f["title"] and f["summary"] and f["screen"] == "research"
        assert f["source_verification"] == "bekliyor"
        assert f["source_url"].startswith("https://")
        assert res["r"]["ignoredKeys"] == []
    assert sonuc[0]["r"]["fields"]["title"] == sonuc[1]["r"]["fields"]["title"]
    assert sonuc[2]["r"]["fields"]["title"] == sonuc[3]["r"]["fields"]["title"]
    assert sonuc[2]["r"]["fields"]["summary"] == sonuc[3]["r"]["fields"]["summary"]
