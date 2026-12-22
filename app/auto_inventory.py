"""Otonom giren-bilgi ve kaynak envanteri katmanı.

AgroEngine'e giren her yeni kaynağı (config/global_sources.json) ve her yeni
bilgi/arşiv/belge/haber/araştırma kaydını elle müdahale gerekmeden otomatik
tarar, tekilleştirir, sınıflandırır ve önceki anlık görüntüyle karşılaştırarak
fark (delta) üretir.

Kurallar:
- Yalnız katı alan beyaz-listesi (strict allowlist) kullanılır; ham metin,
  kişisel veri (PII), e-posta, telefon, token veya sır
  asla envantere yazılmaz.
- Şema doğrulaması (config/schemas/auto_inventory.schema.json) ve PII/sır
  sızıntı kontrolü geçmeden diske yazılmaz (fail-closed).
- Diske yazım atomiktir (geçici dosya + fsync + os.replace).
- Yayın kapalıdır (publish_enabled=False her zaman korunur).

Kullanım:
    python -m app.auto_inventory \
        --sources config/global_sources.json \
        --archive /var/lib/agroengine/research.duckdb \
        --run-out /var/lib/agroengine/runs/.../pilot-output \
        --json-out /var/lib/agroengine/auto-inventory.json
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlparse

import duckdb
import jsonschema

from app import alan_siniflama, source_inventory
from app.consistency import open_archive_db

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCES = REPO_ROOT / "config" / "global_sources.json"
DEFAULT_KNOWLEDGE_FILE = REPO_ROOT / "config" / "knowledge_entries.json"
DEFAULT_REVIEWED_DIR = REPO_ROOT / "reviewed-evidence"
SCHEMA_PATH = REPO_ROOT / "config" / "schemas" / "auto_inventory.schema.json"

SCHEMA_SURUMU = "1.0"
TSI_TZ = timezone(timedelta(hours=3))
UNSPECIFIED = "belirtilmemiş"
MAX_RECENT_RECORDS = 50
MAX_TOPICS = 12

RECORD_TYPES = (
    "knowledge_entry",
    "intake_news",
    "reviewed_evidence",
    "archive_record",
    "open_data",
    "research_science",
    "agtech",
    "document",
    # Arşivin tamamı (21 Aralık 2026): her bilgi tablosu envanterdedir.
    "hayvancilik",
    "gosterge",
    "maliyet",
    "karsilastirma",
    "capraz_dogrulama",
    "aday",
    "fizibilite",
    "karar",
    "analiz",
    "denetim",
    "tuik_serisi",
)

RECORD_TYPE_TR = {
    "knowledge_entry": "Bilgi birikimi",
    "intake_news": "Haber / akış adayı",
    "reviewed_evidence": "İncelenmiş kanıt",
    "archive_record": "Arşiv kaydı",
    "open_data": "Açık veri",
    "research_science": "Bilim / araştırma",
    "agtech": "Tarım teknolojisi",
    "document": "Kurumsal belge",
}

# Tablonun kendisi alanı söyler: satırda yalnız tür ve gösterge kodu vardır.
TUR_ALANI = {"hayvancilik": "hayvancılık", "maliyet": "maliyet", "agtech": "teknoloji"}
PASSIVE_STATUSES = frozenset({"manual_review", "disabled", "passive", "inactive", "archived", "rejected"})

# Sıfır-PII ve sır sızıntı kuralları (fail-closed)
_PEM_RE = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
_JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\b")
_URL_CRED_RE = re.compile(r"(?i)\b[a-z][a-z0-9+.\-]*://[^\s/:@\"']+:[^\s/@\"']+@[^\s/\"']+")
_SIR_RE = re.compile(
    r"(?i)(?:bearer\s+[A-Za-z0-9._\-]{8,}|"
    r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{12,}\b|"
    r"\bgithub_pat_[A-Za-z0-9_]{20,}\b|"
    r"\bsk-[A-Za-z0-9\-_]{12,}\b|"
    r"\bAIza[0-9A-Za-z\-_]{20,}\b|"
    r"\bcf_[A-Za-z0-9_\-]{12,}\b|"
    r"\b(?:PANEL_CF_ACCESS_[A-Z0-9_]+|CF-Access-Client-Secret|[A-Z0-9_]+_(?:API_KEY|TOKEN|SECRET|PASSWORD|PRIVATE_KEY))\s*[=:]\s*[^\s,;\"']+|"
    r"(?:api[_-]?key|token|secret|password|passwd|parola)\s*[=:]\s*[^\s,;\"']+)"
)
_EPOSTA_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_IBAN_RE = re.compile(r"\bTR\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", flags=re.IGNORECASE)
_TEL_RE = re.compile(r"(?<![0-9a-fA-F])(?:\+90|0)\s*5\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}(?![0-9a-fA-F])")
_IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_IPV6_RE = re.compile(
    r"(?<![A-Za-z0-9:])(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}(?![A-Za-z0-9:])|"
    r"(?<![A-Za-z0-9:])(?:[0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}(?![A-Za-z0-9:])|"
    r"(?<![A-Za-z0-9:])::(?:[0-9a-fA-F]{1,4}:){0,5}[0-9a-fA-F]{1,4}(?![A-Za-z0-9:])"
)
_EV_YOLU_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._\-]+")

_SIZINTI_KURALLARI: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("pem_anahtar", _PEM_RE),
    ("jwt", _JWT_RE),
    ("url_kimlik", _URL_CRED_RE),
    ("sir_anahtar", _SIR_RE),
    ("eposta", _EPOSTA_RE),
    ("iban", _IBAN_RE),
    ("telefon", _TEL_RE),
    ("ipv4", _IPV4_RE),
    ("ipv6", _IPV6_RE),
    ("ev_yolu", _EV_YOLU_RE),
)


class InventorySecurityError(ValueError):
    """PII, sır veya yasaklı alan tespit edildiğinde yazımı engelleyen hata."""


def _find_pii_matches(text: str) -> list[str]:
    hits: list[str] = []
    for label, pattern in _SIZINTI_KURALLARI:
        if pattern.search(text):
            hits.append(label)
    return hits


def assert_no_pii_or_secrets(payload: Any) -> None:
    """Veri yapısında PII ya da sır varsa hata fırlatır (fail-closed)."""

    def _walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                key_str = str(k)
                hits = _find_pii_matches(key_str)
                if hits:
                    raise InventorySecurityError(f"Anahtarda PII/sır tespit edildi ({','.join(hits)}): {path}")
                _walk(v, f"{path}.{key_str}")
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                _walk(item, f"{path}[{idx}]")
        elif isinstance(node, str):
            hits = _find_pii_matches(node)
            if hits:
                raise InventorySecurityError(f"Değerde PII/sır tespit edildi ({','.join(hits)}): {path}")

    _walk(payload, "$")


def _clean_token(value: Any, max_len: int = 60, default: str = UNSPECIFIED) -> str:
    if value is None:
        return default
    text = " ".join(str(value).strip().split())
    if not text:
        return default
    text = text[:max_len]
    if _find_pii_matches(text):
        return default
    return text


def _clean_source_id(value: Any, fallback_url: Any = None) -> str:
    raw = str(value or "").strip()
    if raw and not _find_pii_matches(raw):
        if "://" in raw:
            host = (urlparse(raw).hostname or "").strip().lower()
            if host and not _find_pii_matches(host):
                return host[:80]
        return " ".join(raw.split())[:80]
    url_str = str(fallback_url or "").strip()
    if url_str and "://" in url_str:
        host = (urlparse(url_str).hostname or "").strip().lower()
        if host and not _find_pii_matches(host):
            return host[:80]
    return UNSPECIFIED


def _clean_topics(raw_topics: Any) -> list[str]:
    items: list[str] = []
    if isinstance(raw_topics, str):
        parts = [p.strip() for p in re.split(r"[,;|]", raw_topics) if p.strip()]
    elif isinstance(raw_topics, (list, tuple, set)):
        parts = [str(p).strip() for p in raw_topics if p is not None and str(p).strip()]
    else:
        parts = []
    seen: set[str] = set()
    for p in parts:
        cleaned = _clean_token(p, max_len=60, default="")
        if not cleaned:
            continue
        low = cleaned.lower()
        if low not in seen:
            seen.add(low)
            items.append(cleaned)
        if len(items) >= MAX_TOPICS:
            break
    return sorted(items) or [UNSPECIFIED]


def _clean_date(value: Any) -> str:
    if value is None:
        return UNSPECIFIED
    if isinstance(value, (int, float)):
        year = int(value)
        if 1900 <= year <= 2100:
            return str(year)
        return UNSPECIFIED
    text = str(value).strip()
    if not text or _find_pii_matches(text):
        return UNSPECIFIED
    return text[:32]


def _sha16(*parts: str) -> str:
    h = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()
    return h[:16]


def classify_incoming_record(
    raw: dict[str, Any],
    *,
    record_type: str,
    default_source_id: str = UNSPECIFIED,
    default_kind: str = UNSPECIFIED,
    default_method: str = UNSPECIFIED,
    default_status: str = "observed",
    canonical_hint: str = "",
    content_digest: str = "",
    satir: dict[str, Any] | None = None,
) -> tuple[str, dict[str, Any]] | None:
    """Ham bir giren kaydı yalnız izinli sınıflandırma alanlarına projekte eder.

    Dönüş: (canonical_key, allowlisted_record) veya hariç tutulan (ör. maliyet) kayıt için None.
    """
    if record_type not in RECORD_TYPES:
        raise ValueError(f"Geçersiz record_type: {record_type}")

    raw_kind = str(raw.get("kind") or raw.get("category") or raw.get("type") or default_kind).strip()

    payload = raw.get("payload") if isinstance(raw.get("payload"), dict) else {}

    fallback_url = raw.get("url") or raw.get("source_url") or raw.get("homepage") or payload.get("url")
    if not fallback_url and isinstance(raw.get("sources"), list) and raw["sources"]:
        first_src = raw["sources"][0]
        if isinstance(first_src, str):
            fallback_url = first_src
        elif isinstance(first_src, dict):
            fallback_url = first_src.get("url")

    source_id = _clean_source_id(
        raw.get("source_id") or raw.get("source") or raw.get("source_name") or raw.get("provider") or default_source_id,
        fallback_url=fallback_url,
    )
    kind = _clean_token(raw_kind, max_len=60, default=default_kind)
    region = _clean_token(
        raw.get("region")
        or raw.get("country")
        or payload.get("region")
        or payload.get("country")
        or payload.get("location"),
        max_len=60,
    )
    topics = _clean_topics(
        raw.get("topics")
        or raw.get("subjects")
        or raw.get("themes")
        or payload.get("topics")
        or payload.get("subjects")
        or payload.get("themes")
    )
    language = _clean_token(
        raw.get("language") or raw.get("lang") or payload.get("language") or payload.get("lang"),
        max_len=24,
    )
    discovery_method = _clean_token(
        raw.get("discovery_method") or raw.get("channel") or raw.get("method") or default_method,
        max_len=40,
    )
    status = _clean_token(
        raw.get("status")
        or raw.get("review_status")
        or raw.get("verification")
        or payload.get("status")
        or default_status,
        max_len=40,
    ).lower()
    ingested_at = _clean_date(
        raw.get("ingested_at")
        or raw.get("recorded")
        or raw.get("observed")
        or raw.get("published")
        or raw.get("first_seen")
        or raw.get("date")
        or raw.get("period")
        or payload.get("year")
        or payload.get("period")
    )

    ref_raw = str(
        canonical_hint
        or raw.get("key")
        or raw.get("identity")
        or raw.get("id")
        or raw.get("sha256")
        or raw.get("digest")
        or fallback_url
        or f"{source_id}:{kind}:{region}:{','.join(topics)}:{ingested_at}"
    ).strip()
    canonical_key = f"{record_type}:{_sha16(record_type, ref_raw)}"
    fingerprint = _sha16(
        record_type,
        source_id,
        kind,
        region,
        ",".join(topics),
        language,
        discovery_method,
        status,
        ingested_at,
        *((str(content_digest),) if content_digest else ()),
    )

    # Alan sınıfı parmak izine girmez: tanım değişince bütün kayıtlar "güncellendi" görünmesin.
    summary = {
        "alanlar": alan_siniflama.kayit_alanlari(raw, payload, satir or {}, {"tur": TUR_ALANI.get(record_type)}),
        "fingerprint": fingerprint,
        "record_type": record_type,
        "source_id": source_id,
        "kind": kind,
        "region": region,
        "topics": topics,
        "language": language,
        "discovery_method": discovery_method,
        "status": status,
        "ingested_at": ingested_at,
    }
    return canonical_key, summary


def _read_json_safe(path: Path) -> Any | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _collect_from_knowledge_file(path: Path | None) -> list[tuple[str, dict[str, Any]]]:
    if not path or not path.is_file():
        return []
    data = _read_json_safe(path)
    entries = data.get("entries", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    out: list[tuple[str, dict[str, Any]]] = []
    for item in entries:
        if not isinstance(item, dict):
            continue
        ipucu = f"knowledge_entries|{item.get('kind')}|{item.get('key')}" if item.get("kind") and item.get("key") else ""
        res = classify_incoming_record(
            item,
            record_type="knowledge_entry",
            canonical_hint=ipucu,
            default_source_id="knowledge_entries",
            default_kind="research",
            default_method="curated",
            default_status="verified",
        )
        if res is not None:
            out.append(res)
    return out


def _collect_from_reviewed_dir(directory: Path | None) -> list[tuple[str, dict[str, Any]]]:
    if not directory or not directory.is_dir():
        return []
    out: list[tuple[str, dict[str, Any]]] = []
    for fp in sorted(directory.glob("*.json")):
        data = _read_json_safe(fp)
        if not isinstance(data, dict):
            continue
        # Ham alıntı ve kişi adlarını (prepared_by/approved_by) asla okumadan yalnız izinli meta alanlar
        minimal = {
            "id": fp.stem,
            "sources": data.get("sources") if isinstance(data.get("sources"), list) else [],
            "review_status": data.get("review_status") or "reviewed",
            "region": data.get("region"),
            "topics": data.get("topics"),
            "language": data.get("language"),
            "date": data.get("date"),
        }
        res = classify_incoming_record(
            minimal,
            record_type="reviewed_evidence",
            default_source_id="reviewed_evidence",
            default_kind="evidence",
            default_method="editorial_review",
            default_status="reviewed",
            canonical_hint=fp.stem,
        )
        if res is not None:
            out.append(res)
    return out


def _collect_from_run_out(run_out: Path | None) -> list[tuple[str, dict[str, Any]]]:
    if not run_out or not run_out.is_dir():
        return []
    out: list[tuple[str, dict[str, Any]]] = []

    # 1. source-intake.json (candidates)
    si = _read_json_safe(run_out / "source-intake.json")
    if isinstance(si, dict):
        for cand in si.get("candidates", []) or []:
            if isinstance(cand, dict):
                res = classify_incoming_record(
                    cand,
                    record_type="intake_news",
                    default_kind="news",
                    default_method="rss",
                    default_status="observed",
                )
                if res is not None:
                    out.append(res)

    # 2. content-intake.json
    ci = _read_json_safe(run_out / "content-intake.json")
    if isinstance(ci, dict):
        items = ci.get("items") or ci.get("records") or ci.get("candidates") or []
        for item in items:
            if isinstance(item, dict):
                res = classify_incoming_record(
                    item,
                    record_type="intake_news",
                    default_kind="article",
                    default_method="content_intake",
                    default_status="observed",
                )
                if res is not None:
                    out.append(res)

    # 3. agtech/*.json
    agtech_dir = run_out / "agtech"
    if agtech_dir.is_dir():
        for name in ("catalog.json", "discovery.json"):
            ag = _read_json_safe(agtech_dir / name)
            rows = ag.get("items") or ag.get("records") or ag.get("publications") if isinstance(ag, dict) else (ag if isinstance(ag, list) else [])
            for item in rows or []:
                if isinstance(item, dict):
                    res = classify_incoming_record(
                        item,
                        record_type="agtech",
                        default_source_id="agtech",
                        default_kind="technology",
                        default_method="api",
                        default_status="observed",
                    )
                    if res is not None:
                        out.append(res)

    # 4. open-data/*.json
    od_dir = run_out / "open-data"
    if od_dir.is_dir():
        for fp in sorted(od_dir.glob("*.json")):
            od = _read_json_safe(fp)
            rows = od.get("records") or od.get("items") if isinstance(od, dict) else (od if isinstance(od, list) else [])
            for item in rows or []:
                if isinstance(item, dict):
                    res = classify_incoming_record(
                        item,
                        record_type="open_data",
                        default_source_id=fp.stem,
                        default_kind="open_data",
                        default_method="api",
                        default_status="observed",
                    )
                    if res is not None:
                        out.append(res)

    # 5. agris-seed.json / science*.json
    for fp in sorted(run_out.glob("*.json")):
        if fp.name in ("source-intake.json", "content-intake.json", "auto-inventory-summary.json"):
            continue
        if not (fp.name.startswith("science") or fp.name.startswith("agris")):
            continue
        sc = _read_json_safe(fp)
        rows = sc.get("items") or sc.get("records") or sc.get("entries") if isinstance(sc, dict) else (sc if isinstance(sc, list) else [])
        for item in rows or []:
            if isinstance(item, dict):
                res = classify_incoming_record(
                    item,
                    record_type="research_science",
                    default_source_id=fp.stem,
                    default_kind="research",
                    default_method="api",
                    default_status="observed",
                )
                if res is not None:
                    out.append(res)

    return out


def _collect_from_extra_dirs(extra_dirs: list[Path]) -> list[tuple[str, dict[str, Any]]]:
    out: list[tuple[str, dict[str, Any]]] = []
    for d in extra_dirs:
        if not d.is_dir():
            continue
        for fp in sorted(d.glob("*.json")):
            data = _read_json_safe(fp)
            rows = data.get("records") or data.get("items") or data.get("entries") if isinstance(data, dict) else (data if isinstance(data, list) else [])
            for item in rows or []:
                if not isinstance(item, dict):
                    continue
                rt = str(item.get("record_type") or "document").strip()
                if rt not in RECORD_TYPES:
                    rt = "document"
                res = classify_incoming_record(
                    item,
                    record_type=rt,
                    default_source_id=fp.stem,
                    default_kind=rt,
                    default_method="intake",
                    default_status="observed",
                )
                if res is not None:
                    out.append(res)
    return out


# Arşiv tabloları (research.duckdb). Her bilgi tablosu tek tek tanımlıdır; kimlik tablonun birincil anahtarıdır
# (arşivin kendi tanımı: ör. knowledge_entries'te aynı adresin farklı içerikli günleri ayrı kayıttır).
# alan: sınıflandırma alanı -> sütun(lar) (ilk dolu olan). json: JSON metni olarak saklanan sütunlar.
# ozet: içerik özeti sütunu (yoksa satırın tamamından hesaplanır; içerik değişince kayıt "güncellenen" olur).
# sira: aynı kimliğin birden çok satırı varsa (sürüm tabloları) ilk okunan son sürümdür.
ARSIV_TABLOLARI: dict[str, dict[str, Any]] = {
    "knowledge_entries": {"tur": "knowledge_entry", "kaynak": "archive_knowledge", "kind": "research", "yontem": "archive",
                          "durum": "verified", "json": ("payload", "sources"), "ozet": "digest",
                          "alan": {"kind": ("kind",), "recorded": ("recorded",), "sources": ("sources",), "payload": ("payload",)}},
    "intake_versions": {"tur": "archive_record", "kaynak": "intake_versions", "kind": "news", "yontem": "archive",
                        "durum": "observed", "kimlik": ("identity",), "json": ("payload",), "ozet": "digest",
                        "sira": "identity, first_seen DESC, digest",
                        "alan": {"first_seen": ("first_seen",), "payload": ("payload",)}},
    "open_data_records": {"tur": "open_data", "kaynak": "open_data_records", "kind": "open_data", "yontem": "api",
                          "durum": "observed",
                          "alan": {"source": ("source",), "kind": ("kind",), "region": ("region",), "period": ("period",),
                                   "recorded": ("recorded",)}},
    "source_files": {"tur": "document", "kaynak": "source_files", "kind": "document", "yontem": "download",
                     "durum": "observed", "kimlik": ("url",), "ozet": "sha256",
                     "alan": {"url": ("url",), "date": ("last_modified",)}},
    "livestock_records": {"tur": "hayvancilik", "kaynak": "livestock_records", "kind": "hayvancilik", "yontem": "archive",
                          "durum": "observed", "ozet": "sha256",
                          "alan": {"url": ("kaynak_url",), "kind": ("tur",), "region": ("ulke", "il"),
                                   "date": ("yayin_tarihi", "donem", "first_seen"), "status": ("kanit_duzeyi",)}},
    "indicator_observations": {"tur": "gosterge", "kaynak": "indicator_observations", "kind": "gosterge",
                               "yontem": "archive", "durum": "observed", "json": ("payload",),
                               "alan": {"kind": ("metric",), "region": ("region",), "date": ("recorded_at", "period"),
                                        "payload": ("payload",)}},
    "indicator_verifications": {"tur": "gosterge", "kaynak": "indicator_verifications", "kind": "gosterge_dogrulama",
                                "yontem": "archive", "durum": "observed",
                                "alan": {"source": ("source",), "region": ("region",), "status": ("status",),
                                         "date": ("last_checked", "period")}},
    "cost_observations": {"tur": "maliyet", "kaynak": "cost_observations", "kind": "maliyet", "yontem": "archive",
                          "durum": "observed",
                          "alan": {"source": ("institution", "source"), "region": ("region",), "status": ("status",),
                                   "method": ("method",), "date": ("last_seen", "period")}},
    "comparisons": {"tur": "karsilastirma", "kaynak": "comparisons", "kind": "karsilastirma", "yontem": "archive",
                    "durum": "observed", "ozet": "digest", "json": ("payload",),
                    "alan": {"kind": ("type",), "region": ("world_region",), "status": ("status",),
                             "date": ("recorded_at", "last_seen")}},
    "cross_verifications": {"tur": "capraz_dogrulama", "kaynak": "cross_verifications", "kind": "capraz_dogrulama",
                            "yontem": "archive", "durum": "observed",
                            "alan": {"region": ("region",), "status": ("status",), "method": ("method",),
                                     "date": ("checked_at", "period")}},
    "turkey_candidates": {"tur": "aday", "kaynak": "turkey_candidates", "kind": "turkiye_adayi",
                          "yontem": "arama", "durum": "aday",
                          "alan": {"url": ("url",), "date": ("last_seen", "first_seen")}, "sabit": {"region": "Türkiye"}},
    "world_candidates": {"tur": "aday", "kaynak": "world_candidates", "kind": "dunya_adayi", "yontem": "arama",
                         "durum": "aday",
                         "alan": {"url": ("url",), "region": ("country_tld",), "language": ("lang",),
                                  "date": ("last_seen", "first_seen")}},
    "feasibility_studies": {"tur": "fizibilite", "kaynak": "feasibility_studies", "kind": "fizibilite",
                            "yontem": "archive", "durum": "observed", "ozet": "digest",
                            "alan": {"status": ("status",), "date": ("recorded_at",)}},
    "decisions": {"tur": "karar", "kaynak": "decisions", "kind": "editor_karari", "yontem": "editor",
                  "durum": "observed", "alan": {"status": ("verdict",), "date": ("decided_at",)}},
    "analysis_queue": {"tur": "analiz", "kaynak": "analysis_queue", "kind": "analiz", "yontem": "archive",
                       "durum": "observed",
                       "alan": {"kind": ("kind",), "status": ("status",), "date": ("updated_at", "created_at")}},
    "audit_results": {"tur": "denetim", "kaynak": "audit_results", "kind": "orneklem_denetimi", "yontem": "editor",
                      "durum": "observed", "alan": {"status": ("verdict",), "date": ("recorded_at",)}},
}

# Bilgi değil, işletim kaydı olan tablolar: envantere kayıt olarak girmez, kapsam raporunda nedeniyle görünür.
ISLETIM_TABLOLARI: dict[str, str] = {
    "intake_sightings": "görülme günlüğü (kayıtlar intake_versions'ta)",
    "livestock_identity": "kimlik eşleme tablosu (kayıtlar livestock_records'ta)",
    "livestock_versions": "sürüm geçmişi (kayıtlar livestock_records'ta)",
    "kaynak_ortam_basari": "kaynak erişim istatistiği",
    "erisim_hafizasi": "kaynak erişim hafızası",
    "model_usage": "yapay zekâ kullanım günlüğü",
    "bilgi_onarim": "bilgi bekçisinin onarım günlüğü",
    "bilgi_olcum": "bilgi bekçisinin günlük ölçümü",
    "bilgi_yargi": "bağımsız yargıç kararları",
    "bilgi_raporu": "bilgi bekçisinin son raporu",
    "review_queue_listings": "editör kuyruğu listeleme günlüğü",
    "run_ledger": "döngü defteri",
    "search_engine_runs": "arama motoru günlüğü",
    "server_packages": "sunucu paket günlüğü",
    "server_runs": "sunucu koşu günlüğü",
    "server_source_status": "kaynak sağlık günlüğü",
    "source_yield": "kaynak verim istatistiği",
    "target_progress": "hedef raporu",
    "temizlik_kaydi": "hazine temizliği günlüğü",
    "cost_doc_progress": "belge işleme ilerlemesi",
}

# TÜİK (tuik.duckdb, arşivin yanında): ~737 bin gözlem tek tek parmak izine alınmaz; seri düzeyinde envantere girer
# (her akış, her kaynak/gösterge/ürün serisi bir kayıt). Satır sayıları kapsam raporunda eksiksiz görünür.
TUIK_SERILERI: dict[str, dict[str, Any]] = {
    "tuik_flows": {"sql": "SELECT flow AS k1, '' AS k2, kind, status, sha256 AS ozet, last_changed AS tarih, 1 AS n "
                          "FROM tuik_flows", "kaynak": "tuik_flows"},
    "tuik_observations": {"sql": "SELECT flow AS k1, series AS k2, any_value(kind) AS kind, 'observed' AS status, "
                                 "count(*) || ':' || max(period) || ':' || max(last_seen) || ':' || coalesce(sum(try_cast(value AS DOUBLE)), 0) AS ozet, "
                                 "max(last_seen) AS tarih, count(*) AS n FROM tuik_observations GROUP BY flow, series",
                          "kaynak": "tuik_sdmx"},
    "regional_statistics": {"sql": "SELECT source || '|' || metric AS k1, coalesce(product, product_code, '') AS k2, "
                                   "metric AS kind, 'observed' AS status, "
                                   "count(*) || ':' || max(year) || ':' || coalesce(sum(try_cast(value AS DOUBLE)), 0) AS ozet, "
                                   "max(year) AS tarih, count(*) AS n FROM regional_statistics "
                                   "GROUP BY source, metric, coalesce(product, product_code, '')",
                            "kaynak": "tuik_medas"},
}


def _tablo_sutunlari(db, tablo: str) -> list[str]:
    return [r[1] for r in db.execute(f"PRAGMA table_info('{tablo}')").fetchall()]


def _birincil_anahtar(db, tablo: str) -> list[str]:
    for (cols,) in db.execute(
        "SELECT constraint_column_names FROM duckdb_constraints() "
        "WHERE table_name = ? AND constraint_type = 'PRIMARY KEY'", [tablo]
    ).fetchall():
        return [str(c) for c in cols]
    return []


def _json_coz(deger: Any, bos: Any) -> Any:
    if isinstance(deger, str):
        try:
            return json.loads(deger)
        except json.JSONDecodeError:
            return bos
    return deger if deger is not None else bos


def _tablo_oku(db, tablo: str, spec: dict[str, Any], out: list[tuple[str, dict[str, Any]]]) -> int:
    cols = _tablo_sutunlari(db, tablo)
    kimlik = [c for c in (spec.get("kimlik") or _birincil_anahtar(db, tablo) or cols) if c in cols]
    sira = spec.get("sira") or "ALL"
    rows = db.execute(f'SELECT * FROM "{tablo}" ORDER BY {sira}').fetchall()
    json_cols = set(spec.get("json") or ())
    alinan = 0
    for row in rows:
        satir = dict(zip(cols, row, strict=False))
        rec: dict[str, Any] = dict(spec.get("sabit") or {})
        for hedef, kaynaklar in (spec.get("alan") or {}).items():
            for c in kaynaklar:
                v = satir.get(c)
                if v not in (None, ""):
                    rec[hedef] = _json_coz(v, {} if c == "payload" else []) if c in json_cols else v
                    break
        ozet_col = spec.get("ozet")
        ozet = satir.get(ozet_col) if ozet_col else None
        if not ozet:
            ozet = _sha16(json.dumps(satir, ensure_ascii=False, sort_keys=True, default=str))
        ipucu = tablo + "|" + "|".join(str(satir.get(c)) for c in kimlik)
        res = classify_incoming_record(
            rec,
            record_type=spec["tur"],
            default_source_id=spec["kaynak"],
            default_kind=spec["kind"],
            default_method=spec["yontem"],
            default_status=spec["durum"],
            canonical_hint=ipucu,
            content_digest=str(ozet),
            satir=satir,
        )
        if res is not None:
            out.append(res)
            alinan += 1
    return alinan


def _kapsam_satiri(tablo: str, satir: int, alinan: int, durum: str, neden: str = "") -> dict[str, Any]:
    return {"tablo": tablo, "satir": int(satir), "alinan": int(alinan), "durum": durum, "neden": neden}


def _collect_from_archive_kapsamli(
    archive_path: Path | None, tuik_path: Path | None = None
) -> tuple[list[tuple[str, dict[str, Any]]], list[dict[str, Any]]]:
    """Arşivin her tablosunu okur. Dönüş: (kayıtlar, kapsam). Kapsam her tabloyu hesaba katar: envanterde,
    seri düzeyinde, işletim kaydı (nedeniyle) ya da tanımsız (yeni tablo: sessizce kaybolmaz, raporda görünür)."""
    out: list[tuple[str, dict[str, Any]]] = []
    kapsam: list[dict[str, Any]] = []
    if archive_path and archive_path.is_file():
        try:
            with open_archive_db(archive_path, read_only=True) as db:
                for (tablo,) in sorted(db.execute("SHOW TABLES").fetchall()):
                    n = db.execute(f'SELECT count(*) FROM "{tablo}"').fetchone()[0]
                    if tablo in ARSIV_TABLOLARI:
                        alinan = _tablo_oku(db, tablo, ARSIV_TABLOLARI[tablo], out)
                        kapsam.append(_kapsam_satiri(tablo, n, alinan, "envanterde"))
                    elif tablo in ISLETIM_TABLOLARI:
                        kapsam.append(_kapsam_satiri(tablo, n, 0, "isletim_kaydi", ISLETIM_TABLOLARI[tablo]))
                    else:
                        kapsam.append(_kapsam_satiri(tablo, n, 0, "tanimsiz", "yeni tablo: envanter tanımı eklenmeli"))
        except (duckdb.Error, OSError, RuntimeError) as exc:
            kapsam.append(_kapsam_satiri("research.duckdb", 0, 0, "okunamadi", type(exc).__name__))
    if tuik_path is None and archive_path is not None:
        tuik_path = archive_path.with_name("tuik.duckdb")
    if tuik_path and tuik_path.is_file():
        try:
            with open_archive_db(tuik_path, read_only=True) as db:
                for (tablo,) in sorted(db.execute("SHOW TABLES").fetchall()):
                    n = db.execute(f'SELECT count(*) FROM "{tablo}"').fetchone()[0]
                    spec = TUIK_SERILERI.get(tablo)
                    if not spec:
                        kapsam.append(_kapsam_satiri(f"tuik.{tablo}", n, 0, "tanimsiz", "yeni TÜİK tablosu"))
                        continue
                    alinan = 0
                    for k1, k2, kind, status, ozet, tarih, _say in db.execute(spec["sql"] + " ORDER BY 1, 2").fetchall():
                        res = classify_incoming_record(
                            {"kind": kind, "status": status, "date": tarih, "region": "Türkiye"},
                            record_type="tuik_serisi",
                            default_source_id=spec["kaynak"],
                            default_kind="tuik",
                            default_method="api",
                            default_status="observed",
                            canonical_hint=f"tuik.{tablo}|{k1}|{k2}",
                            content_digest=str(ozet),
                            satir={"title": f"{k1} {k2} {kind}"},
                        )
                        if res is not None:
                            out.append(res)
                            alinan += 1
                    kapsam.append(_kapsam_satiri(f"tuik.{tablo}", n, alinan, "seri_duzeyinde",
                                                 f"{n} satır, {alinan} seri olarak"))
        except (duckdb.Error, OSError, RuntimeError) as exc:
            kapsam.append(_kapsam_satiri("tuik.duckdb", 0, 0, "okunamadi", type(exc).__name__))
    return out, kapsam


def _collect_from_archive(archive_path: Path | None) -> list[tuple[str, dict[str, Any]]]:
    """Geriye dönük: yalnız kayıtlar (TÜİK kardeş dosyası dahil, varsa)."""
    return _collect_from_archive_kapsamli(archive_path)[0]


def _deduplicate_records(
    collected: list[tuple[str, dict[str, Any]]],
) -> tuple[dict[str, dict[str, Any]], int]:
    # Tekrar yalnız aynı kimliktir (kanonik anahtar). Sınıflandırma alanları aynı olan farklı kayıtlar (aynı gün aynı
    # kaynaktan iki haber) tekrar sayılmaz; parmak izi yalnız değişiklik tespiti (delta) içindir.
    unique: dict[str, dict[str, Any]] = {}
    duplicates = 0
    for key, rec in collected:
        if key in unique:
            duplicates += 1
            continue
        unique[key] = rec
    return unique, duplicates


def _source_fingerprints(sources: list[dict[str, Any]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for idx, src in enumerate(sources):
        cls = source_inventory.classify(src)
        sid = _clean_source_id(src.get("id") or src.get("name") or f"src_{idx}", fallback_url=src.get("homepage"))
        key = f"src:{_sha16(sid)}" if sid == UNSPECIFIED else sid
        fp = _sha16(
            key,
            cls["kind"],
            cls["region"],
            ",".join(cls["topics"]),
            cls["discovery_method"],
            cls["language"],
            cls["status"],
        )
        out[key] = f"{fp}|{cls['status']}"
    return out


def _record_fingerprints(records: dict[str, dict[str, Any]]) -> dict[str, str]:
    return {key: f"{rec['fingerprint']}|{rec['status']}" for key, rec in sorted(records.items())}


def _compute_map_delta(prev_map: dict[str, str], curr_map: dict[str, str]) -> dict[str, int]:
    yeni = 0
    guncellenen = 0
    pasiflesen = 0

    for key, curr_val in curr_map.items():
        curr_fp, _, curr_st = curr_val.partition("|")
        if key not in prev_map:
            yeni += 1
            continue
        prev_fp, _, prev_st = prev_map[key].partition("|")
        if prev_st not in PASSIVE_STATUSES and curr_st in PASSIVE_STATUSES:
            pasiflesen += 1
        elif curr_fp != prev_fp:
            guncellenen += 1

    for key, prev_val in prev_map.items():
        if key not in curr_map:
            _, _, prev_st = prev_val.partition("|")
            if prev_st not in PASSIVE_STATUSES:
                pasiflesen += 1

    return {
        "yeni_eklenen": yeni,
        "guncellenen": guncellenen,
        "pasiflesen": pasiflesen,
    }


def _build_record_breakdowns(records: dict[str, dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    dims = ("alanlar", "record_type", "kind", "region", "topics", "language", "discovery_method", "status")
    result: dict[str, list[dict[str, Any]]] = {}
    for dim in dims:
        counts: Counter[str] = Counter()
        for rec in records.values():
            val = rec[dim]
            if isinstance(val, list):
                for item in val:
                    counts[item] += 1
            else:
                counts[str(val)] += 1
        result[dim] = [
            {"value": k, "total": n}
            for k, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ]
    return result


def build_auto_inventory(
    *,
    sources_path: Path | str | None = None,
    archive_path: Path | str | None = None,
    run_out: Path | str | None = None,
    knowledge_file: Path | str | None = None,
    reviewed_dir: Path | str | None = None,
    extra_dirs: list[Path | str] | None = None,
    previous_snapshot: dict[str, Any] | None = None,
    now_utc: datetime | None = None,
    tuik_path: Path | str | None = None,
) -> dict[str, Any]:
    """Kaynak kataloğu + giren bilgi kayıtlarını tarayıp şemaya uygun tam anlık görüntü üretir."""
    now = now_utc or datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    utc_str = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tsi_str = now.astimezone(TSI_TZ).strftime("%Y-%m-%dT%H:%M:%S+03:00")

    src_path = Path(sources_path) if sources_path else DEFAULT_SOURCES
    sources = source_inventory.load_sources(src_path) if src_path.is_file() else []
    kaynak_inv = source_inventory.build_inventory(sources)

    collected: list[tuple[str, dict[str, Any]]] = []
    if knowledge_file is not None:
        collected.extend(_collect_from_knowledge_file(Path(knowledge_file)))
    if reviewed_dir is not None:
        collected.extend(_collect_from_reviewed_dir(Path(reviewed_dir)))
    if run_out is not None:
        collected.extend(_collect_from_run_out(Path(run_out)))
    kapsam: list[dict[str, Any]] = []
    if archive_path is not None or tuik_path is not None:
        arsiv_kayit, kapsam = _collect_from_archive_kapsamli(
            Path(archive_path) if archive_path is not None else None,
            Path(tuik_path) if tuik_path is not None else None,
        )
        collected.extend(arsiv_kayit)
    if extra_dirs:
        collected.extend(_collect_from_extra_dirs([Path(d) for d in extra_dirs]))

    unique_records, duplicates = _deduplicate_records(collected)

    curr_src_fp = _source_fingerprints(sources)
    curr_rec_fp = _record_fingerprints(unique_records)

    prev_fps = previous_snapshot.get("parmak_izleri") if isinstance(previous_snapshot, dict) else None
    ilk_kosu = not isinstance(prev_fps, dict)
    prev_src_fp = prev_fps.get("kaynaklar", {}) if isinstance(prev_fps, dict) and isinstance(prev_fps.get("kaynaklar"), dict) else {}
    prev_rec_fp = prev_fps.get("bilgi_kayitlari", {}) if isinstance(prev_fps, dict) and isinstance(prev_fps.get("bilgi_kayitlari"), dict) else {}

    kaynak_delta = _compute_map_delta(prev_src_fp, curr_src_fp)
    bilgi_delta = _compute_map_delta(prev_rec_fp, curr_rec_fp)

    recent = sorted(
        unique_records.values(),
        key=lambda r: (r["ingested_at"] != UNSPECIFIED, r["ingested_at"], r["fingerprint"]),
        reverse=True,
    )[:MAX_RECENT_RECORDS]

    snapshot: dict[str, Any] = {
        "schema_surumu": SCHEMA_SURUMU,
        "guncelleme_utc": utc_str,
        "guncelleme_tsi": tsi_str,
        "publish_enabled": False,
        "pii_icermiyor": True,
        "toplam_kaynak": kaynak_inv["total"],
        "aktif_kaynak": kaynak_inv["active"],
        "pasif_kaynak": kaynak_inv["manual_review"],
        "toplam_bilgi_kaydi": len(unique_records),
        "tekillestirilen_tekrar": duplicates,
        "delta": {
            "ilk_kosu": ilk_kosu,
            "yeni_eklenen": kaynak_delta["yeni_eklenen"] + bilgi_delta["yeni_eklenen"],
            "guncellenen": kaynak_delta["guncellenen"] + bilgi_delta["guncellenen"],
            "pasiflesen": kaynak_delta["pasiflesen"] + bilgi_delta["pasiflesen"],
            "kaynak_delta": kaynak_delta,
            "bilgi_delta": bilgi_delta,
        },
        "kaynak_envanteri": kaynak_inv,
        "arsiv_kapsami": kapsam,
        "bilgi_envanteri": {
            "toplam": len(unique_records),
            "kirilimlar": _build_record_breakdowns(unique_records),
            "son_kayitlar": recent,
        },
        "parmak_izleri": {
            "kaynaklar": curr_src_fp,
            "bilgi_kayitlari": curr_rec_fp,
        },
    }
    return snapshot


def extract_panel_summary(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Panel görünümü için kompakt (parmak izi haritası olmadan) canlı özet üretir."""
    bilgi = snapshot.get("bilgi_envanteri") or {}
    return {
        "schema_surumu": snapshot.get("schema_surumu", SCHEMA_SURUMU),
        "guncelleme_utc": snapshot.get("guncelleme_utc"),
        "guncelleme_tsi": snapshot.get("guncelleme_tsi"),
        "publish_enabled": False,
        "pii_icermiyor": True,
        "toplam_kaynak": snapshot.get("toplam_kaynak", 0),
        "aktif_kaynak": snapshot.get("aktif_kaynak", 0),
        "pasif_kaynak": snapshot.get("pasif_kaynak", 0),
        "toplam_bilgi_kaydi": snapshot.get("toplam_bilgi_kaydi", 0),
        "tekillestirilen_tekrar": snapshot.get("tekillestirilen_tekrar", 0),
        "delta": snapshot.get("delta"),
        "bilgi_kirilimlari": (bilgi.get("kirilimlar") or {}),
        "son_kayitlar": (bilgi.get("son_kayitlar") or [])[:15],
    }


def build_live_summary(
    *,
    sources_path: Path | str | None = None,
    archive_path: Path | str | None = None,
    knowledge_file: Path | str | None = DEFAULT_KNOWLEDGE_FILE,
    reviewed_dir: Path | str | None = DEFAULT_REVIEWED_DIR,
) -> dict[str, Any]:
    """Diske yazmadan salt-okunur canlı panel özeti üretir."""
    snap = build_auto_inventory(
        sources_path=sources_path,
        archive_path=archive_path,
        knowledge_file=knowledge_file,
        reviewed_dir=reviewed_dir,
    )
    assert_no_pii_or_secrets(snap)
    return extract_panel_summary(snap)


def validate_snapshot(snapshot: dict[str, Any], schema_path: Path | None = None) -> None:
    """Anlık görüntüyü JSON şemasına ve sıfır-PII kuralına göre doğrular (fail-closed)."""
    if snapshot.get("publish_enabled") is not False:
        raise InventorySecurityError("publish_enabled her zaman false olmalıdır")
    assert_no_pii_or_secrets(snapshot)
    sp = schema_path or SCHEMA_PATH
    schema = json.loads(sp.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(snapshot)


def _atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{path.name}.tmp.{os.getpid()}"
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    try:
        with tmp.open("w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except Exception:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def write_snapshot(snapshot: dict[str, Any], out_path: Path | str, *, schema_path: Path | None = None) -> Path:
    """Şema ve PII kontrolünden geçirip atomik olarak diske yazar (fail-closed)."""
    validate_snapshot(snapshot, schema_path=schema_path)
    target = Path(out_path)
    _atomic_write_json(target, snapshot)
    return target


def write_panel_summary(snapshot: dict[str, Any], out_path: Path | str, *, schema_path: Path | None = None) -> Path:
    """Önce tam anlık görüntüyü doğrular, sonra kompakt panel özetini atomik yazar."""
    validate_snapshot(snapshot, schema_path=schema_path)
    summary = extract_panel_summary(snapshot)
    assert_no_pii_or_secrets(summary)
    target = Path(out_path)
    _atomic_write_json(target, summary)
    return target


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="AgroEngine otonom giren bilgi ve kaynak envanteri")
    ap.add_argument("--sources", default=str(DEFAULT_SOURCES))
    ap.add_argument("--archive", default=None)
    ap.add_argument("--tuik-archive", default=None, help="tuik.duckdb (verilmezse arşivin yanındaki)")
    ap.add_argument("--run-out", default=None)
    ap.add_argument("--knowledge-file", default=str(DEFAULT_KNOWLEDGE_FILE))
    ap.add_argument("--reviewed-dir", default=str(DEFAULT_REVIEWED_DIR))
    ap.add_argument("--extra-dir", action="append", default=[])
    ap.add_argument("--prev", default=None)
    ap.add_argument("--json-out", default=None)
    ap.add_argument("--summary-out", default=None)
    args = ap.parse_args(argv)

    prev_path = Path(args.prev) if args.prev else (Path(args.json_out) if args.json_out else None)
    prev_snap = _read_json_safe(prev_path) if prev_path else None

    snapshot = build_auto_inventory(
        sources_path=args.sources,
        archive_path=args.archive,
        run_out=args.run_out,
        knowledge_file=args.knowledge_file,
        reviewed_dir=args.reviewed_dir,
        extra_dirs=args.extra_dir,
        previous_snapshot=prev_snap if isinstance(prev_snap, dict) else None,
        tuik_path=Path(args.tuik_archive) if args.tuik_archive else None,
    )
    validate_snapshot(snapshot)

    if args.json_out:
        write_snapshot(snapshot, args.json_out)
    if args.summary_out:
        write_panel_summary(snapshot, args.summary_out)

    brief = {
        "guncelleme_tsi": snapshot["guncelleme_tsi"],
        "toplam_kaynak": snapshot["toplam_kaynak"],
        "aktif_kaynak": snapshot["aktif_kaynak"],
        "toplam_bilgi_kaydi": snapshot["toplam_bilgi_kaydi"],
        "tekillestirilen_tekrar": snapshot["tekillestirilen_tekrar"],
        "delta": snapshot["delta"],
        "publish_enabled": False,
    }
    print(json.dumps(brief, ensure_ascii=False))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

V2_KATMAN = "Raporlama ve görselleştirme"
