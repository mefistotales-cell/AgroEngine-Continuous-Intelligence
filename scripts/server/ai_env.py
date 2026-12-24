#!/usr/bin/env python3
"""Yapay zekâ ortam dosyasını (systemd EnvironmentFile) standart çıktıya yazar; Server bootstrap iş akışı bunu ssh'nin
standart girdisine bağlar, sunucuda /etc/agroengine/ai.env (640 root:agroengine) olur.

Değerler hiçbir zaman loga yazılmaz: standart hataya yalnız ad listesi gider. Kapalı sağlayıcılar (Mistral, SambaNova,
Ollama) taşınmaz; Claude anahtarı yalnız denetim için taşınır. Günlük çağrı sınırı yoktur, DeepSeek'in 2 USD bakiye tabanı kodda kalır
(MODEL_DAILY_LIMITS / DEEPSEEK_MIN_BALANCE_USD yalnız GitHub değişkeni tanımlıysa taşınır; yükseltme yapılmaz).
"""
import os
import re
import sys

ANAHTARLAR = ["GROQ_API_KEY", "OPENROUTER_API_KEY", "DEEPSEEK_API_KEY", "NANOGPT_API_KEY", "ANTHROPIC_API_KEY"]
# Sıra ve DeepSeek sınırları GitHub değişkenlerinden alınmaz; sunucuda sabit yazılır (editör, 14 Aralık 2026 15.56 TSİ):
# 23 Aralık 2026: yazan ve ikinci bakışla denetleyen DeepSeek. Gemini çıkarıldı, anahtarı sunucuya taşınmaz; Claude, Groq ve OpenRouter kodda
# kapalı (app/model_router.py KAPALI).
# 24 Aralık 2026: ilk iki denetçi aynı paketteki GLM 5.3 ve 5.4 (app/model_draft.py NANOGPT_DENETCI); ayrı ayar istemez. DeepSeek onlardan sonra denetler.
# NanoGPT paketindeki DeepSeek V4 Pro (editör, 23 Aralık 2026) yalnız yazı ve çözüm adımlarında yazar (cycle.sh YAZI_SIRASI); öteki
# adımlar DeepSeek'tedir: denetçi sınavında V4 Pro zor metinlerde 12 hatanın 7'sini yakaladı. DeepSeek cevap vermezse her adımda yedek
# olarak o dener (app/model_router.py YEDEK). Anahtar yoksa ya da paket biterse DeepSeek yazar.
# DeepSeek'in 2 USD bakiye tabanı kodda
# kalır (app/model_draft.py). MODEL_PROVIDER yazılmaz (sırayı değiştirir).
# Dış kaynak anahtarları (yapay zekâ değil; ücretsiz): aynı ortam dosyasına taşınır, yokluğu kurulumu durdurmaz.
DIS_KAYNAK = ["OPENALEX_API_KEY"]
AYARLAR = ["PAID_PROVIDERS",
           "GROQ_MODEL", "OPENROUTER_MODEL", "DEEPSEEK_MODEL", "ZERO_SPEND"]
SABIT = {"MODEL_USAGE_DB": "/var/lib/agroengine/model-usage.duckdb", "MODEL_ORDER": "deepseek",
         "PAID_PROVIDERS": "deepseek,nanogpt", "NANOGPT_MODEL": "deepseek/deepseek-v4-pro-0813"}
GECERLI = re.compile(r"^[A-Za-z0-9._:/@+=,-]+$")


def satirlar(env):
    out, kurulan, eksik = [], [], []
    for ad in ANAHTARLAR + DIS_KAYNAK + AYARLAR:
        deger = (env.get(ad) or "").strip()
        if not deger:
            if ad in ANAHTARLAR:
                eksik.append(ad)
            continue
        if not GECERLI.match(deger):
            raise SystemExit(f"{ad}: beklenmeyen karakter; ortam dosyası yazılmadı")
        if ad == "ZERO_SPEND" and deger.lower() in ("0", "false", "hayir"):
            raise SystemExit("ZERO_SPEND kapatılamaz (sıfır harcama kipi açık kalır)")
        out.append(f"{ad}={deger}")
        kurulan.append(ad)
    out = [x for x in out if x.split("=", 1)[0] not in SABIT]
    out += [f"{k}={v}" for k, v in SABIT.items()]
    kurulan = [k for k in kurulan if k not in SABIT] + list(SABIT)
    return out, kurulan, eksik


def main():
    out, kurulan, eksik = satirlar(os.environ)
    if not any(a in kurulan for a in ANAHTARLAR):
        raise SystemExit("hiçbir yapay zekâ anahtarı yok; ortam dosyası yazılmadı")
    sys.stdout.write("\n".join(out) + "\n")
    print("kurulan: " + ", ".join(kurulan), file=sys.stderr)
    print("eksik: " + (", ".join(eksik) or "yok"), file=sys.stderr)


if __name__ == "__main__":
    main()
