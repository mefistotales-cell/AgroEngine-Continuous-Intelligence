from app.model_draft import generate
def test_headlines_blocked():
    assert generate({"sources":[{"url":"https://example.org"}]})["status"]=="blocked"
def test_mock_model():
    evidence={"review_status":"reviewed","category":"arastirma","sources":[{"url":"https://example.org/a","excerpt":"Synthetic reviewed fixture."}]}
    r=generate(evidence,lambda p:'{"seo_title":"Tarımda yeni araştırma","draft":"Örnek taslak [1]"}')
    assert r["status"]=="editor_review" and not r["publishable"]
    assert r["seo_title"]=="Tarımda yeni araştırma"
    assert r["sources"]==["https://example.org/a"]


def test_provider_selection_and_gemini_request(monkeypatch):
    import json as _json
    from app import model_draft as md
    for k in ("MODEL_PROVIDER", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GEMINI_MODEL"):
        monkeypatch.delenv(k, raising=False)
    assert md.default_provider() is md.claude
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    assert md.default_provider() is md.gemini
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert md.default_provider() is md.claude
    monkeypatch.setenv("MODEL_PROVIDER", "gemini")
    assert md.default_provider() is md.gemini
    monkeypatch.setenv("MODEL_PROVIDER", "openai")
    import pytest
    with pytest.raises(RuntimeError):
        md.default_provider()
    # Anahtar yoksa çağrı yapılmaz
    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(RuntimeError):
        md.gemini({"x": 1})
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    seen = {}

    def fake_post(url, body, headers, timeout=60):
        seen.update(url=url, body=body, headers=headers)
        return {"candidates": [{"content": {"parts": [{"text": _json.dumps({"seo_title": "T", "draft": "D"})}]}}]}

    monkeypatch.setattr(md, "_post", fake_post)
    out = md.gemini({"category": "sorunlar"})
    assert _json.loads(out)["draft"] == "D"
    assert seen["url"].endswith("/models/gemini-test:generateContent") and seen["headers"] == {"x-goog-api-key": "test-key"}
    assert seen["body"]["systemInstruction"]["parts"][0]["text"] == md.SYSTEM
    assert "test-key" not in seen["url"]


def test_network_error_becomes_blocked_not_crash(monkeypatch):
    import urllib.request
    import pytest
    from app import model_draft as md

    def boom(*a, **k):
        raise OSError("down")

    monkeypatch.setattr(urllib.request, "urlopen", boom)
    with pytest.raises(RuntimeError):
        md._post("https://example.invalid", {}, {})


def test_gemini_model_chosen_automatically():
    from app.model_draft import choose_gemini_model
    gen = ["generateContent"]
    models = [{"name": "models/gemini-2.0-flash", "supportedGenerationMethods": gen},
              {"name": "models/gemini-3.5-flash", "supportedGenerationMethods": gen},
              {"name": "models/gemini-3.5-flash-lite", "supportedGenerationMethods": gen},
              {"name": "models/gemini-3.8-flash-preview-11-2026", "supportedGenerationMethods": gen},
              {"name": "models/gemini-3.5-pro", "supportedGenerationMethods": gen},
              {"name": "models/text-embedding-004", "supportedGenerationMethods": ["embedContent"]}]
    assert choose_gemini_model(models) == "gemini-3.5-flash"
    import pytest
    with pytest.raises(RuntimeError):
        choose_gemini_model(models[-1:])


def test_groq_selection_request_and_fences(monkeypatch):
    import json as _json
    from app import model_draft as md
    for k in ("MODEL_PROVIDER", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "GROQ_MODEL"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    assert md.default_provider() is md.groq
    models = [{"id": "whisper-large-v3", "active": True, "context_window": 448},
              {"id": "small-8b", "active": True, "context_window": 8192},
              {"id": "big-70b", "active": True, "context_window": 131072},
              {"id": "old-big", "active": False, "context_window": 999999},
              {"id": "llama-guard-4", "active": True, "context_window": 131072}]
    assert md.choose_groq_model(models) == "big-70b"
    monkeypatch.setenv("GROQ_MODEL", "m1")
    calls = []

    def fake_post(url, body, headers, timeout=60):
        calls.append(dict(body))
        if "response_format" in body:
            raise RuntimeError("400")
        return {"choices": [{"message": {"content": "```json\n" + _json.dumps({"seo_title": "T", "draft": "D"}) + "\n```"}}]}

    monkeypatch.setattr(md, "_post", fake_post)
    assert _json.loads(md.groq({"x": 1}))["seo_title"] == "T"
    assert len(calls) == 2 and calls[0]["messages"][0]["content"] == md.SYSTEM


def test_openrouter_request(monkeypatch):
    import json as _json
    from app import model_draft as md
    for k in ("MODEL_PROVIDER", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_MODEL"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "ok")
    assert md.default_provider() is md.openrouter
    monkeypatch.setattr(md, "openrouter_free_models", lambda key: ["free/x:free"])
    seen = {}
    monkeypatch.setattr(md, "_post", lambda url, body, headers, timeout=60: seen.update(url=url, body=body, headers=headers)
                        or {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]})
    assert _json.loads(md.openrouter({"x": 1}))["draft"] == "D"
    assert seen["body"]["model"] == "free/x:free" and seen["headers"]["Authorization"] == "Bearer ok"


def test_ollama_request(monkeypatch):
    import json as _json
    import pytest
    from app import model_draft as md
    for k in ("MODEL_PROVIDER", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "OLLAMA_HOST"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("OLLAMA_API_KEY", "ol")
    assert md.default_provider() is md.ollama
    assert md.choose_ollama_model([{"name": "nomic-embed", "size": 9e9}, {"name": "a:7b", "size": 4e9},
                                   {"name": "b:70b", "size": 4e10}]) == "b:70b"
    monkeypatch.setenv("OLLAMA_MODEL", "b:70b")
    seen = {}
    monkeypatch.setattr(md, "_post", lambda url, body, headers, timeout=60: seen.update(url=url, body=body, headers=headers)
                        or {"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}})
    assert _json.loads(md.ollama({"x": 1}))["draft"] == "D"
    assert seen["url"] == "https://ollama.com/api/chat" and seen["body"]["format"] == "json" and not seen["body"]["stream"]
    monkeypatch.setenv("OLLAMA_HOST", "http://localhost:11434")
    with pytest.raises(RuntimeError):
        md.ollama({"x": 1})


def test_json_extracted_from_wrapped_text():
    import json as _json
    from app.model_draft import _strip_fences
    inner = _json.dumps({"seo_title": "T", "draft": "D"})
    assert _json.loads(_strip_fences("İşte taslak:\n" + inner + "\nUmarım yardımcı olur.")) == {"seo_title": "T", "draft": "D"}
    assert _json.loads(_strip_fences("```json\n" + inner + "\n```"))["draft"] == "D"


def test_claude_default_model(monkeypatch):
    import json as _json
    from app import model_draft as md
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.delenv("ANTHROPIC_MODEL", raising=False)
    seen = {}
    monkeypatch.setattr(md, "_post", lambda url, body, headers, timeout=60: seen.update(body=body)
                        or {"content": [{"type": "text", "text": _json.dumps({"seo_title": "T", "draft": "D"})}]})
    md.claude({"x": 1})
    assert seen["body"]["model"] == "claude-sonnet-5-5"


def test_sambanova_request(monkeypatch):
    import json as _json
    from app import model_draft as md
    from app import model_router as r
    monkeypatch.setenv("SAMBANOVA_API_KEY", "sk")
    monkeypatch.setenv("SAMBANOVA_MODEL", "big-model")
    seen = {}
    monkeypatch.setattr(md, "_post", lambda url, body, headers, timeout=60: seen.update(url=url, body=body, headers=headers)
                        or {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]})
    assert _json.loads(md.sambanova({"x": 1}))["draft"] == "D"
    assert seen["url"] == "https://api.sambanova.ai/v1/chat/completions" and seen["headers"]["Authorization"] == "Bearer sk"
    for k in ("ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "MODEL_ORDER", "MODEL_PROVIDER", "ZERO_SPEND"):
        monkeypatch.delenv(k, raising=False)
    assert "sambanova" not in r.order()  # ödeme yöntemi istediği için sıfır harcama kipinde çağrılmaz
    monkeypatch.setenv("ZERO_SPEND", "0")
    monkeypatch.setenv("MODEL_PROVIDER", "sambanova")
    assert r.order()[0] == "sambanova"


def test_openrouter_manual_paid_model_blocked_in_zero_spend(monkeypatch):
    import pytest
    from app import model_draft as md
    monkeypatch.delenv("ZERO_SPEND", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "ok")
    monkeypatch.setenv("OPENROUTER_MODEL", "anthropic/claude-sonnet")
    monkeypatch.setattr(md, "_post", lambda *a, **k: pytest.fail("ücretli modele istek gitmemeli"))
    with pytest.raises(RuntimeError, match="Sıfır harcama"):
        md.openrouter({"x": 1})


def test_rotation_skips_exhausted_models_and_adapts_output_limit(monkeypatch):
    import json as _json
    import pytest
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.setattr(md, "_groq_list", lambda key: [{"id": "a", "context_window": 3}, {"id": "b", "context_window": 2},
                                                       {"id": "c", "context_window": 1}])
    calls = []

    def fake_post(url, body, headers, timeout=60):
        calls.append((body["model"], body["max_tokens"]))
        if body["model"] == "a":
            raise RuntimeError("Model çağrısı başarısız: HTTP 429 Rate limit reached for model `a` on tokens per day (TPD): Limit 200000")
        if body["model"] == "b" and body["max_tokens"] > 2000:
            raise RuntimeError("Model çağrısı başarısız: HTTP 413 Request too large for model `b` on output tokens per minute (OTPM): Limit 2000, Requested 4000")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}

    monkeypatch.setattr(md, "_post", fake_post)
    assert _json.loads(md.groq({"x": 1}))["draft"] == "D"
    assert calls == [("a", 6000), ("b", 6000), ("b", 2000)]
    # "a" bu çalışmada tükendi: bir sonraki çağrı doğrudan "b" ile başlar
    calls.clear()
    md.groq({"x": 1})
    assert calls[0][0] == "b"
    # dakikalık hız sınırı döndürme yapmaz, yönlendiriciye iletilir
    monkeypatch.setattr(md, "_post", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("HTTP 429 Rate limit reached ... tokens per minute (TPM)")))
    with pytest.raises(RuntimeError, match="per minute"):
        md.groq({"x": 1})


def test_invalid_json_rotates_to_next_free_model(monkeypatch):
    import json as _json
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("OPENROUTER_API_KEY", "ok")
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
    monkeypatch.setattr(md, "openrouter_free_models", lambda key: ["x:free", "y:free"])
    monkeypatch.setattr(md, "_post", lambda url, body, headers, timeout=60: {"choices": [{"message": {
        "content": "Üzgünüm, yardımcı olamam." if body["model"] == "x:free" else _json.dumps({"seo_title": "T", "draft": "D"})}}]})
    assert _json.loads(md.openrouter({"x": 1}))["draft"] == "D"
    assert md.EXHAUSTED["openrouter"] == {"x:free"}


def test_gemini_candidate_order():
    from app.model_draft import choose_gemini_model, choose_gemini_models
    models = [{"name": f"models/{n}", "supportedGenerationMethods": ["generateContent"]}
              for n in ("gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.0-flash", "gemini-3.5-pro", "gemini-3.6-flash-preview")]
    assert choose_gemini_models(models) == ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.0-flash"]
    assert choose_gemini_model(models) == "gemini-3.5-flash"


def test_groq_proven_models_first_and_openrouter_free_chat_only():
    from app import model_draft as md
    groq = [{"id": "qwen/qwen3.8-27b", "context_window": 262144}, {"id": "openai/gpt-oss-20b", "context_window": 131072},
            {"id": "openai/gpt-oss-120b", "context_window": 131072}, {"id": "llama-x", "context_window": 8192}]
    assert md.choose_groq_models(groq) == ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b", "llama-x"]
    assert md.choose_groq_models(groq, preferred=["llama-x"])[0] == "llama-x"
    zero = {"prompt": "0", "completion": "0"}
    orr = [{"id": "stealth/tinsel-alpha", "pricing": zero, "context_length": 10**6},
           {"id": "google/lyria-3-pro-preview", "pricing": zero, "context_length": 10**6,
            "architecture": {"output_modalities": ["audio"], "input_modalities": ["text"]}},
           {"id": "particle-ai/particle-1:free", "pricing": zero, "context_length": 32000,
            "architecture": {"output_modalities": ["text"], "input_modalities": ["text"]}}]
    assert md.choose_openrouter_frees(orr) == ["particle-ai/particle-1:free"]


def test_openrouter_proven_model_first():
    from app import model_draft as md
    zero = {"prompt": "0", "completion": "0"}
    arch = {"output_modalities": ["text"], "input_modalities": ["text"]}
    orr = [{"id": "big/x:free", "pricing": zero, "context_length": 10**6, "architecture": arch},
           {"id": "nvidia/nemotron-3.5-super-vl:free", "pricing": zero, "context_length": 1000, "architecture": arch}]
    assert md.choose_openrouter_frees(orr)[0] == "nvidia/nemotron-3.5-super-vl:free"


def test_mistral_request_and_model_choice(monkeypatch):
    import json as _json
    from app import model_draft as md
    from app import model_router as r
    monkeypatch.setattr(md, "EXHAUSTED", {})
    models = [{"id": "mistral-embed", "capabilities": {"completion_chat": False}},
              {"id": "mistral-small-latest", "capabilities": {"completion_chat": True}},
              {"id": "mistral-large-latest", "capabilities": {"completion_chat": True}},
              {"id": "open-mistral-nemo", "capabilities": {"completion_chat": True}},
              {"id": "magistral-medium-latest", "capabilities": {"completion_chat": True}}]
    assert md.choose_mistral_models(models) == ["mistral-large-latest", "mistral-small-latest", "magistral-medium-latest"]
    monkeypatch.setenv("MISTRAL_API_KEY", "mk")
    monkeypatch.delenv("MISTRAL_MODEL", raising=False)
    monkeypatch.setattr(md, "_mistral_list", lambda key: models)
    seen = []

    def fake_post(url, body, headers, timeout=60):
        seen.append(body["model"])
        if body["model"] == "mistral-large-latest":
            raise RuntimeError("Model çağrısı başarısız: HTTP 400 Invalid model: mistral-large-latest")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}

    monkeypatch.setattr(md, "_post", fake_post)
    assert _json.loads(md.mistral({"x": 1}))["draft"] == "D"
    assert seen == ["mistral-large-latest", "mistral-small-latest"]
    assert r.order({"MISTRAL_API_KEY": "k", "GROQ_API_KEY": "g"}) == ["groq"]  # 402: varsayılan sıradan çıkarıldı
    assert r.order({"MISTRAL_API_KEY": "k", "GROQ_API_KEY": "g", "MODEL_ORDER": "groq,mistral"}) == ["groq", "mistral"]


def test_openrouter_skips_tool_only_and_rotates_on_model_400(monkeypatch):
    import json as _json
    from app import model_draft as md
    zero = {"prompt": "0", "completion": "0"}
    arch = {"output_modalities": ["text"], "input_modalities": ["text"]}
    orr = [{"id": "scaledown/toolcall:free", "pricing": zero, "context_length": 10**6, "architecture": arch},
           {"id": "a/x:free", "pricing": zero, "context_length": 10, "architecture": arch},
           {"id": "b/y:free", "pricing": zero, "context_length": 5, "architecture": arch}]
    assert "scaledown/toolcall:free" not in md.choose_openrouter_frees(orr)
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("OPENROUTER_API_KEY", "k")
    monkeypatch.delenv("OPENROUTER_MODEL", raising=False)
    monkeypatch.setattr(md, "openrouter_free_models", lambda key: ["a/x:free", "b/y:free"])

    def post(url, body, headers, timeout=60):
        if body["model"] == "a/x:free":
            raise RuntimeError("Model çağrısı başarısız: HTTP 400 No endpoints found for a/x:free")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}

    monkeypatch.setattr(md, "_post", post)
    assert _json.loads(md.openrouter({"x": 1}))["draft"] == "D"


def test_groq_adapts_to_max_tokens_cap_and_tpm(monkeypatch):
    """8 Aralık gerçek hatası: 5 taslak 9 denemede '`max_tokens` must be less than or equal to `4096`' ile düştü."""
    import json as _json
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    monkeypatch.setenv("GROQ_MODEL", "allam")
    calls = []

    def fake_post(url, body, headers, timeout=60):
        calls.append(body["max_tokens"])
        if body["max_tokens"] > 4096:
            raise RuntimeError("Model çağrısı başarısız: HTTP 400 `max_tokens` must be less than or equal to `4096`, the maximum value "
                               "for `max_tokens` is less than the `context_window` for this model")
        if body["max_tokens"] > 3000:
            raise RuntimeError("Model çağrısı başarısız: HTTP 413 Request too large for model `allam` on tokens per minute (TPM): "
                               "Limit 8000, Requested 9046")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}

    monkeypatch.setattr(md, "_post", fake_post)
    assert _json.loads(md.groq({"x": 1}))["draft"] == "D"
    assert calls == [md.GROQ_MAX_OUT, 4096, 4096 - 1046 - 50]


def test_groq_cap_below_minimum_is_not_used(monkeypatch):
    import pytest
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    monkeypatch.setenv("GROQ_MODEL", "tiny")
    monkeypatch.setattr(md, "_post", lambda *a, **k: (_ for _ in ()).throw(
        RuntimeError("HTTP 400 `max_tokens` must be less than or equal to `1024`")))
    with pytest.raises(RuntimeError, match="1024"):
        md.groq({"x": 1})  # taslak için gereken en az çıktının (MIN_OUT) altına inilmez


def test_groq_shrinks_payload_when_context_too_long(monkeypatch):
    """8 Aralık: 'Please reduce the length of the messages' ile iki taslak 11 denemede düştü."""
    import json as _json
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    monkeypatch.setenv("GROQ_MODEL", "m")
    sizes = []

    def fake_post(url, body, headers, timeout=60):
        sizes.append(len(body["messages"][1]["content"]))
        if sizes[-1] > 5000:
            raise RuntimeError("Model çağrısı başarısız: HTTP 400 Please reduce the length of the messages or completion.")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}
    monkeypatch.setattr(md, "_post", fake_post)
    payload = {"evidence": {"sources": [{"id": 1, "excerpt": "kelime " * 1500, "url": "https://a"}] * 3}, "brief": {"facts": ["3482 kg/ha"]}}
    assert _json.loads(md.groq(payload))["draft"] == "D"
    assert len(sizes) == 2 and sizes[1] < sizes[0]
    shrunk = md.shrink(payload, 700)
    assert shrunk["brief"] == payload["brief"] and len(shrunk["evidence"]["sources"][0]["excerpt"]) <= 702


def test_groq_rotates_to_next_model_when_request_never_fits(monkeypatch):
    """11 Aralık: allam-2-7b kısaltmadan sonra da 'reduce the length' verdi; hata model atlatmadığı için Groq bütünüyle
    düşmüş sayıldı ve 5 taslak 84 saat kuyrukta kaldı. Sığmayan model bu çalışmada atlanır, sıradaki Groq modeli denenir."""
    import json as _json
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.setattr(md, "_groq_list", lambda key: [{"id": "kucuk", "context_window": 4096}, {"id": "buyuk", "context_window": 131072}])
    monkeypatch.setattr(md, "choose_groq_models", lambda models, preferred=None: ["kucuk", "buyuk"])
    calls = []

    def fake_post(url, body, headers, timeout=60):
        calls.append(body["model"])
        if body["model"] == "kucuk":
            raise RuntimeError("Model çağrısı başarısız: HTTP 400 Please reduce the length of the messages or completion.")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}
    monkeypatch.setattr(md, "_post", fake_post)
    assert _json.loads(md.groq({"brief": {"facts": ["x"]}}))["draft"] == "D"
    assert calls[-1] == "buyuk" and "kucuk" in md.EXHAUSTED["groq"]


def test_payment_error_twice_stops_rotation(monkeypatch):
    import pytest
    """11 Aralık: Mistral her çalışmada bütün modellerde HTTP 402 aldı; iki ardışık 402'den sonra kalan modeller denenmez."""
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    calls = []

    def attempt(model):
        calls.append(model)
        raise RuntimeError("Model çağrısı başarısız: HTTP 402")
    with pytest.raises(RuntimeError, match="hesap düzeyinde engel"):
        md._rotate("mistral", ["a", "b", "c", "d"], attempt)
    assert calls == ["a", "b"] and md.EXHAUSTED["mistral"] == {"a", "b", "c", "d"}


def test_single_payment_error_still_rotates(monkeypatch):
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})

    def attempt(model):
        if model == "ucretli":
            raise RuntimeError("Model çağrısı başarısız: HTTP 402")
        return "{}"
    assert md._rotate("openrouter", ["ucretli", "bedava"], attempt) == "{}"


def test_daily_account_quota_stops_rotation_at_once(monkeypatch):
    import pytest
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    calls = []

    def attempt(model):
        calls.append(model)
        raise RuntimeError("Model çağrısı başarısız: HTTP 429 Rate limit exceeded: free-models-per-day.")
    with pytest.raises(RuntimeError, match="kullanılabilir model kalmadı"):
        md._rotate("openrouter", ["x:free", "y:free", "z:free"], attempt)
    assert calls == ["x:free"]


def test_groq_request_too_large_shrinks_input_before_rotating(monkeypatch):
    """11 Aralık: gpt-oss-120b 'HTTP 413 Request too large' ile allam-2-7b'ye kaydı; önce girdi kısaltılır."""
    import json as _json
    from app import model_draft as md
    monkeypatch.setattr(md, "EXHAUSTED", {})
    monkeypatch.setenv("GROQ_API_KEY", "gk")
    monkeypatch.setenv("GROQ_MODEL", "buyuk")
    sizes = []

    def fake_post(url, body, headers, timeout=60):
        sizes.append(len(body["messages"][1]["content"]))
        if len(sizes) == 1:
            raise RuntimeError("Model çağrısı başarısız: HTTP 413 Request too large for model `buyuk` in organization `o` "
                               "service tier `on_demand` on tokens per minute (TPM): Limit 8000, Requested 20000")
        return {"choices": [{"message": {"content": _json.dumps({"seo_title": "T", "draft": "D"})}}]}
    monkeypatch.setattr(md, "_post", fake_post)
    payload = {"evidence": {"sources": [{"excerpt": "kelime " * 2000}]}}
    assert _json.loads(md.groq(payload))["draft"] == "D"
    assert len(sizes) == 2 and sizes[1] < sizes[0]


def test_gemini_liste_hatasi_kodu_ve_nedeni_yazar_anahtari_yazmaz(monkeypatch):
    import io
    import json
    import urllib.error
    import pytest
    from app import model_draft

    def ac(*a, **k):
        raise urllib.error.HTTPError("https://ornek.test", 400, "x", {}, io.BytesIO(json.dumps({"error": {"message": "API key not valid: gizli-deger"}}).encode()))
    monkeypatch.setattr(model_draft.urllib.request, "urlopen", ac)
    with pytest.raises(RuntimeError) as h:
        model_draft.gemini_models("gizli-deger")
    assert "HTTP 400 API key not valid" in str(h.value) and "gizli-deger" not in str(h.value)
