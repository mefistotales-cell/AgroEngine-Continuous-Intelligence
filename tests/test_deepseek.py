"""DeepSeek: yalnız açık izinle sıraya girer, bakiye tabanı altında istek göndermez, harcama denetimi günlük sınırı uygular."""
import json

import pytest

md = pytest.importorskip("app.model_draft")
mr = pytest.importorskip("app.model_router")


def test_order_requires_explicit_permission_and_never_promotes_claude():
    env = {"GROQ_API_KEY": "x", "DEEPSEEK_API_KEY": "y", "ANTHROPIC_API_KEY": "z"}
    assert mr.order(env) == ["groq"]  # sıfır harcama varsayılan: ücretli sağlayıcı yok
    assert mr.order(env | {"PAID_PROVIDERS": "deepseek"}) == ["deepseek", "groq"]  # editör kararı (11 Aralık): DeepSeek ilk
    assert mr.order(env | {"PAID_PROVIDERS": "deepseek,claude"}) == ["deepseek", "groq"]  # Claude yazmaya alınmaz
    assert mr.order({"GROQ_API_KEY": "x", "PAID_PROVIDERS": "deepseek"}) == ["groq"]  # anahtar yoksa yok
    assert mr.limits({})["deepseek"] == 300 and mr.limits({"MODEL_DAILY_LIMITS": "deepseek=5"})["deepseek"] == 5


def _bakiye(usd, uygun=True):
    return lambda url, headers: {"is_available": uygun, "balance_infos": [{"currency": "USD", "total_balance": usd}]}


def test_balance_floor_blocks_request(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    gonderilen = []
    for usd, uygun in (("1.50", True), ("12.00", False)):
        md.DEEPSEEK_BALANCE.clear()
        with pytest.raises(RuntimeError, match="bütçe sınırı"):
            md.deepseek({"a": 1}, get=_bakiye(usd, uygun), post=lambda *a, **k: gonderilen.append(a))
    assert gonderilen == []


def test_call_returns_json_and_balance_read_once(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    monkeypatch.delenv("DEEPSEEK_MODEL", raising=False)
    md.DEEPSEEK_BALANCE.clear()
    okuma, govde = [], []

    def get(url, headers):
        okuma.append(url)
        return _bakiye("12.00")(url, headers)

    def post(url, body, headers, timeout=60):
        govde.append((url, body))
        return {"choices": [{"message": {"content": json.dumps({"seo_title": "T", "draft": "D"})}}]}
    for _ in range(2):
        out = json.loads(md.deepseek({"a": 1}, get=get, post=post))
    assert out == {"seo_title": "T", "draft": "D"} and len(okuma) == 1
    assert govde[0][0].endswith("/chat/completions") and govde[0][1]["model"] == "deepseek-chat"
    assert govde[0][1]["response_format"] == {"type": "json_object"} and md.LAST_MODEL["deepseek"] == "deepseek-chat"
    md.DEEPSEEK_BALANCE.clear()


def test_spend_audit_allows_budgeted_deepseek_within_daily_limit():
    sa = pytest.importorskip("scripts.spend_audit")
    rows = [("2026-12-12", "deepseek", "deepseek-chat", True)] * 300 + [("2026-12-12", "groq", "m", True)]
    r = sa.audit(rows, "2026-12-08")
    assert r["billable_calls"] == [] and r["status"] == "bütçeli ücretli çağrı"
    r = sa.audit(rows + [("2026-12-12", "deepseek", "deepseek-chat", False)], "2026-12-08")
    assert len(r["billable_calls"]) == 1 and r["status"] == "ihlal"
    assert sa.audit([("2026-12-12", "ollama", "x", True)], "2026-12-08")["status"] == "ihlal"
