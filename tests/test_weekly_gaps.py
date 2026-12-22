import json

import pytest

from app.comparison.gaps import apply_status, record
from app.comparison.weekly_gaps import ranked, render, run, sync, week_title


def gap(subject, publishers=2, cukurova=True, first="2026-12-01"):
    urls = [f"https://p{n}.example/{subject}" for n in range(publishers)]
    g = record("indicator_behind", f"crop_yield|{subject}", f"Verim ({subject})", urls, "orta", [subject], metric="crop_yield")
    g["first_seen"] = first
    g["cukurova_priority"] = cukurova
    return g


def test_week_title_iso():
    assert week_title("2026-12-06") == "Türkiye eksikler raporu — 2026-H49"


def test_ranking_prefers_evidence_gives_no_region_priority_and_skips_closed():
    closed = dict(gap("rice", 3), status="closed")
    order = [g["subjects"][0] for g in ranked([gap("tomato", 1), gap("wheat", 2), gap("dairy", 2, cukurova=False), closed])]
    assert order[2] == "tomato"
    ters = [g["subjects"][0] for g in ranked([gap("tomato", 1), gap("wheat", 2, cukurova=False), gap("dairy", 2), closed])]
    assert ters == order, "bölge etiketi sırayı değiştirmez"


def test_render_includes_card_status_and_missing():
    g = gap("wheat")
    cards = {"cards": [{"gap_id": g["id"], "status": "taslak_öneri", "missing": ["cevap: Yatırım maliyeti nedir?"],
                        "decision_support": {"answered": 2, "total": 6}}]}
    body = render({"gaps": [g]}, cards, "2026-12-06")
    assert "buğday" in body and "2/6" in body and "Yatırım maliyeti" in body and "Açık eksik: 1" in body


def test_empty_registry_message():
    assert "Bu hafta açık eksik yok." in render({"gaps": []}, None, "2026-12-06")


def test_missing_registry_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        run(tmp_path / "none.json")


def test_run_writes_preview(tmp_path):
    path = tmp_path / "gaps-registry.json"
    path.write_text(json.dumps({"gaps": [gap("wheat")]}))
    run(path, day="2026-12-06")
    assert (tmp_path / "weekly-gaps.md").exists()


class Fake:
    def __init__(self):
        self.issues = []

    def ensure_label(self):
        pass

    def list_issues(self):
        return list(self.issues)

    def create(self, payload):
        issue = dict(payload, number=len(self.issues) + 1, state="open")
        self.issues.append(issue)
        return issue

    def update(self, number, payload):
        issue = next(i for i in self.issues if i["number"] == number)
        issue.update(payload)
        return issue


def test_one_issue_per_week_and_previous_closed():
    api = Fake()
    sync(api, "2026-11-30", "a")
    sync(api, "2026-12-03", "b")
    assert len(api.issues) == 1 and api.issues[0]["body"] == "b"
    sync(api, "2026-12-08", "c")
    assert [i["state"] for i in api.issues] == ["closed", "open"]


def test_editor_closing_is_permanent():
    g = gap("wheat")
    closed = apply_status([g], {g["id"]: "Veri hatası: dönemler uyuşmuyor"})
    assert closed[0]["status"] == "closed" and closed[0]["closed_reason"].startswith("Veri hatası")


def test_possible_turkey_counterparts_listed_as_not_evidence():
    from app.comparison.weekly_gaps import render
    gap = {"id": "g1", "title": "Robot hasat", "type": "practice_absent", "status": "open", "confidence": "orta",
           "evidence_publishers": ["a.example"], "subjects": ["tomato"], "cukurova_priority": True, "evidence_domains": 2,
           "possible_turkey_counterparts": [{"domain": "tarimorman.gov.tr", "url": "https://tarimorman.gov.tr/x"}]}
    body = render({"gaps": [gap]}, None, "2026-12-08")
    assert "Olası Türkiye karşılıkları" in body and "kanıtı değildir" in body and "tarimorman.gov.tr" in body
