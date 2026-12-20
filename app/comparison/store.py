"""Türkiye–dünya karşılaştırmalarının kalıcı tablosu (ortak bilgi hazinesi).

Kaynak okuma her çalışmada eksik kaydını (data dalı: archive/gaps-registry.json) yeniden yazar; geçmiş durumlar
(açık → kapandı, aşıldı) dosyada kaybolur. Bu modül her karşılaştırmayı sürümlü olarak `comparisons` tablosuna
yazar: kayıt değişirse yeni sürüm eklenir, eskisi silinmez. Böylece hangi karşılaştırmanın ne zaman açıldığı,
hangi değerlerle yapıldığı ve nasıl sonuçlandığı izlenebilir. Yapay zekâ kullanılmaz.

Kullanım (GitHub, server-sync; tek yazar):
  python -m app.comparison.store --registry memory-data/archive/gaps-registry.json --archive memory-data/archive/research.duckdb
"""
from app.consistency import open_archive_db
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

DDL = ("CREATE TABLE IF NOT EXISTS comparisons (id VARCHAR, digest VARCHAR, type VARCHAR, title VARCHAR, metric VARCHAR, "
       "subjects JSON, period VARCHAR, turkey_value VARCHAR, world_value VARCHAR, world_region VARCHAR, unit VARCHAR, "
       "percent_difference VARCHAR, direction VARCHAR, status VARCHAR, confidence VARCHAR, evidence JSON, "
       "evidence_domains INTEGER, cukurova_priority BOOLEAN, first_seen VARCHAR, last_seen VARCHAR, payload JSON, "
       "recorded_at TIMESTAMP, PRIMARY KEY (id, digest))")
# Her çalışmada değişen ama karşılaştırmanın içeriği olmayan alanlar sürüm üretmez.
VOLATILE = {"last_seen", "possible_turkey_counterparts", "possible_turkey_counterparts_note"}


def digest(gap):
    body = {k: v for k, v in gap.items() if k not in VOLATILE}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]


def row(gap, now):
    status = "superseded" if gap.get("superseded_on") else gap.get("status")
    return [gap["id"], digest(gap), gap.get("type"), gap.get("title"), gap.get("metric"),
            json.dumps(gap.get("subjects") or [], ensure_ascii=False), gap.get("period"), gap.get("turkey_value"),
            gap.get("world_value"), gap.get("comparison_world_region"), gap.get("unit"),
            None if gap.get("percent_difference") is None else str(gap["percent_difference"])[:24], gap.get("direction"),
            status, gap.get("confidence"), json.dumps(gap.get("evidence") or [], ensure_ascii=False),
            gap.get("evidence_domains"), bool(gap.get("cukurova_priority")), gap.get("first_seen"), gap.get("last_seen"),
            json.dumps(gap, ensure_ascii=False), now]


def store(registry, archive):
    import duckdb
    gaps = registry.get("gaps", []) if isinstance(registry, dict) else registry
    gaps = [g for g in gaps if isinstance(g, dict) and g.get("id")]
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        before = db.execute("SELECT count(*) FROM comparisons").fetchone()[0]
        db.execute("BEGIN")
        try:
            for g in gaps:
                db.execute("INSERT OR IGNORE INTO comparisons VALUES (" + ",".join("?" * 22) + ")", row(g, now))
                # Son görülme tarihi sürüm üretmez ama en son sürümde güncel tutulur.
                db.execute("UPDATE comparisons SET last_seen = ? WHERE id = ? AND digest = ?", [g.get("last_seen"), g["id"], digest(g)])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        total = db.execute("SELECT count(*) FROM comparisons").fetchone()[0]
        ids = db.execute("SELECT count(DISTINCT id) FROM comparisons").fetchone()[0]
    summary = {"input": len(gaps), "new_versions": total - before, "versions": total, "comparisons": ids}
    print("COMPARISONS " + json.dumps(summary, ensure_ascii=False))
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--registry", required=True)
    ap.add_argument("--archive", required=True)
    a = ap.parse_args()
    if not Path(a.registry).exists() or not Path(a.archive).exists():
        print("COMPARISONS eksik kaydı ya da hazine yok; atlandı")
        return
    store(json.loads(Path(a.registry).read_text(encoding="utf-8")), a.archive)


if __name__ == "__main__":
    main()
