"""Açık resmî toplu kaynaklar (salt okur): USDA PSD, Eurostat apro_cpsh1 (geo=TR), FAOSTAT toplu dosya denetimi.

- USDA FAS PSD (apps.fas.usda.gov/psdonline, giriş gerektirmez): psd_alldata_csv.zip içinden Türkiye (TU) satırları,
  seçili ürünlerin alan, üretim, verim ve arz-talep kalemleri. USDA kendi tahminini yapar (ataşe raporları):
  TÜİK/FAO aktarımı değildir; çapraz doğrulamada bağımsız yayıncıdır.
- Eurostat apro_cpsh1 (Avrupa Komisyonu, SDMX 2.1 API, giriş gerektirmez): Türkiye (geo=TR) bitkisel üretim;
  alan, üretim, verim (Türkiye verisi ulusal kaynaktan aktarılır: aktarım tutarlılığı).
- FAOSTAT toplu dosya: yalnız HEAD/koşullu istek; değiştiyse kaydedilir (indirme source-intake'tedir).

Her kaynak: robots.txt kapısı (app/robots_gate.py), TLS (app/tls.py), değişiklik kontrolü (app/source_files.py:
ETag/Last-Modified/SHA-256). Değişmeyen dosya yeniden ayrıştırılmaz. Kayıtlar `open_data_records` tablosuna
(aynı kayıt yeniden yazılmaz), her çalışma `source_yield` tablosuna (kaynak, zaman, yeni kayıt, durum).
Son 7 günün kaynak başına yeni kayıt raporu üretilir; bir kaynaktan 2 gündür hiç kayıt yoksa (başarılı okuma
olmadıysa) `veri-kaynagi-sessiz` issue'su açılır/güncellenir, kaynak dönünce kapanır.

Kullanım (open-data.yml):
  python -m app.open_data collect psd|eurostat|fao --archive A --out DIR
  python -m app.open_data report --archive A --out DIR [--apply]
"""
import argparse
import csv
import io
import json
import os
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
PSD_URL = "https://apps.fas.usda.gov/psdonline/downloads/psd_alldata_csv.zip"
PSD_COMMODITIES = {410000: "wheat", 430000: "barley", 440000: "maize", 2224000: "sunflower", 2631000: "cotton",
                   2222000: "soy", 422110: "rice"}  # kod sayı olarak karşılaştırılır (baştaki sıfır dosyada olmayabilir)
TURKEY_NAMES = {"turkey", "türkiye", "turkiye"}
PSD_ATTRIBUTES = {"Area Harvested", "Production", "Yield", "Beginning Stocks", "Imports", "Exports", "Domestic Consumption",
                  "Ending Stocks", "Feed Dom. Consumption"}
EUROSTAT_URL = ("https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/apro_cpsh1/A...TR"
                "?format=SDMX-CSV&startPeriod=2000")
FAO_BULK = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip"
HOSTS = {"psd": ["apps.fas.usda.gov"], "eurostat": ["ec.europa.eu"], "fao": ["bulks-faostat.fao.org"]}
SILENT_DAYS = 2
LABEL, TITLE = "veri-kaynagi-sessiz", "Veri kaynağı sessiz: son 2 günde kayıt yok"

DDL = ("CREATE TABLE IF NOT EXISTS open_data_records (source VARCHAR, dataset VARCHAR, series VARCHAR, subject VARCHAR, "
       "region VARCHAR, period VARCHAR, measure VARCHAR, value VARCHAR, unit VARCHAR, source_url VARCHAR, citation VARCHAR, "
       "first_seen VARCHAR, PRIMARY KEY (source, series, period, value))")
YIELD_DDL = ("CREATE TABLE IF NOT EXISTS source_yield (source VARCHAR, run_at VARCHAR, status VARCHAR, file_status VARCHAR, "
             "records INTEGER, new_records INTEGER, note VARCHAR, PRIMARY KEY (source, run_at))")


# ---------------------------------------------------------------- ayrıştırıcılar
def parse_psd(raw, accessed):
    """psd_alldata_csv.zip → Türkiye kayıtları (seçili ürün ve kalemler)."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        reader = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace"))
        out, seen = [], {"rows": 0, "turkey": 0}
        for r in reader:
            seen["rows"] += 1
            try:
                code = int(str(r.get("Commodity_Code", "")).strip())
            except ValueError:
                continue
            country = str(r.get("Country_Code", "")).strip().upper()
            if country != "TU" and str(r.get("Country_Name", "")).strip().lower() not in TURKEY_NAMES:
                continue
            seen["turkey"] += 1
            if seen["turkey"] <= 3:
                seen.setdefault("sample", []).append({k: r.get(k) for k in ("Commodity_Code", "Market_Year", "Month",
                                                                             "Attribute_Description", "Unit_Description")})
            if code not in PSD_COMMODITIES:
                continue
            attr = str(r.get("Attribute_Description", "")).strip()
            if attr not in PSD_ATTRIBUTES or str(r.get("Month", "0")).strip() not in ("0", "00", ""):
                continue
            value, my = str(r.get("Value", "")).strip(), str(r.get("Market_Year", "")).strip()
            if not value or not my:
                continue
            unit = str(r.get("Unit_Description", "")).strip()
            out.append({"source": "USDA PSD", "dataset": "psd_alldata", "subject": PSD_COMMODITIES[code], "region": "Türkiye",
                        "period": f"{my}/{str(int(my) + 1)[-2:]}", "measure": attr, "value": value, "unit": unit,
                        "series": f"{code}|{r.get('Attribute_ID')}|{attr}", "source_url": PSD_URL,
                        "citation": f"USDA FAS, Production, Supply and Distribution (PSD) Online; erişim {accessed}"})
    if not out:  # tanı: başlık ve Türkiye satır sayısı (değer uydurulmaz)
        raise ValueError(f"PSD'de Türkiye kaydı çıkmadı: {seen}; örnek {seen.get('sample')}")
    return out


def parse_eurostat(raw, accessed):
    """Eurostat SDMX-CSV (apro_cpsh1, geo=TR) → kayıtlar. Değer ya da dönem yoksa alınmaz."""
    from app.cost_discovery import product_of
    out = []
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace"))):
        value, period = (r.get("OBS_VALUE") or "").strip(), (r.get("TIME_PERIOD") or "").strip()
        if not value or not period or (r.get("geo") or "").strip() != "TR":
            continue
        crop, struc = (r.get("crops") or "").strip(), (r.get("strucpro") or "").strip()
        out.append({"source": "Eurostat", "dataset": "apro_cpsh1", "subject": (product_of(crop) or [crop])[0], "region": "Türkiye",
                    "period": period, "measure": struc, "value": value,
                    "unit": {"AR": "1000 ha", "PR_HU_EU": "1000 t", "YI_HU_EU": "t/ha", "MA": "1000 ha"}.get(struc, struc),
                    "series": f"{crop}|{struc}", "source_url": EUROSTAT_URL,
                    "citation": f"Eurostat (apro_cpsh1), Crop production in EU standard humidity; erişim {accessed}",
                    "flag": (r.get("OBS_FLAG") or "").strip() or None})
    return out


# ---------------------------------------------------------------- toplama
def _fetch(url, hosts, meta, head_only=False, opener=None):
    from app import robots_gate, source_files
    from app.cost_discovery import _get_once
    if not robots_gate.allowed(url, AGENT, lambda u: _get_once(u, hosts, None if opener is None else (lambda x: opener(x, {})[2]))):
        raise PermissionError("robots.txt izin vermiyor")
    if head_only:
        return source_files.head(url, meta, opener=opener, agent=AGENT)
    return source_files.fetch(url, meta, opener=opener, agent=AGENT, max_bytes=300_000_000, timeout=300)


def collect(source, archive=None, out=None, opener=None, now=None):
    from app import source_files
    now = now or datetime.now(timezone.utc)
    accessed = now.date().isoformat()
    url = {"psd": PSD_URL, "eurostat": EUROSTAT_URL, "fao": FAO_BULK}[source]
    meta = source_files.load_meta(archive).get(url)
    rep = {"source": source, "run_at": now.strftime("%Y%m%dT%H%M%SZ"), "status": "ok", "file": None, "records": [], "note": ""}
    try:
        got = _fetch(url, HOSTS[source], meta, head_only=(source == "fao"), opener=opener)
        rep["file"] = got["meta"]
        rep["file_status"] = got["status"]
        if got["status"] != "değişmedi" and source != "fao":
            rep["records"] = (parse_psd if source == "psd" else parse_eurostat)(got["data"], accessed)
        elif source == "fao":
            rep["note"] = "FAOSTAT toplu dosya " + got["status"] + " (indirme source-intake'te)"
    except Exception as e:
        rep.update(status="erişilemedi", note=f"{type(e).__name__}: {getattr(e, 'code', '') or str(e)[:120]}")
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / f"open-data-{source}.json").write_text(json.dumps(rep, ensure_ascii=False))
    print("OPEN_DATA " + json.dumps({k: rep.get(k) for k in ("source", "status", "file_status", "note")} | {"records": len(rep["records"])},
                                    ensure_ascii=False))
    return rep


def persist(rep, archive):
    """Kayıtlar ve çalışma verimi hazineye (tek yazar: open-data.yml persist adımı, durable-data eşzamanlılık grubu)."""
    import duckdb
    from app import source_files
    if rep.get("file"):
        source_files.persist([rep["file"]], archive)
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        db.execute(YIELD_DDL)
        new = 0
        for r in rep.get("records", []):
            key = [r["source"], r["series"], r["period"], r["value"]]
            if db.execute("SELECT count(*) FROM open_data_records WHERE source=? AND series=? AND period=? AND value=?", key).fetchone()[0]:
                continue
            db.execute("INSERT INTO open_data_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                       [r["source"], r["dataset"], r["series"], r["subject"], r["region"], r["period"], r["measure"], r["value"],
                        r["unit"], r["source_url"], r["citation"], rep["run_at"]])
            new += 1
        db.execute("INSERT OR REPLACE INTO source_yield VALUES (?,?,?,?,?,?,?)",
                   [rep["source"], rep["run_at"], rep["status"], rep.get("file_status"), len(rep.get("records", [])), new,
                    rep.get("note")])
        total = db.execute("SELECT count(*) FROM open_data_records WHERE source=?",
                           [{"psd": "USDA PSD", "eurostat": "Eurostat"}.get(rep["source"], rep["source"])]).fetchone()[0]
    print("OPEN_DATA_PERSIST " + json.dumps({"source": rep["source"], "new": new, "total": total}, ensure_ascii=False))
    return {"new": new, "total": total}


# ---------------------------------------------------------------- rapor ve sessiz kaynak
def report(archive, now=None):
    """Son 7 günde kaynak başına yeni kayıt ve sessiz kaynaklar. Sessiz: son 2 günde başarılı okuma (ok) yok."""
    import duckdb
    now = now or datetime.now(timezone.utc)
    since7 = (now - timedelta(days=7)).strftime("%Y%m%dT%H%M%SZ")
    since2 = (now - timedelta(days=SILENT_DAYS)).strftime("%Y%m%dT%H%M%SZ")
    with duckdb.connect(str(archive), read_only=True) as db:
        if "source_yield" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return {"week": {}, "silent": [], "totals": {}}
        week = {s: {"runs": n, "new_records": int(k or 0), "ok_runs": int(o or 0)} for s, n, k, o in db.execute(
            "SELECT source, count(*), sum(new_records), sum(CASE WHEN status='ok' THEN 1 ELSE 0 END) FROM source_yield "
            "WHERE run_at >= ? GROUP BY source ORDER BY source", [since7]).fetchall()}
        sources = [r[0] for r in db.execute("SELECT DISTINCT source FROM source_yield").fetchall()]
        silent = []
        for s in sources:
            ok = db.execute("SELECT count(*) FROM source_yield WHERE source=? AND run_at >= ? AND status='ok'", [s, since2]).fetchone()[0]
            first = db.execute("SELECT min(run_at) FROM source_yield WHERE source=?", [s]).fetchone()[0]
            if not ok and first and first <= since2:
                silent.append(s)
        totals = {}
        if "open_data_records" in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            totals = dict(db.execute("SELECT source, count(*) FROM open_data_records GROUP BY source").fetchall())
    return {"week": week, "silent": sorted(silent), "totals": totals}


def render(rep):
    lines = ["# Açık veri kaynakları: son 7 gün", "", "| Kaynak | Çalışma | Başarılı | Yeni kayıt |", "|---|---|---|---|"]
    for s, w in rep["week"].items():
        lines.append(f"| {s} | {w['runs']} | {w['ok_runs']} | {w['new_records']} |")
    lines += ["", "Hazinedeki toplam: " + (", ".join(f"{k} {v}" for k, v in rep["totals"].items()) or "henüz yok"),
              "Sessiz kaynak (son 2 günde başarılı okuma yok): " + (", ".join(rep["silent"]) or "yok")]
    return "\n".join(lines) + "\n"


def sync_issue(rep, api):
    """Sessiz kaynak varsa tek issue açılır/güncellenir; yoksa açık issue kapatılır."""
    issues = [i for i in api.request("GET", f"/issues?state=open&labels={LABEL}&per_page=10") if "pull_request" not in i]
    body = render(rep) + "\nKaynak yeniden okununca bu issue kendiliğinden kapanır."
    if rep["silent"]:
        if issues:
            return api.request("PATCH", f"/issues/{issues[0]['number']}", {"body": body})["number"]
        try:
            api.request("GET", "/labels/" + LABEL)
        except Exception:
            api.request("POST", "/labels", {"name": LABEL, "color": "fbca04", "description": "Veri kaynağı 2 gündür sessiz"})
        return api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})["number"]
    for i in issues:
        api.request("PATCH", f"/issues/{i['number']}", {"state": "closed", "body": body})
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("source", choices=["psd", "eurostat", "fao"])
    c.add_argument("--archive")
    c.add_argument("--out", default="open-data")
    p = sub.add_parser("persist")
    p.add_argument("report")
    p.add_argument("--archive", required=True)
    r = sub.add_parser("report")
    r.add_argument("--archive", required=True)
    r.add_argument("--out", default="open-data")
    r.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "collect":
        collect(a.source, a.archive, a.out)
    elif a.cmd == "persist":
        persist(json.loads(Path(a.report).read_text()), a.archive)
    else:
        rep = report(a.archive)
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "source-yield.md").write_text(render(rep), encoding="utf-8")
        print("SOURCE_YIELD " + json.dumps(rep, ensure_ascii=False))
        if a.apply:
            from app.pdf_tables import GitHub
            print(json.dumps({"issue": sync_issue(rep, GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]))}))


if __name__ == "__main__":
    main()
