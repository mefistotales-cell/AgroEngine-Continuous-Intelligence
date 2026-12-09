"""Su ve toprak katmanı: ham dosyalardan temiz tablolar. Ağ kullanmaz."""
import csv, gzip, hashlib, json, os, sys, unicodedata
import numpy as np
import rasterio
from rasterio import features
from rasterio.windows import from_bounds
import geopandas as gpd
from pyproj import Transformer

KOK = "/workspace/agroengine-su-toprak"
HAM = f"{KOK}/ham"; CIKTI = f"{KOK}/cikti"; IS = f"{KOK}/is"
ERISIM = "2026-12-09"
COLS = ["il","yil","ay","gosterge","deger","birim","kaynak_id","kaynak_turu","erisim_tarihi","ham_dosya","sha256","yontem","lisans"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def norm(s):
    s = unicodedata.normalize("NFKD", s.replace("ı","i").replace("İ","I")).encode("ascii","ignore").decode().lower()
    return "".join(c for c in s if c.isalnum())

# MEDAS il listesi (plaka -> ad), depodan
medas = {}
for r in csv.DictReader(gzip.open(f"{IS}/medas_il.csv.gz","rt",encoding="utf-8")):
    medas[int(r["province_code"])] = r["province"]
assert len(medas) == 81
merk = {i["plaka"]: i for i in json.load(open(f"{IS}/il_merkezleri.json"))["iller"]}
assert all(merk[p]["ad"] == medas[p] for p in medas)

# geoBoundaries eşleştirme: shapeISO TR-NN -> plaka -> MEDAS adı
gb_path = f"{HAM}/geoboundaries/geoBoundaries-TUR-ADM1.geojson"
gdf = gpd.read_file(gb_path)
esl = []; plaka_of = {}
for _, r in gdf.iterrows():
    p = int(r["shapeISO"].split("-")[1])
    ad = medas.get(p, "")
    durum = "birebir" if r["shapeName"] == ad else ("yazim_farki" if norm(r["shapeName"]) == norm(ad) else "UYUMSUZ")
    esl.append({"plaka": p, "medas_il": ad, "kaynak": "geoBoundaries gbOpen TUR ADM1", "kaynak_ad": r["shapeName"],
                "kaynak_kod": r["shapeISO"], "eslestirme_yolu": "shapeISO plaka kodu", "durum": durum})
    plaka_of[r["shapeID"]] = p
assert sorted(plaka_of.values()) == list(range(1, 82))
for p in medas:  # il merkezleri (iklim katmanı noktası)
    m = merk[p]
    esl.append({"plaka": p, "medas_il": medas[p], "kaynak": "config/il_merkezleri.json (iklim katmanı noktası)", "kaynak_ad": m["kaynak_ad"],
                "kaynak_kod": str(p), "eslestirme_yolu": "plaka", "durum": "birebir" if m["kaynak_ad"] == medas[p] else "yazim_farki"})
with open(f"{CIKTI}/il_eslestirme.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(esl[0])); w.writeheader(); w.writerows(sorted(esl, key=lambda x:(x["kaynak"],x["plaka"])))

# SoilGrids
PROPS = {  # ad: (bölen, birim, ISRIC eşlem birimi)
 "soc": (10, "g/kg", "dg/kg"), "phh2o": (10, "pH", "pH*10"), "clay": (10, "%", "g/kg"), "sand": (10, "%", "g/kg"),
 "silt": (10, "%", "g/kg"), "bdod": (100, "g/cm³", "cg/cm³"), "cec": (10, "cmol(c)/kg", "mmol(c)/kg"), "nitrogen": (100, "g/kg", "cg/kg")}
DEPTHS = ["0-5cm","5-15cm","15-30cm"]
SG = f"{HAM}/soilgrids_1000m"
resmi = {}
for p in PROPS:
    for line in open(f"{SG}/checksum_{p}.sha256.txt"):
        if line.strip():
            h, n = line.split(); resmi[n] = h
rows = []; notlar = []; hashes = {}
with rasterio.open(f"{SG}/soc_0-5cm_mean_1000.tif") as s0:
    crs = s0.crs
g_h = gdf.to_crs(crs)
tr = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
minx, miny, maxx, maxy = g_h.total_bounds
for p, (bol, birim, ham_birim) in PROPS.items():
    for d in DEPTHS:
        fn = f"{p}_{d}_mean_1000.tif"; fp = f"{SG}/{fn}"
        h = sha(fp); hashes[fn] = h
        if resmi.get(fn) != h:
            sys.exit(f"SHA uyuşmazlığı {fn}: {h} != {resmi.get(fn)}")
        with rasterio.open(fp) as s:
            win = from_bounds(minx-2000, miny-2000, maxx+2000, maxy+2000, s.transform).round_offsets().round_lengths()
            a = s.read(1, window=win); t = s.window_transform(win); nod = s.nodata
            lab = features.rasterize(((geom, plaka_of[sid]) for geom, sid in zip(g_h.geometry, gdf["shapeID"])),
                                     out_shape=a.shape, transform=t, fill=0, dtype="int16", all_touched=False)
            valid = a != nod
            for pl in range(1, 83):
                if pl == 82: break
                m = lab == pl; n_all = int(m.sum()); n_ok = int((m & valid).sum())
                ort = "" if n_ok == 0 else f"{a[m & valid].astype('float64').mean() / bol:.4f}"
                x, y = tr.transform(merk[pl]["boylam"], merk[pl]["enlem"])
                r_, c_ = rasterio.transform.rowcol(t, x, y)
                v = a[r_, c_]
                tek = "" if v == nod else f"{v / bol:g}"
                common = dict(il=medas[pl], yil="", ay="", gosterge=f"{p}_{d}_mean", birim=birim, kaynak_id="isric-soilgrids-v2.0-1000m",
                              kaynak_turu="model_tahmini", erisim_tarihi=ERISIM, ham_dosya=f"ham/soilgrids_1000m/{fn}", sha256=h, lisans="CC BY 4.0")
                rows.append({**common, "deger": tek, "yontem": "tek_hucre"})
                rows.append({**common, "deger": ort, "yontem": "il_ortalamasi"})
                if p == "soc" and d == "0-5cm":
                    cx, cy = rasterio.transform.xy(t, r_, c_)
                    lon, lat = Transformer.from_crs(crs, "EPSG:4326", always_xy=True).transform(cx, cy)
                    notlar.append({"il": medas[pl], "plaka": pl, "nokta_boylam": merk[pl]["boylam"], "nokta_enlem": merk[pl]["enlem"],
                                   "nokta_yontemi": merk[pl]["yontem"], "hucre_satir": r_ + int(win.row_off), "hucre_sutun": c_ + int(win.col_off),
                                   "hucre_merkezi_boylam": round(lon, 5), "hucre_merkezi_enlem": round(lat, 5),
                                   "il_hucre_sayisi": n_all})
                notlar_bos = None
                if n_all != n_ok:
                    notlar.append({"il": medas[pl], "plaka": pl, "katman": fn, "il_ici_nodata_hucre": n_all - n_ok, "il_hucre_sayisi": n_all})
rows.sort(key=lambda r: (r["il"], r["gosterge"], r["yontem"]))
with open(f"{CIKTI}/su_toprak_il.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
with open(f"{CIKTI}/soilgrids_tek_hucre_noktalari.csv","w",newline="",encoding="utf-8") as f:
    pts = [n for n in notlar if "nokta_boylam" in n]
    w = csv.DictWriter(f, fieldnames=list(pts[0])); w.writeheader(); w.writerows(pts)
nd = [n for n in notlar if "katman" in n]
with open(f"{CIKTI}/soilgrids_il_ici_bos_hucreler.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["il","plaka","katman","il_ici_nodata_hucre","il_hucre_sayisi"]); w.writeheader(); w.writerows(nd)

# AQUASTAT (ülke düzeyi, ayrı dosya)
aq = f"{HAM}/aquastat/aquastat_turkiye_en.csv"; aqh = sha(aq)
arows = []
for r in csv.DictReader(open(aq, encoding="utf-8")):
    assert r["Country"] == "Türkiye" and r["IsAggregate"] == "false"
    v = r["Value"].strip()
    if v:
        v = format(float(v), "f").rstrip("0").rstrip(".") if "." in format(float(v), "f") else format(float(v), "f")
    arows.append(dict(il="", yil=r["Year"], ay="", gosterge=f"{r['Variable']} [{r['VariableCode']}]", deger=v, birim=r["Unit"],
                      kaynak_id="fao-aquastat", kaynak_turu="resmi_ulusal_istatistik_derlemesi", erisim_tarihi=ERISIM,
                      ham_dosya="ham/aquastat/aquastat_turkiye_en.csv", sha256=aqh, yontem="resmi_tablo", lisans="CC BY-NC-SA 4.0",
                      kaynak_sembol=r["Symbol"], kaynak_sembol_aciklama=r["SymbolDescription"]))
arows.sort(key=lambda r: (r["gosterge"], r["yil"]))
with open(f"{CIKTI}/su_ulke_aquastat.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS + ["kaynak_sembol","kaynak_sembol_aciklama"]); w.writeheader(); w.writerows(arows)

# özet
from collections import Counter
oz = {"il_satir": len(rows), "il_yontem": Counter(r["yontem"] for r in rows), "il_bos_deger": Counter(r["yontem"] for r in rows if r["deger"] == ""),
      "il_bos_hucre_toplam": sum(1 for r in rows for c in COLS if r[c] == ""),
      "ulke_satir": len(arows), "ulke_bos_deger": sum(1 for r in arows if r["deger"] == ""),
      "ulke_gosterge": len(set(r["gosterge"] for r in arows)), "ulke_yil": [min(r["yil"] for r in arows), max(r["yil"] for r in arows)],
      "ulke_sembol": Counter(r["kaynak_sembol"] for r in arows),
      "eslestirme": Counter(e["kaynak"]+" | "+e["durum"] for e in esl), "nodata_kayit": len(nd)}
print(json.dumps(oz, ensure_ascii=False, indent=1, default=dict))
json.dump(hashes, open(f"{IS}/soil_hashes.json","w"), indent=1)

# TÜİK su ve atıksu il tabloları (tarayıcıdan indirilen CSV) ayrı dosyaya: cikti/su_tuik_il.csv
import subprocess
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tuik_isle.py")], check=True)
