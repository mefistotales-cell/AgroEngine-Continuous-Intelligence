"""NASA POWER günlük meteoroloji verisini nokta nokta indirir (elle başlatılan iş akışı).

Noktalar: 81 il ağırlık merkezi (`config/il_merkezleri.json`), NOAA GHCN istasyonları
(`datasets/iklim/noaa_ghcn_istasyon.csv`) ve Kahramanmaraş A kabı sahası (Usta ve ark. 2024).
Değişkenler (AG topluluğu, günlük): T2M, T2M_MAX, T2M_MIN, T2MDEW, RH2M, WS2M, ALLSKY_SFC_SW_DWN (MJ/m²/gün),
PRECTOTCORR, PS. -999 boş bırakılır.

NASA POWER ücretsizdir, anahtar istemez. Kaynak gösterimi: "These data were obtained from the NASA Langley Research
Center (LaRC) POWER Project funded through the NASA Earth Science/Applied Science Program." Veri model ve uydu
türevidir (MERRA-2, CERES), ölçüm değildir; ızgara yaklaşık 0,5° × 0,625°.

    python -m scripts.nasa_power_indir --out nasa_power --baslangic 1981 --bitis 2025

Aylık iş akışı (`nasa-power-aylik.yml`) her ayın 8'inde 1981'den dünkü güne kadar bütün seriyi tazeler.
"""
import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMETRELER = ("T2M", "T2M_MAX", "T2M_MIN", "T2MDEW", "RH2M", "WS2M", "ALLSKY_SFC_SW_DWN", "PRECTOTCORR", "PS")
SAHA = {"nokta_turu": "saha", "nokta_id": "kahramanmaras_a_kabi", "ad": "Kahramanmaraş A kabı sahası (Usta ve ark. 2024)",
        "il": "Kahramanmaraş", "enlem": 37.593333, "boylam": 36.822222}
ATIF = ("These data were obtained from the NASA Langley Research Center (LaRC) POWER Project funded through the NASA "
        "Earth Science/Applied Science Program.")


def noktalar():
    out = []
    iller = json.loads((ROOT / "config" / "il_merkezleri.json").read_text(encoding="utf-8"))["iller"]
    for i in iller:
        out.append({"nokta_turu": "il_agirlik_merkezi", "nokta_id": f"il_{i['plaka']:02d}", "ad": i["ad"], "il": i["ad"],
                    "enlem": float(i["enlem"]), "boylam": float(i["boylam"])})
    with open(ROOT / "datasets" / "iklim" / "noaa_ghcn_istasyon.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.append({"nokta_turu": "noaa_istasyon", "nokta_id": r["istasyon"], "ad": r["ad"], "il": r["il"],
                        "enlem": float(r["enlem"]), "boylam": float(r["boylam"])})
    out.append(dict(SAHA))
    return out


def bitis_gunu(bitis, bugun=None):
    """YYYYAAGG. İçinde bulunulan yıl istenirse dün; NASA'ya gelecek tarih sorulmaz."""
    bugun = bugun or dt.date.today()
    son = min(dt.date(bitis, 12, 31), bugun - dt.timedelta(days=1))
    return son.strftime("%Y%m%d")


def istek_url(n, baslangic, bitis):
    q = {"parameters": ",".join(PARAMETRELER), "community": "AG", "longitude": f"{n['boylam']:.4f}",
         "latitude": f"{n['enlem']:.4f}", "start": f"{baslangic}0101", "end": bitis_gunu(bitis), "format": "JSON",
         "time-standard": "LST"}
    return f"{API}?{urllib.parse.urlencode(q)}"


def ayristir(ham):
    """POWER JSON -> (rakım_m, {tarih: {param: değer|None}})."""
    d = json.loads(ham)
    if not isinstance(d, dict) or not isinstance(d.get("properties"), dict):
        raise ValueError("NASA POWER cevabı beklenen biçimde değil")
    koord = (d.get("geometry") or {}).get("coordinates") or [None, None, None]
    p = d["properties"]["parameter"]
    gunler = {}
    for param, seri in p.items():
        for gun, v in seri.items():
            tarih = f"{gun[:4]}-{gun[4:6]}-{gun[6:8]}"
            gunler.setdefault(tarih, {})[param] = None if v is None or float(v) <= -998 else float(v)
    return (koord[2] if len(koord) > 2 else None), gunler


def _getir(url, deneme=4):
    son = None
    for i in range(deneme):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "AgroEngine/1.0"}),
                                        timeout=180) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            son = (e.code, b"")
            if e.code == 429:
                bekle = str(e.headers.get("Retry-After") or "")
                time.sleep(int(bekle) if bekle.isdigit() else 30)  # başlık tarih de olabilir
                continue
            if e.code < 500:
                return son
        except OSError:
            son = (0, b"")
        time.sleep(10 * (i + 1))
    return son


def indir(out, baslangic, bitis, bekle=2.0, getir=_getir):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    zaman = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    alanlar = ["nokta_turu", "nokta_id", "ad", "il", "enlem", "boylam", "power_rakim_m", "tarih", *PARAMETRELER]
    yol = out / f"nasa_power_gunluk_{baslangic}_{bitis}.csv.gz"
    kayit = []
    with gzip.open(yol, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        for n in noktalar():
            url = istek_url(n, baslangic, bitis)
            durum, ham = getir(url)
            satir = 0
            if durum == 200 and ham:
                try:
                    rakim, gunler = ayristir(ham)
                except (ValueError, KeyError) as e:
                    durum, rakim, gunler = f"ayristirma_hatasi:{type(e).__name__}", None, {}
                for tarih in sorted(gunler):
                    w.writerow({**n, "power_rakim_m": rakim, "tarih": tarih,
                                **{p: ("" if gunler[tarih].get(p) is None else gunler[tarih][p]) for p in PARAMETRELER}})
                    satir += 1
            kayit.append({**n, "istek": url, "http": durum, "gun": satir})
            print(f"{n['nokta_id']} {n['ad']}: HTTP {durum}, {satir} gün", flush=True)
            time.sleep(bekle)
    sha = hashlib.sha256(yol.read_bytes()).hexdigest()
    manifest = {"kaynak": "NASA LaRC POWER, günlük nokta API (AG topluluğu)", "api": API, "atif": ATIF,
                "indirme_zamani": zaman, "donem": [baslangic, bitis], "parametreler": list(PARAMETRELER),
                "nokta": len(kayit), "basarili": sum(1 for k in kayit if k["http"] == 200 and k["gun"]),
                "dosya": yol.name, "bayt": yol.stat().st_size, "sha256": sha, "publish_enabled": False,
                "not": "Model ve uydu türevi (MERRA-2, CERES), ölçüm değil. İl noktası ilin ağırlık merkezidir, il "
                       "merkezi kenti değildir.", "noktalar": kayit}
    (out / "nasa_power_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")
    return manifest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default="nasa_power")
    p.add_argument("--baslangic", type=int, default=1981)
    p.add_argument("--bitis", type=int, default=2025)
    a = p.parse_args(argv)
    if not (1981 <= a.baslangic <= a.bitis <= dt.date.today().year):
        raise SystemExit("Dönem 1981 ile bu yıl arasında olmalı.")
    m = indir(a.out, a.baslangic, a.bitis)
    print(json.dumps({k: m[k] for k in ("nokta", "basarili", "bayt", "sha256")}, ensure_ascii=False))
    return 0 if m["basarili"] else 1


if __name__ == "__main__":
    sys.exit(main())
