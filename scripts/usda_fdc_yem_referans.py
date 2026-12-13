"""USDA FoodData Central SR Legacy'den yem hammaddesi referans değerleri (CC0 1.0, yeniden yayına açık).

Girdi: resmî `FoodData_Central_sr_legacy_food_csv_2018-04.zip` (6 074 592 bayt; SHA-256 aşağıda sabit, 11 Aralık 2026'da
https://fdc.nal.usda.gov/fdc-datasets/ adresinden indirilip ölçüldü, `unzip -t` geçti). Özet tutmazsa hiçbir şey yazılmaz. Yalnız aşağıdaki `YEMLER` listesindeki ürünler ve `BESINLER`
listesindeki parametreler okunur; başka hiçbir satır depoya girmez.

Dönüşümler yalnız tanımsaldır:
- KM (yaş, %) = 100 − su.
- HP: USDA proteini N × ürüne özgü çarpandır (tahılda 5,83). Yem tablolarındaki ham protein N × 6,25'tir. Bu yüzden
  HP = protein × 6,25 / çarpan; çarpan aynı paketteki `food_protein_conversion_factor` tablosundan okunur.
- KM temeli: değer × 100 / KM (aynı ürünün KM'si). Mineraller mg/100 g → g/kg (÷100).
Toplam yağ (yöntem farkı: asit hidrolizi / eter ekstraktı), diyet lifi (ham lif, NDF değildir) ve enerji (insan
Atwater sistemi; ruminant ME değildir) kıyas parametresine çevrilmez, alınmaz.

    python scripts/usda_fdc_yem_referans.py ZIP_YOLU   ->  datasets/hayvancilik/yem_usda_referans.csv
"""
import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CIKTI = ROOT / "datasets" / "hayvancilik" / "yem_usda_referans.csv"
PAKET = "FoodData_Central_sr_legacy_food_csv_2018-04"
URL = f"https://fdc.nal.usda.gov/fdc-datasets/{PAKET}.zip"
SHA256 = "b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0"
LISANS = ("CC0 1.0 Universal, kamu malı (https://fdc.nal.usda.gov/api-guide/ Licensing). Kaynak: U.S. Department of "
          "Agriculture, Agricultural Research Service. FoodData Central, 2019. fdc.nal.usda.gov.")
KUNYE = "USDA ARS FoodData Central, SR Legacy (April 2018). fdc.nal.usda.gov"

# fdc_id -> (yem_sinifi, not). Ürün adı paketten okunur. Yalnız yem hammaddesiyle aynı ürün olan kalemler alınır.
YEMLER = {
    "168889": ("tahil", "Tüm dane."), "168890": ("tahil", "Tüm dane."), "168891": ("tahil", "Tüm dane."),
    "169719": ("tahil", "Tüm dane."), "169720": ("tahil", "Tüm dane."), "169721": ("tahil", "Tüm dane."),
    "170288": ("tahil", "Tüm dane, sarı mısır."),
    "169722": ("yan_urun", "Değirmen yan ürünü."),
    "172445": ("kuspe", "Isıl işlem görmemiş (raw) yağı alınmış soya küspesi; yem küspesi tost edilir. Kimyasal "
                        "bileşim kıyaslanır, sindirilebilirlik kıyaslanmaz."),
}
# nutrient_id -> (parametre, birim, çarpan: USDA birimi -> çıktı birimi)
BESINLER = {
    "1087": ("Ca", "g/kg KM", 0.01), "1091": ("P", "g/kg KM", 0.01), "1090": ("Mg", "g/kg KM", 0.01),
    "1092": ("K", "g/kg KM", 0.01), "1093": ("Na", "g/kg KM", 0.01), "1089": ("Fe", "mg/kg KM", 10),
    "1095": ("Zn", "mg/kg KM", 10), "1098": ("Cu", "mg/kg KM", 10), "1101": ("Mn", "mg/kg KM", 10),
    "1103": ("Se", "mg/kg KM", 0.01), "1007": ("HK", "%", 1), "1009": ("nisasta", "%", 1),
}
SU, PROTEIN = "1051", "1003"
ALANLAR = ("kayit_id", "yem_adi", "yem_sinifi", "cesit_islem", "parametre", "birim", "temel", "ortalama", "min", "maks",
           "n", "olcum_turu", "yontem", "enerji_sistemi", "ulke", "kaynak_kunye", "fdc_id", "url", "sayfa_tablo", "lisans",
           "temel_notu", "paket_sha256")


def _oku(z, ad):
    return list(csv.DictReader(io.TextIOWrapper(z.open(f"{PAKET}/{ad}"), encoding="utf-8")))


def _sayi(x):
    return float(x) if x not in ("", None) else None


def _yuvarla(x):
    return "" if x is None else f"{round(x, 4):g}"


def cikar(zip_yolu):
    data = Path(zip_yolu).read_bytes()
    ozet = hashlib.sha256(data).hexdigest()
    if ozet != SHA256:
        raise SystemExit(f"SHA-256 tutmuyor: {ozet} (beklenen {SHA256}); hiçbir şey yazılmadı")
    z = zipfile.ZipFile(io.BytesIO(data))
    ad = {r["fdc_id"]: r["description"] for r in _oku(z, "food.csv") if r["fdc_id"] in YEMLER}
    cf = {r["id"]: r["fdc_id"] for r in _oku(z, "food_nutrient_conversion_factor.csv")}
    carpan = {cf[r["food_nutrient_conversion_factor_id"]]: float(r["value"])
              for r in _oku(z, "food_protein_conversion_factor.csv") if cf.get(r["food_nutrient_conversion_factor_id"]) in YEMLER}
    deg = {}
    for r in _oku(z, "food_nutrient.csv"):
        if r["fdc_id"] in YEMLER and (r["nutrient_id"] in BESINLER or r["nutrient_id"] in (SU, PROTEIN)):
            deg.setdefault(r["fdc_id"], {})[r["nutrient_id"]] = r
    eksik = sorted(set(YEMLER) - set(ad))
    if eksik:
        raise SystemExit(f"pakette bulunamayan fdc_id: {eksik}")
    out = []
    for fid in sorted(YEMLER):
        sinif, notu = YEMLER[fid]
        d = deg.get(fid, {})
        if SU not in d:
            continue
        km = 100 - float(d[SU]["amount"])
        ortak = {"yem_adi": ad[fid], "yem_sinifi": sinif, "cesit_islem": notu, "olcum_turu": "dis_kurum",
                 "ulke": "ABD", "kaynak_kunye": KUNYE, "fdc_id": fid,
                 "url": f"https://fdc.nal.usda.gov/food-details/{fid}/nutrients",
                 "sayfa_tablo": f"{PAKET}.zip: food_nutrient.csv", "lisans": LISANS, "paket_sha256": SHA256}

        def ekle(param, birim, temel, o, lo=None, hi=None, n="", yontem="", tn=""):
            out.append({**ortak, "kayit_id": f"usda-{fid}-{param}", "parametre": param, "birim": birim, "temel": temel,
                        "ortalama": _yuvarla(o), "min": _yuvarla(lo), "maks": _yuvarla(hi), "n": n, "yontem": yontem,
                        "temel_notu": tn})

        su = d[SU]
        ekle("KM", "%", "yas", km, n=su["data_points"], yontem="100 − su (USDA nutrient 1051)",
             tn="Yaş temel; KM = 100 − su.")
        if PROTEIN in d and fid in carpan:
            p = float(d[PROTEIN]["amount"]) * 6.25 / carpan[fid]
            ekle("HP", "%", "km", p * 100 / km, n=d[PROTEIN]["data_points"],
                 yontem=f"USDA protein (N × {carpan[fid]:g}) × 6,25 / {carpan[fid]:g} = N × 6,25",
                 tn="KM temeli: değer × 100 / KM.")
        for nid, (param, birim, k) in BESINLER.items():
            if nid not in d:
                continue
            r = d[nid]
            f = k * 100 / km
            ekle(param, birim, "km", float(r["amount"]) * f,
                 None if _sayi(r["min"]) is None else _sayi(r["min"]) * f,
                 None if _sayi(r["max"]) is None else _sayi(r["max"]) * f, n=r["data_points"],
                 yontem=f"USDA nutrient {nid}, yaş değer × {k:g} × 100 / KM", tn="KM temeli: değer × 100 / KM.")
    return out


def yaz(rows, yol=CIKTI):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=ALANLAR, lineterminator="\r\n", restval="")
    w.writeheader()
    w.writerows(rows)
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    Path(yol).write_bytes(buf.getvalue().encode("utf-8"))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    rows = cikar(argv[0])
    yaz(rows)
    print(f"{len(rows)} satır, {len({r['fdc_id'] for r in rows})} ürün -> {CIKTI.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
