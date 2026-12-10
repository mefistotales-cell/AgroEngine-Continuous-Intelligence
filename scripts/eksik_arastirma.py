"""Merkezi eksik envanterinden araştırma döngüsü: yeni motor değil, mevcut adımları sırayla çağırır.

1. `knowledge.research_requests`: açık eksikler, öncelik sırasıyla (P0 → P3), envanterdeki `arama` sorgusuyla.
2. `science_fulltext.seed`: Europe PMC açık erişim (CC lisanslı), Türkiye adresli künyeler; hazinede olan anahtar atlanır.
3. `knowledge.store`: künyeler hazineye (B1; tam metin incelenmiş sayılmaz).
4. `science_fulltext.run`: tam metin incelemesi (B2/B3), aynı anahtarın yeni sürümü.
5. `knowledge.closures_from_research`: motorun kapanış önerileri (yalnız `kismi`) → `gap-closures.json`.

Yalnız verilen arşiv kopyasına yazar (üretimde tek yazar `knowledge.run`'dır). Europe PMC'ye aynı anda tek iş.
Kullanım: python scripts/eksik_arastirma.py <cikti> --archive <research.duckdb kopyası> [--per-request 4]
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import knowledge  # noqa: E402
from app.comparison import science_fulltext as ft  # noqa: E402


def research_count(db):
    import duckdb
    from contextlib import closing
    with closing(duckdb.connect(str(db), read_only=True)) as c:
        return dict(c.execute("SELECT science_level, count(*) FROM (SELECT payload->>'science_level' AS science_level, row_number() "
                              "OVER (PARTITION BY kind, key ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) "
                              "DESC NULLS LAST, digest) rn FROM knowledge_entries WHERE kind='research') WHERE rn=1 "
                              "GROUP BY 1").fetchall())


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("output")
    a.add_argument("--archive", required=True)
    a.add_argument("--per-request", type=int, default=4)
    a.add_argument("--only", help="virgülle eksik kimlikleri (deneme için)")
    args = a.parse_args(argv)
    out, db, day = Path(args.output), Path(args.archive), time.strftime("%Y-%m-%d", time.gmtime())
    out.mkdir(parents=True, exist_ok=True)
    inv = knowledge.inventory()
    before_closures = knowledge.latest(db, ["gap_closure"])
    before = research_count(db)
    req = knowledge.research_requests(inv, before_closures)
    if args.only:
        keep = set(args.only.split(","))
        req["requests"] = [r for r in req["requests"] if r["gap_id"] in keep]
    (out / "eksik-talepleri.json").write_text(json.dumps(req, ensure_ascii=False, indent=1))
    seed = ft.seed(req["requests"], per_request=args.per_request, known=ft.known_keys(db), today=day)
    (out / "science-seed.json").write_text(json.dumps(seed, ensure_ascii=False, indent=1))
    knowledge.store(db, [knowledge.entry(e["kind"], e["key"], e["payload"], e["sources"], e["origin"]) for e in seed["entries"]], day)
    full = ft.run(out, db, limit=max(1, len(seed["entries"])), today=day)
    knowledge.store(db, [knowledge.entry(e["kind"], e["key"], e["payload"], e["sources"], e["origin"]) for e in full["entries"]], day)
    research = [e for e in knowledge.latest(db, ["research"]) if e["origin"] == "science"]
    prop = knowledge.closures_from_research(research, inv)
    (out / "gap-closures.json").write_text(json.dumps(prop, ensure_ascii=False, indent=1))
    ok, rejected = knowledge.from_closures(prop, inv)
    knowledge.store(db, ok, day)
    after_closures = knowledge.latest(db, ["gap_closure"])
    cov = knowledge.coverage(inv, after_closures, rejected)
    after = research_count(db)
    summary = {
        "tarih": day, "talep": len(req["requests"]), "sorgusuz_eksik": len(req["sorgusuz"]),
        "europepmc_bulunan": seed.get("found"), "europepmc_hata": seed.get("errors"),
        "yeni_kunye": len(seed["entries"]), "tam_metin_islenen": full.get("processed"), "tam_metin_engel": full.get("blocked"),
        "tam_metin_hata": full.get("failed"), "duzeyler": full.get("levels"),
        "hazine_arastirma_once": before, "hazine_arastirma_sonra": after,
        "yeni_dogrulanmis_kayit": sum(v for k, v in after.items() if k in ("B2", "B3", "B4", "B5", "B6"))
                                  - sum(v for k, v in before.items() if k in ("B2", "B3", "B4", "B5", "B6")),
        "kapanis_onerisi": len(prop["closures"]), "kapanis_reddedilen": rejected,
        "kapatilan_eksik": cov["durum"]["kapandi"] - sum(1 for c in before_closures if c["payload"]["status"] == "kapandi"),
        "kismi_ilerleyen": sorted(c["gap_id"] for c in prop["closures"]),
        "kapsam": cov["durum"], "publish_enabled": False,
    }
    (out / "bilgi-kapsami.json").write_text(json.dumps(cov, ensure_ascii=False, indent=2))
    (out / "eksik-arastirma-ozet.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    main()
