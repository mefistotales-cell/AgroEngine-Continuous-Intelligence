import json

import pytest

from app import model_router as r

GOOD = json.dumps({"seo_title": "T", "draft": "D"})


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for k in ("MODEL_ORDER", "MODEL_PROVIDER", "MODEL_DAILY_LIMITS", "MODEL_USAGE_DB", "ANTHROPIC_API_KEY",
              "GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "OLLAMA_API_KEY", "OLLAMA_HOST", "ZERO_SPEND", "CLAUDE_REVIEW"):
        monkeypatch.delenv(k, raising=False)
    r.USAGE.clear()


def test_order_uses_only_configured_and_preferred_first(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    assert r.order() == ["groq"]  # Gemini geçici olarak varsayılan sırada değil (kota)
    assert r.order({"GEMINI_API_KEY": "g", "GROQ_API_KEY": "q", "MODEL_ORDER": "groq,gemini"}) == ["groq", "gemini"]
    monkeypatch.setenv("ANTHROPIC_API_KEY", "c")
    assert "claude" not in r.order()  # sıfır harcama varsayılan açık
    monkeypatch.setenv("ZERO_SPEND", "0")
    assert r.order()[-1] == "claude"  # kapatılırsa ücretli en sonda
    monkeypatch.setenv("MODEL_PROVIDER", "gemini")
    assert r.order()[0] == "gemini"
    monkeypatch.setenv("MODEL_ORDER", "groq,nope")
    with pytest.raises(RuntimeError):
        r.order()


def test_falls_back_on_error_and_invalid_json(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    monkeypatch.setenv("OPENROUTER_API_KEY", "o")
    monkeypatch.setenv("MODEL_ORDER", "gemini,groq,openrouter")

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
    monkeypatch.setenv("MODEL_ORDER", "gemini,groq")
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


def test_rate_limit_waits_and_retries_once(monkeypatch):
    monkeypatch.setattr(r, "RETRY_WAIT_S", 0)
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    state = {"groq": 0}

    def groq(p):
        state["groq"] += 1
        if state["groq"] == 1:
            raise RuntimeError("Model çağrısı başarısız: HTTP 429 Rate limit reached ... output tokens per minute")
        return GOOD

    def gemini(p):
        raise RuntimeError("Model çağrısı başarısız: HTTP 429 You exceeded your current quota")

    assert r.route({}, {"gemini": gemini, "groq": groq}) == GOOD and state["groq"] == 2
    assert r.rate_limited("HTTP 429 Rate limit reached per minute") and not r.rate_limited("HTTP 429 exceeded your current quota")


def test_openrouter_free_model_only():
    from app.model_draft import choose_openrouter_free
    models = [{"id": "openrouter/auto", "pricing": {"prompt": "0", "completion": "0"}, "context_length": 10**7},
              {"id": "paid/big", "pricing": {"prompt": "0.000001", "completion": "0.000002"}, "context_length": 10**6},
              {"id": "free/a:free", "pricing": {"prompt": "0", "completion": "0"}, "context_length": 32000},
              {"id": "free/b:free", "pricing": {"prompt": "0", "completion": "0"}, "context_length": 128000}]
    assert choose_openrouter_free(models) == "free/b:free"
    with pytest.raises(RuntimeError):
        choose_openrouter_free(models[:2])


def test_paid_provider_has_default_daily_budget(monkeypatch):
    assert r.limits({})["claude"] == r.DEFAULT_PAID_DAILY_LIMIT
    assert r.limits({"MODEL_DAILY_LIMITS": "claude=50"})["claude"] == 50


def test_zero_spend_default_blocks_billable_even_when_requested(monkeypatch):
    env = {"ANTHROPIC_API_KEY": "c", "OLLAMA_API_KEY": "o", "GROQ_API_KEY": "q"}
    assert r.zero_spend({}) is True
    assert r.order(env) == ["groq"]
    assert r.order(env | {"MODEL_PROVIDER": "claude"}) == ["groq"]
    assert r.order(env | {"MODEL_ORDER": "ollama,claude"}) == []
    assert r.order(env | {"ZERO_SPEND": "0", "MODEL_PROVIDER": "claude"})[0] == "claude"


def test_claude_is_manager_only_final_review():
    env = {"ANTHROPIC_API_KEY": "c", "GROQ_API_KEY": "q", "GEMINI_API_KEY": "g"}
    assert "claude" not in r.order(env)              # yazma ve sınıflandırma: yalnızca ücretsizler
    assert r.review_order(env) == ["groq"]  # maliyet izni yok: Claude denetlemez (Gemini varsayılan sırada değil)
    assert r.review_order(env | {"CLAUDE_REVIEW": "1"}) == ["claude", "groq"]  # izinle son denetim Claude
    assert r.review_order({"GROQ_API_KEY": "q"}) == ["groq"]


def test_ollama_not_in_default_order_but_selectable(monkeypatch):
    from app import model_router as mr
    assert "ollama" not in mr.DEFAULT_ORDER
    assert mr.DEFAULT_ORDER[0] == "groq" and mr.DEFAULT_ORDER[-1] == "claude"
    env = {"OLLAMA_API_KEY": "x", "GROQ_API_KEY": "y", "ZERO_SPEND": "0"}  # Ollama yalnızca sıfır harcama kapalıyken
    assert mr.order(env) == ["groq"]
    assert mr.order(env | {"MODEL_PROVIDER": "ollama"})[0] == "ollama"
    assert mr.order(env | {"MODEL_ORDER": "ollama,groq"}) == ["ollama", "groq"]


def test_local_ollama_is_free_cloud_is_billable():
    assert "ollama" in r.billable({"OLLAMA_API_KEY": "k"})
    assert "ollama" not in r.billable({"OLLAMA_HOST": "http://127.0.0.1:11434"})
    assert r.order({"OLLAMA_HOST": "http://127.0.0.1:11434", "MODEL_ORDER": "ollama"}) == ["ollama"]
    assert r.order({"OLLAMA_API_KEY": "k", "MODEL_ORDER": "ollama"}) == []
