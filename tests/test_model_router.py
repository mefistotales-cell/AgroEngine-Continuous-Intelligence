import json
from datetime import datetime, timedelta, timezone

import pytest

from app import model_router as r

GOOD = json.dumps({"seo_title": "T", "draft": "D"})


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    for k in ("MODEL_ORDER", "MODEL_PROVIDER", "MODEL_DAILY_LIMITS", "MODEL_USAGE_DB", "ANTHROPIC_API_KEY",
              "GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "OLLAMA_API_KEY", "OLLAMA_HOST", "ZERO_SPEND", "CLAUDE_REVIEW",
              "PAID_PROVIDERS", "DEEPSEEK_API_KEY", "MISTRAL_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    r.USAGE.clear()


def test_order_uses_only_configured_and_preferred_first(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    assert r.order() == ["groq"]  # Gemini varsayılan sırada yok (editör, 23 Aralık 2026); açıkken adıyla istenirse çalışır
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
    assert r.limits({}) == {}  # editör kararı: hiçbir sağlayıcıda günlük çağrı sınırı yok
    assert r.limits({"MODEL_DAILY_LIMITS": "claude=50"})["claude"] == 50


def test_zero_spend_default_blocks_billable_even_when_requested(monkeypatch):
    env = {"ANTHROPIC_API_KEY": "c", "OLLAMA_API_KEY": "o", "GROQ_API_KEY": "q"}
    assert r.zero_spend({}) is True
    assert r.order(env) == ["groq"]
    assert r.order(env | {"MODEL_PROVIDER": "claude"}) == ["groq"]
    assert r.order(env | {"MODEL_ORDER": "ollama,claude"}) == []
    assert r.order(env | {"ZERO_SPEND": "0", "MODEL_PROVIDER": "claude"})[0] == "claude"


def test_claude_denetler_yazmaz_gemini_denetci_degil():
    env = {"ANTHROPIC_API_KEY": "c", "GROQ_API_KEY": "q", "GEMINI_API_KEY": "g"}
    assert r.order(env) == ["groq"]        # Claude yazmaz
    assert r.review_order(env | {"CLAUDE_REVIEW": "0"}) == ["groq"]
    assert r.review_order(env) == ["claude", "groq"]  # kapalı değilse Claude denetler
    assert r.review_order({"GROQ_API_KEY": "q"}) == ["groq"]


def test_ollama_not_in_default_order_but_selectable(monkeypatch):
    from app import model_router as mr
    assert "ollama" not in mr.DEFAULT_ORDER
    assert mr.DEFAULT_ORDER[0] == "deepseek" and mr.DEFAULT_ORDER[-1] == "claude"
    env = {"OLLAMA_API_KEY": "x", "GROQ_API_KEY": "y", "ZERO_SPEND": "0"}  # Ollama yalnızca sıfır harcama kapalıyken
    assert mr.order(env) == ["groq"]
    assert mr.order(env | {"MODEL_PROVIDER": "ollama"})[0] == "ollama"
    assert mr.order(env | {"MODEL_ORDER": "ollama,groq"}) == ["ollama", "groq"]


def test_deepseek_first_only_with_explicit_permission_and_key():
    """Editör kararı (11 Aralık 2026): DeepSeek ilk sırada; izin ya da anahtar yoksa sıra eskisi gibi ücretsizlerle başlar."""
    env = {"GROQ_API_KEY": "q", "OPENROUTER_API_KEY": "o", "DEEPSEEK_API_KEY": "d"}
    assert r.order(env) == ["groq", "openrouter"]  # PAID_PROVIDERS yok: sıfır harcama
    assert r.order(env | {"PAID_PROVIDERS": "deepseek"}) == ["deepseek", "groq", "openrouter"]
    assert r.order({k: v for k, v in env.items() if k != "DEEPSEEK_API_KEY"} | {"PAID_PROVIDERS": "deepseek"}) == ["groq", "openrouter"]
    assert "mistral" not in r.DEFAULT_ORDER


def test_deepseek_daily_cap_falls_back_to_free(monkeypatch):
    for k, v in {"GROQ_API_KEY": "q", "DEEPSEEK_API_KEY": "d", "PAID_PROVIDERS": "deepseek", "MODEL_DAILY_LIMITS": "deepseek=1"}.items():
        monkeypatch.setenv(k, v)
    table = {"deepseek": lambda p: GOOD, "groq": lambda p: GOOD}
    assert r.route({}, table) == GOOD and r.USAGE[-1]["provider"] == "deepseek"
    assert r.route({}, table) == GOOD and r.USAGE[-1]["provider"] == "groq"  # günlük sınır doldu
def test_breaker_skips_provider_after_payment_error_until_success(monkeypatch):
    """11 Aralık: Mistral 3 günde 177 kez HTTP 402 aldı; kayıtlı hesap düzeyi engel bekleme süresince çağrıyı keser."""
    monkeypatch.setenv("GROQ_API_KEY", "q")
    monkeypatch.setenv("OPENROUTER_API_KEY", "o")
    monkeypatch.setenv("MODEL_ORDER", "openrouter,groq")
    calls = []

    def paid(p):
        calls.append("openrouter")
        raise RuntimeError("openrouter: kullanılabilir model kalmadı — a: Model çağrısı başarısız: HTTP 402 | b: Model çağrısı başarısız: HTTP 402")
    table = {"openrouter": paid, "groq": lambda p: GOOD}
    assert r.route({}, table) == GOOD and r.route({}, table) == GOOD
    assert calls == ["openrouter"]  # ikinci çalışmada beklemede, çağrılmadı
    until, reason = r.cooling("openrouter")
    assert "402" in reason and until > datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=23)
    r.record("openrouter", True)  # başarı (ör. kredi eklendi, MODEL_ORDER ile denendi) beklemeyi kaldırır
    assert r.cooling("openrouter") is None


def test_breaker_rules():
    ts = datetime(2026, 12, 11, 9, 50)
    assert r.block_until("HTTP 429 Rate limit exceeded: free-models-per-day", ts) == datetime(2026, 12, 12)
    assert r.block_until("a: HTTP 402 | b: HTTP 402", ts) == ts + timedelta(hours=r.BREAKER_H)
    assert r.block_until("a: HTTP 402 | b: HTTP 429 Rate limit reached", ts) is None  # karışık: geçici olabilir
    assert r.block_until("HTTP 413 Request too large", ts) is None
    assert r.block_until("", ts) is None


def test_breaker_reads_persisted_history(monkeypatch, tmp_path):
    pytest.importorskip("duckdb")
    monkeypatch.setenv("MODEL_USAGE_DB", str(tmp_path / "u.duckdb"))
    r.record("mistral", False, "mistral: kullanılabilir model kalmadı — m: Model çağrısı başarısız: HTTP 402")
    r.USAGE.clear()  # yeni çalışma: bekleme veritabanından okunur
    assert r.cooling("mistral")[1] == "HTTP 402 ödeme"
    later = datetime.now(timezone.utc) + timedelta(hours=r.BREAKER_H + 1)
    assert r.cooling("mistral", later) is None


def test_daily_free_quota_is_not_retried_as_rate_limit():
    assert not r.rate_limited("Model çağrısı başarısız: HTTP 429 Rate limit exceeded: free-models-per-day. Add 10 credits")
    assert r.rate_limited("Model çağrısı başarısız: HTTP 429 Rate limit reached ... tokens per minute")


DOLU = "Model çağrısı başarısız: HTTP 429 Rate limit reached on tokens per minute (TPM): Limit 8000, Used 5462, Requested 6089. Please try again in %s."


def test_dakikalik_kota_soylenen_sure_kadar_beklenir(monkeypatch):
    """22 Aralık 2026: bir kez denenip bırakılan denetim yüzünden süzgeci geçmiş yazılar panele ulaşmadı."""
    monkeypatch.setenv("GROQ_API_KEY", "q")
    beklenen, hatalar = [], [DOLU % "26.6s", DOLU % "850ms", DOLU % "2m5s"]
    monkeypatch.setattr(r.time, "sleep", beklenen.append)

    def groq(p):
        if hatalar:
            raise RuntimeError(hatalar.pop(0))
        return GOOD
    assert r.route({}, {"groq": groq}) == GOOD
    assert beklenen == [27.6, 1.85, r.RETRY_WAIT_S]


def test_dakikalik_kotasi_dolan_model_yerine_oteki_beklemeden_denenir():
    from app import model_draft as md
    denenen = []

    def dene(model):
        denenen.append(model)
        if model != "b":
            raise RuntimeError(DOLU % "20s")
        return GOOD
    md.EXHAUSTED.pop("deneme", None)
    assert md._rotate("deneme", ["a", "b", "zayif"], dene, yedek=("a", "b")) == GOOD and denenen == ["a", "b"]
    with pytest.raises(RuntimeError, match="try again in 20s"):
        md._rotate("deneme", ["a", "zayif"], dene, yedek=("a", "b"))
    assert "zayif" not in denenen and not md.EXHAUSTED["deneme"], "kalitesi ölçülmemiş modele kayılmaz, model gün boyu elenmez"


def test_bekleme_suresi_uzun_hesap_adiyla_kesilmez(monkeypatch):
    import io
    import urllib.error
    from app import model_draft as md
    ileti = ("Rate limit reached for model `openai/gpt-oss-20b` in organization `org_00000000000000000000000000` service tier `on_demand` on tokens per minute (TPM): "
             "Limit 8000, Used 5462, Requested 6089. Please try again in 26.632499999s.")

    def ac(istek, timeout):
        raise urllib.error.HTTPError(istek.full_url, 429, "x", {}, io.BytesIO(json.dumps({"error": {"message": ileti}}).encode()))
    monkeypatch.setattr(md.urllib.request, "urlopen", ac)
    with pytest.raises(RuntimeError) as h:
        md._post("https://ornek.test", {}, {})
    assert "org_" not in str(h.value) and 27 < r.bekleme_suresi(str(h.value)) < 28 and md.DAKIKALIK.search(str(h.value))


def test_editorun_kapattigi_saglayici_hicbir_sirada_yok(monkeypatch):
    monkeypatch.delenv("MODEL_KAPALI")
    env = {"ANTHROPIC_API_KEY": "c", "GROQ_API_KEY": "q", "OPENROUTER_API_KEY": "o", "DEEPSEEK_API_KEY": "d", "PAID_PROVIDERS": "deepseek",
           "GEMINI_API_KEY": "g", "MODEL_ORDER": "deepseek,gemini,groq,openrouter"}
    assert r.order(env) == ["deepseek"] and r.review_order(env) == ["deepseek"], "Gemini ayarda adı geçse de çağrılmaz"
    assert r.autonomous_order({k: v for k, v in env.items() if k != "MODEL_ORDER"}) == ["deepseek"]


@pytest.mark.parametrize("kota, bekler", [("GenerateRequestsPerMinutePerProjectPerModel-FreeTier", True), ("GenerateRequestsPerDayPerProjectPerModel-FreeTier", False)])
def test_gemini_dakikalik_sinirda_beklenir_gunlukte_sonraki_modele_gecilir(monkeypatch, kota, bekler):
    """Gemini iki sınırda da "exceeded your current quota" der; dakikalık dolunca model bütün adım boyunca atlanıyordu."""
    import io
    import urllib.error
    from app import model_draft as md
    govde = {"error": {"code": 429, "message": "You exceeded your current quota, please check your plan and billing details.", "details": [
        {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [{"quotaId": kota}]},
        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "22s"}]}}

    def ac(*a, **k):
        raise urllib.error.HTTPError("https://ornek.test", 429, "x", {}, io.BytesIO(json.dumps(govde).encode()))
    monkeypatch.setattr(md.urllib.request, "urlopen", ac)
    with pytest.raises(RuntimeError) as h:
        md._post("https://ornek.test", {}, {})
    hata = str(h.value)
    assert r.rate_limited(hata) is bekler and bool(md.ROTATE.search(hata)) is not bekler
    assert not bekler or r.bekleme_suresi(hata) == 23


@pytest.mark.parametrize("sira, claude_calisir, beklenen", [
    (["claude", "deepseek"], True, ("claude", True)), (["claude", "deepseek"], False, ("deepseek", False)), (["deepseek"], True, ("deepseek", False))])
def test_denetci_once_baska_saglayici_yoksa_yazanin_ikinci_bakisi(monkeypatch, sira, claude_calisir, beklenen):
    monkeypatch.setattr(r, "review_order", lambda env=None: sira)
    yonerge = {}

    def sor(yuk, system=None, validate=None, _names=(), exclude=()):
        ad = [n for n in _names if n not in exclude][0]
        yonerge[ad] = system
        if ad == "claude" and not claude_calisir:
            raise RuntimeError("HTTP 529")
        return ad
    assert r.denet(sor, {}, "yönerge", None, "deepseek") == beklenen
    assert "savunmuyorsun" in yonerge["deepseek"] if "deepseek" in yonerge else True



def test_kullanim_kaydi_acilamazsa_cagri_durmaz(monkeypatch, tmp_path, capsys):
    duckdb = pytest.importorskip("duckdb")
    from app import consistency

    def acilmaz(*a, **k):
        raise duckdb.ConnectionException("başka bağlantı açık")
    monkeypatch.setenv("MODEL_USAGE_DB", str(tmp_path / "a.duckdb"))
    monkeypatch.setattr(consistency, "connect_archive_db", acilmaz)
    monkeypatch.setattr(r.time, "sleep", lambda s: None)
    assert r.record("groq", True)["ok"] and r.USAGE[-1]["provider"] == "groq"
    assert r.used_today("groq", r.USAGE[-1]["day"]) == 1 and r.cooling("groq") is None
    assert "kullanım kaydı açılamadı" in capsys.readouterr().out
