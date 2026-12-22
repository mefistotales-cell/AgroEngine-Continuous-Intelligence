"""Kalıcı bilgi birikimi: araştırma her çalışmada sıfırdan başlamasın.

Bilgi türleri tek tabloda, sürümlü ve silinmeyen biçimde saklanır (aynı kayıt değişirse yeni sürüm
eklenir, eski sürüm korunur). Bilgi olmayan satır (kaynağın okunup okunmadığı, konu dışı haber, kanıtsız otomatik
taslak) buraya yazılmaz; önceden girmiş olanı app/hazine_temizligi.py temizler. Otomatik beslenenler: ölçülmüş Türkiye
eksikleri, kanıtlı öneriler, editör onayları, kaynağın ulusal verilerle tutarlılığı. Araştırmayla/elle girilenler (config/knowledge_entries.json): teknoloji, politika ve
destek, araştırma ve saha denemesi, üretim maliyeti, yatırım, editör düzeltmesi, öneri sonucu.
Kaynaksız kayıt kabul edilmez (yalnızca sistemin kendi ölçtüğü güvenilirlik ve editör kayıtları hariç).
Yayın yapmaz.
"""
from app import bulgu_kapisi, konu_kapisi
from app.consistency import open_archive_db
import argparse
import hashlib
import json
import re
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from app.comparison.gaps import publisher, valid_source

KINDS = {
    "technology": ("name", "description", "countries", "stage"),
    "policy": ("country", "instrument", "description", "period"),
    "research": ("title", "subjects", "finding", "location", "design"),
    "production_cost": ("subject", "region", "period", "value", "unit", "currency"),
    "investment": ("name", "country", "outcome", "lessons"),
    "institutional_gap": ("title", "type", "subjects"),
    "editor_correction": ("target", "change"),
    "recommendation_outcome": ("gap_id", "status"),
    "source_reliability": ("source", "observed"),
    "development": ("title", "region", "themes"),
    "feed_nutrient": ("title", "feed", "parameter", "value", "unit", "basis"),
    "gap_closure": ("gap_id", "status", "evidence_class", "verification"),
    "market_price": ("product", "market", "date", "unit", "price_class", "trade_status"),
    "discovery": ("title", "subjects", "finding", "evidence", "measures"),
    "verification": ("title", "finding", "verdict", "checks"),
    "synthesis": ("title", "subjects", "finding", "evidence", "measures", "advice"),
}
KIND_TR = {"technology": "teknoloji", "policy": "politika ve destek", "research": "araştırma / saha denemesi",
           "production_cost": "üretim maliyeti", "investment": "yatırım", "institutional_gap": "Türkiye eksiği",
           "editor_correction": "editör düzeltmesi", "recommendation_outcome": "öneri ve sonucu",
           "source_reliability": "kaynak güvenilirliği", "development": "gelişme (haber)",
           "feed_nutrient": "yem besin değeri", "gap_closure": "eksik kapanışı",
           "market_price": "borsa ve kurum fiyatı", "discovery": "sistemin kendi bulgusu (veriden)",
           "verification": "kendi bulgusunun doğrulaması", "synthesis": "yayınların karşılaştırması ve öneri"}
# Sistem ölçümü ve editör kaydı dış kaynak gerektirmez; diğer her şey kaynaklı olmalı.
SOURCE_OPTIONAL = {"source_reliability", "editor_correction", "recommendation_outcome"}
INVESTMENT_OUTCOMES = {"başarılı", "başarısız", "sürüyor", "belirsiz"}
OUTCOMES = {"öneri", "pilot planlandı", "pilot sürüyor", "başarılı", "başarısız", "uygulanmadı"}

DDL = ("CREATE TABLE IF NOT EXISTS knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, "
       "sources JSON, origin VARCHAR, recorded DATE, PRIMARY KEY(kind, key, digest))")


def entry(kind, key, payload, sources=(), origin="system"):
    """Doğrulanmış kayıt. Eksik alan, bilinmeyen tür ya da geçersiz kaynak hata verir."""
    if kind not in KINDS:
        raise ValueError(f"Bilinmeyen bilgi türü: {kind}")
    missing = [f for f in KINDS[kind] if payload.get(f) in (None, "", [])]
    if missing:
        raise ValueError(f"{kind} kaydında eksik alan: {', '.join(missing)}")
    sources = sorted(set(sources))
    if not sources and kind not in SOURCE_OPTIONAL:
        raise ValueError(f"{kind} kaydı kaynak gerektirir: {key}")
    if any(not valid_source(s) for s in sources):
        raise ValueError(f"Geçersiz kaynak: {key}")
    if kind == "investment" and payload["outcome"] not in INVESTMENT_OUTCOMES:
        raise ValueError("Yatırım sonucu: " + ", ".join(sorted(INVESTMENT_OUTCOMES)))
    if kind == "recommendation_outcome" and payload.get("outcome", "öneri") not in OUTCOMES:
        raise ValueError("Öneri sonucu: " + ", ".join(sorted(OUTCOMES)))
    if kind == "production_cost":
        float(str(payload["value"]).replace(",", "."))
    if kind == "gap_closure":
        _check_closure(payload)
    body = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256((body + json.dumps(sources)).encode()).hexdigest()[:20]
    return {"kind": kind, "key": str(key), "digest": digest, "payload": payload, "sources": sources, "origin": origin}


# Haber konusu ve ürününden kalıcı tema etiketleri (tarım ve hayvancılık).
TOPIC_THEMES = {"technology": "teknoloji", "machinery": "makine ve alet", "finance": "kredi ve finans",
                "inputs": "hammadde ve girdi", "feed": "hammadde ve girdi", "policy": "politika ve destek",
                "science": "bilim ve araştırma", "market": "piyasa", "trade": "dış ticaret", "economics": "tarım ekonomisi",
                "production": "üretim", "crops": "bitkisel üretim", "livestock": "hayvancılık", "consumption": "tüketim"}
PRODUCT_THEMES = {"hububat": {"wheat", "maize", "barley", "rice", "oats"},
                  "hayvancılık": {"cattle", "dairy", "sheep", "goat", "poultry", "honey"},
                  "endüstri bitkileri": {"cotton", "sunflower", "soy", "peanut", "sugar_beet"},
                  "meyve ve sebze": {"citrus", "tomato", "pepper", "watermelon", "potato", "olive", "grape", "banana", "avocado",
                                     "onion", "hazelnut", "apricot", "tea"},
                  "baklagiller": {"chickpea", "lentil", "dry_bean"}}


def from_intake(intake, comparison=None):
    """Her tarım/hayvancılık haberi kalıcı 'gelişme' kaydıdır: tema, ürün, bölge ve Türkiye karşılığı. Konu dışı ve içeriksiz
    başlık yazılmaz (app/konu_kapisi.py haber_disi); ham kaydı haber arşivinde (`intake_versions`) durur."""
    from app.category_map import classify_topic
    from app.comparison.match import products
    matched = {r.get("world_url"): bool(r.get("matches")) for r in (comparison or {}).get("matches", [])}
    out = []
    for c in intake.get("candidates", []):
        if not valid_source(c.get("url", "")) or not c.get("title"):
            continue
        subjects = sorted(products(c))
        if konu_kapisi.haber_disi(c["title"], konu_kapisi.kaynak(c.get("publisher")), bool(subjects)):
            continue
        topic = classify_topic(c.get("title"), c.get("summary", ""))
        themes = {TOPIC_THEMES.get(topic["topic"], topic["topic"])} if "publisher_fallback" not in topic["topic_reason"] else set()
        themes |= {name for name, keys in PRODUCT_THEMES.items() if keys & set(subjects)}
        payload = {"title": c["title"], "region": c.get("region") or "belirsiz", "themes": sorted(themes) or ["genel tarım"],
                   "subjects": subjects, "publisher": c.get("publisher"), "published": c.get("published"),
                   "category": c.get("suggested_category")}
        if c.get("region") != "Türkiye" and c.get("url") in matched:
            payload["turkey_counterpart"] = "var" if matched[c["url"]] else "bulunamadı"
        out.append(entry("development", c["url"], payload, [c["url"]], origin="intake"))
    return out


def from_gaps(report):
    """Ölçülmüş eksikler. 'practice_absent' (haber başlığının Türkiye'de eşi bulunamadı) ölçüm değildir, hafızaya yazılmaz;
    haberin kendisi 'development' kaydıdır."""
    out = []
    for g in report.get("gaps", []):
        if g.get("type") == "practice_absent":
            continue
        payload = {k: g.get(k) for k in ("title", "type", "subjects", "metric", "topic", "turkey_value", "world_value",
                                          "unit", "period", "comparison_world_region", "confidence", "status",
                                          "turkey_value_check", "independence", "agrovoc")}
        payload["subjects"] = payload["subjects"] or [g.get("topic") or g.get("metric") or "genel"]
        out.append(entry("institutional_gap", g["id"], payload, g.get("evidence", [])))
    return out


def from_science(report):
    """Bilimsel motorun eksiklere bağladığı hakemli yayınlar (Crossref doğrulamalı) kalıcı 'research' kaydı olur.
    Yalnızca künye: bulgu metni okunmadığı için bulgu yazılmaz, 'künye' olarak işaretlenir (kesin bilgi sayılmaz)."""
    out = []
    for g in report.get("gaps", []):
        for paper in g.get("scientific_evidence") or []:
            payload = {"title": paper.get("title"), "subjects": g.get("subjects") or [g.get("topic") or "genel"],
                       "finding": "künye: bulgu metni okunmadı; editör ya da tam metin incelemesi gerekir",
                       "location": "belirtilmedi", "design": "hakemli makale (Crossref doğrulandı)",
                       "doi": paper.get("doi"), "venue": paper.get("venue"), "year": paper.get("year"), "gap_id": g["id"],
                       "authors": list(paper.get("authors") or []),
                       "agrovoc": g.get("agrovoc") or [], "verification": "künye"}
            if payload["title"] and paper.get("url"):
                out.append(entry("research", f"doi:{paper.get('doi')}|{g['id']}", payload, [paper["url"]], origin="science"))
    return out


def from_cards(cards):
    """Öneri kartları. Kanıtı yetersiz kart ve başlık eşleştirmesinden türeyen kart hafızaya yazılmaz."""
    out = []
    for c in cards.get("cards", []):
        if c["status"] == "öneri için kanıt yetersiz" or c.get("gap_type") == "practice_absent":
            continue
        goal = (c.get("pilot") or {}).get("success_target")
        payload = {"gap_id": c["gap_id"], "status": c["status"], "outcome": "öneri", "title": c.get("gap_title"),
                   "what": c.get("what"), "who": c.get("who"),
                   "pilot_target": goal if isinstance(goal, dict) else None}
        out.append(entry("recommendation_outcome", c["gap_id"], payload, origin="system"))
    return out


def from_sources(gaps_report, day):
    """Kaynağın ulusal verilerle tutarlılığı. Kaynağın o gün okunup okunmadığı bilgi değildir; `server_source_status` ve
    `kaynak_ortam_basari` tablolarında tutulur."""
    out = []
    checks = {}
    for g in gaps_report.get("gaps", []) if gaps_report else []:
        for c in g.get("turkey_corroboration") or []:
            checks.setdefault(publisher(c["source"]), []).append(c.get("consistency"))
    for pub, results in checks.items():
        payload = {"source": pub, "observed": day, "consistency": {r: results.count(r) for r in sorted(set(results), key=str)}}
        out.append(entry("source_reliability", f"{pub}|tutarlılık|{day}", payload))
    return out


def from_reviewed(folder):
    """Editör onayları: reviewed-evidence içindeki onaylı alıntılar kalıcı editör kaydıdır."""
    out = []
    for f in sorted(Path(folder).glob("*.json")) if folder and Path(folder).is_dir() else []:
        d = json.loads(f.read_text())
        if d.get("review_status") == "reviewed":
            payload = {"target": f"reviewed-evidence/{f.name}", "change": "kaynak alıntıları editörce onaylandı",
                       "sources_checked": len(d.get("sources", []))}
            out.append(entry("editor_correction", f.stem, payload, [s["url"] for s in d.get("sources", [])], origin="editor"))
    return out


def from_citations(doc):
    """Bilim motorunun Crossref'ten tamamladığı künyeler (science-citations.json): aynı anahtarın yeni sürümü."""
    out = []
    for e in (doc or {}).get("entries", []):
        try:
            out.append(entry(e["kind"], e["key"], e["payload"], e.get("sources", []), e.get("origin", "science")))
        except (KeyError, ValueError, TypeError):
            continue  # tek bozuk tamamlama ötekileri ve bilgi adımını durdurmaz; eski sürüm olduğu gibi kalır
    return out


def revision(payload):
    """Bir kaydın üzerine kurulan yeni sürümün sırası: öncekinin `revision` değeri + 1 (yoksa 1).

    `recorded` gün tutar; aynı gün yazılan iki sürümden en sonuncusu bu sayaçla seçilir (ORDER BY recorded DESC,
    revision DESC NULLS LAST, digest). Sayacı olmayan eski kayıtlarda seçim değişmez."""
    try:
        return int((payload or {}).get("revision") or 0) + 1
    except (TypeError, ValueError):
        return 1


def merge_science(citations, fulltext):
    """Künye/erişim (science-citations.json) ile tam metin incelemesi (science-fulltext.json) aynı çalışmada aynı anahtarı
    taşırsa tek sürüm yazılır: inceleme sürümü künye sürümünün üzerine kurulduğu için o kalır."""
    merged = {e["key"]: e for e in (citations or {}).get("entries", []) if isinstance(e, dict) and "key" in e}
    merged.update({e["key"]: e for e in (fulltext or {}).get("entries", []) if isinstance(e, dict) and "key" in e})
    return {"entries": list(merged.values())}


def from_agtech():
    """Tarımsal teknoloji pilot kartları (app.agtech, datasets/agtech; kaynaklı, ağsız) ve Türkiye teknoloji eksikleri
    (app.agtech_turkiye, kayıtlı OpenAlex sayımından; 'institutional_gap'): her çalışmada hazineye; değişmeyen kart
    yeni sürüm üretmez (INSERT OR IGNORE). Kart üretilemezse bilgi adımı durmaz, teknoloji kaydı bu çalışmada eklenmez."""
    try:
        from app import agtech, agtech_turkiye
        return list(agtech.cards()) + agtech_turkiye.knowledge_entries()
    except Exception as e:  # veri dosyası bozuksa öteki kayıtlar yine yazılır
        print(f"::warning::Teknoloji kartları üretilemedi: {type(e).__name__}: {str(e)[:160]}")
        return []


KUNYE_BULGU = "künye: bulgu metni okunmadı; özet incelemesi bekliyor"
DOI_DESENI = re.compile(r"10\.\d{4,9}/[^\s|]+")


def doi_sade(metin):
    """Metindeki DOI'nin tek biçimi: küçük harf, adres öneki yok. DOI yoksa boş metin."""
    m = DOI_DESENI.search(str(metin or "").lower())
    return m.group(0) if m else ""


def hafizadaki_doiler(db_path):
    """Hazinedeki bütün araştırma sürümlerinin DOI'leri (geri çekilenler dahil: çekilen yayın yeniden girmez)."""
    if not Path(db_path).exists():
        return set()
    with open_archive_db(str(db_path)) as db:
        db.execute(DDL)
        rows = db.execute("SELECT DISTINCT payload->>'doi', key FROM knowledge_entries WHERE kind = 'research'").fetchall()
    return {d for satir in rows for d in map(doi_sade, satir) if d}


def from_agtech_kesfi(path, db_path, en_cok=100):
    """Günlük teknoloji taramasının (app.agtech_discovery) yayınları 'research' künyesi olur. Yalnız DOI'si olan, hazinede
    bulunmayan ve tarımsal konudaki yayın girer; çalışma başına en çok `en_cok`. Bulgu yazılmaz: metin okunmamıştır.
    Döner: (kayıtlar, sayım); giren + elenen = okunan."""
    from app.agtech_discovery import QUERIES
    veri = json.loads(Path(path).read_text(encoding="utf-8"))
    var, out = hafizadaki_doiler(db_path), []
    say = {"okunan": 0, "yeni": 0, "hafizada": 0, "konu_disi": 0, "eksik_alan": 0, "sinir_asan": 0}
    for r in veri.get("records") or []:
        say["okunan"] += 1
        doi, baslik = doi_sade(r.get("doi")), str(r.get("title") or "").strip()
        if not doi or not baslik:
            say["eksik_alan"] += 1
        elif doi in var:
            say["hafizada"] += 1
        elif not konu_kapisi.tarimsal(baslik, "", r.get("venue") or ""):
            say["konu_disi"] += 1
        elif len(out) >= en_cok:
            say["sinir_asan"] += 1
        else:
            var.add(doi)
            payload = {"title": baslik, "subjects": ["teknoloji"], "finding": KUNYE_BULGU, "location": "belirtilmedi",
                       "design": "bibliyografik kayıt (OpenAlex teknoloji taraması)", "doi": doi, "venue": r.get("venue"),
                       "year": int(str(r.get("publication_date") or "")[:4] or 0) or None, "verification": "künye",
                       "sorgular": [QUERIES[i - 1] for i in r.get("pilot_ids") or [] if 0 < i <= len(QUERIES)]}
            e = entry("research", f"agtech:{doi}", payload, [f"https://doi.org/{doi}"], origin="science")
            if konu_kapisi.konu_disi(e):
                say["konu_disi"] += 1
                continue
            out.append(e)
    say["yeni"] = len(out)
    return out, say


FEED_FILE = Path(__file__).resolve().parents[1] / "datasets" / "hayvancilik" / "yem_besin_degerleri.csv"


def from_feed(path=FEED_FILE):
    """Yem besin değerleri (datasets/hayvancilik/yem_besin_degerleri.csv; makale tablolarından birebir, kaynaklı): her satır
    ortak hazinede bir 'feed_nutrient' kaydıdır (aday; doğrulanmış sayılmaz). Değer, birim, temel (yaş/KM/OM), ölçüm ya da
    hesap, enerji sistemi ve lisans aynen taşınır; enerji sistemleri birbirine çevrilmez. Değişmeyen satır yeni sürüm üretmez;
    dosya okunamazsa bilgi adımı durmaz. Lisansı yeniden yayına izin vermeyen dış tablo değerleri bu dosyada yoktur."""
    import csv
    try:
        with open(path, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except (OSError, csv.Error) as e:
        print(f"::warning::Yem besin değerleri okunamadı: {type(e).__name__}")
        return []
    out = []
    for r in rows:
        try:
            title = " | ".join(x for x in (r["yem_adi"], r.get("cesit_islem"), f'{r["parametre"]} ({r["birim"]}, temel {r["temel"]})',
                                           r.get("enerji_sistemi"), r.get("yer"), r.get("donem"), r.get("sayfa_tablo")) if x)
            payload = {"title": title, "feed": r["yem_adi"], "feed_class": r.get("yem_sinifi"), "variety": r.get("cesit_islem") or None,
                       "parameter": r["parametre"], "value": r["ortalama"], "unit": r["birim"], "basis": r["temel"],
                       "sd": r.get("std") or None, "se": r.get("standart_hata") or None, "min": r.get("min") or None,
                       "max": r.get("maks") or None, "n": r.get("n") or None, "measurement": r.get("olcum_turu"),
                       "method": r.get("yontem") or None, "energy_system": r.get("enerji_sistemi") or None,
                       "animal": r.get("hayvan_baglami") or None, "country": r.get("ulke") or None, "region": r.get("il") or r.get("yer"),
                       "period": r.get("donem"), "citation": r.get("kaynak_kunye"), "doi": r.get("doi") or None,
                       "page_table": r.get("sayfa_tablo"), "license": r.get("lisans"), "basis_note": r.get("temel_notu") or None,
                       "subjects": ["yem"], "record_id": r["kayit_id"]}
            sources = [r["url"]] + ([f'https://doi.org/{r["doi"]}'] if r.get("doi") else [])
            out.append(entry("feed_nutrient", r["kayit_id"], payload, sources, origin="curated"))
        except (KeyError, ValueError, TypeError):
            continue  # tek bozuk satır ötekileri durdurmaz
    return out


FIELD_TRIAL_FILE = Path(__file__).resolve().parents[1] / "datasets" / "agtech" / "saha_denemeleri.csv"


def from_field_trials(path=FIELD_TRIAL_FILE):
    """Türkiye saha denemeleri (datasets/agtech/saha_denemeleri.csv; hakemli makaleye karşı satır satır denetlendi): kaynakta
    yazan en az bir sonucu olan her deneme ortak hazinede bir 'research' kaydıdır (aday; doğrulanmış sayılmaz). Kontrol ve
    deneme sonucu, birim ve denetim notu aynen taşınır; makalede bulunamadığı için silinen değer boş kalır, yeniden yazılmaz.
    Sonucu kalmayan deneme kayıt üretmez. Değişmeyen satır yeni sürüm üretmez; dosya okunamazsa bilgi adımı durmaz."""
    import csv
    try:
        with open(path, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except (OSError, csv.Error) as e:
        print(f"::warning::Saha denemeleri okunamadı: {type(e).__name__}")
        return []
    out = []
    for r in rows:
        try:
            kontrol, deneme = r["kontrol_sonucu"].strip(), r["deneme_sonucu"].strip()
            if not (kontrol or deneme) or not r["kaynak_url"].strip():
                continue
            parca = [f'kontrol ({r["kontrol_grubu"]}) {kontrol}' if kontrol else f'kontrol ({r["kontrol_grubu"]}) kaynakta yok',
                     f'deneme ({r["deneme_grubu"]}) {deneme}' if deneme else f'deneme ({r["deneme_grubu"]}) kaynakta yok']
            finding = f'{r["olcut"]} ({r["birim"]}): ' + "; ".join(parca) + (f'. {r["belirsizlik"]}' if r.get("belirsizlik") else "")
            location = ", ".join(x for x in (r.get("ilce"), r["il"], "Türkiye") if x)
            payload = {"title": f'Saha denemesi {r["deneme_id"]}: {r["urun"]}, {r["deneme_grubu"]} / {r["kontrol_grubu"]}',
                       "subjects": ["teknoloji", "saha denemesi"], "finding": finding, "location": location,
                       "design": r["orneklem"], "year": r["yil"], "crop": r["urun"], "technology_id": r.get("teknoloji_id") or None,
                       "metric": r["olcut"], "unit": r["birim"], "control": kontrol or None, "treatment": deneme or None,
                       "area_da": r.get("alan_da") or None, "license": r.get("lisans") or None,
                       "verification": r.get("dogrulama") or None, "audit_note": r.get("agroengine_denetimi") or None,
                       "record_id": r["deneme_id"]}
            out.append(entry("research", f'saha-denemesi:{r["deneme_id"]}', payload, [r["kaynak_url"].strip()], origin="curated"))
        except (KeyError, ValueError, TypeError):
            continue  # tek bozuk satır ötekileri durdurmaz
    return out


def from_feedback(doc):
    """Taslak issue'larındaki editör kararları (app.comparison.editor_feedback çıktısı)."""
    if not doc:
        return []
    from app.comparison.editor_feedback import entries as feedback_entries
    return feedback_entries(doc.get("feedback", []))


def from_curated(path):
    """config/knowledge_entries.json: araştırmayla ya da editörce girilen, kaynaklı kayıtlar."""
    p = Path(path) if path else None
    if not p or not p.exists():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    return [entry(e["kind"], e["key"], e["payload"], e.get("sources", []), e.get("origin", "curated")) for e in data["entries"]]


def store(db_path, entries, day):
    import duckdb
    with open_archive_db(str(db_path)) as db:
        db.execute(DDL)
        before = db.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0]
        db.execute("BEGIN TRANSACTION")
        try:
            # Toplu yazım: binlerce kayıt tek tek yazılınca bir dakikayı buluyordu. Aynı kimlikte ilk kayıt kalır.
            tekil = {}
            for e in entries:
                tekil.setdefault((e["kind"], e["key"], e["digest"]), e)
            if tekil:
                satir = [(*k, json.dumps(e["payload"], ensure_ascii=False), json.dumps(e["sources"]), e["origin"])
                         for k, e in tekil.items()]
                # Satırlar tek JSON metni olarak verilir: liste verilirse DuckDB her öğe için kurulu olmayan pandas'ı arar.
                db.execute("INSERT OR IGNORE INTO knowledge_entries SELECT s[1], s[2], s[3], s[4]::JSON, s[5]::JSON, s[6], ?::DATE "
                           "FROM (SELECT unnest(from_json(?::JSON, '[[\"VARCHAR\"]]')) AS s)",
                           [day, json.dumps(satir, ensure_ascii=False)])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        rows = db.execute("SELECT kind, count(*), count(DISTINCT key) FROM knowledge_entries GROUP BY kind ORDER BY kind").fetchall()
        total = sum(r[1] for r in rows)
    return {"added_versions": total - before, "total_versions": total,
            "by_kind": {KIND_TR[k]: {"versions": n, "subjects": keys} for k, n, keys in rows}, "publish_enabled": False}


GERI_CEKME_FILE = Path(__file__).resolve().parents[1] / "config" / "hazine_geri_cekme.json"


def geri_cekilenler(path=GERI_CEKME_FILE):
    """Editör kararıyla geri çekilen kayıtlar: {(kind, key): karar}. Kayıt silinmez; geri çekme bir sürümdür."""
    path = Path(path)
    if not path.exists():
        return {}
    return {(r["kind"], r["key"]): r for r in json.loads(path.read_text())["kayitlar"]}


def from_withdrawals(db_path, path=GERI_CEKME_FILE):
    """Geri çekilen her kayıt için yeni sürüm: önceki içerik korunur, `geri_cekildi` işaretlenir, konu boşaltılır.

    Kaynak (origin) değişmez; böylece yalnız kendi kaynağının son sürümüne bakan okuyucular da geri çekmeyi görür.
    Hazinede olmayan ya da zaten geri çekilmiş kayıt için sürüm yazılmaz. Eski sürümler tabloda kalır.
    """
    kararlar = geri_cekilenler(path)
    if not kararlar:
        return []
    mevcut = {(e["kind"], e["key"]): e for e in latest(db_path, include_withdrawn=True)}
    out = []
    for (kind, key), karar in sorted(kararlar.items()):
        e = mevcut.get((kind, key))
        if not e or e["payload"].get("geri_cekildi"):
            continue
        out.append(geri_cekme_surumu(e, karar["neden"], karar["kanit"], karar["karar"]))
    return out


def geri_cekme_surumu(e, neden, kanit, karar):
    """Kaydın "geri çekildi" sürümü: içerik korunur, okuyucular görmez."""
    return entry(e["kind"], e["key"], {**e["payload"], "geri_cekildi": True, "subjects": ["geri_cekildi"], "verification": "geri_cekildi",
                                       "revision": int(e["payload"].get("revision") or 0) + 1,
                                       "geri_cekme": {"neden": neden, "kanit": kanit, "karar": karar}}, e["sources"], origin=e["origin"])


# Her kaydın son sürümü, geri çekilmişler hariç (sütun sırası tablonunki). `latest` ile aynı sıra: gün, revizyon, özet.
SON_SURUM = ("SELECT * EXCLUDE (sira) FROM (SELECT *, row_number() OVER (PARTITION BY kind, key ORDER BY recorded DESC, "
             "TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) AS sira FROM knowledge_entries) "
             "WHERE sira = 1 AND coalesce(json_extract_string(payload, '$.geri_cekildi'), 'false') <> 'true'")


def latest(db_path, kinds=None, include_withdrawn=False):
    """Her kaydın en son sürümü (geçmiş sürümler tabloda kalır). Geri çekilen kayıt varsayılan olarak dönmez."""
    import duckdb
    if not Path(db_path).exists():
        return []
    with open_archive_db(str(db_path), read_only=True) as db:
        if "knowledge_entries" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        rows = db.execute("SELECT kind, key, payload, sources, origin, recorded, "
                          "row_number() OVER (PARTITION BY kind, key ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) AS rn "
                          "FROM knowledge_entries").fetchall()
    out = [{"kind": k, "key": key, "payload": json.loads(p), "sources": json.loads(s), "origin": o, "recorded": str(r)}
           for k, key, p, s, o, r, rn in rows if rn == 1]
    return [e for e in out if (not kinds or e["kind"] in kinds) and (include_withdrawn or not e["payload"].get("geri_cekildi"))]


# V7 §9 gözden geçirme aralığı (gün). Editöryal varsayılandır, ölçüm değildir: fiyat hızlı, yapısal bilgi yavaş eskir.
# Listede olmayan tür için VARSAYILAN_GOZDEN_GECIRME kullanılır.
GOZDEN_GECIRME_GUN = {"market_price": 30, "production_cost": 365, "policy": 180, "development": 90,
                      "source_reliability": 30, "gap_closure": 180, "institutional_gap": 180,
                      "recommendation_outcome": 180, "investment": 365, "technology": 365,
                      "research": 730, "feed_nutrient": 730, "editor_correction": 365}
VARSAYILAN_GOZDEN_GECIRME = 365


def surumler(db_path, kinds=None, key=None, include_withdrawn=True):
    """V7 §9 sürüm görünümü, mevcut `knowledge_entries` tablosundan türetilir (şema değişmez, geriye uyumlu).

    knowledge_id = tür:anahtar; version_id = content_hash = içerik özeti (digest); version 1'den artar;
    previous_version_id önceki sürümün özeti; valid_from kaydın ilk yazıldığı gün; valid_until sonraki sürümün
    yazıldığı gün (güncel sürümde boş); next_review_at yalnız güncel sürümde, valid_from + tür aralığı.
    confidence_score yalnız kayıt kendi taşıyorsa doldurulur; uydurulmaz. Aynı içerik yeni sürüm açmaz (aynı özet).
    Sıra `latest` ile aynıdır: gün, revizyon, özet.
    """
    import duckdb
    if not Path(db_path).exists():
        return []
    with open_archive_db(str(db_path), read_only=True) as db:
        if "knowledge_entries" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        rows = db.execute("SELECT kind, key, digest, payload, sources, origin, recorded, "
                          "row_number() OVER (PARTITION BY kind, key ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) AS rn, "
                          "count(*) OVER (PARTITION BY kind, key) AS n FROM knowledge_entries").fetchall()
    gruplar = {}
    for k, kk, dg, p, src, o, rec, rn, n in rows:
        if (kinds and k not in kinds) or (key is not None and kk != key):
            continue
        gruplar.setdefault((k, kk), []).append((n - rn + 1, dg, json.loads(p), json.loads(src), o, rec))
    out = []
    for (k, kk), vs in sorted(gruplar.items()):
        vs.sort(key=lambda v: v[0])
        for i, (ver, dg, p, src, o, rec) in enumerate(vs):
            guncel = i == len(vs) - 1
            if guncel and p.get("geri_cekildi") and not include_withdrawn:
                continue
            gun = GOZDEN_GECIRME_GUN.get(k, VARSAYILAN_GOZDEN_GECIRME)
            out.append({"knowledge_id": f"{k}:{kk}", "kind": k, "key": kk, "version": ver, "version_id": dg,
                        "content_hash": dg, "previous_version_id": vs[i - 1][1] if i else None,
                        "valid_from": str(rec), "valid_until": None if guncel else str(vs[i + 1][5]),
                        "status": "geri_cekildi" if p.get("geri_cekildi") else "gecerli" if guncel else "yerine_gecildi",
                        "next_review_at": str(rec + timedelta(days=gun)) if guncel else None,
                        "confidence_score": p.get("confidence_score"),
                        "verification": p.get("verification") or p.get("evidence_class"),
                        "sources": src, "origin": o})
    return out


def gozden_gecirilecekler(db_path, day):
    """`next_review_at` günü gelmiş ya da geçmiş güncel sürümler (geri çekilenler hariç)."""
    gun = str(day)
    return [v for v in surumler(db_path, include_withdrawn=False)
            if v["next_review_at"] and v["next_review_at"] <= gun]


def context(entries, subjects, publishers=(), limit=12):
    """Bir eksik için geçmiş bilgi: aynı ürünle ilgili kayıtlar ve kanıt kaynaklarının güvenilirlik geçmişi."""
    subjects = set(subjects or [])

    def about(e):
        p = e["payload"]
        values = set(p.get("subjects") or []) | {p.get("subject")} | set(p.get("crops") or [])
        return bool(subjects & values)

    related = [e for e in entries if e["kind"] in ("technology", "policy", "research", "production_cost", "investment",
                                                   "recommendation_outcome", "editor_correction", "development") and about(e)]
    related.sort(key=lambda e: e["recorded"], reverse=True)
    reliability = {}
    for e in entries:
        if e["kind"] == "source_reliability" and e["payload"]["source"] in publishers:
            r = reliability.setdefault(e["payload"]["source"], {})
            for status, n in (e["payload"].get("consistency") or {}).items():
                r[status] = r.get(status, 0) + n
    return {"related": [{"kind": KIND_TR[e["kind"]], "summary": e["payload"], "sources": e["sources"]} for e in related[:limit]],
            "source_track_record": reliability,
            "rule": "Arka plan bilgisidir; buradaki sayıları yalnızca kaynağıyla ve brief.facts ile çelişmiyorsa kullan."}


# --- Merkezi eksik envanteri (config/bilgi_hazinesi_eksikleri.json) ve kapanış kayıtları ---------------------------
# Envanter editörün başlangıç listesidir; motorlar onu değiştirmez. Bir eksik ilerlediğinde motor çıktı klasörüne
# `gap-closures.json` yazar; kayıt yalnız bu modülün `store` adımıyla (tek yazar) `gap_closure` türünde, sürümlü ve
# silinmeden hazineye girer. Güncel durum = envanter + her eksiğin en son kapanış kaydı.
INVENTORY_FILE = Path(__file__).resolve().parents[1] / "config" / "bilgi_hazinesi_eksikleri.json"
CLOSURE_STATUS = ("devam_ediyor", "kismi", "kapandi")
VERIFY_RESULTS = ("dogrulandi", "otomatik_kontrol_gecti", "dogrulanamadi")
PRIORITY = ("P0", "P1", "P2", "P3")
# Tanımlı eksiklerin (ör. pat-01, ces-01) ek alanları: kuyruk görevine tanım ve kapanış ölçütü olarak taşınır.
TANIM_ALANLARI = ("tanim", "gundem_alani", "beklenen_veri", "kapanis_olcutu", "kuyruk_konusu", "program", "erisim", "erisim_notu")


def _check_closure(p):
    """Kapanış kuralları. 'kapandi' ancak bir insanın (editör/uzman) doğrulamasıyla; motorun kendi denetimi en çok 'kismi'.
    Pilot tasarımı ya da yalnız başlık/DOI kapanış sayılmaz: kanıt bağlantısı ve doğrulama yöntemi zorunludur."""
    if p["status"] not in CLOSURE_STATUS:
        raise ValueError("Kapanış durumu: " + ", ".join(CLOSURE_STATUS))
    v = p["verification"]
    if not isinstance(v, dict) or v.get("result") not in VERIFY_RESULTS or not v.get("method"):
        raise ValueError("Doğrulama: {result: " + "/".join(VERIFY_RESULTS) + ", method: ...} gerekir")
    if p["status"] == "kapandi":
        who = str(v.get("by", "")).strip().lower()
        if v["result"] != "dogrulandi" or not who or who.startswith(("ai", "claude", "sistem", "system", "otomatik")):
            raise ValueError("'kapandi' yalnız editör ya da uzman doğrulamasıyla (verification.by) yazılır")


def inventory(path=INVENTORY_FILE):
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _gaps(inv):
    order = {h: (PRIORITY.index(pr), i) for pr, hs in inv["oncelik_sirasi"].items() for i, h in enumerate(hs)}
    out = [{**e, "hazine": h["id"], "oncelik": h["oncelik"]} for h in inv["hazineler"] for e in h["eksikler"]]
    return sorted(out, key=lambda e: (order[e["hazine"]], e["id"]))


def from_closures(doc, inv=None):
    """Motorların `gap-closures.json` çıktısı → (geçerli kayıtlar, reddedilenler). Reddedilen kayıt çalışmayı durdurmaz."""
    inv = inv or inventory()
    if not doc or not inv:
        return [], []
    gaps = {g["id"]: g for g in _gaps(inv)}
    ok, rejected = [], []
    for c in doc.get("closures", []):
        g = gaps.get(c.get("gap_id"))
        try:
            if not g:
                raise ValueError("envanterde böyle bir eksik yok")
            if c.get("evidence_class") not in (g["gereken_kanit_sinifi"], "karma") and g["gereken_kanit_sinifi"] != "karma" \
                    and c.get("status") == "kapandi":
                raise ValueError(f"kanıt sınıfı {c.get('evidence_class')}; eksik {g['gereken_kanit_sinifi']} istiyor")
            human = (c.get("verification") or {}).get("result") == "dogrulandi"
            if c.get("status") == "kismi" and not human and g["durum"] != "kismi":
                raise ValueError("'kismi'ye yükseltme konu uygunluğu için insan denetimi ister")
            payload = {k: c[k] for k in ("gap_id", "status", "evidence_class", "verification") if k in c}
            payload.update({k: c[k] for k in ("summary", "evidence_level", "engine", "revision") if k in c})
            ok.append(entry("gap_closure", c["gap_id"], payload, c.get("sources", []), c.get("engine", "engine")))
        except (ValueError, KeyError, TypeError) as err:
            rejected.append({"gap_id": c.get("gap_id"), "neden": str(err)})
    return ok, rejected


def queue(inv=None, closures=None):
    """Açık eksikler, öncelik sırasıyla (P0 → P3, hazine sırası, kimlik). Motorlar işe buradan başlar."""
    inv = inv or inventory()
    last = {c["key"]: c["payload"] for c in closures or []}
    out = []
    for g in _gaps(inv):
        status = last.get(g["id"], {}).get("status", g["durum"])
        if status != "kapandi":
            out.append({k: g[k] for k in ("id", "hazine", "oncelik", "konu", "gereken_kanit_sinifi", "aday_kaynaklar",
                                          "sonraki_adim")} | {"durum": status}
                       | {k: g[k] for k in TANIM_ALANLARI if k in g})
    return out


def research_requests(inv=None, closures=None):
    """Açık eksiklerden, envanterde `arama` tanımı olanlar için mevcut bilim motorunun (science_fulltext seed) talep
    listesi; öncelik sırasıyla. Sorgusu olmayan eksik talep üretmez, listede `sorgusuz` olarak görünür."""
    inv = inv or inventory()
    arama = {e["id"]: e.get("arama") for h in inv["hazineler"] for e in h["eksikler"]}
    req, none = [], []
    for g in queue(inv, closures):
        a = arama.get(g["id"])
        if not a:
            none.append(g["id"])
            continue
        req.append({"gap_id": g["id"], "query": a["sorgu"], "subjects": a["konu"], "affiliation": a["adres"] or None,
                    "from_year": a["baslangic_yili"], "why": f"{g['oncelik']} {g['hazine']}: {g['konu'][:120]}"})
    return {"requests": req, "sorgusuz": none}


ENGINE_CHECK = "Europe PMC açık erişim tam metin (CC lisansı); bölüm, tasarım, örneklem ve sonuç denetimi (science_fulltext)"


GAP_RESEARCH_FILE = Path(__file__).resolve().parents[1] / "datasets" / "bilim" / "eksik_arastirma.json"
GAP_SCREEN_FILE = Path(__file__).resolve().parents[1] / "datasets" / "bilim" / "eksik_arastirma_on_eleme.csv"
SCREEN_DECISIONS = {"uygun", "kismen", "uygun_degil"}


def research_screen(path=GAP_SCREEN_FILE):
    """Konu uygunluğu ön elemesi: {(eksik, doi): karar}. Editör kararı (editor_karari) varsa ön elemenin önüne geçer.
    Ön eleme yapay zekâ başlık/dergi okumasıdır, kanıt değildir; yalnız konu dışı çalışmanın eksiği ilerletmesini engeller."""
    import csv
    try:
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except (OSError, csv.Error):
        return {}
    out = {}
    for r in rows:
        karar = (r.get("editor_karari") or "").strip() or (r.get("on_eleme") or "").strip()
        if karar in SCREEN_DECISIONS:
            out[(r["gap_id"], r["doi"].lower())] = karar
    return out


def from_gap_research(path=GAP_RESEARCH_FILE):
    """Eksik envanteri araştırma turlarının kalıcı kayıtları (datasets/bilim/eksik_arastirma.json; science_fulltext çıktısı,
    NC/ND lisanslı çalışmalarda alıntılar çıkarılmış). Değişmeyen kayıt yeni sürüm üretmez."""
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return from_citations(doc)


def closures_from_research(entries, inv=None, min_level="B2", screen=None):
    """İncelenmiş bilim kayıtları (`doi:…|<eksik>` anahtarlı) → motorun ilerleme kayıtları. Ölçüt: tam metni incelenmiş,
    en az B2 düzeyinde, Türkiye adresli çalışma. Yalnız künyesi olan (B1) kayıt sayılmaz.
    Motor konu uygunluğunu yargılamaz (10 Aralık denemesi: mikotoksin sorgusu ölçüm yöntemi makaleleri getirdi). Bu yüzden
    durumu yükseltmez: 'baslanmadi' eksik 'devam_ediyor' olur, diğerleri envanterdeki durumunda kalır. 'kismi' ve
    'kapandi' editör ya da uzmanın konu uygunluğu ve kanıt denetiminden sonra yazılır."""
    inv = inv or inventory()
    base = {e["id"]: e["durum"] for h in inv["hazineler"] for e in h["eksikler"]}
    ids = set(base)
    rank = {"B0": 0, "B1": 1, "B2": 2, "B3": 3, "B4": 4, "B5": 5, "B6": 6}
    by_gap = {}
    for e in entries:
        gid = str(e.get("key", "")).rsplit("|", 1)[-1]
        p = e.get("payload") or {}
        if screen is not None and screen.get((gid, str(p.get("doi") or "").lower())) == "uygun_degil":
            continue  # konu dışı (ön eleme ya da editör): eksiği ilerletmez
        if gid in ids and rank.get(p.get("science_level"), 0) >= rank[min_level]:
            by_gap.setdefault(gid, []).append(e)
    out = []
    for gid, es in sorted(by_gap.items()):
        levels = {}
        for e in es:
            levels[e["payload"]["science_level"]] = levels.get(e["payload"]["science_level"], 0) + 1
        status = "devam_ediyor" if base[gid] == "baslanmadi" else base[gid]
        if screen is not None:
            kararlar = [screen.get((gid, str(e["payload"].get("doi") or "").lower()), "elenmedi") for e in es]
            note = " Konu ön elemesi: " + ", ".join(f"{k} {kararlar.count(k)}" for k in sorted(set(kararlar))) + "."
        else:
            note = ""
        out.append({"gap_id": gid, "status": status, "evidence_class": "bilimsel_deney", "engine": "science_fulltext",
                    "evidence_level": levels, "revision": len(es),
                    "summary": f"{len(es)} Türkiye adresli açık erişim çalışmanın tam metni incelendi (" +
                               ", ".join(f"{k}: {v}" for k, v in sorted(levels.items())) + "). Konu uygunluğu editör incelemesi "
                               "bekliyor; eksik açık kalır." + note,
                    "verification": {"result": "otomatik_kontrol_gecti", "method": ENGINE_CHECK, "by": "science_fulltext"},
                    "sources": sorted({s for e in es for s in e.get("sources", [])})})
    return {"closures": out}


def coverage(inv=None, closures=None, rejected=()):
    """Gerçek bilgi kapsamı: hazine başına başlangıç ve güncel durum sayıları. Tek toplam puan yok; açık kalan görünür."""
    inv = inv or inventory()
    last = {c["key"]: c for c in closures or []}
    rows = {}
    for g in _gaps(inv):
        r = rows.setdefault(g["hazine"], {"oncelik": g["oncelik"], "eksik": 0, "baslangic": {}, "guncel": {},
                                          "kanitli_kapanis": 0, "kapanislar": []})
        c = last.get(g["id"])
        now = c["payload"]["status"] if c else g["durum"]
        r["eksik"] += 1
        r["baslangic"][g["durum"]] = r["baslangic"].get(g["durum"], 0) + 1
        r["guncel"][now] = r["guncel"].get(now, 0) + 1
        if c:
            r["kanitli_kapanis"] += now == "kapandi"
            r["kapanislar"].append({"id": g["id"], "durum": now, "kanit": c["sources"],
                                    "dogrulama": c["payload"]["verification"], "kayit_tarihi": c.get("recorded")})
    total = {s: sum(r["guncel"].get(s, 0) for r in rows.values()) for s in ("baslanmadi", "kismi", "devam_ediyor", "kapandi")}
    return {"envanter_tarihi": inv["tarih"], "eksik": sum(r["eksik"] for r in rows.values()), "durum": total,
            "hazineler": rows, "reddedilen_kapanislar": list(rejected), "publish_enabled": False,
            "not": "Kapanmış sayılan eksik yalnız insan doğrulamalıdır; motor denetimi en çok 'kismi' yazar."}


def from_cozum_kesfi(output, en_cok_gorev=5):
    """kuyruk_kesfi (app.cozum_kesfi) çıktılarından doğrulanmış https:// aday çözümleri bilgi hazinesine dönüştürür.

    Yalnız en az bir çözüm cümlesi ve geçerli https:// kaynağı olan kayıtlar alınır; doğrulama düzeyi
    'künye' olarak işaretlenir (tam metin ve Türkiye saha doğrulaması yapılmadan kesin kanıt sayılmaz).
    """
    kok = Path(output) / "kuyruk-kesfi"
    if not kok.is_dir():
        return []
    out = []
    for yol in sorted(kok.glob("*/cozum-kesfi.json")):
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(veri, dict):
            continue
        gorev_id = yol.parent.name[:64]
        konu = str(veri.get("konu") or "")[:120]
        urun = str(veri.get("urun") or "")[:80]
        il = str(veri.get("il") or "-")[:80]
        eklenen = 0
        for a in veri.get("adaylar") or []:
            if eklenen >= en_cok_gorev or not isinstance(a, dict):
                continue
            cozumler = a.get("cozumler") or []
            if not cozumler:
                continue
            kaynaklar = []
            doi = str(a.get("doi") or "").strip()
            if doi and not doi.startswith(("http://", "https://")):
                kaynaklar.append(f"https://doi.org/{doi}")
            for u in [a.get("url")] + list(a.get("acik_kopyalar") or []):
                u_str = str(u or "").strip()
                if u_str.startswith("https://") and u_str not in kaynaklar:
                    kaynaklar.append(u_str)
            kaynaklar = kaynaklar[:5]
            if not kaynaklar:
                continue
            baslik = str(a.get("baslik") or "").strip()[:300]
            if not baslik:
                continue
            secilen = bulgu_kapisi.sec(cozumler)
            if not secilen:
                continue
            ilk_cozum = str(secilen["cumle"])[:600]
            if not konu_kapisi.tarimsal(baslik, ilk_cozum):  # sıradaki aday denensin diye burada elenir
                continue
            subjects = [s for s in (urun, konu) if s]
            olculmus = sum(1 for c in cozumler if isinstance(c, dict) and c.get("tur") == "olculmus_etki")
            anahtar = f"kesif:{doi or str(a.get('anahtar') or baslik)[:80]}|{gorev_id}"
            payload = {
                "title": baslik,
                "subjects": subjects or ["tarım"],
                "finding": ilk_cozum,
                "finding_type": bulgu_kapisi.tur(ilk_cozum, secilen.get("tur") or "nitel_etki"),
                "revision": int(bulgu_kapisi.SURUM),  # aynı gün yazılan eski kapı sürümünün önüne geçer
                "location": il or "-",
                "design": "aday çözüm özeti (cozum_kesfi)",
                "verification": "künye",
                "gorev_id": gorev_id,
                "measured_effects": olculmus,
                **({"doi": doi} if doi else {}),  # yenilik takibi özeti DOI ile bulur
                **({"sorun": str(veri.get("sorun") or "")[:300]} if gorev_id.startswith("sor-") else {}),
            }
            out.append(entry("research", anahtar, payload, kaynaklar, origin="science"))
            eklenen += 1
    return out


def yeni_olanlar(db_path, kayitlar):
    """Hazinede aynı sürümü bulunmayan kayıtlar: binlerce kayıtlık sabit veri kümesi her döngüde yeniden yazılmaz."""
    if not kayitlar or not Path(db_path).exists():
        return kayitlar
    with open_archive_db(str(db_path)) as db:
        db.execute(DDL)
        var = set(db.execute("SELECT key, digest FROM knowledge_entries WHERE kind = 'research'").fetchall())
    return [e for e in kayitlar if (e["key"], e["digest"]) not in var]


def run(output, db_path=None, curated=None, reviewed=None, day=None, kesif_besle=False):
    p = Path(output)
    day = day or date.today().isoformat()
    load = lambda name: json.loads((p / name).read_text()) if (p / name).exists() else None
    gaps, cards, intake = load("gaps-report.json"), load("recommendations.json"), load("source-intake.json")
    comparison = load("comparison-report.json")
    entries = (from_intake(intake, comparison) if intake else []) \
        + (from_gaps(gaps) if gaps else []) + (from_science(gaps) if gaps else []) + (from_cards(cards) if cards else []) \
        + from_sources(gaps, day) + from_reviewed(reviewed) + from_curated(curated) \
        + from_feedback(load("editor-feedback.json")) \
        + from_citations(merge_science(merge_science(load("science-seed.json"), load("science-citations.json")),
                                       load("science-fulltext.json"))) \
        + from_citations(load("agris-seed.json")) \
        + from_cozum_kesfi(p) \
        + from_agtech() + from_feed() + from_field_trials() + from_gap_research()
    closures, rejected = from_closures(load("gap-closures.json"))
    gap_research = from_gap_research()
    if gap_research:  # kalıcı araştırma turları: motorun ilerleme kaydı her çalışmada aynı (değişmezse yeni sürüm yok)
        more, more_rejected = from_closures(closures_from_research(gap_research, screen=research_screen()))
        closures, rejected = closures + more, list(rejected) + list(more_rejected)
    hazine = db_path or p / "research.duckdb"
    cekilen = geri_cekilenler()
    from app import soru_talimati
    entries += yeni_olanlar(hazine, soru_talimati.kayitlar())
    # Sistemin geri çektiği kayıt, motoru onu değişmiş biçimde yeniden üretse de (ör. kapı sürümü artınca) geri çekilmiş kalır.
    cekilen = set(cekilen) | {(e["kind"], e["key"]) for e in latest(hazine, ["research"], include_withdrawn=True)
                              if e["origin"] == "science" and e["payload"].get("geri_cekildi")}
    entries = [e for e in entries if (e["kind"], e["key"]) not in cekilen and not konu_kapisi.konu_disi(e)] + from_withdrawals(hazine)
    konu_cekilen, konu_raporu = konu_kapisi.geri_cek(hazine, day)
    result = {**store(hazine, entries + konu_cekilen + closures, day), "konu_kapisi": konu_raporu}
    inv = inventory()
    if inv:
        cov = coverage(inv, latest(db_path or p / "research.duckdb", ["gap_closure"]), rejected)
        (p / "bilgi-kapsami.json").write_text(json.dumps(cov, ensure_ascii=False, indent=2))
        (p / "eksik-sirasi.json").write_text(json.dumps(queue(inv, latest(db_path or p / "research.duckdb", ["gap_closure"])),
                                                        ensure_ascii=False, indent=2))
    kesif_kayitlari = from_cozum_kesfi(p)
    if kesif_besle or kesif_kayitlari:
        proje_adaylari = [
            {"key": e["key"], "title": e["payload"]["title"], "subjects": e["payload"]["subjects"],
             "measured_effects": e["payload"].get("measured_effects", 0), "sources": e["sources"],
             "dogrulama": "aday"}
            for e in kesif_kayitlari if e["payload"].get("measured_effects", 0) > 0
        ][:20]
        ogren_rapor = {
            "kesif_aday_sayisi": len(kesif_kayitlari),
            "proje_taslak_adaylari": proje_adaylari,
            "knowledge_inserted": result.get("inserted", 0),
            "knowledge_updated": result.get("updated", 0),
            "publish_enabled": False,
        }
        (p / "ogren-uret.json").write_text(json.dumps(ogren_rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    (p / "knowledge-report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False))
    return result


def main(argv=None):
    a = argparse.ArgumentParser(description="Kalıcı bilgi birikimini güncelle (yayın yok)")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--db")
    a.add_argument("--curated", default="config/knowledge_entries.json")
    a.add_argument("--reviewed", default="reviewed-evidence")
    a.add_argument("--agtech-kesfi", help="yalnız teknoloji taramasının (discovery.json) yayınlarını künye olarak --db hazinesine yaz")
    a.add_argument("--kesif-besle", action="store_true", help="kuyruk_kesfi adaylarını bilgi hazinesine işleyip ogren-uret.json yaz")
    args = a.parse_args(argv)
    if args.agtech_kesfi:
        if not args.db:
            a.error("--agtech-kesfi için --db gerekir")
        kayitlar, say = from_agtech_kesfi(args.agtech_kesfi, args.db)
        store(args.db, kayitlar, date.today().isoformat())
        print("AGTECH_KUNYE " + json.dumps(say, ensure_ascii=False))
        return say
    return run(args.output, args.db, args.curated, args.reviewed, kesif_besle=args.kesif_besle)


if __name__ == "__main__":
    main()
