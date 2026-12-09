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
from collections import defaultdict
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
    """python -m app.istasyon_noaa isle <ham dizin> | karsilastir"""
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["isle"] and len(argv) == 2:
        print(json.dumps(isle(argv[1]), ensure_ascii=False))
        return 0
    if argv[:1] == ["karsilastir"]:
        print(json.dumps(karsilastir(), ensure_ascii=False, indent=1))
        return 0
    print(main.__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
