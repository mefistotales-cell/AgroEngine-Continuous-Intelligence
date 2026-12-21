"""Dal koruması (güvenilirlik denetimi B04 + B08, 17 Aralık 2026).

B04: 15 Aralık 2026'da birleşmemiş bir dal `server-bootstrap` deploy ile üretime kuruldu. Sunucuda yazma yapan her
adım yalnız main'den çalışır; salt okunur check/status main dışında main'in bootstrap.sh'ıyla çalışır.
B08: `data` dalına yazan adımlar yalnız main'den çalışır.

Testler iş akışını tetiklemez. Koşullar YAML'dan okunur; iki kabuk parçası (dal koruması ve betik seçimi) sahte
`ssh` ile yerelde çalıştırılır. Sınır: workflow_dispatch iş akışı dosyasını tetiklenen daldan okur; bu koruma kazara
çalıştırmayı engeller, dosyayı bilerek değiştiren dalı engellemez (kesin engel: main'e açık GitHub Environment).
"""
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WF_DIR = ROOT / ".github/workflows"
MAIN = "refs/heads/main"
OKUMA = {"check", "status"}  # sunucuda yazma yapmayan, main dışında izinli adımlar


def _wf(name):
    return yaml.safe_load((WF_DIR / name).read_text(encoding="utf-8"))


def _adimlar(wf_name, job):
    return _wf(wf_name)["jobs"][job]["steps"]


def _adim(steps, ad_parcasi):
    bulunan = [s for s in steps if ad_parcasi in (s.get("name") or "")]
    assert len(bulunan) == 1, ad_parcasi
    return bulunan[0]


def _secenekler():
    on = _wf("server-bootstrap.yml").get(True) or _wf("server-bootstrap.yml").get("on")
    return set(on["workflow_dispatch"]["inputs"]["step"]["options"])


# Her adımın sunucuda ne yaptığı (scripts/server/bootstrap.sh ve iş akışı adımlarından çıkarıldı).
YAZMA = {
    "harden": "apt-get upgrade/install, /etc/apt, swap, /etc/fstab, sysctl, ufw kuralları",
    "disable-password": "/etc/ssh/sshd_config.d yazar, ssh yeniden yüklenir",
    "prune-ports": "ufw kural siler",
    "deploy": "kod checkout --force, pip, systemd birimleri, servis başlatma, AI ve TÜİK anahtarları",
    "services": "SearXNG ayar dosyası, docker compose pull/up",
    "dispatch-token": "/etc/agroengine/github-dispatch.token yazar, bekçi servisini başlatır",
    "ai-anahtar": "/etc/agroengine/ai.env yazar",
    "stres-baslat": "stres klasörünü taşır, döngü zamanlayıcısını durdurur, stres servisini başlatır",
    "stres-durdur": "stres servisini durdurur, döngü zamanlayıcısını başlatır",
    "stres-durum": "salt okur; kullanıcı kararıyla main dışında izinli değil",
    "bridge-setup": "/etc/agroengine/mza-read.env, cloudflared.env ve cloudflare-ingress.env yazar",
    "bridge-status": "salt okur; kullanıcı kararıyla (19 Aralık 2026) şimdilik main dışında izinli değil",
    "panel-setup": "/etc/agroengine/panel.env yazar, agroengine-panel kullanıcısı ve birimi, servis başlatma",
    "panel-status": "salt okur; bridge-status gibi main dışında izinli değil",
}


def test_her_adim_siniflandirildi():
    """Yeni bir adım eklenirse sınıflandırılmadan geçemez."""
    assert _secenekler() == set(YAZMA) | OKUMA


def _dal_korumasi(step, ref):
    run = _adim(_adimlar("server-bootstrap.yml", "run"), "Dal koruması")["run"]
    return subprocess.run(["bash", "-e", "-c", run], env=dict(os.environ, STEP=step, REF=ref),
                          capture_output=True, text=True)


def test_dal_korumasi_ilk_adim():
    """Koruma, sırlar kullanılmadan ve sunucuya bağlanılmadan önce çalışır."""
    assert "Dal koruması" in _adimlar("server-bootstrap.yml", "run")[0]["name"]


@pytest.mark.parametrize("step", sorted(YAZMA))
def test_yazma_adimi_main_disinda_durur(step):
    sonuc = _dal_korumasi(step, "refs/heads/ai/grok/sunucu-ayar-20g")
    assert sonuc.returncode == 1 and "::error::" in sonuc.stdout and "yalnız main" in sonuc.stdout


@pytest.mark.parametrize("step", sorted(set(YAZMA) | OKUMA))
def test_main_her_adimi_calistirabilir(step):
    assert _dal_korumasi(step, MAIN).returncode == 0


@pytest.mark.parametrize("step", sorted(OKUMA))
def test_salt_okunur_adim_main_disinda_calisir(step):
    assert _dal_korumasi(step, "refs/heads/ozellik").returncode == 0


def test_anahtar_kuran_ve_yazan_adimlar_main_kosullu():
    """İkinci katman: dal koruması atlansa da anahtar kuran adımlar main dışında koşmaz."""
    steps = _adimlar("server-bootstrap.yml", "run")
    for parca in ("Yapay zekâ anahtarlarını sunucuya kur", "TÜİK API anahtarını sunucuya kur",
                  "İş başlatma anahtarını sunucuya kur", "Şifre kapatıldıktan sonra",
                  "Salt okunur köprü sırlarını sunucuya yaz"):
        assert "github.ref == 'refs/heads/main'" in _adim(steps, parca)["if"], parca
    calistir = _adim(steps, "Adımı çalıştır")["if"]
    assert "github.ref == 'refs/heads/main'" in calistir and "'check'" in calistir and "'status'" in calistir


def _betik_secimi(tmp_path, step, ref, yayin_sha=""):
    """'Adımı çalıştır' parçasını sahte ssh ile çalıştırır; sunucuya hangi betiğin gideceğini döndürür."""
    run = _adim(_adimlar("server-bootstrap.yml", "run"), "Adımı çalıştır")["run"]
    (tmp_path / "scripts/server").mkdir(parents=True)
    (tmp_path / "scripts/server/bootstrap.sh").write_text("# DAL BETIGI\n")
    (tmp_path / "main-kod/scripts/server").mkdir(parents=True)
    (tmp_path / "main-kod/scripts/server/bootstrap.sh").write_text("# MAIN BETIGI\n")
    sahte = tmp_path / "bin"
    sahte.mkdir()
    (sahte / "ssh").write_text(f'#!/bin/sh\nprintf "%s" "$*" > "{tmp_path}/komut"\ncat > "{tmp_path}/gonderilen"\n')
    (sahte / "ssh").chmod(0o755)
    env = dict(os.environ, STEP=step, REF=ref, PORT="22", USER_NAME="u", HOST="h", GITHUB_SHA="abc", YAYIN_SHA=yayin_sha,
               PATH=f"{sahte}{os.pathsep}{os.environ['PATH']}")
    sonuc = subprocess.run(["bash", "-e", "-c", run], cwd=tmp_path, env=env, capture_output=True, text=True)
    gonderilen = (tmp_path / "gonderilen").read_text() if (tmp_path / "gonderilen").exists() else None
    return sonuc.returncode, gonderilen


@pytest.mark.parametrize("step", sorted(OKUMA))
def test_main_disinda_salt_okunur_adim_main_betigini_gonderir(tmp_path, step):
    assert _betik_secimi(tmp_path, step, "refs/heads/ozellik") == (0, "# MAIN BETIGI\n")


def test_main_kendi_betigini_gonderir(tmp_path):
    sha = "b" * 40
    assert _betik_secimi(tmp_path, "deploy", MAIN, yayin_sha=sha) == (0, "# DAL BETIGI\n")
    # Yayın kapısı: sunucuya main ucu (GITHUB_SHA) değil, yayın etiketinin commit'i kurulur.
    assert f"DEPLOY_REF={sha} " in (tmp_path / "komut").read_text()


@pytest.mark.parametrize("yayin_sha", ["", "abc", "main"])
def test_yayin_kapisi_commit_vermezse_deploy_hicbir_sey_gondermez(tmp_path, yayin_sha):
    kod, gonderilen = _betik_secimi(tmp_path, "deploy", MAIN, yayin_sha=yayin_sha)
    assert kod == 1 and gonderilen is None


def test_main_disinda_yazma_adimi_hicbir_betik_gondermez(tmp_path):
    """Adım koşulu atlansa bile parça kendisi de durur ve ssh çağrılmaz."""
    kod, gonderilen = _betik_secimi(tmp_path, "deploy", "refs/heads/ozellik")
    assert kod == 1 and gonderilen is None


def test_main_betigi_yalniz_main_disinda_ve_salt_okunurda_alinir():
    adim = _adim(_adimlar("server-bootstrap.yml", "run"), "main'deki bootstrap.sh")
    assert adim["with"]["ref"] == "main" and adim["with"]["persist-credentials"] is False
    assert "github.ref != 'refs/heads/main'" in adim["if"] and "'check'" in adim["if"] and "'status'" in adim["if"]


# --- B08: data dalına yazma ---

def test_server_sync_data_yazimi_yalniz_main():
    sync = _adimlar("server-sync.yml", "sync")
    yaz = _adim(sync, "data dalına yaz ve doğrula")["if"]
    assert "!inputs.kuru_calisma" in yaz and "github.ref == 'refs/heads/main'" in yaz
    assert yaz == "${{ !inputs.kuru_calisma && github.ref == 'refs/heads/main' }}"
    adlar = [s.get("name") or "" for s in sync]
    kuru = next(i for i, a in enumerate(adlar) if "kuru çalışma özeti" in a)
    atla = next(i for i, a in enumerate(adlar) if "data yazımı atlandı" in a)
    yaz_i = next(i for i, a in enumerate(adlar) if "data dalına yaz ve doğrula" in a)
    assert kuru < atla < yaz_i
    assert _adim(sync, "kuru çalışma özeti")["if"] == "${{ inputs.kuru_calisma }}"
    atlandi = _adim(sync, "data yazımı atlandı")
    assert atlandi["if"] == "github.ref != 'refs/heads/main'" and "::warning::" in atlandi["run"]
    live = _wf("server-sync.yml")["jobs"]["livestock-archive"]
    assert "github.ref == 'refs/heads/main'" in live["if"]
    assert "github.ref == 'refs/heads/main'" in _adim(live["steps"], "data dalına yaz ve doğrula")["if"]


def _data_push_adimlari():
    """Bütün iş akışlarında data dalına push eden adımlar: (dosya, iş, adım, iş koşulu, adım koşulu)."""
    for wf in sorted(WF_DIR.glob("*.yml")):
        for job_id, job in (yaml.safe_load(wf.read_text(encoding="utf-8")).get("jobs") or {}).items():
            for st in job.get("steps") or []:
                if re.search(r"git push\b[^\n]*refs/heads/data", st.get("run") or ""):
                    yield wf.name, job_id, st.get("name"), str(job.get("if") or ""), str(st.get("if") or "")


def test_data_dalina_push_eden_her_adim_main_kosullu():
    """Gelecekte eklenecek bir data yazımı da main koşulu olmadan geçemez."""
    adimlar = list(_data_push_adimlari())
    assert len(adimlar) >= 3  # server-sync (2) + source-intake persist-memory
    eksik = [a for a in adimlar if "refs/heads/main" not in a[3] + a[4]]
    assert eksik == []
