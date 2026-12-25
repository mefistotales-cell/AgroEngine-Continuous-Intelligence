"""Sunucudaki yerel yapay zekâ modeli (Qwen4 35B, llama-server): anahtar, ücret ve dış bağlantı yoktur.

Ayrı servistir (deploy/systemd/agroengine-yerel-model.service) ve yalnız 127.0.0.1 üzerinde dinler. Ücretli sağlayıcıların hepsi kapalıyken
(bakiye, paket sınırı, erişim) yazı motorları bununla çalışır; biri açılınca sıra ona döner (scripts/server/cycle.sh, `--gerek`). Model yavaştır:
aynı anda tek istek alır, bu yüzden az yazı ve uzun süre verilir. Kurulum: scripts/server/yerel_model_kur.sh.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

V2_KATMAN = "Yapay zekâ analiz katmanı"
AD, MODEL = "yerel", "qwen4-35b (sunucuda)"
ADRES = "http://127.0.0.1:8099"
CAGRI_SN, EN_COK_CIKTI = 1800, 6000


def calisiyor() -> bool:
    try:
        with urllib.request.urlopen(ADRES + "/health", timeout=5) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def sor(payload, system=None) -> str:
    """Çalışan yerel modele tek istek; JSON metni döner. Hata RuntimeError (model_router sağlayıcı sözleşmesi)."""
    from app import model_draft as md
    md.LAST_MODEL[AD] = MODEL
    govde = {"messages": [{"role": "system", "content": system or md.SYSTEM}, {"role": "user", "content": md._metin(payload)}], "temperature": 0.6, "top_p": 0.95, "top_k": 20,
             "max_tokens": EN_COK_CIKTI, "response_format": {"type": "json_object"}, "chat_template_kwargs": {"enable_thinking": False}}
    istek = urllib.request.Request(ADRES + "/v1/chat/completions", data=json.dumps(govde).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(istek, timeout=CAGRI_SN) as r:
            secim = json.load(r)["choices"][0]
        metin = secim["message"]["content"] or ""
    except urllib.error.HTTPError as h:  # gövdedeki neden (ör. bağlam sınırı) olmadan kayıt yalnız "400" diyordu
        raise RuntimeError(f"yerel model: HTTP {h.code}: {h.read(600).decode('utf-8', 'replace')[:300]}") from None
    except (OSError, ValueError, KeyError, IndexError, TypeError) as h:
        raise RuntimeError(f"yerel model: {type(h).__name__}: {str(h)[:120]}") from None
    if secim.get("finish_reason") == "length":
        raise RuntimeError("yerel model: yanıt çıktı sınırında kesildi")
    return md._json_object(metin, AD, MODEL)


def secili() -> bool:
    """Bu adım yalnız yerel modelle mi çalışıyor? Bağlamı 24.576 birimdir: büyük istek gönderen motor isteğini küçültür."""
    return (os.environ.get("MODEL_ORDER") or "").strip() == AD


def acik(ad: str) -> bool:
    """Ücretli sağlayıcı şu an iş alır mı? Bekletme ve bakiye tabanı istek gönderilmeden okunur; okunamayan bakiye kapalı sayılır."""
    from app import model_draft as md, model_router
    if model_router.cooling(ad):
        return False
    if ad != "deepseek":
        return True
    try:
        bakiye = md.deepseek_balance(os.environ.get("DEEPSEEK_API_KEY"))
    except RuntimeError:
        return False
    return bakiye is not None and bakiye >= float(os.environ.get("DEEPSEEK_MIN_BALANCE_USD") or 2)


def gerek() -> bool:
    """Yerel model bu döngüde yazsın mı: sıradaki sağlayıcıların hiçbiri iş almıyor ve model ayakta."""
    from app import model_router
    return calisiyor() and not any(acik(ad) for ad in model_router.order() if ad != AD)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Yerel model gerekiyor mu (çıkış 0: evet, 3: hayır)")
    p.add_argument("--gerek", action="store_true", required=True)
    p.parse_args(argv)
    evet = gerek()
    print("yerel model: " + ("ücretli sağlayıcılar kapalı, yazılar sunucudaki modelle" if evet else "gerekmiyor ya da kurulu değil"))
    return 0 if evet else 3


if __name__ == "__main__":
    sys.exit(main())
