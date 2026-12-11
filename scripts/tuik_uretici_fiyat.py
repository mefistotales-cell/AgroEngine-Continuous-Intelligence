"""TÜİK aylık tarım ürünü madde fiyatları (üretici fiyatı) → `datasets/pazar/tuik_uretici_fiyat_aylik.csv`.

Girdi: `tuik-sdmx-aylik` iş akışının `veri-tuik-sdmx` Release ekindeki ZIP ve manifest (SDMX akışı
DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2). Ağa çıkmaz; yalnız verilen dosyaları okur.

Kurallar:
- Kaynak künyesi (SHA-256, paket, indirme zamanı) yanındaki `tuik_uretici_fiyat_manifest.json`'dadır.
- Birim tablodaki gibi korunur: TL/kg, TL/baş, TL/adet, TL/m³ ve TL/ster birbirine çevrilmez.
- Kayıt olmayan ay yazılmaz; sıfır fiyat üretilmez (ör. portakal yalnız sezon aylarında).
- Türkiye geneli aylık ortalama üretici fiyatıdır; il fiyatı ya da borsa işlem fiyatı değildir.
- Ürün anahtarı yalnız MEDAS ürün anahtarıyla bire bir örtüşen maddeye verilir; kapsamı farklı ya da birden çok
  çeşide bölünmüş maddelerde boş kalır ve nedeni `eslesme_notu` sütununa yazılır.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

DATAFLOW = "DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "pazar" / "tuik_uretici_fiyat_aylik.csv"
URL = "https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019"

# TÜİK madde kodu → MEDAS / pazar ürün anahtarı (yalnız bire bir örtüşenler)
ANAHTAR = {
    "01_11_20_00_00": "maize", "01_11_31": "barley", "01_12_10_00_00": "rice", "01_11_73_00_00": "chickpea",
    "01_11_81_00_00": "soy", "01_11_82_00_00": "peanut", "01_13_21_00_00": "watermelon", "01_13_29_00_00": "melon",
    "01_13_32": "cucumber", "01_13_34": "tomato", "01_13_43_00_02": "onion", "01_13_51_00_00": "potato",
    "01_13_71_00_00": "sugar_beet", "01_16_11_00_01": "cotton", "01_21_1": "grape", "01_22_12_00_00": "banana",
    "01_23_11_00_01": "grapefruit", "01_23_12_00_00": "lemon", "01_23_13": "orange", "01_23_14_02": "mandarin",
    "01_24_10": "apple", "01_25_33_00_00": "hazelnut", "01_25_90_00_03": "pomegranate", "01_26_1": "olive",
    "01_27_12_00_00": "tea", "01_41_20_00_01": "raw_cow_milk", "01_45_21": "raw_sheep_milk",
    "01_45_22": "raw_goat_milk", "01_41_10": "dairy_cattle_live",
}
NOT = {
    "01_11_1": "TÜİK maddesi durum buğdayını içerir; MEDAS 'wheat' durum hariçtir",
    "01_11_95": "yağlık ve çerezlik ayçiçeği ayrılmamış",
    "01_11_74_00_01": "mercimek iki çeşide bölünmüş (kırmızı/yeşil); ağırlıksız birleştirilmez",
    "01_11_74_00_02": "mercimek iki çeşide bölünmüş (kırmızı/yeşil); ağırlıksız birleştirilmez",
    "01_13_31_00_01": "biber üç çeşide bölünmüş; ağırlıksız birleştirilmez",
    "01_13_31_00_02": "biber üç çeşide bölünmüş; ağırlıksız birleştirilmez",
    "01_13_31_00_03": "biber üç çeşide bölünmüş; ağırlıksız birleştirilmez",
}
BIRIM = {"TRY_KG": "TL/kg", "TRY_HD": "TL/baş", "TRY_PN": "TL/adet", "TRY_M3": "TL/m³", "TRY_STR": "TL/ster"}
SUTUNLAR = ["madde_kodu", "madde_adi", "urun_anahtari", "eslesme_notu", "birim", "donem", "deger", "gozlem_durumu"]
MANIFEST = OUT.with_name("tuik_uretici_fiyat_manifest.json")


def _kod(etiket):
    """'01_23_13: Oranges' → ('01_23_13', 'Oranges')."""
    kod, _, ad = (etiket or "").partition(": ")
    return kod.strip(), ad.strip()


def donustur(zip_yolu, manifest_yolu):
    zb = Path(zip_yolu).read_bytes()
    man = json.loads(Path(manifest_yolu).read_text(encoding="utf-8"))
    kayit = next((v for v in man.get("veri_setleri", []) if v.get("id") == DATAFLOW), None)
    if not kayit or kayit.get("sonuc") != "tamam":
        raise SystemExit(f"{DATAFLOW} manifestte tamam değil")
    with zipfile.ZipFile(io.BytesIO(zb)) as z:
        ham = z.read(kayit["dosya"])
    sha = hashlib.sha256(ham).hexdigest()
    if sha != kayit["sha256"]:
        raise SystemExit(f"SHA-256 uyuşmuyor: {sha} ≠ {kayit['sha256']}")
    okuyucu = csv.DictReader(io.StringIO(ham.decode("utf-8")))
    madde_sutunu = next(c for c in okuyucu.fieldnames if c.startswith("TAORBA"))
    satirlar, gorulen = [], set()
    for r in okuyucu:
        if not r["DEGISIM: Index-Change"].startswith("21:"):  # yalnız fiyat; endeks ve değişim oranı değil
            continue
        deger = (r["OBS_VALUE"] or "").strip()
        if not deger:
            continue  # boş gözlem yazılmaz, sıfır sayılmaz
        kod, ad = _kod(r[madde_sutunu])
        birim_kodu = _kod(r["UNIT_MEASURE: Unit of measure"])[0]
        if birim_kodu not in BIRIM:
            raise SystemExit(f"bilinmeyen birim {birim_kodu} ({kod})")
        if _kod(r["REF_AREA: Reference area"])[0] != "TR":
            raise SystemExit(f"Türkiye dışı alan: {r['REF_AREA: Reference area']}")
        anahtar = (kod, r["TIME_PERIOD: Time period"])
        if anahtar in gorulen:
            raise SystemExit(f"mükerrer gözlem {anahtar}")
        gorulen.add(anahtar)
        satirlar.append({
            "madde_kodu": kod, "madde_adi": ad, "urun_anahtari": ANAHTAR.get(kod, ""),
            "eslesme_notu": NOT.get(kod, "" if kod in ANAHTAR else "MEDAS ürün anahtarı yok"),
            "birim": BIRIM[birim_kodu], "donem": r["TIME_PERIOD: Time period"], "deger": f"{float(deger):.2f}",
            "gozlem_durumu": r.get("OBS_STATUS: Observation status") or "",
        })
    satirlar.sort(key=lambda x: (x["madde_kodu"], x["donem"]))
    donemler = sorted({x["donem"] for x in satirlar})
    kunye = {"kaynak": "TÜİK, Tarım Ürünleri Üretici Fiyat Endeksi madde fiyatları (SDMX Web Servisi)",
             "kaynak_akis": DATAFLOW, "kaynak_url": URL, "portal": man.get("kaynak_url", ""),
             "kapsam": "Türkiye", "fiyat_turu": "aylık ortalama üretici fiyatı; il fiyatı ve borsa işlem fiyatı değildir",
             "kaynak_csv": kayit["dosya"], "kaynak_csv_sha256": sha, "kaynak_paket": Path(zip_yolu).name,
             "kaynak_paket_sha256": hashlib.sha256(zb).hexdigest(), "indirme_zamani": man.get("indirme_zamani", ""),
             "donem": [donemler[0], donemler[-1]] if donemler else None, "satir": len(satirlar),
             "madde": len({x["madde_kodu"] for x in satirlar}),
             "urun_anahtarli_madde": len({x["madde_kodu"] for x in satirlar if x["urun_anahtari"]}),
             "donem_notu": "istek 2019'dan başlar; akış (V2, 2020=100 tabanı) ilk gözlemi 2024-01",
             "lisans": "kanit_gerekli: bu akışta gizlilik (GIZLILIK) alanı boş; TÜİK kullanım koşulu bu çalışmada ayrıca "
                       "doğrulanmadı. Kullanımda kaynak gösterilir; siteye yayın kapalı",
             "birim_carpani": "akışta boş; değerler birim başına TL olarak okunur",
             "publish_enabled": False}
    return satirlar, kunye


def yaz(satirlar, kunye, out=OUT):
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_name("tuik_uretici_fiyat_manifest.json").write_text(
        json.dumps(kunye, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SUTUNLAR, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--zip", required=True, help="tuik_sdmx_YYYY-MM.zip (veri-tuik-sdmx Release eki)")
    p.add_argument("--manifest", required=True, help="tuik_sdmx_YYYY-MM_manifest.json")
    p.add_argument("--out", default=str(OUT))
    a = p.parse_args(argv)
    s, kunye = donustur(a.zip, a.manifest)
    yaz(s, kunye, Path(a.out))
    print(f"{len(s)} satır, {len({x['madde_kodu'] for x in s})} madde → {a.out}")


if __name__ == "__main__":
    main()
