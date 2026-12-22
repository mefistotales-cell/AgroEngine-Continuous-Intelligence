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
                       "Hangi sorunu, hangi nedeni çözüyor?", "Türkiye'de neden uygulanmıyor?", "Çiftçiye ne kazandırabilir?",
                       "Hangi kurumlar sorumluluk almalı?", "Türkiye'nin hangi bölgesinde, nasıl denenebilir?",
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


def test_turkey_by_climate_region_detail_required():
    from app.comparison.draft import check_draft
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    thin = body_for(OUTLINE).replace(REGION_TEXT * 4, "Türkiye'de uygulanabilir [1]. ")
    problems = check_draft({"seo_title": "Domates robotu", "draft": thin.replace("Çukurova", "bölge")}, b, evidence())
    joined = " ".join(problems)
    assert "kaynaklı bölge değerlendirmesi yok" in joined and "bölgesinden somut örnek yok" in joined
    short = check_draft({"seo_title": "Domates robotu", "draft": "\n".join(f"## {h}\n{REGION_TEXT}" for h in OUTLINE)}, b, evidence())
    assert any(p.startswith("Taslak yeterince ayrıntılı değil") for p in short)


def _setup_run(tmp_path):
    gap = practice_gap()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [gap]}))
    (tmp_path / "recommendations.json").write_text(json.dumps({"cards": [card(gap, {"target": TARGET})]}))
    reviewed = tmp_path / "reviewed"
    reviewed.mkdir()
    (reviewed / f"{gap['id']}.json").write_text(json.dumps(evidence()))
    return gap, reviewed


def test_queue_failed_draft_completes_later_and_is_reused(tmp_path):
    """Kota dolunca taslak kuyrukta bekler; sağlayıcı dönünce tamamlanır; sonra girdi aynıysa model çağrılmaz."""
    from app.analysis_queue import Queue
    gap, reviewed = _setup_run(tmp_path)
    q = Queue()

    def quota(_):
        raise RuntimeError("Tüm sağlayıcılar başarısız — groq: HTTP 429 quota")
    first = run(tmp_path, reviewed, provider=quota, queue=q)
    assert first["items"][0]["status"] == "blocked" and q.pending_subjects("draft") == {gap["id"]}
    calls = []
    second = run(tmp_path, reviewed, provider=lambda p: calls.append(p) or good_draft(p), queue=q)
    assert second["items"][0]["status"] == "editor_review" and len(calls) == 1
    assert q.summary()["this_run"]["completed_from_queue"] == 1
    third = run(tmp_path, reviewed, provider=lambda p: calls.append(p) or good_draft(p), queue=q)
    assert len(calls) == 1 and third["items"][0]["queue"] == "saklanan sonuç (model çağrılmadı)"
    saved = json.loads((tmp_path / "drafts" / f"{gap['id']}.json").read_text())
    assert saved["draft"]["status"] == "editor_review"  # draft_issues aynı parmak izini görür, yeni issue açmaz


def test_queue_not_configured_opens_no_task(tmp_path, monkeypatch):
    from app.analysis_queue import Queue
    for k in ("ANTHROPIC_API_KEY", "GROQ_API_KEY", "GEMINI_API_KEY", "OPENROUTER_API_KEY", "MISTRAL_API_KEY", "MODEL_ORDER",
              "MODEL_PROVIDER", "OLLAMA_API_KEY", "OLLAMA_HOST", "SAMBANOVA_API_KEY", "MODEL_USAGE_DB"):
        monkeypatch.delenv(k, raising=False)
    gap, reviewed = _setup_run(tmp_path)
    q = Queue()
    report = run(tmp_path, reviewed, queue=q)
    assert report["items"][0]["status"] == "blocked" and q.tasks == {}


def test_queue_rejected_draft_escalates_to_editor(tmp_path):
    from app.analysis_queue import MAX_QUALITY_FAILURES, Queue
    gap, reviewed = _setup_run(tmp_path)
    q = Queue()
    bad = lambda _: json.dumps({"seo_title": "Tarımda yenilik", "draft": "## Dünyada ne oluyor\nVerim %47 arttı [1]."})
    for _ in range(MAX_QUALITY_FAILURES):
        run(tmp_path, reviewed, provider=bad, queue=q)
    assert q.get("draft", gap["id"])["status"] == "needs_editor"
    calls = []
    report = run(tmp_path, reviewed, provider=lambda p: calls.append(p) or bad(p), queue=q)
    assert not calls and "editör bekliyor" in report["items"][0]["queue"]


def test_queue_retries_only_review_when_reviewer_was_down(tmp_path, monkeypatch):
    """Taslak yazıldı ama bağımsız denetim kesinti yüzünden yapılamadı: sonraki çalışmada yalnızca denetim denenir."""
    from app.analysis_queue import Queue, key
    from app.comparison import draft as d
    from app.comparison.draft_issues import fingerprint
    gap, reviewed = _setup_run(tmp_path)
    b = brief(card(gap, {"target": TARGET}), gap)
    written = {**draft(b, evidence(), good_draft), "independent_review": {"verdict": "yapılamadı", "writer": "groq",
                                                                          "reason": "RuntimeError: HTTP 429"}}
    q = Queue()
    ik = key({"brief": fingerprint(b), "evidence": evidence()["sources"]})
    q.fail("draft", gap["id"], ik, "Bağımsız denetim yapılamadı", partial=written)
    seen = {}

    def review(result, brief_doc, ev, reviewer=None, writer=None):
        seen["writer"] = writer
        return {"verdict": "uygun", "issues": [], "writer": writer, "reviewer": "openrouter"}
    monkeypatch.setattr(d, "independent_review", review)
    monkeypatch.setattr(d, "draft", lambda *a: (_ for _ in ()).throw(AssertionError("yeniden yazılmamalı")))
    report = d.run(tmp_path, reviewed, queue=q)
    assert report["items"][0]["status"] == "editor_review" and seen["writer"] == "groq"
    assert q.get("draft", gap["id"])["status"] == "done"
    # Tek sağlayıcı (denetçi yok) kesinti sayılmaz: taslak denetimsiz olarak editöre gider.
    assert not d.review_waits({"independent_review": {"verdict": "yapılamadı",
                                                      "reason": "RuntimeError: Model credentials or model ID not configured"}})


def test_editor_correction_redrafts_and_reaches_new_issue(tmp_path):
    """Y1: editör 'düzelt' derse saklanan taslak kullanılmaz; düzeltme brife girer, yeni parmak iziyle yeniden yazılır."""
    from app.analysis_queue import Queue
    from app.comparison.draft_issues import fingerprint, plan
    gap, reviewed = _setup_run(tmp_path)
    q, calls = Queue(), []
    provider = lambda p: calls.append(p) or good_draft(p)
    run(tmp_path, reviewed, provider=provider, queue=q)
    first = json.loads((tmp_path / "drafts" / f"{gap['id']}.json").read_text())
    old_key = fingerprint(first["brief"])
    (tmp_path / "editor-feedback.json").write_text(json.dumps({"feedback": [
        {"gap_id": gap["id"], "draft_key": old_key, "issue": 12, "kind": "correction", "text": "Çukurova örneğini genişlet",
         "at": "2026-12-08T10:00:00Z", "by": "editor"},
        {"gap_id": "baska", "kind": "approved", "text": ""}]}))
    run(tmp_path, reviewed, provider=provider, queue=q)
    assert len(calls) == 2 and calls[1]["brief"]["editor_corrections"][0]["text"] == "Çukurova örneğini genişlet"
    second = json.loads((tmp_path / "drafts" / f"{gap['id']}.json").read_text())
    assert fingerprint(second["brief"]) != old_key
    old_issue = {"number": 12, "state": "open", "body": f"<!-- agroengine-draft gap={gap['id']} key={old_key} -->"}
    actions = plan([second], [old_issue])
    assert ("close", 12) in actions and actions[-1][0] == "create" and "Uygulanan editör düzeltmeleri" in actions[-1][2]
    run(tmp_path, reviewed, provider=provider, queue=q)
    assert len(calls) == 2  # aynı düzeltmeyle yeniden yazılmaz


def test_fingerprint_unchanged_without_corrections():
    """Düzeltmesi olmayan taslakların parmak izi değişmez (mevcut issue'lar yeniden açılmaz)."""
    import hashlib
    from app.comparison.draft_issues import fingerprint
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    basis = {k: b.get(k) for k in ("facts", "recommendation", "required_sources", "seo_phrase", "outline")}
    assert fingerprint(b) == hashlib.sha256(json.dumps(basis, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def test_turkish_and_english_number_formats_are_same_value():
    """8 Aralık: brifte 3482 ve 3691,7; taslakta '3.482' ve '3.691,7' yazıldı, kaynaksız sayıldı (9 deneme)."""
    from app.comparison.draft import check_draft, forms
    assert forms("3.482") == {"3482", "3.482"} and forms("3.691,7") == {"3691.7"} and forms("1,432.52") == {"1432.52"}
    assert forms("3,5") == {"3.5"} and forms("12.000.000") == {"12000000"}
    gap = indicator_gap()
    b = brief(card(gap), gap)
    ev = evidence(urls=gap["evidence"], text="Adana'da sulu buğday 3482 kg/ha; İtalya 3691,7 kg/ha; maliyet 1432.52 TL/da.")
    body = body_for(b["outline"], "\nBu kanıt için yeterli kanıt yok.\nAdana 3.482 kg/ha, İtalya 3.691,7 kg/ha [1]. Maliyet 1.432,52 TL/da [1].")
    ok = {"seo_title": b["seo_required"] + " neden geride", "draft": body}
    assert not [p for p in check_draft(ok, b, ev) if p.startswith("Kaynaksız")]
    bad = dict(ok, draft=body + "\nVerim 987.654 kg/ha olur [1].")  # kaynakta yok: biçim değişikliği kaynak yaratmaz
    assert any(p.startswith("Kaynaksız sayı: 987.654") for p in check_draft(bad, b, ev))


def test_space_thousands_separator_is_one_number():
    """8 Aralık: '3 219,9' (boşluklu binlik) '219,9' diye bölünüp kaynaksız sayılıyordu."""
    from app.comparison.draft import NUMBER, forms
    assert NUMBER.findall("Türkiye 3 219,9 kg/ha, İtalya 3\u202f691,7 kg/ha; 2023 yılı") == ["3 219,9", "3\u202f691,7", "2023"]
    assert forms("3 219,9") == {"3219.9"} and forms("3\u202f691,7") == {"3691.7"}
    assert NUMBER.findall("1 2 3") == ["1", "2", "3"]  # tek haneler ayrı kalır


def test_foreign_script_in_turkish_draft_rejected():
    from app.comparison.draft import foreign_script
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    body = body_for(OUTLINE, "\nYönetimde dayanıklılık育种 stratejileri öne çıkıyor [1].")
    problems = check_draft({"seo_title": "Domates robotu", "draft": body}, b, evidence())
    assert any(p == "Türkçe metinde yabancı alfabe karakteri: 育种" for p in problems)
    # Kiril, Arap ve Korece de yakalanır; Yunan harfi (β) ve Türkçe harfler serbesttir; bağlantı denetlenmez.
    assert foreign_script("verim уровень arttı, كلمة ve 한국 β-karoten çğıöşü https://x.example/育种") == ["уровень", "كلمة", "한국"]
    # Kaynak alıntısında aynen geçen yabancı başlık kabul edilir.
    ev = evidence(text="大豆红冠腐病 研究")
    ok = check_draft({"seo_title": "Domates robotu", "draft": body_for(OUTLINE, "\nKaynak başlığı: 大豆红冠腐病 [1].")}, b, ev)
    assert not [p for p in ok if p.startswith("Türkçe metinde")]
def test_region_assessment_needs_source_or_explicit_no_source():
    """Editör kararı (8 Aralık 2026): bölge değerlendirmesi zorunlu değil; kaynak yoksa 'kaynak bulunamadı' yeterli,
    kaynaksız bölge tablosu ise reddedilir."""
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    honest = body_for(OUTLINE).replace(REGION_TEXT * 4, "Bölge uygunluğu için kaynak bulunamadı. Çukurova için veri TÜİK'ten alınmalı. " * 3)
    problems = check_draft({"seo_title": "Domates robotu", "draft": honest}, b, evidence())
    assert not [p for p in problems if p.startswith("Türkiye uyarlaması")]
    invented = body_for(OUTLINE).replace(REGION_TEXT * 4, REGION_TEXT.replace(" [1]", "") * 4)
    problems = check_draft({"seo_title": "Domates robotu", "draft": invented}, b, evidence())
    assert any("atıf yok (kaynaksız bölge değerlendirmesi)" in p for p in problems)
    # Beklenen sonuçlar bölümünde de kaynak yoksa uydurmak yerine "kaynak bulunamadı" kabul edilir.
    from app.comparison.draft import EXPECTED, TURKEY
    no_scenario = body_for(OUTLINE).replace("## " + EXPECTED + "\n" + FILL * 3, "## " + EXPECTED + "\nTürkiye'deki sonuç için kaynak bulunamadı.\n")
    assert not [p for p in check_draft({"seo_title": "Domates robotu", "draft": no_scenario}, b, evidence()) if EXPECTED in p]
    rules = b["turkey_rule"] + b["expected_rule"] + b["conclusion_rule"]
    assert "kaynak bulunamadı" in rules.lower() and TURKEY in b["turkey_rule"]
    assert "her cümle" in rules


def test_region_citation_is_required_on_each_sentence():
    """Bölümde tek [n] yetmez: iklim bölgesi adı geçen her cümlenin kendi atfı olur."""
    from app.comparison.draft import EXPECTED, sentences, uncited_region_sentences
    gap = practice_gap()
    b = brief(card(gap, {"target": TARGET}), gap)
    assert sentences("Akdeniz'de verim 3.482 kg [1]. Ege'de 2.100 kg.") == [
        "Akdeniz'de verim 3.482 kg [1].", "Ege'de 2.100 kg."]
    assert [s[:3] for s in uncited_region_sentences("Akdeniz'de verim 3.482 kg [1]. Ege'de 2.100 kg.")] == ["Ege"]
    split = ("Akdeniz ve Çukurova uygun [1]. Ege koşullu; Marmara koşullu; İç Anadolu su nedeniyle sınırlı; "
             "Karadeniz, Doğu Anadolu ve Güneydoğu Anadolu ayrıca değerlendirilmeli.")
    problems = check_draft({"seo_title": "Domates robotu", "draft": body_for(OUTLINE).replace(REGION_TEXT * 4, split)},
                           b, evidence())
    assert any("atıf yok (kaynaksız bölge değerlendirmesi)" in p and "Ege koşullu" in p for p in problems)
    each = ("Akdeniz ve Çukurova uygun [1]. Ege koşullu [1]. Marmara koşullu [2]. İç Anadolu sınırlı [1]. "
            "Karadeniz, Doğu Anadolu ve Güneydoğu Anadolu ayrıca değerlendirilmeli [1]. ")
    ok = check_draft({"seo_title": "Domates robotu", "draft": body_for(OUTLINE).replace(REGION_TEXT * 4, each)},
                     b, evidence())
    assert not any("atıf yok" in p for p in ok)
    leaked = body_for(OUTLINE).replace("## " + EXPECTED + "\n", "## " + EXPECTED + "\nEge'de fayda sınırlı kalır.\n", 1)
    leaked_problems = check_draft({"seo_title": "Domates robotu", "draft": leaked}, b, evidence())
    assert any("Ege'de fayda sınırlı kalır." in p for p in leaked_problems)


def test_queue_backoff_stops_repeating_failed_provider_chain(tmp_path):
    """11 Aralık 2026: beş taslak 7–23 kez denenmişti. İkinci yapay zekâ hatasından sonra bekleme süresi dolmadan
    model çağrılmaz; süre dolunca yeniden denenir."""
    from datetime import datetime, timedelta

    from app.analysis_queue import Queue
    gap, reviewed = _setup_run(tmp_path)
    saat = {"t": datetime(2026, 12, 11, 6, 0)}
    q = Queue(clock=lambda: saat["t"])
    calls = []

    def quota(p):
        calls.append(p)
        raise RuntimeError("Tüm sağlayıcılar başarısız — groq: HTTP 429 quota")
    run(tmp_path, reviewed, provider=quota, queue=q)
    run(tmp_path, reviewed, provider=quota, queue=q)
    assert len(calls) == 2
    report = run(tmp_path, reviewed, provider=quota, queue=q)
    assert len(calls) == 2 and report["items"][0]["queue"] == "kuyrukta (bekleme)"
    assert q.get("draft", gap["id"])["attempts"] == 2
    saat["t"] += timedelta(hours=2)
    report = run(tmp_path, reviewed, provider=lambda p: calls.append(p) or good_draft(p), queue=q)
    assert len(calls) == 3 and report["items"][0]["status"] == "editor_review"
