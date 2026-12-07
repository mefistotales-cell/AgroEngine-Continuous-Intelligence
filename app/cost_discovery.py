"""Üretim maliyeti keşfi (yapay zekâ kullanmaz, yayın yok).

config/cost_sources.json'daki kurum arşiv sayfalarından rapor bağlantıları bulunur (izinli alan adları, robots.txt),
dosyalar indirilir ve doğrulanır (PDF imzası, boyut), tablolardan ürün bazında maliyet kalemleri çıkarılır:
gübre, mazot/akaryakıt, tohum, sulama, işçilik, enerji, yem, verim, satış fiyatı, kârlılık, toplam maliyet; ayrıca
destek tutarları ve girdi pariteleri ayrı türde (maliyet sayılmaz).

Kurallar: birim satırda, başlıkta ya da tabloda açıkça yazmıyorsa değer alınmaz; sayı dönüştürülmez (ham hücre
saklanır); dönem tablodan okunur. Bütün değerler "aday"dır; editör onaylayıp knowledge_entries.json'a
production_cost kaydı olarak eklemeden ekonomik hesaba girmez. Erişilemeyen kaynak raporda görünür.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import tempfile
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
MAX_BYTES = 40_000_000
SOURCES = Path(__file__).resolve().parents[1] / "config/cost_sources.json"

# Maliyet kalemleri (Türkçe/İngilizce satır etiketi sözcükleri). Sıra önemlidir: ilk eşleşen kalem alınır.
ITEMS = [
    ("support", ("destek", "desteğ", "support", "fark ödeme", "deficiency payment")),
    ("parity", ("parite", "parity", "/gübre", "/mazot", "/tohum", "/fertilizer", "/fuel", "/seed")),
    ("net_return", ("net getiri", "kâr ", "net kâr", "net return", "less total costs", "less operating costs", "gross margin",
                    "net margin", "brüt kâr")),
    ("total_cost", ("toplam maliyet", "üretim maliyeti", "birim maliyet", "total cost", "total, costs listed", "costs listed",
                    "cost of production", "production cost")),
    ("operating_cost", ("total, operating costs", "operating costs", "değişken masraf", "işletme masraf")),
    ("fertilizer", ("gübre", "fertilizer", "fertiliser")),
    ("fuel", ("mazot", "akaryakıt", "motorin", "fuel")),
    ("seed", ("tohum", "seed")),
    ("irrigation", ("sulama", "irrigation")),
    ("labor", ("işçilik", "labor", "labour")),
    ("energy", ("elektrik", "enerji", "electricity", "energy")),
    ("feed", ("yem", "feed")),
    ("yield", ("verim", "yield")),
    ("price", ("satış fiyatı", "üretici fiyatı", "price", "fiyat")),
    ("total_cost", ("maliyet", "cost")),  # genel "maliyet": kalem belirtilmemişse toplam/birim maliyet sayılır
]
UNIT = re.compile(r"(TL\s*/\s*(da|dekar|kg|ton|lt|litre|l|ha|baş)|kr\s*/\s*kg|\$\s*/\s*(acre|bu|bushel|ton|cwt)|"
                  r"dollars per [a-z ]+|€\s*/\s*(ha|t)|EUR\s*/\s*(ha|t)|kg\s*/\s*da|ton\s*/\s*ha|bushels per [a-z ]+|"
                  r"cwt)", re.I)


def low(text):
    return str(text or "").lower().replace("ı", "i").replace("İ", "i").replace("â", "a")


def item_of(label):
    t = " " + low(label) + " "
    for item, words in ITEMS:
        if any(low(w) in t for w in words):
            return item
    return None


def unit_of(*texts):
    for t in texts:
        m = UNIT.search(str(t or ""))
        if m:
            return re.sub(r"\s+", " ", m.group(0)).strip()
    return None


# ---------------------------------------------------------------- keşif
class Anchors(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self._href, self._text = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._text = dict(attrs).get("href"), []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.links.append((self._href, " ".join("".join(self._text).split())))
            self._href = None


def get(url, hosts, opener=None):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in hosts or u.username or u.password:
        raise ValueError("İzinli olmayan adres")
    if opener:
        return opener(url)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        if urllib.parse.urlsplit(r.url).hostname not in hosts:
            raise ValueError("İzinli alan dışına yönlendirme")
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Dosya çok büyük")
    return data


def robots_ok(url, hosts, opener=None):
    u = urllib.parse.urlsplit(url)
    try:
        raw = get(f"https://{u.hostname}/robots.txt", hosts, opener)
    except Exception:
        return True  # robots.txt yoksa kısıt yok sayılır (standart davranış)
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(raw.decode("utf-8", errors="replace").splitlines())
    return rp.can_fetch(AGENT, url)


def discover(spec, opener=None):
    """Kurum sayfasından desene uyan belge bağlantıları (en çok max_documents, sayfadaki sırayla)."""
    html = get(spec["seed"], spec["hosts"], opener).decode("utf-8", errors="replace")
    p = Anchors()
    p.feed(html)
    pattern = re.compile(spec["link_pattern"], re.I)
    out, seen = [], set()
    for href, text in p.links:
        url = urllib.parse.urljoin(spec["seed"], href.strip())
        url = urllib.parse.quote(url, safe=":/?&=%#+,;@~")
        host = urllib.parse.urlsplit(url).hostname
        if host not in spec["hosts"] or url in seen:
            continue
        fmt = fmt_of(url)
        if fmt not in spec["formats"] or not (pattern.search(urllib.parse.unquote(url)) or pattern.search(text)):
            continue
        seen.add(url)
        out.append({"url": url, "text": text[:200], "format": fmt})
        if len(out) >= spec["max_documents"]:
            break
    return out


def fmt_of(url):
    path = urllib.parse.urlsplit(url).path.lower()
    for ext in ("pdf", "csv", "xlsx"):
        if path.endswith("." + ext):
            return ext
    return "html"


# ---------------------------------------------------------------- çıkarım
def from_ers_csv(raw, doc):
    """USDA ERS Commodity Costs and Returns (uzun biçim). Yalnızca ABD toplamı ve boyut ayrımı olmayan satırlar."""
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
    need = {"Commodity", "Item", "Units", "Region", "Year", "Value"}
    if not need <= set(rows.fieldnames or []):
        raise ValueError("Beklenen ERS sütunları yok: " + ", ".join(sorted(need - set(rows.fieldnames or []))))
    out = []
    for r in rows:
        region = (r.get("Region") or "").strip()
        if region not in ("U.S. total", "United States") or (r.get("Size") or "No specific size").strip() != "No specific size":
            continue
        label = (r.get("Item") or "").strip()
        item, unit = item_of(label), (r.get("Units") or "").strip()
        value = (r.get("Value") or "").strip()
        if not item or not unit or not re.fullmatch(r"-?\d+(\.\d+)?", value):
            continue
        out.append({"product_hint": r.get("Commodity"), "item": item, "label": label, "period": (r.get("Year") or "").strip(),
                    "value": value, "unit": unit, "region": "ABD",
                    "record": f"{r.get('Category', '').strip()} / {label} / {region} / {r.get('Year')}"})
    return out


def from_tables(tables, doc):
    """Genel tablo: dönemler üst satırda (yıl ya da 2023/24), kalem satırlarda. Birim yoksa değer alınmaz."""
    from app.pdf_tables import number, period
    out = []
    for t in tables:
        rows = [[str(c or "").strip() for c in r] for r in t["rows"] if r]
        if len(rows) < 2:
            continue
        header = rows[0]
        periods = {j: period(h) for j, h in enumerate(header) if j and period(h)}
        if len(periods) < 1:
            continue
        for r in rows[1:]:
            label = r[0]
            item = item_of(label)
            if not item:
                continue
            # Birim yalnızca satırın kendi etiketinden, ilk sütun başlığından ya da tablo başlığından alınır;
            # başka satırın birimi bu satıra taşınmaz.
            unit = unit_of(label, header[0], t.get("caption"))
            if not unit:
                continue  # birim yazmıyor: değer alınmaz
            for j, p in periods.items():
                if j < len(r) and number(r[j]) is not None:
                    out.append({"product_hint": None, "item": item, "label": label, "period": p[0], "estimate": p[1],
                                "value": number(r[j]), "raw": r[j], "unit": unit,
                                "record": f"sayfa {t.get('page')}, tablo {t.get('index')}, satır '{label}', sütun '{header[j]}'"})
    return out


def product_of(*texts):
    from app.comparison.match import products
    found = set()
    for t in texts:
        found |= products({"title": urllib.parse.unquote(str(t or "")).replace("-", " ").replace("_", " ")})
    return sorted(found)


def extract(doc, raw, tables_of=None):
    if doc["format"] == "csv":
        values = from_ers_csv(raw, doc)
    else:
        if doc["format"] == "pdf" and not raw.startswith(b"%PDF"):
            raise ValueError("PDF imzası yok (geçersiz dosya)")
        if tables_of is None:
            from app.pdf_tables import docling_tables as tables_of
        with tempfile.NamedTemporaryFile(suffix="." + doc["format"], delete=False) as f:
            f.write(raw)
            path = f.name
        try:
            values = from_tables(tables_of(path), doc)
        finally:
            os.unlink(path)
    products = product_of(doc["url"], doc.get("text"))
    for v in values:
        hint = product_of(v.pop("product_hint", None)) if v.get("product_hint") else []
        v["products"] = hint or products or ["belirlenmedi"]
    return values


TIME_BUDGET_S = int(os.environ.get("COST_TIME_BUDGET_S", "2400"))


def run(output, sources_path=SOURCES, opener=None, tables_of=None, budget=None):
    import time
    started, budget = time.monotonic(), TIME_BUDGET_S if budget is None else budget
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)
    specs = json.loads(Path(sources_path).read_text(encoding="utf-8"))["sources"]
    results, status = [], []
    for spec in specs:
        entry = {"source_id": spec["id"], "institution": spec["institution"], "seed": spec["seed"], "documents": 0, "values": 0, "errors": []}
        try:
            if not robots_ok(spec["seed"], spec["hosts"], opener):
                raise ValueError("robots.txt izin vermiyor")
            docs = discover(spec, opener)
        except Exception as e:  # kurum sayfası okunamadı: raporda görünür, tahmin yapılmaz
            entry["errors"].append(f"keşif: {type(e).__name__}: {str(e)[:160]}")
            status.append(entry)
            continue
        entry["documents_found"] = len(docs)
        for doc in docs:
            if time.monotonic() - started > budget:
                entry["errors"].append(f"süre bütçesi doldu ({budget} sn): {doc['url'][-80:]} sonraki çalışmada")
                continue
            try:
                if not robots_ok(doc["url"], spec["hosts"], opener):
                    raise ValueError("robots.txt izin vermiyor")
                values = extract(doc, get(doc["url"], spec["hosts"], opener), tables_of)
            except Exception as e:
                entry["errors"].append(f"{doc['url'][-80:]}: {type(e).__name__}: {str(e)[:120]}")
                continue
            entry["documents"] += 1
            entry["values"] += len(values)
            print(json.dumps({"document": doc["url"][-90:], "values": len(values), "elapsed_s": round(time.monotonic() - started)},
                             ensure_ascii=False), flush=True)
            for v in values:
                v.setdefault("region", spec["region"])
                results.append({"source": doc["url"], "institution": spec["institution"], "source_id": spec["id"],
                                "status": "aday", **v})
        status.append(entry)
    counts = {}
    for r in results:
        counts[r["item"]] = counts.get(r["item"], 0) + 1
    report = {"retrieved": datetime.now(timezone.utc).isoformat(timespec="minutes"), "sources": status, "by_item": counts,
              "values": results, "note": "Adaylar; editör onayı olmadan ekonomik hesaba girmez.", "publish_enabled": False}
    (p / "cost-discovery.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print("COST_DISCOVERY " + json.dumps({"values": len(results), "by_item": counts,
                                           "sources": {s["source_id"]: {"found": s.get("documents_found", 0), "read": s["documents"],
                                                                        "values": s["values"], "errors": len(s["errors"])}
                                                       for s in status}}, ensure_ascii=False))
    return report


# ---------------------------------------------------------------- hazine
DDL = ("CREATE TABLE IF NOT EXISTS cost_observations (source VARCHAR, institution VARCHAR, region VARCHAR, product VARCHAR, "
       "item VARCHAR, label VARCHAR, period VARCHAR, value VARCHAR, unit VARCHAR, record VARCHAR, status VARCHAR, "
       "first_seen VARCHAR, last_seen VARCHAR, PRIMARY KEY (source, product, label, period, unit))")


def persist(report, archive):
    import duckdb
    from contextlib import closing
    stamp = report.get("retrieved") or datetime.now(timezone.utc).isoformat(timespec="minutes")
    new = 0
    with closing(duckdb.connect(str(archive))) as db:
        db.execute(DDL)
        db.execute("BEGIN")
        try:
            for r in report.get("values", []):
                for product in r["products"]:
                    key = [r["source"], product, r["label"], r["period"], r["unit"]]
                    where = "source=? AND product=? AND label=? AND period=? AND unit=?"
                    if db.execute(f"SELECT count(*) FROM cost_observations WHERE {where}", key).fetchone()[0]:
                        db.execute(f"UPDATE cost_observations SET value=?, last_seen=? WHERE {where}", [r["value"], stamp, *key])
                    else:
                        db.execute("INSERT INTO cost_observations VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                   [r["source"], r["institution"], r.get("region"), product, r["item"], r["label"], r["period"],
                                    r["value"], r["unit"], r.get("record"), "aday", stamp, stamp])
                        new += 1
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        total = db.execute("SELECT count(*) FROM cost_observations").fetchone()[0]
    print("COST_PERSIST " + json.dumps({"new": new, "total": total}))
    return {"new": new, "total": total}


def summary_for(archive, subjects):
    """Ekonomik motor için: ürünler başına aday maliyet kalemleri (kurum, bölge, dönem, birim). Kanıt değil, aday."""
    if not archive or not Path(archive).exists():
        return []
    import duckdb
    from contextlib import closing
    with closing(duckdb.connect(str(archive), read_only=True)) as db:
        if "cost_observations" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        q = ("SELECT institution, region, product, item, label, period, value, unit, source FROM cost_observations "
             "WHERE product IN (SELECT unnest(?)) AND item NOT IN ('support','parity') ORDER BY product, item, period DESC")
        rows = db.execute(q, [list(subjects)]).fetchall()
    cols = ("institution", "region", "product", "item", "label", "period", "value", "unit", "source")
    return [dict(zip(cols, r), status="aday") for r in rows]


def attach(output, archive):
    """Öneri kartlarına ekonomik kanıt: aday maliyetler (Türkiye önce), editör onaylı production_cost kayıtları ve aynı
    ürünlerdeki bilimsel yayın künyeleri. Adaylar ekonomik hesaba girmez; yalnızca onaylı kayıtlar 'kaynaklı' sayılır."""
    p = Path(output)
    rec, gaps = p / "recommendations.json", p / "gaps-report.json"
    if not rec.exists() or not gaps.exists():
        return 0
    subjects = {g["id"]: g.get("subjects") or [] for g in json.loads(gaps.read_text()).get("gaps", [])}
    known = []
    if archive and Path(archive).exists():
        from app import knowledge
        known = knowledge.latest(archive, kinds=("production_cost", "research"))
    report = json.loads(rec.read_text())
    n = 0
    for c in report.get("cards", []):
        subj = subjects.get(c["gap_id"]) or []
        if not subj:
            continue
        cands = summary_for(archive, subj)
        cands.sort(key=lambda r: (r["region"] != "Türkiye", r["product"], r["item"]))
        approved = [{"subject": e["payload"].get("subject"), "region": e["payload"].get("region"), "period": e["payload"].get("period"),
                     "value": e["payload"].get("value"), "unit": e["payload"].get("unit"), "currency": e["payload"].get("currency"),
                     "sources": e["sources"]} for e in known if e["kind"] == "production_cost" and e["payload"].get("subject") in subj]
        research = [{"title": e["payload"].get("title"), "doi": e["payload"].get("doi"), "verification": e["payload"].get("verification", "kayıt")}
                    for e in known if e["kind"] == "research" and set(e["payload"].get("subjects") or []) & set(subj)]
        if cands or approved or research:
            c["economics_evidence"] = {"approved_costs": approved, "cost_candidates": cands[:12], "cost_candidates_total": len(cands),
                                       "research": research[:5], "research_total": len(research),
                                       "rule": "Senaryo hesabında yalnızca editör onaylı, kaynaklı maliyet kullanılır; adaylar doğrulanmamıştır."}
            n += 1
    rec.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({"cards_with_economics_evidence": n}, ensure_ascii=False))
    return n


LABEL = "maliyet-adaylari"
TITLE = "Maliyet verisi adayları: editör onayı bekliyor"


def render(report, limit=40):
    lines = ["Kurum raporlarından yapay zekâsız çıkarılan maliyet değerleri. **Adaydır**: onaylanan değer "
             "`config/knowledge_entries.json`'a `production_cost` kaydı olarak (kaynak ve birimle) PR ile eklenir. Yayın yoktur.", ""]
    lines += ["| Kurum | Okunan belge | Değer | Hata |", "|---|---|---|---|"]
    for s in report["sources"]:
        lines.append(f"| {s['institution']} ({s['source_id']}) | {s['documents']}/{s.get('documents_found', 0)} | {s['values']} | "
                     f"{'; '.join(s['errors'])[:200].replace('|', '/') or '—'} |")
    vals = [v for v in report["values"] if v["item"] not in ("support", "parity")][:limit]
    if vals:
        lines += ["", "| Ürün | Kalem | Dönem | Değer | Birim | Bölge | Kaynaktaki yer |", "|---|---|---|---|---|---|---|"]
        for v in vals:
            lines.append(f"| {', '.join(v['products'])} | {v['item']} | {v['period']} | {v['value']} | {v['unit']} | {v.get('region')} | "
                         f"[{v.get('record', 'kaynak')[:80].replace('|', '/')}]({v['source']}) |")
    return "\n".join(lines) + "\n", bool(vals) or any(s["errors"] for s in report["sources"])


def sync(report, api):
    """Tek issue: aday ya da erişim hatası varsa aç/güncelle, yoksa kapat."""
    body, needed = render(report)
    issues = [i for i in api.request("GET", f"/issues?state=open&labels={LABEL}&per_page=20") if "pull_request" not in i]
    current = next((i for i in issues if i["title"] == TITLE), None)
    if needed:
        if current:
            return api.request("PATCH", f"/issues/{current['number']}", {"body": body})["number"]
        try:
            api.request("GET", "/labels/" + LABEL)
        except Exception:
            api.request("POST", "/labels", {"name": LABEL, "color": "c2e0c6", "description": "Maliyet verisi adayları (editör onayı)"})
        return api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})["number"]
    if current:
        api.request("PATCH", f"/issues/{current['number']}", {"state": "closed", "body": body})
    return None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["persist"]:
        a = argparse.ArgumentParser()
        a.add_argument("cmd")
        a.add_argument("report")
        a.add_argument("--archive", required=True)
        x = a.parse_args(argv)
        return persist(json.loads(Path(x.report).read_text()), x.archive)
    if argv[:1] == ["attach"]:
        a = argparse.ArgumentParser()
        a.add_argument("cmd")
        a.add_argument("output")
        a.add_argument("--archive", required=True)
        x = a.parse_args(argv)
        return attach(x.output, x.archive)
    a = argparse.ArgumentParser(description="Üretim maliyeti keşfi (yayın yok)")
    a.add_argument("output", nargs="?", default="cost-output")
    a.add_argument("--sources", default=str(SOURCES))
    a.add_argument("--apply", action="store_true", help="Aday issue'sunu aç/güncelle (yalnızca main)")
    x = a.parse_args(argv)
    report = run(x.output, x.sources)
    if x.apply:
        if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") not in ("schedule", "workflow_dispatch", "push"):
            raise RuntimeError("Issue yazımı yalnızca main çalışmalarında")
        from app.pdf_tables import GitHub
        print(json.dumps({"issue": sync(report, GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]))}))
    return report


if __name__ == "__main__":
    main()
