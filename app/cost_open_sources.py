"""Açık ara kaynaklardan üretim maliyeti değerleri (Aşama 1): yalnız belgede literal yazan değerler.

Veri `config/cost_open_sources.json` dosyasındadır (şema: `config/schemas/cost_open_sources.schema.json`).
Kurallar:
- Her değer kaynak adresi, yayıncı, yayın tarihi, dönem, il/bölge, ürün, birim, yöntem (yazılıysa) ve belgeden
  birebir alıntı taşır; rolü her zaman "ara kaynak", `official` her zaman false.
- Değer hiçbir zaman hesaplanmaz, dönüştürülmez ya da tahmin edilmez. Birim belgede yazdığı gibi kalır
  (ör. "TL/dönüm", "TL/acre"); belirsiz olan atlanır ve `open_questions` listesine yazılır.
- Bu değerler resmî il çizelgesinin yerine geçmez ve "maliyet verisi olan il" kapsamına SAYILMAZ:
  `cost_observations` tablosuna ve `app/target_progress.py` ölçümüne bağlanmaz.

Kullanım:
    python -m app.cost_open_sources check     # şema dışı kurallar: alıntı, sayı, toplamlar, kimlikler
    python -m app.cost_open_sources report    # kaynak, il ve ürün bazında değer sayıları (JSON)
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

PATH = Path(__file__).resolve().parents[1] / "config/cost_open_sources.json"
ROLE = "ara kaynak"
UNITS = {"TL/da", "TL/kg", "TL/ton", "TL/dönüm", "TL/acre", "TL/işletme"}
# Resmî il kapsamına katkısı yoktur; sabit (rapor ve testler bunu denetler).
COUNTS_TOWARD_PROVINCE_COVERAGE = False


def parse_number(text):
    """Belgedeki yazılışı sayıya çevirir: '7.093,08 TL', '1,432.52', '15 bin lira', '6 bin 140 lira',
    '10 lira 87 kuruş', '800,0'. Belirsiz yazılışta ValueError (tahmin edilmez)."""
    t = " ".join(text.replace("\xa0", " ").split())
    m = re.fullmatch(r"(\d+) bin(?: (\d+))? (?:lira|TL)", t)
    if m:
        return float(int(m.group(1)) * 1000 + (int(m.group(2)) if m.group(2) else 0))
    m = re.fullmatch(r"(\d+) (?:lira|TL)(?: (\d{1,2}) kuruş)?", t)
    if m:
        return float(int(m.group(1))) + (int(m.group(2)) / 100 if m.group(2) else 0)
    t = re.sub(r"\s*(TL|₺)$", "", t)
    if re.fullmatch(r"\d+", t):
        return float(t)
    if "." in t and "," in t:
        dec = "," if t.rfind(",") > t.rfind(".") else "."
        thou = "." if dec == "," else ","
        return float(t.replace(thou, "").replace(dec, "."))
    if "," in t:
        if re.fullmatch(r"\d{1,3}(,\d{3})+", t):
            return float(t.replace(",", ""))
        if re.fullmatch(r"\d+,\d+", t):
            return float(t.replace(",", "."))
    if "." in t:
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
            return float(t.replace(".", ""))
        if re.fullmatch(r"\d+\.\d+", t):
            return float(t)
    raise ValueError(f"Sayı yazılışı belirsiz: {text!r}")


def load(path=PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def norm(s):
    return " ".join(s.split())


def problems(data):
    """Şema dışı tutarlılık denetimi; hata listesi (boşsa temiz)."""
    errs = []
    docs = {d["id"]: d for d in data["documents"]}
    if len(docs) != len(data["documents"]):
        errs.append("belge kimlikleri tekil değil")
    ids = [v["id"] for v in data["values"]]
    if len(set(ids)) != len(ids):
        errs.append("değer kimlikleri tekil değil")
    if data.get("publish_enabled") is not False:
        errs.append("publish_enabled false olmalı")
    for v in data["values"]:
        i = v["id"]
        d = docs.get(v["document"])
        if d is None:
            errs.append(f"{i}: belge yok")
            continue
        if v["role"] != ROLE or v["official"] is not False or d["official"] is not False:
            errs.append(f"{i}: rol 'ara kaynak' ve resmî değil olmalı")
        if v["unit"] not in UNITS:
            errs.append(f"{i}: birim {v['unit']!r}")
        if v["value_text"] not in v["quote"]:
            errs.append(f"{i}: değer yazılışı alıntıda yok")
        try:
            if abs(parse_number(v["value_text"]) - v["value"]) > 1e-9:
                errs.append(f"{i}: değer yazılışla uyuşmuyor")
        except ValueError as e:
            errs.append(f"{i}: {e}")
        if d["press_report"] and d["label"] != "resmî değil":
            errs.append(f"{i}: basın aktarımı 'resmî değil' etiketli olmalı")
        if v["unit"] in ("TL/dönüm", "TL/acre") and not v.get("unit_note"):
            errs.append(f"{i}: dönüştürülmeyen birim notsuz")
    declared = {i for inc in data["known_inconsistencies"] for i in inc["values"]}
    actual = {t[0] for t in sum_mismatches(data)}
    if actual != declared:
        errs.append(f"toplam uyuşmazlıkları belgelenenle aynı değil: bulunan={sorted(actual)} belgelenen={sorted(declared)}")
    return errs


def _by(vals, doc, **keys):
    out = {}
    for v in vals:
        if v["document"] == doc and all(v.get(k) == x for k, x in keys.items()):
            out[v["item"]] = v
    return out


def sum_mismatches(data, tol=0.015):
    """Tablo içi toplam denetimi. Dönen liste: (toplam_değerin_kimliği, beklenen, yazılı).
    Belgede yazan toplamlar düzeltilmez; uyuşmayanlar `known_inconsistencies` içinde açıklanmak zorundadır."""
    vals = data["values"]
    found = []

    def chk(total, parts, extra=()):
        if total is None or any(p is None for p in parts):
            return
        exp = sum(p["value"] for p in parts) + sum(extra)
        if abs(exp - total["value"]) > tol:
            found.append((total["id"], round(exp, 2), total["value"]))

    # Yozgat: değişken = 3 kalem + faiz; sabit = genel idare + kira; toplam = değişken + sabit
    for crop in sorted({v["crop_key"] for v in vals if v["document"] == "dergipark-1640889"}):
        m = _by(vals, "dergipark-1640889", crop_key=crop)
        chk(m["variable_total"], [m["land_prep_composite"], m["care_composite"], m["harvest_haul"], m["working_capital_interest"]])
        chk(m["fixed_total"], [m["overhead"], m["land_rent"]])
        chk(m["total_cost"], [m["variable_total"], m["fixed_total"]])
    # Kadirli: girdi toplamı = 6 kalem; toplam = girdi + faiz + genel yönetim (iki yıl)
    for yr in ("2020", "2021"):
        m = _by(vals, "kadirli-2023-pamuk", period=yr)
        chk(m["input_total"], [m[k] for k in ("land_rent", "seed", "fertilizer", "pesticide", "machinery_rent", "temporary_services")])
        chk(m["total_cost"], [m["input_total"], m["interest"], m["overhead"]])
    # ZMO Hatay: ara toplam = 17 kalem; genel toplam = ara toplam + faiz + genel idare
    m = _by(vals, "zmo-hatay-2019-pamuk")
    chk(m["subtotal"], [v for k, v in m.items() if k not in ("subtotal", "interest", "overhead", "total_cost", "unit_cost")])
    chk(m["total_cost"], [m["subtotal"], m["interest"], m["overhead"]])
    # AgroTV mısır: ara toplam = 12 kalem; brüt = ara toplam × 1,17 (genel gider %7 + finansman %10)
    m = _by(vals, "adana-agrotv-2025-misir")
    parts = [v for k, v in m.items() if k not in ("subtotal", "total_cost_gross", "net_cost", "unit_cost")]
    chk(m["subtotal"], parts)
    if abs(m["subtotal"]["value"] * 1.17 - m["total_cost_gross"]["value"]) > 0.02:
        found.append((m["total_cost_gross"]["id"], round(m["subtotal"]["value"] * 1.17, 2), m["total_cost_gross"]["value"]))
    # Gemlik zeytin: ara toplam = 7 kalem (toplam maliyet finansman, amortisman ve genel idareyi ayrıca içerir)
    m = _by(vals, "agronews-2026-gemlik-zeytin")
    if m:
        chk(m["subtotal"], [v for k, v in m.items() if k not in ("subtotal", "total_cost", "unit_cost")])
    # Mersin limon: değişken + sabit = toplam (ilçe sırasıyla üçlü)
    lv = [v for v in vals if v["document"] == "dergipark-5059013-limon" and v["unit"] == "TL/işletme"]
    for i in range(0, len(lv), 3):
        a, b, c = lv[i:i + 3]
        chk(c, [a, b])
    return found


def summary(data):
    """Kaynak, il, ürün ve (il, ürün) bazında değer sayıları. Hiçbiri resmî il kapsamına katılmaz."""
    vals = data["values"]
    return {
        "total": len(vals),
        "documents": len(data["documents"]),
        "by_document": dict(Counter(v["document"] for v in vals)),
        "by_province": dict(Counter(v["province"] for v in vals)),
        "by_crop": dict(Counter(v["crop"] for v in vals)),
        "by_province_crop": dict(Counter(f"{v['province']}/{v['crop']}" for v in vals)),
        "role": ROLE,
        "counts_toward_province_coverage": COUNTS_TOWARD_PROVINCE_COVERAGE,
        "documents_without_cost_values": len(data["documents_without_cost_values"]),
    }


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    data = load()
    if argv[:1] == ["check"]:
        errs = problems(data)
        print("\n".join(errs) or "temiz")
        return 1 if errs else 0
    if argv[:1] == ["report"]:
        print(json.dumps(summary(data), ensure_ascii=False, indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
