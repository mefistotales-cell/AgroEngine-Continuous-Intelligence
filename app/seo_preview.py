"""Editorial metadata preview, not publication or search ranking assurance."""
import json,re
from pathlib import Path
from urllib.parse import urlsplit
from app.category_map import CATEGORIES
def preview(item):
    title=" ".join(item["title"].split())
    category=item.get("suggested_category")
    # None: kategoriyi editör seçecek; önizleme kategorisiz üretilir ve eksikler listesine yazılır.
    if not title or (category is not None and category not in CATEGORIES):raise ValueError("Invalid metadata")
    u=urlsplit(item["url"])
    if u.scheme!="https" or not u.hostname:raise ValueError("Invalid source")
    return {"source_url":item["url"],"source_title":title,"category":category,"language":item.get("language"),"description":None,"canonical_url":None,"schema_type_suggestion":"Article","missing":(["category (editor choice)"] if category is None else [])+["original Turkish editorial title","verified description","author","publication URL","editorial evidence"],"publishable":False}
def run(output):
    p=Path(output)
    data=json.loads((p/"source-intake.json").read_text())
    result={"previews":[preview(i) for i in data["candidates"]],"publish_enabled":False,"indexing_requested":False}
    (p/"seo-preview.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({"metadata_previews":len(result["previews"]),"publish_enabled":False}))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")


# ---------------------------------------------------------------- D1: taslak issue'ları için SEO önerisi (yapay zekâsız)
INTENT = {"practice_absent": "bilgi: dünyadaki yeni uygulama nedir, Türkiye'de var mı, nasıl denenir",
          "indicator_behind": "karşılaştırma: Türkiye ile dünya arasındaki fark ve nedenleri",
          "data_missing": "araştırma: hangi veri eksik, nereden bulunur"}
META_MAX = 155


def meta_description(text, limit=META_MAX):
    """Taslağın ilk anlamlı cümlelerinden (başlık, atıf ve madde işareti olmadan) en çok 155 karakter; sözcük ortasında kesmez."""
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip() and not ln.lstrip().startswith(("#", "-", "*", "|", ">"))]
    body = re.sub(r"\[\d+(?:[,\s]*\d+)*\]", "", " ".join(lines))
    body = re.sub(r"\s+", " ", body).strip()
    if len(body) <= limit:
        return body
    cut = body[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def agrovoc_tr(subjects):
    """Ürünlerin AGROVOC Türkçe adları (tercihli + diğer)."""
    path = Path(__file__).resolve().parents[1] / "config/agrovoc_concepts.json"
    if not path.exists():
        return []
    concepts = json.loads(path.read_text(encoding="utf-8"))["concepts"]
    out = []
    for s in subjects or []:
        tr = (concepts.get(s) or {}).get("labels", {}).get("tr") or {}
        out += [x for x in [tr.get("pref"), *tr.get("alt", [])] if x and "(" not in x]
    return out


def related(inventory, subjects, title, limit=5):
    """Sitedeki ilgili yazılar (aynı ürün; başlık benzerliğiyle sıralı). Siteye yazılmaz; yalnızca iç bağlantı önerisi."""
    from app.comparison.match import products
    from app.site_memory import BASE, similarity
    rows = []
    for r in inventory or []:
        if set(products({"baslik": r.get("baslik", "")})) & set(subjects or []):
            rows.append((similarity(title or "", r.get("baslik", "")), r))
    rows.sort(key=lambda x: x[1].get("tarih", ""), reverse=True)  # eşit benzerlikte yeni yazı önce
    rows.sort(key=lambda x: -x[0])
    return [{"title": r["baslik"], "url": f"{BASE}/yazi/{r['id']}.html", "date": r.get("tarih")} for _, r in rows[:limit]]


def for_draft(brief, draft, gap_type, subjects, inventory=None):
    """Başlık, meta açıklaması, anahtar kelimeler, arama niyeti ve ilgili içerik önerisi. Yayın ve siteye yazma yok."""
    title = (draft.get("seo_title") or "").strip()
    phrase = brief.get("seo_phrase") or ""
    words = [phrase] + agrovoc_tr(subjects) + [w for w in phrase.split() if len(w) > 3]
    keywords = list(dict.fromkeys(w.strip() for w in words if w and w.strip()))[:8]
    checks = []
    if len(title) > 60:
        checks.append(f"başlık {len(title)} karakter (arama sonuçlarında 60'tan sonrası kesilebilir)")
    if phrase and phrase.split()[0].lower() not in title.lower():
        checks.append(f"başlıkta ana ifade ('{phrase.split()[0]}') geçmiyor")
    return {"title": title, "title_length": len(title), "meta_description": meta_description(draft.get("draft")),
            "keywords": keywords, "search_intent": INTENT.get(gap_type, "bilgi"),
            "related_content": related(inventory, subjects, title), "checks": checks,
            "note": "Öneridir; canlı siteye yazılmaz, editör uygular."}
