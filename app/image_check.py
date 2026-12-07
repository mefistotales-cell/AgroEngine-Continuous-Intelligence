"""Openverse görsel adayları: lisans ve bağlam doğrulaması. İndirme ve yayın yok.

Her taslak için Openverse'te ürün/konu terimiyle arama yapılır; her aday ayrıca ayrıntı uç noktasından yeniden
okunarak lisansı doğrulanır. Kurallar:
- Lisans: yalnızca ticari kullanıma ve uyarlamaya izin verenler (cc0, pdm, by, by-sa). NC ve ND reddedilir
  (site reklam içerebilir; görsel kırpılır). Arama ile ayrıntı kaydındaki lisans aynı olmalı; lisans bağlantısı
  creativecommons.org üzerinde olmalı. by ve by-sa için yazar ve atıf metni zorunlu.
- Uygunsuz içerik işaretli (mature) görsel reddedilir.
- Bağlam: başlık ya da etiketlerde taslağın ürün/konu terimi geçmeli; geçmiyorsa "bağlam uyumsuz".
- Kişi içerebilecek görseller (etiket/başlıkta person, portrait, people…) editör kontrolüne işaretlenir; tanınmış
  kişi fotoğrafı kullanılmaz.
- Her görsel "temsili görsel — haberdeki olayı göstermez" etiketi taşır. publishable her zaman False.
"""
import argparse
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1/images/"
ALLOWED = {"cc0", "pdm", "by", "by-sa"}
NEEDS_ATTRIBUTION = {"by", "by-sa"}
PEOPLE = ("person", "people", "portrait", "man", "woman", "girl", "boy", "face", "farmer", "child", "selfie")
MIN_WIDTH = 1200
MAX_DRAFTS = 10
TERMS = {"maize": ("maize", "corn", "cornfield"), "wheat": ("wheat",), "barley": ("barley",), "rice": ("rice", "paddy"),
         "cotton": ("cotton",), "sunflower": ("sunflower",), "soy": ("soy", "soybean"), "cattle": ("cattle", "cow", "cows"),
         "dairy": ("dairy", "cow", "milk"), "sheep": ("sheep",), "goat": ("goat",), "poultry": ("chicken", "poultry", "hen"),
         "honey": ("bee", "honey", "beehive"), "citrus": ("citrus", "orange", "lemon"), "tomato": ("tomato",),
         "olive": ("olive",), "grape": ("grape", "vineyard"), "potato": ("potato",)}
TOPIC_QUERY = {"crops": "crop field", "livestock": "livestock farm", "feed": "silage", "inputs": "fertilizer field",
               "machinery": "tractor field", "technology": "agriculture technology", "finance": "farm", "policy": "farm field",
               "science": "agricultural research field", "market": "grain market", "trade": "grain harbor"}
REPRESENTATIVE = "temsili görsel — haberdeki olayı göstermez"


def fetch_json(url, params=None):
    full = url + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(full, headers={"User-Agent": "AgroEngine image check/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        raw = r.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError("Yanıt çok büyük")
    return json.loads(raw)


def words(record):
    tags = [t.get("name", "") if isinstance(t, dict) else str(t) for t in record.get("tags") or []]
    text = " ".join([record.get("title") or "", *tags]).lower()
    return set(text.replace(",", " ").replace("-", " ").split())


def query_for(gap):
    subjects = [s for s in gap.get("subjects") or [] if s in TERMS]
    if subjects:
        return " ".join(TERMS[s][0] for s in subjects[:2]) + " field", {w for s in subjects for w in TERMS[s]}
    q = TOPIC_QUERY.get(gap.get("topic"), "agriculture field")
    return q, set(q.split()) - {"field", "farm"} or {"agriculture", "farm"}


def check(search, detail, context_terms):
    """Arama kaydı + ayrıntı kaydı → doğrulama sonucu. Saf işlev."""
    reasons, notes = [], []
    lic = (detail.get("license") or "").lower()
    if lic not in ALLOWED:
        reasons.append(f"lisans uygun değil: {lic or 'yok'}")
    if (search.get("license") or "").lower() != lic:
        reasons.append("arama ve ayrıntı lisansı farklı")
    if not str(detail.get("license_url") or "").startswith("https://creativecommons.org/"):
        reasons.append("lisans bağlantısı doğrulanamadı")
    if lic in NEEDS_ATTRIBUTION and not (detail.get("creator") and detail.get("attribution")):
        reasons.append("atıf için yazar/atıf metni eksik")
    if detail.get("mature"):
        reasons.append("uygunsuz içerik işaretli")
    if not detail.get("foreign_landing_url"):
        reasons.append("kaynak sayfası yok")
    w = words(detail)
    if not (w & context_terms):
        reasons.append("bağlam uyumsuz: başlık/etiketlerde konu terimi yok")
    if w & set(PEOPLE):
        notes.append("kişi içerebilir — editör kontrol etmeli, tanınmış kişi fotoğrafı kullanılmaz")
    if (detail.get("width") or 0) < MIN_WIDTH:
        notes.append(f"düşük çözünürlük ({detail.get('width') or '?'} px)")
    return {"id": detail.get("id"), "title": detail.get("title"), "source": detail.get("foreign_landing_url"),
            "provider": detail.get("provider"), "creator": detail.get("creator"), "license": lic,
            "license_version": detail.get("license_version"), "license_url": detail.get("license_url"),
            "attribution": detail.get("attribution"), "status": "uygun aday" if not reasons else "red",
            "reasons": reasons, "notes": notes, "label": REPRESENTATIVE, "publishable": False}


def candidates_for(gap, fetch=fetch_json, keep=3, pause=0.5):
    q, terms = query_for(gap)
    data = fetch(API, {"q": q, "page_size": 10, "license": ",".join(sorted(ALLOWED)), "mature": "false"})
    out = []
    for r in data.get("results", []):
        if len([c for c in out if c["status"] == "uygun aday"]) >= keep or len(out) >= keep * 3:
            break
        if not r.get("id"):
            continue
        time.sleep(pause)
        detail = fetch(API + urllib.parse.quote(str(r["id"])) + "/")
        out.append(check(r, detail, terms))
    return {"query": q, "context_terms": sorted(terms), "candidates": out}


def run(output, fetch=fetch_json, pause=0.5):
    p = Path(output)
    report = json.loads((p / "gaps-report.json").read_text()) if (p / "gaps-report.json").exists() else {"gaps": []}
    gaps = {g["id"]: g for g in report.get("gaps", [])}
    drafts = sorted((p / "drafts").glob("*.json"))[:MAX_DRAFTS] if (p / "drafts").is_dir() else []
    result, errors = {}, []
    for f in drafts:
        gap = gaps.get(f.stem)
        if not gap:
            continue
        try:
            result[f.stem] = candidates_for(gap, fetch, pause=pause)
        except Exception as e:  # ağ hatası taslak zincirini durdurmaz
            errors.append({"gap_id": f.stem, "error": f"{type(e).__name__}: {str(e)[:150]}"})
            continue
        doc = json.loads(f.read_text())
        doc["images"] = [c for c in result[f.stem]["candidates"] if c["status"] == "uygun aday"]
        f.write_text(json.dumps(doc, ensure_ascii=False, indent=2))
    out = {"drafts": result, "errors": errors, "publish_enabled": False, "downloads": 0}
    (p / "image-candidates.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    ok = sum(len(v["candidates"]) for v in result.values())
    good = sum(c["status"] == "uygun aday" for v in result.values() for c in v["candidates"])
    print("IMAGES " + json.dumps({"drafts": len(result), "checked": ok, "suitable": good, "errors": len(errors)}, ensure_ascii=False))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Openverse görsel adayları: lisans ve bağlam doğrulaması (indirme/yayın yok)")
    ap.add_argument("output", nargs="?", default="pilot-output")
    run(ap.parse_args(argv).output)


if __name__ == "__main__":
    main()
