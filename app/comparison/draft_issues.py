"""Editör onayı bekleyen taslakları GitHub issue'su olarak sunar; yayın yapmaz.

Her eksik için tek issue. Aynı kanıt ve brif için yeni issue açılmaz, mevcut issue'nun üzerine
yazılmaz (editörün okuduğu metin değişmesin). Kanıt ya da brif değişince eski issue kapanır, yenisi açılır.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

from app.comparison import evidence_kinds

LABEL = "taslak-inceleme"
MARK = "<!-- agroengine-draft gap={gap} key={key} -->"


def fingerprint(brief):
    """Taslağı belirleyen girdiler: olgular, öneri, kanıt kaynakları (model metni değil)."""
    basis = {k: brief.get(k) for k in ("facts", "recommendation", "required_sources", "seo_phrase", "outline")}
    if brief.get("editor_corrections"):  # yalnızca varsa: düzeltilmemiş taslakların parmak izi değişmez
        basis["editor_corrections"] = [c["text"] for c in brief["editor_corrections"]]
    return hashlib.sha256(json.dumps(basis, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def review_lines(review):
    if not review:
        return []
    who = f"{review.get('writer') or '?'} yazdı, {review.get('reviewer') or '?'} denetledi"
    lines = [f"**Bağımsız denetim:** {review['verdict']} ({who})"]
    lines += [f"- {i}" for i in review.get("issues", [])]
    if review.get("reason"):
        lines.append(f"- denetim yapılamadı: {review['reason']}")
    return lines


def image_lines(images):
    """Openverse adayları (app.image_check): lisans doğrulandı, kullanım editör onayına bağlı."""
    if not images:
        return []
    out = ["### Görsel adayları (lisans ve bağlam denetlendi; temsili görsel, kullanım editör onayına bağlı)"]
    for i in images:
        notes = f" — {'; '.join(i['notes'])}" if i.get("notes") else ""
        out.append(f"- [{i.get('title') or i.get('id')}]({i['source']}) · {i['license']} {i.get('license_version') or ''}".rstrip()
                   + f" · atıf: {i.get('attribution') or i.get('creator') or 'gerekmez'}{notes}")
    return [*out, ""]


def seo_lines(seo):
    """SEO önerisi (yapay zekâsız; canlı siteye yazılmaz)."""
    if not seo:
        return []
    out = ["### SEO önerisi (editör uygular; siteye yazılmadı)",
           f"- **Başlık** ({seo['title_length']} karakter): {seo['title']}",
           f"- **Meta açıklaması**: {seo['meta_description']}",
           f"- **Anahtar kelimeler**: {', '.join(seo['keywords'])}",
           f"- **Arama niyeti**: {seo['search_intent']}"]
    if seo.get("related_content"):
        out.append("- **İlgili içerik (iç bağlantı önerisi)**: " + "; ".join(f"[{r['title']}]({r['url']})" for r in seo["related_content"]))
    out += [f"- Uyarı: {c}" for c in seo.get("checks", [])]
    return out + [""]


def render(doc):
    b, d = doc["brief"], doc["draft"]
    key = fingerprint(b)
    lines = [MARK.format(gap=b["gap_id"], key=key),
             "> **Editör onayı bekliyor — yayımlanmadı.** Otomatik yayın kapalı. Model taslağıdır; "
             "sayıları ve atıfları kaynaklardan kontrol edin.",
             "",
             f"**SEO başlığı:** {d['seo_title']}",
             f"**Kategori:** {b['category']} · **Güven:** {b.get('confidence')} · **Denetim:** {d.get('checks', '-')}",
             *([f"**Hesaplanan sayılar** (kaynaklı değerlerin farkı ya da yüzde farkı; kontrol edin): {', '.join(d['computed_numbers'])}"]
               if d.get("computed_numbers") else []),
             *review_lines(d.get("independent_review")),
             *(["**Uygulanan editör düzeltmeleri:** " + "; ".join(f"#{c['issue']}: {c['text']}" for c in b["editor_corrections"])]
               if b.get("editor_corrections") else []),
             "", "---", "", d["draft"].strip(), "", "---", "",
             *([*evidence_kinds.lines(b["evidence_kinds"]), ""] if b.get("evidence_kinds") else []),
             *image_lines(doc.get("images")),
             *seo_lines(doc.get("seo")),
             "### Kaynaklar"]
    lines += [f"{i}. {u}" for i, u in enumerate(d.get("sources", []), 1)]
    lines += ["", "**Karar:** yorumun ilk satırına `onay`, `düzelt: <ne değişmeli>` ya da `ret: <neden>` yazın. "
                  "Kararlar araştırma hafızasına işlenir; onay yayın anlamına gelmez. Kapatmak yeni taslak istemez."]
    return f"Taslak: {d['seo_title']}", "\n".join(lines) + "\n", key


def plan(docs, issues):
    """Yapılacak işlemler: ('create', title, body) / ('close', number). Saf fonksiyon, test edilir."""
    actions = []
    for doc in docs:
        if doc.get("draft", {}).get("status") != "editor_review":
            continue
        title, body, key = render(doc)
        gap = doc["brief"]["gap_id"]
        mine = [i for i in issues if f"agroengine-draft gap={gap} " in (i.get("body") or "")]
        if any(f"key={key} " in i["body"] for i in mine):
            continue  # aynı girdilerle taslak zaten sunulmuş (açık ya da kapalı)
        actions += [("close", i["number"]) for i in mine if i["state"] == "open"]
        actions.append(("create", title, body))
    return actions


def run(output, apply=False):
    files = sorted((Path(output) / "drafts").glob("*.json"))
    docs = [json.loads(f.read_text()) for f in files]
    if not apply:
        ready = [d for d in docs if d.get("draft", {}).get("status") == "editor_review"]
        print(json.dumps({"drafts_ready": len(ready), "publish_enabled": False}))
        return []
    if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") not in ("push", "schedule", "workflow_dispatch"):
        raise RuntimeError("Issue writes restricted to trusted main runs")
    from app.comparison.weekly_gaps import GitHub
    api = GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"])
    import urllib.error
    try:
        api.request("GET", "/labels/" + LABEL)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        api.request("POST", "/labels", {"name": LABEL, "color": "fbca04", "description": "Editör onayı bekleyen model taslağı"})
    issues = [i for i in api.request("GET", f"/issues?state=all&labels={LABEL}&per_page=100") if "pull_request" not in i]
    actions = plan(docs, issues)
    done = []
    for a in actions:
        if a[0] == "close":
            api.update(a[1], {"state": "closed"})
            done.append({"closed": a[1]})
        else:
            done.append({"created": api.create({"title": a[1][:250], "body": a[2], "labels": [LABEL]})["number"]})
    print(json.dumps({"draft_issues": done, "publish_enabled": False}, ensure_ascii=False))
    return done


def main(argv=None):
    p = argparse.ArgumentParser(description="Editör onayı bekleyen taslakları issue olarak sun (yayın yok)")
    p.add_argument("output")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args(argv)
    run(a.output, a.apply)


if __name__ == "__main__":
    main()
