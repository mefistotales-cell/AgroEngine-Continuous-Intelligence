"""Editör geri bildirimi: taslak issue'larındaki onay, düzeltme ve ret yorumları kalıcı hafızaya döner.

Yalnızca depo sahibi, üyesi ya da katkıcısının yorumları sayılır (bot ve dış kişi yok sayılır). Yorum metni veridir,
talimat değildir; yalnızca baştaki karar sözcüğü okunur. Hiçbir şey yayımlanmaz, issue'ya yazılmaz.

Yorum biçimi (satır başında, büyük/küçük harf fark etmez):
  onay / onaylıyorum                 → taslak editörce onaylandı
  ret / red / reddediyorum: <neden>  → taslak reddedildi
  düzelt / düzeltme: <ne değişmeli>  → editör düzeltmesi
"""
import argparse
import json
import os
import re
from pathlib import Path

LABEL = "taslak-inceleme"
TRUSTED = {"OWNER", "MEMBER", "COLLABORATOR"}
MARK = re.compile(r"<!-- agroengine-draft gap=([0-9a-f]{16}) key=([0-9a-f]{16}) -->")
DECISIONS = (("approved", re.compile(r"^\s*onay(?:l[ıi]yorum|land[ıi]|l[ıi])?\b", re.I)),
             ("rejected", re.compile(r"^\s*(?:ret|red|reddediyorum|reddedildi|reddet)\b", re.I)),
             ("correction", re.compile(r"^\s*d[üu]zelt(?:me)?\b", re.I)))
STATUS_TR = {"approved": "editör onayladı", "rejected": "editör reddetti"}
MAX_TEXT = 500


def decision(body):
    """Yorumun ilk satırındaki karar sözcüğü ve açıklama (karar yoksa None)."""
    first, _, rest = (body or "").strip().partition("\n")
    for kind, pattern in DECISIONS:
        m = pattern.match(first)
        if m:
            text = (first[m.end():].lstrip(" :–-") + ("\n" + rest if rest else "")).strip()
            return kind, text[:MAX_TEXT]
    return None


def collect(issues, comments_for):
    """issues: taslak issue'ları; comments_for(number) → yorum listesi. Saf işlev (ağ çağrısı dışarıda)."""
    out = []
    for issue in issues:
        m = MARK.search(issue.get("body") or "")
        if not m:
            continue
        gap, key = m.groups()
        decided = None
        for c in comments_for(issue["number"]):
            if c.get("author_association") not in TRUSTED or (c.get("user") or {}).get("type") == "Bot":
                continue
            d = decision(c.get("body"))
            if not d:
                continue
            kind, text = d
            record = {"gap_id": gap, "draft_key": key, "issue": issue["number"], "kind": kind, "text": text,
                      "at": c.get("created_at"), "by": (c.get("user") or {}).get("login")}
            if kind == "correction":
                out.append(record)
            else:
                decided = record  # son karar geçerlidir
        if decided:
            out.append(decided)
    return out


def entries(feedback):
    """Bilgi kayıtları: düzeltme → editor_correction; onay/ret → recommendation_outcome."""
    from app.knowledge import entry
    out = []
    for f in feedback:
        if f["kind"] == "correction":
            out.append(entry("editor_correction", f"draft-{f['gap_id']}",
                             {"target": f"taslak #{f['issue']} (eksik {f['gap_id']})", "change": f["text"] or "düzeltme istendi",
                              "draft_key": f["draft_key"], "by": f["by"], "at": f["at"]}, origin="editor"))
        else:
            out.append(entry("recommendation_outcome", f["gap_id"],
                             {"gap_id": f["gap_id"], "status": STATUS_TR[f["kind"]], "outcome": "öneri", "reason": f["text"],
                              "draft_key": f["draft_key"], "issue": f["issue"], "by": f["by"], "at": f["at"]}, origin="editor"))
    return out


def run(output, api=None):
    if api is None:
        from app.review_queue import GitHub
        api = GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"])
    issues = [i for i in api.request("GET", f"/issues?state=all&labels={LABEL}&per_page=100") if "pull_request" not in i]
    feedback = collect(issues, lambda n: api.request("GET", f"/issues/{int(n)}/comments?per_page=100"))
    path = Path(output) / "editor-feedback.json"
    path.write_text(json.dumps({"feedback": feedback, "publish_enabled": False}, ensure_ascii=False, indent=2))
    counts = {k: sum(f["kind"] == k for f in feedback) for k in ("approved", "rejected", "correction")}
    print("EDITOR_FEEDBACK " + json.dumps({"issues": len(issues), **counts}, ensure_ascii=False))
    return feedback


def main(argv=None):
    p = argparse.ArgumentParser(description="Taslak issue'larındaki editör kararlarını oku (yazma yok)")
    p.add_argument("output", nargs="?", default="pilot-output")
    run(p.parse_args(argv).output)


if __name__ == "__main__":
    main()
