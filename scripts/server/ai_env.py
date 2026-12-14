#!/usr/bin/env python3
"""Yapay zekâ ortam dosyasını (systemd EnvironmentFile) standart çıktıya yazar; Server bootstrap iş akışı bunu ssh'nin
standart girdisine bağlar, sunucuda /etc/agroengine/ai.env (640 root:agroengine) olur.

Değerler hiçbir zaman loga yazılmaz: standart hataya yalnız ad listesi gider. Ücretli ya da kapalı sağlayıcılar
(Anthropic/Claude, Mistral, SambaNova, Ollama) taşınmaz. DeepSeek sınırları kodda kalır: günlük 60 çağrı ve 2 USD taban
(MODEL_DAILY_LIMITS / DEEPSEEK_MIN_BALANCE_USD yalnız GitHub değişkeni tanımlıysa taşınır; yükseltme yapılmaz).
"""
import os
import re
import sys

ANAHTARLAR = ["GROQ_API_KEY", "OPENROUTER_API_KEY", "DEEPSEEK_API_KEY", "GEMINI_API_KEY"]
AYARLAR = ["PAID_PROVIDERS", "MODEL_ORDER", "MODEL_PROVIDER", "MODEL_DAILY_LIMITS", "DEEPSEEK_MIN_BALANCE_USD",
           "GROQ_MODEL", "OPENROUTER_MODEL", "DEEPSEEK_MODEL", "GEMINI_MODEL", "ZERO_SPEND"]
SABIT = {"MODEL_USAGE_DB": "/var/lib/agroengine/model-usage.duckdb"}
GECERLI = re.compile(r"^[A-Za-z0-9._:/@+=,-]+$")


def satirlar(env):
    out, kurulan, eksik = [], [], []
    for ad in ANAHTARLAR + AYARLAR:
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
    out += [f"{k}={v}" for k, v in SABIT.items()]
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
