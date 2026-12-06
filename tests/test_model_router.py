import json

import pytest

from app import model_router as r

GOOD = json.dumps({"seo_title": "T", "draft": "D"})


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for k in ("MODEL_ORDER", "MODEL_PROVIDER", "MODEL_DAILY_LIMITS", "MODEL_USAGE_DB", "ANTHROPIC_API_KEY",
              "GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "OLLAMA_API_KEY", "OLLAMA_HOST"):
        monkeypatch.delenv(k, raising=False)
    r.USAGE.clear()


def test_order_uses_only_configured_and_preferred_first(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    assert r.order() == ["gemini", "groq"]
    monkeypatch.setenv("MODEL_PROVIDER", "groq")
    assert r.order() == ["groq", "gemini"]
    monkeypatch.setenv("MODEL_ORDER", "groq,nope")
    with pytest.raises(RuntimeError):
        r.order()


def test_falls_back_on_error_and_invalid_json(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    monkeypatch.setenv("OPENROUTER_API_KEY", "o")

    def gemini(p):
        raise RuntimeError("Model çağrısı başarısız: HTTP 429 quota")

    calls = {"gemini": gemini, "groq": lambda p: "not json", "openrouter": lambda p: GOOD}
    assert r.route({}, calls) == GOOD
    assert [(u["provider"], u["ok"]) for u in r.USAGE] == [("gemini", False), ("groq", False), ("openrouter", True)]
    assert r.report()["openrouter"]["ok"] == 1 and r.report()["gemini"]["failed"] == 1


def test_all_fail_and_daily_limit(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    monkeypatch.setenv("MODEL_DAILY_LIMITS", "gemini=1")
    calls = {"gemini": lambda p: GOOD, "groq": lambda p: GOOD}
    assert r.route({}, calls) == GOOD and r.USAGE[-1]["provider"] == "gemini"
    assert r.route({}, calls) == GOOD and r.USAGE[-1]["provider"] == "groq"  # gemini kotası doldu
    with pytest.raises(RuntimeError, match="Tüm sağlayıcılar başarısız"):
        r.route({}, {"gemini": lambda p: GOOD, "groq": lambda p: (_ for _ in ()).throw(RuntimeError("x"))})


def test_no_provider_configured():
    with pytest.raises(RuntimeError):
        r.route({}, {})


def test_usage_persists_in_duckdb(monkeypatch, tmp_path):
    pytest.importorskip("duckdb")
    monkeypatch.setenv("MODEL_USAGE_DB", str(tmp_path / "u.duckdb"))
    monkeypatch.setenv("GROQ_API_KEY", "q")
    monkeypatch.setenv("MODEL_DAILY_LIMITS", "groq=1")
    r.route({}, {"groq": lambda p: GOOD})
    r.USAGE.clear()  # yeni çalışma: sayaç veritabanından okunur
    with pytest.raises(RuntimeError, match="kota"):
        r.route({}, {"groq": lambda p: GOOD})
