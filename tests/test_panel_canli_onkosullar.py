"""Panelin canlıya alınması, Aşama 0 önkoşulları (docs/PANEL_CANLIYA_ALMA.md, #554 incelemesi; 21 Aralık 2026).

Son yönetici koruması, ilk yönetici komutu, kayıtsız kullanıcıda sabit süreli doğrulama, kaynak doğrulama ayarının
onayda uygulanması, statik yönetici anahtarının varsayılan kapalı olması, tünel arkasında istemci adresi ve CSRF kökeni.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from app import panel_rbac as r

KOK = Path(__file__).resolve().parents[1]


@pytest.fixture()
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "rbac.sqlite3"))
    return tmp_path


def _yonetici():
    return r.Actor("sys", "sistem", "Sistem", "yonetici", "test")


def test_son_yonetici_dusurulemez_pasiflestirilemez_ikincisi_varken_olur(db):
    a = r.ilk_yonetici_olustur(username="admin1", full_name="A", password="Parola!2026")
    ben = r.Actor(a["id"], "admin1", "A", "yonetici", "session")
    with pytest.raises(r.RbacError) as e:
        r.update_user_role(ben, "admin1", "editor")
    assert e.value.status_code == 409
    with pytest.raises(r.RbacError) as e:
        r.set_user_active(ben, "admin1", False)
    assert e.value.status_code == 409
    r.create_user(username="admin2", full_name="B", password="Parola!2026", role="yonetici", actor=ben)
    assert r.update_user_role(ben, "admin1", "editor")["role"] == "editor"
    # admin2 artık son yönetici
    with pytest.raises(r.RbacError):
        r.set_user_active(_yonetici(), "admin2", False)


def test_ilk_yonetici_yalniz_yoneticisizken_ve_denetime_yazilir(db):
    r.ilk_yonetici_olustur(username="ilk", full_name="İlk", password="Parola!2026")
    with pytest.raises(r.RbacError) as e:
        r.ilk_yonetici_olustur(username="ikinci", full_name="İki", password="Parola!2026")
    assert e.value.status_code == 409
    kayit = [x for x in r.list_audit_log(_yonetici()) if x.get("action_type") == "user_create"]
    assert len(kayit) == 1 and kayit[0]["actor_username"] == "bootstrap"


def test_ilk_yonetici_komutu_parolayi_terminal_disindan_almaz(db):
    env = {**os.environ, "PYTHONPATH": str(KOK), "PANEL_RBAC_DB": str(db / "cli.sqlite3")}
    p = subprocess.run([sys.executable, "-m", "app.panel_rbac", "ilk-yonetici", "--kullanici", "x1",
                        "--ad-soyad", "X"], input="Parola!2026\nParola!2026\n", cwd=KOK, env=env,
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 2 and "etkileşimli" in p.stderr


def test_kayitsiz_kullanicida_da_scrypt_calisir(db, monkeypatch):
    cagri = []
    gercek = r.verify_password
    monkeypatch.setattr(r, "verify_password", lambda pw, h: cagri.append(h) or gercek(pw, h))
    with pytest.raises(r.RbacError) as e:
        r.authenticate_and_create_session("olmayan", "Parola!2026", client_ip="1.1.1.1")
    assert e.value.status_code == 401
    assert len(cagri) == 1 and cagri[0].startswith("scrypt$")


def test_kaynak_dogrulama_ayari_onayda_uygulanir(db):
    y = _yonetici()
    r.create_user(username="ed1", full_name="E", password="Parola!2026", role="editor", actor=y)
    r.create_user(username="on1", full_name="O", password="Parola!2026", role="onaylayici", actor=y)
    ed = r.Actor("e", "ed1", "E", "editor", "s")
    on = r.Actor("o", "on1", "O", "onaylayici", "s")
    r.update_system_settings(y, {"require_source_verification_for_approval": True})
    c = r.create_content(ed, {"title": "t"})
    r.submit_for_approval(ed, c["id"])
    with pytest.raises(r.RbacError) as e:
        r.approve_content(on, c["id"])
    assert e.value.status_code == 409
    assert r.approve_content(on, c["id"], source_verification="dogrulandi")["status"] == "onaylandi"


# --- api.py (FastAPI gerektirir) ---------------------------------------------------------------------------

def _istek(host, headers=None):
    h = {k.lower(): v for k, v in (headers or {}).items()}
    return SimpleNamespace(client=SimpleNamespace(host=host), headers=h,
                           url=SimpleNamespace(netloc="127.0.0.1:8790"), method="POST", cookies={})


def test_statik_anahtar_varsayilan_kapali(monkeypatch):
    api = pytest.importorskip("app.api")
    for k in ("ALLOW_LEGACY_ADMIN_TOKEN", "PANEL_ENV", "AGRO_ENV"):
        monkeypatch.delenv(k, raising=False)
    assert api._legacy_admin_token_allowed() is False
    monkeypatch.setenv("ALLOW_LEGACY_ADMIN_TOKEN", "1")
    assert api._legacy_admin_token_allowed() is True
    monkeypatch.setenv("PANEL_ENV", "production")
    assert api._legacy_admin_token_allowed() is False


def test_istemci_adresi_cf_basligi_yalniz_yerel_vekilden_ve_acik_ayarla(monkeypatch):
    api = pytest.importorskip("app.api")
    cf = {"CF-Connecting-IP": "203.0.113.7"}
    monkeypatch.delenv("PANEL_TRUST_CF", raising=False)
    assert api._client_ip(_istek("127.0.0.1", cf)) == "127.0.0.1"
    monkeypatch.setenv("PANEL_TRUST_CF", "1")
    assert api._client_ip(_istek("127.0.0.1", cf)) == "203.0.113.7"
    assert api._client_ip(_istek("198.51.100.9", cf)) == "198.51.100.9"  # dışarıdan gelen başlık sayılmaz
    assert api._client_ip(_istek("127.0.0.1", {"CF-Connecting-IP": "1.2.3.4; DROP"})) == "127.0.0.1"


def test_csrf_koken_genel_adresle(monkeypatch):
    api = pytest.importorskip("app.api")
    monkeypatch.setenv("PANEL_PUBLIC_ORIGIN", "https://panel.example.org")
    assert api._beklenen_koken(_istek("127.0.0.1", {"Host": "127.0.0.1:8790"})) == "panel.example.org"
    monkeypatch.delenv("PANEL_PUBLIC_ORIGIN")
    assert api._beklenen_koken(_istek("127.0.0.1", {"Host": "127.0.0.1:8790"})) == "127.0.0.1:8790"


# --- Sunucu kurulumu: systemd birimi, bootstrap adımları, tünel kuralı (Aşama 1 ve 3) ---------------------

BIRIM = (KOK / "deploy/systemd/agroengine-panel.service").read_text(encoding="utf-8")
BOOT = (KOK / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
WF = (KOK / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")


def test_panel_birimi_yalniz_yerel_ayri_kullanici_ve_guvenli_ortam():
    assert "--host 127.0.0.1 --port 8790 --workers 1" in BIRIM and "0.0.0.0" not in BIRIM
    assert "User=agroengine-panel" in BIRIM and "StateDirectoryMode=0700" in BIRIM
    for satir in ("PANEL_ENV=production", "ALLOW_LEGACY_ADMIN_TOKEN=0", "DISABLE_LEGACY_WORKFLOW=1",
                  "PANEL_COOKIE_SECURE=1", "PANEL_TRUST_CF=1", "PUBLISH_BRIDGE=off",
                  "AGROENGINE_RESEARCH_DB=/var/lib/agroengine/snapshot/research-readonly.duckdb"):
        assert f"Environment={satir}" in BIRIM, satir
    assert "ADMIN_TOKEN=" not in BIRIM.replace("ALLOW_LEGACY_ADMIN_TOKEN=0", "")
    for koruma in ("ProtectSystem=strict", "NoNewPrivileges=yes", "ReadOnlyPaths=/var/lib/agroengine/snapshot"):
        assert koruma in BIRIM


def test_bootstrap_panel_adimlari_ve_ortam_dosyasi_tek_anahtar():
    assert "panel-setup) panel_setup ;;" in BOOT and "panel-status) panel_status ;;" in BOOT
    kurulum = BOOT[BOOT.index("panel_setup() {"):BOOT.index("panel_yonetici_sayisi() {")]
    assert "panel_env_denetle" in kurulum and "mza_tunnel_ingress.py" in kurulum
    assert "127\\.0\\.0\\.1:8790" in kurulum and "systemctl stop agroengine-panel.service" in kurulum
    assert '"PANEL_PUBLIC_ORIGIN": r"https://[a-z0-9.-]+"' in BOOT  # panel.env: köken + isteğe bağlı PANEL_CF_ACCESS_*
    # İlk yönetici parolası iş akışından geçmez; yalnız sunucuda etkileşimli komut önerilir
    assert "ilk-yonetici" in BOOT and "getpass" not in WF and "ilk-yonetici" not in WF


def test_is_akisi_panel_ortamini_yalniz_mainde_ve_dogrulanmis_adresle_yazar():
    assert "panel-setup, panel-status]" in WF
    adim = WF[WF.index("- name: Panel ortamını sunucuya yaz"):]
    adim = adim[:adim.index("- name:", 10)]
    assert "inputs.step == 'panel-setup' && github.ref == 'refs/heads/main'" in adim
    assert "^https://[a-z0-9.-]+$" in adim and "vars.PANEL_PUBLIC_ORIGIN" in adim
    assert "secrets." not in adim


def _ingress():
    import importlib.util
    spec = importlib.util.spec_from_file_location("ti", KOK / "scripts/server/mza_tunnel_ingress.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_tunel_panel_kuralini_yalniz_alan_adiyla_kabul_eder():
    mod = _ingress()
    mod.kurallari_denetle([{"service": "http://127.0.0.1:8788"}, {"service": "http_status:404"}])
    mod.kurallari_denetle([{"hostname": "kopru.ornek", "service": "http://127.0.0.1:8788"},
                           {"hostname": "panel.ornek", "service": "http://127.0.0.1:8790"},
                           {"service": "http_status:404"}])
    with pytest.raises(SystemExit, match="alan adıyla"):
        mod.kurallari_denetle([{"service": "http://127.0.0.1:8788"}, {"service": "http://127.0.0.1:8790"},
                               {"service": "http_status:404"}])
    # Yalnız AgroEngine (21 Aralık 2026): panel tek başına, alan adıyla geçer; alan adsız geçmez.
    mod.kurallari_denetle([{"hostname": "panel.ornek", "service": "http://127.0.0.1:8790"},
                           {"service": "http_status:404"}])
    with pytest.raises(SystemExit, match="alan adıyla"):
        mod.kurallari_denetle([{"service": "http://127.0.0.1:8790"}, {"service": "http_status:404"}])
    for kotu in (["http://127.0.0.1:8788", "http://127.0.0.1:8791", "http_status:404"],
                 ["http://127.0.0.1:8788", "http://127.0.0.1:8765", "http_status:404"]):
        with pytest.raises(SystemExit):
            mod.kurallari_denetle([{"hostname": "h", "service": s} for s in kotu[:-1]] + [{"service": kotu[-1]}])
