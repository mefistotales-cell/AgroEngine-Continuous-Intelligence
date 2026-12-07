"""Her çalışma için tek özet kayıt (run ledger) ve kaynak devre kesici.

Her kaynak okuma çalışması sonunda tek satır: taranan/çalışan/başarısız kaynak, toplanan haber, yeni hafıza
sürümü, açık eksik ve somut gelişme sayısı, taslak sonucu, sağlayıcı başına model çağrısı. Satırlar
research.duckdb içindeki run_ledger tablosunda birikir ve data dalında kalıcıdır.

Devre kesici: son 3 çalışmada üst üste başarısız olan kaynak "degraded" sayılır ve rapora yazılır.
Kaynak kendiliğinden kapatılmaz; kapatma ya da düzeltme PR ile yapılır.
"""
import argparse
import json
import os
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DEGRADED_AFTER = 3
DDL = ("CREATE TABLE IF NOT EXISTS run_ledger (run_id VARCHAR, ts TIMESTAMP, summary JSON, failed_sources JSON, "
       "PRIMARY KEY(run_id))")


def summarize(output):
    p = Path(output)
    load = lambda name: json.loads((p / name).read_text()) if (p / name).exists() else {}
    intake, gaps, drafts = load("source-intake.json"), load("gaps-report.json"), load("drafts-report.json")
    knowledge, comparison = load("knowledge-report.json"), load("comparison-report.json")
    science, queue = load("science-report.json"), load("analysis-queue.json")
    content = load("content-report.json")
    sources = intake.get("sources", [])
    failed = sorted(s["name"] for s in sources if s.get("status") != "ok")
    open_gaps = [g for g in gaps.get("gaps", []) if g.get("status") == "open"]
    items = drafts.get("items", [])
    summary = {
        "sources_registered": intake.get("registered_sources", len(sources)),
        "sources_ok": sum(s.get("status") == "ok" for s in sources),
        "sources_failed": len(failed),
        "news_items": len(intake.get("candidates", [])),
        "world_funnel": comparison.get("funnel"),
        "memory_versions_added": knowledge.get("added_versions"),
        "open_gaps": len(open_gaps),
        "developments": sum(g.get("type") == "practice_absent" for g in open_gaps),
        "developments_multi_publisher": sum(g.get("type") == "practice_absent" and g.get("evidence_domains", 0) >= 2 for g in open_gaps),
        "science": {k: science.get(k) for k in ("checked", "with_papers", "papers")} if science else None,
        "drafts": {s: sum(i["status"] == s for i in items) for s in sorted({i["status"] for i in items})},
        "content": {k: content.get(k) for k in ("attempted", "readable", "by_extractor")} if content else None,
        "model_usage": drafts.get("model_usage", {}),
        # Hibrit çalışma: model bekleyen analizler ve bu çalışmada kuyruktan tamamlananlar.
        "analysis_queue": {k: queue.get(k) for k in ("pending", "needs_editor", "stale_pending", "this_run")} if queue else None,
        "publish_enabled": False,
    }
    return summary, failed


def degraded(history, current_failed, limit=DEGRADED_AFTER):
    """history: önceki çalışmaların başarısız kaynak listeleri (yeniden eskiye)."""
    runs = [set(current_failed)] + [set(h) for h in history[: limit - 1]]
    if len(runs) < limit:
        return []
    return sorted(set.intersection(*runs))


def record(output, db_path, run_id=None):
    import duckdb
    summary, failed = summarize(output)
    run_id = run_id or os.environ.get("GITHUB_RUN_ID") or datetime.now(timezone.utc).strftime("local-%Y%m%d%H%M%S")
    with closing(duckdb.connect(str(db_path))) as db:
        db.execute(DDL)
        history = [json.loads(r[0]) for r in db.execute(
            "SELECT failed_sources FROM run_ledger WHERE run_id <> ? ORDER BY ts DESC LIMIT ?", [run_id, DEGRADED_AFTER]).fetchall()]
        summary["degraded_sources"] = degraded(history, failed)
        # Motor kaydı: hazine sayımı, motor başına katkı (önceki çalışmaya göre) ve kanıt sözleşmesi uyumu.
        from app import engine_registry
        previous = db.execute("SELECT summary FROM run_ledger WHERE run_id <> ? ORDER BY ts DESC LIMIT 1", [run_id]).fetchone()
        prev_counts = json.loads(previous[0]).get("store_counts") if previous else None
        summary["store_counts"] = engine_registry.store_counts(db)
        summary["engine_contributions"] = engine_registry.contributions(summary["store_counts"], prev_counts)
        summary["evidence_contract"] = engine_registry.contract(db)
        db.execute("INSERT OR REPLACE INTO run_ledger VALUES (?, ?, ?, ?)",
                   [run_id, datetime.now(timezone.utc).replace(tzinfo=None), json.dumps(summary, ensure_ascii=False), json.dumps(failed)])
    (Path(output) / "run-ledger.json").write_text(json.dumps({"run_id": run_id, **summary}, ensure_ascii=False, indent=2))
    print("RUN_LEDGER " + json.dumps({"run_id": run_id, **summary}, ensure_ascii=False))
    return summary


def main(argv=None):
    a = argparse.ArgumentParser(description="Çalışma özetini run_ledger tablosuna yaz (yayın yok)")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--db", default=None)
    args = a.parse_args(argv)
    record(args.output, args.db or Path(args.output) / "research.duckdb")


if __name__ == "__main__":
    main()
