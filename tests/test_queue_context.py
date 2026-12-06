from app.comparison import queue_context as qc
from app.comparison.gaps import record


def gap(subject="wheat", evidence=("https://www.fao.org/a", "https://arastirma.tarimorman.gov.tr/b")):
    return record("indicator_behind", f"crop_yield|{subject}", f"Verim ({subject})", list(evidence), "orta", [subject],
                  metric="crop_yield")


def ctx(cards=None, comparison=None):
    g = gap()
    cards = cards if cards is not None else {"cards": [{"gap_id": g["id"], "status": "taslak_öneri",
                                                       "decision_support": {"answered": 2, "total": 6}}]}
    return qc.index(comparison=comparison or {"matches": []}, gaps={"gaps": [g]}, cards=cards), g


def test_turkey_item_related_to_ready_gap_is_high_potential():
    c, _ = ctx()
    level, why = qc.potential({"title": "Buğday verimi düştü", "region": "Türkiye"}, c)
    assert level == "yüksek" and "buğday eksiği; öneri kartı hazır" == why
    assert qc.counterpart({"title": "x", "region": "Türkiye"}, c) == "—"


def test_weak_gap_is_medium_and_unrelated_is_low():
    c, _ = ctx(cards={"cards": []})
    assert qc.potential({"title": "Wheat yields in Spain", "region": "Avrupa"}, c)[0] == "orta"
    assert qc.potential({"title": "Fındık hasadı", "region": "Türkiye"}, c)[0] == "düşük"


def test_world_counterpart_states():
    comparison = {"matches": [{"world_url": "https://w/1", "topic": "technology", "matches": [], "products": ["tomato"]},
                              {"world_url": "https://w/2", "topic": "market", "matches": [{"url": "https://tr/x", "title": "Domates fiyatı"}]}]}
    c, _ = ctx(comparison=comparison)
    assert qc.counterpart({"url": "https://w/1", "region": "Avrupa"}, c) == "Bulunamadı (yokluk kanıtı değil)"
    assert qc.counterpart({"url": "https://w/2", "region": "Avrupa"}, c)["url"] == "https://tr/x"
    assert qc.counterpart({"url": "https://w/3", "region": "Avrupa"}, c) == "İncelenmedi"
    level, why = qc.potential({"url": "https://w/1", "title": "Robot harvester", "region": "Avrupa"}, c)
    assert level == "orta" and "olası uygulama eksiği" in why


def test_without_comparison_files_marked_not_reviewed():
    c = qc.index()
    assert qc.counterpart({"url": "https://w/1", "region": "Avrupa"}, c) == "İncelenmedi"
    assert qc.gaps_section(c) == []


def test_gaps_section_lists_decision_completion():
    c, g = ctx()
    lines = qc.gaps_section(c)
    assert lines[1] == "## Türkiye eksikleri (karar destek)"
    assert "taslak_öneri" in lines[-1] and "2/6" in lines[-1] and "fao.org" in lines[-1]
