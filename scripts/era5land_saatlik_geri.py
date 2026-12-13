"""ERA5-Land saatlik ham veriyi sondan başa (2025-12'den geriye) ay ay indirir, her ayı hemen Release ekine koyar.

Diğer oturum (#260) aynı veriyi baştan sona indiriyor; bu betik karşı uçtan başlar. İstek #260'taki
`scripts/era5land_saatlik_indir.py` ile birebir aynıdır (reanalysis-era5-land, 7 değişken, 24 saat, Türkiye kutusu
K 42,2 B 25,5 G 35,8 D 44,9, NetCDF, ZIP; dosya adı era5land_tr_YYYY_AA.zip). Ayda bir istek, tek seferde bir istek
(ECMWF öneriyor; kullanıcı başına eşzamanlı sınır 10, #260 bir istek kullanıyor).

Çakışma önlemi: her aydan önce `veri-era5-land-saatlik` Release ekleri ve #260 dalındaki dosyalar okunur.
- Ay zaten varsa durulur (buluşma noktası).
- #260'ın vardığı en son ayın TAMPON ay yakınına gelinirse durulur (o sırada indiriyor olabilir).
Ham dosya depoya ve dallara yazılmaz; yalnız Release eki ve yanında .sha256.

    CDSAPI_KEY=... GH_TOKEN=... python -m scripts.era5land_saatlik_geri --bas 2025-12 --son 2022-01
"""
import argparse
import calendar
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ALAN = [42.2, 25.5, 35.8, 44.9]
DEGISKENLER = ["2m_temperature", "volumetric_soil_water_layer_1", "volumetric_soil_water_layer_2",
               "volumetric_soil_water_layer_3", "volumetric_soil_water_layer_4",
               "total_evaporation", "total_precipitation"]
ETIKET = "veri-era5-land-saatlik"
DAL = "ai/claude/era5-land-saatlik"
TAMPON = 2


def ay_adi(yil, ay):
    return f"era5land_tr_{yil}_{ay:02d}.zip"


def aylar_geri(bas, son):
    """'2025-12', '2022-01' -> [(2025,12), (2025,11), ..., (2022,1)]"""
    y, a = map(int, bas.split("-"))
    sy, sa = map(int, son.split("-"))
    out = []
    while (y, a) >= (sy, sa):
        out.append((y, a))
        y, a = (y, a - 1) if a > 1 else (y - 1, 12)
    return out


def istek(yil, ay):
    return {"variable": DEGISKENLER, "year": str(yil), "month": f"{ay:02d}",
            "day": [f"{g:02d}" for g in range(1, calendar.monthrange(yil, ay)[1] + 1)],
            "time": [f"{h:02d}:00" for h in range(24)], "area": ALAN,
            "data_format": "netcdf", "download_format": "zip"}


def _gh(yol):
    repo = os.environ["GITHUB_REPOSITORY"]
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/{yol}",
                                 headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
                                          "Accept": "application/vnd.github+json", "User-Agent": "AgroEngine"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def mevcut():
    """(Release ek adları, #260 dalındaki ay dosyaları kümesi)."""
    rel = _gh(f"releases/tags/{ETIKET}") or {}
    ekler = {a["name"] for a in rel.get("assets", [])}
    dal = set()
    for yil in range(2015, 2026):
        icerik = _gh(f"contents/datasets/iklim/era5land_saatlik/{yil}?ref={DAL}") or []
        dal |= {x["name"] for x in icerik if isinstance(x, dict) and x.get("name", "").endswith(".zip")}
    return ekler, dal


def karar(yil, ay, ekler, dal, tampon=TAMPON):
    """'indir' | 'dur:var' | 'dur:tampon'."""
    ad = ay_adi(yil, ay)
    if ad in ekler or ad in dal:
        return "dur:var"
    dal_aylar = sorted((int(n[12:16]), int(n[17:19])) for n in dal if n.startswith("era5land_tr_"))
    if dal_aylar:
        ly, la = dal_aylar[-1]
        fark = (yil - ly) * 12 + (ay - la)
        if fark <= tampon:
            return "dur:tampon"
    return "indir"


def istemci():
    """CDS istemcisi. Secret'ın sonundaki satır sonu ve boşluklar atılır: 11 Aralık'taki ilk çalıştırma
    'Invalid leading whitespace ... in header value' hatasıyla düştü (anahtar sonunda '\\n\\n' vardı)."""
    import cdsapi
    anahtar = (os.environ.get("CDSAPI_KEY") or "").strip()
    if not anahtar:
        raise SystemExit("CDSAPI_KEY boş.")
    url = (os.environ.get("CDSAPI_URL") or "https://cds.climate.copernicus.eu/api").strip()
    return cdsapi.Client(url=url, key=anahtar, quiet=True)


def indir(c, yil, ay, hedef):
    for deneme in range(1, 6):
        gecici = hedef.with_suffix(".part")
        try:
            c.retrieve("reanalysis-era5-land", istek(yil, ay), str(gecici))
            if not zipfile.is_zipfile(gecici):
                raise RuntimeError("bozuk zip")
            gecici.rename(hedef)
            return hedef
        except Exception as e:
            print(f"  {yil}-{ay:02d} deneme {deneme} hata: {str(e)[:200]}", flush=True)
            if "header value" in str(e) or "401" in str(e) or "403" in str(e):
                raise RuntimeError(f"{yil}-{ay:02d}: kalıcı hata (anahtar ya da yetki), yeniden denenmedi") from None
            time.sleep(60 * deneme)
    raise RuntimeError(f"{yil}-{ay:02d} indirilemedi")


def yukle(dosya):
    sha = hashlib.sha256(dosya.read_bytes()).hexdigest()
    shaf = dosya.with_name(dosya.name + ".sha256")
    shaf.write_text(f"{sha}  {dosya.name}\n", encoding="utf-8")
    subprocess.run(["gh", "release", "upload", ETIKET, str(dosya), str(shaf), "--repo", os.environ["GITHUB_REPOSITORY"]],
                   check=True)
    return sha


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--bas", default="2025-12")
    p.add_argument("--son", default="2015-01")
    p.add_argument("--sure-dk", type=int, default=320, help="Bu süreden sonra yeni ay başlatılmaz")
    p.add_argument("--out", default="era5_geri")
    a = p.parse_args(argv)
    c = istemci()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    biten = []
    for yil, ay in aylar_geri(a.bas, a.son):
        if (time.time() - t0) / 60 > a.sure_dk:
            print("::notice::Süre doldu; kalan aylar sonraki çalıştırmaya.", flush=True)
            break
        ekler, dal = mevcut()
        k = karar(yil, ay, ekler, dal)
        if k != "indir":
            print(f"::notice::{yil}-{ay:02d}: durdu ({k}). Buluşma noktası.", flush=True)
            break
        t = time.time()
        f = indir(c, yil, ay, out / ay_adi(yil, ay))
        bayt = f.stat().st_size
        sha = yukle(f)
        f.unlink()
        biten.append({"ay": f"{yil}-{ay:02d}", "bayt": bayt, "sha256": sha, "sn": round(time.time() - t)})
        print(f"{yil}-{ay:02d} ok {bayt / 1e6:.0f} MB {time.time() - t:.0f} sn sha {sha[:12]}", flush=True)
    print(json.dumps({"biten": biten}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
