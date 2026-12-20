"""Resmi PDF raporlarından tablo çıkarımı (Docling; yapay zekâ modeli çağırmaz, yayın yok).

config/pdf_sources.json'daki her rapor indirilir, Docling ile tabloları çıkarılır. Aranan satır (ör. "Verim/Yield
(kg/da)") ve dönem sütunları (ör. "2023/24") bulunur; birim tabloda açıkça yazmıyorsa değer alınmaz.

Çıkan her değer için:
  doğrulandı   Elle girilmiş gözlemle (config/indicator_observations.json) aynı kaynak, dönem ve değer.
  uyuşmuyor    Elle girilmiş gözlem var ama değer farklı: editör PDF'teki yeri kontrol eder.
  aday         Elle girilmiş gözlem yok: kaynak adresi ve tablodaki yeriyle editöre sunulur; editör onaylayıp
               indicator_observations.json'a PR ile ekleyene kadar karşılaştırmaya girmez.
Sayı dönüştürülmez; ham hücre metni de kayda yazılır.

Değişiklik kontrolü (app/source_files.py): rapor dosyası koşullu istekle (ETag / Last-Modified) ve SHA-256 özetiyle
denetlenir; değişmeyen dosya yeniden indirilip işlenmez (önceki değerleri hazinede durur). Dosya kayıtları
`source_files` tablosuna, dosyalar yerel arşive (önbellek klasörü) yazılır. --force tümünü yeniden işler.
"""
from app.consistency import open_archive_db
import argparse
import json
import os
import re
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

AGENT = "AgroEngine research (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
MAX_PDF = 40_000_000
PERIOD = re.compile(r"^\s*((?:19|20)\d{2})(?:\s*/\s*((?:19|20)?\d{2}))?\s*(\*+|\(t\)|\(e\))?\s*$", re.I)
LABEL = "pdf-tablo-denetimi"
TITLE = "PDF tablo denetimi: doğrulanan ve editör bekleyen değerler"


def period(text):
    """'2023/24', '2023/2024', '2024/25*' → ('2023/24', tahmini mi). Dönem değilse None."""
    m = PERIOD.match(str(text or ""))
    if not m:
        return None
    start, end, mark = m.group(1), m.group(2), m.group(3)
    value = start if not end else f"{start}/{end[-2:]}"
    return value, bool(mark)


def number(text):
    """Türkçe/İngilizce sayı biçimi. Belirsizse None (tahmin yok). Rakamlar arasındaki boşluk yalnız katı binlik ayırıcıysa
    ("1 234", "12 345,6") kabul edilir; "1 2 3" ya da birleşmiş hücre "812 356 12" tek sayı değildir."""
    t = str(text or "").strip()
    if re.search(r"\d[\s\xa0]+\d", t) and not re.fullmatch(r"\d{1,3}(?:[\s\xa0]\d{3})+(?:[.,]\d+)?", t):
        return None
    t = re.sub(r"[\s\xa0]", "", t)
    if not re.fullmatch(r"\d[\d.,]*", t):
        return None
    if "." in t and "," in t:
        t = t.replace(".", "").replace(",", ".") if t.rfind(",") > t.rfind(".") else t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".") if re.fullmatch(r"\d+,\d{1,2}", t) else (t.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", t) else None)
    elif "." in t and re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    if t is None:
        return None
    try:
        return format(Decimal(t).normalize(), "f") if "." in t else str(int(t))
    except InvalidOperation:
        return None


def low(text):
    return str(text or "").lower().replace("ı", "i").replace("İ", "i")


def find_values(table, spec):
    """table: {"page", "index", "rows": [[hücre...]]}. Aranan satır × dönem sütunları (ya da ters yerleşim)."""
    rows = [[str(c or "").strip() for c in r] for r in table["rows"] if r]
    if not rows:
        return []
    keys = [low(k) for k in spec["row_keywords"]]
    units = [low(u) for u in spec["unit_keywords"]]
    whole = low(" ".join(" ".join(r) for r in rows))
    out = []

    def emit(label_cell, period_cell, cell, where):
        p, value = period(period_cell), number(cell)
        if not p or value is None:
            return
        # Birim: satır/sütun etiketinde ya da tabloda açıkça yazmalı; yazmıyorsa değer alınmaz.
        if not any(u in low(label_cell) or u in whole for u in units):
            return
        out.append({"period": p[0], "estimate": p[1], "value": value, "raw": cell,
                    "source_record": f"sayfa {table.get('page')}, tablo {table.get('index')}, {where}"})

    header = rows[0]
    # Yerleşim 1: dönemler üst satırda, gösterge satırlarda.
    if sum(bool(period(h)) for h in header) >= 2:
        for i, r in enumerate(rows[1:], start=1):
            label = r[0] if r else ""
            if any(k in low(label) for k in keys):
                for j, cell in enumerate(r[1:], start=1):
                    if j < len(header):
                        emit(label, header[j], cell, f"satır '{label}', sütun '{header[j]}'")
    # Yerleşim 2: dönemler ilk sütunda, gösterge sütun başlığında.
    else:
        cols = [j for j, h in enumerate(header) if any(k in low(h) for k in keys)]
        for r in rows[1:]:
            for j in cols:
                if j < len(r) and r:
                    emit(header[j], r[0], r[j], f"satır '{r[0]}', sütun '{header[j]}'")
    return out


def review(values, spec, observations):
    """Elle girilmiş gözlemlerle karşılaştır: doğrulandı / uyuşmuyor / aday."""
    manual = {(o["metric"], o["subject"], o["region"], o["period"]): o for o in observations
              if o.get("source") == spec["url"]}
    seen, out = set(), []
    for v in values:
        k = (spec["metric"], spec["subject"], spec["region"], v["period"])
        if k in seen:  # aynı dönem birden çok tabloda: ilki alınır, ötekiler aynı mı diye bakılır
            continue
        seen.add(k)
        others = {x["value"] for x in values if x["period"] == v["period"]}
        row = {"source_id": spec["id"], "metric": spec["metric"], "subject": spec["subject"], "region": spec["region"],
               "unit": spec["unit"], "method": spec["method"], "source": spec["url"], **v,
               "consistent_across_tables": len(others) == 1}
        m = manual.get(k)
        if m is None:
            row["status"] = "aday"
        elif number(m["value"]) == v["value"]:
            row["status"] = "doğrulandı"
        else:
            row.update(status="uyuşmuyor", manual_value=m["value"], manual_record=m.get("source_record"))
        out.append(row)
    for k, m in manual.items():
        if k not in seen:
            out.append({"source_id": spec["id"], "metric": k[0], "subject": k[1], "region": k[2], "period": k[3],
                        "source": spec["url"], "manual_value": m["value"], "status": "pdf'te bulunamadı"})
    return out


def download(url, dest, opener=None):
    host = urlsplit(url).hostname
    if not url.startswith("https://") or not host:
        raise ValueError("HTTPS PDF adresi gerekli")
    if opener:
        data = opener(url)
    else:
        req = urllib.request.Request(url, headers={"User-Agent": AGENT})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read(MAX_PDF + 1)
    if len(data) > MAX_PDF or not data.startswith(b"%PDF"):
        raise ValueError("PDF değil ya da çok büyük")
    Path(dest).write_bytes(data)
    return dest


_CONVERTER = []


def converter():
    """Tek Docling dönüştürücü (modeller bir kez yüklenir). Metinli resmi PDF'lerde OCR gereksiz: kapalı."""
    if not _CONVERTER:
        from docling.document_converter import DocumentConverter
        try:
            from docling.datamodel.base_models import InputFormat
            from docling.datamodel.pipeline_options import PdfPipelineOptions
            from docling.document_converter import PdfFormatOption
            opts = PdfPipelineOptions(do_ocr=False, do_table_structure=True)
            _CONVERTER.append(DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)}))
        except (ImportError, TypeError, AttributeError):
            _CONVERTER.append(DocumentConverter())
    return _CONVERTER[0]


def docling_tables(path, page_range=None):
    """Docling ile tablolar: [{"page", "index", "rows"}]. Docling kurulu değilse ImportError.
    page_range: (ilk, son) 1 tabanlı kapsayıcı sayfa aralığı; yalnız bu sayfalar dönüştürülür (maliyet ön elemesi)."""
    if page_range:
        try:
            doc = converter().convert(str(path), page_range=tuple(page_range)).document
        except TypeError:  # sayfa aralığını desteklemeyen Docling sürümü: bütün belge
            doc = converter().convert(str(path)).document
    else:
        doc = converter().convert(str(path)).document
    out = []
    for i, t in enumerate(doc.tables, start=1):
        try:
            df = t.export_to_dataframe(doc=doc)
        except TypeError:
            df = t.export_to_dataframe()
        rows = [[str(c) for c in df.columns]] + [[str(c) for c in r] for r in df.astype(str).values.tolist()]
        page = t.prov[0].page_no if getattr(t, "prov", None) else None
        out.append({"page": page, "index": i, "rows": rows})
    return out


def run(output, sources_path, observations_path, extract=docling_tables, opener=None, meta=None, cache_dir=None, force=False,
        file_opener=None):
    from app import source_files
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)
    sources = json.loads(Path(sources_path).read_text(encoding="utf-8"))["sources"]
    obs = json.loads(Path(observations_path).read_text(encoding="utf-8")).get("observations", [])
    results, errors, files, unchanged = [], [], [], []
    meta = meta or {}
    if opener and not file_opener:  # eski arayüz: opener(url) → bayt
        file_opener = lambda url, headers: (200, {}, opener(url))  # noqa: E731
    with tempfile.TemporaryDirectory() as tmp:
        for spec in sources:
            try:
                if urlsplit(spec["url"]).scheme != "https":
                    raise ValueError("HTTPS PDF adresi gerekli")
                got = source_files.fetch(spec["url"], meta.get(spec["url"]), opener=file_opener, cache_dir=cache_dir,
                                         agent=AGENT, max_bytes=MAX_PDF)
                files.append(got["meta"])
                if got["status"] == "değişmedi" and not force:
                    unchanged.append(spec["id"])  # değerleri hazinede; yeniden işlenmez
                    print(json.dumps({"source": spec["id"], "file": "değişmedi"}, ensure_ascii=False))
                    continue
                data = got["data"]
                if not data or not data.startswith(b"%PDF"):
                    raise ValueError("PDF değil ya da arşivde yok")
                pdf = Path(tmp) / f"{spec['id']}.pdf"
                pdf.write_bytes(data)
                tables = extract(pdf)
                values = [v for t in tables for v in find_values(t, spec)]
                results += review(values, spec, obs)
                print(json.dumps({"source": spec["id"], "tables": len(tables), "values": len(values)}, ensure_ascii=False))
            except Exception as e:  # tek raporun hatası ötekileri durdurmaz; hata raporda görünür
                errors.append({"source_id": spec["id"], "error": f"{type(e).__name__}: {str(e)[:200]}"})
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    report = {"retrieved": datetime.now(timezone.utc).isoformat(timespec="minutes"), "counts": counts, "errors": errors,
              "results": results, "files": files, "unchanged": unchanged, "publish_enabled": False}
    (p / "pdf-tables.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print("PDF_TABLES " + json.dumps({"counts": counts, "errors": errors, "unchanged": unchanged,
                                      "files": {f["status"]: sum(x["status"] == f["status"] for x in files) for f in files}},
                                     ensure_ascii=False))
    for r in results:  # her değer günlükte: editör iş akışı sayfasından da görür
        print("PDF_VALUE " + json.dumps({k: r.get(k) for k in ("status", "subject", "period", "value", "manual_value", "estimate",
                                                                "source_record")}, ensure_ascii=False))
    return report


VERIFY_DDL = ("CREATE TABLE IF NOT EXISTS indicator_verifications (source VARCHAR, metric VARCHAR, subject VARCHAR, "
              "region VARCHAR, period VARCHAR, value VARCHAR, status VARCHAR, source_record VARCHAR, estimate BOOLEAN, "
              "first_checked VARCHAR, last_checked VARCHAR, PRIMARY KEY (source, metric, subject, region, period, value))")


def persist(report, archive):
    """PDF'ten çıkan değerler hazineye (data dalı) yazılır: (kaynak, gösterge, ürün, bölge, dönem, değer) başına tek
    satır; durum ve son denetim zamanı güncellenir. Gözlemlerin kendisi değişmez (indicator_observations ayrı)."""
    import duckdb
    from contextlib import closing
    stamp = report.get("retrieved") or datetime.now(timezone.utc).isoformat(timespec="minutes")
    rows = [r for r in report.get("results", []) if r.get("value") is not None and r.get("status") in ("doğrulandı", "uyuşmuyor", "aday")]
    new = 0
    if report.get("files"):
        from app import source_files
        source_files.persist(report["files"], archive)
    with open_archive_db(str(archive)) as db:
        db.execute(VERIFY_DDL)
        db.execute("ALTER TABLE indicator_verifications ADD COLUMN IF NOT EXISTS unit VARCHAR")
        db.execute("BEGIN")
        try:
            for r in rows:
                key = [r["source"], r["metric"], r["subject"], r["region"], r["period"], r["value"]]
                where = "source=? AND metric=? AND subject=? AND region=? AND period=? AND value=?"
                if db.execute(f"SELECT count(*) FROM indicator_verifications WHERE {where}", key).fetchone()[0]:
                    db.execute(f"UPDATE indicator_verifications SET status=?, last_checked=?, unit=? WHERE {where}",
                               [r["status"], stamp, r.get("unit"), *key])
                else:
                    db.execute("INSERT INTO indicator_verifications (source, metric, subject, region, period, value, status, "
                               "source_record, estimate, first_checked, last_checked, unit) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                               [*key, r["status"], r.get("source_record"), bool(r.get("estimate")), stamp, stamp, r.get("unit")])
                    new += 1
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        total = db.execute("SELECT count(*) FROM indicator_verifications").fetchone()[0]
    print("PDF_PERSIST " + json.dumps({"rows": len(rows), "new": new, "total": total}, ensure_ascii=False))
    return {"rows": len(rows), "new": new, "total": total}


def annotate(output, archive):
    """Kaynak okuma: gösterge eksiklerindeki ulusal Türkiye değerlerine PDF denetimi ve değer düzeltmesi bilgisi eklenir.

    - PDF'te aynı kaynak ve dönemde aynı değer → pdf_check "doğrulandı"; farklı değer → "uyuşmuyor" ve kanıt zayıflar.
    - Gösterge arşivinde (indicator_observations) aynı kaynak/dönem için birden çok değer → value_revisions (kaynak
      geriye dönük düzeltmiş olabilir; editör kontrol eder). Değerler değiştirilmez.
    """
    p = Path(output) / "gaps-report.json"
    if not p.exists() or not Path(archive).exists():
        return {"annotated": 0}
    import duckdb
    from contextlib import closing
    from app.comparison.indicators import read
    with open_archive_db(str(archive), read_only=True) as db:
        tables = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        checks = db.execute("SELECT source, period, value, status, last_checked FROM indicator_verifications").fetchall() \
            if "indicator_verifications" in tables else []
    observed = read(archive) if "indicator_observations" in tables else []
    by_period = {}
    for source, period, value, status, last in checks:
        by_period.setdefault((source, period), []).append((value, status, last))
    values = {}
    for o in observed:
        values.setdefault((o["source"], o["period"], o["metric"], o["subject"]), set()).add(o["value"])
    report = json.loads(p.read_text())
    annotated = mismatched = revised = 0
    for g in report.get("gaps", []):
        if g.get("type") != "indicator_behind":
            continue
        states = []
        for s in g.get("turkey_corroboration") or []:
            found = by_period.get((s.get("source"), s.get("period")), [])
            if found:
                same = [f for f in found if f[0] == s.get("value")]
                if same:
                    s["pdf_check"] = {"status": "doğrulandı", "last_checked": same[0][2]}
                else:
                    s["pdf_check"] = {"status": "uyuşmuyor", "pdf_values": sorted({f[0] for f in found})}
                states.append(s["pdf_check"]["status"])
            revs = values.get((s.get("source"), s.get("period"), g.get("metric"), (g.get("subjects") or [None])[0]), set())
            if len(revs) > 1:
                s["value_revisions"] = sorted(revs)
                revised += 1
        if states:
            annotated += 1
            g["turkey_pdf_check"] = "uyuşmuyor" if "uyuşmuyor" in states else "doğrulandı"
            if g["turkey_pdf_check"] == "uyuşmuyor":
                g["weak_evidence"] = True  # PDF ile uyuşmayan ulusal değer öneri kanıtı sayılmaz
                mismatched += 1
    p.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    out = {"annotated": annotated, "mismatched": mismatched, "value_revisions": revised}
    print("PDF_ANNOTATE " + json.dumps(out, ensure_ascii=False))
    return out


def render(report):
    need = [r for r in report["results"] if r["status"] in ("uyuşmuyor", "aday", "pdf'te bulunamadı")]
    lines = ["PDF raporlarından Docling ile çıkarılan değerler (yapay zekâ modeli kullanılmadı). Yayın yoktur.", ""]
    lines.append("Durum: " + ", ".join(f"{k}: {v}" for k, v in sorted(report["counts"].items())) if report["counts"] else "Durum: değer yok")
    if report["errors"]:
        lines += ["", "**Okunamayan raporlar**"] + [f"- {e['source_id']}: {e['error']}" for e in report["errors"]]
    if need:
        lines += ["", "**Editör bekleyenler**", "", "| Durum | Ürün | Dönem | PDF değeri | Elle girilen | Tablodaki yer |", "|---|---|---|---|---|---|"]
        for r in need:
            lines.append(f"| {r['status']} | {r['subject']} | {r['period']}{' (tahmini)' if r.get('estimate') else ''} | "
                         f"{r.get('value', '—')} {r.get('unit', '')} | {r.get('manual_value', '—')} | "
                         f"[{r.get('source_record', 'kaynak')}]({r['source']}) |")
        lines += ["", "Aday değerler editör PDF'te doğrulayıp `config/indicator_observations.json`'a PR ile eklemeden karşılaştırmaya girmez."]
    ok = [r for r in report["results"] if r["status"] == "doğrulandı"]
    if ok:
        lines += ["", "**Doğrulanan elle girilmiş değerler:** " + ", ".join(f"{r['subject']} {r['period']} = {r['value']} {r['unit']}" for r in ok)]
    return "\n".join(lines) + "\n", bool(need or report["errors"])


class GitHub:
    """Yalnızca bu depo; ağır bağımlılık yok (iş akışında DuckDB kurulmaz)."""
    REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"

    def __init__(self, token, repo):
        if repo != self.REPO or not token:
            raise ValueError("Geçersiz depo ya da anahtar")
        self.base, self.token = "https://api.github.com/repos/" + repo, token

    def request(self, method, path, payload=None):
        req = urllib.request.Request(self.base + path, method=method,
                                     data=json.dumps(payload).encode() if payload is not None else None,
                                     headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                                              "Content-Type": "application/json", "User-Agent": "AgroEngine-pdf-tables"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read(8_000_000) or b"null")


def sync(report, api):
    """Tek issue: editör bekleyen değer ya da okunamayan rapor varsa aç/güncelle, yoksa kapat."""
    body, open_needed = render(report)
    issues = [i for i in api.request("GET", f"/issues?state=open&labels={LABEL}&per_page=20") if "pull_request" not in i]
    current = next((i for i in issues if i["title"] == TITLE), None)
    if open_needed:
        if current:
            return api.request("PATCH", f"/issues/{current['number']}", {"body": body})["number"]
        try:
            api.request("GET", "/labels/" + LABEL)
        except Exception:
            api.request("POST", "/labels", {"name": LABEL, "color": "5319e7", "description": "PDF tablo çıkarımı: editör denetimi"})
        return api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})["number"]
    if current:
        api.request("PATCH", f"/issues/{current['number']}", {"state": "closed", "body": body})
    return None


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv[:1] == ["persist"]:
        b = argparse.ArgumentParser(description="pdf-tables.json'ı hazineye yaz")
        b.add_argument("cmd")
        b.add_argument("report")
        b.add_argument("--archive", required=True)
        x = b.parse_args(argv)
        return persist(json.loads(Path(x.report).read_text()), x.archive)
    if argv[:1] == ["annotate"]:
        b = argparse.ArgumentParser(description="Gösterge eksiklerine PDF denetimi ekle")
        b.add_argument("cmd")
        b.add_argument("output")
        b.add_argument("--archive", required=True)
        x = b.parse_args(argv)
        return annotate(x.output, x.archive)
    a = argparse.ArgumentParser(description="PDF tablolarından değer çıkar ve elle girilmiş gözlemlerle karşılaştır")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--sources", default="config/pdf_sources.json")
    a.add_argument("--observations", default="config/indicator_observations.json")
    a.add_argument("--apply", action="store_true", help="Denetim issue'sunu aç/güncelle/kapat (yalnızca main)")
    a.add_argument("--archive", help="Hazine (salt okunur): önceki dosya kayıtları (değişiklik kontrolü)")
    a.add_argument("--cache", help="Yerel dosya arşivi (önbellek klasörü)")
    a.add_argument("--force", action="store_true", help="Değişmeyen dosyaları da yeniden işle")
    args = a.parse_args(argv)
    from app import source_files
    report = run(args.output, args.sources, args.observations, meta=source_files.load_meta(args.archive),
                 cache_dir=args.cache, force=args.force)
    if args.apply:
        if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") not in ("schedule", "workflow_dispatch", "push"):
            raise RuntimeError("Issue yazımı yalnızca main çalışmalarında")
        print(json.dumps({"issue": sync(report, GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]))}))
    return report


if __name__ == "__main__":
    main()
