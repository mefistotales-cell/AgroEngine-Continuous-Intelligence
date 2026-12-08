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

Köken ve üç sınıf (editör kararı, 8 Aralık 2026; doğrulama fabrikası A2):
  - Her yayıncının verisinin asıl kaynağı (köken) config/source_provenance.json'dan okunur. FAO ve Eurostat gibi
    derleyiciler bir ülkenin verisini o ülkenin resmî istatistik kurumundan alır (Türkiye için TÜİK); TEPGE de
    Türkiye üretim/alan/verimde TÜİK'i kullanır (ihtiyatlı varsayılan). Gözlemde `primary_source` yazılıysa (ör. TEPGE
    tablosunun kaynak satırında TÜİK dışı kendi anketi) köken odur ve kayıtta not edilir.
  - **doğrulandı**: farklı KÖKENDEN en az iki değer tolerans içinde uyuşuyor (bağımsız kaynak uyumu).
  - **aktarım tutarlılığı**: farklı yayıncılar uyuşuyor ama köken aynı (ör. FAO–TÜİK). Doğrulanmış sayısına GİRMEZ.
  - **çelişkili**: iki ya da daha fazla yayıncı var, hiçbir çift uyuşmuyor.
Tolerans (config/cross_verify.json → tolerance_pct): varsayılan %1. Tahmin kurumu yayıncılarında (USDA: kendi
ataşe tahmini) karşılaştırmaya giren çiftin toleransı o kurumun toleransıdır (varsayılan %5, ürün bazında
değiştirilebilir); kullanılan tolerans her kayda yazılır. USDA PSD ve Eurostat kayıtları `open_data_records`
tablosundan okunur.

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
METHOD = ("Doğrulandı: en az iki farklı kökende (asıl kaynak) aynı ölçü, bölge, dönem ve birimde tolerans içinde uyuşan değer. "
          "Yeniden yayımlanan ulusal veri (ör. FAO–TÜİK) aktarım tutarlılığını gösterir, bağımsız ölçüm tekrarını değil; "
          "doğrulanmış sayısına girmez.")
TR_2LD = ("gov.tr", "org.tr", "com.tr", "edu.tr", "gen.tr", "bel.tr", "k12.tr")
# Birim dönüşümü: aynı büyüklüğün farklı yazımları tek birime çevrilir (kg/ha esas).
UNIT_FACTORS = {"kg/ha": ("kg/ha", 1), "t/ha": ("kg/ha", 1000), "ton/ha": ("kg/ha", 1000), "kg/da": ("kg/ha", 10),
                "hg/ha": ("kg/ha", Decimal("0.1")), "(mt/ha)": ("kg/ha", 1000), "mt/ha": ("kg/ha", 1000),
                "t": ("t", 1), "ton": ("t", 1), "tonnes": ("t", 1), "1000t": ("t", 1000), "(1000mt)": ("t", 1000),
                "ha": ("ha", 1), "1000ha": ("ha", 1000), "(1000ha)": ("ha", 1000), "da": ("ha", Decimal("0.1")),
                "dekar": ("ha", Decimal("0.1"))}
NATIONAL = ("tuik.gov.tr", "tarimorman.gov.tr")
TRANSFER = "aktarım tutarlılığı"
INDEPENDENT = "bağımsız kaynak uyumu"
# Açık veri kayıtları (app/open_data.py → open_data_records): ölçü adı → (gösterge, birim yazımı tek biçime)
OPEN_MEASURES = {"Production": "crop_production", "Area Harvested": "crop_area", "Yield": "crop_yield",
                 "PR_HU_EU": "crop_production", "AR": "crop_area", "YI_HU_EU": "crop_yield"}
REGION_ALIASES = {"turkey": "türkiye", "turkiye": "türkiye", "tr": "türkiye", "türkiye": "türkiye"}


def _config(name):
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parents[1] / "config" / name).read_text(encoding="utf-8"))


def harvest_crops():
    return set(_config("cross_verify.json")["harvest_year_crops"])


def tolerances():
    """{"default": %, "publishers": {yayıncı: {"default": %, "by_subject": {ürün: %}}}}"""
    t = _config("cross_verify.json").get("tolerance_pct") or {}
    return {"default": t.get("default", TOLERANCE_PCT), "publishers": t.get("publishers", {})}


def tolerance_for(pubs, subject, tol=None):
    """Çiftin toleransı: varsayılan ya da çiftteki tahmin kurumunun (en geniş) toleransı."""
    tol = tol or tolerances()
    out = Decimal(str(tol["default"]))
    for p in pubs:
        spec = tol["publishers"].get(p)
        if spec:
            out = max(out, Decimal(str(spec.get("by_subject", {}).get(subject, spec.get("default", tol["default"])))))
    return out


def provenance():
    return _config("source_provenance.json")


def origin(pub, region, override=None, prov=None):
    """Yayıncının bu bölge verisinin asıl kaynağı. Derleyici (FAO, Eurostat) → bölgenin resmî istatistik kurumu."""
    if override:
        return str(override)
    prov = prov or provenance()
    region_key = {_region(k): v for k, v in prov.get("national_statistics", {}).items()}
    if pub in prov.get("compilers", {}):
        return region_key.get(_region(region), pub)
    spec = prov.get("publishers", {}).get(pub) or {}
    by_region = {_region(k): v for k, v in (spec.get("primary_by_region") or {}).items()}
    if _region(region) in by_region:
        return by_region[_region(region)]
    if spec.get("national_for") and _region(spec["national_for"]) != _region(region):
        # Ulusal yayıncının başka ülke verisi (ör. TEPGE raporunda İtalya verimi) kendi ölçümü değildir: derleme
        # sayılır, köken o ülkenin resmî istatistiğidir (ihtiyatlı: bağımsız sayılmaz).
        return region_key.get(_region(region), pub)
    return spec.get("primary", pub)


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


def evidence_kind(publishers, origins=None):
    """Uyuşan kümenin kanıt türü. Köken bilgisi varsa ona göre; yoksa (eski çağrı) FAO + ulusal kaynak = aktarım."""
    if origins is not None:
        return INDEPENDENT if len(set(origins)) >= 2 else TRANSFER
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

    def add(domain, metric, subject, region, period, unit, raw, source, primary=None):
        v, pub = _num(raw), publisher(source)
        if v is None or not pub or not unit or not period or str(period).startswith("belirtil"):
            return
        period = normalize_period(period, subject, crops)
        unit_n, v = _norm(unit, v)
        facts.append(((domain, str(metric), str(subject), _region(region), str(period), unit_n), v, pub, source, primary))

    if "indicator_observations" in names:
        for (payload,) in db.execute("SELECT payload FROM indicator_observations").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else payload
            add("indicator", p.get("metric"), p.get("subject"), p.get("region"), p.get("period"), p.get("unit"), p.get("value"),
                p.get("source"), p.get("primary_source"))
    if "open_data_records" in names:
        # USDA PSD (bağımsız tahmin) ve Eurostat (ulusal veriden derleme): alan, üretim, verim
        for subject, region, period, measure, value, unit, url in db.execute(
                "SELECT DISTINCT subject, region, period, measure, value, unit, source_url FROM open_data_records").fetchall():
            if measure in OPEN_MEASURES:
                add("indicator", OPEN_MEASURES[measure], subject, region, period, unit, value, url)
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


def _agree(a, b, tolerance_pct=None):
    if a == b:
        return True
    big = max(abs(a), abs(b))
    tol = Decimal(str(TOLERANCE_PCT if tolerance_pct is None else tolerance_pct))
    return big > 0 and abs(a - b) / big * 100 <= tol


def _spread(vals):
    big = max(abs(x) for x in vals)
    return round(float((max(vals) - min(vals)) / big * 100), 3) if big else 0.0


def verify(facts, prov=None, tol=None):
    """Grup başına sınıf: doğrulandı (iki köken) > aktarım tutarlılığı (tek köken, iki yayıncı) > çelişkili."""
    prov = prov or provenance()
    tol = tol or tolerances()
    groups = {}
    for fact in facts:
        key, v, pub, src = fact[:4]
        primary = fact[4] if len(fact) > 4 else None
        groups.setdefault(key, []).append((v, pub, src, origin(pub, key[3], primary, prov), primary))
    out = []
    for key, rows in groups.items():
        pubs = {r[1] for r in rows}
        if len(pubs) < 2:
            continue  # tek yayıncı: burada sınıflanmaz (A1 'kaynakla eşleşti ve tutarlı' ayrı denetlenir)
        domain, metric, subject, region, period, unit = key
        best = None  # (köken sayısı, yayıncı sayısı, uyuşanlar, tolerans)
        for v, p, *_ in rows:
            agreeing, used = [], Decimal(str(tol["default"]))
            for r in rows:
                pair_tol = tolerance_for({p, r[1]}, subject, tol)
                if _agree(v, r[0], pair_tol):
                    agreeing.append(r)
                    used = max(used, pair_tol) if r[1] != p else used
            ap, ao = {r[1] for r in agreeing}, {r[3] for r in agreeing}
            if len(ap) >= 2:
                score = (len(ao), len(ap))
                if best is None or score > best[0]:
                    best = (score, agreeing, used)
        record = {"key": "|".join(key), "domain": domain, "metric": metric, "subject": subject, "region": region,
                  "period": period, "unit": unit}
        if best:
            agreeing, used = best[1], best[2]
            vals = [r[0] for r in agreeing]
            origins = sorted({r[3] for r in agreeing})
            status = "doğrulandı" if len(origins) >= 2 else TRANSFER
            notes = sorted({f"{r[1]}: köken kayıtta yazılı ({r[4]})" for r in agreeing if r[4]})
            out.append({**record, "status": status, "value": str(statistics.median(vals)),
                        "evidence_kind": INDEPENDENT if status == "doğrulandı" else TRANSFER,
                        "publishers": sorted({r[1] for r in agreeing}), "origins": origins,
                        "sources": sorted({r[2] for r in agreeing}), "spread_pct": _spread(vals),
                        "tolerance_pct": float(used), "notes": notes})
        else:
            values = [r[0] for r in rows]
            out.append({**record, "status": "çelişkili", "value": None, "evidence_kind": None, "publishers": sorted(pubs),
                        "origins": sorted({r[3] for r in rows}), "sources": sorted({r[2] for r in rows}),
                        "spread_pct": _spread(values), "tolerance_pct": None, "notes": [],
                        "values": {r[1]: str(r[0]) for r in rows}})
    return out


def run(archive):
    import duckdb
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        for col in ("evidence_kind VARCHAR", "origins JSON", "tolerance_pct DOUBLE", "notes JSON"):
            db.execute("ALTER TABLE cross_verifications ADD COLUMN IF NOT EXISTS " + col)
        before = dict(db.execute("SELECT status, count(*) FROM cross_verifications GROUP BY status").fetchall())
        results = verify(collect(db))
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        db.execute("BEGIN")
        try:
            # Tablo her çalışmada hazineden yeniden hesaplanır: kural değişince eski sınıflar (ör. FAO–TÜİK'in
            # 'doğrulandı' sayılması) kalmaz.
            db.execute("DELETE FROM cross_verifications")
            for r in results:
                db.execute("INSERT OR REPLACE INTO cross_verifications (key, domain, metric, subject, region, period, unit, value, "
                           "status, publishers, sources, spread_pct, method, checked_at, evidence_kind, origins, tolerance_pct, notes) "
                           "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [r["key"], r["domain"], r["metric"], r["subject"], r["region"], r["period"], r["unit"], r["value"],
                            r["status"], json.dumps(r["publishers"]), json.dumps(r["sources"]), r["spread_pct"],
                            METHOD + (f" Bu kayıt: {r['evidence_kind']}; tolerans %{r['tolerance_pct']:g}." if r.get("evidence_kind") else ""),
                            now, r.get("evidence_kind"), json.dumps(r["origins"], ensure_ascii=False), r["tolerance_pct"],
                            json.dumps(r["notes"], ensure_ascii=False)])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        summary = {s: db.execute("SELECT count(*) FROM cross_verifications WHERE status = ?", [s]).fetchone()[0]
                   for s in ("doğrulandı", TRANSFER, "çelişkili")}
    print("CROSS_VERIFY " + json.dumps({"this_run": len(results), **summary, "önceki": before}, ensure_ascii=False))
    return summary


def preview(paths):
    """Hazineye yazmadan önizleme: gözlem dosyaları ({"observations": [...]}) arasında çapraz doğrulama sayısı."""
    from collections import Counter
    from pathlib import Path
    crops, facts = harvest_crops(), []  # gözlem dosyasında primary_source varsa köken odur
    for path in paths:
        if not Path(path).exists():
            continue
        for o in json.loads(Path(path).read_text(encoding="utf-8")).get("observations", []):
            unit, v = _norm(o.get("unit"), _num(o.get("value")))
            pub = publisher(o.get("source", ""))
            if v is None or not pub or not o.get("period"):
                continue
            facts.append((("indicator", o["metric"], o["subject"], _region(o.get("region")),
                           normalize_period(o["period"], o["subject"], crops), unit), v, pub, o["source"], o.get("primary_source")))
    out = verify(facts)
    counts = Counter(r["status"] for r in out)
    summary = {"facts": len(facts), **{k: counts.get(k, 0) for k in ("doğrulandı", TRANSFER, "çelişkili")},
               "aktarım_tutarlılığı": sum(r["status"] == TRANSFER for r in out),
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
