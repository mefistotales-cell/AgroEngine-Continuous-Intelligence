import json

from app.comparison import editor_feedback as ef
from app import knowledge

GAP, KEY = "6eb8f8b6d6911011", "0123456789abcdef"
BODY = f"<!-- agroengine-draft gap={GAP} key={KEY} -->\nTaslak"


def comment(body, assoc="OWNER", login="editor", kind="User", at="2026-12-07T10:00:00Z"):
    return {"body": body, "author_association": assoc, "user": {"login": login, "type": kind}, "created_at": at}


def test_decision_words():
    assert ef.decision("Onaylıyorum") == ("approved", "")
    assert ef.decision("onay") == ("approved", "")
    assert ef.decision("Ret: kaynak zayıf") == ("rejected", "kaynak zayıf")
    assert ef.decision("düzeltme: verim birimi kg/da olmalı\nikinci satır") == ("correction", "verim birimi kg/da olmalı\nikinci satır")
    assert ef.decision("Güzel olmuş, teşekkürler") is None
    assert ef.decision("onaylamıyorum") is None


def test_only_trusted_and_last_decision_counts():
    issues = [{"number": 64, "body": BODY}, {"number": 65, "body": "işaretsiz"}]
    comments = {64: [comment("onay"),
                     comment("ret: sahte", assoc="NONE", login="yabanci"),
                     comment("onay", kind="Bot", login="bot"),
                     comment("düzelt: başlıkta ürün adı olsun"),
                     comment("Ret: Türkiye kanıtı yok", at="2026-12-08T10:00:00Z")]}
    fb = ef.collect(issues, lambda n: comments.get(n, []))
    kinds = sorted(f["kind"] for f in fb)
    assert kinds == ["correction", "rejected"]
    rejected = next(f for f in fb if f["kind"] == "rejected")
    assert rejected["text"] == "Türkiye kanıtı yok" and rejected["gap_id"] == GAP and rejected["issue"] == 64


def test_entries_feed_knowledge(tmp_path):
    fb = [{"gap_id": GAP, "draft_key": KEY, "issue": 64, "kind": "approved", "text": "", "at": "x", "by": "e"},
          {"gap_id": GAP, "draft_key": KEY, "issue": 64, "kind": "correction", "text": "birim", "at": "x", "by": "e"}]
    out = ef.entries(fb)
    assert {e["kind"] for e in out} == {"recommendation_outcome", "editor_correction"}
    assert all(e["origin"] == "editor" for e in out)
    assert knowledge.from_feedback({"feedback": fb}) == out
    assert knowledge.from_feedback(None) == []


def test_run_reads_only(tmp_path):
    calls = []

    class Api:
        def request(self, method, path, payload=None):
            calls.append(method)
            return [{"number": 64, "body": BODY}] if path.startswith("/issues?") else [comment("onay")]

    ef.run(tmp_path, Api())
    assert set(calls) == {"GET"}
    doc = json.loads((tmp_path / "editor-feedback.json").read_text())
    assert doc["publish_enabled"] is False and doc["feedback"][0]["kind"] == "approved"
