"""Cloudflare Access parolasız yönetici girişi: RS256/JWKS doğrulaması, ilk yönetici kurulumu, RBAC korunumu.

RSA anahtarları openssl ile üretilir (yeni bağımlılık yok); JWKS ağdan çekilmez, önbelleğe sahte çekiciyle verilir.
Tüm veritabanları pytest tmp_path altındadır.
"""

from __future__ import annotations

import asyncio
import base64
import json
import sqlite3
from pathlib import Path
import subprocess
import time
from urllib.parse import quote, urlsplit

import pytest

from app import api as api_module
from app import panel_cf_access as cfa
from app import panel_rbac

TEAM = "wild-grass-11dc.cloudflareaccess.com"
AUD = "ba14a017cb32c2225d8b4ffc87e1241e0070eed1c275608f4694079f0a10e234"
ADMIN_EMAIL = "mefistotales@gmail.com"
SERVICE_CLIENT_ID = "00000000000000000000000000000000.access"


def _b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _int_b64u(n: int) -> str:
    return _b64u(n.to_bytes((n.bit_length() + 7) // 8, "big"))


class Key:
    def __init__(self, tmp_path, name: str, kid: str):
        self.priv = tmp_path / f"{name}.pem"
        subprocess.run(
            ["openssl", "genrsa", "-out", str(self.priv), "2048"], check=True, capture_output=True
        )
        mod = subprocess.run(
            ["openssl", "rsa", "-in", str(self.priv), "-noout", "-modulus"], check=True, capture_output=True, text=True
        ).stdout.strip()
        self.n = int(mod.split("=", 1)[1], 16)
        self.e = 65537
        self.kid = kid

    def jwk(self) -> dict:
        return {"kty": "RSA", "alg": "RS256", "use": "sig", "kid": self.kid, "n": _int_b64u(self.n), "e": _int_b64u(self.e)}

    def sign(self, data: bytes, tmp_path) -> bytes:
        msg = tmp_path / "msg.bin"
        msg.write_bytes(data)
        return subprocess.run(
            ["openssl", "dgst", "-sha256", "-sign", str(self.priv), str(msg)], check=True, capture_output=True
        ).stdout

    def token(self, tmp_path, claims: dict, *, header: dict | None = None, alg_none: bool = False) -> str:
        h = header if header is not None else {"alg": "RS256", "kid": self.kid, "typ": "JWT"}
        signing = f"{_b64u(json.dumps(h).encode())}.{_b64u(json.dumps(claims).encode())}"
        if alg_none:
            return signing + "."
        return signing + "." + _b64u(self.sign(signing.encode("ascii"), tmp_path))


def _claims(**over) -> dict:
    now = int(time.time())
    c = {
        "aud": [AUD],
        "iss": f"https://{TEAM}",
        "email": ADMIN_EMAIL,
        "exp": now + 3600,
        "iat": now - 5,
        "nbf": now - 5,
        "sub": "abc",
        "type": "app",
    }
    c.update(over)
    return c


class _Resp:
    def __init__(self, status_code, body, raw_headers):
        self.status_code = status_code
        self.text = body.decode("utf-8", errors="replace")
        self.headers = {}
        self.set_cookies = []
        for k, v in raw_headers:
            kl, vl = k.decode("latin-1").lower(), v.decode("latin-1")
            if kl == "set-cookie":
                self.set_cookies.append(vl)
            self.headers[kl] = vl

    def json(self):
        return json.loads(self.text)


class _Client:
    def __init__(self, app):
        self.app = app

    def request(self, method, target, *, headers=None, json_body=None):
        parsed = urlsplit(target)
        body_bytes = json.dumps(json_body).encode() if json_body is not None else b""
        raw = []
        if json_body is not None:
            raw += [(b"content-type", b"application/json"), (b"content-length", str(len(body_bytes)).encode())]
        for k, v in (headers or {}).items():
            raw.append((k.lower().encode("latin-1"), v.encode("latin-1")))
        scope = {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method.upper(),
            "scheme": "http", "path": parsed.path, "raw_path": parsed.path.encode(),
            "query_string": quote(parsed.query, safe="=&").encode(), "headers": raw,
            "client": ("127.0.0.1", 50001), "server": ("127.0.0.1", 8000),
        }
        state = {"status": 500, "body": bytearray(), "headers": []}
        sent = False

        async def receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body_bytes, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(msg):
            if msg["type"] == "http.response.start":
                state["status"] = msg["status"]
                state["headers"] = list(msg.get("headers", []))
            elif msg["type"] == "http.response.body":
                state["body"].extend(msg.get("body", b""))

        asyncio.run(self.app(scope, receive, send))
        return _Resp(state["status"], bytes(state["body"]), state["headers"])

    def get(self, t, **kw):
        return self.request("GET", t, **kw)

    def post(self, t, **kw):
        return self.request("POST", t, **kw)


@pytest.fixture(scope="module")
def keys(tmp_path_factory):
    d = tmp_path_factory.mktemp("cfkeys")
    return {"main": Key(d, "main", "kid-main"), "other": Key(d, "other", "kid-other"), "dir": d}


@pytest.fixture()
def env(tmp_path, monkeypatch, keys):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "rbac.sqlite3"))
    monkeypatch.setenv("PANEL_CF_ACCESS_ENABLED", "1")
    monkeypatch.setenv("PANEL_CF_ACCESS_TEAM_DOMAIN", TEAM)
    monkeypatch.setenv("PANEL_CF_ACCESS_AUD", AUD)
    monkeypatch.setenv("PANEL_CF_ACCESS_ADMIN_EMAIL", ADMIN_EMAIL)
    monkeypatch.delenv("PANEL_CF_ACCESS_ADMIN_USERNAME", raising=False)
    monkeypatch.delenv("PANEL_CF_ACCESS_ADMIN_NAME", raising=False)
    monkeypatch.delenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", raising=False)
    monkeypatch.delenv("ALLOW_LEGACY_ADMIN_TOKEN", raising=False)
    fetches = {"n": 0, "keys": [keys["main"].jwk()]}

    def fetcher(url):
        fetches["n"] += 1
        assert url == f"https://{TEAM}/cdn-cgi/access/certs"
        return {"keys": list(fetches["keys"])}

    cfa._JWKS._fetcher = fetcher
    cfa.reset_jwks_cache()
    yield {"client": _Client(api_module.app), "db": tmp_path / "rbac.sqlite3", "fetches": fetches, "dir": keys["dir"], "tmp": tmp_path}
    cfa._JWKS._fetcher = None
    cfa.reset_jwks_cache()


def _jwt_header(token: str) -> dict:
    return {"Cf-Access-Jwt-Assertion": token}


def _users(db):
    if not Path(db).exists():
        return []
    con = sqlite3.connect(db)
    try:
        return con.execute("SELECT username, role, is_active, password_hash, created_by FROM users ORDER BY username").fetchall()
    finally:
        con.close()


def _audit_actions(db):
    con = sqlite3.connect(db)
    try:
        return con.execute("SELECT action_type, actor_username, content_id FROM audit_log ORDER BY seq").fetchall()
    finally:
        con.close()


# --- Yapılandırma ---


def test_config_opt_in_and_validation(monkeypatch):
    for k in ("PANEL_CF_ACCESS_ENABLED", "PANEL_CF_ACCESS_TEAM_DOMAIN", "PANEL_CF_ACCESS_AUD", "PANEL_CF_ACCESS_ADMIN_EMAIL", "PANEL_CF_ACCESS_SERVICE_CLIENT_ID"):
        monkeypatch.delenv(k, raising=False)
    assert cfa.load_config() is None
    monkeypatch.setenv("PANEL_CF_ACCESS_TEAM_DOMAIN", TEAM)
    monkeypatch.setenv("PANEL_CF_ACCESS_AUD", AUD)
    monkeypatch.setenv("PANEL_CF_ACCESS_ADMIN_EMAIL", "MefistoTales@Gmail.com")
    assert cfa.load_config() is None  # kapalıyken ayarlar olsa da devreye girmez
    monkeypatch.setenv("PANEL_CF_ACCESS_ENABLED", "1")
    cfg = cfa.load_config()
    assert cfg is not None
    assert cfg.admin_email == ADMIN_EMAIL
    assert cfg.admin_username == "zeynep" and cfg.admin_name == "Zeynep"
    assert cfg.issuer == f"https://{TEAM}"
    monkeypatch.setenv("PANEL_CF_ACCESS_TEAM_DOMAIN", "evil.example.com")
    assert cfa.load_config() is None  # JWKS yalnız cloudflareaccess.com takım alanından
    monkeypatch.setenv("PANEL_CF_ACCESS_TEAM_DOMAIN", "https://" + TEAM + "/")
    assert cfa.load_config() is not None
    monkeypatch.delenv("PANEL_CF_ACCESS_AUD")
    assert cfa.load_config() is None


# --- JWT / JWKS doğrulaması ---


def test_valid_rs256_token_verifies(env, keys):
    cfg = cfa.load_config()
    tok = keys["main"].token(env["dir"], _claims())
    claims = cfa.verify_assertion(tok, cfg)
    assert claims["email"] == ADMIN_EMAIL
    assert cfa.verified_admin_email(tok, cfg) == ADMIN_EMAIL
    assert env["fetches"]["n"] == 1
    cfa.verified_admin_email(tok, cfg)
    assert env["fetches"]["n"] == 1  # önbellek: ikinci istekte JWKS yeniden çekilmez


def test_aud_as_string_and_email_case(env, keys):
    cfg = cfa.load_config()
    tok = keys["main"].token(env["dir"], _claims(aud=AUD, email="MefistoTales@Gmail.COM"))
    assert cfa.verified_admin_email(tok, cfg) == ADMIN_EMAIL


@pytest.mark.parametrize(
    "kind",
    ["wrong_signature", "wrong_aud", "expired", "wrong_email", "wrong_iss", "alg_none", "hs256", "unknown_kid", "no_email", "no_exp", "future_nbf", "garbage"],
)
def test_invalid_tokens_rejected(env, keys, kind):
    cfg = cfa.load_config()
    d = env["dir"]
    now = int(time.time())
    if kind == "wrong_signature":
        good = keys["main"].token(d, _claims())
        forged = keys["other"].token(d, _claims(), header={"alg": "RS256", "kid": "kid-main"})
        tok = forged
        assert good != forged
    elif kind == "wrong_aud":
        tok = keys["main"].token(d, _claims(aud=["0" * 64]))
    elif kind == "expired":
        tok = keys["main"].token(d, _claims(exp=now - 3600))
    elif kind == "wrong_email":
        tok = keys["main"].token(d, _claims(email="baskasi@example.com"))
    elif kind == "wrong_iss":
        tok = keys["main"].token(d, _claims(iss="https://baska.cloudflareaccess.com"))
    elif kind == "alg_none":
        tok = keys["main"].token(d, _claims(), header={"alg": "none", "kid": "kid-main"}, alg_none=True)
    elif kind == "hs256":
        tok = keys["main"].token(d, _claims(), header={"alg": "HS256", "kid": "kid-main"})
    elif kind == "unknown_kid":
        tok = keys["main"].token(d, _claims(), header={"alg": "RS256", "kid": "kid-yok"})
    elif kind == "no_email":
        c = _claims()
        del c["email"]
        tok = keys["main"].token(d, c)
    elif kind == "no_exp":
        c = _claims()
        del c["exp"]
        tok = keys["main"].token(d, c)
    elif kind == "future_nbf":
        tok = keys["main"].token(d, _claims(nbf=now + 3600))
    else:
        tok = "abc.def"
    assert cfa.verified_admin_email(tok, cfg) is None


def test_tampered_payload_rejected(env, keys):
    cfg = cfa.load_config()
    tok = keys["main"].token(env["dir"], _claims(email="baskasi@example.com"))
    h, _, s = tok.split(".")
    tampered = f"{h}.{_b64u(json.dumps(_claims()).encode())}.{s}"
    assert cfa.verified_admin_email(tampered, cfg) is None


def test_key_rotation_refreshes_jwks(env, keys, monkeypatch):
    cfg = cfa.load_config()
    old = keys["main"].token(env["dir"], _claims())
    assert cfa.verified_admin_email(old, cfg) == ADMIN_EMAIL
    rotated = Key(env["tmp"], "rot", "kid-rot")
    env["fetches"]["keys"] = [keys["main"].jwk(), rotated.jwk()]
    tok = rotated.token(env["dir"], _claims())
    assert cfa.verified_admin_email(tok, cfg) is None  # sınırlı yenileme: hemen yeniden çekmez
    base = time.monotonic()
    monkeypatch.setattr(cfa._JWKS, "_clock", lambda: base + cfa.JWKS_MIN_REFRESH_SECONDS + 1)
    assert cfa.verified_admin_email(tok, cfg) == ADMIN_EMAIL
    assert env["fetches"]["n"] == 2


def test_jwks_failure_fails_closed(env, keys):
    cfg = cfa.load_config()

    def boom(url):
        raise OSError("ağ yok")

    cfa._JWKS._fetcher = boom
    cfa.reset_jwks_cache()
    assert cfa.verified_admin_email(keys["main"].token(env["dir"], _claims()), cfg) is None


# --- API: ilk yönetici kurulumu ve oturum ---


def test_api_bootstraps_first_admin_when_none(env, keys):
    client = env["client"]
    tok = keys["main"].token(env["dir"], _claims())
    assert client.get("/api/auth/me").status_code == 401
    me = client.get("/api/auth/me", headers=_jwt_header(tok))
    assert me.status_code == 200, me.text
    user = me.json()["user"]
    assert user["username"] == "zeynep" and user["full_name"] == "Zeynep"
    assert user["role"] == "yonetici" and user["auth_type"] == "cf_access"
    assert "users:manage" in user["permissions"]
    rows = _users(env["db"])
    assert len(rows) == 1 and rows[0][0] == "zeynep" and rows[0][1] == "yonetici" and rows[0][4] == "cf_access_bootstrap"
    assert rows[0][3].startswith("scrypt$")
    assert ("cf_access_bootstrap", "cf_access", "user:zeynep") in _audit_actions(env["db"])
    # İkinci istek yeni kullanıcı açmaz
    assert client.get("/api/auth/me", headers=_jwt_header(tok)).status_code == 200
    assert len(_users(env["db"])) == 1
    assert sum(1 for a in _audit_actions(env["db"]) if a[0] == "cf_access_bootstrap") == 1


def test_api_admin_writes_work_same_origin_without_csrf_cookie(env, keys):
    client = env["client"]
    h = {**_jwt_header(keys["main"].token(env["dir"], _claims())), "Origin": "http://127.0.0.1:8000", "Host": "127.0.0.1:8000"}
    created = client.post(
        "/api/rbac/users",
        headers=h,
        json_body={"username": "editor_bot", "full_name": "Tarım Yazı Masası", "password": "EditorPass!2026", "role": "editor"},
    )
    assert created.status_code == 200, created.text
    onay = client.post(
        "/api/rbac/users",
        headers=h,
        json_body={"username": "onay_bot", "full_name": "Kaynak Denetçisi", "password": "OnayPass!2026", "role": "onaylayici"},
    )
    assert onay.status_code == 200, onay.text
    users = client.get("/api/rbac/users", headers=h)
    assert users.status_code == 200
    assert {u["username"] for u in users.json()["users"]} == {"zeynep", "editor_bot", "onay_bot"}
    content = client.post("/api/rbac/contents", headers=h, json_body={"title": "Deneme", "screen": "climate", "summary": "x"})
    assert content.status_code == 200, content.text
    assert client.get("/api/rbac/audit", headers=h).status_code == 200


def test_api_access_writes_cross_site_rejected(env, keys):
    client = env["client"]
    tok = keys["main"].token(env["dir"], _claims())
    body = {"username": "kotu", "full_name": "Kötü", "password": "KotuPass!2026", "role": "editor"}
    bad_origin = client.post("/api/rbac/users", headers={**_jwt_header(tok), "Host": "127.0.0.1:8000", "Origin": "https://evil.example"}, json_body=body)
    assert bad_origin.status_code == 403
    bad_site = client.post("/api/rbac/users", headers={**_jwt_header(tok), "Sec-Fetch-Site": "cross-site"}, json_body=body)
    assert bad_site.status_code == 403
    no_origin_form = client.request("POST", "/api/rbac/users", headers=_jwt_header(tok))
    assert no_origin_form.status_code == 403
    assert all(u[0] != "kotu" for u in _users(env["db"]))


@pytest.mark.parametrize("kind", ["wrong_signature", "wrong_aud", "expired", "wrong_email"])
def test_api_invalid_jwt_rejected_and_no_bootstrap(env, keys, kind):
    client = env["client"]
    d = env["dir"]
    if kind == "wrong_signature":
        tok = keys["other"].token(d, _claims(), header={"alg": "RS256", "kid": "kid-main"})
    elif kind == "wrong_aud":
        tok = keys["main"].token(d, _claims(aud=["f" * 64]))
    elif kind == "expired":
        tok = keys["main"].token(d, _claims(exp=int(time.time()) - 7200))
    else:
        tok = keys["main"].token(d, _claims(email="baskasi@example.com"))
    res = client.get("/api/auth/me", headers={**_jwt_header(tok), "Cf-Access-Authenticated-User-Email": ADMIN_EMAIL})
    assert res.status_code == 401
    assert _users(env["db"]) == []


def test_api_spoofed_email_header_without_jwt_rejected(env):
    client = env["client"]
    res = client.get("/api/auth/me", headers={"Cf-Access-Authenticated-User-Email": ADMIN_EMAIL})
    assert res.status_code == 401
    res2 = client.get("/api/rbac/users", headers={"Cf-Access-Authenticated-User-Email": ADMIN_EMAIL})
    assert res2.status_code == 401
    assert _users(env["db"]) == []


def test_api_feature_disabled_ignores_valid_jwt(env, keys, monkeypatch):
    monkeypatch.setenv("PANEL_CF_ACCESS_ENABLED", "0")
    res = env["client"].get("/api/auth/me", headers=_jwt_header(keys["main"].token(env["dir"], _claims())))
    assert res.status_code == 401
    assert _users(env["db"]) == []


def test_existing_admin_mapping_does_not_elevate(env, keys):
    panel_rbac.ilk_yonetici_olustur(username="mustafa", full_name="Mustafa Saygı", password="MustafaPass!2026")
    tok = keys["main"].token(env["dir"], _claims())
    # Varsayılan 'zeynep' yok; başka etkin yönetici var: yeni yönetici açılmaz, erişim verilmez.
    res = env["client"].get("/api/auth/me", headers=_jwt_header(tok))
    assert res.status_code == 403
    assert [u[0] for u in _users(env["db"])] == ["mustafa"]


def test_configured_username_maps_to_existing_admin(env, keys, monkeypatch):
    monkeypatch.setenv("PANEL_CF_ACCESS_ADMIN_USERNAME", "mustafa")
    panel_rbac.ilk_yonetici_olustur(username="mustafa", full_name="Mustafa Saygı", password="MustafaPass!2026")
    res = env["client"].get("/api/auth/me", headers=_jwt_header(keys["main"].token(env["dir"], _claims())))
    assert res.status_code == 200
    assert res.json()["user"]["username"] == "mustafa"


def test_inactive_or_non_admin_username_not_elevated(env, keys):
    panel_rbac.ilk_yonetici_olustur(username="mustafa", full_name="Mustafa Saygı", password="MustafaPass!2026")
    admin = panel_rbac.resolve_session_token(
        panel_rbac.authenticate_and_create_session("mustafa", "MustafaPass!2026")["token"]
    )
    panel_rbac.create_user(username="zeynep", full_name="Zeynep", password="ZeynepPass!2026", role="editor", actor=admin)
    res = env["client"].get("/api/auth/me", headers=_jwt_header(keys["main"].token(env["dir"], _claims())))
    assert res.status_code == 403
    assert dict((u[0], u[1]) for u in _users(env["db"]))["zeynep"] == "editor"


def test_bootstrapped_admin_cannot_password_login(env, keys):
    client = env["client"]
    assert client.get("/api/auth/me", headers=_jwt_header(keys["main"].token(env["dir"], _claims()))).status_code == 200
    for pw in ("", "zeynep", "password", "ZeynepPass!2026"):
        assert client.post("/api/auth/login", json_body={"username": "zeynep", "password": pw}).status_code in {401, 422}


# --- Mevcut parola + RBAC korunur ---


def test_password_login_and_role_separation_still_work(env, keys):
    client = env["client"]
    tok = keys["main"].token(env["dir"], _claims())
    h = {**_jwt_header(tok), "Origin": "http://127.0.0.1:8000"}
    assert client.get("/api/auth/me", headers=h).status_code == 200
    for u, r, p in (("editor1", "editor", "EditorPass!2026"), ("onay1", "onaylayici", "OnayPass!2026")):
        assert client.post("/api/rbac/users", headers=h, json_body={"username": u, "full_name": u, "password": p, "role": r}).status_code == 200

    # Editör parolayla girer; Access JWT aynı istekte olsa bile kendi oturumu ve rolü geçerlidir.
    login = client.post("/api/auth/login", json_body={"username": "editor1", "password": "EditorPass!2026"})
    assert login.status_code == 200
    et = login.json()["token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {et}", **_jwt_header(tok)})
    assert me.json()["user"]["role"] == "editor" and me.json()["user"]["auth_type"] == "session"
    assert client.get("/api/rbac/users", headers={"Authorization": f"Bearer {et}", **_jwt_header(tok)}).status_code == 403
    assert client.get("/api/rbac/approval-queue", headers={"Authorization": f"Bearer {et}"}).status_code == 403
    c = client.post("/api/rbac/contents", headers={"Authorization": f"Bearer {et}"}, json_body={"title": "Editör taslağı", "screen": "climate", "summary": "x"})
    assert c.status_code == 200, c.text

    login2 = client.post("/api/auth/login", json_body={"username": "onay1", "password": "OnayPass!2026"})
    ot = login2.json()["token"]
    assert client.get("/api/rbac/approval-queue", headers={"Authorization": f"Bearer {ot}"}).status_code == 200
    assert client.post("/api/rbac/contents", headers={"Authorization": f"Bearer {ot}"}, json_body={"title": "x", "screen": "climate"}).status_code == 403
    assert client.post("/api/auth/login", json_body={"username": "editor1", "password": "yanlis-parola"}).status_code == 401

    # Süresi dolmuş/bozuk oturum çerezi Access yöneticisini engellemez; JWT yoksa 401 kalır.
    assert client.get("/api/auth/me", headers={"Cookie": "agro_session=bozuk-belirtec-0123456789abcdef"}).status_code == 401
    ok = client.get("/api/auth/me", headers={"Cookie": "agro_session=bozuk-belirtec-0123456789abcdef", **_jwt_header(tok)})
    assert ok.status_code == 200 and ok.json()["user"]["auth_type"] == "cf_access"


def test_access_admin_can_approve_own_content_by_role(env, keys):
    client = env["client"]
    h = {**_jwt_header(keys["main"].token(env["dir"], _claims())), "Origin": "http://127.0.0.1:8000"}
    c = client.post("/api/rbac/contents", headers=h, json_body={"title": "Yönetici taslağı", "screen": "climate", "summary": "x"})
    assert c.status_code == 200, c.text
    cid = c.json().get("id") or c.json().get("content", {}).get("id")
    assert client.post(f"/api/rbac/contents/{cid}/submit", headers=h, json_body={}).status_code == 200
    approve = client.post(
        f"/api/rbac/contents/{cid}/approve",
        headers=h,
        json_body={"note": "ok", "source_verification": "dogrulandi"},
    )
    assert approve.status_code == 200, approve.text
    assert approve.json()["status"] == "onaylandi"


def test_dashboard_hides_password_form_for_cf_access(env):
    html = env["client"].get("/").text
    assert "pw-login" in html and "cf_access" in html


def test_health_flags_unchanged(env):
    b = env["client"].get("/health").json()
    assert b["publish_enabled"] is False and b["rbac_enabled"] is True


# --- Service Token JWT (PANEL_CF_ACCESS_SERVICE_CLIENT_ID) ---


def _service_claims(**over) -> dict:
    now = int(time.time())
    c = {
        "aud": [AUD],
        "iss": f"https://{TEAM}",
        "common_name": SERVICE_CLIENT_ID,
        "exp": now + 3600,
        "iat": now - 5,
        "nbf": now - 5,
        "sub": "",
        "type": "app",
    }
    c.update(over)
    return c


def test_service_client_id_config_validation(monkeypatch):
    monkeypatch.setenv("PANEL_CF_ACCESS_ENABLED", "1")
    monkeypatch.setenv("PANEL_CF_ACCESS_TEAM_DOMAIN", TEAM)
    monkeypatch.setenv("PANEL_CF_ACCESS_AUD", AUD)
    monkeypatch.setenv("PANEL_CF_ACCESS_ADMIN_EMAIL", ADMIN_EMAIL)
    monkeypatch.delenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", raising=False)

    cfg = cfa.load_config()
    assert cfg is not None and cfg.service_client_id == ""

    monkeypatch.setenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", "0123456789ABCDEF0123456789ABCDEF.access")
    cfg = cfa.load_config()
    assert cfg is not None and cfg.service_client_id == "0123456789abcdef0123456789abcdef.access"

    for bad in ("gecersiz", "0000.access", "g" * 32 + ".access", "0" * 32 + ".other", "0" * 33 + ".access"):
        monkeypatch.setenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", bad)
        cfg = cfa.load_config()
        assert cfg is not None and cfg.service_client_id == ""


def test_service_token_rejected_when_env_unset(env, keys):
    cfg = cfa.load_config()
    assert cfg is not None and cfg.service_client_id == ""
    tok = keys["main"].token(env["dir"], _service_claims())
    with pytest.raises(cfa.CfAccessError):
        cfa.verify_assertion(tok, cfg)
    assert cfa.verified_admin_email(tok, cfg) is None


def test_service_token_valid_jwt_accepted(env, keys, monkeypatch):
    monkeypatch.setenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", SERVICE_CLIENT_ID)
    cfg = cfa.load_config()
    assert cfg is not None
    tok = keys["main"].token(env["dir"], _service_claims(common_name=SERVICE_CLIENT_ID.upper()))
    claims = cfa.verify_assertion(tok, cfg)
    assert claims["common_name"] == SERVICE_CLIENT_ID.upper()
    assert cfa.verified_admin_email(tok, cfg) == ADMIN_EMAIL


@pytest.mark.parametrize(
    "kind",
    [
        "wrong_common_name",
        "missing_common_name",
        "wrong_aud",
        "wrong_iss",
        "expired",
        "future_nbf",
        "wrong_signature",
        "tampered_payload",
        "alg_none",
        "wrong_email_with_matching_cn",
    ],
)
def test_service_token_invalid_jwt_rejected(env, keys, monkeypatch, kind):
    monkeypatch.setenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", SERVICE_CLIENT_ID)
    cfg = cfa.load_config()
    d = env["dir"]
    now = int(time.time())
    if kind == "wrong_common_name":
        tok = keys["main"].token(d, _service_claims(common_name="11111111111111111111111111111111.access"))
    elif kind == "missing_common_name":
        c = _service_claims()
        del c["common_name"]
        tok = keys["main"].token(d, c)
    elif kind == "wrong_aud":
        tok = keys["main"].token(d, _service_claims(aud=["0" * 64]))
    elif kind == "wrong_iss":
        tok = keys["main"].token(d, _service_claims(iss="https://baska.cloudflareaccess.com"))
    elif kind == "expired":
        tok = keys["main"].token(d, _service_claims(exp=now - 3600))
    elif kind == "future_nbf":
        tok = keys["main"].token(d, _service_claims(nbf=now + 3600))
    elif kind == "wrong_signature":
        tok = keys["other"].token(d, _service_claims(), header={"alg": "RS256", "kid": "kid-main"})
    elif kind == "tampered_payload":
        base_tok = keys["main"].token(d, _service_claims(common_name="11111111111111111111111111111111.access"))
        h, _, s = base_tok.split(".")
        tok = f"{h}.{_b64u(json.dumps(_service_claims()).encode())}.{s}"
    elif kind == "alg_none":
        tok = keys["main"].token(d, _service_claims(), header={"alg": "none", "kid": "kid-main"}, alg_none=True)
    else:
        tok = keys["main"].token(d, _service_claims(email="baskasi@example.com"))
    assert cfa.verified_admin_email(tok, cfg) is None


def test_api_service_token_header_alone_rejected_and_signed_jwt_creates_draft(env, keys, monkeypatch):
    monkeypatch.setenv("PANEL_CF_ACCESS_SERVICE_CLIENT_ID", SERVICE_CLIENT_ID)
    client = env["client"]

    # Yalnız CF-Access-Client-Id başlığı (imzalı JWT olmadan) asla kabul edilmez
    spoof = client.get("/api/auth/me", headers={"CF-Access-Client-Id": SERVICE_CLIENT_ID})
    assert spoof.status_code == 401

    # İmzalı Service Token JWT ile kimlik doğrulanır ve JSON gövdeyle taslak açılır (publish_enabled=False)
    tok = keys["main"].token(env["dir"], _service_claims())
    me = client.get("/api/auth/me", headers=_jwt_header(tok))
    assert me.status_code == 200 and me.json()["user"]["auth_type"] == "cf_access"

    created = client.post(
        "/api/rbac/contents",
        headers=_jwt_header(tok),
        json_body={"title": "Servis jetonu taslağı", "screen": "climate", "summary": "örnek"},
    )
    assert created.status_code == 200, created.text
    health = client.get("/health").json()
    assert health["publish_enabled"] is False
