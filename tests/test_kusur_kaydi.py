"""Kusur hazinesi (V4 §18): kapanış kuralları, ekleme-yalnız geçmiş, otomatik adaylar, uydurma test referansı yok."""
import copy
import json
import re
from datetime import datetime
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")
duckdb = pytest.importorskip("duckdb")
from app import kusur_kaydi as kk  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "config/schemas/kusurlar.schema.json").read_text(encoding="utf-8"))


def _kayit():
    return copy.deepcopy(kk.load()["kusurlar"][0])


def _gecerli(kusurlar):
    jsonschema.validate({"note": "deneme kaydı", "publish_enabled": False, "kusurlar": kusurlar}, SCHEMA)


def test_registry_has_no_rule_problems():
    assert kk.problems(kk.load()) == []


def test_cannot_close_without_fix_regression_reverify_and_editor():
    k = _kayit() | {"durum": "kapandı"}
    with pytest.raises(jsonschema.ValidationError):
        _gecerli([k])
    tam = k | {"duzeltme_pr": [320], "regresyon_testi": ["tests/test_run_ledger.py::test_no_failures_gives_empty_reasons"],
               "yeniden_dogrulama": {"sonuc": "geçti", "tarih": "2026-12-12", "kanit": "run 1 failure_kinds"},
               "editor_onayi": {"kim": "editör", "tarih": "2026-12-12", "baglanti": "https://github.com/x"},
               "kapanis_tarihi": "2026-12-12"}
    _gecerli([tam])
    for eksik in ({"editor_onayi": None}, {"regresyon_testi": []}, {"yeniden_dogrulama": {"sonuc": "kaldı"}}, {"kapanis_tarihi": None}):
        with pytest.raises(jsonschema.ValidationError):
            _gecerli([tam | eksik])


def test_awaiting_verification_needs_fix_pr():
    with pytest.raises(jsonschema.ValidationError):
        _gecerli([_kayit() | {"durum": "doğrulama bekliyor", "duzeltme_pr": []}])


def test_every_cited_regression_test_exists():
    """Kayıt var olmayan bir teste atıf yapamaz (uydurma kanıt olmaz)."""
    for k in kk.load()["kusurlar"]:
        for ref in k["regresyon_testi"]:
            path, name = ref.split("::")
            text = (ROOT / path).read_text(encoding="utf-8")
            assert re.search(rf"^def {re.escape(name)}\(", text, re.M), ref


def test_history_is_append_only_and_versioned(tmp_path):
    db = duckdb.connect(str(tmp_path / "r.duckdb"))
    k = _kayit()
    t = datetime(2026, 12, 11, 12)
    assert kk.esitle(db, {}, [k], t)["yeni_surum"] == 1
    assert kk.esitle(db, {}, [k], t)["yeni_surum"] == 0  # değişmeyen kayıt yeni sürüm almaz
    k2 = k | {"durum": "düzeltiliyor"}
    assert kk.esitle(db, {}, [k2], t)["yeni_surum"] == 1
    rows = db.execute("SELECT surum, json_extract_string(kayit, '$.durum') FROM defect_log ORDER BY surum").fetchall()
    assert rows == [(1, k["durum"]), (2, "düzeltiliyor")]  # eski sürüm korunur
    kk.esitle(db, {}, [], t)  # kayıt yapılandırmadan çıksa da geçmişi silinmez
    assert db.execute("SELECT count(*) FROM defect_log").fetchone()[0] == 2


def test_automatic_candidates_from_run_summary(tmp_path):
    db = duckdb.connect(str(tmp_path / "r.duckdb"))
    summary = {"model_usage": {"mistral": {"ok": 0, "failed": 5}, "groq": {"ok": 3, "failed": 9}},
               "sources_registered": 168, "sources_ok": 118, "failure_kinds": {"http_403": 20},
               "analysis_queue": {"stale_pending": 5},
               "evidence_contract": {"tables": {"knowledge_entries": {"total": 6564, "compliant": 6494}}}}
    out = kk.esitle(db, summary, [], datetime(2026, 12, 11))
    ids = {a["kimlik"] for a in out["adaylar"]}
    assert ids == {"A-bos-cagri-mistral", "A-kaynak-kapsami", "A-kuyruk-bekleme", "A-kanit-sozlesmesi-knowledge_entries"}
    assert "118/168" in next(a["kanit"] for a in out["adaylar"] if a["kimlik"] == "A-kaynak-kapsami")
    # Sonraki çalışmada sorun görülmezse aday kapanmaz, "artık gözlenmiyor" sürümü eklenir
    kk.esitle(db, {"sources_registered": 10, "sources_ok": 10}, [], datetime(2026, 12, 12))
    son = db.execute("SELECT json_extract_string(kayit, '$.durum') FROM defect_log WHERE kimlik='A-bos-cagri-mistral' "
                     "ORDER BY surum DESC LIMIT 1").fetchone()[0]
    assert son == "artık gözlenmiyor"
    assert kk.durum(db)["otomatik:P2:kapalı"] == 4


def test_candidates_ignore_healthy_run():
    assert kk.adaylar({"model_usage": {"groq": {"ok": 5, "failed": 0}}, "sources_registered": 100, "sources_ok": 96}) == []


def test_run_ledger_records_defects_without_failing(tmp_path):
    from app import run_ledger as rl
    (tmp_path / "source-intake.json").write_text(json.dumps({"registered_sources": 2, "sources": [
        {"name": "A", "status": "ok"}, {"name": "B", "status": "failed", "error": "HTTP Error 403: Forbidden"}]}))
    s = rl.record(tmp_path, tmp_path / "research.duckdb", run_id="t1")
    assert "A-kaynak-kapsami" in {a["kimlik"] for a in s["kusurlar"]["adaylar"]}
    assert s["kusurlar"]["yeni_surum"] >= len(kk.load()["kusurlar"])
