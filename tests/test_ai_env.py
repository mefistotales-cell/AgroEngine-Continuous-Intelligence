"""Sunucu yapay zekâ ortam dosyası: sıra DeepSeek, Groq, OpenRouter; DeepSeek sınırları kodda kalır."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ai_env", ROOT / "scripts" / "server" / "ai_env.py")
ai_env = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ai_env)


def test_sira_sabit_ve_sinirlar_degismez():
    out, _, _ = ai_env.satirlar({"GROQ_API_KEY": "g", "DEEPSEEK_API_KEY": "d", "OPENROUTER_API_KEY": "o",
                                 "MODEL_ORDER": "groq,openrouter", "MODEL_PROVIDER": "groq",
                                 "MODEL_DAILY_LIMITS": "deepseek=500", "DEEPSEEK_MIN_BALANCE_USD": "0",
                                 "GEMINI_API_KEY": "gizli", "GEMINI_MODEL": "m"})
    assert "MODEL_ORDER=deepseek" in out and "NANOGPT_MODEL=deepseek/deepseek-v4-pro-0813" in out
    assert not any("gemini" in x.lower() or "gizli" in x for x in out), "Gemini çıkarıldı (editör, 23 Aralık 2026): anahtarı sunucuya taşınmaz"
    assert "PAID_PROVIDERS=deepseek,nanogpt" in out
    assert not any(x.startswith(("MODEL_PROVIDER=", "MODEL_DAILY_LIMITS=", "DEEPSEEK_MIN_BALANCE_USD=")) for x in out)
    assert not any(x.startswith(("ANTHROPIC_API_KEY=", "MISTRAL_API_KEY=", "SAMBANOVA_API_KEY=", "OLLAMA_API_KEY=")) for x in out)


def test_yonlendirici_sirasi_deepseek_groq_openrouter():
    from app import model_router as mr
    env = {"MODEL_ORDER": "deepseek,groq,openrouter", "PAID_PROVIDERS": "deepseek",
           "DEEPSEEK_API_KEY": "d", "GROQ_API_KEY": "g", "OPENROUTER_API_KEY": "o", "ANTHROPIC_API_KEY": "a"}
    assert mr.order(env)[:3] == ["deepseek", "groq", "openrouter"]
    assert mr.limits(env) == {}  # günlük çağrı sınırı yok (editör, 22 Aralık 2026)


def test_saatlik_rapor_saglayici_sayilari():
    from app import stres_yurutucu as sy
    top = sy.yz_saglayici_toplam([{"saglayici": "groq", "model": "a", "cagri": 3, "basarili": 2},
                                  {"saglayici": "groq", "model": "b", "cagri": 1, "basarili": 1}])
    assert top["deepseek"] == [0, 0] and top["groq"] == [4, 3] and top["openrouter"] == [0, 0]
