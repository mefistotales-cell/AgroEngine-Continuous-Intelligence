"""Yalnız AgroEngine panel kurulumu (21 Aralık 2026): panel-setup MZA-Research-Core ve bridge-setup istemez.

Anlık görüntü AgroEngine'in kendi arşivinden alınır, tünel kurulur; panel 127.0.0.1:8790, yayın kapalı, RBAC açık.
Tünel girişi panel (8790, alan adıyla) + 404 kabul eder; köprü (8788) isteğe bağlıdır; 8765/8888/0.0.0.0 yasak.
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
BOOT = (KOK / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
WF = (KOK / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")


def _fn(ad: str) -> str:
    bas = BOOT.index(f"{ad}() {{")
    return BOOT[bas:BOOT.index("\n}\n", bas)]


def _ingress():
    spec = importlib.util.spec_from_file_location("ti_standalone", KOK / "scripts/server/mza_tunnel_ingress.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_panel_setup_mza_research_core_istemez():
    kurulum = _fn("panel_setup")
    hazirlik = _fn("panel_tunel_ve_anlik_goruntu") + _fn("tunel_ortam_denetle")
    for parca in (kurulum, hazirlik):
        assert "mza_read_api" not in parca
        assert "mza-research-core" not in parca
        assert "MZA_APP_ROOT" not in parca
        assert "agroengine-mza-read" not in parca
        assert "bridge_env_denetle" not in parca
        assert "mza-read.env" not in parca
    assert "önce bridge-setup" not in kurulum
    assert "panel_tunel_ve_anlik_goruntu" in kurulum and "panel_tunel_baslat" in kurulum


def test_panel_setup_anlik_goruntu_zamanlayici_ve_tunel_kurar():
    hazirlik = _fn("panel_tunel_ve_anlik_goruntu")
    assert "refresh_mza_snapshot.sh" in hazirlik and "runuser -u agroengine" in hazirlik
    assert "agroengine-mza-snapshot.timer" in hazirlik
    assert "cloudflared.service" in hazirlik
    assert "pkg.cloudflare.com/cloudflared" in hazirlik
    baslat = _fn("panel_tunel_baslat")
    assert "systemctl restart cloudflared.service" in baslat and "is-active -q cloudflared.service" in baslat


def test_panel_setup_guvenlik_degismezleri_korunur():
    kurulum = _fn("panel_setup")
    assert "127\\.0\\.0\\.1:8790" in kurulum
    assert 'b.get("publish_enabled") is False and b.get("rbac_enabled") is True' in kurulum
    assert "mza_tunnel_ingress.py" in kurulum
    assert "0\\.0\\.0\\.0|8765|8888" in kurulum
    denetim = _fn("tunel_ortam_denetle")
    assert '"600"' in denetim and "cat /etc/agroengine/cloudflared.env" not in denetim
    birim = (KOK / "deploy/systemd/cloudflared.service").read_text(encoding="utf-8")
    assert "--token" not in birim and "EnvironmentFile=/etc/agroengine/cloudflared.env" in birim
    # Anlık görüntü betiği yalnız AgroEngine arşivini okur
    snap = (KOK / "scripts/server/refresh_mza_snapshot.sh").read_text(encoding="utf-8")
    assert "/var/lib/agroengine/research.duckdb" in snap and "mza-research-core" not in snap


def test_is_akisi_panel_setup_tunel_jetonunu_yazar_mza_okuma_ortami_yazmaz():
    adim = WF[WF.index("- name: Tünel ortamını sunucuya yaz (panel-setup"):]
    adim = adim[:adim.index("- name:", 10)]
    assert "inputs.step == 'panel-setup' && github.ref == 'refs/heads/main'" in adim
    assert "mza_bridge_env.py tunnel" in adim and "mza_bridge_env.py read" not in adim
    assert "mza-read.env.new" not in adim and "MZA_READ_TOKEN" not in adim
    assert "cloudflared.env" in adim and "chmod 600" in adim
    assert 'echo "$CF_TUNNEL_TOKEN"' not in adim


def test_panel_status_tunel_ve_anlik_goruntuyu_yalniz_okur():
    durum = _fn("panel_status")
    assert "cloudflared.service" in durum and "research-readonly.duckdb" in durum
    assert "systemctl restart" not in durum and "systemctl stop" not in durum
    assert "cat /etc/agroengine" not in durum


@pytest.mark.parametrize(
    "kurallar",
    [
        [{"hostname": "panel.ornek", "service": "http://127.0.0.1:8790"}, {"service": "http_status:404"}],
        [{"service": "http://127.0.0.1:8788"}, {"service": "http_status:404"}],
        [
            {"hostname": "panel.ornek", "service": "http://127.0.0.1:8790"},
            {"service": "http://127.0.0.1:8788"},
            {"service": "http_status:404"},
        ],
        [
            {"service": "http://127.0.0.1:8788"},
            {"hostname": "panel.ornek", "service": "http://127.0.0.1:8790"},
            {"service": "http_status:404"},
        ],
    ],
)
def test_tunel_girisi_panel_ve_istege_bagli_kopru(kurallar):
    _ingress().kurallari_denetle(kurallar)


@pytest.mark.parametrize(
    "kurallar",
    [
        [{"service": "http_status:404"}],
        [{"hostname": "p", "service": "http://127.0.0.1:8790"}],
        [{"hostname": "p", "service": "http://127.0.0.1:8790"}, {"service": "http_status:404"},
         {"service": "http://127.0.0.1:8790"}],
        [{"hostname": "p", "service": "http://127.0.0.1:8790"}, {"hostname": "p", "service": "http://127.0.0.1:8790"},
         {"service": "http_status:404"}],
        [{"service": "http://0.0.0.0:8790", "hostname": "p"}, {"service": "http_status:404"}],
        [{"service": "http://127.0.0.1:8765"}, {"service": "http_status:404"}],
        [{"service": "http://127.0.0.1:8888"}, {"service": "http_status:404"}],
        [{"hostname": "p", "service": "http://127.0.0.1:8790"}, {"service": "http://localhost:8790"},
         {"service": "http_status:404"}],
        [{"service": "http://127.0.0.1:8790"}],
    ],
)
def test_tunel_girisi_yasak_kurallar_durdurur(kurallar):
    with pytest.raises(SystemExit):
        _ingress().kurallari_denetle(kurallar)


def test_bridge_setup_geriye_uyumlu():
    kopru = _fn("bridge_setup")
    assert "bridge_env_denetle" in kopru and "agroengine-mza-read.service" in kopru
    assert re.search(r"bridge-setup\) bridge_setup ;;", BOOT)
