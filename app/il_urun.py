"""81 il ürün listesi: TAGEM–DSİ 2017 rehberi (ürün, ETc, Kc) + TÜİK MEDAS il ekim alanı.

Rehber listesi, rehberin o ilin istasyonlarında su tüketimi hesapladığı ürünlerdir (2017). Ekim alanı, üretim ya da
önem göstermez. İlin ürün deseni TÜİK MEDAS'tan gelir; ikisi eşleme tablosuyla (`config/rehber_medas_eslesme.json`)
yan yana konur. Eşleşme ürün varlığı içindir: MEDAS ikinci ürünü, kışlık/yazlık ayrımını ve yer/sırık domatesi
ayırmaz, bu yüzden çeşit düzeyinde alan verilmez.

ETc ve Kc rehberin hesapladığı değerlerdir (ölçüm değildir). İl değeri il merkezine en yakın rehber istasyonundan
alınır; ürün o istasyonda yoksa ilin öteki istasyonlarının en küçük ve en büyük değeri verilir. Değer uydurulmaz.

    python -m app.il_urun uret   ->  datasets/ekim/il_urun_rehber_medas.csv
"""
import csv
import gzip
import io
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

from app.ekim_dikim import ILLER_DOSYA, il_tablosu

ROOT = Path(__file__).resolve().parents[1]
EKIM = ROOT / "datasets" / "ekim"
ETC = EKIM / "tagem_dsi_2017_etc_dekad_mm.csv.gz"
KC = EKIM / "tagem_dsi_2017_kc.csv.gz"
ISTASYON = EKIM / "tagem_dsi_2017_istasyonlar.csv"
MEDAS = ROOT / "datasets" / "official" / "medas_il.csv.gz"
ESLESME = ROOT / "config" / "rehber_medas_eslesme.json"
CIKTI = EKIM / "il_urun_rehber_medas.csv"
ALANLAR = ("il", "plaka", "anahtar", "rehber_urunleri", "rehberde_var", "etc_merkez_mm", "etc_merkez_istasyon",
           "etc_il_min_mm", "etc_il_max_mm", "rehber_istasyon_sayisi", "medas_urunleri", "medas_alan_da", "medas_yil",
           "durum")


def tr_kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower().strip()


def eslesme():
    return json.loads(ESLESME.read_text(encoding="utf-8"))


def anahtar(urun, cfg=None):
    cfg = cfg or eslesme()
    a = tr_kucuk(urun).replace(", 2. ürün)", ")").replace(" (2. ürün)", "")
    a = cfg["takma_ad"].get(a, a)
    if a not in cfg["eslesme"]:
        raise ValueError(f"Rehber ürünü eşleme tablosunda yok: {urun!r} -> {a!r}")
    return a


def _il_adi():
    buyuk = {ad.replace("i", "İ").replace("ı", "I").upper(): ad for ad in il_tablosu()}
    buyuk["AFYON"] = "Afyonkarahisar"
    return buyuk


def merkez_istasyonlari():
    """İl -> il merkezine en yakın rehber istasyonunun numarası."""
    buyuk = _il_adi()
    merkez = {i["ad"]: (float(i["enlem"]), float(i["boylam"]))
              for i in json.loads(ILLER_DOSYA.read_text(encoding="utf-8"))["iller"]}
    istasyonlar = defaultdict(list)
    with open(ISTASYON, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            istasyonlar[buyuk[r["il"]]].append(r)
    out = {}
    for il, rs in istasyonlar.items():
        la, lo = merkez[il]
        out[il] = min(rs, key=lambda r: math.hypot(float(r["enlem"]) - la,
                                                   (float(r["boylam"]) - lo) * math.cos(math.radians(la))))["istasyon_no"]
    return out


def rehber_etc():
    """[(il, istasyon_no, rehber ürün adı, ETc toplam mm)] — ETc bölümündeki istasyon-ürün satırları."""
    buyuk = _il_adi()
    with gzip.open(ETC, "rt", encoding="utf-8") as f:
        return [(buyuk[r["il"]], r["istasyon_no"], r["urun"], int(r["toplam"].replace(".", ""))) for r in csv.DictReader(f)]


def medas_alanlari(yil):
    """(il, MEDAS ürün adı) -> dekar. Ekilen alan; yoksa toplu meyvelik alanı."""
    alan = {}
    with gzip.open(MEDAS, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["year"] != str(yil) or r["metric"] not in ("sown_area", "orchard_area") or r["value"] in ("", "0"):
                continue
            k = (r["province"], r["product_name"])
            if r["metric"] == "sown_area" or k not in alan:
                alan[k] = float(r["value"])
    return alan


def tablo():
    cfg = eslesme()
    yil = cfg["medas_yili"]
    merkez = merkez_istasyonlari()
    plaka = il_tablosu()
    etc = defaultdict(lambda: defaultdict(list))  # il -> anahtar -> [(istasyon, ürün, etc)]
    for il, ist, urun, toplam in rehber_etc():
        etc[il][anahtar(urun, cfg)].append((ist, urun, toplam))
    istasyon_sayisi = {il: len({ist for v in d.values() for ist, _, _ in v}) for il, d in etc.items()}
    alan = medas_alanlari(yil)
    medas_il = defaultdict(set)
    for il, urun in alan:
        medas_il[il].add(urun)
    eslenen = {u for v in cfg["eslesme"].values() for u in v}
    satirlar = []
    for il in il_tablosu():
        anahtarlar = set(etc[il]) | {k for k, v in cfg["eslesme"].items() if any((il, u) in alan for u in v)}
        for k in sorted(anahtarlar):
            r = etc[il].get(k, [])
            mer = [t for ist, _, t in r if ist == merkez.get(il)]
            urunler = sorted({u for _, u, _ in r})
            medas = [u for u in cfg["eslesme"][k] if (il, u) in alan]
            da = round(sum(alan[(il, u)] for u in medas), 1) if medas else ""
            if r and medas:
                durum = "ikisinde_var"
            elif r:
                durum = "yalniz_rehber" if cfg["eslesme"][k] else "rehber_medas_karsiligi_yok"
            else:
                durum = "yalniz_medas"
            satirlar.append({
                "il": il, "plaka": plaka[il], "anahtar": k, "rehber_urunleri": "; ".join(urunler),
                "rehberde_var": int(bool(r)),
                "etc_merkez_mm": max(mer) if mer else "", "etc_merkez_istasyon": merkez.get(il, "") if mer else "",
                "etc_il_min_mm": min(t for _, _, t in r) if r else "", "etc_il_max_mm": max(t for _, _, t in r) if r else "",
                "rehber_istasyon_sayisi": istasyon_sayisi.get(il, 0),
                "medas_urunleri": "; ".join(medas), "medas_alan_da": da, "medas_yil": yil if medas else "",
                "durum": durum,
            })
    eslenmeyen = sorted({(il, u) for (il, u) in alan if u not in eslenen})
    return satirlar, eslenmeyen


def yaz(satirlar, yol=CIKTI):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=ALANLAR, lineterminator="\n")
    w.writeheader()
    w.writerows(satirlar)
    Path(yol).write_text(buf.getvalue(), encoding="utf-8")


def ozet(satirlar):
    say = defaultdict(int)
    for s in satirlar:
        say[s["durum"]] += 1
    return {"satir": len(satirlar), "il": len({s["il"] for s in satirlar}), **dict(sorted(say.items()))}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["uret"]:
        s, eslenmeyen = tablo()
        yaz(s)
        print(json.dumps({**ozet(s), "medas_eslesmeyen_il_urun": len(eslenmeyen)}, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
