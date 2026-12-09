"""2025 zirai don (Karar 10396) için olayla uyumlu kanıt adayları (K2).

Kaynak: Resmî Gazete 14.09.2025, sayı 33017, Karar 10396; Ek-1 (65 il), Ek-2 (16 ürün).
Süzme: A1 tutarlılık sonucunda "sıçrama işaretli" → yıl 2025 → ürün Ek-2'de → il Ek-1'de.
Eşleşme il düzeyindedir; Karar ilçe listesi içermez, ilçe hiçbir zaman ilin yerine geçmez.

Kayıtlar yalnız "olayla uyumlu kanıt adayı (K2)" olur:
- bağımsız sayısal doğrulama sayılmaz (300 hedefine girmez);
- toplu onay yoktur; editöre tek tek ya da küçük gruplar hâlinde sunulur;
- neden-sonuç cümlesi kurulmaz (Karar don olayını ve destek kapsamını gösterir, ilin üretim düşüşünü ölçmez).
Ağ yok, arşive yazma yok, yayın yok.

  python -m app.zirai_don build --out don2025.csv
"""
import argparse
import csv
import gzip
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "config" / "zirai_don_2025.json"
MEDAS = ROOT / "datasets" / "official" / "medas_il.csv.gz"
STATUS = "olayla uyumlu kanıt adayı (K2)"
GROUP_SIZE = 10


def load(path=None):
    return json.loads(Path(path or DEFAULT).read_text(encoding="utf-8"))


def product_map(cfg):
    """MEDAS ürün adı → (Ek-2 ürünü, editör yorumu mu). Yalnız açıkça yazılan adlar eşleşir."""
    out = {}
    for row in cfg["ek2"]:
        for name in row["medas_names"]:
            out[name] = (row["product"], False)
        for name in row.get("editor_choice_names", []):
            out[name] = (row["product"], True)
    return out


def problems(cfg):
    out = []
    if cfg.get("publish_enabled") is not False:
        out.append("publish_enabled kapalı kalır")
    if cfg.get("counts_toward_numeric_target") is not False:
        out.append("K2 adayı sayısal doğrulama hedefine sayılmaz")
    if len(cfg["ek1"]) != 65 or len(set(cfg["ek1"])) != 65:
        out.append("Ek-1: 65 tekil il")
    if [r["no"] for r in cfg["ek2"]] != list(range(1, 17)):
        out.append("Ek-2: 16 ürün, sıra 1–16")
    names = [n for r in cfg["ek2"] for n in r["medas_names"] + r.get("editor_choice_names", [])]
    if len(names) != len(set(names)):
        out.append("bir MEDAS adı tek Ek-2 ürününe bağlanır")
    if set(names) & set(cfg.get("not_in_ek2", {})):
        out.append("Ek-2'de olmayan ürün eşleşemez")
    return out


def candidates(results, cfg=None):
    """results: A1 sonuç satırları (status, source, province, product_code, product_name, year, metric, unit, reason).
    → (adaylar, dışarıda kalanlar). Dışarıda kalan: yıl ve ürün tutup il Ek-1'de olmayanlar."""
    from app.consistency import JUMP
    cfg = cfg or load()
    msgs = problems(cfg)
    if msgs:
        raise ValueError("; ".join(msgs))
    ek1 = set(cfg["ek1"])
    pmap = product_map(cfg)
    year = cfg["event"]["record_year"]
    kept, dropped = [], []
    for r in results:
        if r.get("status") != JUMP or str(r.get("year")) != year:
            continue
        hit = pmap.get(r.get("product_name"))
        if hit is None:
            continue
        row = {"key": "|".join(str(r[k]) for k in ("source", "province", "product_code", "year", "metric", "unit")),
               "province": r["province"], "product_name": r["product_name"], "product_code": r["product_code"],
               "metric": r["metric"], "unit": r["unit"], "jump": r.get("reason") or "",
               "ek2_product": hit[0], "editor_choice": hit[1], "match_level": "il",
               "status": STATUS, "counts_toward_numeric_target": False}
        (kept if r["province"] in ek1 else dropped).append(row)
    kept.sort(key=lambda x: (x["ek2_product"], x["province"], x["product_name"], x["metric"]))
    return kept, dropped


def editor_groups(rows, size=GROUP_SIZE):
    """Toplu onay yok: aynı Ek-2 ürünü içinde en çok `size` kayıtlık gruplar."""
    out = []
    for row in rows:
        if not out or out[-1][0]["ek2_product"] != row["ek2_product"] or len(out[-1]) >= size:
            out.append([])
        out[-1].append(row)
    return out


def medas_results(path=MEDAS):
    from app.consistency import evaluate
    cols = ("province", "product_code", "product_name", "product", "year", "metric", "unit", "value", "file_sha")
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        rows = [{**{k: x[k] for k in cols}, "source": "TÜİK MEDAS"} for x in csv.DictReader(fh)]
    return evaluate(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description="2025 zirai don K2 adayları (yayın yok)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    build = sub.add_parser("build")
    build.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    cfg = load()
    kept, dropped = candidates(medas_results(), cfg)
    fields = list(kept[0]) if kept else []
    with open(args.out, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(kept)
    print(f"K2 adayı {len(kept)} (sayısal doğrulama sayılmaz); il Ek-1 dışında {len(dropped)}; "
          f"editör grubu {len(editor_groups(kept))}; editör yorumu gereken {sum(r['editor_choice'] for r in kept)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
