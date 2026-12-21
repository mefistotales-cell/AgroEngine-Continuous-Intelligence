"""SSH parmak izi zorunlu (güvenilirlik denetimi B05, 21 Aralık 2026).

Sunucuya SSH ile bağlanan her iş akışı, SERVER_HOST_FINGERPRINT boşsa ya da ssh-keyscan ile görülen parmak iziyle
uyuşmuyorsa bağlanmadan durur. Eski desen (`[ -n "$FINGERPRINT" ] && ...`) sır boşken denetimi atlıyor ve ilk
görülen anahtara güveniyordu (TOFU).
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

KOK = Path(__file__).resolve().parents[1]
WF = KOK / ".github/workflows"
BETIK = KOK / "scripts/server/check_host_fingerprint.py"


def _keyscan_adimlari():
    for wf in sorted(WF.glob("*.yml")):
        for job_id, job in (yaml.safe_load(wf.read_text(encoding="utf-8")).get("jobs") or {}).items():
            sabit = str(((job.get("env") or {}).get("FINGERPRINT")) or "")
            for st in job.get("steps") or []:
                run = st.get("run") or ""
                if "ssh-keyscan" in run:
                    yield wf.name, job_id, st.get("name"), run, sabit


def test_ssh_kullanan_is_akislari_bulundu():
    adlar = {a[0] for a in _keyscan_adimlari()}
    assert {"server-sync.yml", "server-bootstrap.yml", "pr-vps-test.yml", "vps-db-fark-ve-yedek.yml",
            "stres-rapor.yml", "mza-lab-parola.yml"} <= adlar


@pytest.mark.parametrize("wf,job,ad,run,sabit", list(_keyscan_adimlari()), ids=lambda x: str(x)[:40])
def test_her_keyscan_adimi_fail_closed(wf, job, ad, run, sabit):
    """Ya ortak denetim betiği çağrılır ya da sır boşken ve uyuşmazken açıkça çıkılır; eski atlanabilir desen yoktur.
    Parmak izi iş akışına sabit `SHA256:` değeri olarak yazılmışsa (ör. mza-lab-parola) boş olamaz; o zaman yalnız
    koşulsuz uyuşmazlık denetimi aranır."""
    assert '[ -n "$FINGERPRINT" ] &&' not in run, f"{wf}:{job} sır boşken denetimi atlıyor"
    assert "girilmedi" not in run and "tanımlı değil" not in run, f"{wf}:{job} eksik sırrı yalnız uyarıyla geçiyor"
    betikli = 'SEEN="$seen" python3 scripts/server/check_host_fingerprint.py || exit 1' in run
    import re
    uyusmazlik = re.search(r'if \[ "\$\w+" != "\$FINGERPRINT" \]; then[^\n]*exit 1', run) is not None
    bosluk = 'if [ -z "$FINGERPRINT" ]' in run or sabit.startswith("SHA256:")
    satir_ici = uyusmazlik and bosluk
    assert betikli or satir_ici, f"{wf}:{job} parmak izi denetimi fail-closed değil"


def _betik(fingerprint, seen):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env.update(FINGERPRINT=fingerprint, SEEN=seen)
    return subprocess.run([sys.executable, str(BETIK)], env=env, capture_output=True, text=True, timeout=30)


def test_betik_bos_sirda_ve_uyusmazlikta_durur_eslesince_gecer():
    assert _betik("", "SHA256:abc").returncode == 1
    assert _betik("SHA256:abc", "SHA256:xyz").returncode == 1
    assert _betik("SHA256:abc", "").returncode == 1
    ok = _betik("SHA256:abc", "SHA256:abc")
    assert ok.returncode == 0 and "SHA256:abc" not in ok.stdout + ok.stderr  # değer günlüğe yazılmaz


@pytest.mark.parametrize("fingerprint,seen,beklenen", [("", "SHA256:abc", 1), ("SHA256:abc", "SHA256:xyz", 1),
                                                       ("SHA256:abc", "SHA256:abc", 0)])
def test_satir_ici_denetim_davranisi(fingerprint, seen, beklenen):
    """stres-rapor'daki satır içi denetim kabukta gerçekten çalıştırılır."""
    run = next(r for w, _, _, r, _ in _keyscan_adimlari() if w == "stres-rapor.yml")
    parca = "\n".join(s for s in run.splitlines() if "FINGERPRINT" in s and s.strip().startswith("if "))
    sonuc = subprocess.run(["bash", "-e", "-c", parca], env=dict(os.environ, FINGERPRINT=fingerprint, seen=seen),
                           capture_output=True, text=True)
    assert sonuc.returncode == beklenen
