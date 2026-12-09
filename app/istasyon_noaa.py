"""İstasyon ölçümü: NOAA Global Hourly (ISD) saatlik kayıtlarından günlük sıcaklık ve yağış, AgERA5 ile karşılaştırma.

NOAA ISD, MGM'nin WMO ağına gönderdiği sinoptik ve METAR gözlemlerini arşivler. Ölçümün kökeni MGM'dir: NOAA, MGM'den
bağımsız bir kaynak sayılmaz; AgERA5'ten (model/yeniden analiz türevi) ise bağımsızdır (`kaynak_turu = istasyon_olcumu`).
Ham dosyalar depoya girmez; SHA-256 değerleri manifesttedir. Bu modül ağ kullanmaz.

Günlük değer kuralları (yerel gün, Europe/Istanbul):
- Sıcaklık: kalite işareti geçerli saatlik TMP gözlemleri; en az 16 gözlem ve günün dört 6 saatlik diliminin her birinde
  en az bir gözlem yoksa gün boş kalır. tmax/tmin saatlik gözlemlerin en büyüğü/en küçüğüdür (gerçek ekstremumdan biraz
  ılımandır), tmean saatlik gözlemlerin ortalamasıdır.
- Yağış: 06 UTC sinoptik raporundaki 24 saatlik toplam (AA alanı, dönem 24); 06 UTC → 06 UTC dilimidir, yerel takvim günü
  değildir. Aylık toplam yalnız ayın bütün günleri varsa hesaplanır.
Boş değer doldurulmaz.
"""
import csv
import gzip
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
GUNLUK = ROOT / "datasets/iklim/noaa_istasyon_gunluk.csv.gz"
MANIFEST = ROOT / "datasets/iklim/noaa_istasyon_manifest.json"
AGERA5_ORNEK = ROOT / "datasets/iklim/agera5_il_gunluk_ornek.csv.gz"
TZ = ZoneInfo("Europe/Istanbul")
GECERLI = set("01459ACIMPRU")  # ISD kalite kodları: 2, 3, 6, 7 şüpheli/hatalı
ISTASYONLAR = {  # WMO no → (il, ad); il adı MEDAS yazımı
    "17352": ("Adana", "ADANA"),
    "17340": ("Mersin", "MERSIN"),
}
KAYNAK = "noaa-isd"
ALANLAR = ("istasyon_no", "istasyon_adi", "il", "enlem", "boylam", "rakim_m", "tarih", "tmax_c", "tmin_c", "tmean_c",
           "saatlik_gozlem", "yagis_24s_06utc_mm", "kaynak_id", "kaynak_turu", "ham_dosya", "sha256")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sicaklik(alan):
    """ISD TMP alanı ("+0120,1") → °C ya da None (eksik ya da kalite işareti geçersiz)."""
    try:
        v, q = alan.split(",")
    except ValueError:
        return None
    if v in ("+9999", "9999") or q not in GECERLI:
        return None
    return int(v) / 10


def yagis_24s(alanlar):
    """AA1–AA4 alanlarından 24 saatlik toplam (mm) ya da None. Biçim: dönem_saat,derinlik(0,1 mm),durum,kalite."""
    for a in alanlar:
        p = (a or "").split(",")
        if len(p) != 4 or p[0] != "24":
            continue
        derinlik, durum, kalite = p[1], p[2], p[3]
        if derinlik == "9999" or kalite not in GECERLI:
            continue
        return 0.0 if durum == "2" else int(derinlik) / 10  # durum 2: iz miktar
    return None


def oku(path):
    """Bir yıllık ISD CSV'si → (istasyon üst bilgisi, saatlik sıcaklık listesi, 06 UTC 24 saatlik yağış listesi)."""
    saat, yagis, ust = [], [], None
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if ust is None:
                ust = {"enlem": r["LATITUDE"], "boylam": r["LONGITUDE"], "rakim_m": r["ELEVATION"], "noaa_ad": r["NAME"]}
            zaman = datetime.fromisoformat(r["DATE"]).replace(tzinfo=timezone.utc)
            t = sicaklik(r.get("TMP", ""))
            if t is not None:
                saat.append((zaman, t))
            if zaman.hour == 6 and zaman.minute == 0:
                y = yagis_24s([r.get(k, "") for k in ("AA1", "AA2", "AA3", "AA4")])
                if y is not None:
                    yagis.append((zaman, y))
    return ust or {}, saat, yagis


def gunluk(saat, yagis):
    """Saatlik gözlemler → yerel gün başına {tarih: {tmax_c, tmin_c, tmean_c, saatlik_gozlem, yagis_24s_06utc_mm}}."""
    gun = defaultdict(list)
    for zaman, t in saat:
        y = zaman.astimezone(TZ)
        gun[y.date().isoformat()].append((y.hour, t))
    out = {}
    for tarih, g in gun.items():
        tekil = {}
        for h, t in g:  # aynı saatte birden çok rapor (METAR + SYNOP): saat başına ilk değer
            tekil.setdefault(h, t)
        dilimler = {h // 6 for h in tekil}
        ok = len(tekil) >= 16 and dilimler == {0, 1, 2, 3}
        v = list(tekil.values())
        out[tarih] = {"tmax_c": round(max(v), 1) if ok else "", "tmin_c": round(min(v), 1) if ok else "",
                      "tmean_c": round(sum(v) / len(v), 2) if ok else "", "saatlik_gozlem": len(tekil),
                      "yagis_24s_06utc_mm": ""}
    for zaman, y in yagis:
        tarih = zaman.astimezone(TZ).date().isoformat()  # 06 UTC = 09 yerel; toplam bir önceki 09'dan bu güne
        out.setdefault(tarih, {"tmax_c": "", "tmin_c": "", "tmean_c": "", "saatlik_gozlem": 0, "yagis_24s_06utc_mm": ""})
        out[tarih]["yagis_24s_06utc_mm"] = y
    return out


def isle(dizin, hedef=GUNLUK, manifest=MANIFEST):
    """`<Il>_<WMO>_<yil>.csv` dosyalarını işler; günlük tablo ve manifest yazar."""
    dizin = Path(dizin)
    satirlar, dosyalar = [], []
    for fp in sorted(dizin.glob("*_*_*.csv")):
        parca = fp.stem.split("_")
        if len(parca) != 3 or parca[1] not in ISTASYONLAR:
            continue
        il, ad = ISTASYONLAR[parca[1]]
        ust, saat, yagis = oku(fp)
        h = sha256_file(fp)
        dosyalar.append({"dosya": fp.name, "istasyon_no": parca[1], "yil": parca[2], "sha256": h, "noaa_ad": ust.get("noaa_ad", ""),
                         "kaynak": f"https://noaa-global-hourly-pds.s3.amazonaws.com/{parca[2]}/{parca[1]}099999.csv"})
        for tarih, d in sorted(gunluk(saat, yagis).items()):
            if not tarih.startswith(parca[2]):
                continue  # yıl sınırındaki yerel saat kayması: gün kendi yılının dosyasından alınır
            satirlar.append({"istasyon_no": parca[1], "istasyon_adi": ad, "il": il, "enlem": ust["enlem"], "boylam": ust["boylam"],
                             "rakim_m": ust["rakim_m"], "tarih": tarih, **d, "kaynak_id": KAYNAK, "kaynak_turu": "istasyon_olcumu",
                             "ham_dosya": fp.name, "sha256": h})
    satirlar.sort(key=lambda r: (r["istasyon_no"], r["tarih"]))
    hedef = Path(hedef)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with open(hedef, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        import io
        f = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        w = csv.DictWriter(f, fieldnames=ALANLAR, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)
        f.flush()
        f.detach()
    Path(manifest).write_text(json.dumps({
        "kaynak": "NOAA NCEI Global Hourly (Integrated Surface Database), AWS Open Data (noaa-global-hourly-pds)",
        "kaynak_sayfa": "https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database",
        "lisans": "ABD kamu verisi; NOAA veri kullanım koşulları (atıf önerilir). WMO kaynaklı veriler için WMO Res. 40 koşulları "
                  "geçerli olabilir: doğrulanmadı.",
        "koken": "MGM gözlemleri (WMO GTS üzerinden); MGM'den bağımsız kaynak değildir.",
        "indirme": "Editör paketi (9 Aralık 2026); dosya adresleri ve SHA-256 aşağıda.",
        "gunluk_dosya": hedef.name, "gunluk_sha256": sha256_file(hedef), "satir": len(satirlar), "dosyalar": dosyalar},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"satir": len(satirlar), "dosya": len(dosyalar)}


def _oku_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _ist(xs, ys):
    n = len(xs)
    if n < 2:
        return {"n": n}
    fark = [y - x for x, y in zip(xs, ys)]
    mx, my = sum(xs) / n, sum(ys) / n
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy) if sx and sy else None
    return {"n": n, "yanlilik": round(sum(fark) / n, 2), "ort_mutlak_hata": round(sum(abs(d) for d in fark) / n, 2),
            "kok_ort_kare_hata": round(math.sqrt(sum(d * d for d in fark) / n), 2), "r": round(r, 3) if r is not None else None}


def karsilastir(gunluk_yol=GUNLUK, agera5_yol=AGERA5_ORNEK):
    """İstasyon (ölçüm) ile AgERA5 il merkezi tek hücresi (model) karşılaştırması. Yanlılık = AgERA5 − istasyon."""
    ist = defaultdict(dict)
    for r in _oku_gz(gunluk_yol):
        ist[r["il"]][r["tarih"]] = r
    ag = defaultdict(dict)
    for r in _oku_gz(agera5_yol):
        ag[r["il"]][r["tarih"]] = r
    rapor = {}
    for il in sorted(ist):
        ortak = sorted(set(ist[il]) & set(ag.get(il, {})))
        out = {"ortak_gun": len(ortak)}
        for a, b in (("tmax_c", "tmax_c"), ("tmin_c", "tmin_c"), ("tmean_c", "tmean_c")):
            xs, ys = [], []
            for t in ortak:
                if ist[il][t][a] != "" and ag[il][t][b] != "":
                    xs.append(float(ist[il][t][a]))
                    ys.append(float(ag[il][t][b]))
            out[a] = _ist(xs, ys)
        # don günü (tmin < 0) ve sıcak gün (tmax ≥ 35): yıl başına, iki kaynakta da değeri olan günlerde
        yillik = defaultdict(lambda: {"gun": 0, "don_istasyon": 0, "don_agera5": 0, "sicak_istasyon": 0, "sicak_agera5": 0})
        for t in ortak:
            s, m = ist[il][t], ag[il][t]
            if "" in (s["tmin_c"], s["tmax_c"], m["tmin_c"], m["tmax_c"]):
                continue
            y = yillik[t[:4]]
            y["gun"] += 1
            y["don_istasyon"] += float(s["tmin_c"]) < 0
            y["don_agera5"] += float(m["tmin_c"]) < 0
            y["sicak_istasyon"] += float(s["tmax_c"]) >= 35
            y["sicak_agera5"] += float(m["tmax_c"]) >= 35
        out["yillik_esik_gunleri"] = dict(sorted(yillik.items()))
        # aylık yağış: istasyonda ayın bütün günleri varsa
        ay_ist, ay_ag, ay_gun = defaultdict(float), defaultdict(float), defaultdict(int)
        for t, s in ist[il].items():
            if s["yagis_24s_06utc_mm"] != "":
                ay_ist[t[:7]] += float(s["yagis_24s_06utc_mm"])
                ay_gun[t[:7]] += 1
        for t, m in ag.get(il, {}).items():
            if m["yagis_mm"] != "":
                ay_ag[t[:7]] += float(m["yagis_mm"])
        import calendar
        tam = [a for a, n in ay_gun.items() if n == calendar.monthrange(int(a[:4]), int(a[5:]))[1] and a in ay_ag]
        out["aylik_yagis"] = _ist([ay_ist[a] for a in sorted(tam)], [ay_ag[a] for a in sorted(tam)])
        out["aylik_yagis"]["tam_ay"] = len(tam)
        rapor[il] = out
    return rapor


def main(argv=None):
    """python -m app.istasyon_noaa isle <ISD dizini> | ghcn-isle <GHCN dizini> <il sınırı geojson> | karsilastir"""
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["isle"] and len(argv) == 2:
        print(json.dumps(isle(argv[1]), ensure_ascii=False))
        return 0
    if argv[:1] == ["ghcn-isle"] and len(argv) == 3:
        print(json.dumps(ghcn_isle(argv[1], argv[2]), ensure_ascii=False))
        return 0
    if argv[:1] == ["karsilastir"]:
        print(json.dumps({"isd": karsilastir(), "ghcn": ghcn_karsilastir()}, ensure_ascii=False, indent=1))
        return 0
    print(main.__doc__)
    return 2



# ---------------------------------------------------------------- GHCN-Daily (NOAA, AWS açık arşivi noaa-ghcn-pds)

GHCN_GUNLUK = ROOT / "datasets/iklim/noaa_ghcn_gunluk_2015_2025.csv.gz"
GHCN_ISTASYON = ROOT / "datasets/iklim/noaa_ghcn_istasyon.csv"
GHCN_MANIFEST = ROOT / "datasets/iklim/noaa_ghcn_manifest.json"
GHCN_ELEMAN = {"TMAX": "tmax_c", "TMIN": "tmin_c", "TAVG": "tavg_c", "PRCP": "yagis_mm"}  # değerler 0,1 birim
GHCN_YIL = (2015, 2025)  # AgERA5 katmanıyla aynı dönem


def _icinde(x, y, halka):
    """Işın atma: (x, y) noktası kapalı halkanın içinde mi."""
    ic = False
    j = len(halka) - 1
    for i in range(len(halka)):
        xi, yi = halka[i][0], halka[i][1]
        xj, yj = halka[j][0], halka[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            ic = not ic
        j = i
    return ic


def il_bul(boylam, enlem, sinirlar):
    """geoBoundaries ADM1 GeoJSON'unda noktanın düştüğü il (plaka) ya da None. Delikli çokgenlerde delik dışlanır."""
    for f in sinirlar["features"]:
        g = f["geometry"]
        poligonlar = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for pol in poligonlar:
            if _icinde(boylam, enlem, pol[0]) and not any(_icinde(boylam, enlem, d) for d in pol[1:]):
                return int(f["properties"]["shapeISO"].split("-")[1])
    return None


def en_yakin_il(boylam, enlem, sinirlar, azami_km=10.0):
    """Hiçbir il sınırına düşmeyen nokta için en yakın il sınırının (kenar parçası) ili, azami_km içinde, ve uzaklığı."""
    en, sonuc = azami_km, None
    kx = math.cos(math.radians(enlem)) * 111.32
    for f in sinirlar["features"]:
        g = f["geometry"]
        for pol in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            halka = pol[0]
            for (x1, y1), (x2, y2) in zip(halka, halka[1:]):  # noktanın kenar parçasına uzaklığı (yerel km düzlemi)
                ax, ay = (x1 - boylam) * kx, (y1 - enlem) * 110.57
                bx, by = (x2 - boylam) * kx, (y2 - enlem) * 110.57
                dx, dy = bx - ax, by - ay
                t = max(0.0, min(1.0, -(ax * dx + ay * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
                d = math.hypot(ax + t * dx, ay + t * dy)
                if d < en:
                    en, sonuc = d, int(f["properties"]["shapeISO"].split("-")[1])
    return sonuc, en


def ghcn_isle(dizin, sinir_geojson, hedef=GHCN_GUNLUK, istasyon_yol=GHCN_ISTASYON, manifest=GHCN_MANIFEST):
    """GHCN-Daily istasyon CSV'leri (`istasyon/TU*.csv`) → 2015–2025 günlük geniş tablo ve istasyon–il eşlemesi.

    Kalite bayrağı (Q_FLAG) dolu değer alınmaz; eksik gün ve eksik öğe boş kalır (yağışın olmaması 'yağış yok' demek değildir).
    İl, istasyon koordinatının geoBoundaries il sınırında düştüğü ildir; MEDAS yazımı il_merkezleri.json plakasından alınır.
    """
    dizin = Path(dizin)
    plaka_ad = {i["plaka"]: i["ad"] for i in json.loads((ROOT / "config/il_merkezleri.json").read_text(encoding="utf-8"))["iller"]}
    sinirlar = json.loads(Path(sinir_geojson).read_text(encoding="utf-8"))
    meta = {}
    for s in (dizin / "ghcnd-stations.txt").read_text(errors="replace").splitlines():
        if s.startswith("TU"):
            meta[s[:11]] = {"enlem": float(s[12:20]), "boylam": float(s[21:30]), "rakim_m": float(s[31:37]), "ad": s[41:71].strip(),
                            "wmo": s[80:85].strip()}
    satirlar, istasyonlar, dosyalar, ayiklanan = [], [], [], Counter()
    for fp in sorted((dizin / "istasyon").glob("TU*.csv")):
        sid = fp.stem
        m = meta.get(sid)
        if m is None:
            continue
        plaka, yontem = il_bul(m["boylam"], m["enlem"], sinirlar), "geoBoundaries sınırı"
        if plaka is None:  # kıyı istasyonu: yuvarlanmış koordinat denize düşebilir; 10 km içindeki en yakın il sınırı
            plaka, km = en_yakin_il(m["boylam"], m["enlem"], sinirlar)
            yontem = f"en yakın il sınırı ({km:.1f} km, kıyı)" if plaka else "sınır dışı"
        il = plaka_ad.get(plaka, "")
        gun = defaultdict(dict)
        with open(fp, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                e = GHCN_ELEMAN.get(r["ELEMENT"])
                y = int(r["DATE"][:4])
                if e is None or not GHCN_YIL[0] <= y <= GHCN_YIL[1]:
                    continue
                if r["Q_FLAG"].strip():
                    ayiklanan[r["Q_FLAG"].strip()] += 1
                    continue
                gun[r["DATE"]][e] = int(r["DATA_VALUE"]) / 10
        for t in sorted(gun):
            satirlar.append({"istasyon": sid, "il": il, "tarih": f"{t[:4]}-{t[4:6]}-{t[6:]}",
                             **{k: gun[t].get(k, "") for k in GHCN_ELEMAN.values()}})
        istasyonlar.append({"istasyon": sid, "wmo": m["wmo"], "ad": m["ad"], "enlem": m["enlem"], "boylam": m["boylam"],
                            "rakim_m": m["rakim_m"], "il": il, "il_yontemi": yontem,
                            "gun_2015_2025": len(gun), "tmax_gun": sum(1 for v in gun.values() if "tmax_c" in v),
                            "yagis_gun": sum(1 for v in gun.values() if "yagis_mm" in v),
                            "son_tarih": max(gun) if gun else ""})
        dosyalar.append({"dosya": fp.name, "sha256": sha256_file(fp)})
    alanlar = ["istasyon", "il", "tarih", *GHCN_ELEMAN.values()]
    with open(hedef, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        import io
        f = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        w = csv.DictWriter(f, fieldnames=alanlar, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)
        f.flush()
        f.detach()
    with open(istasyon_yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(istasyonlar[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(istasyonlar)
    kapsam = Counter(i["il"] for i in istasyonlar if i["il"] and i["tmax_gun"])
    Path(manifest).write_text(json.dumps({
        "kaynak": "NOAA NCEI GHCN-Daily, AWS Open Data (noaa-ghcn-pds, csv/by_station); editör paketi 9 Aralık 2026 (arşiv 9 Kasım 2026'ya kadar)",
        "kaynak_sayfa": "https://registry.opendata.aws/noaa-ghcn/",
        "lisans": "ABD kamu verisi; NOAA kullanım koşulları. WMO kaynaklı veriler için WMO Res. 40 koşulları: doğrulanmadı.",
        "koken": "Türkiye istasyonlarının kökeni MGM (WMO ağı); MGM'den bağımsız kaynak değildir.",
        "il_atamasi": "İstasyon koordinatı geoBoundaries TUR ADM1 (tam çözünürlük) sınırında; paketteki ad ve Highcharts sınırı "
                      "ataması kullanılmadı (sınır dosyasının lisansı belirsiz).",
        "donem": f"{GHCN_YIL[0]}–{GHCN_YIL[1]}", "kalite_bayragi_ayiklanan": dict(ayiklanan),
        "istasyon": len(istasyonlar), "tmax_verisi_olan_il": len(kapsam), "gunluk_dosya": Path(hedef).name,
        "gunluk_sha256": sha256_file(hedef), "satir": len(satirlar), "dosyalar": dosyalar}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    return {"satir": len(satirlar), "istasyon": len(istasyonlar), "tmax_verisi_olan_il": len(kapsam), "ayiklanan": dict(ayiklanan)}



def ghcn_karsilastir(gunluk_yol=GHCN_GUNLUK, istasyon_yol=GHCN_ISTASYON, agera5_yol=AGERA5_ORNEK):
    """GHCN istasyonu (ölçüm) ile AgERA5 il merkezi tek hücresi; AgERA5 günlük örneği olan illerde (Adana, Ankara, Hatay,
    Mersin). Yanlılık = AgERA5 − istasyon. Aylık yağış yalnız istasyonda ayın bütün günleri varsa."""
    import calendar
    ag = defaultdict(dict)
    for r in _oku_gz(agera5_yol):
        ag[r["il"]][r["tarih"]] = r
    st = {r["istasyon"]: r for r in csv.DictReader(open(istasyon_yol, encoding="utf-8"))}
    gs = defaultdict(dict)
    for r in _oku_gz(gunluk_yol):
        if r["il"] in ag:
            gs[r["istasyon"]][r["tarih"]] = r
    rapor = {}
    for sid, gun in sorted(gs.items()):
        il = st[sid]["il"]
        ortak = sorted(set(gun) & set(ag[il]))
        out = {"istasyon": f"{sid} {st[sid]['ad']}", "il": il, "ortak_gun": len(ortak)}
        for k in ("tmax_c", "tmin_c"):
            xs = [float(gun[t][k]) for t in ortak if gun[t][k] != "" and ag[il][t][k] != ""]
            ys = [float(ag[il][t][k]) for t in ortak if gun[t][k] != "" and ag[il][t][k] != ""]
            out[k] = _ist(xs, ys)
        don = defaultdict(lambda: [0, 0, 0])
        for t in ortak:
            if gun[t]["tmin_c"] != "" and ag[il][t]["tmin_c"] != "":
                d = don[t[:4]]
                d[0] += 1
                d[1] += float(gun[t]["tmin_c"]) < 0
                d[2] += float(ag[il][t]["tmin_c"]) < 0
        out["don_gunu_yillik"] = {y: {"gun": v[0], "istasyon": v[1], "agera5": v[2]} for y, v in sorted(don.items())}
        ay_s, ay_a, ay_n = defaultdict(float), defaultdict(float), defaultdict(int)
        for t, r in gun.items():
            if r["yagis_mm"] != "":
                ay_s[t[:7]] += float(r["yagis_mm"])
                ay_n[t[:7]] += 1
        for t, r in ag[il].items():
            if r["yagis_mm"] != "":
                ay_a[t[:7]] += float(r["yagis_mm"])
        tam = sorted(a for a, nn in ay_n.items() if nn == calendar.monthrange(int(a[:4]), int(a[5:]))[1] and a in ay_a)
        out["aylik_yagis"] = {**_ist([ay_s[a] for a in tam], [ay_a[a] for a in tam]), "tam_ay": len(tam)}
        rapor[sid] = out
    return rapor


if __name__ == "__main__":
    sys.exit(main())
