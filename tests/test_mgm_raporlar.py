"""MGM rapor arşivi: SHA-256 ve mükerrerlik, sayfa referansı, resmî ölçüm ile model türevinin ayrı tutulması."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = ROOT / "datasets" / "iklim"
MAN = json.loads((K / "mgm_raporlar" / "manifest.json").read_text(encoding="utf-8"))
RESMI = list(csv.DictReader(open(K / "mgm_resmi_yagis.csv", encoding="utf-8")))
KARSI = list(csv.DictReader(open(K / "mgm_chirps_karsilastirma.csv", encoding="utf-8")))


def test_manifest_hashes_match_files_and_no_duplicates():
    pdfs = sorted(p.name for p in (K / "mgm_raporlar").glob("*.pdf"))
    assert pdfs == sorted(r["dosya"] for r in MAN["raporlar"])
    shas = [r["sha256"] for r in MAN["raporlar"]]
    assert len(shas) == len(set(shas))
    for r in MAN["raporlar"]:
        b = (K / "mgm_raporlar" / r["dosya"]).read_bytes()
        assert hashlib.sha256(b).hexdigest() == r["sha256"] and len(b) == r["bayt"]


def test_size_within_repository_limit():
    toplam = sum(r["bayt"] for r in MAN["raporlar"])
    assert max(r["bayt"] for r in MAN["raporlar"]) < 25_000_000 and toplam < 90_000_000


def test_every_official_value_has_report_page_and_quote():
    sha = {r["dosya"]: r for r in MAN["raporlar"]}
    ids = [r["kayit_id"] for r in RESMI]
    assert len(ids) == len(set(ids))  # aynı değer iki rapordan geldiyse tek kayıt (ilk rapor) tutulur
    for r in RESMI:
        assert r["rapor"] in sha and r["rapor_sha256"] == sha[r["rapor"]]["sha256"]
        assert 1 <= int(r["sayfa"]) <= sha[r["rapor"]]["sayfa_sayisi"]
        assert r["birim"] == "mm" and r["alinti"] and r["kaynak_turu"] == "resmi_istasyon_alansal"
    t = {r["donem"]: float(r["deger"]) for r in RESMI if r["olcu"] == "yillik_alansal_yagis" and r["alan"] == "Türkiye"}
    assert t["2025"] == 414.9 and t["2018"] == 658.7 and "2020" not in t  # 2020 raporu verilmedi: değer yazılmadı


def test_official_and_model_kept_apart():
    assert all(r["chirps_kaynak_turu"] == "model_uydu_turevi" for r in KARSI)
    eksik = [r for r in KARSI if r["mgm_mm"] == ""]
    assert {r["yil"] for r in eksik} == {"2020", "2021", "2022"} and all(r["mgm_durum"].startswith("pdf_verilmedi") for r in eksik)
    r25 = next(r for r in KARSI if r["yil"] == "2025")
    assert float(r25["chirps_alan_agirlikli_mm"]) == 424.0 and float(r25["chirps_agirliksiz_il_ortalamasi_mm"]) == 461.1


def test_engine_validation_matches_files():
    from app import iklim_gostergeler as g
    d = g.resmi_dogrulama()
    assert d["chirps_normal_mm"] == 653.3
    r = {x["yil"]: x for x in d["satirlar"]}
    assert r[2025]["mgm_mm"] == 414.9 and r[2025]["fark_yuzde"] == 2.2 and r[2021]["mgm_mm"] is None


def test_editor_decision_versioned():
    c = json.loads((ROOT / "config" / "iklim_ham_veri.json").read_text(encoding="utf-8"))["kaynaklar"]["mgm"]
    assert c["rapor_pdf_depoda"] is True and c["onceki_kararlar"][0]["tarih"] == "2026-12-09"
    assert "İstasyon ham verisi" in c["editor_karari"]["metin"]
