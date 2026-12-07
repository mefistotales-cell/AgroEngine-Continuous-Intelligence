"""V9 PR G — Haftalık "Türkiye eksikler raporu" issue'su. Yayın yoktur.

Kalıcı eksik kaydı (`data` dalı → archive/gaps-registry.json) içinden en çok kanıt toplayan 10 açık eksik,
öneri kartı durumu ve altı karar sorusundan kaçının cevaplandığıyla listelenir. Her ISO haftası tek issue;
aynı hafta içindeki çalışmalar onu günceller, önceki haftanın issue'su kapanır.
"""
import json
import os
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from app.comparison.gaps import tr

LABEL = "eksikler-raporu"
PREFIX = "Türkiye eksikler raporu — "


def week_title(day):
    year, week, _ = date.fromisoformat(day).isocalendar()
    return f"{PREFIX}{year}-H{week:02d}"


def ranked(gaps, limit=10):
    open_gaps = [g for g in gaps if g.get("status") == "open"]
    return sorted(open_gaps, key=lambda g: (-g.get("evidence_domains", 0), not g.get("cukurova_priority"),
                                            g.get("first_seen", ""), g["id"]))[:limit]


def render(registry, cards, day):
    card_by_gap = {c["gap_id"]: c for c in (cards or {}).get("cards", [])}
    top = ranked(registry.get("gaps", []))
    lines = ["**Karar destek raporu — otomatik yayın kapalı.** Eksikler kalıcı kayıttan gelir; yeni kanıtla güncellenir.", ""]
    if not top:
        lines.append("Bu hafta açık eksik yok.")
    else:
        lines += ["| # | Eksik | Ürün | Güven | Yayıncılar | İlk görülme | Öneri | Altı sorudan cevaplı | Eksik bilgi |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for n, g in enumerate(top, 1):
            card = card_by_gap.get(g["id"], {})
            decision = card.get("decision_support") or {}
            answered = f"{decision['answered']}/{decision['total']}" if decision else "—"
            missing = "; ".join(card.get("missing", [])[:3]) or ("iki bağımsız kaynak" if g.get("weak_evidence") else "—")
            if card.get("editor_history"):
                missing = f"{card['editor_history']['status']} (#{card['editor_history'].get('issue')}); " + missing
            cells = [str(n), g["title"], ", ".join(tr(s) for s in g.get("subjects") or []) or "—", g["confidence"],
                     ", ".join(g.get("evidence_publishers") or []), g.get("first_seen", "—"),
                     card.get("status", "kart yok"), answered, missing]
            lines.append("| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cells) + " |")
    with_tr = [g for g in top if g.get("possible_turkey_counterparts")]
    if with_tr:
        lines += ["", "**Olası Türkiye karşılıkları** (sunucu SearXNG araması; eşleşme kanıtı değildir, editör inceler):"]
        for g in with_tr:
            links = ", ".join(f"[{c['domain']}]({c['url']})" for c in g["possible_turkey_counterparts"])
            lines.append(f"- {g['title'].replace('|', '/')}: {links}")
    total = len([g for g in registry.get("gaps", []) if g.get("status") == "open"])
    closed = len([g for g in registry.get("gaps", []) if g.get("status") == "closed"])
    lines += ["", f"- Açık eksik: {total}", f"- Kapanmış eksik: {closed}", f"- Rapor tarihi: {day}"]
    return "\n".join(lines) + "\n"


def sync(api, day, body):
    title = week_title(day)
    api.ensure_label()
    issues = api.list_issues()
    current = [i for i in issues if i["title"] == title]
    if current:
        result = api.update(min(current, key=lambda i: i["number"])["number"], {"body": body, "state": "open"})
    else:
        result = api.create({"title": title, "body": body, "labels": [LABEL]})
    for i in issues:
        if i["number"] != result["number"] and i["state"] == "open" and i["title"].startswith(PREFIX):
            api.update(i["number"], {"state": "closed"})
    return result


class GitHub:
    def __init__(self, token, repo):
        from app.review_queue import GitHub as Base
        self._base = Base(token, repo)

    def request(self, method, path, payload=None):
        return self._base.request(method, path, payload)

    def ensure_label(self):
        import urllib.error
        try:
            self.request("GET", "/labels/" + LABEL)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            self.request("POST", "/labels", {"name": LABEL, "color": "0e8a16", "description": "Haftalık Türkiye eksikler raporu"})

    def list_issues(self):
        return [i for i in self.request("GET", f"/issues?state=all&labels={LABEL}&per_page=100") if "pull_request" not in i]

    def create(self, payload):
        return self.request("POST", "/issues", payload)

    def update(self, number, payload):
        return self.request("PATCH", f"/issues/{int(number)}", payload)


def run(registry_path, cards_path=None, apply=False, day=None):
    day = day or datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
    registry_file = Path(registry_path)
    if not registry_file.exists():
        raise FileNotFoundError(f"Eksik kaydı yok: {registry_file}")
    registry = json.loads(registry_file.read_text())
    cards = json.loads(Path(cards_path).read_text()) if cards_path and Path(cards_path).exists() else None
    body = render(registry, cards, day)
    registry_file.with_name("weekly-gaps.md").write_text(body)
    if apply:
        if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") not in ("push", "schedule", "workflow_dispatch"):
            raise RuntimeError("Issue writes restricted to trusted main runs")
        result = sync(GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]), day, body)
        print(json.dumps({"weekly_issue": result["number"], "title": week_title(day), "publish_enabled": False}, ensure_ascii=False))
    return body


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("registry")
    parser.add_argument("--cards")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    run(args.registry, args.cards, args.apply)
