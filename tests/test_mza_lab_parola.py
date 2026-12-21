"""MZA laboratuvar parola iş akışı: üretim sunucusuna dokunmama korumaları."""
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github/workflows/mza-lab-parola.yml"
BETIK = ROOT / "scripts/server/mza_lab_parola.sh"


def _wf():
    return yaml.safe_load(WF.read_text(encoding="utf-8"))


def _tetik(wf):
    return wf.get("on", wf.get(True))


def _calistir(islem, bellek_mb, tmp_path):
    return subprocess.run(
        ["bash", str(BETIK), islem], capture_output=True, text=True,
        env={"PATH": "/usr/bin:/bin", "MZA_LAB_BELLEK_MB": str(bellek_mb),
             "MZA_LAB_SSHD_DOSYA": str(tmp_path / "00-mza.conf")})


def test_yalniz_elle_baslatilir():
    tetik = _tetik(_wf())
    assert set(tetik) == {"workflow_dispatch"}
    assert tetik["workflow_dispatch"]["inputs"]["islem"]["default"] == "durum"


def test_uretim_belleginde_hicbir_sey_degismez(tmp_path):
    for islem in ("parola-ac", "parola-kapat", "durum"):
        sonuc = _calistir(islem, 24030, tmp_path)
        assert sonuc.returncode == 3 and "DURDURULDU" in sonuc.stdout, islem
    assert not (tmp_path / "00-mza.conf").exists()


def test_gecersiz_islem_reddedilir(tmp_path):
    assert _calistir("sil", 7900, tmp_path).returncode == 2


def test_uretim_hedefi_ve_main_disi_reddedilir():
    adim = next(s for s in _wf()["jobs"]["mza-lab-parola"]["steps"] if s.get("name") == "Hedef ve dal denetimi")
    assert '"$HOST" = "$URETIM_HOST"' in adim["run"]
    assert 'refs/heads/main' in adim["run"]


def test_anahtar_ve_uzak_adim_main_kosullu():
    adimlar = {s.get("name"): s for s in _wf()["jobs"]["mza-lab-parola"]["steps"]}
    for ad in ("Anahtar ve sunucu kimliği", "Uzak işlemi çalıştır"):
        assert adimlar[ad]["if"] == "github.ref == 'refs/heads/main'", ad
    assert adimlar["Anahtarı sil"]["if"] == "always()"


def test_parmak_izi_sabit_ve_uretimden_farkli():
    env = _wf()["jobs"]["mza-lab-parola"]["env"]
    assert env["FINGERPRINT"].startswith("SHA256:") and "${{" not in env["FINGERPRINT"]
    assert "secrets.SERVER_HOST" in env["URETIM_HOST"]
    assert env["HOST"] == "${{ secrets.MZA_LAB_HOST }}"


def test_is_adi_zorunlu_kontrollerle_cakismaz():
    assert _wf()["jobs"]["mza-lab-parola"]["name"] not in {"lint", "tests", "intake", "gate"}
