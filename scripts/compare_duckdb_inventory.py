"""Canlı VPS DuckDB salt okunur envanterini origin/data archive/research.duckdb ile tablo bazında karşılaştırır."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
from pathlib import Path
from typing import Any

import duckdb


DISCLAIMER = (
    "Yazıcı kapıları yarış riskini azaltır ve işlem sırasındaki değişikliği tespit eder; "
    "agroengine-cycle.timer'ın işlem sırasında tetiklenmesini mutlak olarak engellemez. "
    "Güvenli okuma garanti edilemiyorsa Mod 2/3 çalışmayı reddeder veya sonucu geçersiz sayar."
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_duckdb_readonly(db_path: Path) -> dict[str, Any]:
    """Yerel (ör. origin/data) DuckDB dosyasını salt okunur açıp tablo/satır/boyut/hash envanteri çıkarır."""
    if not db_path.is_file():
        raise FileNotFoundError(f"DuckDB dosyası bulunamadı: {db_path}")

    size_bytes = db_path.stat().st_size
    digest = sha256_file(db_path)

    con = duckdb.connect(str(db_path), read_only=True)
    try:
        rows = con.execute(
            """
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_schema NOT IN ('information_schema', 'pg_catalog')
              AND table_type = 'BASE TABLE'
            ORDER BY table_schema, table_name
            """
        ).fetchall()
        tables: list[dict[str, Any]] = []
        summaries: dict[str, Any] = {}
        for schema, name in rows:
            q_schema = schema.replace('"', '""')
            q_name = name.replace('"', '""')
            cnt = int(con.execute(f'SELECT COUNT(*) FROM "{q_schema}"."{q_name}"').fetchone()[0])
            key = name if schema == "main" else f"{schema}.{name}"
            tables.append({"schema": schema, "table": name, "qualified": key, "rows": cnt})
            if name in ("livestock_versions", "news"):
                cols = [
                    r[0]
                    for r in con.execute(
                        """
                        SELECT column_name
                        FROM information_schema.columns
                        WHERE table_schema = ? AND table_name = ?
                        ORDER BY ordinal_position
                        """,
                        [schema, name],
                    ).fetchall()
                ]
                summaries[key] = {"rows": cnt, "columns": cols}
    finally:
        con.close()

    return {
        "db_file": {
            "path": str(db_path),
            "size_bytes": size_bytes,
            "sha256": digest,
        },
        "tables": tables,
        "table_count": len(tables),
        "total_rows": sum(t["rows"] for t in tables),
        "summaries": summaries,
    }


def _table_map(inventory: dict[str, Any]) -> dict[str, int]:
    result: dict[str, int] = {}
    for entry in inventory.get("tables", []):
        key = entry.get("qualified")
        if not key:
            schema = entry.get("schema", "main")
            name = entry["table"]
            key = name if schema == "main" else f"{schema}.{name}"
        result[str(key)] = int(entry["rows"])
    return result


def compare_inventories(live_inv: dict[str, Any], git_inv: dict[str, Any]) -> dict[str, Any]:
    """Canlı VPS envanteri ile origin/data envanterini tablo bazında karşılaştırır."""
    live_tables = _table_map(live_inv)
    git_tables = _table_map(git_inv)
    all_names = sorted(set(live_tables) | set(git_tables))

    table_diffs: list[dict[str, Any]] = []
    only_in_live: list[str] = []
    only_in_git_data: list[str] = []
    changed_tables: list[str] = []

    for name in all_names:
        in_live = name in live_tables
        in_git = name in git_tables
        live_rows = live_tables.get(name)
        git_rows = git_tables.get(name)
        if in_live and not in_git:
            status = "only_in_live"
            delta = live_rows
            only_in_live.append(name)
        elif in_git and not in_live:
            status = "only_in_git_data"
            assert git_rows is not None
            delta = -git_rows
            only_in_git_data.append(name)
        else:
            assert live_rows is not None and git_rows is not None
            delta = live_rows - git_rows
            if delta == 0:
                status = "same"
            else:
                status = "changed"
                changed_tables.append(name)
        table_diffs.append(
            {
                "table": name,
                "live_rows": live_rows,
                "git_data_rows": git_rows,
                "delta": delta,
                "status": status,
            }
        )

    live_file = live_inv.get("db_file", {})
    git_file = git_inv.get("db_file", {})
    live_size = int(live_file.get("size_bytes", 0))
    git_size = int(git_file.get("size_bytes", 0))
    live_sha = str(live_file.get("sha256", ""))
    git_sha = str(git_file.get("sha256", ""))

    total_live_rows = sum(live_tables.values())
    total_git_rows = sum(git_tables.values())

    now_utc = datetime.datetime.now(datetime.timezone.utc)
    now_ist = now_utc + datetime.timedelta(hours=3)

    return {
        "generated_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_at_tsi": now_ist.strftime("%Y-%m-%d %H:%M:%S TSİ"),
        "live_immutable_during_read": bool(live_inv.get("immutable_during_read", False)),
        "guvenlik_notu": DISCLAIMER,
        "file_comparison": {
            "live_size_bytes": live_size,
            "git_data_size_bytes": git_size,
            "size_delta_bytes": live_size - git_size,
            "live_sha256": live_sha,
            "git_data_sha256": git_sha,
            "sha256_match": bool(live_sha and git_sha and live_sha == git_sha),
        },
        "summary": {
            "live_table_count": len(live_tables),
            "git_data_table_count": len(git_tables),
            "total_live_rows": total_live_rows,
            "total_git_data_rows": total_git_rows,
            "total_row_delta": total_live_rows - total_git_rows,
            "only_in_live": only_in_live,
            "only_in_git_data": only_in_git_data,
            "changed_tables": changed_tables,
        },
        "tables": table_diffs,
        "live_summaries": live_inv.get("summaries", {}),
        "git_data_summaries": git_inv.get("summaries", {}),
    }


def _fmt_int(val: int | None) -> str:
    if val is None:
        return "—"
    return f"{val:,}".replace(",", ".")


def _fmt_delta(val: int | None) -> str:
    if val is None:
        return "—"
    sign = "+" if val > 0 else ""
    return f"{sign}{val:,}".replace(",", ".")


def render_markdown_report(diff: dict[str, Any]) -> str:
    fc = diff["file_comparison"]
    sm = diff["summary"]
    lines = [
        "# Canlı VPS vs `origin/data` DuckDB Fark Raporu",
        "",
        f"- **Üretim zamanı:** {diff['generated_at_tsi']} (`{diff['generated_at_utc']}`)",
        f"- **Okuma sırasında canlı DB değişmezlik doğrulaması:** `{'EVET' if diff['live_immutable_during_read'] else 'HAYIR'}`",
        f"- **Güvenlik notu:** {diff['guvenlik_notu']}",
        "",
        "## Dosya Boyutu ve SHA-256 Karşılaştırması",
        "",
        "| Alan | Canlı VPS (`research.duckdb`) | Git `origin/data` (`archive/research.duckdb`) | Fark |",
        "| --- | ---: | ---: | ---: |",
        f"| Boyut (bayt) | {_fmt_int(fc['live_size_bytes'])} | {_fmt_int(fc['git_data_size_bytes'])} | {_fmt_delta(fc['size_delta_bytes'])} |",
        f"| SHA-256 | `{fc['live_sha256'][:16]}...` | `{fc['git_data_sha256'][:16]}...` | {'EŞİT' if fc['sha256_match'] else 'FARKLI'} |",
        f"| Tablo sayısı | {_fmt_int(sm['live_table_count'])} | {_fmt_int(sm['git_data_table_count'])} | {_fmt_delta(sm['live_table_count'] - sm['git_data_table_count'])} |",
        f"| Toplam satır | {_fmt_int(sm['total_live_rows'])} | {_fmt_int(sm['total_git_data_rows'])} | {_fmt_delta(sm['total_row_delta'])} |",
        "",
        "## Özet Bulgular",
        "",
        f"- **Yalnızca canlı VPS'te bulunan tablolar ({len(sm['only_in_live'])}):** {', '.join(sm['only_in_live']) if sm['only_in_live'] else 'Yok'}",
        f"- **Yalnızca `origin/data` içinde bulunan tablolar ({len(sm['only_in_git_data'])}):** {', '.join(sm['only_in_git_data']) if sm['only_in_git_data'] else 'Yok'}",
        f"- **Satır sayısı farklı tablolar ({len(sm['changed_tables'])}):** {', '.join(sm['changed_tables']) if sm['changed_tables'] else 'Yok'}",
        "",
        "## Tablo Bazında Satır Karşılaştırması",
        "",
        "| Tablo | Canlı VPS | `origin/data` | Fark (`canlı - git`) | Durum |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for row in diff["tables"]:
        lines.append(
            f"| `{row['table']}` | {_fmt_int(row['live_rows'])} | {_fmt_int(row['git_data_rows'])} | {_fmt_delta(row['delta'])} | `{row['status']}` |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Canlı VPS ve origin/data DuckDB tablo fark raporu")
    parser.add_argument("--live-json", required=True, type=Path)
    parser.add_argument("--git-db", required=True, type=Path)
    parser.add_argument("--out-json", required=True, type=Path)
    parser.add_argument("--out-md", required=True, type=Path)
    args = parser.parse_args(argv)

    live_inv = json.loads(args.live_json.read_text(encoding="utf-8"))
    if live_inv.get("status") != "ok":
        raise SystemExit(f"Canlı envanter durumu ok değil: {live_inv.get('status')}")

    git_inv = inspect_duckdb_readonly(args.git_db)
    diff = compare_inventories(live_inv, git_inv)

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(diff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(render_markdown_report(diff), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
