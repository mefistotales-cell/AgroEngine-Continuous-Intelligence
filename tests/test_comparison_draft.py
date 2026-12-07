import json

import pytest

from app.comparison.draft import OUTLINE, brief, check_draft, draft, run, seo_phrase
from app.comparison.gaps import record
from app.comparison.recommend import card

TARGET = {"metric": "hasat kaybı", "baseline": 12, "target": 9, "unit": "%", "source": "https://kaynak.example/kayip"}


def practice_gap():
    return record("practice_absent", "technology|tomato", "Robot domates hasadı; Türkiye karşılığı bulunamadı",
                  ["https://a.example/1", "https://b.example/2"], "orta", ["tomato"], topic="technology")


def indicator_gap():
    return record("indicator_behind", "crop_yield|wheat", "Buğday verimi farkı",
                  ["https://ec.europa.eu/x", "https://data.tuik.gov.tr/y"], "yüksek", ["wheat"], metric="crop_yield",
                  extra={"turkey_value": "300", "world_value": "700", "unit": "kg/da", "period": "2025",
                         "direction": "higher", "comparison_world_region": "Fransa"})


def evidence(urls=("https://a.example/1", "https://b.example/2"), text="Robot hasat denemesinde kayıp 12 puandan 9 puana indi."):
    return {"review_status": "reviewed", "sources": [{"url": u, "excerpt": text} for u in urls]}


FILL = ("senaryo: Uygulama Çukurova'da benimsenirse üreticinin iş yükü azalabilir, hasat kayıpları düşebilir ve "
        "ürün kalitesi iyileşebilir; bölgede yeni hizmet işletmeleri doğabilir. Önerilen karar: bir üretici örgütüyle "
        "küçük ölçekli saha denemesi tasarlanmalı, eksik kanıt olarak maliyet ve verim verisi toplanmalı; güven düzeyi orta. ")


REGION_TEXT = ("Akdeniz ve Çukurova uygun; Ege koşullu; Marmara koşullu; İç Anadolu su nedeniyle sınırlı; "
               "Karadeniz, Doğu Anadolu ve Güneydoğu Anadolu ayrıca değerlendirilmeli [1]. ")


def body_for(outline, extra=""):
    from app.comparison.draft import CONCLUSION, EXPECTED, TURKEY
    parts = []
    for h in outline:
        if h in (EXPECTED, CONCLUSION):
            text = FILL * 3
        elif h == TURKEY:
            text = REGION_TEXT * 4
        else:
            text = "Metin [1]. Bu soru için yeterli kanıt yok. " * 12
        parts.append(f"## {h}\n{text}")
    return "\n".join(parts) + extra


def good_draft(_payload):
    body = body_for(OUTLINE, "\nKayıp 12'den 9'a indi [2].")
    return json.dumps({"seo_title": "Domates hasadında robot dönemi: Türkiye neden geride?", "draft": body})


def test_seo_phrase_turkish_and_without_numbers():
    assert seo_phrase(practice_gap()) == "domates tarım teknolojisi Türkiye"
    assert seo_phrase(indicator_gap()) == "buğday verim Türkiye"


def test_brief_only_from_ready_card():
    gap = practice_gap()
    # Dünya gelişmesi hedef olmadan da brif alır (hedef sorusu "kanıt gerekli" kalır).
    assert brief(card(gap), gap)["gap_id"] == gap["id"]
    weak = dict(gap, weak_evidence=True, evidence=gap["evidence"][:1], evidence_publishers=gap["evidence_publishers"][:1], evidence_domains=1)
    with pytest.raises(ValueError):
        brief(card(weak), weak)  # kanıtı zayıf kart taslağa girmez
    b = brief(card(gap, {"target": TARGET}), gap)
    assert b["category"] == "dunyadan" and b["outline"] == OUTLINE and b["publishable"] is False
    ib = brief(card(indicator_gap()), indicator_gap())
    assert ib["category"] == "sorunlar" and "Türkiye 300 kg/da, Fransa 700 kg/da (2025)" in ib["facts"][1]["text"]


def test_draft_blocked_without_reviewed_or_two_publishers():
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    assert draft(b, None)["status"] == "blocked"
    one = evidence(urls=("https://a.example/1", "https://news.a.example/3"))
    assert "iki yayıncı" in draft(b, one, good_draft)["reason"]


def test_good_draft_passes_checks():
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    result = draft(b, evidence(), good_draft)
    assert result["status"] == "editor_review" and result["checks"] == "geçti" and result["publishable"] is False


def test_unsourced_number_missing_section_and_seo_rejected():
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    def bad(_):
        return json.dumps({"seo_title": "Tarımda yenilik", "draft": "## Dünyada ne oluyor\nVerim %47 arttı [1]."})
    result = draft(b, evidence(), bad)
    assert result["status"] == "rejected"
    joined = " ".join(result["problems"])
    assert "Kaynaksız sayı: 47" in joined and "Eksik bölüm: Türkiye'de neden uygulanmıyor?" in joined and "yeterli kanıt yok" in joined and "SEO" in joined


def test_check_requires_citation():
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    problems = check_draft({"seo_title": "Domates robotu", "draft": "\n".join(OUTLINE)}, b, evidence())
    assert "Kaynak atfı yok" in problems


def test_run_writes_briefs_and_blocks_without_model(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    gap = indicator_gap()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [gap]}))
    (tmp_path / "recommendations.json").write_text(json.dumps({"cards": [card(gap)]}))
    reviewed = tmp_path / "reviewed"
    reviewed.mkdir()
    (reviewed / f"{gap['id']}.json").write_text(json.dumps(evidence(urls=gap["evidence"], text="Türkiye 300 kg/da, Fransa 700 kg/da.")))
    report = run(tmp_path, reviewed)
    assert report["items"][0]["status"] == "blocked" and report["publish_enabled"] is False
    saved = json.loads((tmp_path / "drafts" / f"{gap['id']}.json").read_text())
    assert saved["brief"]["seo_phrase"] == "buğday verim Türkiye" and "not configured" in saved["draft"]["reason"]


def test_run_requires_inputs(tmp_path):
    with pytest.raises(FileNotFoundError):
        run(tmp_path)


def test_outline_is_six_decision_questions():
    assert OUTLINE == ["Dünyada ne oluyor", "Türkiye'ye uyarlama", "Uyarlanırsa beklenen sonuçlar",
                       "Türkiye'de neden uygulanmıyor?", "Çiftçiye ne kazandırabilir?",
                       "Yatırım maliyeti nedir?", "Hangi kurumlar sorumluluk almalı?", "Çukurova'da nasıl denenebilir?",
                       "Başarısız olma ihtimali nedir?", "Sonuç ve karar önerisi", "Kaynaklar"]


def test_missing_conclusion_or_scenarios_rejected():
    from app.comparison.draft import check_draft
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    thin = "\n".join(f"## {h}\nMetin [1]. Bu soru için yeterli kanıt yok." for h in OUTLINE)
    problems = check_draft({"seo_title": "Domates robotu", "draft": thin}, b, evidence())
    assert any(p.startswith("Sonuç bölümü yetersiz") for p in problems)
    assert any("Uyarlanırsa beklenen sonuçlar" in p for p in problems)
    assert b["expected_rule"] and b["conclusion_rule"] and b["turkey_rule"]


def test_time_budget_blocks_remaining_drafts(tmp_path, monkeypatch):
    from app.comparison import draft as d
    monkeypatch.setattr(d, "TIME_BUDGET_S", -1)
    gap = indicator_gap()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [gap]}))
    (tmp_path / "recommendations.json").write_text(json.dumps({"cards": [card(gap)]}))
    reviewed = tmp_path / "reviewed"
    reviewed.mkdir()
    (reviewed / f"{gap['id']}.json").write_text(json.dumps(evidence(urls=gap["evidence"], text="Türkiye 300 kg/da.")))
    called = []
    report = d.run(tmp_path, reviewed, provider=lambda p: called.append(p))
    saved = json.loads((tmp_path / "drafts" / f"{gap['id']}.json").read_text())
    assert not called and report["items"][0]["status"] == "blocked" and "Süre bütçesi" in saved["draft"]["reason"]


def test_computed_difference_allowed_and_flagged_but_invented_rejected():
    from app.comparison.draft import check_draft, derived_from, matches_derived
    allowed = {"10730.7", "9394.4"}
    d = derived_from(allowed)
    assert matches_derived("1336", d) and matches_derived("1336.3", d) and matches_derived("14.2", d)
    assert not matches_derived("1500", d) and not matches_derived("1336.31", d)
    gap = indicator_gap()
    b = brief(card(gap), gap)
    ev = evidence(urls=gap["evidence"], text="İtalya 10730.7 kg/ha, Türkiye 9394.4 kg/ha.")
    body = body_for(b["outline"], "\nBu kanıt için yeterli kanıt yok.\nFark 1336 kg/ha (hesaplanan) [1].")
    ok = {"seo_title": b["seo_required"] + " neden geride", "draft": body}
    assert not [p for p in check_draft(ok, b, ev) if p.startswith("Kaynaksız")] and ok["computed_numbers"] == ["1336"]
    bad = dict(ok, draft=body + "\nVerim 1500 artar [1].")
    assert any(p.startswith("Kaynaksız sayı: 1500") for p in check_draft(bad, b, ev))


def test_independent_review_excludes_writer_and_is_advisory(monkeypatch):
    from app import model_router
    from app.comparison.draft import independent_review
    model_router.LAST_PROVIDER["name"] = "claude"
    seen = {}

    def reviewer(payload, system, validate):
        seen["payload"] = payload
        out = json.dumps({"verdict": "düzeltilmeli", "issues": ["[2] kaynağı bu iddiayı desteklemiyor"]})
        assert validate(out) and not validate(json.dumps({"verdict": "belki", "issues": []}))
        return out

    ev = {"sources": [{"url": "https://a.example/1", "excerpt": "x"}]}
    r = independent_review({"draft": "Metin"}, {"facts": []}, ev, reviewer)
    assert r["verdict"] == "düzeltilmeli" and r["writer"] == "claude" and "desteklemiyor" in r["issues"][0]

    def broken(*a):
        raise RuntimeError("başka sağlayıcı yok")
    assert independent_review({"draft": "M"}, {"facts": []}, ev, broken)["verdict"] == "yapılamadı"


def test_router_exclude(monkeypatch):
    from app import model_router as r
    monkeypatch.setenv("GEMINI_API_KEY", "g")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    for k in ("ANTHROPIC_API_KEY", "MODEL_ORDER", "MODEL_PROVIDER", "OPENROUTER_API_KEY", "OLLAMA_API_KEY", "OLLAMA_HOST", "MODEL_USAGE_DB"):
        monkeypatch.delenv(k, raising=False)
    good = json.dumps({"seo_title": "T", "draft": "D"})
    r.route({}, {"gemini": lambda p: good, "groq": lambda p: good}, exclude=("gemini",))
    assert r.LAST_PROVIDER["name"] == "groq"


def test_world_development_without_numeric_target_is_draftable():
    from app.comparison.draft import draftable
    from app.comparison.recommend import STATUS_NEEDS_TARGET, STATUS_WEAK
    dev = {"type": "practice_absent"}
    assert draftable({"status": STATUS_NEEDS_TARGET}, dev)
    assert not draftable({"status": STATUS_NEEDS_TARGET}, {"type": "indicator_behind"})
    assert not draftable({"status": STATUS_WEAK}, dev)


def test_doi_and_links_not_counted_as_numbers():
    gap = indicator_gap()
    b = brief(card(gap), gap)
    ev = evidence(urls=gap["evidence"], text="Türkiye 300 kg/da.")
    body = "\n".join(f"## {h}\nMetin [1]." for h in b["outline"]) + "\nBu kanıt için yeterli kanıt yok.\nBkz. 10.1002/aepp.13335 ve https://doi.org/10.3389/fpls.2022.881965 [1]."
    res = {"seo_title": b["seo_required"] + " neden geride", "draft": body}
    assert not [p for p in check_draft(res, b, ev) if p.startswith("Kaynaksız")]


def test_independent_review_uses_claude_as_manager(monkeypatch):
    import json as _json
    from app import model_router
    from app.comparison.draft import independent_review
    monkeypatch.setenv("ANTHROPIC_API_KEY", "c")
    monkeypatch.setenv("GROQ_API_KEY", "q")
    monkeypatch.setenv("CLAUDE_REVIEW", "1")
    monkeypatch.setitem(model_router.LAST_PROVIDER, "name", "groq")
    seen = {}

    def fake_route(payload, system=None, validate=None, _names=None, exclude=()):
        seen.update(names=_names, exclude=exclude)
        model_router.LAST_PROVIDER["name"] = "claude"
        return _json.dumps({"verdict": "uygun", "issues": []})

    monkeypatch.setattr(model_router, "route", fake_route)
    ev = {"sources": [{"url": "https://a.example", "excerpt": "x"}]}
    r = independent_review({"draft": "Metin"}, {"facts": []}, ev)
    assert seen["names"][0] == "claude" and seen["exclude"] == ("groq",)
    assert r["writer"] == "groq" and r["reviewer"] == "claude"


def test_list_numbers_are_not_unsourced_numbers():
    from app.comparison.draft import check_draft
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    body = body_for(OUTLINE, "\n1. Bulgu: önemli [1].\n2) Önerilen karar: deneme [1].")
    problems = check_draft({"seo_title": "Domates robotu", "draft": body}, b, evidence())
    assert not any(p.startswith("Kaynaksız") for p in problems)


def test_turkey_by_climate_region_detail_and_cukurova_required():
    from app.comparison.draft import check_draft
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    thin = body_for(OUTLINE).replace(REGION_TEXT * 4, "Türkiye'de uygulanabilir [1]. ")
    problems = check_draft({"seo_title": "Domates robotu", "draft": thin.replace("Çukurova", "bölge")}, b, evidence())
    joined = " ".join(problems)
    assert "iklim bölgelerine göre" in joined and "Çukurova üzerinden" in joined
    short = check_draft({"seo_title": "Domates robotu", "draft": "\n".join(f"## {h}\n{REGION_TEXT}" for h in OUTLINE)}, b, evidence())
    assert any(p.startswith("Taslak yeterince ayrıntılı değil") for p in short)
