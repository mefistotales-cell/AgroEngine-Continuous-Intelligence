"""Kayıt tanımı (docs/KAYIT_TANIMI.md; editör kararı 9 Aralık 2026). Yapay zekâ kullanmaz, yayın yok, hazineye yazmaz.

Tekillik anahtarı: kaynak + il + ürün/tür + dönem + gösterge. Değer ve birim anahtarın parçası değildir.
Aynı anahtar ikinci kez gelirse mükerrerdir ve sayılmaz. Aynı anahtarda farklı değer varsa iki satır da saklanır,
"çelişkili" işaretlenir, tek kayıt sayılır ve çelişki raporda listelenir.

Bu modül tabloları değiştirmez; yalnızca okur. Tablo içinde değerlendirilir (aynı kayıt bir katmanda bir kez durur).
"""
import html
import json
import re
import unicodedata
from urllib.parse import parse_qsl, urlsplit

from app.comparison.gaps import publisher

# Yalnız ölçüm içeren tablolar kayıt tablosudur. Hesap sonuçları (AgroEngine hesabı, endeksli fiyat), kaynak adresleri ve
# değersiz satırlar kayıt sayılmaz (docs/KAYIT_TANIMI.md, bölüm 3).
CONFLICT_EXAMPLES = 20  # ölçüm raporunda en çok bu kadar çelişki örneği yazılır; tam liste denetim raporundadır
# Motor çıktısı ve editör kararı ölçüm değildir: bilgi kayıtlarından bu türler kayıt sayımına girmez.
NOT_RECORD_KINDS = {"source_reliability", "institutional_gap", "recommendation_outcome", "editor_correction"}
LIVESTOCK_SUBJECTS = {"milk", "dairy", "cattle", "poultry", "sheep", "goat", "egg", "broiler"}

# Bilim ve teknoloji künyesi: zorunlu alanlar. 'research' için atıf ayrıca aranır (bkz. citation_ok).
CITATION_FIELDS = {"research": ("title", "year"), "technology": ("name", "description", "countries", "stage")}

DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s\"'<>]+", re.IGNORECASE)
YEAR_RE = re.compile(r"^(19|20)\d\d$")
SEARCH_PARAMS = {"q", "query", "search", "s", "keyword", "keywords", "session", "sessionid", "sid", "token", "key", "page"}
SEARCH_PATHS = ("/search", "/arama", "/browse", "/rss", "/feed")


def lowtr(text):
    t = unicodedata.normalize("NFKC", html.unescape(str(text or ""))).replace("İ", "i").replace("I", "ı").lower()
    return " ".join(re.sub(r"[^\w.,%]+", " ", t).split())


def kaynak_of(src):
    """Kaynak kimliği: adres ise kayıtlı alan adı (alt alan adları aynı yayıncı), değilse normalize ad."""
    s = str(src or "").strip()
    if "://" in s and urlsplit(s).hostname:
        return publisher(s)
    return lowtr(s)


def anahtar(kaynak, il, urun, donem, gosterge):
    """Tekillik anahtarı: kaynak + il + ürün/tür + dönem + gösterge (hepsi normalize; il yazımı depodakiyle aynı)."""
    from app.cross_verify import REGION_ALIASES
    region = lowtr(il)  # önce Türkçe duyarlı küçük harf (ŞANLIURFA → şanlıurfa), sonra depodaki ülke takma adları
    return (kaynak_of(kaynak), REGION_ALIASES.get(region, region), lowtr(urun), lowtr(donem), lowtr(gosterge))


def value_key(v):
    """Değerin karşılaştırma biçimi (ondalık yazımı fark yaratmaz: 7623.5 = 7623.500000)."""
    from decimal import Decimal, InvalidOperation
    s = str(v if v is not None else "").strip()
    try:
        return format(Decimal(s).normalize(), "f")
    except (InvalidOperation, ValueError):
        return s


def has_value(v):
    return v is not None and str(v).strip() not in ("", "None", "nan")


# ------------------------------------------------------------------ bilim ve teknoloji künyesi

def stable_url(u):
    """Kararlı adres: https, kök olmayan yol, arama/liste sayfası değil, oturum ya da arama parametresi yok."""
    p = urlsplit(str(u or "").strip())
    if p.scheme != "https" or not p.hostname or p.path in ("", "/"):
        return False
    if any(p.path.lower().startswith(x) for x in SEARCH_PATHS):
        return False
    return not any(k.lower() in SEARCH_PARAMS for k, _ in parse_qsl(p.query))


def persistent_link(payload, sources):
    """Kalıcı bağlantı: DOI ya da kararlı adres. DOI varsa 'doi:10.…' döner, yoksa adres, yoksa None."""
    cands = [payload.get("doi"), *(sources or []), payload.get("url")]
    for c in cands:
        m = DOI_RE.search(str(c or ""))
        if m:
            return "doi:" + m.group(0).rstrip(".,;)").lower()
    return next((str(c).strip() for c in cands if stable_url(c)), None)


def citation_ok(kind, payload):
    """Tam künye: 'research' için başlık, yıl (dört hane) ve atıf (citation ya da yazar + yayın yeri);
    'technology' için ad, açıklama, ülkeler ve aşama. Eksik alan adlarını döndürür."""
    missing = []
    for f in CITATION_FIELDS.get(kind, ()):
        v = payload.get(f)
        if f == "year":
            if not YEAR_RE.match(str(v or "").strip()):
                missing.append("yıl")
        elif not (v if isinstance(v, (list, tuple, dict)) else has_value(v)):
            missing.append(f)
    if kind == "research":
        authors, venue = payload.get("authors"), payload.get("venue") or payload.get("journal")
        if not (has_value(payload.get("citation")) or (authors and has_value(venue))):
            missing.append("atıf")
    return missing


def kunye_durumu(kind, payload, sources):
    """(tam mı, eksik alan listesi). Eksik künye sayılmaz; 'eksik künye' olarak raporlanır."""
    missing = citation_ok(kind, payload)
    if not persistent_link(payload, sources):
        missing.append("kalıcı bağlantı")
    return (not missing), missing


# ------------------------------------------------------------------ kayıt satırları ve tekillik

def _load(v, default):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except ValueError:
            return default
    return v if v is not None else default


def _knowledge_key(kind, key, p, src, origin):
    link = next((u for u in src if str(u).startswith("http")), "") or origin
    il = p.get("region") or p.get("location") or p.get("country") or ", ".join(map(str, p.get("countries") or []))
    urun = ", ".join(map(str, p.get("subjects") or [])) or p.get("name") or ""
    ad = p.get("title") or p.get("name") or p.get("source") or p.get("target") or p.get("gap_id") or key
    return anahtar(link, il, urun, p.get("year") or p.get("period"), f"{kind}:{ad}"), urun


def _knowledge_rows(db):
    for kind, key, payload, sources, origin in db.execute(
            "SELECT kind, key, payload, sources, origin FROM (SELECT *, row_number() OVER (PARTITION BY kind, key "
            "ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries) WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true' ORDER BY kind, key").fetchall():
        if kind in NOT_RECORD_KINDS or origin == "system":
            continue
        k, urun = _knowledge_key(kind, key, _load(payload, {}), _load(sources, []), origin)
        # Bilgi kaydının (haber, yayın, teknoloji) sayısal değeri yoktur: aynı anahtar mükerrerdir, çelişki yalnız sayısal kayıtlarda aranır.
        yield k, "", urun


def _small_tables(db, names):
    """(tablo, satır üreteci): satır = (anahtar, değer biçimi, ürün). Değeri olmayan satır kayıt değildir."""
    if "knowledge_entries" in names:
        yield "knowledge_entries", _knowledge_rows(db)
    if "livestock_records" in names:
        yield "livestock_records", ((anahtar(s, il or ulke, kalem, donem, gosterge), value_key(v), kalem)
                                    for s, il, ulke, kalem, donem, gosterge, v in db.execute(
                                        "SELECT kaynak_url, il, ulke, kalem, donem, gosterge, deger FROM livestock_records "
                                        "WHERE olcum_turu IN (\'olcum\', \'dis_kurum\')").fetchall() if has_value(v))
    if "indicator_verifications" in names:
        yield "indicator_verifications", ((anahtar(s, r, sub, per, met), value_key(v), sub) for s, met, sub, r, per, v in db.execute(
            "SELECT source, metric, subject, region, period, value FROM indicator_verifications ORDER BY ALL").fetchall()
            if has_value(v))
    if "indicator_observations" in names:
        def obs():
            for (payload,) in db.execute("SELECT payload FROM indicator_observations ORDER BY identity").fetchall():
                p = _load(payload, {})
                if has_value(p.get("value")):
                    yield (anahtar(p.get("source"), p.get("region"), p.get("subject"), p.get("period"), p.get("metric")),
                           value_key(p.get("value")), p.get("subject"))
        yield "indicator_observations", obs()
    if "cost_observations" in names:
        yield "cost_observations", ((anahtar(s, r, prod, per, f"{item}|{label}"), value_key(v), prod) for s, r, prod, item, label, per, v in
                                    db.execute("SELECT source, region, product, item, label, period, value FROM cost_observations "
                                               "WHERE status NOT IN ('reddedildi', 'eski ayrıştırma') ORDER BY ALL").fetchall()
                                    if has_value(v))


def _sql_tables(db, names):
    """Büyük tablolar: anahtar SQL'de gruplanır. (tablo, ürün sütunu, gruplama sorgusu)."""
    if "regional_statistics" in names:  # ürün kimliği ürün kodudur ('product' adı birçok satırda boş)
        yield "regional_statistics", ("SELECT lower(source), lower(province), product_code, year, lower(metric) || '|' || lower(measure), "
                                      "count(*), count(DISTINCT value), lower(any_value(product)) FROM regional_statistics "
                                      "WHERE value IS NOT NULL AND trim(value) <> '' GROUP BY ALL")
    if "open_data_records" in names:
        yield "open_data_records", ("SELECT lower(source), lower(region), lower(subject), period, lower(measure), "
                                    "count(*), count(DISTINCT value), lower(any_value(subject)) FROM open_data_records "
                                    "WHERE value IS NOT NULL AND trim(value) <> '' GROUP BY ALL")


def summarize(db, names=None):
    """Kayıt tablolarında tekillik: satır, tekil kayıt, mükerrer, çelişkili anahtar ve Hayvancılık kaydı sayısı.

    mükerrer oranı = (satır − tekil kayıt) / satır; satırlar tablolara göre değerlendirilir, hepsi toplanır."""
    names = names if names is not None else {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    from app.official_tables import medas_view
    if "regional_statistics" not in names and medas_view(db):  # tablo kardeş tuik.duckdb'de (10 Aralık 2026)
        names = set(names) | {"regional_statistics"}
    by_table, conflicts = {}, []
    livestock = set()
    for table, rows in _small_tables(db, names):
        groups = {}
        for key, val, urun in rows:
            g = groups.setdefault(key, [0, set()])
            g[0] += 1
            g[1].add(val)
        n = sum(g[0] for g in groups.values())
        bad = {k: g for k, g in groups.items() if len(g[1]) > 1}
        by_table[table] = {"satır": n, "tekil": len(groups), "mükerrer": n - len(groups), "çelişkili anahtar": len(bad),
                           "oran": round(100 * (n - len(groups)) / n, 2) if n else 0.0}
        if table == "livestock_records":
            livestock.update(groups)
        elif table != "knowledge_entries":
            livestock.update(key for key in groups if key[2] in LIVESTOCK_SUBJECTS)
        conflicts += [{"tablo": table, "anahtar": list(k), "değerler": sorted(g[1])[:6], "satır": g[0]} for k, g in bad.items()]
    for table, sql in _sql_tables(db, names):
        rows = db.execute(sql).fetchall()
        n = sum(r[5] for r in rows)
        bad = [r for r in rows if r[6] > 1]
        by_table[table] = {"satır": n, "tekil": len(rows), "mükerrer": n - len(rows), "çelişkili anahtar": len(bad),
                           "oran": round(100 * (n - len(rows)) / n, 2) if n else 0.0}
        # ürün sütunu bazı tablolarda ürün kodudur; ortak sayaçta diğer tablolar gibi ürün adı kullanılır
        livestock.update(anahtar(r[0], r[1], r[7], r[3], r[4]) for r in rows if r[7] in LIVESTOCK_SUBJECTS)
        conflicts += [{"tablo": table, "anahtar": [str(x) for x in r[:5]], "değerler": [], "satır": r[5]} for r in bad]
    rows_total = sum(t["satır"] for t in by_table.values())
    dup = sum(t["mükerrer"] for t in by_table.values())
    return {"satır": rows_total, "tekil": rows_total - dup, "mükerrer": dup,
            "mükerrer_oranı": round(100 * dup / rows_total, 2) if rows_total else 0.0,
            "çelişkili_anahtar": len(conflicts), "çelişkiler": conflicts[:CONFLICT_EXAMPLES],
            "tablo_bazında": by_table, "hayvancılık_kaydı": len(livestock)}


def kunye_sayimi(db, names=None):
    """Bilimsel yayın ve teknoloji: yalnız kalıcı bağlantısı ve tam künyesi olan kayıt sayılır; kalanı 'eksik künye'."""
    names = names if names is not None else {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    out = {"research": {"sayılan": 0, "eksik künye": 0, "eksik nedenleri": {}},
           "technology": {"sayılan": 0, "eksik künye": 0, "eksik nedenleri": {}}}
    if "knowledge_entries" not in names:
        return out
    seen = set()
    for kind, key, payload, sources, origin in db.execute(
            "SELECT kind, key, payload, sources, origin FROM (SELECT *, row_number() OVER (PARTITION BY kind, key ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, "
            "digest) rn FROM knowledge_entries) WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true' AND kind IN ('research', 'technology') ORDER BY kind, key").fetchall():
        p, src = _load(payload, {}), _load(sources, [])
        k = (kind, *_knowledge_key(kind, key, p, src, origin)[0])
        if k in seen:
            continue  # aynı anahtarın tekrarı mükerrerdir, ne sayılır ne eksik künye yazılır
        seen.add(k)
        ok, missing = kunye_durumu(kind, p, src)
        o = out[kind]
        if ok:
            o["sayılan"] += 1
        else:
            o["eksik künye"] += 1
            for m in missing:
                o["eksik nedenleri"][m] = o["eksik nedenleri"].get(m, 0) + 1
    return out
