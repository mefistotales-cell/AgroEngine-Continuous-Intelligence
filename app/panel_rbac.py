"""AgroEngine Panel RBAC, 9 durumlu içerik iş akışı, onay kuyruğu ve değiştirilemez denetim kaydı.

Mevcut X-Admin-Token mekanizmasını korurken Yönetici, Editör ve Onaylayıcı rolleri için
sunucu taraflı oturum yönetimi, scrypt parola karması, görevler ayrılığı (separation of duties),
9 durumlu içerik durum makinesi, sürüm geçmişi ve SQLite tetikleyici korumalı denetim kaydı sağlar.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
from typing import Any
import uuid

V2_KATMAN = "Raporlama ve görselleştirme"

TSI_TZ = timezone(timedelta(hours=3))

VALID_ROLES = ("yonetici", "editor", "onaylayici")

ROLE_LABELS = {
    "yonetici": "Yönetici",
    "editor": "Editör",
    "onaylayici": "Onaylayıcı",
}

ROLE_PERMISSIONS: dict[str, tuple[str, ...]] = {
    "yonetici": (
        "users:manage",
        "roles:manage",
        "settings:manage",
        "content:view_all",
        "content:create",
        "content:edit",
        "content:submit",
        "content:return_any",
        "content:approve",
        "content:reject",
        "content:publish",
        "content:archive",
        "content:delete",
        "audit:view",
        "panel:view",
    ),
    "editor": (
        "content:view_all",
        "content:create",
        "content:edit_draft",
        "content:submit",
        "panel:view",
    ),
    "onaylayici": (
        "content:view_all",
        "approval_queue:view",
        "content:approve",
        "content:request_revision",
        "content:reject",
        "content:publish",
        "content:archive",
        "audit:view",
        "panel:view",
    ),
}

CONTENT_STATES = (
    "yeni_kayit",
    "taslak",
    "duzenleniyor",
    "onay_bekliyor",
    "duzeltme_istendi",
    "onaylandi",
    "yayimlandi",
    "reddedildi",
    "arsivlendi",
)

STATE_LABELS = {
    "yeni_kayit": "Yeni kayıt",
    "taslak": "Taslak",
    "duzenleniyor": "Düzenleniyor",
    "onay_bekliyor": "Onay bekliyor",
    "duzeltme_istendi": "Düzeltme istendi",
    "onaylandi": "Onaylandı",
    "yayimlandi": "Yayımlandı",
    "reddedildi": "Reddedildi",
    "arsivlendi": "Arşivlendi",
}

PANEL_SCREENS = (
    "overview",
    "dunyadan",
    "sources",
    "production_livestock",
    "diseases_early_warning",
    "climate",
    "markets",
    "research",
)

VERIFICATION_STATUSES = ("bekliyor", "dogrulandi", "uyari", "basarisiz")

EDITOR_EDITABLE_STATES = frozenset({"yeni_kayit", "taslak", "duzenleniyor", "duzeltme_istendi"})
LOCKED_APPROVED_STATES = frozenset({"onaylandi", "yayimlandi"})
SUBMITTABLE_STATES = frozenset({"yeni_kayit", "taslak", "duzenleniyor", "duzeltme_istendi"})
ARCHIVABLE_STATES = frozenset({"onaylandi", "yayimlandi", "reddedildi"})

DEFAULT_SESSION_TTL_SECONDS = 8 * 3600
SCRYPT_N = 16384
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32
MIN_PASSWORD_LEN = 8
MAX_PASSWORD_LEN = 128
MAX_PASSWORD_BYTES = 256
MIN_REASON_LEN = 3
LOGIN_RATE_WINDOW_SECONDS = 300
DEFAULT_LOGIN_MAX_FAILS_CLIENT = 10
DEFAULT_LOGIN_MAX_FAILS_ACCOUNT = 5
SESSION_PRUNE_RETENTION_DAYS = 7
MAX_ACTIVE_SESSIONS_PER_USER = 10


class RbacError(Exception):
    """HTTP durum kodlu alan hatası."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass(frozen=True)
class Actor:
    user_id: str
    username: str
    full_name: str
    role: str
    auth_type: str  # "session" | "admin_token"

    @property
    def permissions(self) -> tuple[str, ...]:
        return ROLE_PERMISSIONS.get(self.role, ())

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.user_id,
            "username": self.username,
            "full_name": self.full_name,
            "role": self.role,
            "role_label": ROLE_LABELS.get(self.role, self.role),
            "permissions": list(self.permissions),
            "auth_type": self.auth_type,
        }


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def _iso_utc(dt: datetime | None = None) -> str:
    return (dt or _now_utc()).astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _fmt_tsi(dt: datetime | None = None) -> str:
    return (dt or _now_utc()).astimezone(TSI_TZ).strftime("%Y-%m-%d %H:%M:%S TSİ")


def db_path() -> Path:
    return Path(os.getenv("PANEL_RBAC_DB", "data/panel_rbac.sqlite3"))


def hash_password(password: str) -> str:
    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LEN:
        raise RbacError(422, f"Parola en az {MIN_PASSWORD_LEN} karakter olmalıdır")
    pw_bytes = password.encode("utf-8")
    if len(password) > MAX_PASSWORD_LEN or len(pw_bytes) > MAX_PASSWORD_BYTES:
        raise RbacError(422, f"Parola en fazla {MAX_PASSWORD_LEN} karakter ({MAX_PASSWORD_BYTES} bayt) olabilir")
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if not isinstance(password, str) or not isinstance(stored_hash, str):
        return False
    pw_bytes = password.encode("utf-8")
    if len(password) > MAX_PASSWORD_LEN or len(pw_bytes) > MAX_PASSWORD_BYTES:
        return False
    parts = stored_hash.split("$")
    if len(parts) != 6 or parts[0] != "scrypt":
        return False
    try:
        n, r, p = int(parts[1]), int(parts[2]), int(parts[3])
        salt = bytes.fromhex(parts[4])
        expected = bytes.fromhex(parts[5])
    except ValueError:
        return False
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=n, r=r, p=p, dklen=len(expected))
    return hmac.compare_digest(dk, expected)


_DUMMY_HASH: str | None = None


def _dummy_hash() -> str:
    """Kayıtsız kullanıcı adında da scrypt çalışsın diye sahte özet (zamanlamayla kullanıcı adı yoklanamaz)."""
    global _DUMMY_HASH
    if _DUMMY_HASH is None:
        _DUMMY_HASH = hash_password(secrets.token_urlsafe(24))
    return _DUMMY_HASH


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


@contextmanager
def rbac_db():
    path = db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("PRAGMA journal_mode = WAL")
        _init_schema(con)
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def _init_schema(con: sqlite3.Connection) -> None:
    con.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('yonetici', 'editor', 'onaylayici')),
            password_hash TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            created_by TEXT NOT NULL DEFAULT 'system'
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token_hash TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            csrf_token TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            revoked_at TEXT,
            user_agent TEXT NOT NULL DEFAULT '',
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS login_attempts (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            client_key TEXT NOT NULL,
            username TEXT NOT NULL,
            attempted_at TEXT NOT NULL,
            success INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS system_settings (
            key TEXT PRIMARY KEY,
            value_json TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            updated_by TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS contents (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            country TEXT NOT NULL DEFAULT '',
            source_org TEXT NOT NULL DEFAULT '',
            source_url TEXT NOT NULL DEFAULT '',
            published_date TEXT NOT NULL DEFAULT '',
            ingested_at TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT '',
            screen TEXT NOT NULL DEFAULT 'overview',
            summary TEXT NOT NULL DEFAULT '',
            tr_cukurova_eval TEXT NOT NULL DEFAULT '',
            source_verification TEXT NOT NULL DEFAULT 'bekliyor',
            source_verification_note TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL CHECK (status IN (
                'yeni_kayit', 'taslak', 'duzenleniyor', 'onay_bekliyor',
                'duzeltme_istendi', 'onaylandi', 'yayimlandi', 'reddedildi', 'arsivlendi'
            )),
            created_by TEXT NOT NULL,
            editor_username TEXT NOT NULL,
            approver_username TEXT NOT NULL DEFAULT '',
            last_reason TEXT NOT NULL DEFAULT '',
            version INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS content_versions (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            content_id TEXT NOT NULL,
            version INTEGER NOT NULL,
            status TEXT NOT NULL,
            title TEXT NOT NULL,
            country TEXT NOT NULL,
            source_org TEXT NOT NULL,
            source_url TEXT NOT NULL,
            published_date TEXT NOT NULL,
            category TEXT NOT NULL,
            screen TEXT NOT NULL,
            summary TEXT NOT NULL,
            tr_cukurova_eval TEXT NOT NULL,
            source_verification TEXT NOT NULL,
            changed_by TEXT NOT NULL,
            changed_role TEXT NOT NULL,
            change_note TEXT NOT NULL DEFAULT '',
            changed_at TEXT NOT NULL,
            FOREIGN KEY (content_id) REFERENCES contents(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS audit_log (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id TEXT NOT NULL,
            actor_username TEXT NOT NULL,
            actor_role TEXT NOT NULL,
            action_type TEXT NOT NULL,
            content_id TEXT NOT NULL DEFAULT '',
            previous_state TEXT NOT NULL DEFAULT '',
            new_state TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            created_at_tsi TEXT NOT NULL,
            reason TEXT NOT NULL DEFAULT ''
        );

        CREATE TRIGGER IF NOT EXISTS trg_audit_no_update
        BEFORE UPDATE ON audit_log
        BEGIN
            SELECT RAISE(ABORT, 'Denetim kayıtları değiştirilemez');
        END;

        CREATE TRIGGER IF NOT EXISTS trg_audit_no_delete
        BEFORE DELETE ON audit_log
        BEGIN
            SELECT RAISE(ABORT, 'Denetim kayıtları silinemez');
        END;
        """
    )
    cols = {r[1] for r in con.execute("PRAGMA table_info(sessions)").fetchall()}
    if "csrf_token" not in cols:
        con.execute("ALTER TABLE sessions ADD COLUMN csrf_token TEXT NOT NULL DEFAULT ''")


def _record_audit(
    con: sqlite3.Connection,
    *,
    actor: Actor | None,
    action_type: str,
    content_id: str = "",
    previous_state: str = "",
    new_state: str = "",
    reason: str = "",
    actor_username_override: str = "",
    actor_role_override: str = "",
) -> None:
    now = _now_utc()
    con.execute(
        """
        INSERT INTO audit_log (
            actor_id, actor_username, actor_role, action_type,
            content_id, previous_state, new_state, created_at, created_at_tsi, reason
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            actor.user_id if actor else "anonymous",
            actor.username if actor else (actor_username_override or "anonymous"),
            actor.role if actor else (actor_role_override or "anonymous"),
            action_type,
            content_id,
            previous_state,
            new_state,
            _iso_utc(now),
            _fmt_tsi(now),
            reason.strip(),
        ),
    )


def _get_session_ttl(con: sqlite3.Connection) -> int:
    row = con.execute("SELECT value_json FROM system_settings WHERE key = 'session_ttl_seconds'").fetchone()
    if row:
        try:
            val = int(json.loads(row["value_json"]))
            if 300 <= val <= 86400 * 7:
                return val
        except (ValueError, TypeError):
            pass
    return DEFAULT_SESSION_TTL_SECONDS


def require_role(actor: Actor, allowed_roles: tuple[str, ...]) -> None:
    if actor.role not in allowed_roles:
        raise RbacError(403, f"Bu işlem için yetkiniz yok (rol: {ROLE_LABELS.get(actor.role, actor.role)})")


def _clean_username(username: str) -> str:
    cleaned = str(username or "").strip().lower()
    if len(cleaned) < 3 or len(cleaned) > 64 or any(c.isspace() for c in cleaned):
        raise RbacError(422, "Kullanıcı adı 3-64 karakter olmalı ve boşluk içermemelidir")
    return cleaned


def _validate_role(role: str) -> str:
    cleaned = str(role or "").strip().lower()
    if cleaned not in VALID_ROLES:
        raise RbacError(422, f"Geçersiz rol: {role}. Geçerli roller: {', '.join(VALID_ROLES)}")
    return cleaned


# --- Kullanıcı ve Oturum Yönetimi ---


def create_user(
    *,
    username: str,
    full_name: str,
    password: str,
    role: str,
    actor: Actor | None = None,
) -> dict[str, Any]:
    if actor is not None:
        require_role(actor, ("yonetici",))
    uname = _clean_username(username)
    fname = str(full_name or "").strip()
    if not fname:
        raise RbacError(422, "Ad soyad zorunludur")
    validated_role = _validate_role(role)
    pw_hash = hash_password(password)
    now = _iso_utc()
    uid = uuid.uuid4().hex
    with rbac_db() as con:
        exists = con.execute("SELECT 1 FROM users WHERE username = ?", (uname,)).fetchone()
        if exists:
            raise RbacError(409, f"Kullanıcı zaten mevcut: {uname}")
        con.execute(
            """
            INSERT INTO users (id, username, full_name, role, password_hash, is_active, created_at, updated_at, created_by)
            VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?)
            """,
            (uid, uname, fname, validated_role, pw_hash, now, now, actor.username if actor else "bootstrap"),
        )
        _record_audit(
            con,
            actor=actor,
            action_type="user_create",
            content_id=f"user:{uname}",
            previous_state="",
            new_state=validated_role,
            reason=f"Kullanıcı oluşturuldu ({fname})",
            actor_username_override="bootstrap",
            actor_role_override="yonetici",
        )
        row = con.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    return _user_public(row)


def list_users(actor: Actor) -> list[dict[str, Any]]:
    require_role(actor, ("yonetici",))
    with rbac_db() as con:
        rows = con.execute("SELECT * FROM users ORDER BY created_at ASC").fetchall()
    return [_user_public(r) for r in rows]


def _son_yonetici_korumasi(con: sqlite3.Connection, row: sqlite3.Row) -> None:
    """Etkin son yönetici rolünden düşürülemez ya da pasifleştirilemez: panel yöneticisiz kalmaz."""
    if row["role"] != "yonetici" or not row["is_active"]:
        return
    digerleri = con.execute(
        "SELECT count(*) FROM users WHERE role = 'yonetici' AND is_active = 1 AND id != ?", (row["id"],)
    ).fetchone()[0]
    if digerleri == 0:
        raise RbacError(409, "Son etkin yönetici rolünden düşürülemez veya pasifleştirilemez; önce başka bir yönetici ekleyin")


def update_user_role(actor: Actor, username: str, new_role: str, reason: str = "") -> dict[str, Any]:
    require_role(actor, ("yonetici",))
    uname = _clean_username(username)
    validated_role = _validate_role(new_role)
    now = _iso_utc()
    with rbac_db() as con:
        row = con.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
        if not row:
            raise RbacError(404, f"Kullanıcı bulunamadı: {uname}")
        old_role = row["role"]
        if validated_role != "yonetici":
            _son_yonetici_korumasi(con, row)
        con.execute("UPDATE users SET role = ?, updated_at = ? WHERE username = ?", (validated_role, now, uname))
        revoked = con.execute(
            "UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
            (now, row["id"]),
        ).rowcount
        base_reason = reason or f"Rol değişikliği: {old_role} -> {validated_role}"
        _record_audit(
            con,
            actor=actor,
            action_type="user_role_change",
            content_id=f"user:{uname}",
            previous_state=old_role,
            new_state=validated_role,
            reason=f"{base_reason} (iptal edilen aktif oturum: {revoked})",
        )
        updated = con.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
    return _user_public(updated)


def set_user_active(actor: Actor, username: str, is_active: bool, reason: str = "") -> dict[str, Any]:
    require_role(actor, ("yonetici",))
    uname = _clean_username(username)
    now = _iso_utc()
    with rbac_db() as con:
        row = con.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
        if not row:
            raise RbacError(404, f"Kullanıcı bulunamadı: {uname}")
        if not is_active:
            _son_yonetici_korumasi(con, row)
        old_state = "aktif" if row["is_active"] else "pasif"
        new_state = "aktif" if is_active else "pasif"
        con.execute(
            "UPDATE users SET is_active = ?, updated_at = ? WHERE username = ?",
            (1 if is_active else 0, now, uname),
        )
        if not is_active:
            con.execute(
                "UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
                (now, row["id"]),
            )
        _record_audit(
            con,
            actor=actor,
            action_type="user_status_change",
            content_id=f"user:{uname}",
            previous_state=old_state,
            new_state=new_state,
            reason=reason or f"Kullanıcı durumu: {old_state} -> {new_state}",
        )
        updated = con.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
    return _user_public(updated)


def _login_rate_limits() -> tuple[int, int, int]:
    try:
        max_client = max(1, int(os.getenv("PANEL_LOGIN_MAX_FAILS_CLIENT", str(DEFAULT_LOGIN_MAX_FAILS_CLIENT))))
    except ValueError:
        max_client = DEFAULT_LOGIN_MAX_FAILS_CLIENT
    try:
        max_account = max(1, int(os.getenv("PANEL_LOGIN_MAX_FAILS_ACCOUNT", str(DEFAULT_LOGIN_MAX_FAILS_ACCOUNT))))
    except ValueError:
        max_account = DEFAULT_LOGIN_MAX_FAILS_ACCOUNT
    try:
        window_s = max(10, int(os.getenv("PANEL_LOGIN_RATE_WINDOW_SECONDS", str(LOGIN_RATE_WINDOW_SECONDS))))
    except ValueError:
        window_s = LOGIN_RATE_WINDOW_SECONDS
    return max_client, max_account, window_s


def _prune_sessions_in_tx(
    con: sqlite3.Connection,
    *,
    now: datetime,
    retention_days: int = SESSION_PRUNE_RETENTION_DAYS,
    user_id: str | None = None,
    max_active_per_user: int = MAX_ACTIVE_SESSIONS_PER_USER,
) -> int:
    """Süresi dolmuş/iptal edilmiş eski oturum kayıtlarını kontrollü biçimde temizler (audit_log'a dokunmaz)."""
    cutoff = _iso_utc(now - timedelta(days=max(0, retention_days)))
    deleted = con.execute(
        """
        DELETE FROM sessions
        WHERE (revoked_at IS NOT NULL AND revoked_at < ?)
           OR (expires_at < ?)
        """,
        (cutoff, cutoff),
    ).rowcount
    if user_id:
        active_rows = con.execute(
            """
            SELECT token_hash FROM sessions
            WHERE user_id = ? AND revoked_at IS NULL AND expires_at > ?
            ORDER BY created_at DESC
            """,
            (user_id, _iso_utc(now)),
        ).fetchall()
        if len(active_rows) > max_active_per_user:
            overflow = [r["token_hash"] for r in active_rows[max_active_per_user:]]
            con.executemany(
                "UPDATE sessions SET revoked_at = ? WHERE token_hash = ?",
                [(_iso_utc(now), th) for th in overflow],
            )
    return deleted


def prune_expired_sessions(actor: Actor, *, retention_days: int = SESSION_PRUNE_RETENTION_DAYS) -> dict[str, int]:
    require_role(actor, ("yonetici",))
    now = _now_utc()
    with rbac_db() as con:
        removed = _prune_sessions_in_tx(con, now=now, retention_days=retention_days)
        _record_audit(
            con,
            actor=actor,
            action_type="sessions_prune",
            content_id="sessions",
            previous_state="",
            new_state=f"removed:{removed}",
            reason=f"Süresi dolmuş/iptal edilmiş oturumlar temizlendi (saklama: {retention_days} gün)",
        )
    return {"removed": removed}


def authenticate_and_create_session(
    username: str,
    password: str,
    *,
    user_agent: str = "",
    client_ip: str = "unknown",
    ttl_seconds: int | None = None,
) -> dict[str, Any]:
    uname = str(username or "").strip().lower()
    ckey = str(client_ip or "unknown").strip()[:80]
    now = _now_utc()
    now_iso = _iso_utc(now)
    max_client, max_account, window_s = _login_rate_limits()
    window_start = _iso_utc(now - timedelta(seconds=window_s))

    with rbac_db() as con:
        # Eski hız sınırlama kayıtlarını temizle
        con.execute("DELETE FROM login_attempts WHERE attempted_at < ?", (window_start,))
        client_fails = con.execute(
            "SELECT count(*) FROM login_attempts WHERE client_key = ? AND success = 0 AND attempted_at >= ?",
            (ckey, window_start),
        ).fetchone()[0]
        account_fails = (
            con.execute(
                "SELECT count(*) FROM login_attempts WHERE username = ? AND success = 0 AND attempted_at >= ?",
                (uname, window_start),
            ).fetchone()[0]
            if uname
            else 0
        )
        if client_fails >= max_client or account_fails >= max_account:
            _record_audit(
                con,
                actor=None,
                action_type="auth_login_throttled",
                content_id=f"user:{uname or 'unknown'}",
                previous_state="",
                new_state="throttled",
                reason=f"Hız sınırı aşıldı (istemci:{client_fails}/{max_client}, hesap:{account_fails}/{max_account})",
                actor_username_override=uname or "anonymous",
                actor_role_override="anonymous",
            )
            con.commit()
            raise RbacError(429, "Çok fazla başarısız giriş denemesi. Lütfen daha sonra tekrar deneyin.")

        row = con.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
        parola_dogru = verify_password(password, row["password_hash"] if row else _dummy_hash())
        if not row or not parola_dogru:
            con.execute(
                "INSERT INTO login_attempts (client_key, username, attempted_at, success) VALUES (?, ?, ?, 0)",
                (ckey, uname, now_iso),
            )
            _record_audit(
                con,
                actor=None,
                action_type="auth_login_failed",
                content_id=f"user:{uname}",
                previous_state="",
                new_state="denied",
                reason="Geçersiz kullanıcı adı veya parola",
                actor_username_override=uname or "anonymous",
                actor_role_override="anonymous",
            )
            con.commit()
            raise RbacError(401, "Geçersiz kullanıcı adı veya parola")
        if not row["is_active"]:
            con.execute(
                "INSERT INTO login_attempts (client_key, username, attempted_at, success) VALUES (?, ?, ?, 0)",
                (ckey, uname, now_iso),
            )
            _record_audit(
                con,
                actor=None,
                action_type="auth_login_blocked",
                content_id=f"user:{uname}",
                previous_state="pasif",
                new_state="denied",
                reason="Devre dışı kullanıcı giriş denemesi",
                actor_username_override=uname,
                actor_role_override=row["role"],
            )
            con.commit()
            raise RbacError(403, "Kullanıcı hesabı devre dışı bırakılmış")

        con.execute(
            "INSERT INTO login_attempts (client_key, username, attempted_at, success) VALUES (?, ?, ?, 1)",
            (ckey, uname, now_iso),
        )
        raw_token = secrets.token_urlsafe(32)
        csrf_token = secrets.token_urlsafe(32)
        tok_hash = _hash_token(raw_token)
        ttl = ttl_seconds if ttl_seconds is not None else _get_session_ttl(con)
        expires = now + timedelta(seconds=ttl)
        con.execute(
            """
            INSERT INTO sessions (token_hash, user_id, csrf_token, created_at, expires_at, revoked_at, user_agent)
            VALUES (?, ?, ?, ?, ?, NULL, ?)
            """,
            (tok_hash, row["id"], csrf_token, now_iso, _iso_utc(expires), user_agent[:200]),
        )
        _prune_sessions_in_tx(con, now=now, user_id=row["id"])
        actor = Actor(
            user_id=row["id"],
            username=row["username"],
            full_name=row["full_name"],
            role=row["role"],
            auth_type="session",
        )
        _record_audit(
            con,
            actor=actor,
            action_type="auth_login",
            content_id=f"user:{row['username']}",
            previous_state="",
            new_state="active_session",
            reason="Oturum açıldı",
        )
    return {
        "token": raw_token,
        "csrf_token": csrf_token,
        "expires_at": _iso_utc(expires),
        "user": actor.to_dict(),
    }


def resolve_session_details(raw_token: str) -> tuple[Actor, str] | None:
    if not raw_token or len(raw_token) < 20:
        return None
    tok_hash = _hash_token(raw_token)
    now_iso = _iso_utc()
    with rbac_db() as con:
        row = con.execute(
            """
            SELECT s.expires_at, s.revoked_at, s.csrf_token, u.id, u.username, u.full_name, u.role, u.is_active
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ?
            """,
            (tok_hash,),
        ).fetchone()
        if not row:
            return None
        if row["revoked_at"] is not None:
            return None
        if row["expires_at"] <= now_iso:
            return None
        if not row["is_active"]:
            return None
        actor = Actor(
            user_id=row["id"],
            username=row["username"],
            full_name=row["full_name"],
            role=row["role"],
            auth_type="session",
        )
        return actor, str(row["csrf_token"] or "")


def resolve_session_token(raw_token: str) -> Actor | None:
    resolved = resolve_session_details(raw_token)
    return resolved[0] if resolved else None


def revoke_session_token(raw_token: str, actor: Actor | None = None) -> bool:
    if not raw_token:
        return False
    tok_hash = _hash_token(raw_token)
    now = _iso_utc()
    with rbac_db() as con:
        cur = con.execute(
            "UPDATE sessions SET revoked_at = ? WHERE token_hash = ? AND revoked_at IS NULL",
            (now, tok_hash),
        )
        if cur.rowcount > 0:
            _record_audit(
                con,
                actor=actor,
                action_type="auth_logout",
                content_id=f"user:{actor.username}" if actor else "",
                previous_state="active_session",
                new_state="revoked",
                reason="Oturum kapatıldı",
            )
            return True
    return False


def get_system_settings(actor: Actor) -> dict[str, Any]:
    require_role(actor, ("yonetici",))
    defaults: dict[str, Any] = {
        "session_ttl_seconds": DEFAULT_SESSION_TTL_SECONDS,
        "require_source_verification_for_approval": False,
        "separation_of_duties_enforced": True,
    }
    with rbac_db() as con:
        for r in con.execute("SELECT key, value_json FROM system_settings").fetchall():
            try:
                defaults[r["key"]] = json.loads(r["value_json"])
            except json.JSONDecodeError:
                pass
    return defaults


def update_system_settings(actor: Actor, updates: dict[str, Any]) -> dict[str, Any]:
    require_role(actor, ("yonetici",))
    allowed_keys = {"session_ttl_seconds", "require_source_verification_for_approval"}
    now = _iso_utc()
    with rbac_db() as con:
        for k, v in updates.items():
            if k not in allowed_keys:
                raise RbacError(422, f"Değiştirilemeyen veya geçersiz ayar anahtarı: {k}")
            if k == "session_ttl_seconds":
                if not isinstance(v, int) or not (300 <= v <= 86400 * 7):
                    raise RbacError(422, "session_ttl_seconds 300 ile 604800 saniye arasında olmalıdır")
            if k == "require_source_verification_for_approval" and not isinstance(v, bool):
                raise RbacError(422, "require_source_verification_for_approval boolean olmalıdır")
            prev = con.execute("SELECT value_json FROM system_settings WHERE key = ?", (k,)).fetchone()
            con.execute(
                """
                INSERT INTO system_settings (key, value_json, updated_at, updated_by)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value_json=excluded.value_json, updated_at=excluded.updated_at, updated_by=excluded.updated_by
                """,
                (k, json.dumps(v), now, actor.username),
            )
            _record_audit(
                con,
                actor=actor,
                action_type="settings_update",
                content_id=f"setting:{k}",
                previous_state=prev["value_json"] if prev else "",
                new_state=json.dumps(v),
                reason=f"Sistem ayarı güncellendi: {k}",
            )
    return get_system_settings(actor)


def get_roles_matrix(actor: Actor) -> dict[str, Any]:
    require_role(actor, ("yonetici",))
    return {
        "roles": [
            {"role": r, "label": ROLE_LABELS[r], "permissions": list(ROLE_PERMISSIONS[r])}
            for r in VALID_ROLES
        ],
        "invariants": [
            "Editör kendi hazırladığı veya düzenlediği içeriği onaylayamaz.",
            "Onaylanmış veya yayımlanmış içerik editör tarafından doğrudan değiştirilemez.",
            "Reddedilen içerik yayımlanamaz.",
            "Düzeltme iadesi ve ret işlemlerinde gerekçe zorunludur.",
            "Denetim kayıtları yalnızca eklenebilir; değiştirilemez veya silinemez.",
        ],
    }


# --- 9 Durumlu İçerik İş Akışı ---


def _validate_screen(screen: str) -> str:
    s = str(screen or "overview").strip().lower()
    if s not in PANEL_SCREENS:
        raise RbacError(422, f"Geçersiz ekran: {screen}. Geçerli ekranlar: {', '.join(PANEL_SCREENS)}")
    return s


def _validate_verification(val: str) -> str:
    v = str(val or "bekliyor").strip().lower()
    if v not in VERIFICATION_STATUSES:
        raise RbacError(422, f"Geçersiz kaynak doğrulama durumu: {val}")
    return v


def _save_version(con: sqlite3.Connection, row: sqlite3.Row, actor: Actor, note: str) -> None:
    con.execute(
        """
        INSERT INTO content_versions (
            content_id, version, status, title, country, source_org, source_url,
            published_date, category, screen, summary, tr_cukurova_eval,
            source_verification, changed_by, changed_role, change_note, changed_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            row["id"],
            row["version"],
            row["status"],
            row["title"],
            row["country"],
            row["source_org"],
            row["source_url"],
            row["published_date"],
            row["category"],
            row["screen"],
            row["summary"],
            row["tr_cukurova_eval"],
            row["source_verification"],
            actor.username,
            actor.role,
            note.strip(),
            _iso_utc(),
        ),
    )


def _content_to_dict(
    con: sqlite3.Connection,
    row: sqlite3.Row,
    *,
    include_history: bool = False,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "id": row["id"],
        "title": row["title"],
        "country": row["country"],
        "source_org": row["source_org"],
        "source_url": row["source_url"],
        "published_date": row["published_date"],
        "ingested_at": row["ingested_at"],
        "category": row["category"],
        "screen": row["screen"],
        "summary": row["summary"],
        "tr_cukurova_eval": row["tr_cukurova_eval"],
        "source_verification": row["source_verification"],
        "source_verification_note": row["source_verification_note"],
        "status": row["status"],
        "status_label": STATE_LABELS.get(row["status"], row["status"]),
        "created_by": row["created_by"],
        "editor": row["editor_username"],
        "approver": row["approver_username"],
        "last_reason": row["last_reason"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }
    if include_history:
        versions = [
            dict(v)
            for v in con.execute(
                "SELECT * FROM content_versions WHERE content_id = ? ORDER BY version DESC, seq DESC",
                (row["id"],),
            ).fetchall()
        ]
        item["versions"] = versions
        item["previous_version"] = versions[1] if len(versions) > 1 else None
        item["audit_trail"] = [
            dict(a)
            for a in con.execute(
                "SELECT * FROM audit_log WHERE content_id = ? ORDER BY seq DESC LIMIT 100",
                (row["id"],),
            ).fetchall()
        ]
    return item


def create_content(actor: Actor, payload: dict[str, Any]) -> dict[str, Any]:
    require_role(actor, ("editor", "yonetici"))
    title = str(payload.get("title") or "").strip()
    if not title:
        raise RbacError(422, "Başlık zorunludur")
    initial_status = str(payload.get("status") or "taslak").strip().lower()
    if initial_status not in ("yeni_kayit", "taslak"):
        raise RbacError(422, "Yeni içerik yalnızca 'yeni_kayit' veya 'taslak' durumunda oluşturulabilir")
    screen = _validate_screen(payload.get("screen", "overview"))
    verification = _validate_verification(payload.get("source_verification", "bekliyor"))
    now = _iso_utc()
    cid = str(payload.get("id") or f"cnt_{uuid.uuid4().hex[:12]}")
    ingested_at = str(payload.get("ingested_at") or now).strip()

    with rbac_db() as con:
        # İstemci kimlik verebilir; çakışma 500 değil 409 döner (yerel canlı test, 21 Aralık 2026).
        if con.execute("SELECT 1 FROM contents WHERE id = ?", (cid,)).fetchone():
            raise RbacError(409, f"İçerik kimliği zaten kullanılıyor: {cid}")
        con.execute(
            """
            INSERT INTO contents (
                id, title, country, source_org, source_url, published_date, ingested_at,
                category, screen, summary, tr_cukurova_eval, source_verification,
                source_verification_note, status, created_by, editor_username,
                approver_username, last_reason, version, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '', '', 1, ?, ?)
            """,
            (
                cid,
                title,
                str(payload.get("country") or "").strip(),
                str(payload.get("source_org") or "").strip(),
                str(payload.get("source_url") or "").strip(),
                str(payload.get("published_date") or "").strip(),
                ingested_at,
                str(payload.get("category") or "").strip(),
                screen,
                str(payload.get("summary") or "").strip(),
                str(payload.get("tr_cukurova_eval") or "").strip(),
                verification,
                str(payload.get("source_verification_note") or "").strip(),
                initial_status,
                actor.username,
                actor.username,
                now,
                now,
            ),
        )
        row = con.execute("SELECT * FROM contents WHERE id = ?", (cid,)).fetchone()
        _save_version(con, row, actor, str(payload.get("note") or "İlk taslak oluşturuldu"))
        _record_audit(
            con,
            actor=actor,
            action_type="content_create",
            content_id=cid,
            previous_state="",
            new_state=initial_status,
            reason=str(payload.get("note") or "İçerik oluşturuldu"),
        )
        return _content_to_dict(con, row, include_history=True)


def update_content(actor: Actor, content_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    require_role(actor, ("editor", "yonetici"))
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        cur_status = row["status"]
        if cur_status in LOCKED_APPROVED_STATES:
            raise RbacError(
                403,
                "Onaylanmış veya yayımlanmış içerik doğrudan değiştirilemez; önce yönetici tarafından düzeltmeye iade edilmelidir",
            )
        if cur_status not in EDITOR_EDITABLE_STATES:
            raise RbacError(
                409,
                f"'{STATE_LABELS.get(cur_status, cur_status)}' durumundaki içerik düzenlenemez",
            )
        if actor.role == "editor" and row["created_by"] != actor.username:
            raise RbacError(403, "Editör yalnızca kendi oluşturduğu taslakları düzenleyebilir")

        title = str(payload.get("title", row["title"]) or "").strip()
        if not title:
            raise RbacError(422, "Başlık boş bırakılamaz")
        screen = _validate_screen(payload.get("screen", row["screen"]))
        verification = _validate_verification(payload.get("source_verification", row["source_verification"]))
        new_status = "duzenleniyor"
        new_version = int(row["version"]) + 1
        now = _iso_utc()

        con.execute(
            """
            UPDATE contents SET
                title = ?, country = ?, source_org = ?, source_url = ?, published_date = ?,
                category = ?, screen = ?, summary = ?, tr_cukurova_eval = ?,
                source_verification = ?, source_verification_note = ?,
                status = ?, editor_username = ?, version = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                title,
                str(payload.get("country", row["country"]) or "").strip(),
                str(payload.get("source_org", row["source_org"]) or "").strip(),
                str(payload.get("source_url", row["source_url"]) or "").strip(),
                str(payload.get("published_date", row["published_date"]) or "").strip(),
                str(payload.get("category", row["category"]) or "").strip(),
                screen,
                str(payload.get("summary", row["summary"]) or "").strip(),
                str(payload.get("tr_cukurova_eval", row["tr_cukurova_eval"]) or "").strip(),
                verification,
                str(payload.get("source_verification_note", row["source_verification_note"]) or "").strip(),
                new_status,
                actor.username,
                new_version,
                now,
                content_id,
            ),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        base_note = str(payload.get("note") or "İçerik düzenlendi")
        if actor.role == "yonetici" and row["created_by"] != actor.username:
            note = f"{base_note} [Yönetici müdahalesi; taslak sahibi: {row['created_by']}]"
        else:
            note = base_note
        _save_version(con, updated, actor, note)
        _record_audit(
            con,
            actor=actor,
            action_type="content_edit",
            content_id=content_id,
            previous_state=cur_status,
            new_state=new_status,
            reason=note,
        )
        return _content_to_dict(con, updated, include_history=True)


def submit_for_approval(actor: Actor, content_id: str, note: str = "") -> dict[str, Any]:
    require_role(actor, ("editor", "yonetici"))
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        cur_status = row["status"]
        if cur_status not in SUBMITTABLE_STATES:
            raise RbacError(409, f"'{STATE_LABELS.get(cur_status, cur_status)}' durumundaki içerik onaya gönderilemez")
        if actor.role == "editor" and row["created_by"] != actor.username:
            raise RbacError(403, "Editör yalnızca kendi oluşturduğu taslakları onaya gönderebilir")
        now = _iso_utc()
        con.execute(
            "UPDATE contents SET status = 'onay_bekliyor', last_reason = ?, updated_at = ? WHERE id = ?",
            (note.strip(), now, content_id),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        _record_audit(
            con,
            actor=actor,
            action_type="content_submit_for_approval",
            content_id=content_id,
            previous_state=cur_status,
            new_state="onay_bekliyor",
            reason=note or "Onaya gönderildi",
        )
        return _content_to_dict(con, updated, include_history=True)


def _enforce_separation_of_duties(actor: Actor, row: sqlite3.Row, action_label: str) -> None:
    if actor.username in {row["created_by"], row["editor_username"]}:
        raise RbacError(
            403,
            f"Görevler ayrılığı ihlali: kendi hazırladığınız veya düzenlediğiniz içeriği {action_label} yetkiniz yok",
        )


def approve_content(
    actor: Actor,
    content_id: str,
    note: str = "",
    source_verification: str | None = None,
) -> dict[str, Any]:
    require_role(actor, ("onaylayici", "yonetici"))
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        _enforce_separation_of_duties(actor, row, "onaylama")
        cur_status = row["status"]
        if cur_status != "onay_bekliyor":
            raise RbacError(409, f"Yalnızca 'Onay bekliyor' durumundaki içerik onaylanabilir (mevcut: {cur_status})")

        verification = _validate_verification(source_verification) if source_verification else row["source_verification"]
        ayar = con.execute(
            "SELECT value_json FROM system_settings WHERE key = 'require_source_verification_for_approval'"
        ).fetchone()
        if ayar and json.loads(ayar["value_json"]) is True and verification != "dogrulandi":
            raise RbacError(409, "Onay için kaynak doğrulaması zorunlu: doğrulama sonucu 'dogrulandi' olmalı")
        now = _iso_utc()
        con.execute(
            """
            UPDATE contents SET
                status = 'onaylandi',
                approver_username = ?,
                source_verification = ?,
                last_reason = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (actor.username, verification, note.strip(), now, content_id),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        _record_audit(
            con,
            actor=actor,
            action_type="content_approve",
            content_id=content_id,
            previous_state=cur_status,
            new_state="onaylandi",
            reason=note or "İçerik onaylandı",
        )
        return _content_to_dict(con, updated, include_history=True)


def request_revision(actor: Actor, content_id: str, reason: str) -> dict[str, Any]:
    require_role(actor, ("onaylayici", "yonetici"))
    cleaned_reason = str(reason or "").strip()
    if len(cleaned_reason) < MIN_REASON_LEN:
        raise RbacError(422, "Düzeltme iadesi için en az 3 karakterlik gerekçe zorunludur")

    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        cur_status = row["status"]
        allowed_from = (
            {"onay_bekliyor", "onaylandi", "yayimlandi", "reddedildi"}
            if actor.role == "yonetici"
            else {"onay_bekliyor"}
        )
        if cur_status not in allowed_from:
            raise RbacError(409, f"'{STATE_LABELS.get(cur_status, cur_status)}' durumundaki içerik düzeltmeye iade edilemez")
        if actor.role == "onaylayici":
            _enforce_separation_of_duties(actor, row, "düzeltmeye iade etme")
        now = _iso_utc()
        con.execute(
            """
            UPDATE contents SET
                status = 'duzeltme_istendi',
                approver_username = ?,
                last_reason = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (actor.username, cleaned_reason, now, content_id),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        _record_audit(
            con,
            actor=actor,
            action_type="content_request_revision",
            content_id=content_id,
            previous_state=cur_status,
            new_state="duzeltme_istendi",
            reason=cleaned_reason,
        )
        return _content_to_dict(con, updated, include_history=True)


def reject_content(actor: Actor, content_id: str, reason: str) -> dict[str, Any]:
    require_role(actor, ("onaylayici", "yonetici"))
    cleaned_reason = str(reason or "").strip()
    if len(cleaned_reason) < MIN_REASON_LEN:
        raise RbacError(422, "Ret işlemi için en az 3 karakterlik gerekçe zorunludur")

    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        cur_status = row["status"]
        if cur_status != "onay_bekliyor":
            raise RbacError(409, f"Yalnızca 'Onay bekliyor' durumundaki içerik reddedilebilir (mevcut: {cur_status})")
        if actor.role == "onaylayici":
            _enforce_separation_of_duties(actor, row, "reddetme")
        now = _iso_utc()
        con.execute(
            """
            UPDATE contents SET
                status = 'reddedildi',
                approver_username = ?,
                last_reason = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (actor.username, cleaned_reason, now, content_id),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        _record_audit(
            con,
            actor=actor,
            action_type="content_reject",
            content_id=content_id,
            previous_state=cur_status,
            new_state="reddedildi",
            reason=cleaned_reason,
        )
        return _content_to_dict(con, updated, include_history=True)


def publish_content(actor: Actor, content_id: str, note: str = "") -> dict[str, Any]:
    require_role(actor, ("onaylayici", "yonetici"))
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        cur_status = row["status"]
        if cur_status == "reddedildi":
            raise RbacError(409, "Reddedilen içerik yayımlanamaz")
        if cur_status != "onaylandi":
            raise RbacError(409, f"Yalnızca onaylanmış içerikler yayımlanabilir (mevcut: {cur_status})")
        if actor.role == "onaylayici":
            _enforce_separation_of_duties(actor, row, "yayımlama")
        now = _iso_utc()
        con.execute(
            "UPDATE contents SET status = 'yayimlandi', last_reason = ?, updated_at = ? WHERE id = ?",
            (note.strip(), now, content_id),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        _record_audit(
            con,
            actor=actor,
            action_type="content_publish",
            content_id=content_id,
            previous_state=cur_status,
            new_state="yayimlandi",
            reason=note or "İçerik yayımlandı",
        )
        return _content_to_dict(con, updated, include_history=True)


def archive_content(actor: Actor, content_id: str, note: str = "") -> dict[str, Any]:
    require_role(actor, ("onaylayici", "yonetici"))
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        cur_status = row["status"]
        if cur_status not in ARCHIVABLE_STATES:
            raise RbacError(409, f"'{STATE_LABELS.get(cur_status, cur_status)}' durumundaki içerik arşivlenemez")
        now = _iso_utc()
        con.execute(
            "UPDATE contents SET status = 'arsivlendi', last_reason = ?, updated_at = ? WHERE id = ?",
            (note.strip(), now, content_id),
        )
        updated = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        _record_audit(
            con,
            actor=actor,
            action_type="content_archive",
            content_id=content_id,
            previous_state=cur_status,
            new_state="arsivlendi",
            reason=note or "İçerik arşivlendi",
        )
        return _content_to_dict(con, updated, include_history=True)


def delete_content(actor: Actor, content_id: str, reason: str = "") -> dict[str, Any]:
    require_role(actor, ("yonetici",))
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        prev_status = row["status"]
        con.execute("DELETE FROM contents WHERE id = ?", (content_id,))
        _record_audit(
            con,
            actor=actor,
            action_type="content_delete",
            content_id=content_id,
            previous_state=prev_status,
            new_state="deleted",
            reason=reason or "Yönetici tarafından silindi",
        )
    return {"deleted": True, "id": content_id}


def list_contents(
    actor: Actor,
    *,
    status: str = "",
    screen: str = "",
    category: str = "",
    editor: str = "",
    q: str = "",
    include_history: bool = False,
) -> list[dict[str, Any]]:
    require_role(actor, VALID_ROLES)
    clauses: list[str] = []
    params: list[Any] = []
    if status:
        clauses.append("status = ?")
        params.append(status.strip().lower())
    if screen:
        clauses.append("screen = ?")
        params.append(screen.strip().lower())
    if category:
        clauses.append("LOWER(category) LIKE ?")
        params.append(f"%{category.strip().lower()}%")
    if editor:
        clauses.append("editor_username = ?")
        params.append(editor.strip().lower())
    if q:
        like = f"%{q.strip().lower()}%"
        clauses.append("(LOWER(title) LIKE ? OR LOWER(summary) LIKE ? OR LOWER(source_org) LIKE ? OR LOWER(country) LIKE ?)")
        params.extend([like, like, like, like])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with rbac_db() as con:
        rows = con.execute(f"SELECT * FROM contents {where} ORDER BY updated_at DESC LIMIT 200", params).fetchall()
        return [_content_to_dict(con, r, include_history=include_history) for r in rows]


def get_content(actor: Actor, content_id: str) -> dict[str, Any]:
    require_role(actor, VALID_ROLES)
    with rbac_db() as con:
        row = con.execute("SELECT * FROM contents WHERE id = ?", (content_id,)).fetchone()
        if not row:
            raise RbacError(404, "İçerik bulunamadı")
        return _content_to_dict(con, row, include_history=True)


def get_approval_queue(actor: Actor) -> list[dict[str, Any]]:
    require_role(actor, ("onaylayici", "yonetici"))
    with rbac_db() as con:
        rows = con.execute(
            "SELECT * FROM contents WHERE status IN ('onay_bekliyor', 'onaylandi', 'duzeltme_istendi', 'reddedildi') ORDER BY CASE status WHEN 'onay_bekliyor' THEN 0 WHEN 'onaylandi' THEN 1 WHEN 'duzeltme_istendi' THEN 2 ELSE 3 END, updated_at DESC"
        ).fetchall()
        return [_content_to_dict(con, r, include_history=True) for r in rows]


def list_audit_log(actor: Actor, *, content_id: str = "", limit: int = 200) -> list[dict[str, Any]]:
    require_role(actor, ("yonetici", "onaylayici"))
    safe_limit = max(1, min(int(limit), 500))
    with rbac_db() as con:
        if content_id:
            rows = con.execute(
                "SELECT * FROM audit_log WHERE content_id = ? ORDER BY seq DESC LIMIT ?",
                (content_id.strip(), safe_limit),
            ).fetchall()
        else:
            rows = con.execute("SELECT * FROM audit_log ORDER BY seq DESC LIMIT ?", (safe_limit,)).fetchall()
    return [dict(r) for r in rows]


def get_screen_workflow_summary(actor: Actor) -> dict[str, Any]:
    require_role(actor, VALID_ROLES)
    by_screen: dict[str, dict[str, Any]] = {
        s: {"counts": {st: 0 for st in CONTENT_STATES}, "items": []} for s in PANEL_SCREENS
    }
    with rbac_db() as con:
        rows = con.execute("SELECT * FROM contents ORDER BY updated_at DESC LIMIT 300").fetchall()
        for r in rows:
            scr = r["screen"] if r["screen"] in by_screen else "overview"
            by_screen[scr]["counts"][r["status"]] += 1
            if len(by_screen[scr]["items"]) < 10:
                by_screen[scr]["items"].append(
                    {
                        "id": r["id"],
                        "title": r["title"],
                        "status": r["status"],
                        "status_label": STATE_LABELS.get(r["status"], r["status"]),
                        "editor": r["editor_username"],
                        "category": r["category"],
                        "country": r["country"],
                        "updated_at": r["updated_at"],
                    }
                )
    return {"screens": by_screen, "state_labels": STATE_LABELS}


def _user_public(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role": row["role"],
        "role_label": ROLE_LABELS.get(row["role"], row["role"]),
        "is_active": bool(row["is_active"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "created_by": row["created_by"],
    }


# --- İlk yönetici kurulumu (yalnız sunucuda, etkileşimli) ---


def ilk_yonetici_olustur(*, username: str, full_name: str, password: str) -> dict[str, Any]:
    """Panelde etkin yönetici yokken ilk yöneticiyi kurar; varsa reddeder (sonrası panelden yapılır).

    Denetim ve ekleme aynı işlemdedir: iki eşzamanlı kurulumdan yalnız biri geçer.
    """
    uname = _clean_username(username)
    fname = str(full_name or "").strip()
    if not fname:
        raise RbacError(422, "Ad soyad zorunludur")
    pw_hash = hash_password(password)
    now = _iso_utc()
    uid = uuid.uuid4().hex
    with rbac_db() as con:
        con.execute("BEGIN IMMEDIATE")
        if con.execute("SELECT 1 FROM users WHERE role = 'yonetici' AND is_active = 1").fetchone():
            raise RbacError(409, "Etkin bir yönetici zaten var; yeni yöneticiyi panelden ekleyin")
        if con.execute("SELECT 1 FROM users WHERE username = ?", (uname,)).fetchone():
            raise RbacError(409, f"Kullanıcı zaten mevcut: {uname}")
        con.execute(
            """
            INSERT INTO users (id, username, full_name, role, password_hash, is_active, created_at, updated_at, created_by)
            VALUES (?, ?, ?, 'yonetici', ?, 1, ?, ?, 'bootstrap')
            """,
            (uid, uname, fname, pw_hash, now, now),
        )
        _record_audit(
            con,
            actor=None,
            action_type="user_create",
            content_id=f"user:{uname}",
            new_state="yonetici",
            reason=f"İlk yönetici kuruldu ({fname}); sunucuda etkileşimli komut",
            actor_username_override="bootstrap",
            actor_role_override="yonetici",
        )
        row = con.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    return _user_public(row)


def cf_access_yonetici_actor(*, username: str, full_name: str, email: str) -> Actor:
    """Doğrulanmış Cloudflare Access yönetici kimliğini panel yöneticisine bağlar.

    Etkin yönetici yoksa ilk yöneticiyi kurar (BEGIN IMMEDIATE, kullanılamaz rastgele parola karması,
    denetim kaydı 'cf_access_bootstrap'). Etkin yönetici varsa yalnız yapılandırılmış kullanıcı adı
    etkin bir yöneticiyse o kullanıcı döner; rol yükseltilmez, pasif hesap açılmaz.
    Çağıran, JWT'yi önceden kriptografik olarak doğrulamış olmalıdır.
    """
    uname = _clean_username(username)
    fname = str(full_name or "").strip() or uname
    mail = str(email or "").strip().lower()
    with rbac_db() as con:
        con.execute("BEGIN IMMEDIATE")
        etkin = con.execute("SELECT count(*) FROM users WHERE role = 'yonetici' AND is_active = 1").fetchone()[0]
        row = con.execute("SELECT * FROM users WHERE username = ?", (uname,)).fetchone()
        if etkin == 0:
            if row is not None:
                raise RbacError(403, "Cloudflare Access yöneticisi panelde eşleşen etkin yönetici bulamadı")
            now = _iso_utc()
            uid = uuid.uuid4().hex
            # Parolayla giriş yapılamaz: kimsenin bilmediği rastgele parola karmalanır.
            pw_hash = hash_password(secrets.token_urlsafe(48))
            con.execute(
                """
                INSERT INTO users (id, username, full_name, role, password_hash, is_active, created_at, updated_at, created_by)
                VALUES (?, ?, ?, 'yonetici', ?, 1, ?, ?, 'cf_access_bootstrap')
                """,
                (uid, uname, fname, pw_hash, now, now),
            )
            _record_audit(
                con,
                actor=None,
                action_type="cf_access_bootstrap",
                content_id=f"user:{uname}",
                new_state="yonetici",
                reason=f"İlk yönetici doğrulanmış Cloudflare Access kimliğiyle kuruldu ({fname}; {mail}); parolasız hesap",
                actor_username_override="cf_access",
                actor_role_override="yonetici",
            )
            row = con.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
        elif row is None or row["role"] != "yonetici" or not row["is_active"]:
            raise RbacError(403, "Cloudflare Access yöneticisi panelde eşleşen etkin yönetici bulamadı")
        return Actor(
            user_id=row["id"],
            username=row["username"],
            full_name=row["full_name"],
            role="yonetici",
            auth_type="cf_access",
        )


def _cli(argv: list[str] | None = None) -> int:
    import argparse
    import getpass
    import sys

    ap = argparse.ArgumentParser(prog="python -m app.panel_rbac")
    alt = ap.add_subparsers(dest="komut", required=True)
    ilk = alt.add_parser("ilk-yonetici", help="Etkin yönetici yokken ilk yöneticiyi kurar (parola sorulur)")
    ilk.add_argument("--kullanici", required=True)
    ilk.add_argument("--ad-soyad", required=True)
    a = ap.parse_args(argv)
    if a.komut == "ilk-yonetici":
        # Parola argüman ya da ortam değişkeni olarak alınmaz: kabuk geçmişine ve süreç listesine düşmez.
        if not sys.stdin.isatty():
            print("HATA: parola yalnız etkileşimli terminalden alınır", file=sys.stderr)
            return 2
        p1 = getpass.getpass("Parola: ")
        p2 = getpass.getpass("Parola (tekrar): ")
        if p1 != p2:
            print("HATA: parolalar eşleşmiyor", file=sys.stderr)
            return 1
        try:
            u = ilk_yonetici_olustur(username=a.kullanici, full_name=a.ad_soyad, password=p1)
        except RbacError as e:
            print(f"HATA: {e.message}", file=sys.stderr)
            return 1
        print(f"İlk yönetici kuruldu: {u['username']} ({db_path()})")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(_cli())
