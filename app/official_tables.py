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
from collections import defaultdict
from datetime import date
from decimal import Decimal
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


RAW_DIR = OUT.parent.parent / "datasets/official/tuik"
RAW_MANIFEST = RAW_DIR / "manifest.json"


def verify_raw(manifest=None, directory=None):
    """Ham TÜİK tabloları. Her tablo (sheet) için sürümler manifestte ayrı kayıttır:
    - 'doğrulandı': depodaki ham dosyanın SHA-256'sı manifestle ve config/official_tables.json ile aynı;
    - 'yeni sürüm: config/official_tables.json farklı SHA taşıyor': depodaki dosya yeni indirme; sayılar eski SHA'ya göre;
    - 'eski sürüm, ham dosya yok': eski SHA kaydı, ham dosyası depoda değil;
    - 'ham dosya depoda yok': depoda dosya yok (geçti sayılmaz);
    - 'hata: ...': depodaki dosyanın SHA-256'sı kendi manifest kaydıyla tutmuyor."""
    manifest = Path(manifest or RAW_MANIFEST)
    directory = Path(directory or manifest.parent)
    data = json.loads(manifest.read_text(encoding="utf-8"))
    known = {f["sheet"]: f["sha256"] for f in load()["files"]}
    rep = []
    for f in data["files"]:
        path = directory / f.get("repo_file", f["file"])
        old = f.get("version_status") == "eski sürüm"
        if not path.exists():
            status = "eski sürüm, ham dosya yok" if old else "ham dosya depoda yok"
        elif hashlib.sha256(path.read_bytes()).hexdigest() != f["sha256"]:
            status = "hata: depodaki dosyanın SHA-256'sı manifestle uyuşmuyor"
        elif known.get(f["sheet"]) == f["sha256"]:
            status = "doğrulandı"
        else:
            status = "yeni sürüm: config/official_tables.json farklı SHA taşıyor"
        rep.append({"file": f.get("repo_file", f["file"]), "sheet": f["sheet"], "sha256": f["sha256"][:12], "durum": status})
    return rep


RAW_MAX_BYTES = 20 * 1024 * 1024  # bundan büyük ham dosya depoya konmaz; manifestte SHA ve adresle listelenir


def add_raw(paths, manifest=None, directory=None, sheets=None, source_url=None, downloaded_at=None, downloaded_by=None):
    """Ham TÜİK dosyasını depoya ekler.
    - SHA-256 manifestteki bir kayıtla aynıysa o kayıt depoya alınır ('eklendi: SHA manifestle aynı').
    - SHA-256 manifestte yoksa ve dosyanın tablosu (sheet) biliniyorsa YENİ SÜRÜM kaydı açılır: yeni SHA, indirme tarihi,
      kaynak adresi. Aynı tablonun eski kaydı 'eski sürüm' olarak kalır (ham dosyası depoda değilse öyle yazılır).
      Eski kayıt silinmez, üzerine yazılmaz.
    - Tablo bilinmiyorsa reddedilir (tahmin edilmez).
    - 20 MB'tan büyük dosya depoya kopyalanmaz; manifestte SHA ve adresle listelenir."""
    manifest = Path(manifest or RAW_MANIFEST)
    directory = Path(directory or manifest.parent)
    data = json.loads(manifest.read_text(encoding="utf-8"))
    sheets = sheets or {}
    by_sha = {f["sha256"]: f for f in data["files"]}
    rep = []
    for path in paths:
        raw = Path(path).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        name = Path(path).name
        f = by_sha.get(digest)
        if f:
            target = f.get("repo_file", f["file"])
            if len(raw) > RAW_MAX_BYTES:
                f["in_repo"], f["size_bytes"] = False, len(raw)
                rep.append({"file": target, "durum": "depoya konmadı: 20 MB üstü", "bayt": len(raw)})
                continue
            (directory / target).write_bytes(raw)
            f["in_repo"], f["size_bytes"] = True, len(raw)
            rep.append({"file": target, "durum": "eklendi: SHA manifestle aynı", "sha256": digest, "bayt": len(raw)})
            continue
        sheet = sheets.get(str(path)) or sheets.get(name)
        old = [x for x in data["files"] if x["sheet"] == sheet] if sheet else []
        if not old:
            rep.append({"file": name, "durum": "reddedildi: SHA-256 manifestte yok ve tablo (sheet) belirtilmedi"})
            continue
        base = old[-1]
        stem, dot, ext = base["file"].rpartition(".")
        new_name = f"{stem}__{digest[:12]}.{ext}" if dot else f"{base['file']}__{digest[:12]}"
        for x in old:
            x["version_status"] = "eski sürüm"
        entry = {k: v for k, v in base.items() if k not in ("version_status",)}
        entry.update({"file": base["file"], "repo_file": new_name, "sha256": digest,
                      "source_url": source_url or base.get("source_url"),
                      "downloaded_at": downloaded_at or date.today().isoformat(),
                      "downloaded_by": downloaded_by or "bilinmiyor",
                      "repo_path": f"datasets/official/tuik/{new_name}",
                      "in_repo": len(raw) <= RAW_MAX_BYTES, "size_bytes": len(raw),
                      "version_status": "yeni sürüm",
                      "previous_sha256": base["sha256"]})
        if len(raw) <= RAW_MAX_BYTES:
            (directory / new_name).write_bytes(raw)
        data["files"].append(entry)
        rep.append({"file": new_name, "durum": "yeni sürüm olarak eklendi" if len(raw) <= RAW_MAX_BYTES
                    else "yeni sürüm: 20 MB üstü, depoya konmadı, manifestte listelendi", "sha256": digest, "bayt": len(raw)})
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    ar = sub.add_parser("add-raw")
    ar.add_argument("files", nargs="+")
    ar.add_argument("--sheet", action="append", default=[], metavar="DOSYA=TD X",
                    help="SHA manifestte yoksa yeni sürüm için dosyanın tablosu")
    ar.add_argument("--source-url")
    ar.add_argument("--downloaded-by")
    sub.add_parser("verify-raw")
    i = sub.add_parser("import")
    i.add_argument("files", nargs="+")
    m = sub.add_parser("import-medas")
    m.add_argument("files", nargs="+")
    st = sub.add_parser("store-medas")
    st.add_argument("--archive", required=True)
    rm = sub.add_parser("medas-reminder")
    rm.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "medas-reminder":
        body = medas_reminder()
        print(body)
        if a.apply:
            import os
            from app.pdf_tables import GitHub
            print({"issue": medas_issue(GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]), body,
                                        date.today().strftime("%Y-%m"))})
        return
    if a.cmd == "add-raw":
        sheets = dict(x.split("=", 1) for x in a.sheet)
        print("OFFICIAL_RAW " + json.dumps(add_raw(a.files, sheets=sheets, source_url=a.source_url,
                                                   downloaded_by=a.downloaded_by), ensure_ascii=False))
        return
    if a.cmd == "verify-raw":
        rep = verify_raw()
        print("OFFICIAL_RAW " + json.dumps(rep, ensure_ascii=False))
        if any(r["durum"].startswith("hata") for r in rep):
            raise SystemExit(1)
        return
    if a.cmd == "import":
        import_files(a.files)
    elif a.cmd == "import-medas":
        import_medas(a.files)
    else:
        store_medas(a.archive)



# ---------------------------------------------------------------- MEDAS il tabloları (editör indirir)
# TÜİK MEDAS (biruni.tuik.gov.tr/medas) etkileşimli bir sorgu uygulamasıdır; robots.txt 503 döndürüyor (8 Aralık 2026,
# sunucudan denendi) ve RFC 9309'a göre bu "tümü yasak" demektir. Bu yüzden MEDAS'a otomatik bağlanılmaz: editör
# sorguyu Excel olarak indirir, burada değişiklik kontrolüyle içe aktarılır. robots.txt açılırsa yeniden değerlendirilir.
MEDAS_CSV = OUT.parent.parent / "datasets/official/medas_il.csv.gz"  # data/ .gitignore içinde; datasets/ depoda
MEDAS_MANIFEST = OUT.parent / "medas_files.json"
MEDAS_SOURCE = "https://biruni.tuik.gov.tr/medas/"
MEDAS_METRICS = {"ekilen alan": "sown_area", "hasat edilen alan": "harvested_area", "üretim miktarı": "crop_production",
                 "verim": "crop_yield", "toplu meyveliklerin alanı": "orchard_area",
                 "meyve veren yaşta ağaç sayısı": "bearing_trees", "meyve vermeyen yaşta ağaç sayısı": "non_bearing_trees"}
# Ürün anahtarı yalnız tam adla (yeşilot, hasıl, silaj, çekirdek gibi ayrı ürünler karışmasın); diğerleri kod+adla kalır
MEDAS_PRODUCTS = {
    "Buğday, Durum Buğdayı Hariç": "wheat", "Durum Buğdayı": "durum_wheat", "Arpa (Diğer)": "barley", "Arpa (Biralık)": "barley",
    "Mısır": "maize", "Çeltik": "rice", "Yulaf": "oats", "Ayçiçeği Tohumu (Yağlık)": "sunflower", "Soya Fasulyesi": "soy",
    "Yerfıstığı, Kabuklu": "peanut", "Pamuk, Çırçırlanmamış (Kütlü)": "cotton", "Şeker Pancarı": "sugar_beet",
    "Patates (Tatlı Patates Hariç)": "potato", "Domates (Sofralık)": "tomato", "Domates (Salçalık)": "tomato",
    "Karpuz": "watermelon", "Kavun": "melon", "Soğan (Kuru)": "onion", "Biber (Sivri)": "pepper", "Biber (Dolmalık)": "pepper",
    "Biber (Salçalık, Kapya)": "pepper", "Biber (Çarliston)": "pepper",
    "Portakal (Washington)": "orange", "Portakal (Yafa)": "orange", "Diğer Portakallar": "orange",
    "Mandalina (Satsuma)": "mandarin", "Mandalina (Klemantin)": "mandarin", "Mandalina (King)": "mandarin",
    "Mandalina (Diğer)": "mandarin", "Limon Ve Misket Limonu": "lemon", "Greyfurt (Altıntop)": "grapefruit",
    "Nar": "pomegranate", "Avokado": "avocado", "Muz, Plantain Ve Benzerleri": "banana", "Fındık": "hazelnut",
    "Sofralık Zeytinler": "olive", "Yağlık Zeytinler (Zeytinyağı Üretimi İçin)": "olive",
    "Sofralık Üzüm, Çekirdekli": "grape", "Sofralık Üzüm, Çekirdeksiz": "grape", "Şaraplık Üzümler": "grape",
    "Kurutmalık Üzüm, Çekirdekli": "grape", "Kurutmalık Üzüm, Çekirdeksiz": "grape",
    # 8 Aralık 2026 (editör: ürün listesi 23 ürün; elma, nohut, mercimek eklendi) ve il toplamı testi için tanım eşleşmesi
    "Elma (Amasya)": "apple", "Elma (Golden)": "apple", "Elma (Granny Smith)": "apple", "Elma (Starking)": "apple",
    "Diğer Elmalar": "apple", "Nohut, Kuru": "chickpea", "Mercimek, Kuru (Kırmızı)": "lentil", "Mercimek, Kuru (Yeşil)": "lentil",
    "Ayçiçeği Tohumu (Çerezlik)": "sunflower_confectionery", "Hıyar (Sofralık)": "cucumber", "Hıyar (Turşuluk)": "cucumber",
    "Çay Yaprakları": "tea"}
MEDAS_COLUMNS = ("group", "metric", "measure", "unit", "product_code", "product_name", "product", "province", "province_code",
                 "year", "value", "file_sha")
_LABEL = re.compile(r"(.+?) ve (\d\d\.\d\d\.\d\d\.\d\d\.\d\d\.) \((.+)\) - (.+)$")


def parse_medas(rows, digest):
    """MEDAS pivot dışa aktarımı: 'Satırlar' (grup, 'Ölçü ve CPA kodu (ürün) - birim', yıl) × 'Sütunlar' (il-kod).
    Etiketi çözülemeyen satır, boş hücre ve sayı olmayan değer alınmaz; sıfır alınır (o yıl üretim yok)."""
    head_i = next((i for i, r in enumerate(rows[:6]) if any(re.fullmatch(r".+-\d{1,2}", str(c).strip()) for c in r)), None)
    if head_i is None:
        raise ValueError("MEDAS il başlık satırı (ör. 'Adana-1') bulunamadı")
    provinces = {j: str(c).strip().rsplit("-", 1) for j, c in enumerate(rows[head_i]) if re.fullmatch(r".+-\d{1,2}", str(c).strip())}
    out, group, label = [], "", None
    for r in rows[head_i + 1:]:
        if str(r[0]).strip():
            group = str(r[0]).strip()
        if len(r) > 1 and str(r[1]).strip():
            label = _LABEL.match(str(r[1]).strip())
        year = _num(r[2]) if len(r) > 2 else None
        if not label or not year or not re.fullmatch(r"(19|20)\d\d", year):
            continue
        measure, code, name, unit = (x.strip() for x in label.groups())
        metric = MEDAS_METRICS.get(low(measure))
        if not metric:
            continue
        product = MEDAS_PRODUCTS.get(name, "")
        for j, (prov, pcode) in provinces.items():
            v = _num(r[j]) if j < len(r) else None
            if v is None:
                continue
            out.append({"group": group, "metric": metric, "measure": measure, "unit": unit, "product_code": code.rstrip("."),
                        "product_name": name, "product": product, "province": prov, "province_code": pcode, "year": year,
                        "value": v, "file_sha": digest[:12]})
    return out


def _medas_load():
    import csv
    import gzip
    rows = []
    if MEDAS_CSV.exists():
        with gzip.open(MEDAS_CSV, "rt", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    manifest = json.loads(MEDAS_MANIFEST.read_text(encoding="utf-8")) if MEDAS_MANIFEST.exists() else {
        "note": ("TÜİK MEDAS il tablolarının dosya kayıtları (editör indirir; ham dosya depoda değil). Değerler "
                 "data/official/medas_il.csv.gz içinde; app/official_tables.py yazar, elle düzenlenmez."),
        "source": MEDAS_SOURCE, "files": []}
    return rows, manifest


def _medas_save(rows, manifest):
    import csv
    import gzip
    MEDAS_CSV.parent.mkdir(parents=True, exist_ok=True)
    # Aynı ölçü/ürün/il/yıl birden çok dosyada (ör. 3 il ve 81 il indirmesi) olabilir: son eklenen kalır.
    # Ürün anahtarı her kayıtta güncel eşleme tablosundan yeniden yazılır (eşleme genişleyince eski kayıtlar da kazanır).
    unique = {}
    for r in rows:
        r["product"] = MEDAS_PRODUCTS.get(r["product_name"], r.get("product") or "")
        unique[(r["metric"], r["product_code"], r["province_code"], str(r["year"]))] = r
    rows[:] = list(unique.values())
    # Değerlerinin tamamı daha kapsamlı bir dosyayla (ör. 3 il yerine 81 il) yer değiştirmiş dosya kaydı düşer: aksi hâlde
    # hazinedeki dosya kimlikleri ile kayıtlar hiç eşleşmez ve her eşitleme tüm tabloyu yeniden yazar (store_medas)
    alive = {r["file_sha"] for r in rows}
    manifest["files"] = [f for f in manifest["files"] if f["sha256"][:12] in alive]
    rows.sort(key=lambda x: (x["group"], x["metric"], x["product_code"], x["province_code"], x["year"]))
    # mtime=0: aynı içerik aynı baytları üretir (değişiklik yokken depo farkı olmaz)
    with open(MEDAS_CSV, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        text = io_text(rows)
        gz.write(text.encode("utf-8"))
    manifest["files"].sort(key=lambda f: f["group"])
    MEDAS_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def io_text(rows):
    import csv
    import io
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=MEDAS_COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def import_medas(paths, today=None):
    rows, manifest = _medas_load()
    known = {f["sha256"] for f in manifest["files"]}
    report = []
    for path in paths:
        raw = Path(path).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest in known:
            report.append({"file": Path(path).name, "status": "değişmedi"})
            continue
        _, table = rows_of(path)
        new = parse_medas(table, digest)
        if not new:
            raise ValueError(f"{Path(path).name}: değer çıkmadı")
        group = new[0]["group"]
        provinces = sorted({f"{r['province']}-{r['province_code']}" for r in new})
        years = sorted({r["year"] for r in new})
        # Yalnız aynı grup, aynı iller ve ÇAKIŞAN yıllar yerini alır; ardışık yıl dosyaları (2004–2006, 2007–2009, …) birbirini silmez
        # ve aynı ölçü kümesi (üretim, ekilen alan, hasat alanı+verim aynı grupta ayrı dosyalardır; biri ötekini silmez)
        metrics = sorted({r["metric"] for r in new})
        old = [f for f in manifest["files"] if f["group"] == group and f["provinces"] == provinces
               and f["metrics"] == metrics and f["years"][0] <= years[-1] and years[0] <= f["years"][1]]
        old_sha = {f["sha256"][:12] for f in old}
        rows = [r for r in rows if r["file_sha"] not in old_sha]
        manifest["files"] = [f for f in manifest["files"] if f not in old]
        manifest["files"].append({"file": Path(path).name, "sha256": digest, "group": group, "provinces": provinces,
                                  "years": [years[0], years[-1]], "values": len(new),
                                  "metrics": metrics, "imported": (today or date.today()).isoformat()})
        rows += new
        report.append({"file": Path(path).name, "status": "değişti" if old else "yeni", "values": len(new)})
    _medas_save(rows, manifest)
    print("MEDAS " + json.dumps(report, ensure_ascii=False))
    return report


MEDAS_DDL = ("CREATE TABLE IF NOT EXISTS regional_statistics (source VARCHAR, grp VARCHAR, metric VARCHAR, measure VARCHAR, "
             "unit VARCHAR, product_code VARCHAR, product_name VARCHAR, product VARCHAR, province VARCHAR, province_code VARCHAR, "
             "year VARCHAR, value VARCHAR, file_sha VARCHAR, PRIMARY KEY (source, metric, product_code, province_code, year))")


def national_harvest_observations(rows):
    """81 ilin tahıl hasat alanı toplamı ve hasat alanı verimi (alanla ağırlıklı).

    MEDAS'ta Türkiye satırı yoktur. Üç il gibi eksik kapsam ulusal sayılmaz. Sebze, silaj, hasıl ve yeşilot
    (ürün anahtarı yok) girmez. Köken TÜİK'tir; seri TÜİK MEDAS olarak etiketlenir.
    rows: product, metric, unit, province, year, value, product_code.
    """
    spec = json.loads((OUT.parent / "cross_verify.json").read_text(encoding="utf-8"))["medas_harvest"]
    need = int(spec["min_provinces"])
    subjects = spec["subjects"]
    area_of, yield_of = defaultdict(Decimal), defaultdict(Decimal)  # (ürün, kod, yıl, il) → dekar ya da kg/dekar
    covered = defaultdict(set)  # yıl → hasat alanı tablosunda yer alan iller (ürün anahtarından bağımsız)
    for r in rows:
        if r.get("metric") == "harvested_area" and str(r.get("province") or "").lower() not in ("türkiye", "turkiye", "turkey"):
            covered[str(r.get("year"))].add(str(r["province"]))
        product = str(r.get("product") or "")
        if not product or str(r.get("province") or "").lower() in ("türkiye", "turkiye", "turkey"):
            continue
        metric, unit = r.get("metric"), str(r.get("unit") or "").lower()
        raw = str(r.get("value") or "").strip().replace(",", ".")
        value = Decimal(raw) if re.fullmatch(r"\d+(\.\d+)?", raw) else None
        if value is None:
            parsed = _num(r.get("value"))
            value = Decimal(parsed) if parsed else None
        if value is None:
            continue
        key = (product, str(r.get("product_code") or ""), str(r.get("year")), str(r["province"]))
        if metric == "harvested_area" and "dekar" in unit:
            area_of[key] += Decimal(value)
        elif metric == "crop_yield" and "dekar" in unit:
            yield_of[key] += Decimal(value)
    out = []
    years = sorted({k[2] for k in area_of})
    for subject, parts in subjects.items():
        for year in years:
            # Kapsam tablo düzeyindedir: o yılın hasat alanı tablosunda 81 ilin hepsi varsa, ürünün bulunmadığı
            # (boş hücre) iller o ürünü ekmemiştir; eksik kapsam (ör. 3 il) ulusal sayılmaz.
            if len(covered[year]) != need:
                continue
            provinces = covered[year]
            area = sum(area_of[k] for k in area_of if k[0] in parts and k[2] == year and k[3] in provinces)
            if area <= 0:
                continue
            out.append({"metric": "crop_area", "subject": subject, "region": "Türkiye", "period": year, "unit": "dekar",
                        "value": format(area, "f"), "source": MEDAS_SOURCE,
                        "method": (f"TÜİK MEDAS; {need} il hasat edilen alan toplamı ({', '.join(parts)}); "
                                   "köken TÜİK; ekilen alan değildir")})
            codes = {k for k in area_of if k[0] in parts and k[2] == year and k[3] in provinces}
            if any(k not in yield_of for k in codes):
                continue
            weighted = sum(yield_of[k] * area_of[k] for k in codes)
            out.append({"metric": "crop_yield", "subject": subject, "region": "Türkiye", "period": year, "unit": "kg/da",
                        "value": format(weighted / area, "f"), "source": MEDAS_SOURCE,
                        "method": (f"TÜİK MEDAS; {need} il hasat alanı verimi (alanla ağırlıklı toplam); "
                                   "köken TÜİK; ekilen alan verimi değildir")})
    return out


def medas_file(archive):
    """MEDAS il tablosu research.duckdb'de değil, kardeş tuik.duckdb dosyasındadır (10 Aralık 2026: hazine 82 MB'a çıktı,
    source-intake persist-memory 90 MB sınırında durdu; regional_statistics dizinleriyle ~33 MB). TÜİK SDMX ile aynı dosya."""
    from app.tuik_sdmx import tuik_file
    return tuik_file(archive)


def migrate_medas(archive):
    """regional_statistics research.duckdb içindeyse tuik.duckdb'ye kopyalar, hazineden düşürür ve hazineyi küçültür.
    Hedefte tablo doluysa üzerine yazılmaz (yalnız hazineden düşürülür). Satır sayısı tutmazsa hiçbir şey düşürülmez.
    Taşıma olduysa True. Yöntem tuik_sdmx.migrate_from_archive ile aynıdır."""
    import duckdb
    from app import consistency
    archive = Path(archive)
    if consistency._atomic_journal_path(archive).exists():
        consistency.recover_pending_atomic_replace(archive)
    if not archive.exists():
        return False
    with duckdb.connect(str(archive), read_only=True) as db:
        if "regional_statistics" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return False
        n_src = db.execute("SELECT count(*) FROM regional_statistics").fetchone()[0]
    with duckdb.connect(str(medas_file(archive))) as tdb:
        tdb.execute(MEDAS_DDL)
        tdb.execute(f"ATTACH '{archive.as_posix()}' AS src (READ_ONLY)")
        if tdb.execute("SELECT count(*) FROM regional_statistics").fetchone()[0] == 0:
            tdb.execute("INSERT INTO regional_statistics SELECT * FROM src.regional_statistics")
        n_dst = tdb.execute("SELECT count(*) FROM regional_statistics").fetchone()[0]
        tdb.execute("DETACH src")
        tdb.execute("CHECKPOINT")
    if n_dst < n_src:
        raise RuntimeError(f"MEDAS taşıma: tuik.duckdb {n_dst} satır, hazine {n_src}; hazineden düşürülmedi")
    with duckdb.connect(str(archive)) as db:
        db.execute("DROP TABLE IF EXISTS regional_statistics")
        db.execute("CHECKPOINT")
    consistency._rewrite_database(archive)  # DuckDB VACUUM dosyayı küçültmez; canlı tablolar yeni dosyaya yazılır
    return True


def medas_view(db):
    """Okuyucular için: bağlantının dosyasında regional_statistics yoksa kardeş tuik.duckdb'yi salt okunur bağlar ve
    aynı adla geçici görünüm açar (sorgular değişmez; görünüm dosyaya yazılmaz). Tablo erişilebilirse True."""
    if "regional_statistics" in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
        return True
    try:
        path = next((r[2] for r in db.execute("PRAGMA database_list").fetchall() if r[2]), None)
        target = medas_file(path) if path else None
        if not target or not target.exists():
            return False
        if "medas_src" not in {r[1] for r in db.execute("PRAGMA database_list").fetchall()}:
            db.execute(f"ATTACH '{target.as_posix()}' AS medas_src (READ_ONLY)")
        if not db.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='medas_src' "
                          "AND table_name='regional_statistics'").fetchone()[0]:
            return False
        db.execute("CREATE OR REPLACE TEMP VIEW regional_statistics AS SELECT * FROM medas_src.regional_statistics")
        return True
    except Exception as e:  # noqa: BLE001 — okuyucu MEDAS dosyası okunamadı diye durmaz
        print(f"::warning::MEDAS kardeş dosyası okunamadı: {type(e).__name__}")
        return False


def store_medas(archive):
    """tuik.duckdb'ye yazar (GitHub server-sync, tek yazar). Dosya özetleri aynıysa hiçbir satır yazılmaz.
    Önce research.duckdb'deki eski tablo taşınır (migrate_medas).

    Değişince csv tek okumayla geçici tabloya alınır. Eskimiş dosyanın satırları silinir; yeni satır tek
    INSERT ile, hazinede zaten duran anahtar atlanarak eklenir (satır satır yazılmaz).
    """
    import duckdb
    migrated = migrate_medas(archive)
    if migrated:
        print("MEDAS_STORE " + json.dumps({"status": "research.duckdb → tuik.duckdb taşındı"}, ensure_ascii=False))
    manifest = json.loads(MEDAS_MANIFEST.read_text(encoding="utf-8")) if MEDAS_MANIFEST.exists() else {"files": []}
    shas = sorted(f["sha256"][:12] for f in manifest.get("files", []))
    with duckdb.connect(str(medas_file(archive))) as db:
        db.execute(MEDAS_DDL)
        stored = sorted(r[0] for r in db.execute(
            "SELECT DISTINCT file_sha FROM regional_statistics WHERE source='TÜİK MEDAS'").fetchall())
        if stored == shas:
            n = db.execute("SELECT count(*) FROM regional_statistics WHERE source='TÜİK MEDAS'").fetchone()[0]
            print("MEDAS_STORE " + json.dumps({"status": "değişmedi", "rows": n}, ensure_ascii=False))
            return 0
        db.execute("BEGIN")
        if not MEDAS_CSV.exists() or MEDAS_CSV.stat().st_size == 0:
            db.execute("DELETE FROM regional_statistics WHERE source='TÜİK MEDAS'")
            db.execute("COMMIT")
            print("MEDAS_STORE " + json.dumps({"status": "yazıldı", "rows": 0, "files": len(shas)}, ensure_ascii=False))
            return 0
        db.execute("CREATE TEMP TABLE medas_load AS SELECT 'TÜİK MEDAS' AS source, \"group\" AS grp, metric, measure, unit, "
                   "product_code, product_name, product, province, province_code, year, value, file_sha "
                   "FROM read_csv(?, header=true, all_varchar=true)", [str(MEDAS_CSV)])
        db.execute("DELETE FROM regional_statistics WHERE source='TÜİK MEDAS' "
                   "AND file_sha NOT IN (SELECT file_sha FROM medas_load)")
        db.execute("INSERT INTO regional_statistics SELECT * FROM medas_load s WHERE NOT EXISTS ("
                   "SELECT 1 FROM regional_statistics r WHERE r.source=s.source AND r.metric=s.metric "
                   "AND r.product_code=s.product_code AND r.province_code=s.province_code AND r.year=s.year)")
        n = db.execute("SELECT count(*) FROM medas_load").fetchone()[0]
        db.execute("COMMIT")
    print("MEDAS_STORE " + json.dumps({"status": "yazıldı", "rows": n, "files": len(shas)}, ensure_ascii=False))
    return n


MEDAS_LABEL, MEDAS_TITLE = "medas-aylik", "MEDAS aylık indirme"


def medas_reminder(today=None, robots=None):
    """Aylık hatırlatma metni: son içe aktarma, robots durumu, indirilecek tablolar. robots(url) → Rules (test için)."""
    from app import robots_gate
    today = today or date.today()
    _, manifest = _medas_load()
    last = max((f["imported"] for f in manifest["files"]), default="hiç")
    rules = robots("https://biruni.tuik.gov.tr/medas/") if robots else robots_gate.rules_for(
        "https://biruni.tuik.gov.tr/medas/", lambda u: _robots_fetch(u))
    auto = rules.can_fetch("AgroEngineResearch", "https://biruni.tuik.gov.tr/medas/")
    lines = [f"Ay: {today:%Y-%m}. Son MEDAS içe aktarma: **{last}**.", "",
             f"MEDAS robots.txt durumu: {rules.reason} → otomatik bağlantı {'mümkün olabilir, yeniden değerlendirilsin' if auto else 'yok'}.",
             "", "Bu ay indirilecek tablolar (Adana-1, Hatay-31, Mersin-33; tüm yıllar; Excel):", "",
             "Ayrıca, USDA hasat alanı kıyası için: tahıllar, 81 il, yalnız hasat edilen alan ve verim (2004–2025). "
             "Sebze hasat alanı ve sebze verimi MEDAS'ta yoktur; istenmez.", ""]
    for f in manifest["files"] or [{"group": g} for g in ("Tahıllar Ve Diğer Bitkisel Ürünler", "Sebzeler",
                                                             "Meyveler Içecek Ve Baharat Bitkileri")]:
        lines.append(f"- [ ] {f['group']}" + (f" (son dosya: `{f['file']}`, {f['years'][0]}–{f['years'][1]})" if f.get("file") else ""))
    lines += ["", "Adres: https://biruni.tuik.gov.tr/medas/ → Tarım → Bitkisel Üretim → il bazında. Dosyaları Claude'a gönder; "
              "`python -m app.official_tables import-medas <dosyalar>` ile içe aktarılır. Değişmeyen dosya yeniden yazılmaz.",
              "", "İçe aktarılınca bu issue'yu kapat; gelecek ay yenisi açılır."]
    return "\n".join(lines) + "\n"


def _robots_fetch(url):
    from app import tls
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "AgroEngineResearch"})
    with tls.urlopen(req, timeout=30) as r:
        return r.read(200_000)


def medas_issue(api, body, month):
    """Ayda bir issue: bu ayın başlığıyla açık issue varsa gövdesi güncellenir, yoksa açılır."""
    title = f"{MEDAS_TITLE}: {month}"
    open_ = [i for i in api.request("GET", f"/issues?state=all&labels={MEDAS_LABEL}&per_page=20") if "pull_request" not in i]
    same = next((i for i in open_ if i["title"] == title), None)
    if same:
        if same.get("state") == "open" and same.get("body") != body:
            api.request("PATCH", f"/issues/{same['number']}", {"body": body})
        return same["number"]
    try:
        api.request("GET", "/labels/" + MEDAS_LABEL)
    except Exception:
        api.request("POST", "/labels", {"name": MEDAS_LABEL, "color": "0e8a16", "description": "MEDAS il tablolarının aylık indirmesi"})
    return api.request("POST", "/issues", {"title": title, "body": body, "labels": [MEDAS_LABEL]})["number"]


if __name__ == "__main__":
    main(sys.argv[1:])
