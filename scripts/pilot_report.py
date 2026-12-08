"""Pilot raporu (14 Aralık): arşivden ölçülen değerlerle, yalnızca okur. Ölçülmeyen değer "ölçülmedi" yazılır.

Kaynak: data dalındaki research.duckdb (run_ledger, model_usage, knowledge_entries, intake_versions).
İsteğe bağlı: --golden (altın set çıktısı), --uptime-start (servisin sunucuda başlatıldığı an, ISO).
Kesintisiz çalışma süresi yalnızca sunucuda servis başlatıldıysa hesaplanır; GitHub çalışmaları sayılmaz.
"""
import argparse
import json
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

NOT_MEASURED = "ölçülmedi"


def tables(con):
    return {r[0] for r in con.execute("SHOW TABLES").fetchall()}


def collect(db, since, until):
    import duckdb
    out = {}
    with closing(duckdb.connect(str(db), read_only=True)) as con:
        names = tables(con)
        if "run_ledger" in names:
            rows = con.execute("SELECT ts, summary FROM run_ledger WHERE ts >= ? AND ts < ? ORDER BY ts",
                               [since, until]).fetchall()
            summaries = [json.loads(s) if isinstance(s, str) else s for _, s in rows]
            out["runs"] = {"count": len(rows),
                           "first": str(rows[0][0]) if rows else None, "last": str(rows[-1][0]) if rows else None,
                           "news_items": sum(s.get("news_items") or 0 for s in summaries),
                           "max_open_gaps": max((s.get("open_gaps") or 0 for s in summaries), default=0),
                           "avg_sources_ok": round(sum(s.get("sources_ok") or 0 for s in summaries) / len(summaries), 1) if summaries else None}
        if "model_usage" in names:
            rows = con.execute("SELECT provider, count(*), sum(CASE WHEN ok THEN 1 ELSE 0 END) FROM model_usage "
                               "WHERE ts >= ? AND ts < ? GROUP BY provider ORDER BY provider", [since, until]).fetchall()
            out["models"] = {p: {"calls": n, "ok": int(ok or 0)} for p, n, ok in rows}
        if "knowledge_entries" in names:
            # recorded bir GÜN'dür: bitiş günü dahil sayılır.
            rows = con.execute("SELECT kind, count(*) FROM knowledge_entries WHERE recorded >= ? AND recorded <= ? "
                               "GROUP BY kind ORDER BY kind", [since[:10], until[:10]]).fetchall()
            out["knowledge_added"] = dict(rows)
            dec = con.execute("SELECT payload FROM knowledge_entries WHERE kind='recommendation_outcome' AND origin='editor'").fetchall()
            statuses = [json.loads(p)["status"] if isinstance(p, str) else p["status"] for (p,) in dec]
            out["editor_decisions"] = {s: statuses.count(s) for s in sorted(set(statuses))}
        if "intake_versions" in names:
            out["archive_articles"] = con.execute("SELECT count(DISTINCT identity) FROM intake_versions").fetchone()[0]
    return out


def uptime(start, now, label="servis başlangıcı"):
    if not start:
        return {"status": NOT_MEASURED, "reason": "Servis sunucuda henüz başlatılmadı; GitHub çalışmaları kesintisiz çalışma sayılmaz."}
    t0 = datetime.fromisoformat(start.replace("Z", "+00:00"))
    hours = (now - t0).total_seconds() / 3600
    return {"status": "ölçülüyor", "since": start, "label": label, "hours": round(hours, 1), "seven_days_complete": hours >= 168}


def first_server_run(db):
    """SERVER_SERVICE_START yoksa: server_runs'taki ilk kayıt (tahmini başlangıç); kayıt yoksa None."""
    from scripts.uptime_report import load_runs
    runs = load_runs(db)
    return runs[0][0].isoformat() if runs else None


def render(data, period, up, golden=None):
    runs, models = data.get("runs"), data.get("models")
    lines = [f"# AgroEngine pilot raporu ({period[0][:10]} – {period[1][:10]})", "",
             "> Ölçülen değerler arşivden okunmuştur; ölçülmeyenler açıkça belirtilmiştir. Yayın yoktur.", "",
             "## Kesintisiz çalışma (sunucu)"]
    lines.append(f"- {up['status']}: {up.get('reason') or str(up['hours']) + ' saat (7 gün tamam: ' + ('evet' if up['seven_days_complete'] else 'hayır') + ')'}"
                 + (f" — başlangıç {up['since']} ({up['label']})" if up.get("since") else ""))
    lines += ["", "## Çalışmalar"]
    if runs:
        lines += [f"- Çalışma sayısı: {runs['count']} (ilk {runs['first'][:16]}, son {runs['last'][:16]})",
                  f"- Okunan haber (çalışmaların toplamı, tekrarlar dahil): {runs['news_items']}; ortalama çalışan kaynak: {runs['avg_sources_ok']}",
                  f"- En fazla açık eksik: {runs['max_open_gaps']}"]
    else:
        lines.append(f"- {NOT_MEASURED}")
    lines += ["", "## Model çağrıları ve harcama"]
    if models:
        lines += [f"- {p}: {v['calls']} çağrı, {v['ok']} başarılı (%{round(100 * v['ok'] / v['calls']) if v['calls'] else 0})"
                  for p, v in models.items()]
        paid = models.get("claude", {}).get("calls", 0)
        lines.append(f"- Ücretli: Claude {paid} çağrı, Ollama {models.get('ollama', {}).get('calls', 0)} çağrı "
                     "(sıfır harcama kipinden önceki çağrılar dahil; ayrıntı: spend_audit)")
        dead = [p for p, v in models.items() if v["calls"] >= 5 and v["ok"] == 0]
        if dead:
            lines.append(f"- Hiç başarılı çağrısı olmayan sağlayıcı: {', '.join(dead)} — anahtar, kota ya da model kontrol edilmeli")
    else:
        lines.append(f"- {NOT_MEASURED}")
    lines += ["", "## Kalıcı hafıza ve editör"]
    lines.append("- Eklenen bilgi kayıtları: " + (", ".join(f"{k} {v}" for k, v in data.get("knowledge_added", {}).items()) or NOT_MEASURED))
    if (ROOT / "docs/PILOT_IMPACT.md").exists():
        # Pilot sırasında birleşen değişiklikler bazı sayıları bir kerelik etkiledi (ör. AGROVOC alanı → eksik kayıtlarının yeni
        # sürümü, bilimsel künyelerin hazineye girmesi). Okurken docs/PILOT_IMPACT.md dikkate alınmalı.
        lines.append("- Not: pilot sırasında birleşen değişikliklerin ölçümlere etkisi: docs/PILOT_IMPACT.md")
    lines.append("- Editör kararları: " + (", ".join(f"{k} {v}" for k, v in data.get("editor_decisions", {}).items()) or "henüz yok"))
    lines.append(f"- Arşivdeki tekil haber (tüm zamanlar): {data.get('archive_articles', NOT_MEASURED)}")
    lines += ["", "## Kalite (altın değerlendirme seti)"]
    if golden:
        lines += [f"- {g['section']}: doğruluk {g['accuracy']} (eşik {g['threshold']}, {g['status']})" for g in golden]
    else:
        lines.append(f"- {NOT_MEASURED}")
    lines += ["", "## Yayın köprüsü şartları (docs/PUBLISH_BRIDGE.md)"]
    approved = data.get("editor_decisions", {}).get("editör onayladı", 0)
    lines.append(f"- 7 günlük pilot: {'tamam' if up.get('seven_days_complete') else 'tamamlanmadı'}; onaylı taslak: {approved}/5")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pilot raporu (yalnızca okur)")
    ap.add_argument("--db", required=True)
    ap.add_argument("--since", required=True)
    ap.add_argument("--until", default=None)
    ap.add_argument("--uptime-start", default=None)
    ap.add_argument("--uptime-report", default=None, help="scripts/uptime_report.py çıktısı (markdown), rapora eklenir")
    ap.add_argument("--golden", default=None, help="golden_eval.py çıktısı (GOLDEN satırları)")
    ap.add_argument("--out", default="pilot-report.md")
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    until = a.until or now.isoformat()
    golden = None
    if a.golden and Path(a.golden).exists():
        golden = [json.loads(line[7:]) for line in Path(a.golden).read_text(encoding="utf-8").splitlines() if line.startswith("GOLDEN ")]
    data = collect(a.db, a.since, until)
    if a.uptime_start:
        up = uptime(a.uptime_start, now)
    else:
        up = uptime(first_server_run(a.db), now, "tahmini başlangıç (ilk server_runs kaydı)")
    text = render(data, (a.since, until), up, golden)
    if a.uptime_report and Path(a.uptime_report).exists():
        text += "\n" + Path(a.uptime_report).read_text(encoding="utf-8")
    Path(a.out).write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
