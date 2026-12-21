"""Yayın kapısı (editör, 16 Aralık 2026) iş akışına bağlı: scripts/server/yayin_kapisi.py ve server-bootstrap."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")

_spec = importlib.util.spec_from_file_location("yayin_kapisi", ROOT / "scripts/server/yayin_kapisi.py")
yk = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(yk)

DEPO = "sahip/depo"
MAIN = "a" * 40
ETIKET_SHA = "b" * 40


def sahte(yayinlar=None, commitler=None, karsilastirma="ahead"):
    yayinlar = {"v2026.12.21": {"draft": False, "prerelease": False}} if yayinlar is None else yayinlar
    commitler = {"v2026.12.21": ETIKET_SHA} if commitler is None else commitler
    cagrilar = []

    def getir(yol):
        cagrilar.append(yol)
        if "/releases/tags/" in yol:
            return yayinlar.get(yol.rsplit("/", 1)[1], {})
        if "/commits/" in yol:
            sha = commitler.get(yol.rsplit("/", 1)[1])
            return {"sha": sha} if sha else {}
        if "/compare/" in yol:
            return {"status": karsilastirma}
        raise AssertionError(yol)

    getir.cagrilar = cagrilar
    return getir


def test_published_release_on_main_with_editor_confirmation_opens_gate():
    assert yk.denetle("v2026.12.21", "v2026.12.21", DEPO, MAIN, sahte()) == ETIKET_SHA


def test_release_at_main_tip_needs_no_compare():
    getir = sahte(commitler={"v2026.12.21": MAIN})
    assert yk.denetle("v2026.12.21", "v2026.12.21", DEPO, MAIN, getir) == MAIN
    assert not any("/compare/" in c for c in getir.cagrilar)


@pytest.mark.parametrize(
    "etiket,onay,getir,mesaj",
    [
        ("", "", sahte(), "yayın etiketi yazılmalı"),
        ("archive-20261220-0844", "archive-20261220-0844", sahte(), "kod yayını etiketi değil"),
        ("veri-faostat", "veri-faostat", sahte(), "kod yayını etiketi değil"),
        ("main", "main", sahte(), "kod yayını etiketi değil"),
        ("v2026.12.22", "v2026.12.22", sahte(), "GitHub yayını yok"),
        ("v2026.12.21", "v2026.12.21", sahte(yayinlar={"v2026.12.21": {"draft": True}}), "taslak"),
        ("v2026.12.21", "v2026.12.21", sahte(yayinlar={"v2026.12.21": {"prerelease": True}}), "ön sürüm"),
        ("v2026.12.21", "v2026.12.21", sahte(commitler={}), "çözülemedi"),
        ("v2026.12.21", "v2026.12.21", sahte(karsilastirma="diverged"), "main'de değil"),
        ("v2026.12.21", "v2026.12.21", sahte(karsilastirma="behind"), "main'de değil"),
        ("v2026.12.21", "", sahte(), "editör onayı yok"),
        ("v2026.12.21", "EVET", sahte(), "editör onayı yok"),
    ],
)
def test_gate_stays_closed(etiket, onay, getir, mesaj):
    with pytest.raises(yk.KapiKapali, match=mesaj):
        yk.denetle(etiket, onay, DEPO, MAIN, getir)


def test_api_error_closes_gate(monkeypatch, capsys, tmp_path):
    def patlat(*a, **k):
        raise yk.urllib.error.URLError("yok")

    monkeypatch.setattr(yk.urllib.request, "urlopen", patlat)
    cikti = tmp_path / "out"
    for k, v in {"RELEASE": "v1", "CONFIRM": "v1", "GH_TOKEN": "x", "GITHUB_REPOSITORY": DEPO,
                 "MAIN_SHA": MAIN, "GITHUB_OUTPUT": str(cikti)}.items():
        monkeypatch.setenv(k, v)
    assert yk.main() == 1
    assert "Yayın kapısı kapalı" in capsys.readouterr().err
    assert not cikti.exists()


def test_main_writes_deploy_ref_only_when_open(monkeypatch, tmp_path):
    monkeypatch.setattr(yk, "_get", lambda yol, token: sahte()(yol))
    cikti = tmp_path / "out"
    for k, v in {"RELEASE": "v2026.12.21", "CONFIRM": "v2026.12.21", "GH_TOKEN": "x",
                 "GITHUB_REPOSITORY": DEPO, "MAIN_SHA": MAIN, "GITHUB_OUTPUT": str(cikti)}.items():
        monkeypatch.setenv(k, v)
    assert yk.main() == 0
    assert cikti.read_text() == f"deploy_ref={ETIKET_SHA}\n"


def _adim(ad):
    i = WORKFLOW.index(f"- name: {ad}")
    j = WORKFLOW.find("\n      - ", i + 1)
    return WORKFLOW[i: j if j != -1 else None]


def test_workflow_runs_gate_before_any_server_contact_on_deploy():
    kapi = WORKFLOW.index("- name: Yayın kapısı")
    for sonraki in ("- name: Sırları denetle", "- name: Anahtarı ve sunucu kimliğini hazırla",
                    "- name: Anahtarla bağlantı", "- name: Yapay zekâ anahtarlarını",
                    "- name: TÜİK API anahtarını", "- name: Adımı çalıştır"):
        assert kapi < WORKFLOW.index(sonraki), sonraki
    blok = _adim("Yayın kapısı")
    assert "id: yayin" in blok and "if: inputs.step == 'deploy'" in blok
    assert "python3 scripts/server/yayin_kapisi.py" in blok
    assert "RELEASE: ${{ inputs.release }}" in blok and "MAIN_SHA: ${{ github.sha }}" in blok
    assert "release:" in WORKFLOW.split("jobs:")[0]


def test_deploy_installs_release_commit_never_main_tip():
    blok = _adim("Adımı çalıştır")
    assert "YAYIN_SHA: ${{ steps.yayin.outputs.deploy_ref }}" in blok
    assert 'DEPLOY_REF=$KURULACAK' in blok and "DEPLOY_REF=$GITHUB_SHA" not in blok
    # deploy'da kapı çıktısı 40 haneli sha değilse çıkılır; main ucuna geri düşülmez.
    dal = blok[blok.index('if [ "$STEP" = "deploy" ]'):blok.index('KURULACAK="$YAYIN_SHA"')]
    assert "exit 1" in dal and "{40}" in dal
    assert not re.search(r"deploy_ref\s*\|\|", WORKFLOW)
