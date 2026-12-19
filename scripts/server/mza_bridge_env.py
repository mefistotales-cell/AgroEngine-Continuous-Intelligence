#!/usr/bin/env python3
"""Salt okunur MZA köprüsü ortam dosyası.

Standart çıktı systemd EnvironmentFile olur. Değer standart hataya ve günlüğe yazılmaz.
PUBLISH_BRIDGE her zaman off yazılır. API modülü bu depoda yoktur; MZA-Research-Core yolu verilir.
"""
import os
import re
import sys

TOKEN_RE = re.compile(r"^[A-Za-z0-9+/=_.~-]+$")
ROOT_RE = re.compile(r"^/[A-Za-z0-9._/-]+$")
SNAPSHOT = "/var/lib/agroengine/snapshot/research-readonly.duckdb"
APP_ROOT = "/opt/mza-research-core"
UVICORN_APP = "app.mza_read_api:app"
MIN_LEN = 40


def _jeton(ad, deger):
    deger = (deger or "").strip()
    if len(deger) < MIN_LEN or TOKEN_RE.fullmatch(deger) is None:
        raise SystemExit(f"{ad} geçersiz; ortam dosyası yazılmadı")
    return deger


def okuma_satirlari(token, app_root=APP_ROOT):
    token = _jeton("MZA_READ_TOKEN", token)
    root = (app_root or APP_ROOT).strip() or APP_ROOT
    if ROOT_RE.fullmatch(root) is None or ".." in root.split("/"):
        raise SystemExit("MZA_APP_ROOT geçersiz; ortam dosyası yazılmadı")
    return [
        f"MZA_READ_TOKEN={token}",
        f"MZA_ARCHIVE_SNAPSHOT={SNAPSHOT}",
        f"MZA_APP_ROOT={root}",
        f"MZA_UVICORN_APP={UVICORN_APP}",
        "PUBLISH_BRIDGE=off",
    ]


def tunel_satirlari(token):
    return [f"TUNNEL_TOKEN={_jeton('CF_TUNNEL_TOKEN', token)}"]


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "read":
        lines = okuma_satirlari(os.environ.get("MZA_READ_TOKEN", ""), os.environ.get("MZA_APP_ROOT") or APP_ROOT)
    elif cmd == "tunnel":
        lines = tunel_satirlari(os.environ.get("CF_TUNNEL_TOKEN", ""))
    else:
        raise SystemExit("kullanım: mza_bridge_env.py read|tunnel")
    sys.stdout.write("\n".join(lines) + "\n")
    print("köprü ortamı hazır; değer yazılmadı", file=sys.stderr)


if __name__ == "__main__":
    main()
