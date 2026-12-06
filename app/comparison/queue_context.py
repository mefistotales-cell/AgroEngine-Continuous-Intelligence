"""V9 PR F — İnceleme kuyruğuna karar destek bağlamı: Türkiye karşılığı, ilgili eksik, öneri potansiyeli.

Saf fonksiyonlar; ağ ve yazma yoktur. Girdi dosyaları yoksa sütunlar "İncelenmedi" olarak kalır.
"""
from app.comparison.gaps import PRACTICE_TOPICS, tr
from app.comparison.match import products

READY = "taslak_öneri"


def index(comparison=None, gaps=None, cards=None):
    comparison_by_url = {row.get("world_url"): row for row in (comparison or {}).get("matches", [])}
    open_gaps = [g for g in (gaps or {}).get("gaps", []) if g.get("status") == "open"]
    card_by_gap = {c["gap_id"]: c for c in (cards or {}).get("cards", [])}
    return {"comparison": comparison_by_url, "gaps": open_gaps, "cards": card_by_gap,
            "available": comparison is not None}


def related_gap(item, ctx):
    subjects = products(item)
    for gap in ctx["gaps"]:
        if subjects & set(gap.get("subjects") or []):
            return gap
    return None


def counterpart(item, ctx):
    if item.get("region") == "Türkiye":
        return "—"
    if not ctx["available"]:
        return "İncelenmedi"
    row = ctx["comparison"].get(item.get("url"))
    if not row:
        return "İncelenmedi"
    if row.get("matches"):
        first = row["matches"][0]
        return {"text": "Var", "url": first["url"], "title": first.get("title") or "Türkiye karşılığı"}
    return "Bulunamadı (yokluk kanıtı değil)"


def potential(item, ctx):
    """(etiket, açıklama). Yüksek: hazır öneri kartı olan bir eksikle ilgili; orta: zayıf kanıtlı eksik
    ya da Türkiye karşılığı olmayan uygulama haberi; düşük: diğerleri."""
    gap = related_gap(item, ctx)
    if gap:
        card = ctx["cards"].get(gap["id"], {})
        ready = card.get("status") == READY
        label = "yüksek" if ready else "orta"
        state = "öneri kartı hazır" if ready else "öneri için kanıt gerekli"
        subject = ", ".join(tr(s) for s in gap.get("subjects") or [])
        return label, f"{subject} eksiği; {state}"
    if item.get("region") != "Türkiye":
        row = ctx["comparison"].get(item.get("url"))
        if row and not row.get("matches") and row.get("topic") in PRACTICE_TOPICS:
            return "orta", "Türkiye karşılığı bulunamadı; olası uygulama eksiği"
    return "düşük", "ilgili eksik yok"


def gaps_section(ctx, limit=5):
    """Kuyruğun sonunda: Çukurova öncelikli açık eksikler ve altı karar sorusundan kaçının cevaplı olduğu."""
    lines = []
    if not ctx["gaps"]:
        return lines
    lines += ["", "## Türkiye eksikleri (karar destek)",
              "| Eksik | Güven | Kanıt yayıncısı | Öneri durumu | Altı sorudan cevaplı |",
              "| --- | --- | --- | --- | --- |"]
    for gap in ctx["gaps"][:limit]:
        card = ctx["cards"].get(gap["id"], {})
        decision = card.get("decision_support") or {}
        answered = f"{decision['answered']}/{decision['total']}" if decision else "—"
        status = card.get("status", "kart yok")
        publishers = ", ".join(gap.get("evidence_publishers") or [])
        lines.append("| " + " | ".join(cell.replace("|", "/") for cell in
                                       (gap["title"], gap["confidence"], publishers, status, answered)) + " |")
    return lines
