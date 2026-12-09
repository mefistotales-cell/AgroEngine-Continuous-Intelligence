"""81 il merkez noktası (config/il_merkezleri.json) üreticisi. Ağ kullanmaz; girdi olarak indirilmiş geoBoundaries
TUR ADM1 GeoJSON dosyasını alır.

Yöntem: alan ağırlıklı ağırlık merkezi (yerel eş dikdörtgen izdüşüm). Ağırlık merkezi ilin dışına düşerse
(kıyı ve yarımada illeri) il sınırı içinde, ağırlık merkezine en yakın 0,02° ızgara noktası alınır
(`yontem`: yuzey_ici_nokta). Sayılar kaynak dosyadan hesaplanır, elle yazılmaz.

Kullanım:
  python scripts/il_merkezleri_build.py KAYNAK.geojson [--sha256 HEX] > config/il_merkezleri.json
"""
import hashlib
import json
import math
import sys

KAYNAK = "https://github.com/wmgeolab/geoBoundaries (gbOpen, TUR, ADM1, simplified)"
INDIRME = ("https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/TUR/ADM1/"
           "geoBoundaries-TUR-ADM1_simplified.geojson")



LISANS = ("geoBoundaries TUR ADM1 için API'nin bildirdiği lisans: CC BY-SA 2.0 (boundaryLicense), kaynak OpenStreetMap (ODbL); atıf zorunlu: geoBoundaries (Runfola ve ark., PLOS ONE 15(4): e0231866, 2020) ve © OpenStreetMap katkıcıları. Not: önceki kayıt 'gbOpen: CC-BY 4.0 ya da ODbL ile uyumlu' diyordu; gbOpen'ın genel ifadesidir, TUR ADM1 için geçerli lisans API'den okundu (9 Aralık 2026). Bu dosyanın kaynak anlık görüntüsü (SHA-256 yukarıda) API'den okunan sürümle aynı değil; o sürümün lisans alanı ayrıca doğrulanmadı.")

def _ring_area_centroid(ring, k):
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        x0, x1 = x0 * k, x1 * k
        c = x0 * y1 - x1 * y0
        a += c
        cx += (x0 + x1) * c
        cy += (y0 + y1) * c
    a /= 2
    if a == 0:
        return 0.0, 0.0, 0.0
    return a, cx / (6 * a), cy / (6 * a)


def _inside_ring(x, y, ring):
    ins = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            ins = not ins
    return ins


def _inside(x, y, polygons):
    return any(_inside_ring(x, y, p[0]) and not any(_inside_ring(x, y, h) for h in p[1:]) for p in polygons)


def polygons_of(geometry):
    if geometry["type"] == "Polygon":
        return [geometry["coordinates"]]
    return list(geometry["coordinates"])


def centroid(polygons):
    """(boylam, enlem, yontem) döndürür."""
    lat0 = sum(pt[1] for p in polygons for pt in p[0]) / sum(len(p[0]) for p in polygons)
    k = math.cos(math.radians(lat0))
    tot = sx = sy = 0.0
    for p in polygons:
        for i, ring in enumerate(p):
            a, cx, cy = _ring_area_centroid([(x, y) for x, y in ring], k)
            a = abs(a) * (1 if i == 0 else -1)
            tot += a
            sx += a * cx
            sy += a * cy
    lon, lat = sx / tot / k, sy / tot
    if _inside(lon, lat, polygons):
        return lon, lat, "agirlik_merkezi"
    xs = [pt[0] for p in polygons for pt in p[0]]
    ys = [pt[1] for p in polygons for pt in p[0]]
    best, step = None, 0.02
    x = min(xs)
    while x <= max(xs):
        y = min(ys)
        while y <= max(ys):
            if _inside(x, y, polygons):
                d = (x - lon) ** 2 + (y - lat) ** 2
                if best is None or d < best[0]:
                    best = (d, x, y)
            y += step
        x += step
    return best[1], best[2], "yuzey_ici_nokta"


def medas_names(path="datasets/official/medas_il.csv.gz"):
    """İl adı yazımı MEDAS ve zirai don kayıtlarıyla aynı olsun diye plaka koduna göre MEDAS adı alınır (ör. Hakkari, Hakkâri değil)."""
    import csv
    import gzip
    names = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            names[int(r["province_code"])] = r["province"]
    return names


def build(geojson_path, sha256=None):
    raw = open(geojson_path, "rb").read()
    digest = sha256 or hashlib.sha256(raw).hexdigest()
    data = json.loads(raw.decode("utf-8"))
    iller = []
    names = medas_names()
    for f in data["features"]:
        pr = f["properties"]
        code = int(pr["shapeISO"].split("-")[1])
        lon, lat, how = centroid(polygons_of(f["geometry"]))
        iller.append({"plaka": code, "ad": names[code], "kaynak_ad": pr["shapeName"], "boylam": round(lon, 4), "enlem": round(lat, 4), "yontem": how})
    iller.sort(key=lambda x: x["plaka"])
    return {
        "note": ("81 il merkez noktası; NASA POWER ve AgERA5 il serisi için çekim noktası. Sınır dosyasından hesaplanır "
                 "(scripts/il_merkezleri_build.py), elle düzenlenmez. Nokta ilin temsilidir; tek bir ızgara hücresi il ortalaması değildir."),
        "kaynak": KAYNAK, "indirme_adresi": INDIRME, "kaynak_sha256": digest,
        "lisans": LISANS, "alma_tarihi": "2026-12-09", "publish_enabled": False, "iller": iller}


if __name__ == "__main__":
    args = sys.argv[1:]
    sha = args[args.index("--sha256") + 1] if "--sha256" in args else None
    print(json.dumps(build(args[0], sha), ensure_ascii=False, indent=1))
