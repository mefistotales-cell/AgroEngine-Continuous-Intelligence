"""PR-1: open-data ve pdf-tables, data dalında Parquet manifest varsa yazmadan durur (fail-closed);
yeni yazma/kapı adımları main koşuluyla korunur (PR #522 uyumu)."""
import subprocess
from pathlib import Path

import pytest
import yaml

KOK = Path(__file__).resolve().parents[1]
WF = KOK / ".github/workflows"
MAIN = "refs/heads/main"


def _jobs(name):
    return yaml.safe_load((WF / name).read_text(encoding="utf-8"))["jobs"]


def _guard(steps):
    idx = [i for i, s in enumerate(steps) if (s.get("name") or "").startswith("Parquet geçiş koruması")]
    assert len(idx) == 1
    return idx[0]


@pytest.mark.parametrize("wf,job,yazma", [
    ("open-data.yml", "collect", "Topla (değişiklik kontrollü)"),
    ("pdf-tables.yml", "persist", "Hazineye yaz"),
])
def test_koruma_yazmadan_ve_pushtan_once(wf, job, yazma):
    steps = _jobs(wf)[job]["steps"]
    g = _guard(steps)
    adlar = [s.get("name") or "" for s in steps]
    assert g < adlar.index(yazma)
    push = [i for i, s in enumerate(steps) if "refs/heads/data" in str(s.get("run", "")) and "git push" in str(s.get("run", ""))]
    assert push and all(g < i for i in push)
    run = steps[g]["run"]
    assert "memory-data/archive/hazine/MANIFEST.json" in run and "exit 1" in run and "::error::" in run
    assert not steps[g].get("continue-on-error")
    checkout = [i for i, s in enumerate(steps) if (s.get("with") or {}).get("ref") == "data"]
    assert checkout and max(checkout) < g  # data checkout'undan sonra


@pytest.mark.parametrize("wf,job", [("open-data.yml", "collect"), ("pdf-tables.yml", "persist")])
def test_koruma_manifest_varsa_durur_yoksa_gecer(wf, job, tmp_path):
    steps = _jobs(wf)[job]["steps"]
    run = steps[_guard(steps)]["run"]
    (tmp_path / "memory-data/archive").mkdir(parents=True)
    ok = subprocess.run(["bash", "-e", "-c", run], cwd=tmp_path, capture_output=True, text=True)
    assert ok.returncode == 0, ok.stderr
    (tmp_path / "memory-data/archive/hazine").mkdir()
    (tmp_path / "memory-data/archive/hazine/MANIFEST.json").write_text("{}", encoding="utf-8")
    bad = subprocess.run(["bash", "-e", "-c", run], cwd=tmp_path, capture_output=True, text=True)
    assert bad.returncode == 1
    assert "::error::" in bad.stdout and "MANIFEST.json var" in bad.stdout


def _main_korumali(job, step):
    return MAIN in str(job.get("if") or "") or MAIN in str(step.get("if") or "")


def test_yeni_yazma_ve_kapi_adimlari_main_kosullu():
    yeni = ("Parquet yaz ve doğrula", "Eski research.duckdb geri dönüş", "data yazım kapısı")
    bulunan = 0
    for wf in ("server-sync.yml", "source-intake.yml"):
        for job in _jobs(wf).values():
            for s in job.get("steps") or []:
                name = s.get("name") or ""
                run = str(s.get("run") or "")
                if name.startswith(yeni) or "git push" in run and "refs/heads/data" in run:
                    bulunan += 1
                    assert _main_korumali(job, s), (wf, name, job.get("if"), s.get("if"))
    assert bulunan >= 12


def test_persist_memory_yeni_adimlarinda_acik_main_kosulu():
    steps = _jobs("source-intake.yml")["persist-memory"]["steps"]
    for onek in ("Parquet yaz ve doğrula", "Eski research.duckdb geri dönüş", "data yazım kapısı", "Commit and push archive"):
        s = next(s for s in steps if (s.get("name") or "").startswith(onek))
        assert MAIN in str(s.get("if")), onek
    q = next(s for s in steps if s.get("name") == "Commit successful queue history")
    assert MAIN in str(q["if"]) and "steps.editorial_issue.outcome == 'success'" in q["if"]
