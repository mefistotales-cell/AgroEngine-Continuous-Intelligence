"""Çapraz doğrulama: aynı değeri birbirinden farklı yayıncılarda bulan kayıt 'doğrulandı' olur.

Ortak bilgi hazinesindeki sayısal kayıtlar (gösterge gözlemleri, PDF'ten okunan gösterge değerleri, maliyet
adayları) aynı ölçüye göre gruplanır: (alan, ölçü, konu, bölge, dönem, birim). Bir grupta en az iki farklı
yayıncının değeri tolerans içinde (göreli fark ≤ %1, yuvarlama payı) uyuşuyorsa kayıt **doğrulandı**; iki ya da
daha fazla yayıncı varken hiçbir değer uyuşmuyorsa **çelişkili** olur (editöre gösterilir, hiçbiri doğru sayılmaz).

Sınır: "farklı yayıncı" kaynak adresinin alan adıdır. FAO gibi kuruluşlar ulusal istatistikleri yeniden
yayımlayabilir; bu durumda uyuşma, verinin doğru aktarıldığını gösterir, ölçümün bağımsız tekrarını değil.
Yöntem alanı bunu belirtir. Yapay zekâ kullanılmaz; tahmin yapılmaz; tek kaynaklı kayıt aday kalır.

Dönem eşlemesi (normalize_period): TEPGE gibi kaynaklar pazarlama yılı ("2022/23") yazar, FAO ve TÜİK hasat yılı
("2022"). YALNIZ yıllık hasat ürünlerinde (config/cross_verify.json → harvest_year_crops: buğday, mısır, arpa, pamuk
vb.) ardışık iki yıllık "YYYY/YY", "YYYY/YYYY" ya da "YYYY-YY" biçimi ilk yıla (hasat yılı) eşlenir. Çok yıllı aralık
("2019-2023"), ardışık olmayan yıllar, ay/çeyrek içeren ya da belirsiz biçim eşlenmez; izinli listede olmayan ürün
(ör. süt) eşlenmez. Eşlenen kayıt değeri değiştirilmez; tolerans dışıysa çelişkili olur.

Kanıt türü (evidence_kind): FAO ile ulusal kaynak (TÜİK, Bakanlık/TEPGE) uyuşursa "aktarım tutarlılığı" yazılır
(FAO ulusal veriyi yeniden yayımlar); "bağımsız ölçüm" denmez. Diğer uyuşmalar "farklı yayıncı uyumu"dur.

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
NATIONAL = ("tuik.gov.tr", "tarimorman.gov.tr")
TRANSFER = "aktarım tutarlılığı"
REGION_ALIASES = {"turkey": "türkiye", "turkiye": "türkiye", "tr": "türkiye", "türkiye": "türkiye"}


def harvest_crops():
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "config/cross_verify.json"
    return set(json.loads(p.read_text(encoding="utf-8"))["harvest_year_crops"])


def normalize_period(period, subject, crops=None):
    """Pazarlama yılı → hasat yılı, yalnız izinli yıllık hasat ürünlerinde. Diğer her durumda dönem aynen döner."""
    p = str(period or "").strip()
    crops = harvest_crops() if crops is None else crops
    m = re.fullmatch(r"((?:19|20)\d\d)\s*[/-]\s*(\d{2}|(?:19|20)\d\d)", p)
    if not m or str(subject) not in crops:
        return p
    first, second = int(m.group(1)), m.group(2)
    nxt = int(second) if len(second) == 4 else (first // 100) * 100 + int(second)
    if len(second) == 2 and nxt < first:
        nxt += 100  # 1999/00
    return str(first) if nxt == first + 1 else p


def evidence_kind(publishers):
    pubs = set(publishers)
    return TRANSFER if "fao.org" in pubs and pubs & set(NATIONAL) else "farklı yayıncı uyumu"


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
    crops = harvest_crops()

    def add(domain, metric, subject, region, period, unit, raw, source):
        v, pub = _num(raw), publisher(source)
        if v is None or not pub or not unit or not period or str(period).startswith("belirtil"):
            return
        period = normalize_period(period, subject, crops)
        unit_n, v = _norm(unit, v)
        facts.append(((domain, str(metric), str(subject), _region(region), str(period), unit_n), v, pub, source))

    if "indicator_observations" in names:
        for (payload,) in db.execute("SELECT payload FROM indicator_observations").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else payload
            add("indicator", p.get("metric"), p.get("subject"), p.get("region"), p.get("period"), p.get("unit"), p.get("value"), p.get("source"))
    if "indicator_verifications" in names:
        cols = {r[0] for r in db.execute("DESCRIBE indicator_verifications").fetchall()}
        unit = "unit" if "unit" in cols else "NULL"
        # Resmî rapor tablosundan okunan değer (PDF; kaynak ve tablo yeriyle) yayıncısının değeridir: elle girilmiş gözlem
        # yoksa (aday) ikinci yayıncıyla karşılaştırılır. Elle girilmiş gözlemle 'uyuşmuyor' olan değer editör kontrolüne
        # kadar girmez. Tahmin (ör. "2024/25 (t)") karşılaştırılmaz.
        est = "coalesce(estimate, false) = false" if "estimate" in cols else "true"
        for row in db.execute(f"SELECT DISTINCT metric, subject, region, period, {unit}, value, source FROM indicator_verifications "
                              f"WHERE status IN ('doğrulandı', 'aday') AND {est}").fetchall():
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
                        "evidence_kind": evidence_kind(best[1]), "publishers": sorted(best[1]), "sources": sorted({s for _, _, s in best[0]}), "spread_pct": round(spread, 3)})
        else:
            spread = float((max(values) - min(values)) / max(abs(x) for x in values) * 100) if max(abs(x) for x in values) else 0.0
            out.append({**record, "status": "çelişkili", "value": None, "evidence_kind": None, "publishers": sorted(pubs),
                        "sources": sorted({s for _, _, s in rows}), "spread_pct": round(spread, 3),
                        "values": {p: str(v) for v, p, _ in rows}})
    return out


def run(archive):
    import duckdb
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        db.execute("ALTER TABLE cross_verifications ADD COLUMN IF NOT EXISTS evidence_kind VARCHAR")
        results = verify(collect(db))
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        db.execute("BEGIN")
        try:
            for r in results:
                db.execute("INSERT OR REPLACE INTO cross_verifications (key, domain, metric, subject, region, period, unit, value, "
                           "status, publishers, sources, spread_pct, method, checked_at, evidence_kind) "
                           "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [r["key"], r["domain"], r["metric"], r["subject"], r["region"], r["period"], r["unit"], r["value"],
                            r["status"], json.dumps(r["publishers"]), json.dumps(r["sources"]), r["spread_pct"],
                            METHOD + (" Bu kayıt: " + r["evidence_kind"] + "." if r.get("evidence_kind") else ""), now,
                            r.get("evidence_kind")])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        summary = {s: db.execute("SELECT count(*) FROM cross_verifications WHERE status = ?", [s]).fetchone()[0]
                   for s in ("doğrulandı", "çelişkili")}
    print("CROSS_VERIFY " + json.dumps({"this_run": len(results), **summary,
                                        "aktarım_tutarlılığı": sum(r.get("evidence_kind") == TRANSFER for r in results)},
                                       ensure_ascii=False))
    return summary


def preview(paths):
    """Hazineye yazmadan önizleme: gözlem dosyaları ({"observations": [...]}) arasında çapraz doğrulama sayısı."""
    from collections import Counter
    from pathlib import Path
    crops, facts = harvest_crops(), []
    for path in paths:
        if not Path(path).exists():
            continue
        for o in json.loads(Path(path).read_text(encoding="utf-8")).get("observations", []):
            unit, v = _norm(o.get("unit"), _num(o.get("value")))
            pub = publisher(o.get("source", ""))
            if v is None or not pub or not o.get("period"):
                continue
            facts.append((("indicator", o["metric"], o["subject"], _region(o.get("region")),
                           normalize_period(o["period"], o["subject"], crops), unit), v, pub, o["source"]))
    out = verify(facts)
    summary = {"facts": len(facts), **Counter(r["status"] for r in out),
               "aktarım_tutarlılığı": sum(r.get("evidence_kind") == TRANSFER for r in out),
               "by_metric": dict(Counter(r["metric"] for r in out if r["status"] == "doğrulandı"))}
    print("CROSS_VERIFY_PREVIEW " + json.dumps(summary, ensure_ascii=False))
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--archive")
    ap.add_argument("--preview", nargs="+", help="Gözlem dosyaları: hazineye yazmadan önizleme")
    a = ap.parse_args()
    from pathlib import Path
    if a.preview:
        preview(a.preview)
        return
    if not a.archive or not Path(a.archive).exists():
        print("CROSS_VERIFY hazine yok")
        return
    run(a.archive)


if __name__ == "__main__":
    main()
