"""Sistem sağlık görünümü (V2 §17): 15 gösterge, ölçülemeyen 'ölçülmedi', eşik uyarıları, ağ hatası yalıtımı."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

duckdb = pytest.importorskip("duckdb")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sistem_paneli as sp  # noqa: E402

SIMDI = datetime(2026, 12, 11, 8, 0, tzinfo=timezone.utc)


def _arsiv(k):
    k.mkdir()
    (k / "server-status.json").write_text(json.dumps({
        "code_version": "fb400c5abc", "synced_at": "20261211T050239Z", "exported_at": "20261211T041951Z",
        "resources": {"load1": 0.1, "mem_available_mb": 3000, "mem_total_mb": 3915, "disk_free_gb": 70.3},
        "github_schedule": {"status": "gecikme", "stale": ["Server sync"]},
        "search_engines": {"duckduckgo": {"sorgu": 4, "sorgu_yaniti": 3, "sonuc": 9, "cevapsiz": 1},
                           "google": {"sorgu": 4, "sorgu_yaniti": 0, "sonuc": 0, "cevapsiz": 4}}}), encoding="utf-8")
    (k / "gaps-registry.json").write_text(json.dumps({"counts": {"data_missing": 1}}), encoding="utf-8")
    with duckdb.connect(str(k / "research.duckdb")) as db:
        db.execute("CREATE TABLE server_runs (ts VARCHAR, status VARCHAR, failed JSON, steps JSON, code_version VARCHAR)")
        db.execute("""INSERT INTO server_runs VALUES ('20261211T040341Z','degraded','["gaps"]','["ok science","FAIL gaps"]','x'),
                      ('20261211T010000Z','ok','[]','["ok science","ok gaps"]','x')""")
        db.execute("CREATE TABLE run_ledger (run_id VARCHAR, ts TIMESTAMP, summary JSON)")
        db.execute("INSERT INTO run_ledger VALUES ('r1', '2026-12-11 03:55:00', ?)", [json.dumps(
            {"sources_registered": 3, "sources_ok": 2, "sources_failed": 1, "degraded_sources": ["X"], "memory_versions_added": 4,
             "engine_contributions": {"science": {"new_records": 2}, "draft": {"new_records": 0}}})])
        db.execute("CREATE TABLE model_usage (ts VARCHAR, day DATE, provider VARCHAR, model VARCHAR, ok BOOLEAN, error VARCHAR)")
        db.execute("INSERT INTO model_usage SELECT 't', DATE '2026-12-10', 'mistral', 'm', false, '402' FROM range(12)")
        db.execute("INSERT INTO model_usage VALUES ('t', DATE '2026-12-10', 'groq', 'g', true, NULL)")
        db.execute("CREATE TABLE analysis_queue (status VARCHAR, created_at TIMESTAMP)")
        db.execute("INSERT INTO analysis_queue VALUES ('pending', '2026-12-07 16:00:00'), ('done', '2026-12-10 00:00:00')")
        db.execute("CREATE TABLE intake_versions (first_seen TIMESTAMP)")
        db.execute("INSERT INTO intake_versions VALUES ('2026-12-11 01:00:00'), ('2026-12-01 01:00:00')")
        db.execute("CREATE TABLE knowledge_entries (recorded TIMESTAMP)")
    return k


def _gh(url):
    if "/workflows/" in url:
        conc = "failure" if "source-intake" in url else "success"
        return {"workflow_runs": [{"id": 7, "status": "completed", "conclusion": conc, "updated_at": "2026-12-11T03:00:00Z",
                                   "html_url": "https://x", "event": "schedule"}] * 4}
    if "/jobs" in url:
        return {"jobs": [{"steps": [{"name": "Geri yükleme testi (indir, sha256)", "conclusion": "success"}]}]}
    if "/issues" in url:
        return [{"number": 251, "state": "open", "updated_at": "2026-12-11T06:42:11Z"}]
    raise AssertionError(url)


def test_panel_has_all_15_indicators_and_threshold_warnings(tmp_path):
    a = sp.arsiv_oku(_arsiv(tmp_path / "a"), SIMDI)
    pn = sp.panel(a, sp.github_oku(get=_gh), SIMDI)
    g = pn["gostergeler"]
    assert list(g) == list(sp.BASLIK) and len(g) == 15
    assert g["motorlar"]["deger"]["basarisiz"] == ["gaps"] and g["motorlar"]["deger"]["katki_yok"] == ["draft"]
    assert g["son_arastirma"]["deger"] == "20261211T040341Z" and g["son_hafiza_yazma"]["yas_saat"] == 3.0
    assert g["yeni_benzersiz_kayit_24s"]["deger"] == {"intake_versions": 1, "knowledge_entries": 0}
    assert g["yz_basari_7g"]["deger"] == {"groq": "1/1", "mistral": "0/12"}
    assert g["son_geri_yukleme_testi"]["deger"] == "success"
    assert g["kaynak_erisimi"]["deger"]["neden"] == "kayıtlı değil (bu sürümden önceki çalışma)"
    assert g["kaynak_erisimi"]["deger"]["arama_motorlari"] == {"duckduckgo": "3/4 sorgu, 1 cevapsız",
                                                              "google": "0/4 sorgu, 4 cevapsız"}
    u = g["uyarilar"]["deger"]
    for parca in ("başarısız adım: gaps", "en eskisi 88.0 saat", "source-intake.yml son çalışması: failure",
                  "source-intake.yml son 4 çalışmanın 0'i", "mistral: 7 günde 12", "gecikmesi: Server sync", "#251 açık",
                  "Arama motoru google: son döngüde 4 sorgunun hiçbirinde"):
        assert any(parca in x for x in u), (parca, u)
    text = sp.md(pn)
    assert text.count("\n| ") == 16 and "Uyarılar" in text


def test_missing_inputs_say_not_measured_and_network_errors_are_isolated(tmp_path):
    (tmp_path / "bos").mkdir()
    def kotu(url):
        if "health-check" in url:
            raise OSError("ağ")
        return _gh(url)
    gh = sp.github_oku(get=kotu)
    assert gh["hata"] == ["health-check.yml: OSError"] and "server-sync.yml" in gh["isler"]
    pn = sp.panel(sp.arsiv_oku(tmp_path / "bos", SIMDI), None, SIMDI)
    g = pn["gostergeler"]
    for k in ("motorlar", "son_hafiza_yazma", "kaynak_erisimi", "kaynak_kullanimi", "son_yedek", "github_actions"):
        assert g[k]["deger"] == "ölçülmedi" and g[k]["neden"], k
    assert pn["yayin"] is False


def test_panel_warns_open_p0_p1_defects(tmp_path):
    """V4 §19: açık P0/P1 kusur varken panel uyarır; kapalı ve P2 kayıtlar sayılmaz."""
    from app import kusur_kaydi as kk
    k = _arsiv(tmp_path / "a")
    kayitlar = kk.load()["kusurlar"]
    with duckdb.connect(str(k / "research.duckdb")) as db:
        kk.esitle(db, {"sources_registered": 3, "sources_ok": 3}, kayitlar, datetime(2026, 12, 11))
    a = sp.arsiv_oku(k, SIMDI)
    p1 = sum(x["oncelik"] == "P1" and x["durum"] != "kapandı" for x in kayitlar)
    assert a["db"]["kusur_acik"] == {"editör:P1": p1}
    u = sp.panel(a, None, SIMDI)["gostergeler"]["uyarilar"]["deger"]
    assert any(x.startswith("Açık P0/P1 kusur") and f"editör:P1 {p1}" in x for x in u)
