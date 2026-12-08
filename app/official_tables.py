"""Resmî istatistik tablolarının (TÜİK veri portalı Excel dosyaları) içe aktarımı: değişiklik kontrollü, kaynaklı.

Editör, TÜİK veri portalından (https://veriportali.tuik.gov.tr/tr/statistical-themes) istatistiksel tabloları
indirir; bu modül tabloyu okuyup config/official_tables.json'a gösterge gözlemi olarak yazar. Ham dosya depoya
konmaz (yalnız sayı + atıf); dosyanın SHA-256 özeti saklanır: aynı dosya yeniden verilirse "değişmedi" olur ve
hiçbir şey yeniden yazılmaz.

Okunan tablo biçimi (TD 6.1_x, "Seçilmiş ürünlerde", 2001–2025):
- İlk satırlar Türkçe ve İngilizce başlık; birim başlıkta ya da bölüm satırında ("Ekilen alan (Dekar)", "Üretim (Ton)",
  "(Ton - Tonnes)").
- Sütun başlıkları ürün adlarıdır (Türkçe satır), ilk sütun yıl.
- "*" geçici (provisional) yıl karşılaştırmaya girmez, ayrı listelenir; "(r)" revize değer alınır.
- Tablonun kendi kaynak notu ("Kaynak: Tarım ve Orman Bakanlığı") yöntem alanına yazılır.

Ölçüler: sown_area (ekilen alan, dekar) ve crop_production (üretim, ton). Ekilen alanla verim HESAPLANMAZ
(FAO hasat alanını kullanır). Gözlemler source-intake'te gösterge hazinesine yazılır ve çapraz doğrulamada
FAOSTAT üretimiyle karşılaştırılır (FAO Türkiye verisini ulusal kaynaktan aldığı için "aktarım tutarlılığı").

Kullanım: python -m app.official_tables import <dosya.xls> [<dosya.xls> ...]
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "config/official_tables.json"
SOURCE = "https://veriportali.tuik.gov.tr/tr/statistical-themes"
PRODUCTS = {"buğday": "wheat", "arpa": "barley", "mısır": "maize", "ayçiçeği": "sunflower", "pamuk (kütlü)": "cotton",
            "şekerpancarı": "sugar_beet", "domates": "tomato", "hıyar": "cucumber", "kavun": "melon", "karpuz": "watermelon",
            "soğan (kuru)": "onion", "üzüm": "grape", "elma": "apple", "zeytin": "olive", "portakal": "citrus",
            "fındık": "hazelnut", "çay": "tea"}
SECTIONS = (("sown_area", "da", ("ekilen alan",), ("dekar",)), ("harvested_area", "da", ("hasat edilen alan",), ("dekar",)),
            ("crop_production", "t", ("üretim",), ("ton",)))


def low(text):
    return " ".join(str(text or "").replace("İ", "i").replace("I", "ı").lower().split())


def _section(text):
    t = low(text)
    for metric, unit, words, units in SECTIONS:
        if any(w in t for w in words) and any(u in t for u in units):
            return metric, unit
    return None


def _num(cell):
    if isinstance(cell, (int, float)):
        return str(int(cell)) if float(cell).is_integer() else str(cell)
    s = str(cell or "").strip().replace(".", "").replace(",", ".")
    return s if re.fullmatch(r"\d+(\.\d+)?", s) else None


def rows_of(path):
    import xlrd
    book = xlrd.open_workbook(str(path))
    sh = book.sheet_by_index(0)
    return sh.name, [[c.value for c in sh.row(r)] for r in range(sh.nrows)]


def parse(sheet, rows, file_name, digest):
    """→ (gözlemler, geçici değerler, tablo bilgisi). Birim ya da ölçü belirsizse o bölüm alınmaz."""
    title = str(rows[0][0]).strip() if rows else ""
    note = next((str(r[0]).strip() for r in rows if low(r[0]).startswith("kaynak")), "")
    header_i = next((i for i, r in enumerate(rows) if low(r[0]) == "yıl"), None)
    if header_i is None:
        raise ValueError("'Yıl' başlık satırı bulunamadı")
    header = rows[header_i]
    cols = {j: PRODUCTS[low(h)] for j, h in enumerate(header) if low(h) in PRODUCTS}
    # Başlıkta tek birim varsa ("(Ton - Tonnes)") ve ölçü başlıkta "üretim" ise tüm tablo üretimdir
    current = None
    head_text = " ".join(" ".join(str(c) for c in r) for r in rows[:header_i])
    if "(ton" in low(head_text) and "üretim" in low(title):
        current = ("crop_production", "t")
    observations, provisional = [], []
    for i in range(header_i + 1, len(rows)):
        r = rows[i]
        first = r[0]
        sec = _section(first) if isinstance(first, str) and not _num(first) else None
        if sec:
            current = sec
            continue
        year = _num(first)
        if not year or not re.fullmatch(r"(19|20)\d\d", year) or not current:
            continue
        flags = " ".join(str(c).strip() for c in r[max(cols) + 1:] if str(c).strip()) if cols else ""
        metric, unit = current
        for j, subject in cols.items():
            v = _num(r[j]) if j < len(r) else None
            if v is None:
                continue
            obs = {"metric": metric, "subject": subject, "region": "Türkiye", "period": year, "unit": unit, "value": v,
                   "method": f"TÜİK istatistiksel tablo {sheet}; tablonun kaynak notu: {note or 'yok'}",
                   "source": SOURCE,
                   "source_record": f"{sheet} (SHA-256 {digest[:12]}), satır {i + 1} '{year}', sütun '{str(header[j]).strip()}'",
                   "publisher": "TÜİK", "flag": flags or None,
                   "citation": f"TÜİK veri portalı, tablo {sheet}; erişim {date.today().isoformat()}"}
            (provisional if "*" in flags else observations).append(obs)
    return observations, provisional, {"sheet": sheet, "title": title, "source_note": note}


def dump(data):
    """Okunabilir ve küçük: üst düzey girintili, her gözlem tek satır (PR farkı satır bazında görünür)."""
    head = {k: v for k, v in data.items() if k != "observations"}
    text = json.dumps(head, ensure_ascii=False, indent=2)[:-2]
    lines = ",\n".join("    " + json.dumps(o, ensure_ascii=False) for o in data["observations"])
    return text + ',\n  "observations": [\n' + lines + "\n  ]\n}\n"


def load():
    if OUT.exists():
        return json.loads(OUT.read_text(encoding="utf-8"))
    return {"note": ("TÜİK veri portalından editörün indirdiği istatistiksel tablolardan okunan gözlemler (yalnız sayı + atıf; "
                     "ham dosya depoda değil). app/official_tables.py yazar; elle düzenlenmez."), "files": [], "observations": []}


def import_files(paths, today=None):
    data = load()
    known = {f["sha256"]: f for f in data["files"]}
    report = []
    for path in paths:
        raw = Path(path).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        name = Path(path).name
        if digest in known:
            report.append({"file": name, "status": "değişmedi"})
            continue
        sheet, rows = rows_of(path)
        obs, prov, info = parse(sheet, rows, name, digest)
        # Aynı tablonun eski sürümü (aynı sayfa kodu) yenisiyle değiştirilir: gözlemler tablo bazında tazelenir
        old = [f for f in data["files"] if f["sheet"] == sheet]
        old_sha = {f["sha256"] for f in old}
        data["observations"] = [o for o in data["observations"] if not any(s[:12] in o["source_record"] for s in old_sha)]
        data["files"] = [f for f in data["files"] if f["sheet"] != sheet]
        data["files"].append({"file": name, "sha256": digest, **info, "imported": (today or date.today()).isoformat(),
                              "observations": len(obs), "provisional": [{k: p[k] for k in ("metric", "subject", "period", "value")}
                                                                        for p in prov]})
        data["observations"] += obs
        report.append({"file": name, "status": "değişti" if old else "yeni", "observations": len(obs), "provisional": len(prov)})
    data["files"].sort(key=lambda f: f["sheet"])
    data["observations"].sort(key=lambda o: (o["metric"], o["subject"], o["period"]))
    OUT.write_text(dump(data), encoding="utf-8")
    print("OFFICIAL_TABLES " + json.dumps(report, ensure_ascii=False))
    return report


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("import")
    i.add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    import_files(a.files)


if __name__ == "__main__":
    main(sys.argv[1:])
