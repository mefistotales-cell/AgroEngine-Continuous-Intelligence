"""81 il × ürün maliyet kapsam matrisi (V2 §5, kabul 4). Yeni motor değildir: her hücre mevcut maliyet motorunun
(`app.agroengine_hesap.calculate`) sonucundan, üretim durumu TÜİK üretim matrisinden (`datasets/pazar/il_urun_uretim_matrisi.csv`,
TÜİK MEDAS) okunur. Hiçbir değer tahmin edilmez; eksik kalem sıfır yazılmaz, nedeni sınıflanır.

    python scripts/maliyet_kapsam.py [--out datasets/maliyet]

Çıktılar:
  il_urun_maliyet_kapsami.csv   her il × ürün için yedi bileşenin durumu, tam/kısmi, kısmi aralık, fiyat yılları
  il_urun_maliyet_ozeti.json    sayımlar (sınıf, bileşen, neden) ve girdi dosyalarının sha256 değerleri
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import agroengine_hesap as ah  # noqa: E402

URETIM = ROOT / "datasets" / "pazar" / "il_urun_uretim_matrisi.csv"
ILLER = ROOT / "config" / "il_merkezleri.json"
OUT = ROOT / "datasets" / "maliyet"
# Hayvansal ürünlerde bitkisel yedi bileşen (gübre, mazot, ilaç, tohum, işçilik, sulama, kira) tanımlı değildir; eksik değil "uygulanmaz".
HAYVANSAL = {"cattle", "dairy", "goat", "sheep", "poultry", "honey"}
# Turunçgil (AGROVOC c_1641) TÜİK MEDAS'ta alt ürünleriyle yayımlanır; üretim durumu bunlardan okunur, değer toplanmaz.
ALT_URUN = {"citrus": ["orange", "mandarin", "lemon", "grapefruit"]}
# Neden sınıfları: motorun gerekçe metnindeki sabit ifadeler (sıra önemlidir: ilk eşleşen).
NEDEN = (("kullanım miktarı kaynağı yok", "miktar_yok"), ("miktarın dönemi belirsiz", "miktar_donemi_yok"),
         ("dönem uyuşmuyor", "donem_farki"), ("bölge uyumsuz", "bolge_fiyati_yok"), ("birim uyumsuz", "birim_uyusmuyor"),
         ("kaynaklı fiyat yok", "fiyat_yok"), ("miktar kaynaksız", "miktar_kaynaksiz"), ("miktar geçersiz", "miktar_gecersiz"))
COLS = ["il", "plaka", "urun_anahtari", "urun_adi", "katalogda", "uretim_durumu", "tuik_yil", "tuik_uretim_ton", "kapsam_sinifi",
        "hesaplanan_bilesen", *[f"b_{c}" for c in ah.COMPONENTS], "kismi_alt_tl_da", "kismi_ust_tl_da", "fiyat_yillari", "karisik_fiyat_yili"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def neden(reasons):
    txt = " | ".join(str(r) for r in reasons)
    return next((cls for key, cls in NEDEN if key in txt), "diger")


def uretim_matrisi(path=URETIM):
    return {(r["il"], r["urun_anahtari"]): r for r in csv.DictReader(open(path, encoding="utf-8"))}


def uretim(pz, il, key):
    """(durum, yıl, ton). Üretim matrisinde kaydı olmayan ürün 'tuik_kaydi_yok' olur, sıfır üretim sayılmaz."""
    if key in HAYVANSAL:
        return "hayvansal_medas_bitkisel_degil", "", ""
    subs = ALT_URUN.get(key)
    if subs:
        rows = [pz[(il, s)] for s in subs if (il, s) in pz]
        if any(r["uretim_durumu"] == "uretim_var" for r in rows):
            return "uretim_var (alt ürün: " + ", ".join(s for s in subs if (il, s) in pz and pz[(il, s)]["uretim_durumu"] == "uretim_var") + ")", \
                max(r["tuik_yil"] for r in rows), ""
        return ("tuik_sifir_uretim" if rows else "tuik_kaydi_yok"), "", ""
    r = pz.get((il, key))
    return (r["uretim_durumu"], r["tuik_yil"], r["tuik_uretim_ton"]) if r else ("tuik_kaydi_yok", "", "")


def satir(data, il, plaka, key, katalog, pz, names):
    dur, yil, ton = uretim(pz, il, key)
    row = {"il": il, "plaka": plaka, "urun_anahtari": key, "urun_adi": names.get(key, ""), "katalogda": "evet" if katalog else "hayır",
           "uretim_durumu": dur, "tuik_yil": yil, "tuik_uretim_ton": ton}
    blank = {f"b_{c}": "" for c in ah.COMPONENTS}
    if key in HAYVANSAL:
        return {**row, **blank, "kapsam_sinifi": "uygulanmaz_hayvansal", "hesaplanan_bilesen": "", "kismi_alt_tl_da": "", "kismi_ust_tl_da": "",
                "fiyat_yillari": "", "karisik_fiyat_yili": ""}
    if not katalog:
        return {**row, **blank, "kapsam_sinifi": "katalogda_yok", "hesaplanan_bilesen": "", "kismi_alt_tl_da": "", "kismi_ust_tl_da": "",
                "fiyat_yillari": "", "karisik_fiyat_yili": ""}
    r = ah.calculate(data, il, key)
    gaps = {g["component"]: g["reasons"] for g in r["gaps"]}
    for c in ah.COMPONENTS:
        row[f"b_{c}"] = "var" if c in r["components"] else neden(gaps.get(c, []))
    n = len(r["components"])
    pr = r["partial_total_range"]
    sinif = "tam" if r["complete"] else ("kismi" if n else ("miktar_kaynagi_yok" if all(row[f"b_{c}"] == "miktar_yok" for c in ah.COMPONENTS
                                                                                          if c != "kira") else "hesap_yok"))
    return {**row, "kapsam_sinifi": sinif, "hesaplanan_bilesen": n, "kismi_alt_tl_da": f"{pr[0]:.2f}" if pr else "",
            "kismi_ust_tl_da": f"{pr[1]:.2f}" if pr else "", "fiyat_yillari": " ".join(map(str, r["price_years"])),
            "karisik_fiyat_yili": "evet" if r["mixed_price_years"] else ("hayır" if pr else "")}


def build(data=None, uretim_path=URETIM, iller_path=ILLER):
    data = data if data is not None else ah.load()
    pz = uretim_matrisi(uretim_path)
    iller = json.loads(Path(iller_path).read_text(encoding="utf-8"))["iller"]
    cat = ah.crop_keys()
    concepts = json.loads(Path(ah.CROPS_PATH).read_text(encoding="utf-8")).get("concepts", {})
    names = {k: ((v.get("labels") or {}).get("tr") or {}).get("pref", "") for k, v in concepts.items()}
    subs = {s for v in ALT_URUN.values() for s in v}
    extra = sorted({k for _, k in pz} - set(cat) - subs)
    keys = cat + extra
    rows = [satir(data, il["ad"], il["plaka"], k, k in cat, pz, names) for il in sorted(iller, key=lambda x: x["plaka"]) for k in keys]
    return rows, keys


def ozet(rows, sources):
    calc = [r for r in rows if r["kapsam_sinifi"] not in ("uygulanmaz_hayvansal", "katalogda_yok")]
    prod = [r for r in calc if r["uretim_durumu"].startswith("uretim_var")]
    comp = {c: Counter(r[f"b_{c}"] for r in calc) for c in ah.COMPONENTS}
    return {"note": "Maliyet motorunun kendi sonucu; resmî değil, iç analiz. Hücre değeri tahmin değildir; eksik kalem sıfır yazılmaz. "
                    "İl kapsam sayımına ve siteye bağlanmaz.",
            "label": ah.LABEL, "counts_toward_province_coverage": ah.COUNTS_TOWARD_PROVINCE_COVERAGE, "site_visible": False,
            "satir": len(rows), "il": len({r["il"] for r in rows}), "urun": len({r["urun_anahtari"] for r in rows}),
            "sinif": dict(Counter(r["kapsam_sinifi"] for r in rows)),
            "uretimi_olan_katalog_hucresi": len(prod), "uretimi_olan_sinif": dict(Counter(r["kapsam_sinifi"] for r in prod)),
            "en_az_bir_bilesen_il": sorted({r["il"] for r in calc if r["hesaplanan_bilesen"]}),
            "bilesen_durumu": {c: dict(v) for c, v in comp.items()},
            "en_cok_bilesen": sorted(({"il": r["il"], "urun": r["urun_anahtari"], "bilesen": r["hesaplanan_bilesen"]} for r in calc if r["hesaplanan_bilesen"]),
                                     key=lambda x: (-x["bilesen"], x["il"], x["urun"]))[:20],
            "girdiler": sources}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    rows, _ = build()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "il_urun_maliyet_kapsami.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    srcs = {str(p.relative_to(ROOT)): sha(p) for p in (URETIM, ILLER, ah.PATH, ah.PRICES_PATH, ah.CONV_PATH, Path(ah.CROPS_PATH))}
    s = ozet(rows, srcs)
    (out / "il_urun_maliyet_ozeti.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: s[k] for k in ("satir", "il", "urun", "sinif", "uretimi_olan_katalog_hucresi", "uretimi_olan_sinif")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
