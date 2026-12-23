"""NanoGPT bağlantısı: kapalı durur, model adı açıkça istenir, izinsiz çağrılmaz (ağ yok)."""
import json

import pytest

from app import model_draft as md, model_router as r

ENV = {"DEEPSEEK_API_KEY": "d", "NANOGPT_API_KEY": "gizli", "MODEL_ORDER": "deepseek,nanogpt"}


def test_kapali_durur_acilsa_da_izin_ister(monkeypatch):
    monkeypatch.delenv("MODEL_KAPALI", raising=False)
    assert r.order(ENV | {"PAID_PROVIDERS": "deepseek,nanogpt"}) == ["deepseek"]
    monkeypatch.setenv("MODEL_KAPALI", "")
    assert r.order(ENV | {"PAID_PROVIDERS": "deepseek"}) == ["deepseek"]
    assert r.order(ENV | {"PAID_PROVIDERS": "deepseek,nanogpt"}) == ["deepseek", "nanogpt"]
    assert "nanogpt" not in r.DEFAULT_ORDER + r.AUTONOMOUS_ORDER + r.DENETCILER


def test_model_adi_yoksa_istek_gitmez(monkeypatch):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.delenv("NANOGPT_MODEL", raising=False)
    with pytest.raises(RuntimeError, match="not configured"):
        md.nanogpt({}, post=lambda *a, **k: pytest.fail("istek gitti"))


def test_istek_ve_cevap(monkeypatch, capsys):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.setenv("NANOGPT_MODEL", "x/y")
    giden = {}

    def post(url, body, headers, timeout):
        giden.update(url=url, body=body, headers=headers)
        return {"choices": [{"message": {"content": '```json\n{"a": 1}\n```'}}]}
    assert json.loads(md.nanogpt({"k": 1}, system="yönerge", post=post)) == {"a": 1}
    assert giden["url"] == "https://nano-gpt.com/api/v1/chat/completions" and giden["body"]["model"] == "x/y"
    assert giden["body"]["messages"][0]["content"] == "yönerge" and giden["headers"]["Authorization"] == "Bearer gizli"
    assert "gizli" not in capsys.readouterr().out
    for bozuk in ({}, {"choices": [{"message": {"content": "metin"}}]}):
        with pytest.raises(RuntimeError):
            md.nanogpt({}, post=lambda *a, **k: bozuk)
