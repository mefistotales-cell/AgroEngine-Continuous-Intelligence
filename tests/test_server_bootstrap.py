import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")


def test_script_syntax():
    subprocess.run(["bash", "-n", str(ROOT / "scripts/server/bootstrap.sh")], check=True)
    subprocess.run(["bash", "-n", str(ROOT / "scripts/server/refresh_mza_snapshot.sh")], check=True)


def test_ssh_port_opened_before_firewall_enabled():
    harden = SCRIPT[SCRIPT.index("harden() {"):SCRIPT.index("disable_password() {")]
    assert harden.index('ufw allow "${SSH_PORT}/tcp"') < harden.index("ufw --force enable")


def test_password_disabled_only_with_key_and_valid_config():
    block = SCRIPT[SCRIPT.index("disable_password() {"):]
    assert block.index("authorized_keys") < block.index("PasswordAuthentication no")
    assert block.index("sshd -t") < block.index("systemctl reload")
    assert "PermitRootLogin prohibit-password" in block


def test_workflow_manual_only_and_guarded():
    assert "schedule:" not in WORKFLOW
    assert "EVET" in WORKFLOW
    assert "PasswordAuthentication=no" in WORKFLOW
    assert "StrictHostKeyChecking=yes" in WORKFLOW
    assert "rm -f ~/.ssh/id_deploy" in WORKFLOW


def test_no_secrets_or_addresses_in_repo_files():
    for text in (SCRIPT, WORKFLOW):
        assert "BEGIN OPENSSH PRIVATE KEY" not in text
        # Sunucu adresi depoya yazılmaz; yalnızca yerel döngü adresi (127.0.0.1) serbesttir.
        assert set(re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", text)) <= {"127.0.0.1"}


def test_key_normalization_handles_crlf_and_joined_lines():
    import importlib.util
    spec = importlib.util.spec_from_file_location("nk", ROOT / "scripts/server/normalize_key.py")
    nk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nk)
    body = "QUJD" * 40
    lines = "\n".join(body[i:i + 70] for i in range(0, len(body), 70))
    good = f"{nk.BEGIN}\n{lines}\n{nk.END}\n"
    assert nk.normalize(good) == good
    assert nk.normalize(good.replace("\n", "\r\n")) == good
    assert nk.normalize(f"  {nk.BEGIN} {body} {nk.END}  ") == good
    import pytest
    with pytest.raises(ValueError):
        nk.normalize("ssh-ed25519 AAAA public-key")


def test_prune_ports_keeps_ssh_and_web():
    block = SCRIPT[SCRIPT.index("prune_ports() {"):SCRIPT.index('case "$STEP" in')]
    assert 'keep=" ${SSH_PORT}/tcp 80/tcp 443/tcp "' in block
    assert "sort -rn" in block  # numaralar kaymasın diye sondan başa


def test_service_is_unprivileged_and_read_only():
    unit = (ROOT / "deploy/systemd/agroengine-cycle.service").read_text(encoding="utf-8")
    assert "User=agroengine" in unit and "ProtectSystem=strict" in unit and "ReadWritePaths=/var/lib/agroengine" in unit
    timer = (ROOT / "deploy/systemd/agroengine-cycle.timer").read_text(encoding="utf-8")
    assert "Persistent=true" in timer
    assert "OnUnitInactiveSec=15min" in timer and "OnCalendar=" in timer  # sürekli döngü, 4 saatlik güvence
    cycle = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    # Otonom döngü (editör kararı, 21 Aralık 2026): comparison.draft bütçeli + publish_enabled=false olarak çalışır;
    # API anahtarları betiğe gömülmez (/etc/agroengine/ai.env) ve git push / yayın yoktur.
    assert "API_KEY" not in cycle and "git push" not in cycle and '"publish_enabled":false' in cycle
    assert '"publish_enabled":false' in cycle


def test_deploy_pins_commit_and_records_service_start():
    block = SCRIPT[SCRIPT.index("deploy() {"):SCRIPT.index("status() {")]
    assert 'DEPLOY_REF:?' in block and "checkout --quiet --force FETCH_HEAD" in block
    assert "service-start" in block and "useradd --system" in block
    assert "rev-parse HEAD > /opt/agroengine/CODE_VERSION" in block
    assert "chmod 644 /opt/agroengine/CODE_VERSION" in block


def test_searxng_local_only_and_verified():
    compose = (ROOT / "deploy/searxng/compose.yaml").read_text(encoding="utf-8")
    ports = re.findall(r'^\s+- "([^"]+)"$', compose.split("ports:")[1].split("volumes:")[0], re.M)
    assert ports == ["127.0.0.1:8888:8080"]  # Docker ufw'yu atlar: dışarıya açık port olmamalı
    assert "mem_limit" in compose and "no-new-privileges:true" in compose and "cap_drop" in compose
    settings = (ROOT / "deploy/searxng/settings.yml").read_text(encoding="utf-8")
    assert "__AGROENGINE_SECRET__" in settings and "json" in settings and "limiter: false" in settings
    # disabled yetmez: istemci engines= ile kapalı motoru yine çalıştırır. remove yüklemez.
    assert "remove:" in settings
    for motor in ("brave", "duckduckgo", "qwant"):
        assert f"- {motor}" in settings
    assert "name: bing" in settings and "disabled: false" in settings
    services = SCRIPT[SCRIPT.index("services() {"):SCRIPT.index("status() {")]
    # Sıra: açık port denetimi ve deneme araması; başarısızlıkta kapsayıcı durdurulur.
    assert services.index("searx_baslat") < services.index("searx_exposed") < services.index("searx_dene")
    assert "--force-recreate" in SCRIPT[SCRIPT.index("searx_baslat() {"):SCRIPT.index("searx_dene() {")]
    assert services.count("searx_stop") >= 2 and "scrapy version" in services
    assert "services) services ;;" in SCRIPT and "services" in WORKFLOW


def test_searxng_cikan_motorun_alt_motorlari_da_cikar():
    """23 Aralık 2026: brave ve qwant çıkarılıp brave.images, qwant news bırakılınca SearXNG 2026.12.20 açılışta KeyError ile düşüyordu
    (alt motor `network: qwant` ile ana motorun ağını ister). Liste, sabitlenen sürümün varsayılan motorlarındandır."""
    import yaml
    cikan = yaml.safe_load((ROOT / "deploy/searxng/settings.yml").read_text(encoding="utf-8"))["use_default_settings"]["engines"]["remove"]
    bagli = {"brave": ["brave.images", "brave.videos", "brave.news"], "qwant": ["qwant news", "qwant images", "qwant videos"]}
    for ana, alt in bagli.items():
        assert ana not in cikan or set(alt) <= set(cikan), ana


@pytest.mark.parametrize("onceki,yeni_calisir,eski_calisir,kod,son_ayar,durdu", [
    (True, True, True, 0, "yeni", False), (True, False, True, 1, "eski", False), (True, False, False, 1, "eski", True), (False, False, False, 1, "yeni", True)])
def test_searxng_yeni_ayar_calismazsa_oncekine_doner(tmp_path, onceki, yeni_calisir, eski_calisir, kod, son_ayar, durdu):
    """Betiğin arama bölümü gerçek kabukta, sahte docker ve curl ile koşar."""
    (tmp_path / "bin").mkdir()
    ayar, uyg = tmp_path / "searxng", tmp_path / "app"
    ayar.mkdir()
    uyg.mkdir()
    (uyg / "settings.yml").write_text('  secret_key: "__AGROENGINE_SECRET__"\n# yeni\n')
    (uyg / "compose.yaml").write_text("x")
    if onceki:
        (ayar / "settings.yml").write_text('  secret_key: "' + "b" * 64 + '"\n# eski\n')
    kos = {"docker": 'echo "$*" >> "$KAYIT"', "ss": 'echo "LISTEN 0 1 127.0.0.1:8888 x"', "sleep": ":", "seq": "echo 1",
           "curl": 'grep -q "# yeni" "$AYAR/settings.yml" && [ "$YENI" = 1 ] || { grep -q "# eski" "$AYAR/settings.yml" && [ "$ESKI" = 1 ]; } || exit 7\necho \'{"results":[1]}\''}
    for ad, govde in kos.items():
        (tmp_path / "bin" / ad).write_text("#!/bin/bash\n" + govde + "\n")
        (tmp_path / "bin" / ad).chmod(0o755)
    blok = SCRIPT[SCRIPT.index("SEARX_DIR=/etc"):SCRIPT.index('  say "Scrapy (sunucu')] + "}\nservices\n"
    blok = blok.replace("/etc/agroengine/searxng", str(ayar)).replace("/opt/agroengine/app/deploy/searxng", str(uyg))
    r = subprocess.run(["bash", "-c", 'set -euo pipefail\nsay() { echo "== $*"; }\n' + blok], capture_output=True, text=True, timeout=60,
                       env={"PATH": f"{tmp_path / 'bin'}:/usr/bin:/bin", "KAYIT": str(tmp_path / "docker.log"), "AYAR": str(ayar), "YENI": str(int(yeni_calisir)), "ESKI": str(int(eski_calisir))})
    kayit = (tmp_path / "docker.log").read_text()
    assert r.returncode == kod, r.stderr
    assert f"# {son_ayar}" in (ayar / "settings.yml").read_text() and ("down" in kayit) is durdu
    assert kayit.count("up -d --force-recreate") == (2 if onceki and not yeni_calisir else 1)
    if onceki:
        assert "b" * 64 in (ayar / "settings.yml").read_text(), "gizli anahtar korunur"


def test_status_shows_watchdog_without_printing_token():
    """Durum adımı bekçinin zamanlayıcısını, son sonucunu ve anahtarın varlığını gösterir; anahtarı asla yazdırmaz."""
    block = SCRIPT[SCRIPT.index("status() {"):]
    block = block[:block.index("\n}\n")]
    assert "agroengine-watch.timer" in block and "GITHUB_WATCH" in block and "github-kick.json" in block
    assert "-s /etc/agroengine/github-dispatch.token" in block
    for line in block.splitlines():
        if "github-dispatch.token" in line:
            assert not any(cmd in line for cmd in ("cat ", "head ", "tail ", "less ", "echo $(")), line


def _run_refresh(tmp_path, curl_codes):
    """cycle.sh içindeki refresh_archive işlevini sahte indirici (hazine_indir.py yerine) ile çalıştırır.

    Parquet 2. adım PR-2: indirme scripts/server/hazine_indir.py ile yapılır; sahte python verilen çıkış kodlarını
    sırayla döndürür ve 0 dönerse hedefe dosya yazar. (çıkış kodu, günlük) döner."""
    import subprocess
    cycle = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    fn = cycle[cycle.index("refresh_archive() {"):cycle.index("\n}\n", cycle.index("refresh_archive() {")) + 3]
    codes = tmp_path / "codes"
    codes.write_text("\n".join(str(c) for c in curl_codes) + "\n")
    sahte_py = tmp_path / "sahte_py"
    sahte_py.write_text(
        '#!/usr/bin/env bash\nc=$(head -1 "$CODES"); sed -i 1d "$CODES"\n'
        'while [ $# -gt 0 ]; do [ "$1" = --hedef ] && [ "$c" = 0 ] && echo x > "$2"; shift; done\nexit "$c"\n')
    sahte_py.chmod(0o755)
    script = (f'set -uo pipefail\nOUT="{tmp_path}"; RUN="{tmp_path}"; ARCHIVE_BASE_URL=u; HAZINE_INDIR=h\n'
              f'PY="{sahte_py}"\n'
              'valid_archive() { [ -s "$1" ]; }\nsleep() { :; }\n' + fn + '\nrefresh_archive\n')
    env = {"PATH": "/usr/bin:/bin", "CODES": str(codes)}
    rc = subprocess.run(["bash", "-c", script], env=env).returncode
    return rc, (tmp_path / "log.txt").read_text(encoding="utf-8")


def test_archive_refresh_retries_transient_errors(tmp_path):
    rc, log = _run_refresh(tmp_path, [28, 22, 0])  # zaman aşımı, HTTP hatası, sonra başarı
    assert rc == 0 and "deneme 3 başarılı" in log and "çıkış 28" in log


def test_archive_refresh_gives_up_and_stops_on_size_limit(tmp_path):
    rc, log = _run_refresh(tmp_path, [28, 28, 28])
    assert rc == 1 and log.count("başarısız") == 3
    other = tmp_path / "boyut"
    other.mkdir()
    rc, log = _run_refresh(other, [63, 0])  # boyut sınırı: yeniden denenmez
    assert rc == 1 and "çıkış 63" in log and "deneme 2" not in log

def _parmak_izi(env):
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/server/check_host_fingerprint.py")],
        env=env, capture_output=True, text=True, check=False,
    )


def test_fingerprint_empty_or_unset_fails_closed():
    """Boş ve tanımsız SERVER_HOST_FINGERPRINT fail-closed."""
    import importlib.util
    import pytest
    spec = importlib.util.spec_from_file_location("fp_bos", ROOT / "scripts/server/check_host_fingerprint.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for bos in ("", "   ", None):
        with pytest.raises(SystemExit, match="eksik"):
            mod.denetle(bos, "SHA256:gorulen")
    bos_cikti = _parmak_izi({"FINGERPRINT": "", "SEEN": "SHA256:gorulen", "PATH": "/usr/bin:/bin"})
    tanimsiz = _parmak_izi({"SEEN": "SHA256:gorulen", "PATH": "/usr/bin:/bin"})
    assert bos_cikti.returncode != 0 and tanimsiz.returncode != 0
    assert "SERVER_HOST_FINGERPRINT" in bos_cikti.stderr and "SERVER_HOST_FINGERPRINT" in tanimsiz.stderr
    assert "SHA256:gorulen" not in bos_cikti.stdout and "SHA256:gorulen" not in tanimsiz.stderr
    assert "::warning::SERVER_HOST_FINGERPRINT" not in WORKFLOW
    assert 'echo "::error::GitHub Secrets eksik: SERVER_HOST_FINGERPRINT"; exit 1' in WORKFLOW
    assert "check_host_fingerprint.py || exit 1" in WORKFLOW
    adim = WORKFLOW[WORKFLOW.index("- name: Sırları denetle"):WORKFLOW.index("- name: Anahtarla bağlantı")]
    assert adim.index('eksik: SERVER_HOST_FINGERPRINT"; exit 1') < adim.index("ssh-keyscan")


def test_fingerprint_wrong_fails_closed():
    """Yanlış parmak izi fail-closed; değer yazılmaz."""
    import importlib.util
    import pytest
    spec = importlib.util.spec_from_file_location("fp_yanlis", ROOT / "scripts/server/check_host_fingerprint.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with pytest.raises(SystemExit, match="uyuşmuyor"):
        mod.denetle("SHA256:beklenen", "SHA256:baska")
    cikti = _parmak_izi({
        "FINGERPRINT": "SHA256:beklenen", "SEEN": "SHA256:baska", "PATH": "/usr/bin:/bin",
    })
    assert cikti.returncode != 0 and "uyuşmuyor" in cikti.stderr
    assert "SHA256:beklenen" not in cikti.stderr and "SHA256:baska" not in cikti.stdout


def test_fingerprint_match_passes():
    """Doğru parmak izi geçer."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("fp_dogru", ROOT / "scripts/server/check_host_fingerprint.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.denetle("SHA256:beklenen", "SHA256:beklenen")
    cikti = _parmak_izi({
        "FINGERPRINT": "SHA256:beklenen", "SEEN": "SHA256:beklenen", "PATH": "/usr/bin:/bin",
    })
    assert cikti.returncode == 0 and "eşleşti" in cikti.stdout
    assert "SHA256:beklenen" not in cikti.stdout and "SHA256:beklenen" not in cikti.stderr


def test_key_normalization_rejects_unicode_instead_of_silently_mutating():
    import importlib.util
    import pytest
    spec = importlib.util.spec_from_file_location("nk_strict", ROOT / "scripts/server/normalize_key.py")
    nk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nk)
    body = "QUJD" * 40
    for injected in ("\u200b", "\u00e7", "\ufeff"):
        raw = f"{nk.BEGIN}\n{body[:20]}{injected}{body[20:]}\n{nk.END}\n"
        with pytest.raises(ValueError, match="U\+"):
            nk.normalize(raw)


# Kesintisiz kurulum (22 Aralık 2026): sahte systemctl/git/systemd-run ile davranış sınanır; sunucuya dokunulmaz.
def _sahte_ortam(tmp_path, dongu_durumu, apt_hata=False):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    kayit = tmp_path / "kayit.txt"
    stublar = {
        "systemctl": f'echo "systemctl $*" >> {kayit}; [ "$1" = is-active ] && echo {dongu_durumu}; exit 0',
        "git": f'echo "git $*" >> {kayit}; case "$*" in *rev-parse*) echo oncekikod ;; *show*) echo "echo betik" ;; esac; exit 0',
        "systemd-run": f'echo "systemd-run $*" >> {kayit}; exit 0',
        "apt-get": f'echo "apt-get $*" >> {kayit}; exit {1 if apt_hata else 0}',
    }
    for ad, govde in stublar.items():
        yol = bin_dir / ad
        yol.write_text("#!/bin/bash\n" + govde + "\n", encoding="utf-8")
        yol.chmod(0o755)
    return bin_dir, kayit


def _deploy_calistir(tmp_path, bin_dir):
    import os
    env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "DEPLOY_REF": "a" * 40,
           "KURULUM_DIR": str(tmp_path / "kurulum")}
    return subprocess.run(["bash", str(ROOT / "scripts/server/bootstrap.sh"), "deploy"], env=env,
                          capture_output=True, text=True, timeout=60)


def test_dongu_surerken_kurulum_ertelenir_hata_vermez(tmp_path):
    bin_dir, kayit = _sahte_ortam(tmp_path, "activating")
    sonuc = _deploy_calistir(tmp_path, bin_dir)
    assert sonuc.returncode == 0, sonuc.stderr
    log = kayit.read_text()
    assert "systemctl stop agroengine-cycle.timer" in log
    assert "systemd-run" in log and "deploy-bekleyen" in log
    # Kod değişmez, paket kurulmaz, zamanlayıcı bekleyen kurulum bitene kadar kapalı kalır.
    assert "checkout" not in log and "apt-get" not in log
    assert "systemctl start agroengine-cycle.timer" not in log
    assert (tmp_path / "kurulum/bekleyen-ref").read_text().strip() == "a" * 40
    assert (tmp_path / "kurulum/bootstrap.sh").exists()


def test_kurulum_yarida_kalirsa_kod_geri_doner_zamanlayici_acilir(tmp_path):
    bin_dir, kayit = _sahte_ortam(tmp_path, "inactive", apt_hata=True)
    sonuc = _deploy_calistir(tmp_path, bin_dir)
    assert sonuc.returncode != 0
    log = kayit.read_text()
    assert "checkout --quiet --force oncekikod" in log
    assert log.rindex("systemctl start agroengine-cycle.timer") > log.index("systemctl stop agroengine-cycle.timer")


def test_kurulum_acik_paneli_yeni_kodla_baslatir():
    """23 Aralık 2026: panel eski kodla kaldı, gece üretilen yazılar onay kuyruğuna girmedi."""
    blok = SCRIPT[SCRIPT.index("deploy() {"):SCRIPT.index("SEARX_DIR=")]
    assert blok.index("checkout --quiet --force FETCH_HEAD") < blok.index("try-restart agroengine-panel.service ||")


def test_bekleyen_kurulum_main_betigiyle_ve_sure_sinirli():
    blok = SCRIPT[SCRIPT.index("kurulumu_ertele() {"):SCRIPT.index("deploy() {")]
    assert "fetch --quiet origin main" in blok and "FETCH_HEAD:scripts/server/bootstrap.sh" in blok
    assert "bash -n" in blok and "18000" in blok and "KURULUM_BEKLE=1 deploy" in blok
    assert "deploy-bekleyen) deploy_bekleyen ;;" in SCRIPT
