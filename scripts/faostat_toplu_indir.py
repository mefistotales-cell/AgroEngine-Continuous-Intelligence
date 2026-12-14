"""FAOSTAT toplu dosyalarını indirir; Türkiye ve karşılaştırma ülkelerinin satırlarını ayıklar (elle ya da haftalık).

Kaynak: FAOSTAT toplu indirme (bulks-faostat.fao.org), anahtar gerekmez. Dosya adları sabit yazılmaz;
FAOSTAT'ın kendi listesinden (`datasets_E.json`) okunur, FAO adı değiştirse de iş bozulmaz.

Veri setleri:
- QCL: üretim, ekili/hasat alanı, verim, hayvan sayıları ve hayvansal ürünler
- PP: üretici fiyatları
- RL: arazi kullanımı (tarım alanı, sulanan alan)
- RFN: besin maddesine göre gübre (N, P2O5, K2O)
- RP: tarım ilacı kullanımı

Ülkeler M49 numarasıyla seçilir: Türkiye 792 ve karşılaştırma için Yunanistan 300, İspanya 724, İtalya 380,
Mısır 818, İran 364, Bulgaristan 100, Fas 504, Özbekistan 860, Ukrayna 804, Rusya 643.
FAOSTAT'ın Türkiye verisi büyük ölçüde TÜİK kökenlidir (bayrak sütununa bakılır); bağımsız ikinci kaynak sayılmaz.

    python -m scripts.faostat_toplu_indir --out faostat
"""
import argparse
import csv
import datetime as dt
import gzip
import hashlib
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

KATALOG = "https://bulks-faostat.fao.org/production/datasets_E.json"
KODLAR = ("QCL", "PP", "RL", "RFN", "RP")
ULKELER = {"792": "Türkiye", "300": "Yunanistan", "724": "İspanya", "380": "İtalya", "818": "Mısır", "364": "İran",
           "100": "Bulgaristan", "504": "Fas", "860": "Özbekistan", "804": "Ukrayna", "643": "Rusya"}
IZINLI_HOST = "bulks-faostat.fao.org"


def _getir(url, deneme=4, timeout=300):
    if urllib.parse.urlparse(url).hostname != IZINLI_HOST:
        raise RuntimeError(f"Beklenmeyen adres: {url}")
    son = None
    for i in range(deneme):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "AgroEngine/1.0 (+github.com/mefistotales-cell)"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except (urllib.error.URLError, OSError) as e:
            son = e
            time.sleep(15 * (i + 1))
    raise RuntimeError(f"İndirilemedi: {url} ({type(son).__name__})")


def katalog(ham):
    """datasets_E.json -> {kod: kayıt}. Yalnız bulks-faostat.fao.org adresli kayıtlar."""
    d = json.loads(ham)
    out = {}
    for k in d["Datasets"]["Dataset"]:
        yer = k.get("FileLocation") or ""
        if k.get("DatasetCode") and yer.startswith(f"https://{IZINLI_HOST}/"):
            out[k["DatasetCode"]] = k
    return out


def m49(deger):
    """FAOSTAT M49 alanı "'792" ya da "792" gibi gelir."""
    return (deger or "").strip().lstrip("'").lstrip("0") or ""


def ayikla(zip_bayt, ulkeler=ULKELER):
    """Normalleştirilmiş CSV'den ülke satırları: (başlık, satırlar, csv adı)."""
    with zipfile.ZipFile(io.BytesIO(zip_bayt)) as z:
        adlar = [n for n in z.namelist() if n.lower().endswith(".csv") and "all_data" in n.lower()]
        if not adlar:
            raise RuntimeError("ZIP içinde All_Data CSV yok")
        ad = adlar[0]
        with z.open(ad) as f:
            metin = io.TextIOWrapper(f, encoding="latin-1", newline="")
            r = csv.reader(metin)
            baslik = next(r)
            try:
                i = baslik.index("Area Code (M49)")
            except ValueError:
                raise RuntimeError(f"{ad}: 'Area Code (M49)' sütunu yok") from None
            istenen = {k.lstrip("0") for k in ulkeler}
            satirlar = [row for row in r if len(row) > i and m49(row[i]) in istenen]
    return baslik, satirlar, ad


def indir(out, kodlar=KODLAR, getir=_getir):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    zaman = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    kat_ham = getir(KATALOG)
    (out / "datasets_E.json").write_bytes(kat_ham)
    kat = katalog(kat_ham)
    kayit = []
    for kod in kodlar:
        k = kat.get(kod)
        if not k:
            kayit.append({"kod": kod, "durum": "katalogda_yok"})
            print(f"::warning::{kod} FAOSTAT listesinde yok", flush=True)
            continue
        ham = getir(k["FileLocation"])
        if not zipfile.is_zipfile(io.BytesIO(ham)):
            kayit.append({"kod": kod, "durum": "bozuk_zip"})
            continue
        ad = Path(urllib.parse.urlparse(k["FileLocation"]).path).name
        (out / ad).write_bytes(ham)
        baslik, satirlar, csv_ad = ayikla(ham)
        cikti = out / f"faostat_{kod.lower()}_tr_karsilastirma.csv.gz"
        with gzip.open(cikti, "wt", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(baslik)
            w.writerows(satirlar)
        ulke_say = {}
        i = baslik.index("Area Code (M49)")
        for row in satirlar:
            u = ULKELER.get(m49(row[i]).zfill(3), m49(row[i]))
            ulke_say[u] = ulke_say.get(u, 0) + 1
        kayit.append({"kod": kod, "durum": "tamam", "ad": k.get("DatasetName"), "faostat_guncelleme": k.get("DateUpdate"),
                      "kaynak": k["FileLocation"], "ham_dosya": ad, "ham_bayt": len(ham),
                      "ham_sha256": hashlib.sha256(ham).hexdigest(), "csv": csv_ad, "ayiklanan_dosya": cikti.name,
                      "ayiklanan_satir": len(satirlar), "ulke_satir": ulke_say})
        print(f"{kod}: {len(ham) / 1e6:.1f} MB, {len(satirlar)} satır ({', '.join(f'{u} {n}' for u, n in sorted(ulke_say.items()))})",
              flush=True)
        time.sleep(2)
    manifest = {"kaynak": "FAOSTAT toplu indirme", "katalog": KATALOG, "indirme_zamani": zaman, "ulkeler_m49": ULKELER,
                "publish_enabled": False, "lisans": "FAO, CC BY-NC-SA 3.0 IGO (FAOSTAT kullanım koşulları); kaynak gösterilir.",
                "not": "FAOSTAT Türkiye verisi büyük ölçüde TÜİK kökenlidir; bağımsız ikinci kaynak sayılmaz, aktarım "
                       "tutarlılığı ve ülke karşılaştırması için kullanılır.", "veri_setleri": kayit}
    (out / "faostat_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default="faostat")
    a = p.parse_args(argv)
    m = indir(a.out)
    tamam = sum(1 for k in m["veri_setleri"] if k["durum"] == "tamam")
    print(json.dumps({"tamam": tamam, "istenen": len(KODLAR)}, ensure_ascii=False))
    return 0 if tamam == len(KODLAR) else 1


if __name__ == "__main__":
    sys.exit(main())
