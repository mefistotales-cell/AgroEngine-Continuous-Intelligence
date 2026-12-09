"""Kanıt inceleme kuyruğu ve izleme raporları."""

import argparse
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from app.agtech import BASE_FIELDS, DATA, csvout, pilots
from app.agtech_discovery import save

# Başlık düzeyinde tutucu aday elemesi. Editörün yöntem ve bulgu incelemesi ayrıca yapılır.
PATTERNS = [
    r"irrigation schedul",
    r"soil moisture sensor",
    r"weed detect",
    r"variable.rate nitrogen",
    r"citrus.*harvest|harvest.*citrus",
    r"robot.*weed|weed.*robot",
    r"greenhouse.*(energy|thermal)|energy.*greenhouse",
    r"solar.*irrigat|irrigat.*solar",
    r"agrivolta",
    r"tomato.*postharvest|postharvest.*tomato",
    r"olive.*pruning|pruning.*olive",
    r"plant disease.*detect|detect.*plant disease",
    r"precision.*feed.*(dairy|cow|heifer)|dairy.*precision.*feed",
    r"automatic milking",
    r"cooling.*dairy cow|dairy cow.*cooling",
    r"(agricultur|farm).*machin.*shar|machin.*shar.*farm",
    r"open.source.*irrigat|irrigat.*open.source",
    r"(fruit|food|fresh|vegetable|agri|meat|fish|milk|dairy).*cold.chain|cold.chain.*(fruit|food|fresh|vegetable|agri|meat|fish|milk|dairy)",
    r"orchard.*frost|frost.*orchard",
    r"farm management information system",
]


def shortlist(records, asof):
    seen = set()
    for w in records:
        title = " ".join(w["title"].split())
        norm = re.sub(r"\W+", " ", title.casefold()).strip()
        if (
            not 10 <= len(title) <= 280
            or w["work_type"] not in ("article", "review")
            or not w["publication_date"]
            or w["publication_date"] > asof
            or re.search(
                r"^(review for|retraction|correction|erratum|corrigendum|retracted)",
                norm,
            )
            or not w.get("venue_id")
            or norm in seen
        ):
            continue
        ids = [i for i in w["pilot_ids"] if re.search(PATTERNS[i - 1], title, re.I)]
        if ids:
            seen.add(norm)
            yield {**w, "title": title, "pilot_ids": ids}


def build(snapshot, out, day):
    data = json.loads(snapshot.read_text())
    src = list(shortlist(data["records"], day))
    out.mkdir(parents=True, exist_ok=True)
    cases = {p["id"]: p for p in pilots()}
    # Aynı kümede çok kayıt olsa bile küçük konu kümeleri ilk sayfalarda görünür.
    ordered = sorted(src, key=lambda w: w["publication_date"], reverse=True)
    buckets = [[w for w in ordered if w["pilot_ids"][0] == i] for i in cases]
    ordered = [
        b[n]
        for n in range(max(map(len, buckets), default=0))
        for b in buckets
        if len(b) > n
    ]
    if ordered:
        csvout(
            out / "arastirma_sorulari.csv",
            (
                {
                    "sira": n,
                    "pilot": w["pilot_ids"][0],
                    "yayin": w["title"],
                    "soru": f"{cases[w['pilot_ids'][0]]['region']} koşullarında bu çalışmanın yöntemiyle "
                    f"«{cases[w['pilot_ids'][0]]['kpi']}» nasıl ölçülür? Hangi aktarım varsayımı sınanmalıdır?",
                    "doi": w["doi"],
                    "durum": "kaynaklı konu adayı",
                }
                for n, w in enumerate(ordered, 1)
            ),
        )
    save(out / "yayin_inceleme_kuyrugu.json", ordered)
    for days, label in [(1, "gunluk"), (7, "haftalik"), (30, "aylik")]:
        start = (date.fromisoformat(day) - timedelta(days=days - 1)).isoformat()
        recent = [w for w in ordered if start <= w["publication_date"] <= day]
        save(
            out / (label + ".json"),
            {
                "start": start,
                "end": day,
                "scope": "örneklemde yayın tarihi",
                "incomplete_queries": data["errors"],
                "counts_by_pilot": dict(
                    Counter(i for w in recent for i in w["pilot_ids"])
                ),
                "review_queue": recent,
            },
        )
    return len(ordered)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--day", default=date.today().isoformat())
    args = p.parse_args()
    print(build(args.snapshot, args.out, args.day))
