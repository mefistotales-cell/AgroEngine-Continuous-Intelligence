#!/usr/bin/env python3
"""ERA5-Land saatlik ham verisi: GitHub Release ekinden indir ya da yerel dosyaları manifestle doğrula.

Ham ZIP'ler main dalına girmez; `veri-era5-land-saatlik` sürümünün ekleri olarak durur. Liste, bayt ve SHA-256
`datasets/iklim/era5land_saatlik/manifest.json` içindedir. Dosyalar akışla okunur (belleğe bütünüyle alınmaz),
inmiş ve özeti tutan dosya yeniden indirilmez, yarım kalan indirme baştan alınır.

    python scripts/era5land_saatlik_getir.py getir ÇIKTI_DİZİNİ [--yil 2015]
    python scripts/era5land_saatlik_getir.py dogrula DİZİN       # her manifest dosyası DİZİN/<dosya> yolunda
"""
import argparse
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "datasets" / "iklim" / "era5land_saatlik" / "manifest.json"
PARCA = 1 << 20


def manifest(yol=MANIFEST):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def ozet(yol):
    h, n = hashlib.sha256(), 0
    with open(yol, "rb") as f:
        while b := f.read(PARCA):
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


def tutar(yol, kayit):
    yol = Path(yol)
    return yol.is_file() and yol.stat().st_size == kayit["bayt"] and ozet(yol) == (kayit["sha256"], kayit["bayt"])


def dogrula(dizin, m=None):
    """(tutan yollar, sorunlar). Sorun: eksik ya da özeti/baytı tutmayan dosya."""
    m = m or manifest()
    tamam, sorun = [], []
    for k in m["dosyalar"]:
        yol = Path(dizin) / k["dosya"]
        (tamam if tutar(yol, k) else sorun).append(str(yol))
    return tamam, sorun


def getir(cikti, yil=None, m=None, acici=urllib.request.urlopen, deneme=4):
    m = m or manifest()
    sablon = m["depolama"]["url_sablonu"]
    sonuc = {"indirilen": 0, "zaten_var": 0, "hatali": []}
    for k in m["dosyalar"]:
        if yil and not k["dosya"].startswith(f"{yil}/"):
            continue
        hedef = Path(cikti) / k["dosya"]
        if tutar(hedef, k):
            sonuc["zaten_var"] += 1
            continue
        hedef.parent.mkdir(parents=True, exist_ok=True)
        gecici = hedef.with_suffix(".part")
        for i in range(1, deneme + 1):
            try:
                with acici(sablon.format(ek=k["ek"]), timeout=120) as r, open(gecici, "wb") as f:
                    while b := r.read(PARCA):
                        f.write(b)
                if tutar(gecici, k):
                    gecici.replace(hedef)
                    sonuc["indirilen"] += 1
                    break
                raise ValueError("SHA-256 ya da bayt tutmuyor")
            except Exception as e:  # geçici ağ hatası ya da bozuk iniş: bekleyip yeniden dene
                print(f"{k['ek']} deneme {i}: {e}", file=sys.stderr, flush=True)
                gecici.unlink(missing_ok=True)
                if i < deneme:
                    time.sleep(5 * i)
        else:
            sonuc["hatali"].append(k["ek"])
    return sonuc


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    alt = p.add_subparsers(dest="komut", required=True)
    g = alt.add_parser("getir")
    g.add_argument("cikti")
    g.add_argument("--yil")
    d = alt.add_parser("dogrula")
    d.add_argument("dizin")
    a = p.parse_args(argv)
    if a.komut == "getir":
        s = getir(a.cikti, a.yil)
        print(json.dumps(s, ensure_ascii=False))
        return 1 if s["hatali"] else 0
    tamam, sorun = dogrula(a.dizin)
    print(json.dumps({"tutan": len(tamam), "sorunlu": sorun}, ensure_ascii=False))
    return 1 if sorun else 0


if __name__ == "__main__":
    sys.exit(main())
