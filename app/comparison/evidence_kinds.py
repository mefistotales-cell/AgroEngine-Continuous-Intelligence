"""Kanıtı dört kategoride ayırır: olay, bilimsel, ekonomik, Türkiye.

Bir kategorinin dolu olması diğerini doğrulamaz: bulunan bilimsel yayın haberdeki olayı doğrulamış sayılmaz,
olay kanıtı ekonomik getiriyi göstermez. Boş kategori "kanıt gerekli" olarak açıkça gösterilir.
"""
from app.comparison.decision import ANSWERED

KINDS = ("olay", "bilimsel", "ekonomik", "türkiye")
LABELS = {"olay": "Olay kanıtı (gelişme gerçekten oldu mu?)",
          "bilimsel": "Bilimsel kanıt (aynı konudaki araştırma; olayı doğrulamaz)",
          "ekonomik": "Ekonomik kanıt (maliyet ve getiri)",
          "türkiye": "Türkiye kanıtı (Türkiye'deki durum ve engel)"}
MISSING = "kanıt gerekli"


def _answered(ds, key):
    item = (ds or {}).get(key) or {}
    if item.get("status") != ANSWERED:
        return []
    src = item.get("source") or []
    return [src] if isinstance(src, str) else list(src)


def classify(gap, card=None):
    """Eksik (ve varsa öneri kartı) için kategori → kaynak listesi. Saf fonksiyon."""
    science = sorted({p["url"] for p in gap.get("scientific_evidence") or [] if p.get("url")})
    turkey_primary = list(gap.get("turkey_primary_sources") or [])
    evidence = [u for u in gap.get("evidence") or [] if u not in science]
    ds = (card or {}).get("decision_support") or {}
    if gap.get("type") == "indicator_behind":
        # Gösterge karşılaştırması (ör. FAOSTAT) Türkiye'nin durumunu gösterir; bir olay değildir.
        event, turkey = [], evidence + turkey_primary
    else:
        event, turkey = evidence, turkey_primary
    economic = _answered(ds, "investment") + _answered(ds, "farmer_gain")
    turkey += _answered(ds, "why_not")
    dedup = lambda xs: list(dict.fromkeys(xs))
    return {"olay": dedup(event), "bilimsel": science, "ekonomik": dedup(economic), "türkiye": dedup(turkey)}


def lines(kinds):
    """Taslak issue'su için Markdown satırları."""
    out = ["### Kanıt kategorileri"]
    for k in KINDS:
        srcs = kinds.get(k) or []
        out.append(f"- **{LABELS[k]}:** " + (", ".join(srcs) if srcs else f"_{MISSING}_"))
    return out
