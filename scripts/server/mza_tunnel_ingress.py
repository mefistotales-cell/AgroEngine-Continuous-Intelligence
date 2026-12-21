#!/usr/bin/env python3
"""Tünel girişi. Panel (http://127.0.0.1:8790, alan adıyla) ve/veya isteğe bağlı http://127.0.0.1:8788, sonda
http_status:404. Başka servis durdurur. Panel kuralı docs/PANEL_CANLIYA_ALMA.md Aşama 3'tür (21 Aralık 2026).

Yerel /etc/cloudflared/config.yml yoksa Cloudflare API'den okunur (GET). İkisi de yoksa durur.
Jeton günlüğe yazılmaz. Cloudflare'a yazılmaz.
"""
import json
import os
import re
import stat
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

IZINLI_SERVIS = "http://127.0.0.1:8788"
PANEL_SERVIS = "http://127.0.0.1:8790"
CATCHALL = "http_status:404"
YEREL_VARSAYILAN = Path("/etc/cloudflared/config.yml")
ORTAM_VARSAYILAN = Path("/etc/agroengine/cloudflare-ingress.env")
UZAK_ANAHTARLAR = ("CLOUDFLARE_API_TOKEN", "CF_ACCOUNT_ID", "CF_TUNNEL_ID")
HESAP_RE = re.compile(r"^[0-9a-fA-F]{32}$")
TUNEL_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
JETON_RE = re.compile(r"^[A-Za-z0-9_-]{20,}$")


class _YonlendirmeYok(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def kurallari_denetle(ingress):
    if not isinstance(ingress, list):
        raise SystemExit("HATA: ingress listesi yok")
    servisler = []
    for kural in ingress:
        if not isinstance(kural, dict) or not isinstance(kural.get("service"), str):
            raise SystemExit("HATA: ingress kuralı geçersiz")
        servis = kural["service"]
        if "8765" in servis or "8888" in servis or "0.0.0.0" in servis:
            raise SystemExit("HATA: ingress 8765, 8888 veya 0.0.0.0 içeriyor")
        servisler.append(servis)
    # İzinli: panel (8790) ve/veya isteğe bağlı köprü (8788), her biri en çok bir kez, sonda 404.
    # Yalnız AgroEngine kararı (21 Aralık 2026): panel tek başına, köprü kuralı olmadan da geçer.
    govde = servisler[:-1]
    if (
        not servisler
        or servisler[-1] != CATCHALL
        or not govde
        or len(set(govde)) != len(govde)
        or any(x not in (IZINLI_SERVIS, PANEL_SERVIS) for x in govde)
    ):
        raise SystemExit(
            "HATA: ingress yalnız http://127.0.0.1:8790 ve/veya http://127.0.0.1:8788 ve sonda http_status:404 olabilir"
        )
    for kural in ingress[:-1]:
        if kural["service"] == PANEL_SERVIS and not kural.get("hostname"):
            raise SystemExit("HATA: panel kuralı (8790) ayrı bir alan adıyla tanımlanmalı")
    son = ingress[-1]
    if son.get("hostname") or son.get("path"):
        raise SystemExit("HATA: catch-all kuralı yalnız http_status:404 olmalı")


def yerel_oku(yol):
    yol = Path(yol)
    if not yol.is_file():
        return None
    try:
        veri = yaml.safe_load(yol.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        raise SystemExit("HATA: yerel cloudflared yapılandırması okunamadı") from None
    if not isinstance(veri, dict) or not isinstance(veri.get("ingress"), list):
        raise SystemExit("HATA: yerel cloudflared yapılandırmasında ingress yok")
    return veri["ingress"]


def uzak_url(hesap, tunel):
    if HESAP_RE.fullmatch(hesap or "") is None:
        raise SystemExit("HATA: CF_ACCOUNT_ID geçersiz")
    if TUNEL_RE.fullmatch(tunel or "") is None:
        raise SystemExit("HATA: CF_TUNNEL_ID geçersiz")
    return f"https://api.cloudflare.com/client/v4/accounts/{hesap}/cfd_tunnel/{tunel}/configurations"


def _tam_sayi(deger):
    if isinstance(deger, bool):
        return None
    if isinstance(deger, int):
        return deger
    if isinstance(deger, str) and deger.isdigit():
        return int(deger)
    return None


def _result_info(payload):
    if not isinstance(payload, dict):
        return None
    bilgi = payload.get("result_info")
    if isinstance(bilgi, dict):
        return bilgi
    sonuc = payload.get("result")
    if isinstance(sonuc, dict) and isinstance(sonuc.get("result_info"), dict):
        return sonuc["result_info"]
    return None


def ingress_govdeden(payload):
    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise SystemExit("HATA: Cloudflare ingress yanıtı geçersiz")
    sonuc = payload.get("result")
    yapilandirma = sonuc.get("config") if isinstance(sonuc, dict) else None
    giris = yapilandirma.get("ingress") if isinstance(yapilandirma, dict) else None
    if not isinstance(giris, list):
        raise SystemExit("HATA: Cloudflare ingress kuralları yok")
    return giris


def _sonraki_sayfa(payload, sayfa, elde):
    """Sonraki sayfa numarası. Kesik liste şüphesinde durur. Sayfalama yoksa None."""
    bilgi = _result_info(payload)
    if bilgi is None:
        return None
    sayfalar = _tam_sayi(bilgi.get("total_pages"))
    toplam = _tam_sayi(bilgi.get("total_count"))
    imlec = bilgi.get("cursors") if isinstance(bilgi.get("cursors"), dict) else {}
    if isinstance(sayfalar, int) and sayfalar > sayfa:
        return sayfa + 1
    if imlec.get("after") or imlec.get("next"):
        raise SystemExit("HATA: ingress listesi eksik; kurulum durdu")
    if isinstance(toplam, int) and elde < toplam:
        raise SystemExit("HATA: ingress listesi eksik; kurulum durdu")
    if sayfalar is None and toplam is None:
        raise SystemExit("HATA: ingress listesi eksik; kurulum durdu")
    return None


def varsayilan_ac(istek, timeout=20):
    return urllib.request.build_opener(_YonlendirmeYok).open(istek, timeout=timeout)


def _govde_oku(hesap, tunel, jeton, sayfa, ac):
    adres = uzak_url(hesap, tunel)
    if sayfa > 1:
        adres = adres + "?page=" + str(sayfa)
    istek = urllib.request.Request(
        adres,
        method="GET",
        headers={"Authorization": "Bearer " + jeton, "Accept": "application/json"},
    )
    try:
        with (ac or varsayilan_ac)(istek, timeout=20) as yanit:
            durum = getattr(yanit, "status", None)
            if durum is None:
                durum = getattr(yanit, "code", None)
            if durum is not None and int(durum) != 200:
                raise SystemExit("HATA: Cloudflare ingress okunamadı")
            ham = yanit.read()
    except SystemExit:
        raise
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError):
        raise SystemExit("HATA: Cloudflare ingress okunamadı") from None
    try:
        return json.loads(ham.decode())
    except (UnicodeError, json.JSONDecodeError, AttributeError):
        raise SystemExit("HATA: Cloudflare ingress yanıtı geçersiz") from None


def uzak_oku(hesap, tunel, jeton, ac=None):
    """result.config.ingress dizisinin tamamı. Sayfa varsa hepsi okunur; kesikse durulur."""
    if JETON_RE.fullmatch(jeton or "") is None:
        raise SystemExit("HATA: CLOUDFLARE_API_TOKEN geçersiz")
    kurallar = []
    sayfa = 1
    while sayfa <= 20:
        govde = _govde_oku(hesap, tunel, jeton, sayfa, ac)
        kurallar.extend(ingress_govdeden(govde))
        sonraki = _sonraki_sayfa(govde, sayfa, len(kurallar))
        if sonraki is None:
            return kurallar
        sayfa = sonraki
    raise SystemExit("HATA: ingress listesi eksik; kurulum durdu")


def _ortam_dosyasi(yol):
    yol = Path(yol)
    if not yol.is_file():
        return {}
    if stat.S_IMODE(yol.stat().st_mode) != 0o600:
        raise SystemExit("HATA: cloudflare-ingress.env kipi 0600 değil")
    out = {}
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if not satir or satir.startswith("#") or "=" not in satir:
            continue
        anahtar, deger = satir.split("=", 1)
        if anahtar in UZAK_ANAHTARLAR:
            out[anahtar] = deger.strip()
    return out


def ortam_degerleri(cevre, dosya=None):
    birlesik = _ortam_dosyasi(dosya) if dosya is not None else {}
    for anahtar in UZAK_ANAHTARLAR:
        deger = (cevre.get(anahtar) or "").strip()
        if deger:
            birlesik[anahtar] = deger
    return birlesik


def ingress_ortam_satirlari(cevre):
    degerler = {ad: (cevre.get(ad) or "").strip() for ad in UZAK_ANAHTARLAR}
    dolu = [ad for ad in UZAK_ANAHTARLAR if degerler[ad]]
    eksik = [ad for ad in UZAK_ANAHTARLAR if not degerler[ad]]
    if not dolu:
        return []
    if eksik:
        raise SystemExit("HATA: " + ", ".join(eksik) + " eksik; uzak ingress ortamı yazılmadı")
    if JETON_RE.fullmatch(degerler["CLOUDFLARE_API_TOKEN"]) is None:
        raise SystemExit("HATA: CLOUDFLARE_API_TOKEN geçersiz; ortam dosyası yazılmadı")
    if HESAP_RE.fullmatch(degerler["CF_ACCOUNT_ID"]) is None:
        raise SystemExit("HATA: CF_ACCOUNT_ID geçersiz; ortam dosyası yazılmadı")
    if TUNEL_RE.fullmatch(degerler["CF_TUNNEL_ID"]) is None:
        raise SystemExit("HATA: CF_TUNNEL_ID geçersiz; ortam dosyası yazılmadı")
    return [f"{ad}={degerler[ad]}" for ad in UZAK_ANAHTARLAR]


def denetle(config_yolu, cevre, ac=None, ortam_yolu=None):
    """Yerel dosya varsa onu, yoksa uzak tüneli denetler. İkisi de yoksa durur."""
    giris = yerel_oku(config_yolu)
    ortam = ortam_degerleri(cevre, ortam_yolu)
    eksik = [ad for ad in UZAK_ANAHTARLAR if not ortam.get(ad)]
    if giris is not None:
        kurallari_denetle(giris)
        if not eksik:
            kurallari_denetle(uzak_oku(ortam["CF_ACCOUNT_ID"], ortam["CF_TUNNEL_ID"], ortam["CLOUDFLARE_API_TOKEN"], ac))
        elif any(ortam.get(ad) for ad in UZAK_ANAHTARLAR):
            raise SystemExit("HATA: uzak doğrulama için eksik: " + ", ".join(eksik))
        return
    if eksik:
        raise SystemExit(
            "HATA: yerel cloudflared yapılandırması yok (" + str(config_yolu) + "); uzak doğrulama için eksik: " + ", ".join(eksik)
        )
    kurallari_denetle(uzak_oku(ortam["CF_ACCOUNT_ID"], ortam["CF_TUNNEL_ID"], ortam["CLOUDFLARE_API_TOKEN"], ac))


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    if len(argv) > 1 and argv[1] == "ortam":
        satirlar = ingress_ortam_satirlari(os.environ)
        if satirlar:
            sys.stdout.write("\n".join(satirlar) + "\n")
            print("uzak tünel doğrulama ortamı hazır; değer yazılmadı", file=sys.stderr)
        else:
            print("uzak tünel doğrulama bilgisi yok; değer yazılmadı", file=sys.stderr)
        return
    if len(argv) > 1:
        raise SystemExit("kullanım: mza_tunnel_ingress.py [ortam]")
    denetle(
        Path(os.environ.get("MZA_CLOUDFLARED_CONFIG", str(YEREL_VARSAYILAN))),
        os.environ,
        ortam_yolu=Path(os.environ.get("MZA_INGRESS_ENV", str(ORTAM_VARSAYILAN))),
    )
    print("tünel girişi doğrulandı")


if __name__ == "__main__":
    main()
