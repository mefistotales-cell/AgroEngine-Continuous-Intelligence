"""Altın değerlendirme seti: konu sınıflandırma, tarım süzgeci ve taslak denetimi elle etiketlenmiş örneklerle ölçülür.

Model çağırmaz; sonuç belirlenimci. Her bölüm için doğruluk eşiğin altına düşerse çıkış kodu 1 (regresyon).
Çıktı: GOLDEN {...} satırları ve hatalı örnekler.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.category_map import classify_topic, is_agricultural  # noqa: E402
from app.comparison.draft import CONCLUSION, EXPECTED, NO_EVIDENCE, OUTLINE, TURKEY, check_draft  # noqa: E402

EXCERPT = "Bitkisel verim (buğday, 2023): Türkiye 3219.9 kg/ha; İtalya 3691.7 kg/ha."
PAD = ("Bu bölüm kaynaklardaki bilgiyi Türkiye'deki üretim koşulları, işletme yapısı, girdi maliyetleri ve pazar "
       "erişimi açısından ayrıntılı olarak tartışır; belirsizlikler açıkça belirtilir. ") * 3
REGIONS_TEXT = ("Akdeniz ve Çukurova uygun; Ege ve Marmara koşullu; İç Anadolu su nedeniyle sınırlı; Karadeniz, "
                "Doğu Anadolu ve Güneydoğu Anadolu ayrıca değerlendirilmeli; buğday ekim alanı ve sulama durumu dikkate alınmalı [1]. ")
# Kaynak olmayan durumda dürüst yazım: bölge değerlendirmesi uydurulmaz (editör kararı, 8 Aralık 2026).
NO_REGION_SOURCE = ("Türkiye'de bölge uygunluğu için kaynak bulunamadı; Çukurova için gereken veri TÜİK ve TAGEM'den "
                    "toplanmalı. ")
FILL = ("senaryo: Uygulama Çukurova'da benimsenirse üreticinin verimi artabilir, girdi kullanımı azalabilir ve gelir "
        "dalgalanması düşebilir. Önerilen karar: bir üretici birliğiyle saha denemesi tasarlanmalı; eksik kanıt olarak "
        "maliyet ve verim kayıtları toplanmalı; güven düzeyi orta, çünkü Türkiye verisi sınırlı. ")


def draft_case(case):
    headings = list(OUTLINE)
    if case.get("drop_heading") is not None:
        headings.pop(case["drop_heading"])
    body = []
    for h in headings:
        body.append(f"## {h}")
        if h == OUTLINE[0]:
            body.append(case["extra"] if case.get("cite", True) else case["extra"].replace("[1]", ""))
        elif h in (EXPECTED, CONCLUSION):
            body.append("Kısa." if case.get("short_conclusion") else FILL * 3)
        elif h == TURKEY:
            if case.get("no_region_source"):
                body.append(NO_REGION_SOURCE * 4)
            else:
                body.append(REGIONS_TEXT.replace(" [1]", "") * 4
                            if case.get("uncited_regions") or not case.get("cite", True) else REGIONS_TEXT * 4)
        elif h != "Kaynaklar":
            body.append(("Bkz. kaynak [1]. " if case.get("cite", True) else "") +
                        ("" if case.get("omit_no_evidence") else NO_EVIDENCE + ".") + " " + PAD)
    result = {"draft": "\n".join(body), "seo_title": case.get("seo_title", "Buğday verimi: Türkiye ve İtalya")}
    brief = {"outline": OUTLINE, "decision_support": {"unanswered": ["farmer_gain"]}, "seo_required": "buğday",
             "facts": [{"text": EXCERPT}]}
    evidence = {"sources": [{"url": "https://www.fao.org/faostat/", "excerpt": EXCERPT}]}
    problems = check_draft(result, brief, evidence)
    got = sorted({e for e in case["expected"] if any(p.startswith(e) for p in problems)})
    extra = [p for p in problems if not any(p.startswith(e) for e in case["expected"])]
    ok = got == sorted(case["expected"]) and not extra and sorted(result.get("computed_numbers", [])) == sorted(case["computed"])
    return ok, {"problems": problems, "computed": result.get("computed_numbers")}


def evaluate(golden):
    sections = {
        "topic": [(c, classify_topic(c["title"], "")["topic"]) for c in golden["topic"]],
        "agri_filter": [(c, is_agricultural(c["title"])) for c in golden["agri_filter"]],
    }
    report = {}
    for name, rows in sections.items():
        misses = [{"title": c["title"], "expected": c["expected"], "got": got} for c, got in rows if got != c["expected"]]
        report[name] = {"n": len(rows), "accuracy": round(1 - len(misses) / len(rows), 3), "misses": misses}
    misses = []
    for c in golden["draft_check"]:
        ok, detail = draft_case(c)
        if not ok:
            misses.append({"id": c["id"], "expected": c["expected"], **detail})
    n = len(golden["draft_check"])
    report["draft_check"] = {"n": n, "accuracy": round(1 - len(misses) / n, 3), "misses": misses}
    return report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--golden", default=str(ROOT / "config/golden_set.json"))
    args = ap.parse_args(argv)
    golden = json.loads(Path(args.golden).read_text(encoding="utf-8"))
    report = evaluate(golden)
    failed = False
    for name, r in report.items():
        floor = golden["thresholds"][name]
        status = "ok" if r["accuracy"] >= floor else "regresyon"
        failed |= status != "ok"
        print("GOLDEN " + json.dumps({"section": name, "n": r["n"], "accuracy": r["accuracy"], "threshold": floor,
                                      "status": status}, ensure_ascii=False))
        for m in r["misses"]:
            print("  MISS " + json.dumps(m, ensure_ascii=False))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
