import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import provider_eval as pe  # noqa: E402


def test_checks():
    good_tr = {"seo_title": "Mısır verimi", "draft": ("Türkiye'de mısır verimi için bu çalışma, çiftçi ve üretim açısından "
                                                     "önemli bir karşılaştırma sunar. " * 6)}
    assert pe.check_turkce(good_tr)[0]
    assert not pe.check_turkce({"seo_title": "x", "draft": "Maize yield in Turkey is lower. " * 20})[0]
    assert pe.check_uzun({"code": "zk-4471"})[0] and not pe.check_uzun({"code": "ZK-4472"})[0]
    assert pe.check_bilim({"relevant_ids": [2]})[0] and not pe.check_bilim({"relevant_ids": [1, 2]})[0]
    assert pe.check_sayi({"summary": "Türkiye 9394.4 kg/ha, İtalya 10730.7 kg/ha (2023)."})[0]
    assert not pe.check_sayi({"summary": "Türkiye 9394 kg/ha, İtalya 10730.7 kg/ha."})[0]  # sayı yuvarlanmış
    assert not pe.check_sayi({"summary": "Türkiye 9394.4, İtalya 10730.7; fark %15."})[0]  # yeni sayı


def test_needle_in_middle_of_long_text():
    text = pe.TASKS["uzun"][0]["text"]
    assert len(text) > 20000 and 0.4 < text.index("ZK-4471") / len(text) < 0.6


def test_error_kinds():
    assert pe.error_kind("HTTP 429 ... tokens per day (TPD)") == "günlük kota"
    assert pe.error_kind("HTTP 429 Rate limit reached ... per minute") == "dakikalık sınır"
    assert pe.error_kind("HTTP 413 Request too large") == "istek büyük"
    assert pe.error_kind("HTTP 402 A payment method is required") == "ödeme istiyor"


def test_run_task_and_render():
    payload, check = pe.TASKS["bilim"]
    ok = pe.run_task(lambda p, s: json.dumps({"relevant_ids": [2]}), payload, check)
    bad = pe.run_task(lambda p, s: "metin", payload, check)
    err = pe.run_task(lambda p, s: (_ for _ in ()).throw(RuntimeError("HTTP 429 tokens per day (TPD)")), payload, check)
    assert ok["ok"] and not bad["json"] and err["error"] == "günlük kota"
    row = {"provider": "groq", "model": "m", "score": 1, "json_rate": 0.5, "avg_seconds": 1.0, "errors": ["günlük kota"],
           "tasks": {"turkce": ok, "uzun": bad, "bilim": ok, "sayi": err}}
    text = pe.render([row], {"ok": True, "used": "groq", "note": ""})
    assert "| groq | m | ✅ | ❌ | ✅ | ❌ |" in text and "çalışıyor" in text


def test_fallback_uses_next_provider(monkeypatch):
    from app import model_router as router
    monkeypatch.setattr(router, "providers", lambda: {"groq": lambda p, s=None: json.dumps(
        {"summary": "Türkiye 9394.4 kg/ha, İtalya 10730.7 kg/ha (2023)."})})
    monkeypatch.setattr(router, "record", lambda *a, **k: None)
    r = pe.fallback_check(["groq"])
    assert r["ok"] and r["used"] == "groq" and r["task_ok"]
