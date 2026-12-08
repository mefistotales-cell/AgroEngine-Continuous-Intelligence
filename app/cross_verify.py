"""Çapraz doğrulama: aynı değeri birbirinden farklı yayıncılarda bulan kayıt 'doğrulandı' olur.

Ortak bilgi hazinesindeki sayısal kayıtlar (gösterge gözlemleri, PDF'ten okunan gösterge değerleri, maliyet
adayları) aynı ölçüye göre gruplanır: (alan, ölçü, konu, bölge, dönem, birim). Bir grupta en az iki farklı
yayıncının değeri tolerans içinde (göreli fark ≤ %1, yuvarlama payı) uyuşuyorsa kayıt **doğrulandı**; iki ya da
daha fazla yayıncı varken hiçbir değer uyuşmuyorsa **çelişkili** olur (editöre gösterilir, hiçbiri doğru sayılmaz).

Sınır: "farklı yayıncı" kaynak adresinin alan adıdır. FAO gibi kuruluşlar ulusal istatistikleri yeniden
yayımlayabilir; bu durumda uyuşma, verinin doğru aktarıldığını gösterir, ölçümün bağımsız tekrarını değil.
Yöntem alanı bunu belirtir. Yapay zekâ kullanılmaz; tahmin yapılmaz; tek kaynaklı kayıt aday kalır.

Kullanım (GitHub, server-sync; tek yazar): python -m app.cross_verify --archive memory-data/archive/research.duckdb
"""
import argparse
import json
import re
import statistics
import urllib.parse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

DDL = ("CREATE TABLE IF NOT EXISTS cross_verifications (key VARCHAR PRIMARY KEY, domain VARCHAR, metric VARCHAR, "
       "subject VARCHAR, region VARCHAR, period VARCHAR, unit VARCHAR, value VARCHAR, status VARCHAR, "
       "publishers JSON, sources JSON, spread_pct DOUBLE, method VARCHAR, checked_at TIMESTAMP)")
TOLERANCE_PCT = 1.0
METHOD = ("En az iki farklı yayıncıda (alan adı) aynı ölçü, bölge, dönem ve birimde, göreli farkı en çok %1 olan değer. "
          "Yeniden yayımlanan ulusal veri (ör. FAO–TÜİK) aktarım tutarlılığını gösterir, bağımsız ölçüm tekrarını değil.")
TR_2LD = ("gov.tr", "org.tr", "com.tr", "edu.tr", "gen.tr", "bel.tr", "k12.tr")
# Birim dönüşümü: aynı büyüklüğün farklı yazımları tek birime çevrilir (kg/ha esas).
UNIT_FACTORS = {"kg/ha": ("kg/ha", 1), "t/ha": ("kg/ha", 1000), "ton/ha": ("kg/ha", 1000), "kg/da": ("kg/ha", 10),
                "hg/ha": ("kg/ha", Decimal("0.1"))}
REGION_ALIASES = {"turkey": "türkiye", "turkiye": "türkiye", "tr": "türkiye", "türkiye": "türkiye"}


def publisher(url):
    host = (urllib.parse.urlsplit(str(url or "")).hostname or "").removeprefix("www.")
    if not host:
        return None
    parts = host.split(".")
    n = 3 if any(host.endswith("." + s) for s in TR_2LD) else 2
    if host.endswith("europa.eu"):
        return "europa.eu"
    return ".".join(parts[-n:])


def _num(raw):
    s = str(raw or "").strip().replace(" ", "")
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", s):
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", s):
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


def _norm(unit, value):
    u = re.sub(r"\s+", "", str(unit or "")).lower()
    if u in UNIT_FACTORS:
        base, factor = UNIT_FACTORS[u]
        return base, value * Decimal(str(factor))
    return u, value


def _region(r):
    r = str(r or "").strip()
    return REGION_ALIASES.get(r.lower(), r.lower())


def collect(db):
    """Hazinedeki sayısal kayıtlar: (grup anahtarı, değer, yayıncı, kaynak)."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    facts = []

    def add(domain, metric, subject, region, period, unit, raw, source):
        v, pub = _num(raw), publisher(source)
        if v is None or not pub or not unit or not period or str(period).startswith("belirtil"):
            return
        unit_n, v = _norm(unit, v)
        facts.append(((domain, str(metric), str(subject), _region(region), str(period), unit_n), v, pub, source))

    if "indicator_observations" in names:
        for (payload,) in db.execute("SELECT payload FROM indicator_observations").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else payload
            add("indicator", p.get("metric"), p.get("subject"), p.get("region"), p.get("period"), p.get("unit"), p.get("value"), p.get("source"))
    if "indicator_verifications" in names:
        cols = {r[0] for r in db.execute("DESCRIBE indicator_verifications").fetchall()}
        unit = "unit" if "unit" in cols else "NULL"
        for row in db.execute(f"SELECT metric, subject, region, period, {unit}, value, source FROM indicator_verifications "
                              "WHERE status = 'doğrulandı'").fetchall():
            metric, subject, region, period, u, value, source = row
            # PDF doğrulaması birimi gözlemden alır: aynı ölçünün gözlemindeki birim kullanılır
            add("indicator", metric, subject, region, period, u or _unit_of_observation(db, names, metric, subject, region, period),
                value, source)
    if "cost_observations" in names:
        for product, item, region, period, unit, value, source in db.execute(
                "SELECT DISTINCT product, item, region, period, unit, value, source FROM cost_observations").fetchall():
            add("cost", item, product, region, period, unit, value, source)
    return facts


def _unit_of_observation(db, names, metric, subject, region, period):
    if "indicator_observations" not in names:
        return None
    for (payload,) in db.execute("SELECT payload FROM indicator_observations WHERE metric = ? AND period = ?", [metric, period]).fetchall():
        p = json.loads(payload) if isinstance(payload, str) else payload
        if p.get("subject") == subject and _region(p.get("region")) == _region(region):
            return p.get("unit")
    return None


def _agree(a, b):
    if a == b:
        return True
    big = max(abs(a), abs(b))
    return big > 0 and abs(a - b) / big * 100 <= Decimal(str(TOLERANCE_PCT))


def verify(facts):
    groups = {}
    for key, v, pub, src in facts:
        groups.setdefault(key, []).append((v, pub, src))
    out = []
    for key, rows in groups.items():
        pubs = {p for _, p, _ in rows}
        if len(pubs) < 2:
            continue  # tek yayıncı: aday kalır
        best = None
        for v, _, _ in rows:
            agreeing = [(w, p, s) for w, p, s in rows if _agree(v, w)]
            ap = {p for _, p, _ in agreeing}
            if len(ap) >= 2 and (best is None or len(ap) > len(best[1])):
                best = (agreeing, ap)
        domain, metric, subject, region, period, unit = key
        record = {"key": "|".join(key), "domain": domain, "metric": metric, "subject": subject, "region": region,
                  "period": period, "unit": unit}
        values = [v for v, _, _ in rows]
        if best:
            vals = [w for w, _, _ in best[0]]
            spread = float((max(vals) - min(vals)) / max(abs(x) for x in vals) * 100) if max(abs(x) for x in vals) else 0.0
            out.append({**record, "status": "doğrulandı", "value": str(statistics.median(vals)),
                        "publishers": sorted(best[1]), "sources": sorted({s for _, _, s in best[0]}), "spread_pct": round(spread, 3)})
        else:
            spread = float((max(values) - min(values)) / max(abs(x) for x in values) * 100) if max(abs(x) for x in values) else 0.0
            out.append({**record, "status": "çelişkili", "value": None, "publishers": sorted(pubs),
                        "sources": sorted({s for _, _, s in rows}), "spread_pct": round(spread, 3),
                        "values": {p: str(v) for v, p, _ in rows}})
    return out


def run(archive):
    import duckdb
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        results = verify(collect(db))
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        db.execute("BEGIN")
        try:
            for r in results:
                db.execute("INSERT OR REPLACE INTO cross_verifications VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [r["key"], r["domain"], r["metric"], r["subject"], r["region"], r["period"], r["unit"], r["value"],
                            r["status"], json.dumps(r["publishers"]), json.dumps(r["sources"]), r["spread_pct"], METHOD, now])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        summary = {s: db.execute("SELECT count(*) FROM cross_verifications WHERE status = ?", [s]).fetchone()[0]
                   for s in ("doğrulandı", "çelişkili")}
    print("CROSS_VERIFY " + json.dumps({"this_run": len(results), **summary}, ensure_ascii=False))
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--archive", required=True)
    a = ap.parse_args()
    from pathlib import Path
    if not Path(a.archive).exists():
        print("CROSS_VERIFY hazine yok")
        return
    run(a.archive)


if __name__ == "__main__":
    main()
