"""Salt okunur AgroEngine panel arka ucu (Bölüm 2).

Örnek, sentetik veya uydurma veri içermez. Tüm veriler gerçek DuckDB arşivinden
(app.consistency.open_archive_db(..., read_only=True) kilitli açıcısıyla),
config/global_sources.json dosyasından, arşiv JSON anlık görüntülerinden
(server-status.json, analysis-queue.json, gaps-registry.json) ve motor
kaydından (app.engine_registry) okunur.
"""
from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import stat
from typing import Any

import duckdb

from app.consistency import open_archive_db
from app.engine_registry import registry as engine_registry
from app.knowledge import SON_SURUM
from app.motor_sayim import ADIM_ADI

REPO_ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_DBS = ("research", "consistency", "tuik")
CLIMATE_TOKENS = (
    "iklim",
    "climate",
    "sıcaklık",
    "sicaklik",
    "temperature",
    "yağış",
    "yagis",
    "precip",
    "rain",
    "toprak",
    "soil",
    "nem",
    "moisture",
    "don",
    "frost",
    "kuraklık",
    "kuraklik",
    "drought",
    "anomali",
    "anomaly",
    "et0",
    "era5",
    "chirps",
    "agera5",
    "meteoroloj",
    "weather",
)
MARKET_TOKENS = (
    "üretim",
    "uretim",
    "production",
    "rekolte",
    "verim",
    "yield",
    "fiyat",
    "price",
    "maliyet",
    "cost",
    "ihracat",
    "ithalat",
    "trade",
    "export",
    "import",
    "piyasa",
    "market",
    "hayvan",
    "livestock",
    "süt",
    "sut",
    "besi",
    "buğday",
    "bugday",
    "mısır",
    "misir",
    "pamuk",
    "narenciye",
)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _mtime_iso(path: Path) -> str | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat()


def _archive_dir() -> Path:
    env_dir = os.environ.get("AGROENGINE_ARCHIVE_DIR", "").strip()
    if env_dir:
        return Path(env_dir)
    for candidate in (REPO_ROOT / "data" / "archive", REPO_ROOT / "archive"):
        if candidate.is_dir():
            return candidate
    return REPO_ROOT / "data" / "archive"


def _research_db_path() -> Path:
    override = os.environ.get("AGROENGINE_RESEARCH_DB", "").strip()
    if override:
        return Path(override)
    return _archive_dir() / "research.duckdb"


def _load_auto_inventory_summary(sources_path: Path) -> dict[str, Any]:
    """Canlı otonom giren-bilgi envanteri özetini diskten okur; yoksa salt-okunur dinamik üretir."""
    from app import auto_inventory

    candidates: list[Path] = []
    env_path = os.environ.get("AGROENGINE_AUTO_INVENTORY", "").strip()
    if env_path:
        candidates.append(Path(env_path))
    arch = _archive_dir()
    candidates.extend([
        arch / "auto-inventory-summary.json",
        arch / "auto-inventory.json",
        Path("/var/lib/agroengine/auto-inventory.json"),
    ])
    for path in candidates:
        data, _ = _read_json_file(path)
        if isinstance(data, dict) and data.get("publish_enabled") is False:
            try:
                auto_inventory.assert_no_pii_or_secrets(data)
            except auto_inventory.InventorySecurityError:
                continue
            if "bilgi_kirilimlari" in data:
                return data
            if "bilgi_envanteri" in data:
                return auto_inventory.extract_panel_summary(data)
    return auto_inventory.build_live_summary(
        sources_path=sources_path,
        archive_path=_research_db_path(),
        knowledge_file=REPO_ROOT / "config" / "knowledge_entries.json",
        reviewed_dir=REPO_ROOT / "reviewed-evidence",
    )


def _global_sources_path() -> Path:
    override = os.environ.get("AGROENGINE_GLOBAL_SOURCES", "").strip()
    if override:
        return Path(override)
    return REPO_ROOT / "config" / "global_sources.json"


def _read_json_file(path: Path) -> tuple[Any | None, str | None]:
    if not path.is_file():
        return None, None
    try:
        return json.loads(path.read_text(encoding="utf-8")), _mtime_iso(path)
    except (OSError, json.JSONDecodeError):
        return None, None


def _decode_json(value: Any) -> Any:
    if isinstance(value, str):
        s = value.strip()
        if s and s[0] in "{[":
            try:
                return json.loads(s)
            except json.JSONDecodeError:
                return value
    return value


def _mza_snapshot_status() -> dict[str, Any]:
    raw = os.environ.get("MZA_ARCHIVE_SNAPSHOT", "").strip()
    if not raw or "\x00" in raw:
        return {"configured": False, "ready": False, "last_updated": None, "size_bytes": None}
    p = Path(raw)
    if not p.is_absolute() or ".." in p.parts:
        return {"configured": True, "ready": False, "last_updated": None, "size_bytes": None}
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(str(p), flags)
    except OSError:
        return {"configured": True, "ready": False, "last_updated": None, "size_bytes": None}
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return {"configured": True, "ready": False, "last_updated": None, "size_bytes": None}
        return {
            "configured": True,
            "ready": True,
            "last_updated": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
            "size_bytes": st.st_size,
        }
    finally:
        os.close(fd)


@contextmanager
def _open_research_ro():
    path = _research_db_path()
    if not path.is_file():
        yield None, set(), None
        return
    try:
        with open_archive_db(path, read_only=True) as db:
            names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
            yield db, names, _mtime_iso(path)
    except (duckdb.Error, OSError, RuntimeError):
        yield None, set(), None


def _table_cols(db, table: str) -> list[str]:
    return [r[1] for r in db.execute(f"PRAGMA table_info('{table}')").fetchall()]


def _fetch_dicts(db, table: str, limit: int = 500) -> list[dict[str, Any]]:
    cols = _table_cols(db, table)
    if not cols:
        return []
    order_col = next(
        (c for c in ("recorded", "ts", "observed_at", "published", "created_at", "updated_at", "received_at") if c in cols),
        None,
    )
    order_sql = f" ORDER BY {order_col} DESC" if order_col else ""
    rows = db.execute(f"SELECT * FROM {table}{order_sql} LIMIT ?", [limit]).fetchall()
    return [{c: _decode_json(v) for c, v in zip(cols, row, strict=False)} for row in rows]


def _hazine_kayitlari(db, limit: int = 300) -> list[dict[str, Any]]:
    """Paneldeki listeler: her bilginin son sürümü. Geri çekilmiş bilgi ve işletim kaydı görünmez."""
    cols = _table_cols(db, "knowledge_entries")
    rows = db.execute(SON_SURUM + " AND kind NOT IN ('editor_correction', 'source_reliability') ORDER BY recorded DESC, kind, key LIMIT ?",
                      [limit]).fetchall()
    return [{c: _decode_json(v) for c, v in zip(cols, row, strict=False)} for row in rows]


def _safe_count(db, table: str) -> int:
    return int(db.execute(f"SELECT count(*) FROM {table}").fetchone()[0])


def _paginate(items: list[dict[str, Any]], limit: int, offset: int) -> tuple[list[dict[str, Any]], int]:
    total = len(items)
    safe_limit = max(1, min(int(limit), 100))
    safe_offset = max(0, int(offset))
    return items[safe_offset : safe_offset + safe_limit], total


def _latest_ts(*values: str | None) -> str | None:
    cleaned = [str(v) for v in values if v]
    return max(cleaned) if cleaned else None


def _load_sources() -> tuple[list[dict[str, Any]], str | None]:
    data, mtime = _read_json_file(_global_sources_path())
    if not isinstance(data, list):
        return [], None
    return [s for s in data if isinstance(s, dict)], mtime


def _match_text(blob: str, q: str) -> bool:
    return not q or q.lower() in blob.lower()


def _parse_iso(ts: Any) -> datetime | None:
    if not ts:
        return None
    s = str(ts).strip()
    try:
        if len(s) == 16 and s[8] == "T" and s.endswith("Z"):
            return datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def health_diagnostics() -> dict[str, Any]:
    sources, sources_mtime = _load_sources()
    archive_dir = _archive_dir()
    research_path = _research_db_path()
    server_status, _ = _read_json_file(archive_dir / "server-status.json")
    snap = _mza_snapshot_status()
    return {
        "research_db_exists": research_path.is_file(),
        "research_db_updated": _mtime_iso(research_path) if research_path.is_file() else None,
        "global_sources_exists": _global_sources_path().is_file(),
        "global_sources_count": len(sources),
        "global_sources_updated": sources_mtime,
        "server_status_exists": isinstance(server_status, dict),
        "mza_snapshot_ready": snap["ready"],
        "checked_at": _now_iso(),
    }


def get_overview() -> dict[str, Any]:
    sources, sources_mtime = _load_sources()
    archive_dir = _archive_dir()
    server_status, status_mtime = _read_json_file(archive_dir / "server-status.json")
    snap = _mza_snapshot_status()

    enabled_sources = sum(1 for s in sources if s.get("enabled") is True and s.get("status") == "ok")
    disabled_or_review = len(sources) - enabled_sources
    regions = sorted({str(s.get("region")) for s in sources if s.get("region")})

    table_counts: dict[str, int] = {}
    recent_runs: list[dict[str, Any]] = []
    ledger_failed = None
    data_quality: dict[str, Any] = {"has_data": False, "message": "Veri yok"}
    db_mtime = None

    tracked_tables = (
        "knowledge_entries",
        "indicator_observations",
        "open_data_records",
        "cost_observations",
        "livestock_records",
        "turkey_candidates",
        "world_candidates",
        "intake_sightings",
        "intake_versions",
        "tuik_observations",
        "regional_statistics",
        "analysis_queue",
        "server_runs",
        "run_ledger",
    )

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            for t in tracked_tables:
                if t in names:
                    table_counts[t] = _safe_count(db, t)
            if "server_runs" in names:
                for row in _fetch_dicts(db, "server_runs", limit=5):
                    recent_runs.append(
                        {
                            "type": "server_run",
                            "ts": row.get("ts"),
                            "status": row.get("status"),
                            "failed": row.get("failed") if isinstance(row.get("failed"), list) else [],
                            "news_items": row.get("news_items"),
                            "code_version": row.get("code_version"),
                        }
                    )
            if "run_ledger" in names:
                led = _fetch_dicts(db, "run_ledger", limit=3)
                for row in led:
                    summary = row.get("summary") if isinstance(row.get("summary"), dict) else {}
                    if ledger_failed is None and summary.get("sources_failed") is not None:
                        ledger_failed = summary.get("sources_failed")
                    recent_runs.append(
                        {
                            "type": "run_ledger",
                            "run_id": row.get("run_id"),
                            "ts": str(row.get("ts")) if row.get("ts") is not None else None,
                            "sources_ok": summary.get("sources_ok"),
                            "sources_failed": summary.get("sources_failed"),
                            "memory_versions_added": summary.get("memory_versions_added"),
                        }
                    )
            if "consistency_checks" in names or "cross_verifications" in names:
                cc = _safe_count(db, "consistency_checks") if "consistency_checks" in names else 0
                cv = _safe_count(db, "cross_verifications") if "cross_verifications" in names else 0
                if cc or cv:
                    data_quality = {
                        "has_data": True,
                        "consistency_checks": cc,
                        "cross_verifications": cv,
                    }

    record_tables = (
        "knowledge_entries",
        "indicator_observations",
        "open_data_records",
        "cost_observations",
        "livestock_records",
        "turkey_candidates",
        "world_candidates",
        "intake_sightings",
        "tuik_observations",
        "regional_statistics",
    )
    collected_records = sum(table_counts.get(t, 0) for t in record_tables)

    server_failed = None
    if isinstance(server_status, dict):
        srv_sources = server_status.get("server_sources")
        if isinstance(srv_sources, dict) and srv_sources.get("failed") is not None:
            server_failed = srv_sources.get("failed")

    failed_sources = ledger_failed if ledger_failed is not None else server_failed
    last_updated = _latest_ts(
        db_mtime,
        sources_mtime,
        status_mtime,
        server_status.get("synced_at") if isinstance(server_status, dict) else None,
        snap["last_updated"],
    )
    has_data = bool(sources or collected_records or recent_runs or isinstance(server_status, dict))
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": "Gerçek veri bağlı." if has_data else "Veri yok — arşiv ve kaynak dosyaları bulunamadı.",
        "last_updated": last_updated,
        "total_sources": len(sources),
        "active_sources": enabled_sources,
        "disabled_or_review_sources": disabled_or_review,
        "failed_sources": failed_sources,
        "collected_records": collected_records,
        "table_counts": table_counts,
        "country_region_coverage": {"region_count": len(regions), "regions": regions},
        "data_quality": data_quality,
        "recent_runs": recent_runs,
        "mza_snapshot": snap,
    }


def get_dunyadan(
    *,
    q: str = "",
    region: str = "",
    country: str = "",
    category: str = "",
    verified_only: bool = False,
    limit: int = 20,
    offset: int = 0,
) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    db_mtime = None

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            if "world_candidates" in names:
                for row in _fetch_dicts(db, "world_candidates", limit=300):
                    payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
                    title = row.get("title") or payload.get("title") or row.get("url") or "Başlıksız kayıt"
                    items.append(
                        {
                            "title": str(title),
                            "country_or_region": str(
                                row.get("country") or row.get("region") or payload.get("country") or payload.get("region") or "Belirtilmemiş"
                            ),
                            "institution_or_source": str(
                                row.get("source") or row.get("institution") or payload.get("source") or "Bilinmiyor"
                            ),
                            "news_date": str(row.get("published") or payload.get("published") or row.get("ts") or ""),
                            "published_at": str(row.get("ts") or row.get("recorded") or row.get("published") or ""),
                            "verification_status": str(
                                row.get("status") or payload.get("verification_status") or "kayitli"
                            ),
                            "turkey_cukurova_relevance": str(
                                payload.get("turkey_relevance") or row.get("relevance") or ""
                            ),
                            "category": str(row.get("category") or payload.get("category") or "dünyadan"),
                            "url": str(row.get("url") or payload.get("url") or ""),
                            "origin_table": "world_candidates",
                        }
                    )
            if "knowledge_entries" in names:
                for row in _hazine_kayitlari(db):
                    kind = str(row.get("kind") or "")
                    payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
                    sources = row.get("sources") if isinstance(row.get("sources"), list) else []
                    title = payload.get("title") or payload.get("name") or row.get("key") or "Başlıksız kayıt"
                    reg = payload.get("country") or payload.get("region") or row.get("origin") or "Uluslararası"
                    items.append(
                        {
                            "title": str(title),
                            "country_or_region": str(reg),
                            "institution_or_source": str(
                                payload.get("institution") or payload.get("source") or row.get("origin") or "Bilinmiyor"
                            ),
                            "news_date": str(payload.get("published") or row.get("recorded") or ""),
                            "published_at": str(row.get("recorded") or ""),
                            "verification_status": "dogrulandi" if sources else "kaynaksiz",
                            "turkey_cukurova_relevance": str(
                                payload.get("turkey_relevance") or payload.get("cukurova_note") or ""
                            ),
                            "category": str(payload.get("category") or kind or "genel"),
                            "url": str(sources[0]) if sources else "",
                            "origin_table": "knowledge_entries",
                        }
                    )
            if "intake_sightings" in names and not items:
                for row in _fetch_dicts(db, "intake_sightings", limit=200):
                    items.append(
                        {
                            "title": str(row.get("title") or row.get("url") or row.get("source") or "Gözlem"),
                            "country_or_region": str(row.get("region") or "Küresel"),
                            "institution_or_source": str(row.get("source") or "Bilinmiyor"),
                            "news_date": str(row.get("published") or row.get("seen_at") or ""),
                            "published_at": str(row.get("seen_at") or row.get("ts") or ""),
                            "verification_status": str(row.get("status") or "goruldu"),
                            "turkey_cukurova_relevance": "",
                            "category": str(row.get("topic") or "intake"),
                            "url": str(row.get("url") or ""),
                            "origin_table": "intake_sightings",
                        }
                    )

    filtered: list[dict[str, Any]] = []
    for item in items:
        if region and region.lower() not in item["country_or_region"].lower():
            continue
        if country and country.lower() not in item["country_or_region"].lower():
            continue
        if category and category.lower() not in item["category"].lower():
            continue
        if verified_only and item["verification_status"].lower() not in ("dogrulandi", "verified", "approved", "ok"):
            continue
        blob = " ".join(
            [
                item["title"],
                item["country_or_region"],
                item["institution_or_source"],
                item["category"],
                item["turkey_cukurova_relevance"],
            ]
        )
        if not _match_text(blob, q):
            continue
        filtered.append(item)

    page, total = _paginate(filtered, limit, offset)
    by_region = dict(Counter(i["country_or_region"] for i in filtered).most_common(12))
    has_data = total > 0
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": (
            f"{total} gerçek Dünyadan kaydı listelendi."
            if has_data
            else "Veri yok — doğrulanmış Dünyadan kaydı bulunamadı."
        ),
        "last_updated": db_mtime,
        "total": total,
        "limit": max(1, min(int(limit), 100)),
        "offset": max(0, int(offset)),
        "summary": {"by_region": by_region},
        "items": page,
    }


def get_sources(
    *,
    region: str = "",
    topic: str = "",
    kind: str = "",
    discovery_method: str = "",
    status: str = "",
    q: str = "",
    language: str = "",
    limit: int = 25,
    offset: int = 0,
) -> dict[str, Any]:
    sources, sources_mtime = _load_sources()
    archive_dir = _archive_dir()
    server_status, status_mtime = _read_json_file(archive_dir / "server-status.json")

    live_status_map: dict[str, dict[str, Any]] = {}
    degraded_names: set[str] = set()
    db_mtime = None

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            if "server_source_status" in names:
                for row in _fetch_dicts(db, "server_source_status", limit=max(2000, len(sources) * 2)):
                    sname = str(row.get("source") or row.get("name") or "").strip().lower()
                    if sname and sname not in live_status_map:
                        live_status_map[sname] = row
            if "run_ledger" in names:
                led = _fetch_dicts(db, "run_ledger", limit=1)
                if led:
                    summary = led[0].get("summary") if isinstance(led[0].get("summary"), dict) else {}
                    for d in summary.get("degraded_sources") or []:
                        degraded_names.add(str(d).lower())

    enriched: list[dict[str, Any]] = []
    for idx, src in enumerate(sources, start=1):
        name = str(src.get("name") or f"Kaynak #{idx}")
        live = live_status_map.get(name.lower())
        enabled = bool(src.get("enabled", False))
        cfg_status = str(src.get("status") or "unknown")
        if name.lower() in degraded_names or (live and str(live.get("status") or "").lower() in ("fail", "failed", "error")):
            eff_status = "failed"
        elif enabled and cfg_status == "ok":
            eff_status = "active"
        elif not enabled:
            eff_status = "disabled"
        else:
            eff_status = cfg_status

        topics = [str(t) for t in (src.get("topics") or []) if t]
        enriched.append(
            {
                "id": src.get("id") or f"gs-{idx:04d}",
                "name": name,
                "region": str(src.get("region") or "Belirtilmemiş"),
                "country": src.get("country") or None,
                "language": str(src.get("language") or ""),
                "kind": str(src.get("kind") or ""),
                "topics": topics,
                "discovery_method": str(src.get("discovery_method") or ""),
                "homepage": str(src.get("homepage") or ""),
                "feed_url": str(src.get("feed_url") or ""),
                "enabled": enabled,
                "config_status": cfg_status,
                "effective_status": eff_status,
                "last_live_check": str(live.get("ts") or live.get("checked_at") or "") if live else None,
                "last_error": str(live.get("error") or "") if live and live.get("error") else None,
            }
        )

    by_region = dict(Counter(s["region"] for s in enriched).most_common())
    by_topic = dict(Counter(t for s in enriched for t in s["topics"]).most_common(20))
    by_method = dict(Counter(s["discovery_method"] or "belirtilmemiş" for s in enriched).most_common())
    from app import source_inventory

    classification = source_inventory.build_inventory(sources)
    summary = {
        "total": len(enriched),
        "active": sum(1 for s in enriched if s["effective_status"] == "active"),
        "disabled": sum(1 for s in enriched if s["effective_status"] == "disabled"),
        "failed": sum(1 for s in enriched if s["effective_status"] == "failed"),
        "with_country_field": sum(1 for s in enriched if s["country"]),
        "by_region": by_region,
        "by_topic": by_topic,
        "by_discovery_method": by_method,
        "by_language": dict(Counter(s["language"] or "belirtilmemiş" for s in enriched).most_common()),
        "classification": classification,
        "auto_inventory": _load_auto_inventory_summary(_global_sources_path()),
    }

    filtered: list[dict[str, Any]] = []
    for item in enriched:
        if region and region.lower() != item["region"].lower():
            continue
        if topic and topic.lower() not in [t.lower() for t in item["topics"]]:
            continue
        if kind and kind.lower() != item["kind"].lower():
            continue
        if discovery_method and discovery_method.lower() != item["discovery_method"].lower():
            continue
        if status and status.lower() not in (item["effective_status"].lower(), item["config_status"].lower()):
            continue
        if language and language.lower() != (item["language"] or "belirtilmemiş").lower():
            continue
        blob = " ".join([item["name"], item["region"], str(item["country"] or ""), " ".join(item["topics"]), item["homepage"]])
        if not _match_text(blob, q):
            continue
        filtered.append(item)

    page, total = _paginate(filtered, limit, offset)
    last_updated = _latest_ts(
        sources_mtime,
        db_mtime,
        status_mtime,
        server_status.get("synced_at") if isinstance(server_status, dict) else None,
    )
    has_data = len(enriched) > 0
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": (
            f"{total} kaynak eşleşti (toplam {len(enriched)})."
            if has_data
            else "Veri yok — config/global_sources.json bulunamadı veya boş."
        ),
        "last_updated": last_updated,
        "total": total,
        "limit": max(1, min(int(limit), 100)),
        "offset": max(0, int(offset)),
        "summary": summary,
        "items": page,
    }


def get_climate(
    *,
    q: str = "",
    region: str = "",
    metric: str = "",
    limit: int = 25,
    offset: int = 0,
) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    db_mtime = None

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            if "indicator_observations" in names:
                for row in _fetch_dicts(db, "indicator_observations", limit=400):
                    text = json.dumps(row, ensure_ascii=False, default=str).lower()
                    if any(tok in text for tok in CLIMATE_TOKENS):
                        items.append(
                            {
                                "indicator": str(row.get("indicator") or row.get("name") or row.get("metric") or "Gösterge"),
                                "region": str(row.get("region") or row.get("province") or row.get("location") or "Türkiye"),
                                "value": row.get("value"),
                                "unit": str(row.get("unit") or ""),
                                "observed_at": str(row.get("observed_at") or row.get("period") or row.get("recorded") or ""),
                                "source": str(row.get("source") or row.get("provider") or "indicator_observations"),
                                "origin_table": "indicator_observations",
                            }
                        )
            if "open_data_records" in names:
                for row in _fetch_dicts(db, "open_data_records", limit=400):
                    text = json.dumps(row, ensure_ascii=False, default=str).lower()
                    if any(tok in text for tok in CLIMATE_TOKENS):
                        items.append(
                            {
                                "indicator": str(row.get("indicator") or row.get("category") or row.get("dataset") or "İklim kaydı"),
                                "region": str(row.get("region") or row.get("province") or row.get("country") or "Belirtilmemiş"),
                                "value": row.get("value"),
                                "unit": str(row.get("unit") or ""),
                                "observed_at": str(row.get("period") or row.get("recorded") or row.get("ts") or ""),
                                "source": str(row.get("source") or "open_data_records"),
                                "origin_table": "open_data_records",
                            }
                        )

    filtered: list[dict[str, Any]] = []
    for item in items:
        if region and region.lower() not in item["region"].lower():
            continue
        if metric and metric.lower() not in item["indicator"].lower():
            continue
        blob = f"{item['indicator']} {item['region']} {item['source']} {item['unit']}"
        if not _match_text(blob, q):
            continue
        filtered.append(item)

    page, total = _paginate(filtered, limit, offset)
    by_indicator = dict(Counter(i["indicator"] for i in filtered).most_common(12))
    has_data = total > 0
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": (
            f"{total} iklim ve erken uyarı gözlemi bulundu."
            if has_data
            else "Veri yok — arşivde iklim/meteoroloji kaydı bulunamadı."
        ),
        "last_updated": db_mtime,
        "total": total,
        "limit": max(1, min(int(limit), 100)),
        "offset": max(0, int(offset)),
        "summary": {"by_indicator": by_indicator},
        "items": page,
    }


def get_markets(
    *,
    q: str = "",
    product: str = "",
    region: str = "",
    category: str = "",
    limit: int = 25,
    offset: int = 0,
) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    db_mtime = None

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            if "cost_observations" in names:
                for row in _fetch_dicts(db, "cost_observations", limit=300):
                    items.append(
                        {
                            "category": "maliyet",
                            "product": str(row.get("crop") or row.get("product") or row.get("item") or "Tarım ürünü"),
                            "region": str(row.get("province") or row.get("region") or "Türkiye"),
                            "metric": str(row.get("cost_type") or row.get("metric") or "girdi maliyeti"),
                            "value": row.get("value") if row.get("value") is not None else row.get("amount"),
                            "unit": str(row.get("unit") or row.get("currency") or ""),
                            "period": str(row.get("year") or row.get("period") or row.get("recorded") or ""),
                            "source": str(row.get("source") or "cost_observations"),
                            "origin_table": "cost_observations",
                        }
                    )
            if "livestock_records" in names:
                for row in _fetch_dicts(db, "livestock_records", limit=300):
                    items.append(
                        {
                            "category": "hayvancılık",
                            "product": str(row.get("species") or row.get("product") or row.get("category") or "Hayvancılık"),
                            "region": str(row.get("region") or row.get("province") or "Türkiye"),
                            "metric": str(row.get("metric") or row.get("indicator") or "kayıt"),
                            "value": row.get("value"),
                            "unit": str(row.get("unit") or ""),
                            "period": str(row.get("period") or row.get("year") or row.get("recorded") or ""),
                            "source": str(row.get("source") or "livestock_records"),
                            "origin_table": "livestock_records",
                        }
                    )
            if "open_data_records" in names:
                for row in _fetch_dicts(db, "open_data_records", limit=300):
                    text = json.dumps(row, ensure_ascii=False, default=str).lower()
                    if any(tok in text for tok in MARKET_TOKENS):
                        items.append(
                            {
                                "category": str(row.get("category") or "üretim/piyasa"),
                                "product": str(row.get("product") or row.get("crop") or row.get("indicator") or "Ürün"),
                                "region": str(row.get("region") or row.get("country") or "Belirtilmemiş"),
                                "metric": str(row.get("indicator") or row.get("metric") or "gözlem"),
                                "value": row.get("value"),
                                "unit": str(row.get("unit") or ""),
                                "period": str(row.get("period") or row.get("year") or row.get("recorded") or ""),
                                "source": str(row.get("source") or "open_data_records"),
                                "origin_table": "open_data_records",
                            }
                        )
            if "tuik_observations" in names:
                for row in _fetch_dicts(db, "tuik_observations", limit=200):
                    items.append(
                        {
                            "category": "tüik",
                            "product": str(row.get("indicator") or row.get("flow") or "TÜİK göstergesi"),
                            "region": str(row.get("region") or row.get("province") or "Türkiye"),
                            "metric": str(row.get("flow") or "istatistik"),
                            "value": row.get("value"),
                            "unit": str(row.get("unit") or ""),
                            "period": str(row.get("period") or row.get("year") or ""),
                            "source": "TÜİK",
                            "origin_table": "tuik_observations",
                        }
                    )

    filtered: list[dict[str, Any]] = []
    for item in items:
        if product and product.lower() not in item["product"].lower():
            continue
        if region and region.lower() not in item["region"].lower():
            continue
        if category and category.lower() not in item["category"].lower():
            continue
        blob = f"{item['category']} {item['product']} {item['region']} {item['metric']} {item['source']}"
        if not _match_text(blob, q):
            continue
        filtered.append(item)

    page, total = _paginate(filtered, limit, offset)
    by_category = dict(Counter(i["category"] for i in filtered).most_common())
    has_data = total > 0
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": (
            f"{total} üretim ve piyasa kaydı bulundu."
            if has_data
            else "Veri yok — arşivde üretim, maliyet veya piyasa kaydı bulunamadı."
        ),
        "last_updated": db_mtime,
        "total": total,
        "limit": max(1, min(int(limit), 100)),
        "offset": max(0, int(offset)),
        "summary": {"by_category": by_category},
        "items": page,
    }


def get_research(
    *,
    q: str = "",
    category: str = "",
    status: str = "",
    limit: int = 25,
    offset: int = 0,
) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    db_mtime = None

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            if "knowledge_entries" in names:
                for row in _hazine_kayitlari(db):
                    kind = str(row.get("kind") or "")
                    payload = row.get("payload") if isinstance(row.get("payload"), dict) else {}
                    sources = row.get("sources") if isinstance(row.get("sources"), list) else []
                    items.append(
                        {
                            "title": str(payload.get("title") or payload.get("name") or row.get("key") or "Araştırma kaydı"),
                            "category": str(payload.get("category") or kind or "araştırma"),
                            "status": "kayitli",
                            "summary": str(payload.get("finding") or payload.get("description") or payload.get("summary") or ""),
                            "recorded_at": str(row.get("recorded") or ""),
                            "origin": str(row.get("origin") or "knowledge_entries"),
                            "sources": [str(s) for s in sources[:3]],
                            "origin_table": "knowledge_entries",
                        }
                    )
            if "turkey_candidates" in names:
                for row in _fetch_dicts(db, "turkey_candidates", limit=200):
                    items.append(
                        {
                            "title": str(row.get("title") or row.get("url") or "Türkiye adayı"),
                            "category": str(row.get("category") or "türkiye_araştırma"),
                            "status": str(row.get("status") or "aday"),
                            "summary": str(row.get("summary") or ""),
                            "recorded_at": str(row.get("ts") or row.get("published") or ""),
                            "origin": str(row.get("source") or "turkey_candidates"),
                            "sources": [str(row["url"])] if row.get("url") else [],
                            "origin_table": "turkey_candidates",
                        }
                    )
            if "analysis_queue" in names:
                for row in _fetch_dicts(db, "analysis_queue", limit=200):
                    items.append(
                        {
                            "title": str(row.get("topic") or row.get("title") or row.get("item_id") or "Analiz kuyruğu"),
                            "category": str(row.get("category") or "analiz_kuyrugu"),
                            "status": str(row.get("status") or "pending"),
                            "summary": str(row.get("reason") or row.get("note") or ""),
                            "recorded_at": str(row.get("created_at") or row.get("ts") or ""),
                            "origin": "analysis_queue",
                            "sources": [],
                            "origin_table": "analysis_queue",
                        }
                    )

    filtered: list[dict[str, Any]] = []
    for item in items:
        if category and category.lower() not in item["category"].lower():
            continue
        if status and status.lower() != item["status"].lower():
            continue
        blob = f"{item['title']} {item['category']} {item['summary']} {item['origin']}"
        if not _match_text(blob, q):
            continue
        filtered.append(item)

    page, total = _paginate(filtered, limit, offset)
    by_table = dict(Counter(i["origin_table"] for i in filtered).most_common())
    by_status = dict(Counter(i["status"] for i in filtered).most_common())
    has_data = total > 0
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": (
            f"{total} araştırma ve teknoloji kaydı bulundu."
            if has_data
            else "Veri yok — arşivde araştırma veya teknoloji kaydı bulunamadı."
        ),
        "last_updated": db_mtime,
        "total": total,
        "limit": max(1, min(int(limit), 100)),
        "offset": max(0, int(offset)),
        "summary": {"by_table": by_table, "by_status": by_status},
        "items": page,
    }


def get_system_health() -> dict[str, Any]:
    archive_dir = _archive_dir()
    server_status, status_mtime = _read_json_file(archive_dir / "server-status.json")
    queue_json, queue_mtime = _read_json_file(archive_dir / "analysis-queue.json")
    gaps_json, gaps_mtime = _read_json_file(archive_dir / "gaps-registry.json")
    snap = _mza_snapshot_status()

    db_sizes: dict[str, int] = {}
    for name in ARCHIVE_DBS:
        p = _research_db_path() if name == "research" else archive_dir / f"{name}.duckdb"
        if p.is_file():
            db_sizes[name] = p.stat().st_size

    table_rows: dict[str, int] = {}
    server_runs: list[dict[str, Any]] = []
    ledger_entries: list[dict[str, Any]] = []
    bekci: dict[str, Any] = {}
    bilgi: dict[str, Any] = {}
    queue_breakdown: dict[str, int] = {}
    resources_last: dict[str, Any] | None = None
    db_mtime = None

    with _open_research_ro() as (db, names, mtime):
        db_mtime = mtime
        if db is not None:
            for t in sorted(names):
                table_rows[t] = _safe_count(db, t)
            if "server_runs" in names:
                server_runs = _fetch_dicts(db, "server_runs", limit=12)
                if server_runs and isinstance(server_runs[0].get("resources"), dict):
                    resources_last = server_runs[0]["resources"]
            if "run_ledger" in names:
                ledger_entries = _fetch_dicts(db, "run_ledger", limit=5)
            if "bekci_raporu" in names:  # motor bekçisinin son raporu (app/motor_bekcisi.py)
                bekci = json.loads((db.execute("SELECT rapor FROM bekci_raporu ORDER BY kosu DESC LIMIT 1").fetchone() or ["{}"])[0])
            if "bilgi_raporu" in names:  # bilgi bekçisinin son raporu (app/bilgi_bekcisi.py)
                bilgi = json.loads((db.execute("SELECT rapor FROM bilgi_raporu ORDER BY ts DESC LIMIT 1").fetchone() or ["{}"])[0])
            if "analysis_queue" in names:
                cols = _table_cols(db, "analysis_queue")
                if "status" in cols:
                    for st, cnt in db.execute("SELECT status, count(*) FROM analysis_queue GROUP BY status").fetchall():
                        queue_breakdown[str(st)] = int(cnt)

    total_runs = len(server_runs)
    failed_runs = sum(
        1 for r in server_runs if str(r.get("status") or "").lower() not in ("ok", "success", "passed")
    )
    error_rate = round(failed_runs / total_runs, 4) if total_runs else None

    last_ok = next(
        (r.get("ts") for r in server_runs if str(r.get("status") or "").lower() in ("ok", "success", "passed")),
        None,
    )
    lag_hours = None
    last_ok_dt = _parse_iso(last_ok)
    if last_ok_dt is not None:
        lag_hours = round((datetime.now(timezone.utc) - last_ok_dt).total_seconds() / 3600, 1)

    warnings: list[str] = []
    if not db_sizes.get("research"):
        warnings.append("research.duckdb bulunamadı veya okunamadı.")
    if not isinstance(server_status, dict):
        warnings.append("server-status.json bulunamadı.")
    if failed_runs:
        warnings.append(f"Son {total_runs} sunucu koşusunun {failed_runs} tanesi başarısız.")
    if not snap["ready"]:
        warnings.append("MZA salt okunur snapshot henüz yapılandırılmadı veya hazır değil.")
    warnings += [b["cumle"] for b in [*(bilgi.get("bulgular") or []), *(bekci.get("bulgular") or [])]]

    try:
        engines = engine_registry().get("engines", [])
    except Exception:
        engines = []

    last_updated = _latest_ts(
        db_mtime,
        status_mtime,
        queue_mtime,
        gaps_mtime,
        server_status.get("synced_at") if isinstance(server_status, dict) else None,
        snap["last_updated"],
    )
    has_data = bool(db_sizes or server_runs or ledger_entries or isinstance(server_status, dict))
    return {
        "source_mode": "real_backend",
        "has_data": has_data,
        "message": (
            "Sistem sağlığı gerçek arşiv ve durum dosyalarından okundu."
            if has_data
            else "Veri yok — arşiv ve sunucu durum dosyaları bulunamadı."
        ),
        "last_updated": last_updated,
        "api_status": "ok",
        "bilgi_bekcisi": {k: bilgi.get(k) for k in ("ts", "sinav", "olcum", "onarim", "insan_gerekli", "insan_listesi")} if bilgi else None,
        "offline_mode": True,
        "db_sizes_bytes": db_sizes,
        "table_row_counts": table_rows,
        "server_runs": server_runs[:8],
        "run_ledger": ledger_entries[:5],
        "last_successful_run": last_ok,
        "error_rate": error_rate,
        "data_lag_hours": lag_hours,
        "resources": resources_last if resources_last else {"measured": False, "message": "ölçülmedi"},
        "ci_status": {"measured": False, "message": "ölçülmedi (çevrimdışı salt okunur mod)"},
        "analysis_queue": {
            "db_breakdown": queue_breakdown,
            "file_present": queue_json is not None,
        },
        "gaps_registry": {
            "file_present": gaps_json is not None,
            "count": len(gaps_json) if isinstance(gaps_json, list) else (len(gaps_json.keys()) if isinstance(gaps_json, dict) else None),
        },
        "mza_snapshot": snap,
        "motor_bekcisi": {"ts": bekci["ts"], "bulgu": len(bekci["bulgular"]), "duzelen": len(bekci["duzelen"]),
                          "denetlenen_kural": bekci["denetlenen_kural"],
                          "yapay_zeka": [{"motor": ADIM_ADI.get(ad, "Bağımsız denetim" if ad == "denetim" else ad), **m}
                                         for ad, m in (bekci.get("yapay_zeka") or {}).get("motorlar", {}).items()]} if bekci else None,
        "kaynak_arama": (server_status.get("kaynak_arama") or None) if isinstance(server_status, dict) else None,
        "registered_engines_count": len(engines),
        "warnings": warnings,
    }

V2_KATMAN = "Raporlama ve görselleştirme"
