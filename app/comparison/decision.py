"""Karar destek: her öneri altı soruya cevap verir. Cevap kanıtla gelir; kanıt yoksa "kanıt gerekli" yazılır.

Sorular:
  1. Hangi sorunu, hangi nedeni çözüyor?
  2. Türkiye'de neden uygulanmıyor?
  3. Çiftçiye ne kazandırabilir?
  4. Hangi kurumlar sorumluluk almalı?
  5. Türkiye'nin hangi bölgesinde, nasıl denenebilir?
  6. Başarısız olma ihtimali nedir?

Maliyet zorunlu soru değildir (editör yönü, 22 Aralık 2026): zamana ve yere göre değişir. Kaynaklı hesap varsa "economics"
alanında gösterilir; olmaması öneriyi eksik ya da riskli yapmaz.

Başarısızlık ihtimali sayısal olasılık olarak uydurulmaz; kanıt durumuna göre belirsizlik düzeyi ve gerekçeleri verilir.
"""
from decimal import Decimal, InvalidOperation

from app.comparison.gaps import valid_source

QUESTIONS = [
    ("problem", "Hangi sorunu, hangi nedeni çözüyor?"),
    ("why_not", "Türkiye'de neden uygulanmıyor?"),
    ("farmer_gain", "Çiftçiye ne kazandırabilir?"),
    ("institutions", "Hangi kurumlar sorumluluk almalı?"),
    ("cukurova_pilot", "Türkiye'nin hangi bölgesinde, nasıl denenebilir?"),
    ("failure", "Başarısız olma ihtimali nedir?"),
]
ANSWERED = "cevaplandı"
TEMPLATE = "taslak (şablon)"
NEEDS = "kanıt gerekli"
CURRENCIES = {"TRY", "USD", "EUR"}

# Doğrulanması gereken engel hipotezleri; cevap değil, araştırma yönü.
BARRIERS = {
    "technology": ["yüksek ilk yatırım", "küçük ve parçalı arazi", "teknik servis ve yedek parça eksikliği",
                   "üretici eğitimi ve danışmanlık eksikliği", "destek programlarının kapsamı dışında kalması"],
    "machinery": ["makine fiyatı ve kredi koşulları", "parsel büyüklüğü", "ortak kullanım modelinin yaygın olmaması"],
    "policy": ["mevzuat eksikliği", "bütçe önceliği", "kurumlar arası yetki dağınıklığı", "denetim kapasitesi"],
    "inputs": ["girdi fiyatlarının kura bağlılığı", "toprak analizi ve danışmanlık eksikliği", "alışkanlık ve risk algısı"],
    "feed": ["yem hammaddesinde ithalat bağımlılığı", "kaba yem üretiminin yetersizliği", "işletme ölçeği"],
    "finance": ["faiz ve teminat koşulları", "nakit akışı ile vade uyumsuzluğu", "sigorta kapsamı"],
    "science": ["araştırma sonuçlarının sahaya aktarılmaması", "yayım (extension) hizmetlerinin zayıflığı", "proje finansmanı"],
    "production": ["iş gücü maliyeti ve bulunabilirliği", "su kısıtı", "pazarda fiyat farkı alınamaması"],
}
METRIC_BARRIERS = {
    "crop_yield": ["sertifikalı tohum kullanımı", "sulama ve gübreleme yönetimi", "mekanizasyon düzeyi"],
    "milk_yield": ["ırk yapısı", "kaliteli kaba yem", "sürü yönetimi ve hayvan sağlığı"],
    "irrigation_share": ["su kaynağı ve altyapı", "basınçlı sulama yatırım maliyeti", "enerji maliyeti"],
}


def _sourced(item, fields):
    """Editör girdisi: alanlar ve geçerli kaynak zorunlu."""
    if not item:
        return None
    for key in (*fields, "source"):
        if key not in item or item[key] in (None, ""):
            raise ValueError("Karar destek girdisi eksik: " + key)
    if not valid_source(item["source"]):
        raise ValueError("Karar destek girdisi geçerli bir kaynak gerektirir")
    return item


def _decimal(value, name):
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{name} sayı olmalı")
    if not number.is_finite() or number < 0:
        raise ValueError(f"{name} negatif olmayan bir sayı olmalı")
    return number


def investment(assumption):
    item = _sourced(assumption, ("capex", "currency", "unit", "period"))
    if not item:
        return None
    if item["currency"] not in CURRENCIES:
        raise ValueError("Para birimi TRY, USD veya EUR olmalı")
    capex = _decimal(item["capex"], "capex")
    opex = _decimal(item.get("opex", 0), "opex")
    return {"capex": str(capex), "opex_per_year": str(opex), "currency": item["currency"], "unit": item["unit"],
            "period": str(item["period"]), "source": item["source"]}


def payback(inv, sim):
    """Basit geri ödeme süresi (yıl, iskontosuz). Yalnızca aynı para birimi ve birimde, orta senaryoda."""
    if not inv or not sim:
        return None
    mid = sim["levels"]["mid"]
    if inv["currency"] != sim["currency"] or f"{inv['currency']}/{inv['unit']}" != sim["unit"]:
        return {"status": "hesaplanamadı", "reason": "Yatırım ve fayda aynı para birimi ve birimde değil"}
    net = Decimal(mid["net_saving"]) - Decimal(inv["opex_per_year"])
    if net <= 0:
        return {"status": "geri ödemez", "reason": "Orta senaryoda yıllık net fayda işletme giderini karşılamıyor"}
    years = (Decimal(inv["capex"]) / net).quantize(Decimal("0.1"))
    return {"status": "hesaplandı", "years": str(years), "basis": "orta senaryo, iskontosuz basit geri ödeme"}


def uncertainty(gap, answered_count, independence_confirmed, has_target):
    """Başarısızlık riski için belirsizlik düzeyi; olasılık sayısı üretmez."""
    reasons = []
    if not independence_confirmed:
        reasons.append("kaynak bağımsızlığı doğrulanmadı")
    if gap.get("confidence") == "düşük":
        reasons.append("kanıt güveni düşük")
    if gap.get("absence_signal_only"):
        reasons.append("Türkiye'de uygulama olmadığı yalnızca bulunamamaya dayanıyor")
    if not has_target:
        reasons.append("sayısal başarı hedefi yok")
    if answered_count < 4:
        reasons.append(f"altı sorudan yalnızca {answered_count} tanesi kanıtla cevaplandı")
    level = "yüksek" if len(reasons) >= 3 else "orta" if reasons else "düşük"
    return level, reasons


def answers(gap, assumptions, sim, goal, actors, region, independence_confirmed):
    a = assumptions or {}
    why = _sourced(a.get("why_not"), ("text",))
    inv = investment(a.get("investment"))
    failure_note = _sourced(a.get("failure_note"), ("text",))
    out = {}

    problem = _sourced(a.get("problem"), ("text",))
    if problem:
        out["problem"] = {"status": ANSWERED, "answer": problem["text"], "source": problem["source"]}
    elif gap.get("type") == "indicator_behind":
        out["problem"] = {"status": ANSWERED, "answer": gap["title"], "source": gap["evidence"]}
    else:
        out["problem"] = {"status": NEEDS, "needed": "Çiftçinin yaşadığı sorunu ve nedenini gösteren kaynak"}

    if why:
        out["why_not"] = {"status": ANSWERED, "answer": why["text"], "source": why["source"]}
    else:
        hypotheses = METRIC_BARRIERS.get(gap.get("metric"), []) + BARRIERS.get(gap.get("topic"), [])
        out["why_not"] = {"status": NEEDS, "hypotheses_to_verify": hypotheses or ["engel hipotezleri editörce eklenmeli"],
                          "needed": "Türkiye'deki engeli gösteren kaynak (kurum raporu, üretici görüşmesi, saha araştırması)"}

    if sim:
        mid = sim["levels"]["mid"]
        out["farmer_gain"] = {"status": ANSWERED,
                              "answer": f"Orta senaryoda {mid['net_saving']} {sim['unit']} ({sim['period']}); "
                                        f"aralık {sim['levels']['low']['net_saving']}–{sim['levels']['high']['net_saving']} {sim['unit']}",
                              "label": "varsayım — gerçek tahmin değildir", "source": sim["source"]}
    else:
        out["farmer_gain"] = {"status": NEEDS, "needed": "Verim, kalite, su, iş gücü, kayıp ya da gider etkisini gösteren kaynak (assumptions.scenario)"}

    ekonomi = None
    econ = a.get("economics")
    if econ:
        from app.economics import analyze
        result = analyze(econ)
        r, u = result["result"], result["uncertainty"]
        irr_text = "hesaplanamadı" if r["irr"] is None else f"%{r['irr'] * 100:.1f}"
        pb_text = "ömür içinde geri ödemez" if r["payback_years"] is None else f"{r['payback_years']} yıl"
        ekonomi = {
            "status": ANSWERED,
            "answer": (f"İlk yatırım {result['inputs']['capex']['value']:g} {result['currency']}/{result['unit']}; "
                       f"yıllık net fayda {r['annual_benefit']:g}; NBD {r['npv']:g}; İVO {irr_text}; geri ödeme {pb_text} "
                       f"(hesaplanan). Belirsizlik: NBD P10–P90 {u['npv_p10']:g} – {u['npv_p90']:g}; "
                       f"senaryoların %{u['share_npv_positive'] * 100:.0f}'inde NBD pozitif (varsayım aralıklarına dayalı)."),
            "economics": result, "source": sorted({p["source"] for p in result["inputs"].values()})}
        if not sim:
            out["farmer_gain"] = {"status": ANSWERED,
                                  "answer": f"Yıllık net fayda {r['annual_benefit']:g} {result['currency']}/{result['unit']} (hesaplanan)",
                                  "label": "ölçülmüş: " + (", ".join(result["measured_inputs"]) or "yok") +
                                           "; varsayım: " + (", ".join(result["assumed_inputs"]) or "yok"),
                                  "source": ekonomi["source"]}
    elif inv:
        pb = payback(inv, sim)
        ekonomi = {"status": ANSWERED,
                   "answer": f"İlk yatırım {inv['capex']} {inv['currency']}/{inv['unit']}, yıllık işletme gideri "
                             f"{inv['opex_per_year']} {inv['currency']}/{inv['unit']} ({inv['period']})",
                   "payback": pb, "source": inv["source"]}

    out["institutions"] = {"status": TEMPLATE, "answer": actors,
                           "needed": "Kurum yetkisinin güncel resmi kaynakla doğrulanması"}

    if goal and region:
        out["cukurova_pilot"] = {"status": ANSWERED,
                                 "answer": f"{region}; bir üretim sezonu; hedef: {goal['metric']} {goal['baseline']} → "
                                           f"{goal['target']} {goal.get('unit') or ''}".strip(),
                                 "source": goal.get("source")}
    else:
        missing = [m for m, ok in (("sayısal hedef", goal), ("Çukurova ürünü / bölge", region)) if not ok]
        out["cukurova_pilot"] = {"status": NEEDS, "needed": "Eksik: " + ", ".join(missing)}

    answered_count = sum(v["status"] == ANSWERED for v in out.values())
    level, reasons = uncertainty(gap, answered_count, independence_confirmed, bool(goal))
    failure = {"status": ANSWERED, "answer": f"Belirsizlik düzeyi: {level}", "reasons": reasons,
               "note": "Sayısal olasılık verilmez; düzey kanıt durumundan çıkarılır."}
    if failure_note:
        failure["editor_assessment"] = {"text": failure_note["text"], "source": failure_note["source"]}
    out["failure"] = failure

    ordered = [{"key": key, "question": question, **out[key]} for key, question in QUESTIONS]
    complete = sum(item["status"] == ANSWERED for item in ordered)
    return {"questions": ordered, "answered": complete, "total": len(QUESTIONS),
            "unanswered": [item["question"] for item in ordered if item["status"] != ANSWERED],
            **({"economics": ekonomi} if ekonomi else {})}
