"""Salt okunur MZA köprüsü: anlık görüntü, ortam dosyası ve yayın kapısı."""
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

import pytest

jsonschema = pytest.importorskip("jsonschema")
duckdb = pytest.importorskip("duckdb")

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/server/refresh_mza_snapshot.sh"
ENV_PY = ROOT / "scripts/server/mza_bridge_env.py"
BOOT = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
WORKFLOW = (ROOT / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def bridge_fn(name):
    start = BOOT.index(f"{name}() {{")
    return BOOT[start:BOOT.index("\n}\n", start) + 2]


def make_archive(path):
    con = duckdb.connect(str(path))
    con.execute(
        "CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, "
        "sources JSON, origin VARCHAR, recorded DATE, PRIMARY KEY(kind, key, digest))"
    )
    con.execute(
        "CREATE TABLE run_ledger (run_id VARCHAR, ts TIMESTAMP, summary JSON, failed_sources JSON, PRIMARY KEY(run_id))"
    )
    con.execute(
        "INSERT INTO knowledge_entries VALUES ('technology', 'sulama', 'v1', '{\"title\":\"damla\"}', "
        "'[\"https://example.org/sulama\"]', 'test', current_date)"
    )
    con.execute("INSERT INTO run_ledger VALUES ('run-1', current_timestamp, '{\"ok\":true}', '[]')")
    con.execute("CHECKPOINT")
    con.close()
    Path(str(path) + ".wal").unlink(missing_ok=True)


def run_refresh(source, dest_dir, extra_path=None):
    env = os.environ.copy()
    env.update({
        "MZA_ARCHIVE_SOURCE": str(source),
        "MZA_SNAPSHOT_DIR": str(dest_dir),
        "MZA_SNAPSHOT_NAME": "research-readonly.duckdb",
        "MZA_PYTHON": sys.executable,
    })
    if extra_path:
        env["PATH"] = f"{extra_path}:{env.get('PATH', '')}"
    return subprocess.run(["bash", str(SCRIPT)], env=env, capture_output=True, text=True)


def test_snapshot_is_atomic_and_does_not_lock_source(tmp_path):
    source = tmp_path / "research.duckdb"
    make_archive(source)
    dest_dir = tmp_path / "snapshot"
    result = run_refresh(source, dest_dir)
    assert result.returncode == 0, result.stderr
    # Betik canlı dosyayı açık bırakmaz: hemen ardından yazıcı bağlanır.
    writer = duckdb.connect(str(source))
    writer.execute("INSERT INTO run_ledger VALUES ('run-2', current_timestamp, '{\"ok\":true}', '[]')")
    writer.close()
    dest = dest_dir / "research-readonly.duckdb"
    assert dest.is_file()
    assert stat.S_IMODE(dest.stat().st_mode) == 0o640
    assert not list(dest_dir.glob(".research-readonly.*"))
    copied = duckdb.connect(str(dest), read_only=True)
    live = duckdb.connect(str(source), read_only=True)
    assert copied.execute("SELECT count(*) FROM run_ledger").fetchone()[0] == 1
    assert live.execute("SELECT count(*) FROM run_ledger").fetchone()[0] == 2
    copied.close()
    live.close()
    text = SCRIPT.read_text(encoding="utf-8")
    assert "duckdb.connect(path, read_only=True" in text
    assert "MZA_ARCHIVE_SOURCE" not in text.split("<<'PY'", 1)[1]


def test_failed_refresh_keeps_previous_snapshot(tmp_path):
    source = tmp_path / "research.duckdb"
    make_archive(source)
    dest_dir = tmp_path / "snapshot"
    assert run_refresh(source, dest_dir).returncode == 0
    dest = dest_dir / "research-readonly.duckdb"
    original = dest.read_bytes()
    source.write_bytes(b"bozuk")
    failed = run_refresh(source, dest_dir)
    assert failed.returncode != 0
    assert dest.read_bytes() == original
    assert not list(dest_dir.glob(".research-readonly.*"))


def test_pending_wal_and_missing_source_are_rejected(tmp_path):
    source = tmp_path / "research.duckdb"
    make_archive(source)
    wal = Path(str(source) + ".wal")
    wal.write_bytes(b"pending")
    dest_dir = tmp_path / "snapshot"
    rejected = run_refresh(source, dest_dir)
    assert rejected.returncode != 0
    assert "WAL" in rejected.stderr
    assert not (dest_dir / "research-readonly.duckdb").exists()
    missing = run_refresh(tmp_path / "yok.duckdb", dest_dir)
    assert missing.returncode != 0


def test_source_change_during_copy_is_rejected(tmp_path):
    source = tmp_path / "research.duckdb"
    make_archive(source)
    dest_dir = tmp_path / "snapshot"
    assert run_refresh(source, dest_dir).returncode == 0
    original = (dest_dir / "research-readonly.duckdb").read_bytes()
    bindir = tmp_path / "bin"
    bindir.mkdir()
    fake = bindir / "cp"
    fake.write_text(
        "#!/bin/bash\n"
        "src=; dst=\n"
        "while [ $# -gt 0 ]; do\n"
        "  if [ \"$1\" = -- ]; then shift; continue; fi\n"
        "  if [ -z \"$src\" ]; then src=$1; else dst=$1; fi\n"
        "  shift\n"
        "done\n"
        "/bin/cp -- \"$src\" \"$dst\"\n"
        "printf x >> \"$src\"\n",
        encoding="utf-8",
    )
    fake.chmod(0o755)
    changed = run_refresh(source, dest_dir, extra_path=bindir)
    assert changed.returncode != 0
    assert "değişti" in changed.stderr
    assert (dest_dir / "research-readonly.duckdb").read_bytes() == original


def test_env_writer_hides_token_and_keeps_publish_off(capsys):
    spec_token = "A" * 40
    import importlib.util
    spec = importlib.util.spec_from_file_location("mza_bridge_env", ENV_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    lines = mod.okuma_satirlari(spec_token)
    assert "PUBLISH_BRIDGE=off" in lines
    assert "MZA_ARCHIVE_SNAPSHOT=/var/lib/agroengine/snapshot/research-readonly.duckdb" in lines
    assert "MZA_UVICORN_APP=app.mza_read_api:app" in lines
    assert any(line == f"MZA_READ_TOKEN={spec_token}" for line in lines)
    with pytest.raises(SystemExit):
        mod.okuma_satirlari("kisa")
    err = capsys.readouterr().err
    assert "kisa" not in err
    with pytest.raises(SystemExit):
        mod.okuma_satirlari(spec_token, "/tmp/../etc")
    proc = subprocess.run(
        [sys.executable, str(ENV_PY), "read"],
        env={**os.environ, "MZA_READ_TOKEN": spec_token},
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0
    assert spec_token in proc.stdout
    assert spec_token not in proc.stderr
    assert "değer yazılmadı" in proc.stderr
    tunnel = subprocess.run(
        [sys.executable, str(ENV_PY), "tunnel"],
        env={**os.environ, "CF_TUNNEL_TOKEN": "B" * 40},
        capture_output=True, text=True, check=False,
    )
    assert tunnel.returncode == 0
    assert tunnel.stdout == "TUNNEL_TOKEN=" + ("B" * 40) + "\n"
    assert "B" * 40 not in tunnel.stderr


def test_config_rejects_publish_and_forbidden_ports():
    schema = load("config/schemas/mza_read_bridge.schema.json")
    data = load("config/mza_read_bridge.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(data, schema)
    assert data["publish_enabled"] is False and data["publish_bridge"] == "off"
    assert data["forbidden_ports"] == [8765, 8888]
    for key, value in (("publish_enabled", True), ("publish_bridge", "on"), ("bind_host", "0.0.0.0"), ("port", 8765)):
        bad = dict(data)
        bad[key] = value
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)


def test_units_bind_loopback_and_do_not_carry_secrets():
    cfg = load("config/mza_read_bridge.json")
    read = (ROOT / "deploy/systemd/agroengine-mza-read.service").read_text(encoding="utf-8")
    snap = (ROOT / "deploy/systemd/agroengine-mza-snapshot.service").read_text(encoding="utf-8")
    timer = (ROOT / "deploy/systemd/agroengine-mza-snapshot.timer").read_text(encoding="utf-8")
    tunnel = (ROOT / "deploy/systemd/cloudflared.service").read_text(encoding="utf-8")
    assert f"--host {cfg['bind_host']}" in read and f"--port {cfg['port']}" in read and "--workers 1" in read
    assert "EnvironmentFile=/etc/agroengine/mza-read.env" in read
    assert "NoNewPrivileges=yes" in read and "PrivateTmp=yes" in read and "ProtectSystem=strict" in read
    assert "ReadOnlyPaths=/var/lib/agroengine/snapshot" in read
    assert "PUBLISH_BRIDGE=off" in read and "MZA_READ_TOKEN=" not in read
    for port in cfg["forbidden_ports"]:
        assert str(port) not in read
        assert str(port) not in tunnel
    exec_lines = [line for line in tunnel.splitlines() if line.startswith("ExecStart=")]
    assert exec_lines == ["ExecStart=/usr/bin/cloudflared --no-autoupdate tunnel run"]
    assert "--token" not in tunnel and "TUNNEL_TOKEN=" not in tunnel
    assert "EnvironmentFile=/etc/agroengine/cloudflared.env" in tunnel
    assert "ReadWritePaths=/var/lib/agroengine/snapshot" in snap
    assert "ReadOnlyPaths=-/var/lib/agroengine/research.duckdb" in snap
    assert "agroengine-cycle" not in snap and "ExecStartPre=" not in snap
    assert "Persistent=true" in timer and "OnCalendar=*-*-* *:0/15:00" in timer


def test_bootstrap_actions_are_additive_and_secret_safe():
    assert "bridge-setup) bridge_setup ;;" in BOOT
    assert "bridge-status) bridge_status ;;" in BOOT
    for step in ("check) check", "harden) harden", "deploy) deploy", "services) services", "status) status"):
        assert step in BOOT
    setup = bridge_fn("bridge_setup")
    status = bridge_fn("bridge_status")
    for name in ("agroengine-cycle", "agroengine-stres", "agroengine-watch", "searx"):
        assert name not in setup
    assert "runuser -u agroengine" in setup
    assert "pkg.cloudflare.com/cloudflared" in setup
    assert "http://127.0.0.1:8788/v1/status" in setup
    assert "chmod 600" not in setup  # kip denetimi stat ile; yazma iş akışında
    assert "cat /etc/agroengine/mza-read.env" not in status
    assert "cat /etc/agroengine/cloudflared.env" not in status
    assert "systemctl stop" not in status and "systemctl restart" not in status
    assert "bridge-setup" in WORKFLOW and "bridge-status" in WORKFLOW
    assert "options: [check, harden, disable-password, prune-ports, deploy, services, status, dispatch-token, ai-anahtar, stres-baslat, stres-durdur, stres-durum, bridge-setup, bridge-status]" in WORKFLOW
    assert 'echo "$MZA_READ_TOKEN"' not in WORKFLOW and 'echo "$CF_TUNNEL_TOKEN"' not in WORKFLOW
    assert "mza_bridge_env.py read" in WORKFLOW and "mza_bridge_env.py tunnel" in WORKFLOW
    assert "chmod 600" in WORKFLOW
    assert "schedule:" not in WORKFLOW
    assert set(re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", BOOT + WORKFLOW)) <= {"127.0.0.1"}
