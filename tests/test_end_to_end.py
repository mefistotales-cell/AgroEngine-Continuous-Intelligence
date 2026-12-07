"""Uçtan uca: FAOSTAT kaydı + ulusal kaynak → eksik → öneri kartı (altı soru) → brif → taslak → kuyruk → haftalık rapor.

Ağsız, sahte veriyle; her aşamada yayın kapalı kalmalı ve taslak editör onayında durmalı.
"""
import json

import pytest

pytest.importorskip("duckdb")


def test_full_decision_support_chain(tmp_path):
    from app.comparison import draft, faostat, gaps, recommend, weekly_gaps
    from app.comparison.indicators import validate
    from app.review_queue import render

    out = tmp_path
    # 1) FAOSTAT kayıtları (Türkiye ve İtalya buğday verimi) + ulusal kaynak (TEPGE)
    fao = {"data": [
        {"Area Code": "223", "Item Code": "15", "Element Code": "5412", "Element": "Yield", "Year": "2023", "Unit": "kg/ha", "Value": 3219.9},
        {"Area Code": "106", "Item Code": "15", "Element Code": "5412", "Element": "Yield", "Year": "2023", "Unit": "kg/ha", "Value": 3691.7},
    ]}
    observations = [validate(o) for o in faostat.parse(fao, [2023])]
    national = [validate(dict(metric="crop_yield", subject="wheat", region="Türkiye", period="2023/24", unit="kg/da",
                              value="322", method="TEPGE: üretim / alan",
                              source="https://arastirma.tarimorman.gov.tr/tepge/bugday.pdf", source_record="Verim tablosu"))]
    world_item = {"url": "https://farm.example/news/1", "title": "Wheat yields in Italy", "publisher": "Farm", "region": "Avrupa",
                  "published": "2026-12-06", "suggested_category": "dunyadan", "category_reason": ["region_fallback"],
                  "site_review": {"status": "draft_review"}}
    turkey_item = dict(world_item, url="https://tr.example/1", title="Buğday verimi geriledi", region="Türkiye",
                       suggested_category="sorunlar")
    (out / "source-intake.json").write_text(json.dumps({"candidates": [world_item, turkey_item], "sources": [{"status": "ok"}],
                                                        "registered_sources": 1}))
    (out / "comparison-report.json").write_text(json.dumps({"matches": []}))

    # 2) Eksik: tek ürün kartı, Türkiye değeri ulusal kaynakla otomatik tutarlı, ama aynı birincil kaynak (TÜİK)
    report = gaps.run(out, observations=observations + national, day="2026-12-06")
    gap = next(g for g in report["gaps"] if g["type"] == "indicator_behind")
    assert gap["turkey_value_check"] == "tutarlı" and not gap["weak_evidence"]
    assert gap["independence"].startswith("bağımsız değil") and gap["confidence"] == "orta"

    # 3) Öneri kartı: altı soru, koşula özel kaynaklı hedefler, maliyet uydurulmamış
    rec = recommend.run(out)
    card = rec["cards"][0]
    assert card["status"] == "taslak_öneri" and card["decision_support"]["total"] == 6
    goal = card["pilot"]["success_target"]
    assert card["cost_range"] == "belirlenmedi" and not goal["default"] and len(goal["by_condition"]) >= 2
    assert goal["review_status"] == "editör onayı bekliyor"

    # 4) Brif ve taslak: editör alıntısıyla, sahte model; kaynaksız sayı yok; yayın yok
    reviewed = out / "reviewed"
    reviewed.mkdir()
    (reviewed / f"{gap['id']}.json").write_text(json.dumps({"review_status": "reviewed", "sources": [
        {"url": observations[0]["source"], "excerpt": "FAOSTAT: Türkiye buğday verimi 2023: 3219.9 kg/ha"},
        {"url": national[0]["source"], "excerpt": "TEPGE: Verim (kg/da) 2023/24: 322"}]}))

    def model(payload):
        brief = payload["brief"]
        regions = ("Akdeniz ve Çukurova uygun; Ege ve Marmara koşullu; İç Anadolu su nedeniyle sınırlı; Karadeniz, "
                   "Doğu Anadolu ve Güneydoğu Anadolu ayrıca değerlendirilmeli [1]. ")
        scenario = ("senaryo: Çukurova'da sulu buğday üreten bir işletme uygulamayı benimserse verim açığı daralabilir; "
                    "önerilen karar bölgesel saha denemesi, eksik kanıt maliyet verisi, güven düzeyi orta [1]. ")
        def text(h):
            if h == "Türkiye'ye uyarlama":
                return regions * 4
            if h in ("Uyarlanırsa beklenen sonuçlar", "Sonuç ve karar önerisi"):
                return scenario * 4
            return "Bu soru için yeterli kanıt yok [1]. Ayrıntılar kaynaklarla tartışılır. " * 10
        body = "\n".join(f"## {h}\n{text(h)}" for h in brief["outline"])
        return json.dumps({"seo_title": "Buğday veriminde Türkiye neden geride?", "draft": body + "\nTürkiye 3219.9 kg/ha [1]."})

    drafts = draft.run(out, reviewed, provider=model)
    assert drafts["items"][0]["status"] == "editor_review" and drafts["publish_enabled"] is False
    saved = json.loads((out / "drafts" / f"{gap['id']}.json").read_text())
    assert saved["draft"]["publishable"] is False and saved["brief"]["category"] == "sorunlar"

    # 5) Kuyruk ve haftalık rapor karar destek bilgisini gösterir
    scoring = {"ranked": [{"url": i["url"], "priority_points": 30, "duplicate_review": False} for i in (world_item, turkey_item)]}
    body, _ = render(json.loads((out / "source-intake.json").read_text()), scoring, {"records": []}, set(), "2026-12-06",
                     {"comparison": {"matches": []}, "gaps": report, "cards": rec})
    assert "yüksek — buğday eksiği; öneri kartı hazır" in body and "## Türkiye eksikleri (karar destek)" in body
    weekly = weekly_gaps.render(report, rec, "2026-12-06")
    assert "buğday" in weekly and "taslak_öneri" in weekly

    # 6) Hiçbir çıktı yayını açmaz
    for name in ("gaps-report.json", "recommendations.json", "drafts-report.json"):
        assert json.loads((out / name).read_text())["publish_enabled"] is False
