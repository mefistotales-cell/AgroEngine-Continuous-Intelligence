"""Türkiye teknoloji eksikleri araştırma modülü (yayın yok; yatırım tavsiyesi verilmez).

Her teknoloji kaydı (`agtech_records.pilot_records`, 20 pilot) için Türkiye'de neyin bilinmediği kaynaklı olarak çıkarılır:

1. Bilimsel üretim (OpenAlex üstverisi, CC0): 2016'dan bu yana konunun başlık/özet aramasıyla dünya, Türkiye ve benzer
   ülkelerin hakemli makale ve derleme sayısı (`authorships.countries`, ortak yazarlık dahil). Türkiye payı, Türkiye'nin
   tarım ve biyoloji bilimlerindeki genel payına bölünür: **göreli yoğunluk**. 1'in altı, Türkiye'nin bu konuyu kendi
   ortalamasından az çalıştığını gösterir. Arama terimi eşleşmesine dayanır; konu sınırı kesin değildir.
2. Türkiye uyarlaması için gereken kanıt boyutları (TRL, Türkiye maliyeti, ekonomik etki, iklim-toprak uyumu, patent ve
   lisans, bakım-servis, ticarileşme, işletme ölçeği, olumsuz sonuçlar, Türkiye saha denemesi). Her boyut kayıttaki
   kaynaklı alandan okunur; yoksa `kanıt_gerekli` olur ve gereken bilgi ile bu bilgiyi üretebilecek kurum türü yazılır.

Kurallar: tek toplam puan yoktur (eksik boyut gizlenmez); yabancı maliyet Türkiye maliyeti sayılmaz (kaynak adresi .tr
değilse "Türkiye fiyatı doğrulanmadı"); pilot tasarımı saha denemesi sayılmaz; patent bulunması kullanım serbestisi ya da
ticari başarı sayılmaz; kurum önerisi yönlendiricidir.

Çalıştırma:
  python -m app.agtech_turkiye cikti --refresh   # OpenAlex sayımını yeniler (datasets/agtech/turkiye_bilim_sayim.json)
  python -m app.agtech_turkiye cikti             # kayıtlı sayımdan, ağsız
"""
import argparse
import csv
import json
import time
import urllib.parse
from datetime import date
from pathlib import Path

from app import robots_gate
from app.agtech_discovery import QUERIES
from app.agtech_records import MEASURES, UNKNOWN, pilot_records
from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a
from app.yanit import kayitlar

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/teknoloji_eksik.json"
SNAPSHOT = ROOT / "datasets/agtech/turkiye_bilim_sayim.json"
API = "https://api.openalex.org/works"
AGENT = "AgroEngine research (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
GAP = "kanıt_gerekli"


def config(path=CONFIG):
    return json.loads(Path(path).read_text(encoding="utf-8"))


# --- 1. Bilimsel üretim sayımı (OpenAlex) ---------------------------------------------------------------------------

def _filter(cfg, query=None, country=None):
    parts = []
    if query:
        parts.append("title_and_abstract.search:" + query.replace(",", " "))
    else:
        parts.append("primary_topic.field.id:" + cfg["baseline_field"])
    parts += [f"from_publication_date:{cfg['from_year']}-01-01", "type:" + cfg["types"]]
    if country:
        parts.append("authorships.countries:" + country)
    return ",".join(parts)


def _url(params):
    return API + "?" + urllib.parse.urlencode(params, safe=":,|")


def countries(data):
    """group_by=authorships.countries yanıtı → {"TR": n, ...}."""
    return {g["key"].rsplit("/", 1)[-1]: g["count"] for g in data.get("group_by", []) if g.get("key")}


def count_topic(query, cfg, get):
    """Bir konu için dünya, Türkiye ve benzer ülke sayıları, Türkiye'nin yıllara göre sayısı ve en yeni Türkiye örnekleri."""
    by_country = get(_url({"filter": _filter(cfg, query), "group_by": "authorships.countries"}))
    c = countries(by_country)
    tr_years = get(_url({"filter": _filter(cfg, query, "TR"), "group_by": "publication_year"}))
    out = {"query": query, "world": by_country["meta"]["count"], "TR": c.get("TR", 0),
           "peers": {p: c.get(p, 0) for p in cfg["peers"]},
           "tr_years": {g["key"]: g["count"] for g in tr_years.get("group_by", [])}, "tr_examples": []}
    if cfg["examples"] and out["TR"]:
        ex = get(_url({"filter": _filter(cfg, query, "TR"), "sort": "publication_date:desc", "per_page": str(cfg["examples"]),
                       "select": "doi,title,publication_year"}))
        out["tr_examples"] = [{"doi": (w.get("doi") or "").removeprefix("https://doi.org/"), "title": w.get("title") or "",
                               "year": w.get("publication_year")} for w in kayitlar(ex, "results") if w.get("doi")]
    return out


def refresh(cfg, get=None, robots=None, pause=1.5, today=None):
    """OpenAlex sayımını yeniden alır → anlık görüntü (tarihli). Erişim ya da kota engelinde durur; hata kayda yazılır."""
    get = get or _openalex_get
    robots = robots or (lambda u: _robots_get(u))
    snap = {"date": today or date.today().isoformat(), "api": API, "metadata_license": "CC0",
            "method": "başlık/özet araması (geniş keşif terimi; ek olarak odak sorgu); makale ve derleme; ortak yazarlık ülkeleri ayrı ayrı sayılır",
            "from_year": cfg["from_year"], "baseline": None, "topics": [], "errors": []}
    if not robots_gate.allowed(_url({"filter": "x"}), AGENT, robots):
        snap["errors"].append("OpenAlex robots.txt izin vermiyor")
        return snap
    try:
        base = get(_url({"filter": _filter(cfg), "group_by": "authorships.countries"}))
        c = countries(base)
        snap["baseline"] = {"label": cfg["baseline_label"], "world": base["meta"]["count"], "TR": c.get("TR", 0),
                            "peers": {p: c.get(p, 0) for p in cfg["peers"]}}
    except Exception as e:  # baz çizgisi yoksa göreli yoğunluk hesaplanmaz; sayımlar yine alınır
        snap["errors"].append(f"baz çizgisi: {type(e).__name__}")
    for pid, query in topic_queries(cfg):
        try:
            topic = {"pilot_id": pid, **count_topic(query, cfg, get)}
            focus = cfg.get("focus_queries", {}).get(str(pid))
            if focus:
                topic["focus"] = count_focus(focus, cfg, get)
            snap["topics"].append(topic)
        except PermissionError as e:  # kota ya da erişim engeli: aşılmaz, durulur
            snap["errors"].append(f"pilot {pid}: {e}")
            break
        except Exception as e:
            snap["errors"].append(f"pilot {pid}: {type(e).__name__}")
        if pause:
            time.sleep(pause)
    return snap


def topic_queries(cfg):
    """(pilot_id, geniş sorgu): keşif terimi olduğu gibi; daraltılmaz."""
    return list(enumerate(QUERIES, 1))


def count_focus(query, cfg, get):
    """Ek sütun: odak (dar Boolean) sorgunun dünya ve Türkiye sayısı. Tek istek."""
    data = get(_url({"filter": _filter(cfg, query), "group_by": "authorships.countries"}))
    return {"query": query, "world": data["meta"]["count"], "TR": countries(data).get("TR", 0)}


def _openalex_get(url, wait=time.sleep, retries=1):
    """429'da sunucunun Retry-After süresine (en çok 60 sn) uyup bir kez yeniden dener; yine engelse durur. 401/403 aşılmaz."""
    import urllib.error
    from app.comparison.science import get_json
    for attempt in range(retries + 1):
        try:
            return get_json(url)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries:
                try:
                    delay = float((e.headers or {}).get("Retry-After") or 20)
                except ValueError:
                    delay = 20
                wait(min(delay, 60))
                continue
            if e.code in (401, 403, 429):
                raise PermissionError(f"erişim ya da kota engeli (HTTP {e.code})") from e
            raise


def _robots_get(url):
    import urllib.request
    from app import tls
    with tls.urlopen(urllib.request.Request(openalex_url(url), headers={"User-Agent": AGENT}), timeout=30) as r:
        return r.read(500_000)


# --- 2. Türkiye uyarlaması kanıt boyutları --------------------------------------------------------------------------

def share(n, world):
    return n / world if world else None


def intensity(topic, baseline, country="TR"):
    """Göreli yoğunluk: ülkenin konudaki payı / ülkenin tarım bilimlerindeki genel payı. Veri yoksa None."""
    if not topic or not baseline or not topic.get("world") or not baseline.get("world"):
        return None
    n = topic["TR"] if country == "TR" else topic["peers"].get(country, 0)
    b = baseline["TR"] if country == "TR" else baseline["peers"].get(country, 0)
    s, bs = share(n, topic["world"]), share(b, baseline["world"])
    return round(s / bs, 2) if bs else None


def research_dimension(topic, baseline, cfg):
    if not topic:
        return {"status": GAP, "detail": "OpenAlex sayımı yok (sayım alınamadı)"}
    ri = intensity(topic, baseline)
    if topic["TR"] == 0:
        status = "eksik: Türkiye kaynaklı yayın bulunamadı"
    elif ri is None:
        status = "sayıldı; göreli yoğunluk hesaplanamadı"
    elif ri < cfg["intensity"]["weak"]:
        status = "zayıf: Türkiye ortalamasının yarısından az"
    elif ri < cfg["intensity"]["below"]:
        status = "ortalamanın altında"
    else:
        status = "Türkiye ortalaması ya da üstü"
    peers = {p: intensity(topic, baseline, p) for p in cfg["peers"]}
    return {"status": status, "world": topic["world"], "TR": topic["TR"],
            "tr_share_pct": round(100 * share(topic["TR"], topic["world"]), 2) if topic["world"] else None,
            "relative_intensity": ri, "peer_intensity": peers, "tr_years": topic.get("tr_years", {}),
            "tr_examples": topic.get("tr_examples", []),
            "focus": ({**topic["focus"], "relative_intensity": intensity({**topic["focus"], "peers": {}}, baseline)}
                      if topic.get("focus") else None),
            "note": "Sayı, Türkiye adresli en az bir yazarı olan yayındır; tam metin incelemesi değildir (B0)."}


def _known(value):
    return value not in (None, "", UNKNOWN)


def _tr_source(url):
    host = urllib.parse.urlsplit(str(url or "")).hostname or ""
    return host.endswith(".tr")


def record_dimensions(rec):
    """Kayıttaki kaynaklı alanlardan boyut durumları. Bilinmeyen alan kanıt_gerekli kalır; tahmin yazılmaz."""
    d = {}
    d["trl"] = ({"status": f"TRL {rec['trl']} (kaynaklı)", "detail": rec.get("trl_basis", "")[:300]}
                if _known(rec["trl"]) else {"status": GAP})
    costs = [(f, rec[f]) for f in ("capex", "opex") if _known(rec.get(f))]
    if not costs:
        d["turkiye_maliyet"] = {"status": GAP, "detail": "yatırım ve işletme gideri bilinmiyor"}
    elif all(_tr_source(m["source"]) for _, m in costs):
        d["turkiye_maliyet"] = {"status": "Türkiye kaynaklı maliyet var", "detail": [f"{f}: {m['value']} {m['unit']}" for f, m in costs]}
    else:
        d["turkiye_maliyet"] = {"status": GAP, "detail": "kaynaklı maliyet yabancı kaynaktan: Türkiye fiyatı doğrulanmadı"}
    effects = [(f, rec[f]) for f in MEASURES if f not in ("capex", "opex", "payback") and _known(rec.get(f))]
    indep = [(f, m) for f, m in effects if m["origin"] == "bağımsız saha"]
    d["ekonomik_etki"] = ({"status": "bağımsız saha ölçüsü var" + ("" if all(_tr_source(m["source"]) for _, m in indep)
                                                                  else " (Türkiye dışı)"),
                           "detail": [f"{f}: {m['value']} {m['unit']}" for f, m in indep]} if indep else
                          {"status": GAP, "detail": "yalnız beyan ya da model ölçüsü var" if effects else "ölçü yok"})
    for key, fields in (("iklim_toprak", ("climate_land", "turkey_fit")), ("patent_lisans", ("patent_status", "license")),
                        ("bakim_servis", ("maintenance",)), ("ticarilesme", ("commercialisation_limits",)),
                        ("isletme_olcegi", ("farm_scale",)), ("olumsuz_sonuc", ("negative_results",))):
        known = {f: rec[f] for f in fields if _known(rec.get(f))}
        d[key] = {"status": "kaynaklı bilgi var", "detail": known} if known else {"status": GAP}
    d["patent_lisans"]["note"] = "Patent bulunması teknolojinin çalıştığını, ekonomik olduğunu ya da serbestçe kullanılabildiğini göstermez."
    d["turkiye_saha"] = {"status": GAP, "detail": f"pilot tasarımı var ({rec.get('pilot_region', UNKNOWN)}); saha denemesi yapılmadı"}
    return d


def gaps(records, snapshot, cfg):
    """→ teknoloji başına boyutlar, eksik sayısı ve gereken bilgiler. Sıralama yok; tek puan yok."""
    topics = {t["pilot_id"]: t for t in (snapshot or {}).get("topics", [])}
    baseline = (snapshot or {}).get("baseline")
    out = []
    for rec in records:
        dims = {"turkiye_arastirma": research_dimension(topics.get(rec["pilot_id"]), baseline, cfg), **record_dimensions(rec)}
        missing = [k for k, v in dims.items() if v["status"] == GAP or v["status"].startswith(("eksik", "zayıf"))]
        needs = [{"boyut": cfg["dimensions"][k]["label"], "gereken": cfg["dimensions"][k]["gereken"],
                  "kim": cfg["dimensions"][k]["kim"]} for k in missing]
        out.append({"pilot_id": rec["pilot_id"], "name": rec["name"], "region": rec.get("pilot_region", UNKNOWN),
                    "area": rec.get("area"), "sources": rec["sources"], "dimensions": dims,
                    "missing": len(missing), "known": len(dims) - len(missing), "needs": needs,
                    "yatirim_tavsiyesi": "verilmez", "uygunluk": "kesin uygunluk sonucu üretilmez"})
    return out


def summary(rows, snapshot):
    from collections import Counter
    dim_gap = Counter(k for r in rows for k, v in r["dimensions"].items()
                      if v["status"] == GAP or v["status"].startswith(("eksik", "zayıf")))
    ri = [(r["name"], r["dimensions"]["turkiye_arastirma"].get("relative_intensity")) for r in rows]
    ri = [x for x in ri if x[1] is not None]
    return {"technologies": len(rows), "snapshot_date": (snapshot or {}).get("date"),
            "baseline": (snapshot or {}).get("baseline"), "gaps_by_dimension": dict(dim_gap.most_common()),
            "weak_research": sorted([n for n, v in ri if v < 0.5]),
            "lowest_intensity": sorted(ri, key=lambda x: x[1])[:5], "highest_intensity": sorted(ri, key=lambda x: -x[1])[:5],
            "errors": (snapshot or {}).get("errors", []), "publish_enabled": False}


def province_screen(province_rows):
    """81 il ön elemesi (app.agtech.province_matrix) → pilot başına: ürün ve iklim kaydı eşleşen il sayısı ve örnek iller.
    Ön elemedir; uygunluk kararı değildir (su, toprak, ölçek ve servis ayrıca gerekir)."""
    out = {}
    for r in province_rows:
        o = out.setdefault(r["pilot"], {"iller": 0, "eslesen": 0, "veri_yetersiz": 0, "ornek": []})
        o["iller"] += 1
        if r["on_eleme"] == "ürün ve iklim kaydı eşleşti":
            o["eslesen"] += 1
            if len(o["ornek"]) < 8:
                o["ornek"].append(r["il"])
        if r["uygunluk"] == "veri yetersiz":
            o["veri_yetersiz"] += 1
    return out


def science_hits(query, findings):
    """Hazinedeki incelenmiş bilimsel bulgulardan (B3+) konu teriminin bütün sözcükleri başlıkta geçenler."""
    words = [w for w in query.lower().replace('"', " ").split() if w not in ("and", "or")]
    hits = [f for f in findings if all(w[:6] in (f.get("title") or "").lower() for w in words)]
    tr = [f for f in hits if any(w in str(f.get("location") or "").lower() for w in ("türkiye", "turkey", "adana", "çukurova"))]
    return {"papers": len(hits), "turkey_papers": len(tr), "dois": [f.get("doi") for f in hits][:5]}


NEXT_STEP = {"incelenmis_kanit": "tam metni açık çalışmaları hazineye alıp incelemek (B3)",
             "il_on_eleme": "il düzeyinde ürün, hayvan varlığı ya da su verisini eklemek",
             "bilimsel_birikim": "Türkiye'deki tez ve proje çıktılarını taramak",
             "turkiye_maliyet": "Türkiye'de tarihli tedarikçi teklifi ya da kurum fiyat kaydı almak",
             "turkiye_saha": "kontrol gruplu Türkiye saha denemesi"}


def adaptability(rows, province=None, findings=None):
    """Türkiye'ye uyarlanabilirlik ön değerlendirmesi: beş koşul ayrı ayrı yazılır, birleştirilmez. Sonuç her zaman ön
    değerlendirmedir; saha denemesi ve Türkiye maliyeti olmadan "uyarlanabilir" denmez."""
    province, findings = province or {}, findings or []
    from app.agtech_discovery import QUERIES
    out = []
    for r in rows:
        d, pid = r["dimensions"], r["pilot_id"]
        ps = province.get(pid)
        sci = science_hits(QUERIES[pid - 1], findings) if pid <= len(QUERIES) else {"papers": 0, "turkey_papers": 0, "dois": []}
        ri = d["turkiye_arastirma"].get("relative_intensity")
        cond = {
            "il_on_eleme": ({"status": f"{ps['eslesen']}/{ps['iller']} ilde ürün ve iklim kaydı eşleşti", "ornek": ps["ornek"]}
                            if ps and ps["eslesen"] else {"status": GAP, "detail": "ürün ya da iklim kaydı eşleşmedi; yerel veri gerekli"}),
            "bilimsel_birikim": {"status": d["turkiye_arastirma"]["status"], "relative_intensity": ri},
            "incelenmis_kanit": ({"status": f"{sci['papers']} incelenmiş makale (Türkiye: {sci['turkey_papers']})", **sci}
                                 if sci["papers"] else {"status": GAP, "detail": "hazinede tam metni incelenmiş (B3+) çalışma yok"}),
            "turkiye_maliyet": {"status": d["turkiye_maliyet"]["status"]},
            "turkiye_saha": {"status": d["turkiye_saha"]["status"]},
        }
        met = [k for k, v in cond.items() if v["status"] != GAP and not str(v["status"]).startswith(("eksik", "zayıf"))]
        # Sıradaki adım: masa başında elde edilebilecek kanıttan sahaya (tam metin → yerel veri → Türkiye teklifi → saha).
        first = next((k for k in NEXT_STEP if k not in met), None)
        out.append({"pilot_id": pid, "name": r["name"], "conditions": cond, "met": met,
                    "sonuc": "ön değerlendirme: kanıt gerekli" if "turkiye_saha" not in met or "turkiye_maliyet" not in met
                    else "ön değerlendirme: saha ve maliyet kanıtı var; editör doğrulaması gerekli",
                    "sonraki_adim": NEXT_STEP.get(first), "uygunluk": "kesin uygunluk sonucu üretilmez"})
    return out


def adapt_for(rows, archive=None):
    """Yerel il katmanları + (varsa) hazinedeki incelenmiş bulgular → uyarlanabilirlik. Ağsız."""
    from app.agtech import province_matrix
    findings = []
    if archive:
        from app.comparison.science_fulltext import bulgular
        from app.feasibility import _locations
        findings = bulgular(archive, min_level="B3")
        loc = _locations(archive, [f["key"] for f in findings])
        for f in findings:
            f["location"] = loc.get(f["key"])
    return adaptability(rows, province_screen(province_matrix()), findings)


# Maliyet motorunun kullanım miktarı boşlukları → Türkiye adresli üretim maliyeti ya da girdi-enerji çalışmaları.
# Bu çalışmaların tabloları dekar/hektar başına gübre, mazot, ilaç, tohum, işçilik ve sulama miktarını verir.
COST_TERMS = ('"production cost" OR "cost analysis" OR "input use" OR "energy use efficiency" OR "input-output energy" '
              'OR "energy balance" OR profitability')
PRODUCT_TERMS = {"maize": ("maize", "corn"), "soy": ("soybean", "soya"), "citrus": ("citrus", "orange", "lemon", "mandarin"),
                 "dairy": ("dairy", "milk production"), "pepper": ("pepper", "capsicum"), "grape": ("grape", "vineyard"),
                 "olive": ("olive",), "honey": ("honey", "beekeeping"), "poultry": ("poultry", "broiler", "laying hen")}


def economic_gaps(rep):
    """Maliyet motorunun eksik raporu (maliyet motorunun `gaps` alt komutunun JSON çıktısı) → {ürün: [kullanım miktarı
    kaynağı olmayan bileşenler]}. Bu modül maliyet motorunu içe aktarmaz; yalnız eksik listesini okur, değer okumaz."""
    return {p: sorted({c for v in ils.values() for c, g in v["gaps"].items() if any("kullanım miktarı" in x for x in g)})
            for p, ils in rep.items()}


def evidence_requests(adapt, feasibility=None, economic=None):
    """Kanıt talepleri: hazinede incelenmiş çalışması olmayan teknolojiler ve bilimsel kanıtı olmayan fizibilite girdileri
    → Europe PMC sorgusu (science_fulltext.seed). Talep bir arama önerisidir; bulunan makale yine tam metinle incelenir."""
    from app.agtech_discovery import QUERIES
    out = []
    for a in adapt:
        if "incelenmis_kanit" in a["met"] or a["pilot_id"] > len(QUERIES):
            continue
        out.append({"gap_id": f"tech-gap-{a['pilot_id']:02}", "query": f'"{QUERIES[a["pilot_id"] - 1]}"',
                    "subjects": ["teknoloji"], "why": f"{a['name']}: hazinede tam metni incelenmiş çalışma yok"})
    for c in (feasibility or {}).get("cases", []):
        m = c.get("match") or {}
        if not c.get("without_evidence") or not m.get("products"):
            continue
        q = "(" + " OR ".join(m["products"]) + ")"
        if m.get("intervention_terms"):
            q += " AND (" + " OR ".join(s if " " in s or s.endswith(("-", "ion")) else s + "*" for s in m["intervention_terms"]) + ")"
        out.append({"gap_id": c["gap_id"], "query": q, "subjects": m["products"],
                    "why": f"{c['name']}: {', '.join(c['without_evidence'])} için bilimsel kanıt yok"})
    for product, comps in sorted((economic or {}).items()):
        if not comps:
            continue
        term = " OR ".join(PRODUCT_TERMS.get(product, (product,)))
        out.append({"gap_id": f"maliyet-{product}", "query": f"({term}) AND ({COST_TERMS})", "subjects": [product],
                    "affiliation": ["Turkey", "Türkiye"], "from_year": 2005,
                    "why": f"maliyet motoru: {product} için kaynaklı kullanım miktarı yok ({', '.join(comps)})"})
    return {"requests": out, "note": "Arama önerisidir; bulunan künye B1'dir, bulgu tam metin incelemesiyle okunur.",
            "publish_enabled": False}


def feasibility_for(archive=None, assumptions=ROOT / "config/scenario_assumptions.json"):
    """Fizibilite vakalarının bilimsel kanıt durumu (salt okur); hazine yoksa None."""
    if not archive or not Path(archive).exists():
        return None
    from app import feasibility
    return feasibility.science_report(json.loads(Path(assumptions).read_text(encoding="utf-8")), archive)


def entries(rows, snapshot):
    """Ortak bilgi hazinesi için 'institutional_gap' (Türkiye eksiği) kayıtları; mevcut tür, yeni tablo yok. Değişmeyen satır
    yeni sürüm üretmez (INSERT OR IGNORE); anlık görüntü ya da kayıt değişince yeni sürüm yazılır, eskisi silinmez."""
    from app import knowledge
    out = []
    for r in rows:
        d = r["dimensions"]
        payload = {"title": f"Türkiye teknoloji eksiği: {r['name']}", "type": "teknoloji_eksik",
                   "subjects": [r["name"]] + ([r["area"]] if r.get("area") else []), "pilot_id": r["pilot_id"],
                   "region": r["region"], "snapshot_date": (snapshot or {}).get("date"),
                   "research": {k: d["turkiye_arastirma"].get(k) for k in ("status", "world", "TR", "relative_intensity", "focus")},
                   "dimensions": {k: v["status"] for k, v in d.items()}, "missing": r["missing"],
                   "needs": [n["boyut"] for n in r["needs"]], "yatirim_tavsiyesi": "verilmez",
                   "uygunluk": "kesin uygunluk sonucu üretilmez", "evidence_level": "B0 (bibliyografik sayım; tam metin değil)"}
        out.append(knowledge.entry("institutional_gap", f"tech-gap-{r['pilot_id']:02}", payload, list(r["sources"]) + [API], "agtech"))
    return out


def knowledge_entries(snapshot_path=SNAPSHOT):
    """Ağsız: kayıtlı OpenAlex anlık görüntüsü + teknoloji kayıtları → hazine kayıtları."""
    snap = json.loads(Path(snapshot_path).read_text()) if Path(snapshot_path).exists() else None
    return entries(gaps(pilot_records(), snap, config()), snap)


# --- 3. Çıktı ---------------------------------------------------------------------------------------------------------

def report_md(rows, summ, cfg, adapt=None):
    b = summ["baseline"] or {}
    lines = ["# Türkiye teknoloji eksikleri", "",
             f"Sayım tarihi: {summ['snapshot_date'] or 'yok'} · OpenAlex üstverisi (CC0) · {cfg['from_year']}'den bu yana makale ve derleme.",
             "Tek toplam puan yoktur; her boyut ayrı değerlendirilir. Yatırım tavsiyesi ve kesin uygunluk sonucu verilmez.", ""]
    if b:
        lines += [f"Baz çizgisi ({b['label']}): dünya {b['world']:,} yayın; Türkiye {b['TR']:,} "
                  f"(%{100 * b['TR'] / b['world']:.2f}).".replace(",", "."), ""]
    lines += ["## Bilimsel üretim: Türkiye ve benzer ülkeler", "",
              "Göreli yoğunluk = ülkenin konudaki payı / ülkenin tarım bilimlerindeki genel payı. 1'in altı: ülke bu konuyu kendi ortalamasından az çalışıyor.",
              "Ana sütunlar geniş keşif terimiyle sayılır (daraltılmaz); odak sütunu aynı konunun dar Boolean tanımıdır ve yalnız karşılaştırma içindir.", "",
              "| # | Teknoloji | Dünya | Türkiye | TR payı % | TR yoğunluk | Odak: dünya / TR / yoğunluk | " + " | ".join(cfg["peers"]) + " | Durum |",
              "|---|---|---|---|---|---|---|" + "---|" * len(cfg["peers"]) + "---|"]
    for r in rows:
        d = r["dimensions"]["turkiye_arastirma"]
        peers = " | ".join(str(d.get("peer_intensity", {}).get(p, "")) for p in cfg["peers"])
        fo = d.get("focus") or {}
        focus = f"{fo['world']} / {fo['TR']} / {fo.get('relative_intensity', '')}" if fo else ""
        lines.append(f"| {r['pilot_id']} | {r['name']} | {d.get('world', '')} | {d.get('TR', '')} | {d.get('tr_share_pct', '')} | "
                     f"{d.get('relative_intensity', '')} | {focus} | {peers} | {d['status']} |")
    lines += ["", "## Kanıt boyutları", "", "| # | Teknoloji | " + " | ".join(cfg["dimensions"][k]["label"] for k in cfg["dimensions"]) + " |",
              "|---|---|" + "---|" * len(cfg["dimensions"])]
    mark = lambda v: "✗" if v["status"] == GAP or v["status"].startswith(("eksik", "zayıf")) else "✓"
    for r in rows:
        lines.append(f"| {r['pilot_id']} | {r['name']} | " + " | ".join(mark(r["dimensions"][k]) for k in cfg["dimensions"]) + " |")
    lines += ["", "✓ kaynaklı bilgi var · ✗ kanıt gerekli ya da Türkiye üretimi zayıf/yok", "", "## Boyuta göre eksik sayısı", ""]
    lines += [f"- {cfg['dimensions'][k]['label']}: {n}/{summ['technologies']}" for k, n in summ["gaps_by_dimension"].items()]
    lines += ["", "## Gereken bilgi ve bunu üretebilecek kurum türleri (yönlendirici öneri)", ""]
    for k, dim in cfg["dimensions"].items():
        n = summ["gaps_by_dimension"].get(k, 0)
        if n:
            lines.append(f"- **{dim['label']}** ({n} teknoloji): {dim['gereken']}. Kim: {', '.join(dim['kim'])}.")
    if adapt:
        lines += ["", "## Türkiye'ye uyarlanabilirlik (ön değerlendirme; koşullar birleştirilmez)", "",
                  "| # | Teknoloji | İl ön eleme | Bilimsel birikim | İncelenmiş kanıt | Türkiye maliyeti | Saha | Sıradaki kanıt adımı |",
                  "|---|---|---|---|---|---|---|---|"]
        for a in adapt:
            c = a["conditions"]
            cell = lambda k: "✓ " + str(c[k]["status"]) if k in a["met"] else "✗"
            lines.append(f"| {a['pilot_id']} | {a['name']} | {cell('il_on_eleme')} | {cell('bilimsel_birikim')} | "
                         f"{cell('incelenmis_kanit')} | {cell('turkiye_maliyet')} | {cell('turkiye_saha')} | {a['sonraki_adim'] or ''} |")
        lines += ["", "Sonuç her teknoloji için ön değerlendirmedir; saha denemesi ve Türkiye maliyeti olmadan uyarlanabilir denmez."]
    lines += ["", "## Sınırlar", "",
              "- Yayın sayısı başlık/özet arama terimine dayanır; konu sınırı kesin değildir. Ortak yazarlıkta her ülke ayrı sayılır.",
              "- Sayı bibliyografik düzeydir (B0); yayınların bulguları incelenmemiştir.",
              "- Yabancı maliyet Türkiye maliyeti sayılmaz. Pilot tasarımı saha denemesi sayılmaz. Patent kullanım serbestisi değildir.",
              "- Kurum önerileri yönlendiricidir; kurumun bu işi yaptığını ya da yapacağını göstermez."]
    if summ["errors"]:
        lines += ["", "Sayım hataları: " + "; ".join(summ["errors"])]
    return "\n".join(lines) + "\n"


def write(out, rows, summ, cfg, adapt=None, feasibility=None, economic=None):
    p = Path(out)
    p.mkdir(parents=True, exist_ok=True)
    (p / "teknoloji-turkiye-eksikleri.json").write_text(json.dumps({"summary": summ, "technologies": rows, "adaptability": adapt or []},
                                                                   ensure_ascii=False, indent=2))
    (p / "teknoloji-turkiye-eksikleri.md").write_text(report_md(rows, summ, cfg, adapt))
    if adapt:
        (p / "kanit-talepleri.json").write_text(json.dumps(evidence_requests(adapt, feasibility, economic),
                                                           ensure_ascii=False, indent=2))
    with (p / "teknoloji-turkiye-eksikleri.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pilot_id", "teknoloji", "boyut", "durum", "gereken", "kim"])
        for r in rows:
            for k, v in r["dimensions"].items():
                gap = v["status"] == GAP or v["status"].startswith(("eksik", "zayıf"))
                w.writerow([r["pilot_id"], r["name"], cfg["dimensions"][k]["label"], v["status"],
                            cfg["dimensions"][k]["gereken"] if gap else "", "; ".join(cfg["dimensions"][k]["kim"]) if gap else ""])


def main(argv=None):
    a = argparse.ArgumentParser(description="Türkiye teknoloji eksikleri (OpenAlex üstverisi + teknoloji kayıtları; yayın yok)")
    a.add_argument("output", nargs="?", default="cikti")
    a.add_argument("--refresh", action="store_true", help="OpenAlex sayımını yenile ve anlık görüntüyü kaydet")
    a.add_argument("--snapshot", default=str(SNAPSHOT))
    a.add_argument("--archive", help="research.duckdb (salt okur): incelenmiş bilimsel kanıt için")
    a.add_argument("--economic-gaps", help="Maliyet motorunun `gaps` çıktısı (JSON): Türkiye maliyet kanıt talepleri için")
    args = a.parse_args(argv)
    cfg = config()
    snap_path = Path(args.snapshot)
    if args.refresh:
        snap = refresh(cfg)
        snap_path.write_text(json.dumps(snap, ensure_ascii=False, indent=1) + "\n")
    else:
        snap = json.loads(snap_path.read_text()) if snap_path.exists() else None
    rows = gaps(pilot_records(), snap, cfg)
    summ = summary(rows, snap)
    econ = economic_gaps(json.loads(Path(args.economic_gaps).read_text())) if args.economic_gaps else None
    write(args.output, rows, summ, cfg, adapt_for(rows, args.archive), feasibility_for(args.archive), econ)
    print("TEKNOLOJI_EKSIK " + json.dumps({k: v for k, v in summ.items() if k != "baseline"}, ensure_ascii=False))
    return summ


if __name__ == "__main__":
    main()
