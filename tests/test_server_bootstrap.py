import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")


def test_script_syntax():
    subprocess.run(["bash", "-n", str(ROOT / "scripts/server/bootstrap.sh")], check=True)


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
        ips = {m.group(0) for m in re.finditer(r"\b\d{1,3}(\.\d{1,3}){3}\b", text)}
        assert ips <= {"127.0.0.1"}  # yalnızca yerel adres; sunucu IP'si depoda olmaz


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
    cycle = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert "API_KEY" not in cycle and "comparison.draft" not in cycle and "git push" not in cycle
    assert '"publish_enabled":false' in cycle


def test_deploy_pins_commit_and_records_service_start():
    block = SCRIPT[SCRIPT.index("deploy() {"):SCRIPT.index("status() {")]
    assert 'DEPLOY_REF:?' in block and "checkout --quiet --force FETCH_HEAD" in block
    assert "service-start" in block and "useradd --system" in block


def test_ollama_local_only_and_memory_capped():
    block = SCRIPT[SCRIPT.index("ollama_setup() {"):SCRIPT.index("ollama_eval() {")]
    assert "OLLAMA_HOST=127.0.0.1:11434" in block and "MemoryMax=" in block and "OLLAMA_MAX_LOADED_MODELS=1" in block
