"""İzole Panel RBAC, 9 durumlu içerik iş akışı, onay kuyruğu, denetim kaydı ve oturum güvenliği testleri.

Tüm testler yalnızca pytest tmp_path altında izole SQLite dosyası kullanır;
gerçek kullanıcı, DuckDB veya canlı verilere dokunmaz.
"""

from __future__ import annotations

import asyncio
import json
import sqlite3
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlsplit

import pytest

from app import api as api_module
from app import panel_rbac
from app.engine_registry import LAYERS


class _Resp:
    def __init__(self, status_code: int, body: bytes, raw_headers: list[tuple[bytes, bytes]]):
        self.status_code = status_code
        self.body = body
        self.text = body.decode("utf-8", errors="replace")
        self.headers: dict[str, str] = {}
        for k, v in raw_headers:
            kl = k.decode("latin-1").lower()
            vl = v.decode("latin-1")
            if kl in self.headers:
                self.headers[kl] = f"{self.headers[kl]}, {vl}"
            else:
                self.headers[kl] = vl

    def json(self):
        return json.loads(self.text)


class _AsgiClient:
    def __init__(self, app):
        self.app = app

    def request(
        self,
        method: str,
        target: str,
        *,
        headers: dict[str, str] | None = None,
        json_body: dict | None = None,
    ) -> _Resp:
        parsed = urlsplit(target)
        body_bytes = json.dumps(json_body).encode("utf-8") if json_body is not None else b""
        raw_headers: list[tuple[bytes, bytes]] = []
        if json_body is not None:
            raw_headers.append((b"content-type", b"application/json"))
            raw_headers.append((b"content-length", str(len(body_bytes)).encode("ascii")))
        for k, v in (headers or {}).items():
            raw_headers.append((k.lower().encode("latin-1"), v.encode("latin-1")))
        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": method.upper(),
            "scheme": "http",
            "path": parsed.path,
            "raw_path": parsed.path.encode("ascii"),
            "query_string": quote(parsed.query, safe="=&").encode("ascii"),
            "headers": raw_headers,
            "client": ("127.0.0.1", 50001),
            "server": ("127.0.0.1", 8000),
        }
        state: dict = {"status": 500, "body": bytearray(), "headers": []}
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

    def get(self, target: str, *, headers: dict[str, str] | None = None) -> _Resp:
        return self.request("GET", target, headers=headers)

    def post(self, target: str, *, headers: dict[str, str] | None = None, json: dict | None = None) -> _Resp:
        return self.request("POST", target, headers=headers, json_body=json)

    def put(self, target: str, *, headers: dict[str, str] | None = None, json: dict | None = None) -> _Resp:
        return self.request("PUT", target, headers=headers, json_body=json)

    def patch(self, target: str, *, headers: dict[str, str] | None = None, json: dict | None = None) -> _Resp:
        return self.request("PATCH", target, headers=headers, json_body=json)

    def delete(self, target: str, *, headers: dict[str, str] | None = None) -> _Resp:
        return self.request("DELETE", target, headers=headers)



@pytest.fixture()
def rbac_env(tmp_path, monkeypatch):
    db_file = tmp_path / "panel_rbac_test.sqlite3"
    monkeypatch.setenv("PANEL_RBAC_DB", str(db_file))
    monkeypatch.setenv("ADMIN_TOKEN", "test-admin-token-0123456789abcdef")
    monkeypatch.setenv("ALLOW_LEGACY_ADMIN_TOKEN", "1")  # statik anahtar artık varsayılan kapalı

    # Başlangıç kullanıcıları (izole test veritabanı)
    panel_rbac.create_user(
        username="yonetici1",
        full_name="Sistem Yöneticisi",
        password="YoneticiPass!2026",
        role="yonetici",
    )
    panel_rbac.create_user(
        username="editor1",
        full_name="Birinci Editör",
        password="EditorPass!2026",
        role="editor",
    )
    panel_rbac.create_user(
        username="onay1",
        full_name="Birinci Onaylayıcı",
        password="OnayPass!2026",
        role="onaylayici",
    )

    client = _AsgiClient(api_module.app)

    def login(username: str, password: str) -> dict:
        res = client.post("/api/auth/login", json={"username": username, "password": password})
        assert res.status_code == 200, res.text
        return res.json()

    return {
        "client": client,
        "db_file": db_file,
        "login": login,
        "admin_token": "test-admin-token-0123456789abcdef",
    }


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _sample_content(screen: str = "climate") -> dict:
    return {
        "title": "Çukurova Narenciye Don Riski Bülteni",
        "country": "Türkiye",
        "source_org": "MGM / TAGEM",
        "source_url": "https://www.mgm.gov.tr/ornek-don-bulteni",
        "published_date": "2026-12-20",
        "category": "iklim",
        "screen": screen,
        "summary": "Adana ve Mersin kıyılarında gece sıcaklıklarının düşmesi bekleniyor.",
        "tr_cukurova_eval": "Çukurova erkenci narenciye bahçelerinde rüzgar pervanesi hazırlığı önerilir.",
        "source_verification": "dogrulandi",
        "note": "Kaynak kontrol edildi",
    }


def test_v2_katman_registered():
    assert panel_rbac.V2_KATMAN in LAYERS


# 1) Yönetici rol ve kullanıcı atayabiliyor
def test_01_admin_can_create_users_assign_roles_and_disable(rbac_env):
    client = rbac_env["client"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]

    created = client.post(
        "/api/rbac/users",
        headers=_auth_headers(admin_tok),
        json={
            "username": "editor2",
            "full_name": "İkinci Editör",
            "password": "Editor2Pass!2026",
            "role": "editor",
        },
    )
    assert created.status_code == 200, created.text
    assert created.json()["role"] == "editor"

    changed = client.patch(
        "/api/rbac/users/editor2/role",
        headers=_auth_headers(admin_tok),
        json={"role": "onaylayici", "reason": "Onay ekibine terfi"},
    )
    assert changed.status_code == 200, changed.text
    assert changed.json()["role"] == "onaylayici"

    disabled = client.patch(
        "/api/rbac/users/editor2/status",
        headers=_auth_headers(admin_tok),
        json={"is_active": False, "reason": "Geçici dondurma"},
    )
    assert disabled.status_code == 200
    assert disabled.json()["is_active"] is False

    # Denetim kaydında rol ve durum değişikliği yer almalı
    audit_res = client.get("/api/rbac/audit", headers=_auth_headers(admin_tok))
    assert audit_res.status_code == 200
    actions = [a["action_type"] for a in audit_res.json()["items"]]
    assert "user_create" in actions
    assert "user_role_change" in actions
    assert "user_status_change" in actions


# 2) Editör taslak oluşturup düzenleyebiliyor (ve onaylanmış içeriği doğrudan değiştiremiyor)
def test_02_editor_create_edit_and_cannot_modify_approved(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]

    created = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content())
    assert created.status_code == 200, created.text
    cid = created.json()["id"]
    assert created.json()["status"] == "taslak"
    assert created.json()["version"] == 1

    edited = client.put(
        f"/api/rbac/contents/{cid}",
        headers=_auth_headers(ed_tok),
        json={
            "title": "Çukurova Narenciye Don Riski Bülteni (Güncel)",
            "summary": "Güncellenmiş sıcaklık verisi eklendi.",
            "note": "Başlık ve özet güncellendi",
        },
    )
    assert edited.status_code == 200, edited.text
    assert edited.json()["status"] == "duzenleniyor"
    assert edited.json()["version"] == 2
    assert len(edited.json()["versions"]) == 2

    # Onaya gönder -> Onaylayıcı onayla
    assert client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={}).status_code == 200
    assert client.post(f"/api/rbac/contents/{cid}/approve", headers=_auth_headers(app_tok), json={}).status_code == 200

    # Editör onaylanmış içeriği doğrudan değiştirememeli (403)
    blocked = client.put(
        f"/api/rbac/contents/{cid}",
        headers=_auth_headers(ed_tok),
        json={"title": "Yetkisiz doğrudan değişiklik"},
    )
    assert blocked.status_code == 403


# 3) Editör içeriği onaya gönderebiliyor
def test_03_editor_can_submit_for_approval_and_track_status(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]

    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content("dunyadan")).json()["id"]
    sub = client.post(
        f"/api/rbac/contents/{cid}/submit",
        headers=_auth_headers(ed_tok),
        json={"note": "Kaynak doğrulandı, onaya hazır"},
    )
    assert sub.status_code == 200, sub.text
    assert sub.json()["status"] == "onay_bekliyor"

    # Editör onay bekleyen içeriklerin durumunu takip edebilmeli
    tracked = client.get("/api/rbac/contents?status=onay_bekliyor", headers=_auth_headers(ed_tok))
    assert tracked.status_code == 200
    assert any(item["id"] == cid for item in tracked.json()["items"])

    # 7 ekran iş akışı özeti dönmeli
    summary = client.get("/api/rbac/screen-summary", headers=_auth_headers(ed_tok))
    assert summary.status_code == 200
    assert summary.json()["screens"]["dunyadan"]["counts"]["onay_bekliyor"] == 1


# 4) Onay yetkisi role bağlıdır: yetkili görev kendi içeriğini onaylar, editör reddedilir
def test_04_role_based_approval_allows_own_content_for_authorized_roles(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]

    # Editör rolü onay yetkisi taşımaz; kendi içeriği de 403 kalır
    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content()).json()["id"]
    client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={})
    ed_approve = client.post(f"/api/rbac/contents/{cid}/approve", headers=_auth_headers(ed_tok), json={})
    assert ed_approve.status_code == 403
    assert client.post(
        f"/api/rbac/contents/{cid}/request-revision",
        headers=_auth_headers(ed_tok),
        json={"reason": "kısalt"},
    ).status_code == 403
    assert client.post(
        f"/api/rbac/contents/{cid}/reject",
        headers=_auth_headers(ed_tok),
        json={"reason": "uygun değil"},
    ).status_code == 403

    # Yönetici kendi hazırladığı içeriği onaylayabilir; denetim kaydı işlemi yapanı yazar
    admin_cid = client.post("/api/rbac/contents", headers=_auth_headers(admin_tok), json=_sample_content()).json()["id"]
    client.post(f"/api/rbac/contents/{admin_cid}/submit", headers=_auth_headers(admin_tok), json={})
    self_approve = client.post(
        f"/api/rbac/contents/{admin_cid}/approve",
        headers=_auth_headers(admin_tok),
        json={"note": "kendi onayı", "source_verification": "dogrulandi"},
    )
    assert self_approve.status_code == 200, self_approve.text
    assert self_approve.json()["status"] == "onaylandi"
    audit = client.get("/api/rbac/audit", headers=_auth_headers(admin_tok)).json()["items"]
    assert any(
        a["action_type"] == "content_approve"
        and a["content_id"] == admin_cid
        and a["actor_username"] == "yonetici1"
        and a["actor_role"] == "yonetici"
        for a in audit
    )

    # Yönetici başkasının yazısını düzenledikten sonra da onaylayabilir
    edited_cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content()).json()["id"]
    edited = client.put(
        f"/api/rbac/contents/{edited_cid}",
        headers=_auth_headers(admin_tok),
        json={"summary": "Yönetici düzeltti", "note": "düzeltme"},
    )
    assert edited.status_code == 200, edited.text
    assert client.post(f"/api/rbac/contents/{edited_cid}/submit", headers=_auth_headers(admin_tok), json={}).status_code == 200
    edited_approve = client.post(
        f"/api/rbac/contents/{edited_cid}/approve",
        headers=_auth_headers(admin_tok),
        json={"source_verification": "dogrulandi"},
    )
    assert edited_approve.status_code == 200, edited_approve.text
    assert edited_approve.json()["status"] == "onaylandi"

    # Onaylayıcı, yöneticinin hazırladığı bekleyen içeriği iade edebilir
    pending_cid = client.post("/api/rbac/contents", headers=_auth_headers(admin_tok), json=_sample_content()).json()["id"]
    client.post(f"/api/rbac/contents/{pending_cid}/submit", headers=_auth_headers(admin_tok), json={})
    revision = client.post(
        f"/api/rbac/contents/{pending_cid}/request-revision",
        headers=_auth_headers(app_tok),
        json={"reason": "kısalt"},
    )
    assert revision.status_code == 200, revision.text
    assert revision.json()["status"] == "duzeltme_istendi"

    # Yönetici kendi içeriğini reddedebilir
    reject_cid = client.post("/api/rbac/contents", headers=_auth_headers(admin_tok), json=_sample_content()).json()["id"]
    client.post(f"/api/rbac/contents/{reject_cid}/submit", headers=_auth_headers(admin_tok), json={})
    rejected = client.post(
        f"/api/rbac/contents/{reject_cid}/reject",
        headers=_auth_headers(admin_tok),
        json={"reason": "uygun değil"},
    )
    assert rejected.status_code == 200, rejected.text
    assert rejected.json()["status"] == "reddedildi"

    # Onay kuyruğu kural metni role bağlı yetkiyi anlatır
    html = client.get("/").text
    assert "Hiçbir kullanıcı kendi hazırladığı içeriği onaylayamaz." not in html
    assert "göreve (role) bağlıdır" in html


# 5) Onaylayıcı onaylayabiliyor (+ 13 zorunlu onay kuyruğu alanı doğrulaması + yayınlama + arşivleme)
def test_05_approver_can_approve_and_queue_has_all_13_fields(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]

    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content("markets")).json()["id"]
    client.put(f"/api/rbac/contents/{cid}", headers=_auth_headers(ed_tok), json={"summary": "v2 özeti", "note": "v2"})
    client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={})

    queue = client.get("/api/rbac/approval-queue", headers=_auth_headers(app_tok))
    assert queue.status_code == 200
    item = next(x for x in queue.json()["items"] if x["id"] == cid)
    # 13 zorunlu onay kuyruğu alanı
    for field in (
        "title",
        "country",
        "source_org",
        "source_url",
        "published_date",
        "ingested_at",
        "category",
        "editor",
        "status",
        "source_verification",
        "summary",
        "tr_cukurova_eval",
        "versions",
    ):
        assert field in item and item[field], f"Eksik onay kuyruğu alanı: {field}"
    assert item["previous_version"] is not None

    approved = client.post(
        f"/api/rbac/contents/{cid}/approve",
        headers=_auth_headers(app_tok),
        json={"note": "Kaynaklar doğrulandı", "source_verification": "dogrulandi"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "onaylandi"

    published = client.post(f"/api/rbac/contents/{cid}/publish", headers=_auth_headers(app_tok), json={})
    assert published.status_code == 200
    assert published.json()["status"] == "yayimlandi"

    archived = client.post(f"/api/rbac/contents/{cid}/archive", headers=_auth_headers(app_tok), json={})
    assert archived.status_code == 200
    assert archived.json()["status"] == "arsivlendi"


# 6) Onaylayıcı gerekçeyle düzeltmeye gönderebiliyor (gerekçesiz reddediliyor)
def test_06_approver_request_revision_requires_reason_and_loops_back(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]

    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content()).json()["id"]
    client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={})

    # Gerekçesiz iade reddedilmeli (422)
    no_reason = client.post(
        f"/api/rbac/contents/{cid}/request-revision",
        headers=_auth_headers(app_tok),
        json={"reason": "  "},
    )
    assert no_reason.status_code == 422

    # Gerekçeli iade başarılı olmalı
    rev = client.post(
        f"/api/rbac/contents/{cid}/request-revision",
        headers=_auth_headers(app_tok),
        json={"reason": "Çukurova etki değerlendirmesine tarih aralığı eklenmeli"},
    )
    assert rev.status_code == 200
    assert rev.json()["status"] == "duzeltme_istendi"

    # Editör düzeltip yeniden onaya gönderebilmeli
    edited = client.put(
        f"/api/rbac/contents/{cid}",
        headers=_auth_headers(ed_tok),
        json={"tr_cukurova_eval": "20-23 Aralık 2026 gece don riski", "note": "Tarih aralığı eklendi"},
    )
    assert edited.status_code == 200
    assert edited.json()["status"] == "duzenleniyor"

    resub = client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={})
    assert resub.status_code == 200
    assert resub.json()["status"] == "onay_bekliyor"


# 7) Onaylayıcı gerekçeyle reddedebiliyor (gerekçesiz reddediliyor)
def test_07_approver_reject_requires_reason(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]

    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content()).json()["id"]
    client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={})

    no_reason = client.post(f"/api/rbac/contents/{cid}/reject", headers=_auth_headers(app_tok), json={"reason": ""})
    assert no_reason.status_code == 422

    rejected = client.post(
        f"/api/rbac/contents/{cid}/reject",
        headers=_auth_headers(app_tok),
        json={"reason": "Birincil kurum kaynağı doğrulanamadı"},
    )
    assert rejected.status_code == 200
    assert rejected.json()["status"] == "reddedildi"


# 8) Reddedilen içerik yayımlanamıyor (+ geçersiz durum geçişleri reddediliyor)
def test_08_rejected_content_cannot_be_published_and_invalid_transitions_fail(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]

    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed_tok), json=_sample_content()).json()["id"]
    # Taslak doğrudan yayımlanamaz (409)
    assert client.post(f"/api/rbac/contents/{cid}/publish", headers=_auth_headers(app_tok), json={}).status_code == 409

    client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed_tok), json={})
    client.post(
        f"/api/rbac/contents/{cid}/reject",
        headers=_auth_headers(app_tok),
        json={"reason": "Veri tutarsız"},
    )

    # Reddedilen içerik ne onaylayıcı ne yönetici tarafından yayımlanamaz (409)
    pub_app = client.post(f"/api/rbac/contents/{cid}/publish", headers=_auth_headers(app_tok), json={})
    assert pub_app.status_code == 409
    assert "Reddedilen içerik yayımlanamaz" in pub_app.json()["detail"]

    pub_admin = client.post(f"/api/rbac/contents/{cid}/publish", headers=_auth_headers(admin_tok), json={})
    assert pub_admin.status_code == 409


# 9) Yetkisiz API isteği reddediliyor (401/403 + istemci kaynaklı sahte rol/header reddediliyor)
def test_09_unauthorized_api_calls_and_client_role_spoofing_blocked(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]

    # Kimlik doğrulamasız tüm korunan uç noktalar 401 dönmeli
    for method, path in (
        ("GET", "/api/auth/me"),
        ("GET", "/api/rbac/users"),
        ("GET", "/api/rbac/roles"),
        ("GET", "/api/rbac/settings"),
        ("GET", "/api/rbac/contents"),
        ("GET", "/api/rbac/approval-queue"),
        ("GET", "/api/rbac/audit"),
        ("GET", "/api/panel/overview"),
    ):
        r = client.request(method, path)
        assert r.status_code == 401, f"{method} {path} expected 401 got {r.status_code}"

    # Editör, istemci başlığında/gövdesinde rol sahteciliği (X-Role: yonetici) yapsa dahi yetki yükseltememeli
    spoof_headers = {**_auth_headers(ed_tok), "X-Role": "yonetici", "X-User-Role": "yonetici"}
    assert client.get("/api/rbac/users", headers=spoof_headers).status_code == 403
    assert client.get("/api/rbac/approval-queue", headers=spoof_headers).status_code == 403
    assert client.get("/api/rbac/audit", headers=spoof_headers).status_code == 403
    assert (
        client.post(
            "/api/rbac/users",
            headers=spoof_headers,
            json={"username": "hacker", "full_name": "X", "password": "Password123", "role": "yonetici"},
        ).status_code
        == 403
    )

    # Onaylayıcı da kullanıcı/ayar yönetememeli veya içerik oluşturamamalı/silememeli
    assert client.get("/api/rbac/users", headers=_auth_headers(app_tok)).status_code == 403
    assert client.post("/api/rbac/contents", headers=_auth_headers(app_tok), json=_sample_content()).status_code == 403
    assert client.delete("/api/rbac/contents/fake-id", headers=_auth_headers(app_tok)).status_code == 403


# 10) Denetim kaydı yetkisiz kullanıcı tarafından değiştirilemiyor (Editör & Onaylayıcı + DB tetikleyicisi)
def test_10_audit_log_immutable_at_api_and_db_layers(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]

    # Editör denetim kayıtlarını okuyamaz, değiştiremez, silemez (403)
    assert client.get("/api/rbac/audit", headers=_auth_headers(ed_tok)).status_code == 403
    assert client.delete("/api/rbac/audit", headers=_auth_headers(ed_tok)).status_code == 403
    assert client.patch("/api/rbac/audit", headers=_auth_headers(ed_tok)).status_code == 403
    assert client.put("/api/rbac/audit", headers=_auth_headers(ed_tok)).status_code == 403

    # Onaylayıcı okuyabilir ama değiştiremez/silemez (403)
    assert client.get("/api/rbac/audit", headers=_auth_headers(app_tok)).status_code == 200
    assert client.delete("/api/rbac/audit", headers=_auth_headers(app_tok)).status_code == 403
    assert client.patch("/api/rbac/audit", headers=_auth_headers(app_tok)).status_code == 403

    # Yönetici de API üzerinden denetim kaydını silemez/değiştiremez (403)
    assert client.delete("/api/rbac/audit", headers=_auth_headers(admin_tok)).status_code == 403

    # Veritabanı tetikleyicisi (SQLite trigger) doğrudan UPDATE ve DELETE'i engellemeli
    con = sqlite3.connect(rbac_env["db_file"])
    try:
        with pytest.raises(sqlite3.IntegrityError, match="değiştirilemez"):
            con.execute("UPDATE audit_log SET reason = 'tahrif' WHERE seq = 1")
        with pytest.raises(sqlite3.IntegrityError, match="silinemez"):
            con.execute("DELETE FROM audit_log WHERE seq = 1")
    finally:
        con.close()


# 11) Oturum ve parola güvenliği doğrulanıyor (scrypt, başarısız giriş, TTL süresi, HttpOnly/SameSite, devre dışı kullanıcı)
def test_11_password_hashing_session_ttl_cookie_and_revocation(rbac_env):
    client = rbac_env["client"]

    # scrypt parametreleri ve tuz benzersizliği
    h1 = panel_rbac.hash_password("StrongPass!2026")
    h2 = panel_rbac.hash_password("StrongPass!2026")
    assert h1.startswith("scrypt$16384$8$1$")
    assert h1 != h2  # benzersiz rastgele tuz
    assert panel_rbac.verify_password("StrongPass!2026", h1) is True
    assert panel_rbac.verify_password("WrongPass!2026", h1) is False

    # Başarısız giriş: var olmayan kullanıcı ile yanlış parola aynı 401 mesajını döner (kullanıcı sayımı sızdırmaz)
    bad_pw = client.post("/api/auth/login", json={"username": "editor1", "password": "WrongPassword!"})
    bad_user = client.post("/api/auth/login", json={"username": "no_such_user", "password": "WrongPassword!"})
    assert bad_pw.status_code == 401
    assert bad_user.status_code == 401
    assert bad_pw.json()["detail"] == bad_user.json()["detail"]

    # Başarılı giriş: HttpOnly ve SameSite=lax çerez kontrolü + güvenlik başlıkları
    login_res = client.post("/api/auth/login", json={"username": "editor1", "password": "EditorPass!2026"})
    assert login_res.status_code == 200
    set_cookie = login_res.headers.get("set-cookie", "")
    assert "agro_session=" in set_cookie
    assert "httponly" in set_cookie.lower()
    assert "samesite=lax" in set_cookie.lower()
    assert login_res.headers.get("x-content-type-options") == "nosniff"
    assert login_res.headers.get("x-frame-options") == "DENY"
    assert "no-store" in login_res.headers.get("cache-control", "")

    ed_tok = login_res.json()["token"]

    # Çıkış (logout) sonrası aynı token geçersiz olmalı (401)
    assert client.post("/api/auth/logout", headers=_auth_headers(ed_tok)).status_code == 200
    assert client.get("/api/auth/me", headers=_auth_headers(ed_tok)).status_code == 401

    # Oturum TTL süresi dolduğunda token reddedilmeli (401)
    sess = panel_rbac.authenticate_and_create_session("editor1", "EditorPass!2026", ttl_seconds=60)
    expired_iso = (
        (datetime.now(timezone.utc) - timedelta(seconds=10)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    )
    con = sqlite3.connect(rbac_env["db_file"])
    try:
        con.execute("UPDATE sessions SET expires_at = ?", (expired_iso,))
        con.commit()
    finally:
        con.close()
    assert client.get("/api/auth/me", headers=_auth_headers(sess["token"])).status_code == 401

    # Devre dışı bırakılan kullanıcının aktif oturumu anında iptal edilmeli (401) ve yeniden girişi 403 almalı
    live_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]
    assert client.get("/api/auth/me", headers=_auth_headers(live_tok)).status_code == 200
    client.patch(
        "/api/rbac/users/editor1/status",
        headers=_auth_headers(admin_tok),
        json={"is_active": False, "reason": "Güvenlik testi"},
    )
    assert client.get("/api/auth/me", headers=_auth_headers(live_tok)).status_code == 401
    assert client.post("/api/auth/login", json={"username": "editor1", "password": "EditorPass!2026"}).status_code == 403

    # Geriye dönük X-Admin-Token uyumluluğu korunmalı
    me_legacy = client.get("/api/auth/me", headers={"X-Admin-Token": rbac_env["admin_token"]})
    assert me_legacy.status_code == 200
    assert me_legacy.json()["user"]["role"] == "yonetici"
    assert me_legacy.json()["user"]["auth_type"] == "admin_token"


# 12) Çerez tabanlı yazma isteklerinde CSRF koruması (A3)
def test_12_csrf_protection_on_cookie_mutations(rbac_env):
    client = rbac_env["client"]
    login_res = client.post("/api/auth/login", json={"username": "editor1", "password": "EditorPass!2026"})
    assert login_res.status_code == 200
    body = login_res.json()
    sess_tok = body["token"]
    csrf_tok = body["csrf_token"]
    assert csrf_tok

    cookie_hdr = {"Cookie": f"agro_session={sess_tok}; agro_csrf={csrf_tok}"}

    # GET isteği CSRF gerektirmez (salt okunur)
    assert client.get("/api/auth/me", headers=cookie_hdr).status_code == 200

    # Çerezle POST + CSRF başlığı yok -> 403
    no_csrf = client.post("/api/rbac/contents", headers=cookie_hdr, json=_sample_content())
    assert no_csrf.status_code == 403

    # Çerezle POST + farklı Origin -> 403
    bad_origin = client.post(
        "/api/rbac/contents",
        headers={**cookie_hdr, "X-CSRF-Token": csrf_tok, "Host": "127.0.0.1:8000", "Origin": "https://evil.example"},
        json=_sample_content(),
    )
    assert bad_origin.status_code == 403

    # Çerezle POST + geçerli X-CSRF-Token + aynı Origin -> 200
    ok_res = client.post(
        "/api/rbac/contents",
        headers={**cookie_hdr, "X-CSRF-Token": csrf_tok, "Host": "127.0.0.1:8000", "Origin": "http://127.0.0.1:8000"},
        json=_sample_content(),
    )
    assert ok_res.status_code == 200, ok_res.text


# 13) Secure cookie bayrağı: istemci X-Forwarded-Proto başlığına körü körüne güvenilmez (A4)
def test_13_secure_cookie_flag_explicit_config_and_untrusted_proxy_ignored(rbac_env, monkeypatch):
    client = rbac_env["client"]
    monkeypatch.delenv("PANEL_COOKIE_SECURE", raising=False)
    monkeypatch.delenv("PANEL_TRUST_PROXY_PROTO", raising=False)

    # Güvenilmeyen istemci başlığı tek başına Secure bayrağını değiştiremez
    r1 = client.post(
        "/api/auth/login",
        headers={"X-Forwarded-Proto": "https"},
        json={"username": "editor1", "password": "EditorPass!2026"},
    )
    assert r1.status_code == 200
    assert "; secure" not in r1.headers.get("set-cookie", "").lower()

    # Açık PANEL_COOKIE_SECURE=1 yapılandırması Secure bayrağını zorunlu kılar
    monkeypatch.setenv("PANEL_COOKIE_SECURE", "1")
    r2 = client.post("/api/auth/login", json={"username": "editor1", "password": "EditorPass!2026"})
    assert r2.status_code == 200
    assert "; secure" in r2.headers.get("set-cookie", "").lower()

    # PANEL_COOKIE_SECURE kaldırılıp PANEL_TRUST_PROXY_PROTO=1 verilirse X-Forwarded-Proto=https kabul edilir
    monkeypatch.delenv("PANEL_COOKIE_SECURE", raising=False)
    monkeypatch.setenv("PANEL_TRUST_PROXY_PROTO", "1")
    r3 = client.post(
        "/api/auth/login",
        headers={"X-Forwarded-Proto": "https"},
        json={"username": "editor1", "password": "EditorPass!2026"},
    )
    assert r3.status_code == 200
    assert "; secure" in r3.headers.get("set-cookie", "").lower()


# 14) Login hız sınırlaması (hesap ve istemci bazlı) — hesap varlığı sızdırılmaz (A5)
def test_14_login_rate_limit_client_and_account_without_user_enumeration(rbac_env, monkeypatch):
    client = rbac_env["client"]
    monkeypatch.setenv("PANEL_LOGIN_MAX_FAILS_ACCOUNT", "3")
    monkeypatch.setenv("PANEL_LOGIN_MAX_FAILS_CLIENT", "5")

    # Var olan ve var olmayan hesaplar aynı 401 mesajı ve aynı 429 hız sınırına tabi olmalı
    msgs = set()
    for _ in range(3):
        r = client.post("/api/auth/login", json={"username": "editor1", "password": "WrongPassword!"})
        assert r.status_code == 401
        msgs.add(r.json()["detail"])
    throttled_existing = client.post("/api/auth/login", json={"username": "editor1", "password": "EditorPass!2026"})
    assert throttled_existing.status_code == 429

    # İstemci sınırı (5) başka hesap denemelerinde de devreye girmeli
    for _ in range(2):
        r = client.post("/api/auth/login", json={"username": "unknown_acc", "password": "WrongPassword!"})
        assert r.status_code == 401
        msgs.add(r.json()["detail"])
    assert len(msgs) == 1  # Hesap varlığı sızdırılmadı
    throttled_client = client.post("/api/auth/login", json={"username": "onay1", "password": "OnayPass!2026"})
    assert throttled_client.status_code == 429


# 15) Rol değişikliğinde kullanıcının mevcut aktif oturumları anında iptal edilir (A6)
def test_15_role_change_immediately_revokes_active_sessions(rbac_env):
    client = rbac_env["client"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]

    assert client.get("/api/auth/me", headers=_auth_headers(ed_tok)).status_code == 200
    changed = client.patch(
        "/api/rbac/users/editor1/role",
        headers=_auth_headers(admin_tok),
        json={"role": "onaylayici", "reason": "Rol değişikliği oturum iptal testi"},
    )
    assert changed.status_code == 200
    # Eski oturum anında geçersiz olmalı (401)
    assert client.get("/api/auth/me", headers=_auth_headers(ed_tok)).status_code == 401


# 16) Yatay taslak sahipliği: Editör B, Editör A'nın taslağını düzenleyemez; Yönetici düzenleyebilir (B1)
def test_16_horizontal_draft_ownership_blocks_other_editor_allows_admin(rbac_env):
    client = rbac_env["client"]
    panel_rbac.create_user(
        username="editor2",
        full_name="İkinci Editör",
        password="Editor2Pass!2026",
        role="editor",
    )
    ed1_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    ed2_tok = rbac_env["login"]("editor2", "Editor2Pass!2026")["token"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]

    cid = client.post("/api/rbac/contents", headers=_auth_headers(ed1_tok), json=_sample_content()).json()["id"]

    # Editör 2 düzenleyemez ve onaya gönderemez (403)
    assert client.put(f"/api/rbac/contents/{cid}", headers=_auth_headers(ed2_tok), json={"title": "Yatay erişim"}).status_code == 403
    assert client.post(f"/api/rbac/contents/{cid}/submit", headers=_auth_headers(ed2_tok), json={}).status_code == 403

    # Yönetici düzenleyebilir ve denetim kaydına sahip bilgisi düşer
    ok = client.put(
        f"/api/rbac/contents/{cid}",
        headers=_auth_headers(admin_tok),
        json={"title": "Yönetici düzeltmesi", "note": "Acil düzeltme"},
    )
    assert ok.status_code == 200
    assert any("taslak sahibi: editor1" in a["reason"] for a in ok.json()["audit_trail"])


# 17) Eski /drafts/{id}/transition uç noktasında rol yetkisi ve devre dışı bırakma (B2)
def test_17_legacy_drafts_transition_enforces_role_and_disable_flag(rbac_env, tmp_path, monkeypatch):
    client = rbac_env["client"]
    monkeypatch.setenv("WORKFLOW_DB", str(tmp_path / "legacy_workflow.sqlite3"))
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]
    app_tok = rbac_env["login"]("onay1", "OnayPass!2026")["token"]
    ed_tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]

    from app.core import CONFIG

    rec = client.post(
        "/drafts",
        headers=_auth_headers(admin_tok),
        json={
            "title": "Eski Kuyruk Testi",
            "url": "https://www.fao.org/test-legacy",
            "category": CONFIG["categories"][0],
            "region": "Türkiye",
            "published": "2026-12-20",
            "summary": "Özet metin",
        },
    )
    assert rec.status_code == 200, rec.text
    rid = rec.json()["id"]
    assert client.post(f"/drafts/{rid}/transition", headers=_auth_headers(admin_tok), json={"action": "review"}).status_code == 200

    # Editör rolü eski uç noktada da onaylayamaz
    editor_app = client.post(
        f"/drafts/{rid}/transition",
        headers=_auth_headers(ed_tok),
        json={
            "action": "approve",
            "note": "editör onayı",
            "evidence": ["https://www.fao.org/1", "https://www.tarimorman.gov.tr/2"],
        },
    )
    assert editor_app.status_code == 403

    # Yönetici kendi oluşturduğu kaydı eski uç noktadan onaylayabilir
    self_app = client.post(
        f"/drafts/{rid}/transition",
        headers=_auth_headers(admin_tok),
        json={
            "action": "approve",
            "note": "kendi onayım",
            "evidence": ["https://www.fao.org/1", "https://www.tarimorman.gov.tr/2"],
        },
    )
    assert self_app.status_code == 200, self_app.text

    # Ayrı onaylayıcı da onay yetkisini kullanabilir; kayıt zaten onaylıysa iş akışı kuralı geçerlidir
    other_rec = client.post(
        "/drafts",
        headers=_auth_headers(admin_tok),
        json={
            "title": "Eski Kuyruk Onaylayıcı",
            "url": "https://www.fao.org/test-legacy-2",
            "category": CONFIG["categories"][0],
            "region": "Türkiye",
            "published": "2026-12-20",
            "summary": "Özet metin",
        },
    )
    assert other_rec.status_code == 200, other_rec.text
    other_id = other_rec.json()["id"]
    assert client.post(f"/drafts/{other_id}/transition", headers=_auth_headers(admin_tok), json={"action": "review"}).status_code == 200
    other_app = client.post(
        f"/drafts/{other_id}/transition",
        headers=_auth_headers(app_tok),
        json={
            "action": "approve",
            "note": "doğrulandı",
            "evidence": ["https://www.fao.org/1", "https://www.tarimorman.gov.tr/2"],
        },
    )
    assert other_app.status_code == 200, other_app.text

    # DISABLE_LEGACY_WORKFLOW=1 ile eski uç nokta güvenli biçimde kapatılabilmeli (410)
    monkeypatch.setenv("DISABLE_LEGACY_WORKFLOW", "1")
    disabled = client.post(f"/drafts/{other_id}/transition", headers=_auth_headers(app_tok), json={"action": "reject"})
    assert disabled.status_code == 410


# 18) scrypt üst parola uzunluk sınırı (DoS koruması) (B3)
def test_18_password_max_length_dos_guard():
    huge = "A" * (panel_rbac.MAX_PASSWORD_LEN + 1)
    with pytest.raises(panel_rbac.RbacError) as exc_info:
        panel_rbac.hash_password(huge)
    assert exc_info.value.status_code == 422

    valid_hash = panel_rbac.hash_password("NormalPass!2026")
    assert panel_rbac.verify_password(huge, valid_hash) is False
    assert panel_rbac.verify_password("NormalPass!2026", valid_hash) is True


# 19) Üretimde statik X-Admin-Token kısıtlaması (B5)
def test_19_static_admin_token_restricted_in_production_and_env_gate(rbac_env, monkeypatch):
    client = rbac_env["client"]
    hdr = {"X-Admin-Token": rbac_env["admin_token"]}

    # Açık izinle (fixture: ALLOW_LEGACY_ADMIN_TOKEN=1) test ortamında çalışır
    assert client.get("/api/auth/me", headers=hdr).status_code == 200

    # Varsayılan KAPALI: izin değişkeni yoksa statik anahtar reddedilir (401)
    monkeypatch.delenv("ALLOW_LEGACY_ADMIN_TOKEN", raising=False)
    assert client.get("/api/auth/me", headers=hdr).status_code == 401
    monkeypatch.setenv("ALLOW_LEGACY_ADMIN_TOKEN", "1")

    # PANEL_ENV=production iken açık izin olmadan reddedilir (401)
    monkeypatch.setenv("PANEL_ENV", "production")
    monkeypatch.delenv("ALLOW_LEGACY_ADMIN_TOKEN", raising=False)
    assert client.get("/api/auth/me", headers=hdr).status_code == 401

    # Açıkça ALLOW_LEGACY_ADMIN_TOKEN=0 verilirse her ortamda reddedilir (401)
    monkeypatch.delenv("PANEL_ENV", raising=False)
    monkeypatch.setenv("ALLOW_LEGACY_ADMIN_TOKEN", "0")
    assert client.get("/api/auth/me", headers=hdr).status_code == 401


# 20) Süresi dolmuş / iptal edilmiş oturumların kontrollü temizliği (B6)
def test_20_expired_session_pruning_preserves_audit(rbac_env):
    client = rbac_env["client"]
    admin_tok = rbac_env["login"]("yonetici1", "YoneticiPass!2026")["token"]
    old_sess = panel_rbac.authenticate_and_create_session("editor1", "EditorPass!2026", ttl_seconds=60)
    old_iso = (
        (datetime.now(timezone.utc) - timedelta(days=15)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    )
    con = sqlite3.connect(rbac_env["db_file"])
    try:
        con.execute(
            "UPDATE sessions SET expires_at = ? WHERE token_hash = ?",
            (old_iso, panel_rbac._hash_token(old_sess["token"])),
        )
        con.commit()
    finally:
        con.close()

    pruned = client.post("/api/rbac/sessions/prune?retention_days=7", headers=_auth_headers(admin_tok))
    assert pruned.status_code == 200
    assert pruned.json()["removed"] >= 1
    # Denetim kayıtları korunmuş ve temizlik işlemi de kaydedilmiş olmalı
    audits = client.get("/api/rbac/audit", headers=_auth_headers(admin_tok)).json()["items"]
    assert any(a["action_type"] == "sessions_prune" for a in audits)


def test_duplicate_content_id_returns_409_not_500(rbac_env):
    """Yerel canlı test (21 Aralık 2026): istemcinin verdiği kimlik çakışınca sunucu 500 veriyordu."""
    client = rbac_env["client"]
    tok = rbac_env["login"]("editor1", "EditorPass!2026")["token"]
    ilk = client.post("/api/rbac/contents", headers=_auth_headers(tok), json={**_sample_content(), "id": "cnt_sabit"})
    assert ilk.status_code == 200
    ikinci = client.post("/api/rbac/contents", headers=_auth_headers(tok), json={**_sample_content(), "id": "cnt_sabit"})
    assert ikinci.status_code == 409
    assert "zaten kullanılıyor" in ikinci.json()["detail"]
