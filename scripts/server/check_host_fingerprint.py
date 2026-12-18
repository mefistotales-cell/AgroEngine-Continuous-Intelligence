#!/usr/bin/env python3
"""Sunucu parmak izi. FINGERPRINT boşsa veya SEEN ile eşleşmezse çıkış 1. Değer yazılmaz."""
import os
import sys


def denetle(beklenen, gorulen):
    beklenen = (beklenen or "").strip()
    gorulen = (gorulen or "").strip()
    if not beklenen:
        raise SystemExit("HATA: SERVER_HOST_FINGERPRINT eksik")
    if gorulen != beklenen:
        raise SystemExit("HATA: sunucu parmak izi beklenenle uyuşmuyor")


def main():
    try:
        denetle(os.environ.get("FINGERPRINT", ""), os.environ.get("SEEN", ""))
    except SystemExit as exc:
        print(exc.code if isinstance(exc.code, str) else "HATA: parmak izi doğrulanamadı", file=sys.stderr)
        raise SystemExit(1) from None
    print("sunucu parmak izi eşleşti")


if __name__ == "__main__":
    main()
