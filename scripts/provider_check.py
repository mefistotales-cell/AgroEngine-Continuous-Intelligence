"""Yapay zekâ sağlayıcılarının bağlantı testi: anahtarı tanımlı her sağlayıcıya çok kısa bir istek gönderir.

Yanıt içeriği yazılmaz; yalnızca sağlayıcı, model, sonuç ve hata özeti. Anahtar değerleri hiçbir zaman yazılmaz.
"""
import json
import sys
import time

from app import model_draft as md
from app import model_router as router

SYSTEM = 'Return only this JSON and nothing else: {"ok": true}'


def check(name, call):
    started = time.monotonic()
    try:
        text = call({"ping": "AgroEngine bağlantı testi"}, SYSTEM)
        ok = json.loads(md._strip_fences(text)).get("ok") is True
        result = "çalışıyor" if ok else "yanıt beklenen biçimde değil"
    except Exception as e:  # her sağlayıcı ayrı denenir
        ok, result = False, f"{type(e).__name__}: {str(e)[:200]}"
    return {"provider": name, "model": md.LAST_MODEL.get(name), "ok": ok, "result": result,
            "seconds": round(time.monotonic() - started, 1)}


def main():
    configured = router.order()
    table = router.providers()
    results = [check(n, table[n]) for n in configured]
    for r in results:
        print(json.dumps(r, ensure_ascii=False))
    print(json.dumps({"configured": configured, "working": [r["provider"] for r in results if r["ok"]]}, ensure_ascii=False))
    return 0 if any(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
