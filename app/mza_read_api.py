"""Independent hardened read-only API for MZA.

Serves only an atomically refreshed, validated DuckDB archive snapshot via
AgroEngine's locked read-only opener (app.consistency.open_archive_db).
Incorporates fail-closed auth, constant-time SHA-256 token verification,
strict query/path/method validation, security headers, and loopback-only binding.
"""
from contextlib import contextmanager
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import parse_qsl

import duckdb
from fastapi import Depends, FastAPI, HTTPException, Request

from app.consistency import open_archive_db
from app.engine_registry import registry
from app.knowledge import SON_SURUM

BIND_HOST = "127.0.0.1"
BIND_PORT = 8788
MIN_TOKEN_LEN = 40
ALLOWED_PATHS = frozenset({"/v1/status", "/v1/engines", "/v1/knowledge"})
_SECURITY_HEADERS = (
    ("X-Content-Type-Options", "nosniff"),
    ("Cache-Control", "no-store"),
    ("X-Frame-Options", "DENY"),
    ("Referrer-Policy", "no-referrer"),
)
_UNSAFE_QUERY_RE = re.compile(
    r"(\.\.|%2e|%00|\x00|;|--|/\*|\*/|\b(?:union|select|insert|update|delete|drop|attach|copy|pragma|call|load)\b)",
    re.IGNORECASE,
)


def configured_token() -> str | None:
    token = os.environ.get("MZA_READ_TOKEN")
    if not isinstance(token, str) or len(token) < MIN_TOKEN_LEN:
        return None
    if any(ch.isspace() or not (33 <= ord(ch) <= 126) for ch in token):
        return None
    return token


def _token_digest(value: str) -> bytes:
    return hashlib.sha256(value.encode("utf-8")).digest()


def resolve_bind(host: str | None = None, port: int | None = None) -> tuple[str, int]:
    """Allow binding only on 127.0.0.1:8788."""
    resolved_host = BIND_HOST if host is None else str(host).strip()
    resolved_port = BIND_PORT if port is None else int(port)
    if resolved_host != BIND_HOST or resolved_port != BIND_PORT:
        raise ValueError("MZA okuma köprüsü yalnızca 127.0.0.1:8788 adresinde dinleyebilir")
    return resolved_host, resolved_port


def _extract_presented_token(request: Request) -> str:
    # Reject token in query string
    for key, _ in parse_qsl(request.url.query, keep_blank_values=True):
        if key.lower() in {"token", "mza_token", "x-mza-token", "access_token", "api_key"}:
            raise HTTPException(401, "Yetki gerekli")

    x_vals = [v for k, v in request.headers.raw if k.lower() == b"x-mza-token"]
    auth_vals = [v for k, v in request.headers.raw if k.lower() == b"authorization"]
    if len(x_vals) > 1 or len(auth_vals) > 1 or (x_vals and auth_vals):
        raise HTTPException(401, "Yetki gerekli")

    if x_vals:
        presented = x_vals[0].decode("latin-1")
    elif auth_vals:
        raw_auth = auth_vals[0].decode("latin-1")
        if not raw_auth.startswith("Bearer "):
            raise HTTPException(401, "Yetki gerekli")
        presented = raw_auth[7:]
    else:
        raise HTTPException(401, "Yetki gerekli")

    if not presented or any(ch.isspace() or not (33 <= ord(ch) <= 126) for ch in presented):
        raise HTTPException(401, "Yetki gerekli")
    return presented


def auth(request: Request):
    expected = configured_token()
    if expected is None:
        raise HTTPException(401, "Yetki gerekli")
    presented = _extract_presented_token(request)
    if not hmac.compare_digest(_token_digest(expected), _token_digest(presented)):
        raise HTTPException(401, "Yetki gerekli")


def _validated_snapshot_path() -> Path:
    raw = os.environ.get("MZA_ARCHIVE_SNAPSHOT", "")
    if not raw or "\x00" in raw:
        raise HTTPException(503, "Bilgi hazinesi kopyası hazır değil")
    p = Path(raw)
    if not p.is_absolute() or ".." in p.parts:
        raise HTTPException(503, "Bilgi hazinesi kopyası hazır değil")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(str(p), flags)
    except OSError:
        raise HTTPException(503, "Bilgi hazinesi kopyası hazır değil") from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise HTTPException(503, "Bilgi hazinesi kopyası hazır değil")
    finally:
        os.close(fd)
    return p


@contextmanager
def archive():
    path = _validated_snapshot_path()
    try:
        with open_archive_db(path, read_only=True) as db:
            db.execute("SET enable_external_access = false")
            db.execute("SET lock_configuration = true")
            yield db
    except HTTPException:
        raise
    except (duckdb.Error, OSError, RuntimeError):
        raise HTTPException(503, "Bilgi hazinesi şu anda okunamıyor") from None


def tables(db):
    return {r[0] for r in db.execute("SHOW TABLES").fetchall()}


def decode(v):
    return json.loads(v) if isinstance(v, str) else v


def _scrub_token(text: str) -> str:
    token = configured_token()
    if token and token in text:
        return text.replace(token, "[redacted]")
    return text


app = FastAPI(
    title="MZA AgroEngine read bridge",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    raw_path = request.scope.get("raw_path")
    if isinstance(raw_path, bytes):
        raw_text = raw_path.decode("ascii", errors="ignore")
        if ".." in raw_text or "%" in raw_text or "\\" in raw_text or "//" in raw_text:
            from fastapi.responses import JSONResponse
            resp = JSONResponse({"detail": "Geçersiz yol"}, status_code=404)
            for k, v in _SECURITY_HEADERS:
                resp.headers[k] = v
            return resp
    if request.url.path not in ALLOWED_PATHS:
        from fastapi.responses import JSONResponse
        resp = JSONResponse({"detail": "Bulunamadı"}, status_code=404)
        for k, v in _SECURITY_HEADERS:
            resp.headers[k] = v
        return resp
    if request.method != "GET":
        from fastapi.responses import JSONResponse
        resp = JSONResponse({"detail": "Yöntem izinli değil"}, status_code=405)
        for k, v in _SECURITY_HEADERS:
            resp.headers[k] = v
        return resp
    response = await call_next(request)
    for k, v in _SECURITY_HEADERS:
        response.headers[k] = v
    return response


@app.get("/v1/status", dependencies=[Depends(auth)])
def status(request: Request):
    if request.query_params:
        raise HTTPException(422, "Bilinmeyen sorgu parametresi")
    with archive() as db:
        names = tables(db)
        latest = (
            db.execute("SELECT run_id, ts, summary FROM run_ledger ORDER BY ts DESC LIMIT 1").fetchone()
            if "run_ledger" in names
            else None
        )
        server = (
            db.execute(
                "SELECT ts, status, news_items, code_version, resources, received_at "
                "FROM server_runs ORDER BY ts DESC LIMIT 1"
            ).fetchone()
            if "server_runs" in names
            else None
        )
        return {
            "mode": "read_only_snapshot",
            "publish_enabled": False,
            "knowledge_versions": (
                db.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0]
                if "knowledge_entries" in names
                else None
            ),
            "last_run": (
                {"id": latest[0], "at": str(latest[1]), "summary": decode(latest[2])}
                if latest
                else None
            ),
            "last_server_run": (
                {
                    "at": server[0],
                    "status": server[1],
                    "news_items": server[2],
                    "version": server[3],
                    "resources": decode(server[4]),
                    "received_at": str(server[5]),
                }
                if server
                else None
            ),
        }


@app.get("/v1/engines", dependencies=[Depends(auth)])
def engines(request: Request):
    if request.query_params:
        raise HTTPException(422, "Bilinmeyen sorgu parametresi")
    return {"mode": "registry_not_live_health", "engines": registry()["engines"]}


@app.get("/v1/knowledge", dependencies=[Depends(auth)])
def knowledge(request: Request):
    allowed_params = {"q", "limit"}
    keys = set(request.query_params.keys())
    if not keys <= allowed_params or "q" not in keys:
        raise HTTPException(422, "Geçersiz sorgu parametreleri")
    q_raw = request.query_params.get("q", "")
    if len(q_raw) > 160 or _UNSAFE_QUERY_RE.search(q_raw):
        raise HTTPException(422, _scrub_token("Geçersiz arama terimi"))
    q = q_raw.strip()
    if len(q) < 2 or len(q) > 160:
        raise HTTPException(422, "Arama terimi 2-160 karakter olmalı")
    limit_raw = request.query_params.get("limit", "5")
    try:
        limit = int(limit_raw)
    except ValueError:
        raise HTTPException(422, "Geçersiz limit") from None
    if not (1 <= limit <= 20):
        raise HTTPException(422, "Limit 1-20 arasında olmalı")

    with archive() as db:
        if "knowledge_entries" not in tables(db):
            raise HTTPException(503, "Bilgi tablosu henüz hazır değil")
        rows = db.execute(
            f"""
            SELECT kind, key, digest, payload, sources, origin, recorded
            FROM ({SON_SURUM})
            WHERE contains(lower(key || ' ' || CAST(payload AS VARCHAR)), lower(?))
              AND kind NOT IN ('editor_correction', 'source_reliability')
            ORDER BY recorded DESC, key, digest LIMIT ?
            """,
            [q, limit],
        ).fetchall()
        return {
            "mode": "read_only_snapshot",
            "query": q,
            "results": [
                {
                    "kind": r[0],
                    "key": r[1],
                    "version": r[2],
                    "payload": decode(r[3]),
                    "sources": decode(r[4]),
                    "origin": r[5],
                    "recorded": str(r[6]),
                }
                for r in rows
            ],
        }

V2_KATMAN = "Raporlama ve görselleştirme"
