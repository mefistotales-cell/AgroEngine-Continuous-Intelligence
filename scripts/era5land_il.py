"""ERA5-Land saatlik ham veriden 81 il günlük, aylık ve yıllık seriler.

Girdi: `veri-era5-land-saatlik` Release ekleri (2015-01…2025-12, ay başına bir ZIP; liste, bayt ve SHA-256
`datasets/iklim/era5land_saatlik/manifest.json`). Ekler `scripts/era5land_saatlik_getir.py getir DİZİN` ile iner.
Her ZIP işlenmeden önce manifestteki SHA-256 ile denetlenir; tutmazsa iş durur.

Gün tanımı UTC'dir (Türkiye saati değil):
  * t2m (anlık): günün 00…23 UTC saatlerinden ortalama, en düşük, en yüksek (hücrede, sonra ile).
  * swvl1…4 (anlık): günün 24 saatlik ortalaması.
  * tp ve e (birikimli): ERA5-Land'de 00 UTC'den başlayarak birikir; D gününün toplamı D+1 günü 00 UTC
    değeridir. Bu yüzden ayın son günü bir sonraki ayın ilk saatinden okunur; 2025-12-31'in toplamı için
    2026-01-01 00 UTC dosyada yoktur, o gün yağış ve buharlaşma boş kalır (uydurulmaz).
  * e işaret kuralı: ECMWF'de buharlaşma negatiftir; burada buharlasma_mm = -e × 1000 (pozitif = buharlaşma).

İl ortalaması `worldcover_agera5_hucre_agirlik.csv.gz` (aynı 0,1° ızgara) ile iki ağırlıkla yapılır:
  * tarim: WorldCover 2021 tarım alanı (km²) ağırlığı (birincil; günlük örnek bu ağırlıkla),
  * alan: il sınırı içindeki hücre alanı ağırlığı.
Maskeli (deniz) ya da ızgara dışı hücre ağırlığı paydadan düşer; kapsama sütunu bunu gösterir.

Kullanım:
  python scripts/era5land_il.py --dizin ZIP_DIZINI [--gunluk-tam ÇIKTI.csv.gz]
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
IKLIM = KOK / "datasets" / "iklim"
MANIFEST = IKLIM / "era5land_saatlik" / "manifest.json"
AGIRLIK = IKLIM / "worldcover_agera5_hucre_agirlik.csv.gz"
ORNEK_ILLER = (1, 6, 31, 33)  # Adana, Ankara, Hatay, Mersin (AgERA5 günlük örneğiyle aynı)
GUNLUK_ALANLAR = ["il", "plaka", "tarih", "t2m_ort_c", "t2m_min_c", "t2m_max_c", "yagis_mm", "buharlasma_mm",
                  "swvl1", "swvl2", "swvl3", "swvl4", "kapsama_tarim", "kaynak_turu"]
AYLIK_ALANLAR = ["il", "plaka", "yil", "ay", "agirlik", "gun_sayisi", "t2m_ort_c", "t2m_min_ort_c",
                 "t2m_max_ort_c", "t2m_min_en_dusuk_c", "t2m_max_en_yuksek_c", "don_gunu_tmin_lt0",
                 "sicak_gun_tmax_ge35", "yagis_toplam_mm", "yagis_gun_sayisi", "yagisli_gun_ge1mm",
                 "buharlasma_toplam_mm", "swvl1_ort", "swvl2_ort", "swvl3_ort", "swvl4_ort", "kapsama"]
YILLIK_ALANLAR = ["il", "plaka", "yil", "agirlik", "gun_sayisi", "t2m_ort_c", "t2m_min_en_dusuk_c",
                  "t2m_max_en_yuksek_c", "don_gunu_tmin_lt0", "sicak_gun_tmax_ge35", "yagis_toplam_mm",
                  "yagis_gun_sayisi", "buharlasma_toplam_mm", "swvl1_ort", "swvl2_ort", "swvl3_ort",
                  "swvl4_ort", "kapsama"]
KAYNAK_TURU = "model_yeniden_analiz"
SAYISAL = ["t2m_ort_c", "t2m_min_c", "t2m_max_c", "yagis_mm", "buharlasma_mm", "swvl1", "swvl2", "swvl3", "swvl4"]


def agirliklar(yol=AGIRLIK):
    """[(plaka, il, enlem, boylam, alan_km2, tarim_km2)]"""
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        return [(int(r["plaka"]), r["il"], round(float(r["hucre_enlem"]), 1), round(float(r["hucre_boylam"]), 1),
                 float(r["il_hucre_alani_km2"]), float(r["tarim_alani_km2"])) for r in csv.DictReader(f)]


def matrisler(enlem, boylam, tablo):
    """Izgaraya göre ağırlık matrisleri (il × hücre) ve il başına toplam ağırlık (ızgara dışı dahil)."""
    import numpy as np

    plakalar = sorted({t[0] for t in tablo})
    pi = {p: k for k, p in enumerate(plakalar)}
    ei = {round(float(v), 1): i for i, v in enumerate(enlem)}
    bi = {round(float(v), 1): j for j, v in enumerate(boylam)}
    n = len(enlem) * len(boylam)
    W = {"alan": np.zeros((len(plakalar), n)), "tarim": np.zeros((len(plakalar), n))}
    toplam = {"alan": np.zeros(len(plakalar)), "tarim": np.zeros(len(plakalar))}
    for p, _, la, lo, a, t in tablo:
        k = pi[p]
        toplam["alan"][k] += a
        toplam["tarim"][k] += t
        i, j = ei.get(la), bi.get(lo)
        if i is None or j is None:
            continue
        W["alan"][k, i * len(boylam) + j] += a
        W["tarim"][k, i * len(boylam) + j] += t
    return plakalar, W, toplam


def il_ortalamasi(V, W, toplam):
    """V: (gün, hücre) NaN'lı; W: (il, hücre). Döner (gün, il) ortalama ve (il,) en düşük günlük kapsama."""
    import numpy as np

    gecerli = ~np.isnan(V)
    pay = np.nan_to_num(V) @ W.T
    payda = gecerli.astype(float) @ W.T
    with np.errstate(invalid="ignore", divide="ignore"):
        ort = np.where(payda > 0, pay / payda, np.nan)
        kapsama = np.where(toplam > 0, payda.min(axis=0) / toplam, np.nan)  # ayın en kötü günü
    return ort, kapsama


def sha256(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def ay_oku(zip_yol):
    """ZIP içindeki NetCDF → (günler, alanlar{ad: (24·gün, enlem, boylam) dizisi}, enlem, boylam)."""
    import netCDF4
    import numpy as np

    with zipfile.ZipFile(zip_yol) as z:
        adlar = [n for n in z.namelist() if n.endswith(".nc")]
        if len(adlar) != 1:
            raise SystemExit(f"{zip_yol}: tek .nc bekleniyordu: {adlar}")
        veri = z.read(adlar[0])
    d = netCDF4.Dataset("bellek", memory=veri)
    try:
        zaman = d["valid_time"][:]
        saatler = [datetime.fromtimestamp(int(s), tz=timezone.utc) for s in zaman]
        if any(s.minute or s.second for s in saatler) or len(saatler) % 24 or saatler[0].hour != 0:
            raise SystemExit(f"{zip_yol}: beklenmeyen saat düzeni")
        alanlar = {}
        for ad in ("t2m", "tp", "e", "swvl1", "swvl2", "swvl3", "swvl4"):
            alanlar[ad] = np.ma.filled(d[ad][:].astype("float64"), np.nan)
        enlem = np.asarray(d["latitude"][:], dtype="float64")
        boylam = np.asarray(d["longitude"][:], dtype="float64")
    finally:
        d.close()
    gunler = [s.date() for s in saatler[::24]]
    return gunler, alanlar, enlem, boylam


def ay_gunluk(gunler, a, sonraki_00):
    """Hücre düzeyinde günlük değerler: {ad: (gün, hücre)}; birikimli toplamlar için bir sonraki ayın 00 UTC'si."""
    import numpy as np

    g = len(gunler)
    n = a["t2m"].shape[1] * a["t2m"].shape[2]
    s = {k: v.reshape(g, 24, n) for k, v in a.items()}
    t = s["t2m"] - 273.15
    out = {"t2m_ort_c": t.mean(axis=1), "t2m_min_c": t.min(axis=1), "t2m_max_c": t.max(axis=1)}
    for k in ("swvl1", "swvl2", "swvl3", "swvl4"):
        out[k] = s[k].mean(axis=1)
    # D gününün toplamı D+1 00 UTC: ayın kendi 00 UTC değerleri 1..g-1. günlerin önceki günüdür
    for k, ad, carp in (("tp", "yagis_mm", 1000.0), ("e", "buharlasma_mm", -1000.0)):
        sifir = s[k][:, 0, :]  # (gün, hücre): her günün 00 UTC değeri = önceki günün toplamı
        ileri = np.empty((g, n))
        ileri[:-1] = sifir[1:]
        ileri[-1] = sonraki_00[k].reshape(n) if sonraki_00 is not None else np.nan
        out[ad] = ileri * carp
    out["yagis_mm"] = np.where(out["yagis_mm"] < 0, 0.0, out["yagis_mm"])  # sayısal artıklar (-1e-9 gibi)
    return out


def yuvarla(v, n=3):
    import math

    return "" if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), n)


def isle(dizin, gunluk_tam=None):
    import numpy as np

    dizin = Path(dizin)
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    dosyalar = sorted(m["dosyalar"], key=lambda k: k["ek"])
    tablo = agirliklar()
    il_adi = {t[0]: t[1] for t in tablo}
    denetim = []
    for k in dosyalar:
        yol = dizin / k["ek"]
        if not yol.exists() or yol.stat().st_size != k["bayt"] or sha256(yol) != k["sha256"]:
            raise SystemExit(f"{yol}: yok ya da manifestle tutmuyor")
        denetim.append(k["ek"])

    aylik_ham = {"alan": [], "tarim": []}  # (tarih, plaka, değerler) iki ağırlık
    kapsama = {}
    onceki = None
    plakalar = W = toplam = None
    for i, k in enumerate(dosyalar):
        gunler, a, enlem, boylam = onceki if onceki else ay_oku(dizin / k["ek"])
        sonraki = ay_oku(dizin / dosyalar[i + 1]["ek"]) if i + 1 < len(dosyalar) else None
        if plakalar is None:
            plakalar, W, toplam = matrisler(enlem, boylam, tablo)
        if sonraki is not None:
            if sonraki[0][0] != date.fromordinal(gunler[-1].toordinal() + 1):
                raise SystemExit(f"{k['ek']}: sonraki ay bitişik değil")
            sonraki_00 = {ad: sonraki[1][ad][0] for ad in ("tp", "e")}
        else:
            sonraki_00 = None
        hucre = ay_gunluk(gunler, a, sonraki_00)
        for agirlik in ("alan", "tarim"):
            sonuc = {}
            for ad in SAYISAL:
                ort, kap = il_ortalamasi(hucre[ad], W[agirlik], toplam[agirlik])
                sonuc[ad] = ort
                if ad == "t2m_ort_c":
                    for p, kv in zip(plakalar, kap):
                        kapsama.setdefault((agirlik, p), set()).add(round(float(kv), 4))
            for gi, gun in enumerate(gunler):
                for pi, p in enumerate(plakalar):
                    satir = {ad: float(sonuc[ad][gi, pi]) for ad in SAYISAL}
                    aylik_ham[agirlik].append((gun, p, satir))
        onceki = sonraki
        print(f"{k['ek']}: {len(gunler)} gün")

    kap = {key: min(v) for key, v in kapsama.items()}
    tum_gunluk = [{"il": il_adi[p], "plaka": p, "tarih": g.isoformat(),
                   **{ad: yuvarla(v.get(ad), 4 if ad.startswith("swvl") else 2) for ad in SAYISAL},
                   "kapsama_tarim": kap[("tarim", p)], "kaynak_turu": KAYNAK_TURU}
                  for g, p, v in aylik_ham["tarim"]]
    tum_gunluk.sort(key=lambda r: (r["plaka"], r["tarih"]))

    def topla(satirlar, anahtar):
        gruplar = {}
        for g, p, v in satirlar:
            gruplar.setdefault((p,) + anahtar(g), []).append(v)
        return gruplar

    def ozet(liste):
        def dizi(ad):
            return np.array([v[ad] for v in liste], dtype=float)
        tmin, tmax, yag = dizi("t2m_min_c"), dizi("t2m_max_c"), dizi("yagis_mm")
        yag_gecerli = yag[~np.isnan(yag)]
        buh = dizi("buharlasma_mm")
        return {
            "gun_sayisi": len(liste),
            "t2m_ort_c": yuvarla(np.nanmean(dizi("t2m_ort_c")), 2),
            "t2m_min_ort_c": yuvarla(np.nanmean(tmin), 2),
            "t2m_max_ort_c": yuvarla(np.nanmean(tmax), 2),
            "t2m_min_en_dusuk_c": yuvarla(np.nanmin(tmin), 2),
            "t2m_max_en_yuksek_c": yuvarla(np.nanmax(tmax), 2),
            "don_gunu_tmin_lt0": int(np.sum(tmin < 0)),
            "sicak_gun_tmax_ge35": int(np.sum(tmax >= 35)),
            "yagis_toplam_mm": yuvarla(yag_gecerli.sum(), 1),
            "yagis_gun_sayisi": int(len(yag_gecerli)),
            "yagisli_gun_ge1mm": int(np.sum(yag_gecerli >= 1)),
            "buharlasma_toplam_mm": yuvarla(buh[~np.isnan(buh)].sum(), 1),
            **{f"swvl{i}_ort": yuvarla(np.nanmean(dizi(f"swvl{i}")), 4) for i in range(1, 5)},
        }

    aylik, yillik = [], []
    for agirlik in ("alan", "tarim"):
        for (p, y, a), liste in sorted(topla(aylik_ham[agirlik], lambda g: (g.year, g.month)).items()):
            aylik.append({"il": il_adi[p], "plaka": p, "yil": y, "ay": a, "agirlik": agirlik, **ozet(liste),
                          "kapsama": kap[(agirlik, p)]})
        for (p, y), liste in sorted(topla(aylik_ham[agirlik], lambda g: (g.year,)).items()):
            o = ozet(liste)
            yillik.append({"il": il_adi[p], "plaka": p, "yil": y, "agirlik": agirlik,
                           **{k: o[k] for k in YILLIK_ALANLAR if k in o}, "kapsama": kap[(agirlik, p)]})
    aylik.sort(key=lambda r: (r["plaka"], r["agirlik"], r["yil"], r["ay"]))
    yillik.sort(key=lambda r: (r["plaka"], r["agirlik"], r["yil"]))

    ciktilar = {}
    ornek = [r for r in tum_gunluk if r["plaka"] in ORNEK_ILLER]
    for ad, alanlar, satirlar in (("era5land_il_aylik.csv.gz", AYLIK_ALANLAR, aylik),
                                  ("era5land_il_yillik.csv.gz", YILLIK_ALANLAR, yillik),
                                  ("era5land_il_gunluk_ornek.csv.gz", GUNLUK_ALANLAR, ornek)):
        ciktilar[ad] = yaz(IKLIM / ad, alanlar, satirlar)
    if gunluk_tam:
        ciktilar[Path(gunluk_tam).name] = yaz(Path(gunluk_tam), GUNLUK_ALANLAR, tum_gunluk)

    eksik = {ad: sum(1 for r in tum_gunluk if r[ad] == "") for ad in SAYISAL}
    manifest = {
        "uretim_tarihi": date.today().isoformat(),
        "kaynak": "ERA5-Land saatlik (reanalysis-era5-land), veri-era5-land-saatlik Release ekleri",
        "kok_turu": "model_yeniden_analiz", "olcum_degil": True, "cozunurluk_derece": 0.1,
        "doi": "https://doi.org/10.24381/cds.e2161bac", "lisans": "CC BY 4.0",
        "atif": ("Muñoz Sabater, J. (2019): ERA5-Land hourly data from 1950 to present. C3S CDS. "
                 "Contains modified Copernicus Climate Change Service information 2026."),
        "girdi_dosyalari": len(denetim), "girdi_denetimi": "her ZIP manifestteki bayt ve SHA-256 ile tuttu",
        "gun_araligi": [tum_gunluk[0]["tarih"], max(r["tarih"] for r in tum_gunluk)] if tum_gunluk else [],
        "il_sayisi": len(plakalar or []), "gunluk_satir": len(tum_gunluk), "eksik_gunluk_deger": eksik,
        "gun_tanimi": "UTC; tp ve e için D günü = D+1 00 UTC birikimi; t2m ve swvl 00…23 UTC",
        "agirlik_tablosu": AGIRLIK.name,
        "kapsama_en_dusuk": {a: min(v for (aa, _), v in kap.items() if aa == a) for a in ("alan", "tarim")},
        "ciktilar": ciktilar,
        "depoda_olmayan": ("Tam günlük seri (81 il, tarım ağırlıklı) depoya girmez; --gunluk-tam ile yerelde "
                           "üretilir, SHA-256'sı burada."),
    }
    (IKLIM / "era5land_il_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                                                     encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("gun_araligi", "gunluk_satir", "eksik_gunluk_deger",
                                                "kapsama_en_dusuk")}, ensure_ascii=False))
    return manifest


def yaz(yol, alanlar, satirlar):
    t = io.StringIO()
    w = csv.DictWriter(t, fieldnames=alanlar, lineterminator="\n")
    w.writeheader()
    w.writerows(satirlar)
    veri = gzip.compress(t.getvalue().encode("utf-8"), mtime=0)
    Path(yol).write_bytes(veri)
    return {"sha256": hashlib.sha256(veri).hexdigest(), "bayt": len(veri), "satir": len(satirlar)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dizin", required=True, help="Release ZIP'lerinin bulunduğu dizin")
    ap.add_argument("--gunluk-tam", help="tam günlük seriyi bu yola yaz (depoya girmez)")
    a = ap.parse_args(argv)
    isle(a.dizin, a.gunluk_tam)


if __name__ == "__main__":
    main()
