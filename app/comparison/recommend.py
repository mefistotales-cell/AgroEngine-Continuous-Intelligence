"""V9 PR D — Eksiklerden öneri kartları. Taslaktır; editör tamamlar ve onaylar. Yayın yoktur.

İlkeler:
  - Kanıtı zayıf eksikten (tek alan adı) öneri üretilmez: "öneri için kanıt yetersiz".
  - Maliyet ve fayda yalnızca editörün verdiği kaynaklı varsayımlarla hesaplanır
    (policy.scenario; düşük/orta/yüksek). Varsayım yoksa alanlar "belirlenmedi" kalır.
  - Sorumlu kurumlar ve pilot şablonu konuya göre önerilir; sayı uydurulmaz.
"""
import json
from pathlib import Path

from app import policy

STATUS_READY = "taslak_öneri"
STATUS_WEAK = "öneri için kanıt yetersiz"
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
RISK_CHECKLIST = [
    "Dünyadaki örnek Türkiye'nin iklim, toprak ve işletme ölçeğine uyuyor mu?",
    "Küçük üretici uygulamaya erişebilir mi, yoksa yalnızca büyük işletmeler mi yararlanır?",
    "Bakım, yedek parça, uzman ve altyapı ihtiyacı karşılanabilir mi?",
    "Kim kazanır, kim kaybeder? Tüketici fiyatı ve kamu bütçesi etkisi nedir?",
    "Uygulama başka ülkelerde başarısız olduysa nedenleri nelerdir?",
]


def playbook(gap):
    if gap.get("metric") in METRIC_PLAYBOOK:
        return METRIC_PLAYBOOK[gap["metric"]]
    return TOPIC_PLAYBOOK.get(gap.get("topic"), DEFAULT_PLAYBOOK)


def scenarios(assumptions):
    """Editörün kaynaklı varsayımlarından düşük/orta/yüksek senaryo; varsayım yoksa None."""
    if not assumptions:
        return None
    for key in ("cost", "share", "reduction", "source"):
        if key not in assumptions:
            raise ValueError("Senaryo varsayımı eksik: " + key)
    if not str(assumptions["source"]).startswith("https://"):
        raise ValueError("Senaryo varsayımı kaynak gerektirir")
    reduction = assumptions["reduction"]
    if not isinstance(reduction, dict) or set(reduction) != {"low", "mid", "high"}:
        raise ValueError("reduction: low/mid/high gerekli")
    out = {level: policy.scenario(assumptions["cost"], assumptions["share"], reduction[level], assumptions.get("extra", 0))
           for level in ("low", "mid", "high")}
    return {"levels": out, "source": assumptions["source"], "label": "varsayım — gerçek tahmin değildir"}


def success_metric(gap):
    if gap.get("metric"):
        return f"{gap['metric']} göstergesinde Türkiye–dünya farkının pilot bölgede daralması (aynı birim, dönem ve yöntemle ölçülür)"
    return "Pilot öncesi ve sonrası aynı yöntemle ölçülen verim, maliyet veya kayıp oranı; ölçüt editörce belirlenir"


def card(gap, assumptions=None):
    if gap.get("weak_evidence") or gap.get("evidence_domains", 0) < 2:
        return {"gap_id": gap["id"], "status": STATUS_WEAK, "gap_title": gap["title"],
                "needed": "En az iki farklı yayıncıdan bağımsız kanıt", "evidence": gap["evidence"],
                "requires_editor": True, "publishable": False}
    action, actors = playbook(gap)
    subjects = ", ".join(gap.get("subjects") or []) or NOT_SET
    region = "Çukurova (Adana, Mersin, Hatay, Osmaniye)" if gap.get("cukurova_priority") else NOT_SET
    sim = scenarios(assumptions)
    return {
        "gap_id": gap["id"],
        "status": STATUS_READY,
        "gap_title": gap["title"],
        "gap_type": gap["type"],
        "confidence": gap["confidence"],
        "what": action,
        "who": actors,
        "cost_range": sim["levels"] if sim else NOT_SET,
        "expected_benefit": {level: v["net_saving"] for level, v in sim["levels"].items()} if sim else NOT_SET,
        "scenario_source": sim["source"] if sim else None,
        "risks_and_counterarguments": list(RISK_CHECKLIST),
        "pilot": {
            "subject": subjects,
            "region": region,
            "participants": NOT_SET,
            "duration": "bir üretim sezonu (editör teyit eder)",
            "success_metric": success_metric(gap),
        },
        "evidence": gap["evidence"],
        "assumption_label": "Taslak öneri: şablondan üretildi, kanıtlarla editör tarafından tamamlanır.",
        "requires_editor": True,
        "publishable": False,
    }


def run(output, assumptions=None):
    """gaps-report.json → recommendations.json. assumptions: {gap_id: senaryo varsayımı}."""
    p = Path(output)
    gaps_path = p / "gaps-report.json"
    gaps = json.loads(gaps_path.read_text())["gaps"] if gaps_path.exists() else []
    assumptions = assumptions or {}
    cards = [card(g, assumptions.get(g["id"])) for g in gaps if g.get("status") == "open"]
    report = {"cards": cards,
              "counts": {"ready": sum(c["status"] == STATUS_READY for c in cards),
                         "weak": sum(c["status"] == STATUS_WEAK for c in cards)},
              "publish_enabled": False}
    (p / "recommendations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({**report["counts"], "publish_enabled": False}))
    return report


if __name__ == "__main__":
    import sys
    run(sys.argv[1] if len(sys.argv) > 1 else "pilot-output")
