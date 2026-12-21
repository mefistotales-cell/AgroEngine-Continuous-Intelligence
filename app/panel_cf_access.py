"""Cloudflare Access parolasız yönetici girişi (isteğe bağlı, PANEL_CF_ACCESS_ENABLED=1).

Tarayıcı ya da yetkili servis (Service Token) Cloudflare Access'ten geçince istek tünel
üzerinden panele gelir ve Cloudflare 'Cf-Access-Jwt-Assertion' başlığını ekler. Bu modül o
JWT'yi kriptografik olarak doğrular: RS256 imzası takım alan adının JWKS anahtarlarıyla
(https://<takım>/cdn-cgi/access/certs) denetlenir; aud, iss, exp/nbf ve email (veya isteğe
bağlı PANEL_CF_ACCESS_SERVICE_CLIENT_ID tanımlıysa email içermeyen Service Token JWT'sinde
common_name) denetlenir. 'Cf-Access-Authenticated-User-Email' ya da 'CF-Access-Client-Id'
başlıkları tek başına hiçbir zaman kimlik sayılmaz.

Yalnız standart kütüphane kullanılır (base64, hashlib, hmac, json, urllib); yeni bağımlılık yok.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
import hashlib
import hmac
import json
import os
import re
import threading
import time
from typing import Any, Callable
import urllib.request

ASSERTION_HEADER = "cf-access-jwt-assertion"
V2_KATMAN = "Raporlama ve görselleştirme"

DEFAULT_ADMIN_USERNAME = "zeynep"
DEFAULT_ADMIN_NAME = "Zeynep"

JWKS_TTL_SECONDS = 3600
JWKS_MIN_REFRESH_SECONDS = 30  # bilinmeyen kid için en fazla 30 sn'de bir yeniden çekilir (anahtar döngüsü)
JWKS_FAIL_BACKOFF_SECONDS = 10
JWKS_TIMEOUT_SECONDS = 5
JWKS_MAX_BYTES = 256 * 1024
CLOCK_LEEWAY_SECONDS = 60
MAX_TOKEN_LENGTH = 8192
MIN_RSA_BITS = 2048
MAX_RSA_BITS = 8192

_TEAM_DOMAIN_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.cloudflareaccess\.com$")
_AUD_RE = re.compile(r"^[A-Za-z0-9_-]{8,256}$")
_EMAIL_RE = re.compile(r"^[a-z0-9._%+'-]{1,64}@[a-z0-9.-]{1,190}\.[a-z]{2,}$")
_USERNAME_RE = re.compile(r"^[^\s]{3,64}$")
_SERVICE_CLIENT_ID_RE = re.compile(r"^[a-f0-9]{32}\.access$")

# RSASSA-PKCS1-v1_5 DigestInfo öneki (SHA-256), RFC 8017
_SHA256_DIGEST_INFO_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


class CfAccessError(Exception):
    """Doğrulama başarısız; istek Access kimliğiyle kabul edilmez."""


@dataclass(frozen=True)
class CfAccessConfig:
    team_domain: str
    aud: str
    admin_email: str
    admin_username: str
    admin_name: str
    service_client_id: str = ""

    @property
    def issuer(self) -> str:
        return f"https://{self.team_domain}"

    @property
    def jwks_url(self) -> str:
        return f"https://{self.team_domain}/cdn-cgi/access/certs"


def _truthy(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes"}


def load_config() -> CfAccessConfig | None:
    """Özellik kapalıysa ya da ayarlar eksik/geçersizse None (Access ile giriş yapılmaz)."""
    if not _truthy(os.getenv("PANEL_CF_ACCESS_ENABLED", "")):
        return None
    team = os.getenv("PANEL_CF_ACCESS_TEAM_DOMAIN", "").strip().lower()
    team = team.removeprefix("https://").rstrip("/")
    aud = os.getenv("PANEL_CF_ACCESS_AUD", "").strip()
    email = os.getenv("PANEL_CF_ACCESS_ADMIN_EMAIL", "").strip().lower()
    username = os.getenv("PANEL_CF_ACCESS_ADMIN_USERNAME", "").strip().lower() or DEFAULT_ADMIN_USERNAME
    name = os.getenv("PANEL_CF_ACCESS_ADMIN_NAME", "").strip() or DEFAULT_ADMIN_NAME
    service_client_id = os.getenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", "").strip().lower()
    if not _TEAM_DOMAIN_RE.fullmatch(team):
        return None
    if not _AUD_RE.fullmatch(aud):
        return None
    if not _EMAIL_RE.fullmatch(email):
        return None
    if not _USERNAME_RE.fullmatch(username) or len(name) > 120:
        return None
    if service_client_id and not _SERVICE_CLIENT_ID_RE.fullmatch(service_client_id):
        service_client_id = ""  # geçersiz isteğe bağlı değer yalnız Service Token yolunu kapatır
    return CfAccessConfig(team, aud, email, username, name, service_client_id)


def _b64url_decode(segment: str) -> bytes:
    if not segment or not re.fullmatch(r"[A-Za-z0-9_-]+", segment):
        raise CfAccessError("geçersiz base64url")
    try:
        return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))
    except (binascii.Error, ValueError):
        raise CfAccessError("geçersiz base64url") from None


def _json_object(raw: bytes) -> dict[str, Any]:
    try:
        obj = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        raise CfAccessError("geçersiz JSON") from None
    if not isinstance(obj, dict):
        raise CfAccessError("JSON nesnesi bekleniyordu")
    return obj


def _b64url_uint(value: Any) -> int:
    if not isinstance(value, str):
        raise CfAccessError("JWK alanı eksik")
    return int.from_bytes(_b64url_decode(value), "big")


def rs256_verify(signing_input: bytes, signature: bytes, n: int, e: int) -> bool:
    """RSASSA-PKCS1-v1_5 / SHA-256 doğrulaması (RFC 8017 §8.2.2), sıkı dolgu denetimiyle."""
    k = (n.bit_length() + 7) // 8
    if not (MIN_RSA_BITS <= n.bit_length() <= MAX_RSA_BITS) or e < 3 or e % 2 == 0:
        return False
    if len(signature) != k:
        return False
    s = int.from_bytes(signature, "big")
    if s >= n:
        return False
    em = pow(s, e, n).to_bytes(k, "big")
    digest_info = _SHA256_DIGEST_INFO_PREFIX + hashlib.sha256(signing_input).digest()
    ps_len = k - len(digest_info) - 3
    if ps_len < 8:
        return False
    expected = b"\x00\x01" + b"\xff" * ps_len + b"\x00" + digest_info
    return hmac.compare_digest(em, expected)


def _fetch_jwks(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "agroengine-panel"})
    with urllib.request.urlopen(req, timeout=JWKS_TIMEOUT_SECONDS) as resp:  # noqa: S310 - URL yalnız doğrulanmış takım alan adından kurulur
        if getattr(resp, "status", 200) != 200:
            raise CfAccessError("JWKS alınamadı")
        raw = resp.read(JWKS_MAX_BYTES + 1)
    if len(raw) > JWKS_MAX_BYTES:
        raise CfAccessError("JWKS çok büyük")
    return _json_object(raw)


class JwksCache:
    """Takım alan adı başına bellekte JWKS önbelleği (TTL + kid bulunamazsa sınırlı yenileme)."""

    def __init__(self, fetcher: Callable[[str], dict[str, Any]] | None = None, clock: Callable[[], float] = time.monotonic):
        self._fetcher = fetcher
        self._clock = clock
        self._lock = threading.Lock()
        self._url = ""
        self._keys: dict[str, tuple[int, int]] = {}
        self._fetched_at = float("-inf")
        self._last_attempt = float("-inf")
        self._last_failed = False

    def reset(self) -> None:
        with self._lock:
            self._url = ""
            self._keys = {}
            self._fetched_at = float("-inf")
            self._last_attempt = float("-inf")
            self._last_failed = False

    @staticmethod
    def _parse(doc: dict[str, Any]) -> dict[str, tuple[int, int]]:
        keys: dict[str, tuple[int, int]] = {}
        items = doc.get("keys")
        if not isinstance(items, list):
            return keys
        for item in items:
            if not isinstance(item, dict) or item.get("kty") != "RSA":
                continue
            if item.get("alg") not in (None, "RS256") or item.get("use") not in (None, "sig"):
                continue
            kid = item.get("kid")
            if not isinstance(kid, str) or not kid:
                continue
            try:
                n, e = _b64url_uint(item.get("n")), _b64url_uint(item.get("e"))
            except CfAccessError:
                continue
            if MIN_RSA_BITS <= n.bit_length() <= MAX_RSA_BITS:
                keys[kid] = (n, e)
        return keys

    def _refresh_locked(self, url: str) -> None:
        now = self._clock()
        self._last_attempt = now
        try:
            doc = (self._fetcher or _fetch_jwks)(url)
            keys = self._parse(doc)
            if not keys:
                raise CfAccessError("JWKS boş")
        except Exception:
            self._last_failed = True
            return
        self._keys = keys
        self._fetched_at = now
        self._last_failed = False

    def get_key(self, url: str, kid: str) -> tuple[int, int]:
        with self._lock:
            now = self._clock()
            if url != self._url:
                self._url, self._keys = url, {}
                self._fetched_at = float("-inf")
                self._last_attempt = float("-inf")
                self._last_failed = False
            stale = now - self._fetched_at >= JWKS_TTL_SECONDS
            if stale and not (self._last_failed and now - self._last_attempt < JWKS_FAIL_BACKOFF_SECONDS):
                self._refresh_locked(url)
            elif kid not in self._keys and now - self._last_attempt >= JWKS_MIN_REFRESH_SECONDS:
                # Anahtar döngüsü: yeni kid için önbelleği erken yenile
                self._refresh_locked(url)
            key = self._keys.get(kid)
            fresh_enough = self._clock() - self._fetched_at < JWKS_TTL_SECONDS * 2
            if key is None or not fresh_enough:
                raise CfAccessError("imza anahtarı bulunamadı")
            return key


_JWKS = JwksCache()


def reset_jwks_cache() -> None:
    _JWKS.reset()


def _numeric_date(claims: dict[str, Any], name: str) -> float | None:
    if name not in claims:
        return None
    val = claims[name]
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise CfAccessError(f"{name} sayısal değil")
    return float(val)


def verify_assertion(
    token: str,
    config: CfAccessConfig,
    *,
    jwks: JwksCache | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """JWT'yi doğrular ve claim'leri döner; herhangi bir sorun CfAccessError fırlatır."""
    if not isinstance(token, str) or not token or len(token) > MAX_TOKEN_LENGTH:
        raise CfAccessError("JWT yok ya da çok uzun")
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise CfAccessError("JWT biçimi geçersiz")
    header = _json_object(_b64url_decode(parts[0]))
    if header.get("alg") != "RS256":
        raise CfAccessError("yalnız RS256 kabul edilir")
    kid = header.get("kid")
    if not isinstance(kid, str) or not kid or len(kid) > 256:
        raise CfAccessError("kid yok")
    signature = _b64url_decode(parts[2])
    n, e = (jwks or _JWKS).get_key(config.jwks_url, kid)
    if not rs256_verify(f"{parts[0]}.{parts[1]}".encode("ascii"), signature, n, e):
        raise CfAccessError("imza geçersiz")

    claims = _json_object(_b64url_decode(parts[1]))
    aud = claims.get("aud")
    if isinstance(aud, str):
        aud_list = [aud]
    elif isinstance(aud, list) and all(isinstance(a, str) for a in aud):
        aud_list = aud
    else:
        raise CfAccessError("aud yok")
    if not any(hmac.compare_digest(a.encode(), config.aud.encode()) for a in aud_list):
        raise CfAccessError("aud eşleşmiyor")
    iss = claims.get("iss")
    if not isinstance(iss, str) or not hmac.compare_digest(iss.rstrip("/").encode(), config.issuer.encode()):
        raise CfAccessError("iss eşleşmiyor")
    t = time.time() if now is None else now
    exp = _numeric_date(claims, "exp")
    if exp is None or t >= exp + CLOCK_LEEWAY_SECONDS:
        raise CfAccessError("JWT süresi dolmuş ya da exp yok")
    nbf = _numeric_date(claims, "nbf")
    if nbf is not None and t + CLOCK_LEEWAY_SECONDS < nbf:
        raise CfAccessError("JWT henüz geçerli değil")
    iat = _numeric_date(claims, "iat")
    if iat is not None and t + CLOCK_LEEWAY_SECONDS < iat:
        raise CfAccessError("JWT gelecekte üretilmiş")
    email = claims.get("email")
    if isinstance(email, str) and email.strip():
        return claims
    if email is not None and not (isinstance(email, str) and not email.strip()):
        raise CfAccessError("email geçersiz")  # metin olmayan email Service Token yoluna düşmez
    if config.service_client_id:
        common_name = claims.get("common_name")
        if not isinstance(common_name, str) or not common_name.strip():
            raise CfAccessError("email veya common_name yok")
        if not hmac.compare_digest(common_name.strip().lower().encode(), config.service_client_id.encode()):
            raise CfAccessError("common_name eşleşmiyor")
        return claims
    raise CfAccessError("email yok")


def verified_admin_email(token: str, config: CfAccessConfig, **kwargs: Any) -> str | None:
    """Doğrulanmış JWT'nin e-postası yönetici e-postasıyla ya da (ayarlıysa) Service Token common_name
    alanı PANEL_CF_ACCESS_SERVICE_CLIENT_ID ile eşleşirse küçük harfli yönetici e-postasını döner; yoksa None."""
    try:
        claims = verify_assertion(token, config, **kwargs)
    except CfAccessError:
        return None
    raw_email = claims.get("email")
    if isinstance(raw_email, str) and raw_email.strip():
        email = raw_email.strip().lower()
        if not hmac.compare_digest(email.encode(), config.admin_email.encode()):
            return None
        return email
    if config.service_client_id:
        raw_cn = claims.get("common_name")
        if isinstance(raw_cn, str) and raw_cn.strip():
            cn = raw_cn.strip().lower()
            if hmac.compare_digest(cn.encode(), config.service_client_id.encode()):
                return config.admin_email
    return None
