from contextlib import asynccontextmanager
import json
import os
from pathlib import Path
import secrets
from typing import Any
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import HTMLResponse

from app import panel_backend, panel_besleme, panel_cf_access, panel_rbac
from app.core import CONFIG
from app.panel_rbac import Actor, RbacError
from app.workflow import audit, export_archive, ingest, records, transition


@asynccontextmanager
async def _yasam(_app: FastAPI):
    dur = panel_besleme.baslat()  # yapay zekâ kayıtları onay kuyruğuna (PANEL_OTOMATIK_BESLEME=1)
    try:
        yield
    finally:
        if dur:
            dur.set()


app = FastAPI(title="Çukurova Defteri Research Pro", version="0.4", docs_url=None, redoc_url=None, lifespan=_yasam)

SESSION_COOKIE_NAME = "agro_session"
CSRF_COOKIE_NAME = "agro_csrf"
CSRF_HEADER_NAME = "x-csrf-token"
_MUTATING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


@app.middleware("http")
async def _security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
    return response


def _cookie_secure(request: Request) -> bool:
    """Ters vekil arkasında istemci başlıklarına körü körüne güvenmeden Secure bayrağını belirler."""
    raw = os.getenv("PANEL_COOKIE_SECURE", "").strip().lower()
    if raw in {"1", "true", "yes", "always"}:
        return True
    if raw in {"0", "false", "no", "never"}:
        return False
    if request.url.scheme == "https":
        return True
    trust_proxy = os.getenv("PANEL_TRUST_PROXY_PROTO", "0").strip().lower() in {"1", "true", "yes"}
    if trust_proxy:
        proto = request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
        return proto == "https"
    return False


def _legacy_admin_token_allowed() -> bool:
    """Statik X-Admin-Token varsayılan KAPALI; yalnız ALLOW_LEGACY_ADMIN_TOKEN=1 açar (üretimde açılmaz).

    Ayar unutulduğunda statik anahtar tam yönetici yetkisi vermesin diye kapı kapalı başlar (#554 incelemesi).
    """
    explicit = os.getenv("ALLOW_LEGACY_ADMIN_TOKEN", "").strip().lower()
    if explicit not in {"1", "true", "yes"}:
        return False
    env_mode = (os.getenv("PANEL_ENV") or os.getenv("AGRO_ENV") or "").strip().lower()
    return env_mode not in {"prod", "production"}


_YEREL_VEKIL = frozenset({"127.0.0.1", "::1"})


def _client_ip(request: Request) -> str:
    """Hız sınırı için istemci adresi. Cloudflare tüneli arkasında her istek 127.0.0.1'den gelir; o zaman
    CF-Connecting-IP yalnız PANEL_TRUST_CF=1 iken ve istek yerel vekilden geldiğinde kullanılır."""
    dogrudan = request.client.host if request.client else "unknown"
    if dogrudan in _YEREL_VEKIL and os.getenv("PANEL_TRUST_CF", "0").strip().lower() in {"1", "true", "yes"}:
        cf = request.headers.get("cf-connecting-ip", "").strip()
        if cf and len(cf) <= 64 and all(c in "0123456789abcdefABCDEF:." for c in cf):
            return cf
    return dogrudan


def _beklenen_koken(request: Request) -> str:
    """CSRF köken denetimi: PANEL_PUBLIC_ORIGIN (ör. https://panel.alan) varsa o; yoksa Host başlığı."""
    genel = os.getenv("PANEL_PUBLIC_ORIGIN", "").strip().rstrip("/")
    if genel:
        return urlsplit(genel).netloc.lower()
    return (request.headers.get("host") or request.url.netloc or "").strip().lower()


def _extract_session_token(request: Request) -> tuple[str, str]:
    auth_header = request.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:].strip(), "bearer"
    cookie_val = request.cookies.get(SESSION_COOKIE_NAME, "").strip()
    if cookie_val:
        return cookie_val, "cookie"
    return "", "none"


def _verify_csrf(request: Request, expected_csrf: str) -> None:
    if request.method.upper() not in _MUTATING_METHODS:
        return
    # 1. Origin / Referer varsa aynı kaynak (same-origin) doğrulaması
    req_host = _beklenen_koken(request)
    for hdr_name in ("origin", "referer"):
        hdr_val = request.headers.get(hdr_name, "").strip()
        if hdr_val:
            parsed = urlsplit(hdr_val)
            if parsed.netloc.lower() != req_host:
                raise HTTPException(403, "CSRF doğrulaması başarısız: farklı kaynak (Origin/Referer)")
    # 2. Double-submit çerez + sunucu oturum CSRF belirteci eşleşmesi
    presented = request.headers.get(CSRF_HEADER_NAME, "").strip()
    cookie_csrf = request.cookies.get(CSRF_COOKIE_NAME, "").strip()
    if (
        not expected_csrf
        or not presented
        or not secrets.compare_digest(expected_csrf, presented)
        or (cookie_csrf and not secrets.compare_digest(expected_csrf, cookie_csrf))
    ):
        raise HTTPException(403, "CSRF doğrulaması başarısız: geçersiz veya eksik X-CSRF-Token")


def _verify_cf_access_request_origin(request: Request) -> None:
    """Access kimliğiyle gelen yazma isteklerinde CSRF: tarayıcı Access çerezini (CF_Authorization) kendiliğinden
    gönderir. Bu yüzden Origin/Referer aynı kaynak olmalı ve başka bir siteden gelen istek (Sec-Fetch-Site)
    reddedilir. Panel arayüzü aynı kaynaktan JSON gönderir; Origin/Referer hiç yoksa yalnız JSON gövde kabul edilir."""
    if request.method.upper() not in _MUTATING_METHODS:
        return
    req_host = _beklenen_koken(request)
    kaynak_goruldu = False
    for hdr_name in ("origin", "referer"):
        hdr_val = request.headers.get(hdr_name, "").strip()
        if hdr_val:
            kaynak_goruldu = True
            if urlsplit(hdr_val).netloc.lower() != req_host:
                raise HTTPException(403, "CSRF doğrulaması başarısız: farklı kaynak (Origin/Referer)")
    site = request.headers.get("sec-fetch-site", "").strip().lower()
    if site and site not in {"same-origin", "none"}:
        raise HTTPException(403, "CSRF doğrulaması başarısız: istek başka bir siteden geldi")
    if not kaynak_goruldu:
        ctype = request.headers.get("content-type", "").split(";")[0].strip().lower()
        if ctype != "application/json":
            raise HTTPException(403, "CSRF doğrulaması başarısız: kaynak bilgisi yok")


def _cf_access_actor(request: Request) -> Actor | None:
    """Doğrulanmış Cloudflare Access JWT'si yapılandırılmış yönetici e-postasına aitse yönetici Actor döner."""
    config = panel_cf_access.load_config()
    if config is None:
        return None
    assertion = request.headers.get(panel_cf_access.ASSERTION_HEADER, "").strip()
    if not assertion:
        return None
    email = panel_cf_access.verified_admin_email(assertion, config)
    if email is None:
        return None
    try:
        actor = panel_rbac.cf_access_yonetici_actor(
            username=config.admin_username, full_name=config.admin_name, email=email
        )
    except RbacError as exc:
        raise HTTPException(exc.status_code, exc.message) from None
    _verify_cf_access_request_origin(request)
    return actor


def auth(request: Request) -> Actor:
    """RBAC oturum belirtecini (Bearer / HttpOnly çerez+CSRF), doğrulanmış Cloudflare Access yönetici JWT'sini
    (özellik açıksa) ve kısıtlanabilir X-Admin-Token anahtarını doğrular."""
    session_token, source = _extract_session_token(request)
    if session_token:
        resolved = panel_rbac.resolve_session_details(session_token)
        if resolved is not None:
            actor, expected_csrf = resolved
            if source == "cookie":
                _verify_csrf(request, expected_csrf)
            return actor
        # Süresi dolmuş/iptal edilmiş çerez Access yöneticisini kilitlemesin; JWT yine de doğrulanır.
        cf_actor = _cf_access_actor(request)
        if cf_actor is not None:
            return cf_actor
        raise HTTPException(401, "Geçersiz veya süresi dolmuş oturum")

    cf_actor = _cf_access_actor(request)
    if cf_actor is not None:
        return cf_actor

    x_admin_token = request.headers.get("x-admin-token", "")
    token = os.getenv("ADMIN_TOKEN", "")
    if _legacy_admin_token_allowed() and len(token) >= 24 and secrets.compare_digest(token, x_admin_token):
        return Actor(
            user_id="system-admin-token",
            username="admin_token",
            full_name="Sistem Yönetici Anahtarı",
            role="yonetici",
            auth_type="admin_token",
        )
    raise HTTPException(401, "Kimlik doğrulaması gerekli")


def _require_roles(*roles: str):
    def _dep(actor: Actor = Depends(auth)) -> Actor:
        if actor.role not in roles:
            raise HTTPException(403, f"Bu işlem için yetkiniz yok (rol: {actor.role})")
        return actor

    return _dep


def _call_rbac(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except RbacError as exc:
        raise HTTPException(exc.status_code, exc.message) from None


@app.get("/", response_class=HTMLResponse)
def home():
    return Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "publish_enabled": False,
        "mode": "editorial",
        "rbac_enabled": True,
        "readiness": panel_backend.health_diagnostics(),
    }


def _yalniz_sunucu(request: Request) -> None:
    if any(b.startswith("cf-") or b == "x-forwarded-for" for b in request.headers):
        raise HTTPException(status_code=404)


@app.get("/onay-sayisi")
def onay_sayisi(request: Request):
    """Yalnız sunucunun kendi döngüsü içindir (app/server_sync.py): gün başına onay sayısı. Tünelden gelen istek 404 alır."""
    _yalniz_sunucu(request)
    return panel_besleme.onay_sayisi()


@app.get("/duzeltme-istekleri")
def duzeltme_istekleri(request: Request):
    """Yalnız sunucunun kendi döngüsü içindir (app/duzeltme_istegi.py): editörün düzeltme istediği yazılar. Tünelden gelen istek 404 alır."""
    _yalniz_sunucu(request)
    return panel_besleme.duzeltme_istekleri()


@app.get("/editor-kararlari")
def editor_kararlari(request: Request):
    """Yalnız sunucunun kendi döngüsü içindir (app/editor_hafizasi.py): editörün geçmiş kararları ve elle düzelttiği cümleler. Tünelden gelen istek 404 alır."""
    _yalniz_sunucu(request)
    return panel_besleme.editor_kararlari()


# --- Kimlik Doğrulama & Oturum Yönetimi ---


@app.post("/api/auth/login")
def api_login(payload: dict[str, Any], request: Request, response: Response):
    username = str(payload.get("username") or "")
    password = str(payload.get("password") or "")
    client_ip = _client_ip(request)
    result = _call_rbac(
        panel_rbac.authenticate_and_create_session,
        username,
        password,
        user_agent=request.headers.get("user-agent", ""),
        client_ip=client_ip,
    )
    is_secure = _cookie_secure(request)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=result["token"],
        httponly=True,
        samesite="lax",
        secure=is_secure,
        path="/",
    )
    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=result["csrf_token"],
        httponly=False,
        samesite="lax",
        secure=is_secure,
        path="/",
    )
    return result


@app.post("/api/auth/logout")
def api_logout(request: Request, response: Response, actor: Actor = Depends(auth)):
    raw_token, _ = _extract_session_token(request)
    if raw_token:
        panel_rbac.revoke_session_token(raw_token, actor=actor)
    response.delete_cookie(SESSION_COOKIE_NAME, path="/")
    response.delete_cookie(CSRF_COOKIE_NAME, path="/")
    return {"logged_out": True}


@app.get("/api/auth/me")
def api_me(actor: Actor = Depends(auth)):
    return {"user": actor.to_dict()}


# --- Yönetici: Kullanıcı, Rol & Güvenlik Ayarları ---


@app.get("/api/rbac/users")
def api_list_users(actor: Actor = Depends(_require_roles("yonetici"))):
    return {"users": _call_rbac(panel_rbac.list_users, actor)}


@app.post("/api/rbac/users")
def api_create_user(payload: dict[str, Any], actor: Actor = Depends(_require_roles("yonetici"))):
    return _call_rbac(
        panel_rbac.create_user,
        username=str(payload.get("username") or ""),
        full_name=str(payload.get("full_name") or ""),
        password=str(payload.get("password") or ""),
        role=str(payload.get("role") or ""),
        actor=actor,
    )


@app.patch("/api/rbac/users/{username}/role")
def api_update_user_role(
    username: str,
    payload: dict[str, Any],
    actor: Actor = Depends(_require_roles("yonetici")),
):
    return _call_rbac(
        panel_rbac.update_user_role,
        actor,
        username,
        str(payload.get("role") or ""),
        str(payload.get("reason") or ""),
    )


@app.patch("/api/rbac/users/{username}/status")
def api_update_user_status(
    username: str,
    payload: dict[str, Any],
    actor: Actor = Depends(_require_roles("yonetici")),
):
    if "is_active" not in payload or not isinstance(payload["is_active"], bool):
        raise HTTPException(422, "is_active boolean alanı zorunludur")
    return _call_rbac(
        panel_rbac.set_user_active,
        actor,
        username,
        payload["is_active"],
        str(payload.get("reason") or ""),
    )


@app.get("/api/rbac/roles")
def api_roles_matrix(actor: Actor = Depends(_require_roles("yonetici"))):
    return _call_rbac(panel_rbac.get_roles_matrix, actor)


@app.get("/api/rbac/settings")
def api_get_settings(actor: Actor = Depends(_require_roles("yonetici"))):
    return _call_rbac(panel_rbac.get_system_settings, actor)


@app.patch("/api/rbac/settings")
def api_update_settings(payload: dict[str, Any], actor: Actor = Depends(_require_roles("yonetici"))):
    return _call_rbac(panel_rbac.update_system_settings, actor, payload)


@app.post("/api/rbac/sessions/prune")
def api_prune_sessions(
    retention_days: int = Query(default=7, ge=0, le=365),
    actor: Actor = Depends(_require_roles("yonetici")),
):
    return _call_rbac(panel_rbac.prune_expired_sessions, actor, retention_days=retention_days)


# --- 9 Durumlu İçerik İş Akışı & Onay Kuyruğu ---


@app.get("/api/rbac/contents")
def api_list_contents(
    status: str = Query(default="", max_length=40),
    screen: str = Query(default="", max_length=40),
    category: str = Query(default="", max_length=80),
    editor: str = Query(default="", max_length=64),
    q: str = Query(default="", max_length=160),
    actor: Actor = Depends(auth),
):
    return {
        "items": _call_rbac(
            panel_rbac.list_contents,
            actor,
            status=status,
            screen=screen,
            category=category,
            editor=editor,
            q=q,
        ),
        "states": panel_rbac.STATE_LABELS,
    }


@app.get("/api/rbac/contents/{content_id}")
def api_get_content(content_id: str, actor: Actor = Depends(auth)):
    return _call_rbac(panel_rbac.get_content, actor, content_id)


@app.post("/api/rbac/contents")
def api_create_content(payload: dict[str, Any], actor: Actor = Depends(_require_roles("editor", "yonetici"))):
    return _call_rbac(panel_rbac.create_content, actor, payload)


@app.put("/api/rbac/contents/{content_id}")
def api_update_content(
    content_id: str,
    payload: dict[str, Any],
    actor: Actor = Depends(_require_roles("editor", "yonetici")),
):
    return _call_rbac(panel_rbac.update_content, actor, content_id, payload)


@app.post("/api/rbac/contents/{content_id}/submit")
def api_submit_content(
    content_id: str,
    payload: dict[str, Any] | None = None,
    actor: Actor = Depends(_require_roles("editor", "yonetici")),
):
    note = str((payload or {}).get("note") or "")
    return _call_rbac(panel_rbac.submit_for_approval, actor, content_id, note=note)


@app.get("/api/rbac/approval-queue")
def api_approval_queue(actor: Actor = Depends(_require_roles("onaylayici", "yonetici"))):
    return {"items": _call_rbac(panel_rbac.get_approval_queue, actor)}


@app.post("/api/rbac/contents/{content_id}/approve")
def api_approve_content(
    content_id: str,
    payload: dict[str, Any] | None = None,
    actor: Actor = Depends(_require_roles("onaylayici", "yonetici")),
):
    body = payload or {}
    return _call_rbac(
        panel_rbac.approve_content,
        actor,
        content_id,
        note=str(body.get("note") or ""),
        source_verification=body.get("source_verification"),
    )


@app.post("/api/rbac/contents/{content_id}/request-revision")
def api_request_revision(
    content_id: str,
    payload: dict[str, Any],
    actor: Actor = Depends(_require_roles("onaylayici", "yonetici")),
):
    return _call_rbac(
        panel_rbac.request_revision,
        actor,
        content_id,
        reason=str(payload.get("reason") or ""),
    )


@app.post("/api/rbac/contents/{content_id}/reject")
def api_reject_content(
    content_id: str,
    payload: dict[str, Any],
    actor: Actor = Depends(_require_roles("onaylayici", "yonetici")),
):
    return _call_rbac(
        panel_rbac.reject_content,
        actor,
        content_id,
        reason=str(payload.get("reason") or ""),
    )


@app.post("/api/rbac/contents/{content_id}/publish")
def api_publish_content(
    content_id: str,
    payload: dict[str, Any] | None = None,
    actor: Actor = Depends(_require_roles("onaylayici", "yonetici")),
):
    note = str((payload or {}).get("note") or "")
    return _call_rbac(panel_rbac.publish_content, actor, content_id, note=note)


@app.post("/api/rbac/contents/{content_id}/archive")
def api_archive_content(
    content_id: str,
    payload: dict[str, Any] | None = None,
    actor: Actor = Depends(_require_roles("onaylayici", "yonetici")),
):
    note = str((payload or {}).get("note") or "")
    return _call_rbac(panel_rbac.archive_content, actor, content_id, note=note)


@app.delete("/api/rbac/contents/{content_id}")
def api_delete_content(
    content_id: str,
    reason: str = Query(default="", max_length=240),
    actor: Actor = Depends(_require_roles("yonetici")),
):
    return _call_rbac(panel_rbac.delete_content, actor, content_id, reason=reason)


@app.get("/api/rbac/screen-summary")
def api_screen_summary(actor: Actor = Depends(auth)):
    return _call_rbac(panel_rbac.get_screen_workflow_summary, actor)


# --- Değiştirilemez Denetim Kayıtları ---


@app.get("/api/rbac/audit")
def api_rbac_audit(
    content_id: str = Query(default="", max_length=80),
    limit: int = Query(default=200, ge=1, le=500),
    actor: Actor = Depends(_require_roles("yonetici", "onaylayici")),
):
    return {"items": _call_rbac(panel_rbac.list_audit_log, actor, content_id=content_id, limit=limit)}


@app.delete("/api/rbac/audit")
@app.patch("/api/rbac/audit")
@app.put("/api/rbac/audit")
def api_rbac_audit_immutable(actor: Actor = Depends(auth)):
    raise HTTPException(403, "Denetim kayıtları değiştirilemez veya silinemez")


# --- Mevcut Editoryal Kuyruk Uç Noktaları (Geriye Dönük Uyumlu + RBAC) ---


@app.get("/categories", dependencies=[Depends(auth)])
def categories():
    return CONFIG["categories"]


@app.get("/drafts", dependencies=[Depends(auth)])
def drafts():
    return records()


def _ensure_legacy_workflow_enabled() -> None:
    if os.getenv("DISABLE_LEGACY_WORKFLOW", "0").strip().lower() in {"1", "true", "yes"}:
        raise HTTPException(410, "Eski editoryal uç nokta devre dışı bırakıldı; /api/rbac/contents kullanın")


@app.post("/drafts")
def create(item: dict, actor: Actor = Depends(_require_roles("editor", "yonetici"))):
    _ensure_legacy_workflow_enabled()
    try:
        rec = ingest(item)
    except (ValueError, TypeError, AttributeError) as e:
        raise HTTPException(422, str(e)) from None
    from app.workflow import db as workflow_db

    rec["created_by"] = actor.username
    with workflow_db() as c:
        c.execute("UPDATE records SET payload=? WHERE id=?", (json.dumps(rec, ensure_ascii=False), rec["id"]))
    return rec


@app.post("/drafts/{id}/transition")
def change(id: str, item: dict, actor: Actor = Depends(auth)):
    _ensure_legacy_workflow_enabled()
    action = str(item.get("action") or "")
    if action in {"approve", "reject"} and actor.role not in {"onaylayici", "yonetici"}:
        raise HTTPException(403, "Onay veya ret işlemi için Onaylayıcı ya da Yönetici yetkisi gerekir")
    if action in {"review", "revise"} and actor.role not in {"editor", "yonetici"}:
        raise HTTPException(403, "İncelemeye alma veya düzeltme için Editör ya da Yönetici yetkisi gerekir")
    from app.workflow import db as workflow_db

    with workflow_db() as c:
        row = c.execute("SELECT payload FROM records WHERE id=?", (id,)).fetchone()
    if row:
        rec = json.loads(row[0])
        creator = str(rec.get("created_by") or "").strip().lower()
        if action in {"review", "revise"} and actor.role == "editor" and creator and creator != actor.username:
            raise HTTPException(403, "Editör yalnızca kendi oluşturduğu taslak üzerinde işlem yapabilir")
    try:
        return transition(id, action, item.get("note", ""), item.get("evidence"))
    except KeyError:
        raise HTTPException(404, "Kayıt veya işlem bulunamadı") from None
    except (ValueError, TypeError, AttributeError) as e:
        raise HTTPException(422, str(e)) from None


@app.get("/audit", dependencies=[Depends(_require_roles("yonetici", "onaylayici"))])
def history():
    return audit()


@app.post("/archive", dependencies=[Depends(_require_roles("yonetici"))])
def archive():
    try:
        return {"archived": export_archive()}
    except ImportError:
        raise HTTPException(503, "DuckDB kurulu değil") from None


@app.post("/drafts/{id}/analysis", dependencies=[Depends(_require_roles("editor", "onaylayici", "yonetici"))])
def analyze(id: str, item: dict):
    from app.policy import build
    from app.workflow import db

    with db() as c:
        row = c.execute("SELECT payload FROM records WHERE id=?", (id,)).fetchone()
    if not row:
        raise HTTPException(404, "Kayıt bulunamadı")
    try:
        return build(json.loads(row[0]), item.get("observations"), item.get("scenarios"))
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        raise HTTPException(422, str(e)) from None


# --- Salt okunur gerçek panel uç noktaları (Bölüm 2: 7 ekran) ---


@app.get("/api/panel/overview", dependencies=[Depends(auth)])
def panel_overview():
    return {**panel_backend.get_overview(), "cozum_hedefi": panel_besleme.cozum_hedefi(),
            "hafiza": panel_besleme.hafiza()}


@app.get("/api/panel/dunyadan", dependencies=[Depends(auth)])
def panel_dunyadan(
    q: str = Query(default="", max_length=160),
    region: str = Query(default="", max_length=80),
    country: str = Query(default="", max_length=80),
    category: str = Query(default="", max_length=80),
    verified_only: bool = Query(default=False),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return panel_backend.get_dunyadan(
        q=q,
        region=region,
        country=country,
        category=category,
        verified_only=verified_only,
        limit=limit,
        offset=offset,
    )


@app.get("/api/panel/sources", dependencies=[Depends(auth)])
def panel_sources(
    region: str = Query(default="", max_length=80),
    topic: str = Query(default="", max_length=80),
    kind: str = Query(default="", max_length=80),
    discovery_method: str = Query(default="", max_length=80),
    status: str = Query(default="", max_length=40),
    q: str = Query(default="", max_length=160),
    language: str = Query(default="", max_length=20),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return panel_backend.get_sources(
        region=region,
        topic=topic,
        kind=kind,
        discovery_method=discovery_method,
        status=status,
        q=q,
        language=language,
        limit=limit,
        offset=offset,
    )


@app.get("/api/panel/climate", dependencies=[Depends(auth)])
def panel_climate(
    q: str = Query(default="", max_length=160),
    region: str = Query(default="", max_length=80),
    metric: str = Query(default="", max_length=80),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return panel_backend.get_climate(q=q, region=region, metric=metric, limit=limit, offset=offset)


@app.get("/api/panel/markets", dependencies=[Depends(auth)])
def panel_markets(
    q: str = Query(default="", max_length=160),
    product: str = Query(default="", max_length=80),
    region: str = Query(default="", max_length=80),
    category: str = Query(default="", max_length=80),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return panel_backend.get_markets(
        q=q, product=product, region=region, category=category, limit=limit, offset=offset
    )


@app.get("/api/panel/research", dependencies=[Depends(auth)])
def panel_research(
    q: str = Query(default="", max_length=160),
    category: str = Query(default="", max_length=80),
    status: str = Query(default="", max_length=40),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return panel_backend.get_research(q=q, category=category, status=status, limit=limit, offset=offset)


@app.get("/api/panel/system-health", dependencies=[Depends(auth)])
def panel_system_health():
    return panel_backend.get_system_health()
