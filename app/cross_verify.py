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

Köken ve sınıflar (editör kararı, 8 Aralık 2026; aynı gün düzeltme: bağımsız köken uyuşmazsa çelişkili):
  - Her yayıncının verisinin asıl kaynağı (köken) config/source_provenance.json'dan okunur. FAO ve Eurostat gibi
    derleyiciler bir ülkenin verisini o ülkenin resmî istatistik kurumundan alır (Türkiye için TÜİK); TEPGE de
    Türkiye üretim/alan/verimde TÜİK'i kullanır (ihtiyatlı varsayılan). Gözlemde `primary_source` yazılıysa (ör. TEPGE
    tablosunun kaynak satırında TÜİK dışı kendi anketi) köken odur ve kayıtta not edilir.
  - **doğrulandı**: farklı KÖKENDEN en az iki değer tolerans içinde uyuşuyor (bağımsız kaynak uyumu).
  - **aktarım tutarlılığı**: farklı yayıncılar uyuşuyor, hepsi aynı köken (ör. FAO–TÜİK) ve grupta başka köken yok.
    Doğrulanmış sayısına GİRMEZ.
  - **çelişkili**: ya hiçbir yayıncı çifti uyuşmuyor ya da aynı kökenliler uyuşsa bile bağımsız bir köken (ör. USDA FAS)
    toleransın dışında. Neden (köken çifti, sapma, tolerans) kayda yazılır. Hiçbir değer doğru sayılmaz.
  - **karşılaştırılamaz (tanım farkı)**: USDA hasat edilen alan ile TÜİK ekilen alanı aynı miktar değildir. Hazinede
    o ürün/yıl için hasat alanı serisi yoksa kıyaslama yapılmaz; doğrulanmış ve çelişkili sayılmaz.
Verim: USDA verimi (hasat alanı başına) yalnız hasat alanı verimiyle kıyaslanır. FAOSTAT QCL element 5412
(yöntem metninde "hasat alanı") budur. Alan türü yazılmayan verim (TEPGE "üretim / alan") bu gruba girmez.
PSD satırında tahmin işareti yok (Month son güncelleme ayıdır); tahmin etiketi üretilmez.
Dış ticaret (app/ticaret_aynasi.py): Türkiye'nin bildirdiği ihracat (köken TÜİK) ile alıcının bildirdiği ithalat (köken alıcının
gümrüğü) aynı ülke kümesi, ürün ve yılda miktar olarak karşılaştırılır. Açık veri kaydının yalnız son okunan değeri alınır:
yayıncının düzelttiği eski sayı ne doğrulamaya ne çelişkiye girer.
Tolerans (config/cross_verify.json → tolerance_pct): varsayılan %1. Tahmin kurumu yayıncılarında (USDA: kendi
ataşe tahmini) karşılaştırmaya giren çiftin toleransı o kurumun toleransıdır (varsayılan %5, ürün bazında
değiştirilebilir); kullanılan tolerans her kayda yazılır. USDA PSD ve Eurostat kayıtları `open_data_records`
tablosundan okunur.

Kullanım (GitHub, server-sync; tek yazar): python -m app.cross_verify --archive memory-data/archive/research.duckdb
"""
from app import ticaret_aynasi
from app.consistency import open_archive_db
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
          "Aktarım tutarlılığı yalnız bütün yayıncılar aynı kökense (ör. FAO–TÜİK) ve grupta başka köken yoksa yazılır; "
          "doğrulanmış sayısına girmez. Bağımsız köken (ör. USDA FAS) toleransın dışındaysa kayıt çelişkilidir; "
          "aynı kökenlilerin kendi aralarında uyuşması bunu değiştirmez. Hasat alanı ile ekilen alan kıyaslanmaz.")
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
INCOMPARABLE = "karşılaştırılamaz (tanım farkı)"
HARVEST = "hasat"
SOWN = "ekilen"
# FAOSTAT QCL element 5412: verim = üretim / hasat alanı (hg/ha). Yöntem metni de bunu yazar.
HARVEST_YIELD_MARK = ("hasat alanı", "element=5412")
# Açık veri kayıtları (app/open_data.py → open_data_records): ölçü adı → (gösterge, birim yazımı tek biçime)
OPEN_MEASURES = {"Production": "crop_production", "Area Harvested": "crop_area", "Yield": "crop_yield",
                 "PR_HU_EU": "crop_production", "AR": "crop_area", "YI_HU_EU": "crop_yield"}
# Dış ticaret ölçüsü → (yayıncı, köken): Comtrade adresi iki tarafın bildirimini de taşır, yayıncı bildiren idaredir.
ALICI_GUMRUK, AB_GUMRUK = "alıcı ülke gümrükleri", "AB gümrükleri"
TRADE_MEASURES = {ticaret_aynasi.TR_BILDIRIM: ("un.org", "TÜİK"), ticaret_aynasi.ALICI_BILDIRIM: (ALICI_GUMRUK, ALICI_GUMRUK),
                  ticaret_aynasi.AB_BILDIRIM: (AB_GUMRUK, AB_GUMRUK)}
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


def yield_basis(text):
    """Hasat alanı verimi mi? Metin bunu söylemiyorsa boş: ekilen alan verimiyle aynı gruba konmaz, USDA ile de kıyaslanmaz."""
    blob = text or ""
    return HARVEST if any(mark in blob for mark in HARVEST_YIELD_MARK) else ""


def collect(db):
    """Hazinedeki sayısal kayıtlar: (grup anahtarı, değer, yayıncı, kaynak).

    Anahtarın son parçası alan türüdür (hasat / ekilen / boş). Hasat alanı ile ekilen alan aynı gruba girmez.
    """
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    facts = []
    crops = harvest_crops()

    def add(domain, metric, subject, region, period, unit, raw, source, primary=None, basis="", pub=None):
        v, pub = _num(raw), pub or publisher(source)
        if v is None or not pub or not unit or not period or str(period).startswith("belirtil"):
            return
        period = normalize_period(period, subject, crops)
        unit_n, v = _norm(unit, v)
        facts.append(((domain, str(metric), str(subject), _region(region), str(period), unit_n, basis), v, pub, source, primary))

    if "indicator_observations" in names:
        for (payload,) in db.execute("SELECT payload FROM indicator_observations").fetchall():
            p = json.loads(payload) if isinstance(payload, str) else payload
            metric = p.get("metric")
            basis = ""
            if metric == "crop_yield":
                basis = yield_basis(f"{p.get('method') or ''} {p.get('source_record') or ''}")
            elif metric == "sown_area":
                basis = SOWN
            elif metric == "harvested_area":
                basis = HARVEST
            add("indicator", metric, p.get("subject"), p.get("region"), p.get("period"), p.get("unit"), p.get("value"),
                p.get("source"), p.get("primary_source"), basis)
    if "open_data_records" in names:
        # USDA PSD (bağımsız tahmin) ve Eurostat (ulusal veriden derleme): alan, üretim, verim.
        # USDA Area Harvested ve Yield hasat alanına göredir. Eurostat AR / YI_HU_EU alan türü dosyada yazılmadığı
        # için hasat sayılmaz (USDA hasat alanıyla aynı gruba girmez).
        for subject, region, period, measure, value, unit, url in db.execute(
                "SELECT subject, region, period, measure, value, unit, source_url FROM open_data_records "
                "QUALIFY row_number() OVER (PARTITION BY source, series, region, period, measure ORDER BY first_seen DESC, value) = 1").fetchall():
            if measure in TRADE_MEASURES:
                pub, koken = TRADE_MEASURES[measure]
                add("trade", "export_quantity", subject, region, period, unit, value, url, koken, pub=pub)
            if measure in OPEN_MEASURES:
                basis = HARVEST if measure in ("Area Harvested", "Yield") else ""
                add("indicator", OPEN_MEASURES[measure], subject, region, period, unit, value, url, basis=basis)
    from app.official_tables import medas_view
    if medas_view(db):  # tablo kardeş tuik.duckdb'de (10 Aralık 2026)
        # TÜİK MEDAS 81 il tahıl hasat alanı ve hasat alanı verimi. Ekilen alan bu işleve girmez.
        from app.official_tables import national_harvest_observations
        medas_rows = [{"product": a, "product_code": b, "metric": c, "unit": d, "province": e, "year": f, "value": g}
                      for a, b, c, d, e, f, g in db.execute(
                          "SELECT product, product_code, metric, unit, province, year, value FROM regional_statistics "
                          "WHERE source = 'TÜİK MEDAS' AND metric IN ('harvested_area', 'crop_yield')").fetchall()]
        for obs in national_harvest_observations(medas_rows):
            add("indicator", obs["metric"], obs["subject"], obs["region"], obs["period"], obs["unit"], obs["value"],
                obs["source"], basis=HARVEST)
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


def _shown(value):
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _pair_note(left, right, subject, unit, tol):
    """Uyuşmayan çift: köken (yayıncı), iki değer, sapma, bu çifte uygulanan tolerans."""
    pair_tol = tolerance_for({left[1], right[1]}, subject, tol)
    spread = _spread([left[0], right[0]])
    note = (f"{left[3]} ({left[1]}) ile {right[3]} ({right[1]}) uyuşmuyor: {_shown(left[0])} ve {_shown(right[0])} {unit}, "
            f"sapma %{spread:.3f}, tolerans %{float(pair_tol):g}")
    return spread, float(pair_tol), note


def _widest_pair(rows, subject, unit, tol):
    best = None
    for i, left in enumerate(rows):
        for right in rows[i + 1:]:
            if left[1] == right[1]:
                continue
            spread, used, note = _pair_note(left, right, subject, unit, tol)
            if best is None or spread > best[0]:
                best = (spread, used, note)
    return best


def verify(facts, prov=None, tol=None):
    """Grup başına sınıf.

    doğrulandı: iki farklı köken tolerans içinde uyuşur.
    aktarım tutarlılığı: uyuşan yayıncıların hepsi aynı köken ve grupta başka köken yok.
    çelişkili: hiçbir çift uyuşmaz ya da aynı köken uyuşsa bile bağımsız köken toleransın dışındadır.
    """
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
        domain, metric, subject, region, period, unit = key[:6]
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
        record = {"key": "|".join(str(part) for part in key), "domain": domain, "metric": metric, "subject": subject,
                  "region": region, "period": period, "unit": unit}
        if best and len({r[3] for r in best[1]}) >= 2:
            agreeing, used = best[1], best[2]
            vals = [r[0] for r in agreeing]
            origins = sorted({r[3] for r in agreeing})
            notes = sorted({f"{r[1]}: köken kayıtta yazılı ({r[4]})" for r in agreeing if r[4]})
            out.append({**record, "status": "doğrulandı", "value": str(statistics.median(vals)),
                        "evidence_kind": INDEPENDENT, "publishers": sorted({r[1] for r in agreeing}), "origins": origins,
                        "sources": sorted({r[2] for r in agreeing}), "spread_pct": _spread(vals),
                        "tolerance_pct": float(used), "notes": notes})
            continue
        outside = []
        if best:
            kept = {r[3] for r in best[1]}
            outside = [r for r in rows if r[3] not in kept]
        if best and not outside:
            agreeing, used = best[1], best[2]
            vals = [r[0] for r in agreeing]
            notes = sorted({f"{r[1]}: köken kayıtta yazılı ({r[4]})" for r in agreeing if r[4]})
            out.append({**record, "status": TRANSFER, "value": str(statistics.median(vals)),
                        "evidence_kind": TRANSFER, "publishers": sorted({r[1] for r in agreeing}),
                        "origins": sorted({r[3] for r in agreeing}), "sources": sorted({r[2] for r in agreeing}),
                        "spread_pct": _spread(vals), "tolerance_pct": float(used), "notes": notes})
            continue
        # Bağımsız köken uyuşmuyorsa, aynı kökenlilerin kendi aralarında uyuşması aktarım sayılmaz.
        if best and outside:
            base = statistics.median([r[0] for r in best[1]])
            base_origin = sorted({r[3] for r in best[1]})[0]
            base_pub = sorted({r[1] for r in best[1]})[0]
            seed = (base, base_pub, "", base_origin, None)
            notes, spread, used = [], None, None
            seen = set()
            for row in outside:
                if row[3] in seen:
                    continue
                seen.add(row[3])
                med = statistics.median([r[0] for r in outside if r[3] == row[3]])
                pair = (med, row[1], row[2], row[3], row[4])
                sp, used_i, note = _pair_note(pair, seed, subject, unit, tol)
                notes.append(note)
                if spread is None or sp > spread:
                    spread, used = sp, used_i
            notes = sorted(notes)
        else:
            widest = _widest_pair(rows, subject, unit, tol)
            spread, used = (widest[0], widest[1]) if widest else (_spread([r[0] for r in rows]), None)
            notes = [widest[2]] if widest else []
        out.append({**record, "status": "çelişkili", "value": None, "evidence_kind": None, "publishers": sorted(pubs),
                    "origins": sorted({r[3] for r in rows}), "sources": sorted({r[2] for r in rows}),
                    "spread_pct": spread, "tolerance_pct": used, "notes": notes,
                    "values": {r[1]: str(r[0]) for r in rows}})
    return out


# Çelişki neden sınıfları (K-011, 11 Aralık 2026). Kural tabanlıdır; değer değiştirmez, hiçbir değeri doğru saymaz.
NEDEN_DONEM = "dönem kayması olası"
NEDEN_TURETILMIS = "türetilmiş (alan ya da üretim farkından)"
NEDEN_YONTEM = "yöntem farkı: bağımsız tahmin, sistematik yön"
NEDEN_DERLEYICI = "derleyici farkı (aynı köken)"
NEDEN_ACIKLANAMADI = "açıklanamadı"
NEDENLER = (NEDEN_DONEM, NEDEN_TURETILMIS, NEDEN_YONTEM, NEDEN_DERLEYICI, NEDEN_ACIKLANAMADI)
SISTEMATIK_ORAN = 0.8  # aynı ölçü-ürün-tahmin kurumunda çelişkili yılların en az bu kadarı aynı yönde
SISTEMATIK_EN_AZ = 5   # ve en az bu kadar yıl


def neden_sinifla(results, facts, prov=None, tol=None):
    """Çelişkili kayıtlara neden sınıfı yazar (`neden`, `neden_kanit`). Sıra: dönem kayması, türetilmiş verim,
    sistematik yöntem farkı, açıklanamadı. Aynı kökenli yayıncılar (ör. FAO–TÜİK) arasındaki çelişki derleyici farkıdır.

    Tahmin kurumu, toleransı yapılandırmada ayrı yazılan yayıncıdır (USDA). Dönem kayması: tahmin kurumunun P yılı
    değeri diğer kökenin P-1 ya da P+1 değeriyle tolerans içinde uyuşuyor, P ile uyuşmuyor. Türetilmiş: verim
    çelişkisi, aynı ürün ve yılda alan ya da üretim çelişkisi varken. Sistematik: aynı ölçü ve üründe tahmin kurumunun
    değeri yılların en az %80'inde aynı yönde (en az 5 yıl) ya da kayıt en az 5 ardışık yıllık aynı yönlü bir dizinin
    içinde (seri kırılması: ör. TÜİK çeltik alanı 2012'de sıçrar, USDA düz kalır). Değerler değişmez; sınıf açıklamadır, düzeltme değildir."""
    prov = prov or provenance()
    tol = tol or tolerances()
    estimators = set(tol.get("publishers") or {})
    seri = {}
    for fact in facts:
        key, v, pub = fact[:3]
        primary = fact[4] if len(fact) > 4 else None
        base = (key[0], key[1], key[2], key[3], key[5], key[6] if len(key) > 6 else "")
        seri.setdefault(base, {}).setdefault(key[4], []).append((v, pub, origin(pub, key[3], primary, prov)))
    for r in results:
        if r["status"] == "çelişkili" and r["domain"] == "trade":
            r["neden"], r["neden_kanit"] = NEDEN_ACIKLANAMADI, "iki gümrük bildirimi arasında fark; nedeni kayıtta yazmaz"
    cel = [r for r in results if r["status"] == "çelişkili" and r["domain"] != "trade"]
    parca = {}
    for r in cel:
        k = r["key"].split("|")
        r["_k"] = (k[0], k[1], k[2], k[3], k[4], k[5], k[6] if len(k) > 6 else "")
        parca.setdefault((r["subject"], r["region"], r["period"]), set()).add(r["metric"])

    def ayir(base, period):
        rows = seri.get(base, {}).get(period, [])
        est = [v for v, p, _ in rows if p in estimators]
        est_o = {o for v, p, o in rows if p in estimators}
        ref = [v for v, p, o in rows if p not in estimators and o not in est_o]
        return est, ref

    yon = {}
    for r in cel:
        k = r["_k"]
        base = (k[0], k[1], k[2], k[3], k[5], k[6])
        est, ref = ayir(base, k[4])
        if est and ref:
            r["_oran"] = float(statistics.median(est)) / float(statistics.median(ref))
            yon.setdefault((k[1], k[2], k[3]), []).append((k[4], r["_oran"] > 1))
    for r in cel:
        k = r["_k"]
        base = (k[0], k[1], k[2], k[3], k[5], k[6])
        oran = r.pop("_oran", None)
        r.pop("_k")
        if oran is None:
            r["neden"] = NEDEN_DERLEYICI if len(set(r.get("origins") or [])) < 2 else NEDEN_ACIKLANAMADI
            r["neden_kanit"] = "tahmin kurumu yok; yayıncılar: " + ", ".join(r.get("publishers") or [])
            continue
        est, _ = ayir(base, k[4])
        pair_tol = max((tolerance_for({p}, k[2], tol) for p in estimators), default=Decimal(str(tol["default"])))
        komsu = []
        try:
            for d in (-1, 1):
                _, ref2 = ayir(base, str(int(k[4]) + d))
                if ref2 and _agree(statistics.median(est), statistics.median(ref2), pair_tol):
                    komsu.append(str(int(k[4]) + d))
        except ValueError:
            pass
        diger = parca.get((r["subject"], r["region"], r["period"]), set()) & {"crop_area", "crop_production"}
        yillar = yon.get((k[1], k[2], k[3]), [])
        yonler = [s for _, s in yillar]
        cogun = max(yonler.count(True), yonler.count(False)) / len(yonler) if yonler else 0
        dizi = _kesintisiz_dizi(yillar, k[4])
        if komsu:
            r["neden"], r["neden_kanit"] = NEDEN_DONEM, f"tahmin kurumu değeri diğer kökenin {', '.join(komsu)} değeriyle tolerans içinde"
        elif r["metric"] == "crop_yield" and diger:
            r["neden"], r["neden_kanit"] = NEDEN_TURETILMIS, "aynı yılda çelişkili: " + ", ".join(sorted(diger))
        elif len(yonler) >= SISTEMATIK_EN_AZ and cogun >= SISTEMATIK_ORAN:
            r["neden"] = NEDEN_YONTEM
            r["neden_kanit"] = (f"tahmin/diğer oranı {oran:.3f}; {len(yonler)} çelişkili yılın %{cogun * 100:.0f}'i aynı yönde")
        elif dizi and len(dizi) >= SISTEMATIK_EN_AZ:
            r["neden"] = NEDEN_YONTEM
            r["neden_kanit"] = (f"tahmin/diğer oranı {oran:.3f}; {dizi[0]}–{dizi[-1]} arası {len(dizi)} kesintisiz yıl aynı yönde "
                                "(dönem içi sistematik; dizi dışındaki yıllar ayrı değerlendirilir)")
        else:
            r["neden"], r["neden_kanit"] = NEDEN_ACIKLANAMADI, f"tahmin/diğer oranı {oran:.3f}; sistematik yön yok"
    return results


def _kesintisiz_dizi(yillar, period):
    """period'u içeren, ardışık yıllardan ve aynı yönden oluşan çelişki dizisi (yıl listesi); yoksa []."""
    try:
        yon = {int(y): s for y, s in yillar}
        p = int(period)
    except ValueError:
        return []
    if p not in yon:
        return []
    bas = son = p
    while bas - 1 in yon and yon[bas - 1] == yon[p]:
        bas -= 1
    while son + 1 in yon and yon[son + 1] == yon[p]:
        son += 1
    return [str(y) for y in range(bas, son + 1)]


def incomparable_areas(facts, prov=None):
    """USDA hasat alanı var, aynı ürün/yıl/bölgede yalnız ekilen alan var, hasat alanı serisi yok.

    Ekilen alanla kıyaslanmaz. Tek yayıncılı (karşı taraf hiç yok) kayıt burada da üretilmez.
    """
    prov = prov or provenance()
    harvested, sown = {}, {}
    for fact in facts:
        key = fact[0]
        metric, subject, region, period = key[1], key[2], key[3], key[4]
        basis = key[6] if len(key) > 6 else ""
        slot = (subject, region, period)
        if metric in ("crop_area", "harvested_area") and basis == HARVEST:
            harvested.setdefault(slot, []).append(fact)
        elif metric == "sown_area" or basis == SOWN:
            sown.setdefault(slot, []).append(fact)
    out = []
    reason = ("USDA hasat edilen alan (Area Harvested). Bu ürün ve yılda hazinede hasat edilen alan serisi yok; "
              "karşı tarafta yalnız ekilen alan var. Ekilen alan ile hasat alanı aynı miktar değildir; "
              "kıyaslama yapılmadı, doğrulanmış sayılmaz. TÜİK SDMX gözlemlerinde bitkisel hasat alanı serisi yok.")
    for slot, rows in sorted(harvested.items()):
        pubs = {r[2] for r in rows}
        if len(pubs) >= 2 or "usda.gov" not in pubs or slot not in sown:
            continue
        usda = next(r for r in rows if r[2] == "usda.gov")
        key = usda[0]
        out.append({"key": "|".join(str(part) for part in key), "domain": key[0], "metric": key[1], "subject": key[2],
                    "region": key[3], "period": key[4], "unit": key[5], "status": INCOMPARABLE, "value": str(usda[1]),
                    "evidence_kind": None, "publishers": ["usda.gov"],
                    "origins": [origin("usda.gov", key[3], None, prov)], "sources": [usda[3]],
                    "spread_pct": None, "tolerance_pct": None, "notes": [reason]})
    return out


def run(archive):
    import duckdb
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        for col in ("evidence_kind VARCHAR", "origins JSON", "tolerance_pct DOUBLE", "notes JSON", "neden VARCHAR", "neden_kanit VARCHAR"):
            db.execute("ALTER TABLE cross_verifications ADD COLUMN IF NOT EXISTS " + col)
        before = dict(db.execute("SELECT status, count(*) FROM cross_verifications GROUP BY status").fetchall())
        facts = collect(db)
        results = neden_sinifla(verify(facts), facts) + incomparable_areas(facts)
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        db.execute("BEGIN")
        try:
            # Tablo her çalışmada hazineden yeniden hesaplanır: kural değişince eski sınıflar (ör. FAO–TÜİK'in
            # 'doğrulandı' sayılması) kalmaz.
            db.execute("DELETE FROM cross_verifications")
            for r in results:
                detail = ""
                if r.get("evidence_kind"):
                    detail = f" Bu kayıt: {r['evidence_kind']}; tolerans %{r['tolerance_pct']:g}."
                if r.get("notes"):
                    detail += " " + " ".join(r["notes"])
                db.execute("INSERT OR REPLACE INTO cross_verifications (key, domain, metric, subject, region, period, unit, value, "
                           "status, publishers, sources, spread_pct, method, checked_at, evidence_kind, origins, tolerance_pct, notes, neden, neden_kanit) "
                           "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           [r["key"], r["domain"], r["metric"], r["subject"], r["region"], r["period"], r["unit"], r["value"],
                            r["status"], json.dumps(r["publishers"]), json.dumps(r["sources"]), r["spread_pct"],
                            METHOD + detail, now, r.get("evidence_kind"), json.dumps(r["origins"], ensure_ascii=False),
                            r["tolerance_pct"], json.dumps(r["notes"], ensure_ascii=False), r.get("neden"), r.get("neden_kanit")])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        summary = {s: db.execute("SELECT count(*) FROM cross_verifications WHERE status = ?", [s]).fetchone()[0]
                   for s in ("doğrulandı", TRANSFER, "çelişkili", INCOMPARABLE)}
        nedenler = dict(db.execute("SELECT neden, count(*) FROM cross_verifications WHERE status = 'çelişkili' GROUP BY 1").fetchall())
    print("CROSS_VERIFY " + json.dumps({"this_run": len(results), **summary, "çelişki_nedenleri": nedenler, "önceki": before},
                                       ensure_ascii=False))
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
    summary = {"facts": len(facts), **{k: counts.get(k, 0) for k in ("doğrulandı", TRANSFER, "çelişkili", INCOMPARABLE)},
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
