"""CHIRPS günlük yağış: 81 il, 1981–2025 (GitHub Actions'ta çalışır).

Erişim kuralı: data.chc.ucsb.edu robots.txt'i bütün otomatik erişimi yasaklıyor
(``User-agent: *`` için ``Disallow: /``). İndirme yalnız ``config/iklim_ham_veri.json``
içindeki editör kararıyla yapılır; robots.txt yine her çalışmada okunur ve sonucu
manifeste yazılır. İstekler arasında en az ``bekleme_sn`` saniye beklenir.

Alt komutlar:
  kesif               dizin yapısını listeler (::notice:: satırları; veri indirmez)
"""
import argparse
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from app import robots_gate

KOK = Path(__file__).resolve().parent.parent
AYAR = KOK / "config" / "iklim_ham_veri.json"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"


def ayar():
    return json.loads(AYAR.read_text(encoding="utf-8"))["kaynaklar"]["chirps"]


def getir(url, zaman=120, deneme=3, azami_bekleme=600):
    """HTTP 429/503'te sunucunun Retry-After süresine uyar (yoksa 60, 120… sn); en çok ``deneme`` kez."""
    istek = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for i in range(deneme):
        try:
            with urllib.request.urlopen(istek, timeout=zaman) as y:
                return y.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == deneme - 1:
                raise
            ra = (e.headers.get("Retry-After") or "").strip()
            bekle = min(int(ra) if ra.isdigit() else 60 * (i + 1), azami_bekleme)
            print(f"::warning::{url} HTTP {e.code}; Retry-After={ra or '-'}; {bekle} sn bekleniyor")
            time.sleep(bekle)


def robots_durumu(url):
    """robots.txt okunur; (izinli_mi, gerekçe). Editör kararı ayrıca denetlenir."""
    kurallar = robots_gate.rules_for(url, getir)
    return kurallar.can_fetch(AGENT, url), kurallar.reason


def izin(url, a):
    izinli, neden = robots_durumu(url)
    if izinli:
        return f"robots izin veriyor ({neden})"
    karar = a.get("editor_karari") or {}
    if not karar.get("tarih") or not karar.get("metin"):
        raise SystemExit(f"{url}: robots.txt yasaklıyor ({neden}) ve editör kararı yok; indirilmedi.")
    return f"robots yasaklıyor ({neden}); editör kararı {karar['tarih']}"


def baglantilar(html):
    return sorted({h for h in re.findall(r'href="([^"?#]+)"', html) if not h.startswith(("/", "http", ".."))})


def kesif(a, derinlik=3):
    kok = a["indirme_koku"]
    print(f"::notice::{izin(kok, a)}")
    time.sleep(a["bekleme_sn"])
    kuyruk, gorulen = [(kok, 0)], 0
    while kuyruk and gorulen < 40:
        url, d = kuyruk.pop(0)
        try:
            html = getir(url).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            print(f"::warning::{url} HTTP {e.code}")
            continue
        gorulen += 1
        ogeler = baglantilar(html)
        print(f"::notice title=dizin {urllib.parse.urlsplit(url).path}::" + " | ".join(ogeler[:60]))
        if d < derinlik:
            for o in ogeler:
                if o.endswith("/") and re.search(r"daily|netcdf|p05|final|global|tifs|cogs|\d{4}/$", o, re.I):
                    kuyruk.append((urllib.parse.urljoin(url, o), d + 1))
        time.sleep(a["bekleme_sn"])


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m scripts.chirps_il")
    alt = p.add_subparsers(dest="komut", required=True)
    alt.add_parser("kesif")
    arg = p.parse_args(argv)
    if arg.komut == "kesif":
        kesif(ayar())


if __name__ == "__main__":
    main()
