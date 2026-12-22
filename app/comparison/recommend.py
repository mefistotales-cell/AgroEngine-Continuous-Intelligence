"""V9 PR D — Eksiklerden öneri kartları. Taslaktır; editör tamamlar ve onaylar. Yayın yoktur.

İlkeler:
  - Kanıtı zayıf eksikten (tek alan adı) öneri üretilmez: "öneri için kanıt yetersiz".
  - Maliyet ve fayda yalnızca editörün verdiği kaynaklı varsayımlarla hesaplanır
    (policy.scenario; düşük/orta/yüksek). Varsayım yoksa alanlar "belirlenmedi" kalır.
  - Sorumlu kurumlar ve pilot şablonu konuya göre önerilir; sayı uydurulmaz.
"""
import argparse
import json
import re
from decimal import Decimal
from pathlib import Path

from app import policy
from app.comparison.decision import answers as decision_answers
from app.comparison.gaps import valid_source

STATUS_READY = "taslak_öneri"
STATUS_WEAK = "öneri için kanıt yetersiz"
STATUS_NEEDS_TARGET = "taslak_öneri — sayısal hedef eksik"
CURRENCIES = {"TRY", "USD", "EUR"}
PERIOD = re.compile(r"^\d{4}(?:-(?:Q[1-4]|0[1-9]|1[0-2]))?$")
GAP_CLOSE_SHARE = Decimal("0.25")  # gösterge eksiklerinde pilot hedefi: farkın %25'i kapanır
NOT_SET = "belirlenmedi"

# Konu → (ne yapılmalı, kimler). Şablon; editör somutlaştırır.
TOPIC_PLAYBOOK = {
    "technology": ("Teknolojinin Türkiye koşullarında (iklim, ölçek, bakım, maliyet) denendiği küçük bir saha denemesi",
                   ["üretici kooperatifi", "ziraat fakültesi / araştırma enstitüsü", "il tarım ve orman müdürlüğü"]),
    "machinery": ("Makinenin ortak kullanım (kooperatif veya makine parkı) modeliyle denenmesi",
                  ["üretici kooperatifi", "ziraat odası", "TKDK / kırsal kalkınma destekleri"]),
    "policy": ("Uygulamanın Türkiye mevzuatına uyarlanma seçeneklerinin ve bütçe etkisinin çıkarılması",
               ["Tarım ve Orman Bakanlığı", "TBMM ilgili komisyon", "üretici birlikleri"]),
    "inputs": ("Girdi kullanımını veya maliyetini düşüren yöntemin karşılaştırmalı deneme parselinde sınanması",
               ["üretici kooperatifi", "ziraat fakültesi", "girdi tedarikçileri"]),
    "feed": ("Yem maliyetini düşüren rasyon veya yerel yem kaynağının besici işletmelerinde denenmesi",
             ["besici birlikleri", "ziraat fakültesi zootekni bölümü", "il tarım ve orman müdürlüğü"]),
    "finance": ("Finansman modelinin (kredi, sigorta, garanti) uygulanabilirliğinin bankalar ve kooperatiflerle değerlendirilmesi",
                ["Ziraat Bankası / Tarım Kredi", "TARSİM", "Tarım ve Orman Bakanlığı"]),
    "science": ("Araştırma bulgusunun Türkiye'de tekrarlanması veya uyarlanması için proje başvurusu",
                ["TÜBİTAK", "ziraat fakülteleri", "TAGEM enstitüleri"]),
    "production": ("Üretim yönteminin örnek işletmelerde karşılaştırmalı olarak denenmesi",
                   ["üretici kooperatifi", "il tarım ve orman müdürlüğü", "ziraat odası"]),
}
METRIC_PLAYBOOK = {
    "crop_yield": ("Verim farkının nedenlerinin (çeşit, sulama, gübreleme, mekanizasyon) ayrıştırılması ve en etkili kalemle başlanması",
                   ["ziraat fakültesi", "TAGEM", "üretici kooperatifi"]),
    "milk_yield": ("Süt verimi farkında ırk, besleme ve sürü yönetimi paylarının ayrıştırılması",
                   ["besici birlikleri", "ziraat fakültesi zootekni bölümü", "Tarım ve Orman Bakanlığı"]),
    "irrigation_share": ("Basınçlı sulamaya geçiş için havza bazlı ihtiyaç ve maliyet çıkarılması",
                         ["DSİ", "sulama birlikleri / kooperatifleri", "Tarım ve Orman Bakanlığı"]),
    "fertilizer_cost": ("Gübre maliyetinde fiyat, kullanım miktarı ve verimlilik paylarının ayrıştırılması",
                        ["ziraat odası", "üretici kooperatifi", "Tarım ve Orman Bakanlığı"]),
    "feed_cost": ("Yem maliyetinde ithal girdi payının ve yerel alternatiflerin çıkarılması",
                  ["besici birlikleri", "TMO", "Tarım ve Orman Bakanlığı"]),
    "diesel_cost": ("Mazot giderini düşüren seçeneklerin (mazot desteği, enerji verimliliği, ortak makine) karşılaştırılması",
                    ["ziraat odası", "Tarım ve Orman Bakanlığı", "üretici kooperatifi"]),
}
DEFAULT_PLAYBOOK = ("Eksikliğin nedenlerinin kaynaklarla ayrıştırılması ve uygulanabilir seçeneklerin çıkarılması",
                    ["Tarım ve Orman Bakanlığı", "ziraat fakültesi", "üretici örgütleri"])
GENERAL_RISKS = [
    "Dünyadaki örnek Türkiye'nin iklim, toprak ve işletme ölçeğine uyuyor mu?",
    "Kim kazanır, kim kaybeder? Küçük üretici, tüketici fiyatı ve kamu bütçesi etkisi nedir?",
]
TOPIC_RISKS = {
    "technology": ["Bakım, yedek parça ve teknik servis üretim bölgesinde bulunuyor mu?",
                   "Veri ve bağlantı altyapısı (internet, GPS düzeltme sinyali) tarlada yeterli mi?",
                   "Teknoloji tek bir tedarikçiye bağımlılık yaratıyor mu?"],
    "machinery": ["Parsel büyüklüğü ve arazi eğimi makineye uygun mu?",
                  "Ortak kullanımda sezon içi sıra ve bakım sorumluluğu nasıl çözülür?",
                  "Makine kredisinin geri ödemesi ürün fiyatı düşerse çevrilebilir mi?"],
    "policy": ["Mevzuat değişikliği hangi kurumun yetkisinde ve ne kadar sürer?",
               "Destek bütçesi başka bir destek kaleminden mi kesilecek?",
               "Uygulama denetlenebilir mi, kötüye kullanım riski nedir?"],
    "inputs": ["Girdi azaltımı verim veya kaliteyi düşürür mü?",
               "Kalıntı ve ihracat standartlarıyla uyumlu mu?",
               "Girdi fiyatı kura bağlı mı; kur artışında hesap tutar mı?"],
    "feed": ["Yerel yem kaynağı yıl boyu ve aynı kalitede bulunur mu?",
             "Rasyon değişikliği süt verimini veya hayvan sağlığını etkiler mi?",
             "Yem fiyatı ithalata ve kura ne kadar bağlı?"],
    "finance": ["Faiz ve vade üreticinin nakit akışına (hasat dönemine) uyuyor mu?",
                "Teminat şartları küçük üreticiyi dışarıda bırakıyor mu?",
                "Kötü hasat yılında borç yapılandırma seçeneği var mı?"],
    "science": ["Araştırma sonucu tek bir deneme alanına mı dayanıyor; tekrarlandı mı?",
                "Deneme koşulları Türkiye'nin hangi bölgesinin iklim ve toprağına benziyor?",
                "Çıkar çatışması (finansman kaynağı) var mı?"],
    "production": ["Yöntem iş gücü ihtiyacını artırıyor mu; mevsimlik işçi bulunur mu?",
                   "Su kullanımı havzanın su bütçesine uygun mu?",
                   "Pazarda karşılığı var mı, fiyat farkı alınabiliyor mu?"],
}
METRIC_RISKS = {
    "crop_yield": ["Karşılaştırılan ülkede ürün ağırlıklı sulu mu, kuru mu yetiştiriliyor? (FAOSTAT verimi bu ayrımı yapmaz)",
                   "Verim farkının ne kadarı çeşitten, ne kadarı sulama ve gübrelemeden kaynaklanıyor?",
                   "Verim artışı birim maliyeti düşürüyor mu, yoksa girdi maliyeti daha hızlı mı artıyor?"],
    "milk_yield": ["Verim artışı hayvan sağlığı ve sürüde kalma süresini kısaltıyor mu?",
                   "Çiğ süt fiyatı artan yem maliyetini karşılıyor mu?"],
    "irrigation_share": ["Havzada ek sulama için su var mı?", "Elektrik maliyeti basınçlı sulamayı kârlı tutuyor mu?"],
    "fertilizer_cost": ["Fiyat farkı kur kaynaklı mı, vergi ya da dağıtım kaynaklı mı?"],
    "feed_cost": ["Fark ithal hammadde payından mı, aracı maliyetinden mi kaynaklanıyor?"],
    "diesel_cost": ["Fark vergiden mi, tüketim miktarından mı kaynaklanıyor?"],
}


def risks(gap):
    specific = METRIC_RISKS.get(gap.get("metric"), []) + TOPIC_RISKS.get(gap.get("topic"), [])
    if not specific:
        specific = ["Konuya özel risk soruları editörce eklenmeli."]
    return GENERAL_RISKS + specific


def playbook(gap):
    if gap.get("metric") in METRIC_PLAYBOOK:
        return METRIC_PLAYBOOK[gap["metric"]]
    return TOPIC_PLAYBOOK.get(gap.get("topic"), DEFAULT_PLAYBOOK)


def scenarios(assumptions):
    """Editörün kaynaklı varsayımlarından düşük/orta/yüksek senaryo; varsayım yoksa None.

    Zorunlu: cost, share, reduction{low,mid,high}, currency (TRY/USD/EUR), unit (ör. "kg", "da", "baş"),
    period (YYYY, YYYY-QN veya YYYY-AA), source (doğrulanabilir https adresi).
    """
    if not assumptions:
        return None
    for key in ("cost", "share", "reduction", "currency", "unit", "period", "source"):
        if key not in assumptions:
            raise ValueError("Senaryo varsayımı eksik: " + key)
    if not valid_source(assumptions["source"]):
        raise ValueError("Senaryo varsayımı geçerli bir kaynak gerektirir")
    if assumptions["currency"] not in CURRENCIES:
        raise ValueError("Para birimi TRY, USD veya EUR olmalı")
    if not PERIOD.match(str(assumptions["period"])):
        raise ValueError("Dönem YYYY, YYYY-QN veya YYYY-AA olmalı")
    if not isinstance(assumptions["unit"], str) or not assumptions["unit"].strip():
        raise ValueError("Birim gerekli")
    reduction = assumptions["reduction"]
    if not isinstance(reduction, dict) or set(reduction) != {"low", "mid", "high"}:
        raise ValueError("reduction: low/mid/high gerekli")
    unit = f"{assumptions['currency']}/{assumptions['unit']}"
    levels = {}
    for level in ("low", "mid", "high"):
        result = policy.scenario(assumptions["cost"], assumptions["share"], reduction[level], assumptions.get("extra", 0))
        levels[level] = {**result, "unit": unit, "currency": assumptions["currency"], "period": str(assumptions["period"])}
    return {"levels": levels, "source": assumptions["source"], "currency": assumptions["currency"],
            "unit": unit, "period": str(assumptions["period"]), "label": "varsayım — gerçek tahmin değildir"}


def pilot_target_specs(gap):
    """config/pilot_targets.json: ürüne ve koşula özel, kaynaklı hedef payları (ilk eşleşen birincil hedeftir)."""
    path = Path(__file__).resolve().parents[2] / "config/pilot_targets.json"
    targets = json.loads(path.read_text(encoding="utf-8")).get("targets", []) if path.exists() else []
    found = [s for s in targets if s["metric"] == gap.get("metric") and s["subject"] in (gap.get("subjects") or [])]
    for spec in found:
        if not valid_source(spec["source"]):
            raise ValueError("Pilot hedefi geçerli bir kaynak gerektirir")
    return found


def pilot_target_spec(gap):
    specs = pilot_target_specs(gap)
    return specs[0] if specs else None


def target(gap, assumptions=None):
    """Sayısal pilot hedefi. Gösterge eksiğinde kural: farkın %25'i kapanır. Diğerlerinde editör verir."""
    if gap.get("type") == "indicator_behind" and gap.get("turkey_value") and gap.get("world_value"):
        base, world = Decimal(gap["turkey_value"]), Decimal(gap["world_value"])
        spec = pilot_target_spec(gap)
        share = Decimal(str(spec["share"])) if spec else GAP_CLOSE_SHARE
        goal = base + (world - base) * share
        result = {"metric": gap["metric"], "baseline": str(base), "target": format(goal.quantize(Decimal("0.1")).normalize(), "f"),
                  "unit": gap.get("unit"), "period": gap.get("period"), "reference": gap.get("comparison_world_region")}
        if spec:
            pct = lambda s: format((Decimal(str(s)) * 100).normalize(), "f")
            by_condition = [{"condition": s.get("condition"), "share": str(s["share"]),
                             "target": format((base + (world - base) * Decimal(str(s["share"]))).quantize(Decimal("0.1")).normalize(), "f"),
                             "rationale": s["rationale"], "source": s["source"],
                             "review_status": s.get("review_status", "editör onayı bekliyor")}
                            for s in pilot_target_specs(gap)]
            return result | {"rule": f"farkın %{pct(share)}'i kapanır — {spec['rationale']}",
                             "source": spec["source"], "default": False, "condition": spec.get("condition"),
                             "review_status": spec.get("review_status", "editör onayı bekliyor"),
                             "by_condition": by_condition}
        return result | {"rule": "varsayılan kural: farkın %25'i kapanır (ürüne ve koşula özel hedef girilmedi)",
                         "source": "varsayılan kural", "default": True}
    given = (assumptions or {}).get("target")
    if not given:
        return None
    for key in ("metric", "baseline", "target", "unit", "source"):
        if key not in given:
            raise ValueError("Hedef alanı eksik: " + key)
    if not valid_source(given["source"]):
        raise ValueError("Hedef geçerli bir kaynak gerektirir")
    Decimal(str(given["baseline"])), Decimal(str(given["target"]))
    return {k: str(given[k]) for k in ("metric", "baseline", "target", "unit", "source")} | {"rule": "editör hedefi"}


def card(gap, assumptions=None):
    if gap.get("weak_evidence") or gap.get("evidence_domains", 0) < 2:
        return {"gap_id": gap["id"], "status": STATUS_WEAK, "gap_title": gap["title"],
                "needed": "En az iki farklı yayıncıdan bağımsız kanıt", "evidence": gap["evidence"],
                "requires_editor": True, "publishable": False}
    action, actors = playbook(gap)
    subjects = ", ".join(gap.get("subjects") or []) or NOT_SET
    region = "Çukurova (Adana, Mersin, Hatay, Osmaniye)" if gap.get("cukurova_priority") else NOT_SET
    sim = scenarios((assumptions or {}).get("scenario"))
    goal = target(gap, assumptions)
    independence = (assumptions or {}).get("independence") or {}
    confirmed = independence.get("confirmed") is True and bool(str(independence.get("note", "")).strip())
    confidence = gap.get("confidence_if_independence_confirmed", gap["confidence"]) if confirmed else gap["confidence"]
    decision = decision_answers(gap, assumptions, sim, goal, actors,
                                region if region != NOT_SET else None, confirmed)
    return {
        "gap_id": gap["id"],
        "status": STATUS_READY if goal else STATUS_NEEDS_TARGET,
        "gap_title": gap["title"],
        "gap_type": gap["type"],
        "confidence": confidence,
        "independence": {"confirmed": confirmed, "note": independence.get("note") if confirmed else gap.get("independence", "editör doğrulamalı"),
                         "publishers": gap.get("evidence_publishers", [])},
        "what": action,
        "who": actors,
        "cost_range": sim["levels"] if sim else NOT_SET,
        "expected_benefit": {lvl: {"value": v["net_saving"], "unit": v["unit"], "period": v["period"]}
                             for lvl, v in sim["levels"].items()} if sim else NOT_SET,
        "scenario_source": sim["source"] if sim else None,
        "risks_and_counterarguments": risks(gap),
        "pilot": {
            "subject": subjects,
            "region": region,
            "participants": NOT_SET,
            "duration": "bir üretim sezonu (editör teyit eder)",
            "success_target": goal or NOT_SET,
        },
        # Karar destek: altı soru; kanıtsız sorular "kanıt gerekli" ve gereken bilgiyle döner.
        "decision_support": decision,
        "missing": ([] if goal else ["sayısal başarı hedefi (assumptions.target)"])
                   + (["ürüne ve koşula özel pilot hedefi (config/pilot_targets.json)"] if goal and goal.get("default") else [])
                   + ([f"Türkiye değerinin ikinci kaynakla tutarlılığı: {gap['turkey_value_check']}"]
                      if gap.get("turkey_value_check") not in (None, "tutarlı") else [])
                   + [f"cevap: {q}" for q in decision["unanswered"]],
        "evidence": gap["evidence"],
        "assumption_label": "Taslak öneri: şablondan üretildi, kanıtlarla editör tarafından tamamlanır.",
        "requires_editor": True,
        "publishable": False,
    }


def load_assumptions(path):
    """config/scenario_assumptions.json: {"assumptions": {gap_id: {"scenario", "target", "independence"}}}."""
    if path is None:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("assumptions"), dict):
        raise ValueError("Varsayım dosyası {\"assumptions\": {...}} biçiminde olmalı")
    return data["assumptions"]


def editor_history(knowledge_db):
    """Bilgi hazinesinden eksik başına en son editör kararı (onay / ret) ve gerekçesi."""
    if not knowledge_db:
        return {}
    from app import knowledge
    out = {}
    for e in knowledge.latest(knowledge_db, kinds=("recommendation_outcome",)):
        p = e["payload"]
        if e.get("origin") == "editor" and str(p.get("status", "")).startswith("editör"):
            out[p["gap_id"]] = {"status": p["status"], "reason": p.get("reason"), "at": p.get("at"), "issue": p.get("issue")}
    return out


def run(output, assumptions=None, knowledge_db=None):
    """gaps-report.json → recommendations.json. assumptions: {gap_id: {"scenario", "target", "independence"}}."""
    p = Path(output)
    gaps_path = p / "gaps-report.json"
    if not gaps_path.exists():
        raise FileNotFoundError(f"Girdi dosyası yok: {gaps_path} (önce app.comparison.gaps çalıştırılmalı)")
    data = json.loads(gaps_path.read_text())
    if not isinstance(data.get("gaps"), list):
        raise ValueError("gaps-report.json içinde 'gaps' listesi yok")
    assumptions = assumptions or {}
    cards = [card(g, assumptions.get(g["id"])) for g in data["gaps"] if g.get("status") == "open"]
    history = editor_history(knowledge_db)
    for c in cards:
        if c["gap_id"] in history:
            c["editor_history"] = history[c["gap_id"]]  # önceki karar: tekrar önerirken editör görür
    report = {"cards": cards,
              "counts": {"ready": sum(c["status"] == STATUS_READY for c in cards),
                         "needs_target": sum(c["status"] == STATUS_NEEDS_TARGET for c in cards),
                         "weak": sum(c["status"] == STATUS_WEAK for c in cards)},
              "publish_enabled": False}
    (p / "recommendations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({**report["counts"], "publish_enabled": False}))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Eksiklerden taslak öneri kartları")
    parser.add_argument("output", nargs="?", default="pilot-output")
    parser.add_argument("--assumptions", help="Senaryo, hedef ve bağımsızlık varsayımları (JSON)")
    parser.add_argument("--knowledge", help="Bilgi hazinesi (research.duckdb): geçmiş editör kararları kartlara eklenir")
    args = parser.parse_args(argv)
    return run(args.output, load_assumptions(args.assumptions), args.knowledge)


if __name__ == "__main__":
    main()
