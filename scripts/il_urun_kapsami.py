"""81 il × ürün üretim kapsamı (TÜİK MEDAS; ağa çıkmaz, yapay zekâ kullanmaz).

Girdi: `datasets/official/medas_il.csv.gz` (81 il, 2004'ten bugüne TÜİK bitkisel üretim). Çıktı (`datasets/pazar/`):
  il_urun_uretim_matrisi.csv  81 il × katalog ürünü: TÜİK'in son yılı için üretim, ekilen alan, meyvelik alanı
  il_urun_kapsami.json        il başına üretimi olan TÜİK ürün kodu sayısı; elle doğrulanmış TÜİK kod karşılaştırması ve
                              AGROVOC aday kavramları yeniden üretimde korunur

Kurallar: TÜİK'in 0 yazdığı üretim `tuik_sifir_uretim` olur; tabloda kaydı olmayan il-ürün satırı yazılmaz (sıfır sayılmaz).
Borsa ve hal fiyatı bu depoda tutulmaz (editör kararı, 22 Aralık 2026): Çukurova Defteri deposundadır.

    python scripts/il_urun_kapsami.py [--cikti datasets/pazar]
"""
import argparse
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app.official_tables import MEDAS_PRODUCTS  # noqa: E402

CIKTI = KOK / "datasets" / "pazar"
MEDAS = KOK / "datasets" / "official" / "medas_il.csv.gz"
OLCU = {"crop_production": "uretim_ton", "sown_area": "ekilen_alan_da", "orchard_area": "meyvelik_alan_da"}
GRUP = {"tuik_tahil_kod_uretim": "Tahıllar Ve Diğer Bitkisel Ürünler", "tuik_sebze_kod_uretim": "Sebzeler",
        "tuik_meyve_kod_uretim": "Meyveler Içecek Ve Baharat Bitkileri"}
KORUNAN = ("tuik_kod_karsilastirma", "hayvansal", "agrovoc_aday_kavramlar")


def sayi_yaz(v):
    return f"{v:.0f}" if float(v).is_integer() else f"{v:.2f}"


def medas(yol=MEDAS):
    """Son yılın il × ürün toplamları, il × grup başına üretimi olan ürün kodları ve bütün iller."""
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    yil = max(r["year"] for r in satirlar)
    toplam, kodlar = defaultdict(dict), defaultdict(lambda: defaultdict(set))
    for r in satirlar:
        if r["year"] != yil:
            continue
        v = float(r["value"] or 0)
        if r["metric"] == "crop_production" and v > 0:
            kodlar[r["province"]][r["group"]].add(r["product_code"])
        urun, alan = MEDAS_PRODUCTS.get(r["product_name"], ""), OLCU.get(r["metric"])
        if urun:
            d = toplam[(r["province"], urun)]
            if alan:
                d[alan] = d.get(alan, 0) + v
    return yil, toplam, kodlar, sorted({r["province"] for r in satirlar})


def matris(yil, toplam):
    out = []
    for (il, urun), d in sorted(toplam.items()):
        if not d:
            continue
        uretim = d.get("uretim_ton")
        out.append({"il": il, "urun_anahtari": urun, "tuik_yil": yil,
                    "tuik_uretim_ton": "" if uretim is None else sayi_yaz(uretim),
                    "uretim_durumu": "tuik_tablosunda_yok" if uretim is None else "uretim_var" if uretim > 0 else "tuik_sifir_uretim",
                    "ekilen_alan_da": sayi_yaz(d["ekilen_alan_da"]) if "ekilen_alan_da" in d else "",
                    "meyvelik_alan_da": sayi_yaz(d["meyvelik_alan_da"]) if "meyvelik_alan_da" in d else ""})
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--cikti", default=str(CIKTI))
    cikti = Path(a.parse_args(argv).cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    yil, toplam, kodlar, iller = medas()
    satirlar = matris(yil, toplam)
    with open(cikti / "il_urun_uretim_matrisi.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)
    eski = json.loads((CIKTI / "il_urun_kapsami.json").read_text(encoding="utf-8"))
    rapor = {"note": "81 il × ürün TÜİK MEDAS üretim kapsamı. Borsa ve hal fiyatı Çukurova Defteri deposundadır.",
             "publish_enabled": False, "medas_yil": yil, "satir": len(satirlar),
             "il_kapsami": [{"il": il, **{k: len(kodlar[il].get(g, ())) for k, g in GRUP.items()}} for il in iller],
             **{k: eski[k] for k in KORUNAN if k in eski}}
    (cikti / "il_urun_kapsami.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"yil": yil, "il": len(iller), "satir": len(satirlar)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
