#!/usr/bin/env python3
"""Yayın kapısı (editör, 16 Aralık 2026), iş akışına bağlı hali.

Sunucuya kod kurulumu (bootstrap `deploy`) yalnız şu dört koşul birlikte sağlanınca yapılır:

1. `release` girdisi bir kod yayını etiketidir: `v<rakam>...` veya `surum-<rakam>...`.
   Veri yayınları (`archive-*`, `veri-*`, `archive/*`) kod yayını sayılmaz.
2. Bu etiketle GitHub'da yayımlanmış bir yayın (release) vardır: taslak değil, ön sürüm değil.
3. Etiketin commit'i main'dedir (main'in kendisi ya da atası). main dışı dal kurulamaz (denetim B04).
4. Editör onayı: `confirm` alanına etiket adı aynen yazılmıştır.

Geçerse kurulacak commit GITHUB_OUTPUT'a `deploy_ref=<sha>` olarak yazılır; sunucu main'in ucuna değil,
o yayın etiketinin commit'ine eşitlenir. Bir koşul tutmazsa çıkış 1 ve kurulum yapılmaz (fail-closed).
Ağ/API hatası da kapıyı kapatır. Anahtar yazdırılmaz.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

KOD_ETIKETI = re.compile(r"^(v|surum-)[0-9][0-9A-Za-z._-]*$")
API = "https://api.github.com"


class KapiKapali(Exception):
    """Yayın kapısı geçilmedi."""


def _get(yol: str, token: str) -> dict:
    istek = urllib.request.Request(
        API + yol,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "agroengine-yayin-kapisi",
        },
    )
    try:
        with urllib.request.urlopen(istek, timeout=30) as yanit:
            return json.loads(yanit.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {}
        raise KapiKapali(f"GitHub API hatası ({exc.code}) {yol.split('?')[0]}") from None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise KapiKapali(f"GitHub API'ye ulaşılamadı: {type(exc).__name__}") from None


def denetle(etiket: str, onay: str, depo: str, main_sha: str, getir) -> str:
    """Dört koşulu sırayla denetler; geçerse kurulacak commit'i döndürür."""
    etiket = (etiket or "").strip()
    if not etiket:
        raise KapiKapali("deploy için 'release' alanına yayın etiketi yazılmalı (ör. v2026.12.21)")
    if not KOD_ETIKETI.match(etiket):
        raise KapiKapali(f"'{etiket}' kod yayını etiketi değil (v... veya surum-...); veri yayınları kurulamaz")
    yayin = getir(f"/repos/{depo}/releases/tags/{urllib.parse.quote(etiket, safe='')}")
    if not yayin:
        raise KapiKapali(f"'{etiket}' etiketli bir GitHub yayını yok; önce yayın yayımlanır")
    if yayin.get("draft"):
        raise KapiKapali(f"'{etiket}' yayını taslak; yayımlanmamış yayın kurulamaz")
    if yayin.get("prerelease"):
        raise KapiKapali(f"'{etiket}' ön sürüm (pre-release); kurulamaz")
    commit = getir(f"/repos/{depo}/commits/{urllib.parse.quote(etiket, safe='')}")
    sha = (commit or {}).get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise KapiKapali(f"'{etiket}' etiketinin commit'i çözülemedi")
    if not main_sha:
        raise KapiKapali("main commit'i bilinmiyor")
    if sha != main_sha:
        fark = getir(f"/repos/{depo}/compare/{sha}...{main_sha}")
        if (fark or {}).get("status") not in ("ahead", "identical"):
            raise KapiKapali(f"'{etiket}' ({sha[:7]}) main'de değil; yalnız main'deki yayın kurulur")
    if (onay or "").strip() != etiket:
        raise KapiKapali(f"editör onayı yok: 'confirm' alanına etiket adı aynen yazılmalı ({etiket})")
    return sha


def main() -> int:
    etiket = os.environ.get("RELEASE", "")
    try:
        token = os.environ.get("GH_TOKEN", "")
        if not token:
            raise KapiKapali("GH_TOKEN yok")
        sha = denetle(
            etiket,
            os.environ.get("CONFIRM", ""),
            os.environ.get("GITHUB_REPOSITORY", ""),
            os.environ.get("MAIN_SHA", ""),
            lambda yol: _get(yol, token),
        )
    except KapiKapali as exc:
        print(f"::error::Yayın kapısı kapalı: {exc}. Kurulum yapılmadı.", file=sys.stderr)
        return 1
    cikti = os.environ.get("GITHUB_OUTPUT")
    if cikti:
        with open(cikti, "a", encoding="utf-8") as f:
            f.write(f"deploy_ref={sha}\n")
    print(f"Yayın kapısı açık: {etiket.strip()} → {sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
