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
    assert not list(dest_dir.glob(".research-readonly.*"))


def _fake_cp(bindir, after):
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
        f"{sys.executable} {after} \"$src\"\n",
        encoding="utf-8",
    )
    fake.chmod(0o755)


def test_same_second_write_keeps_previous_snapshot(tmp_path):
    """Tam saniye mtime sabit kalsa da aynı saniye içindeki yazma eski görüntüyü bırakır."""
    source = tmp_path / "research.duckdb"
    make_archive(source)
    dest_dir = tmp_path / "snapshot"
    assert run_refresh(source, dest_dir).returncode == 0
    dest = dest_dir / "research-readonly.duckdb"
    original = dest.read_bytes()
    inode = dest.stat().st_ino
    stamp = source.stat().st_mtime_ns
    second = stamp // 1_000_000_000
    helper = tmp_path / "same_second.py"
    helper.write_text(
        "import os, sys\n"
        f"second = {second}\n"
        "path = sys.argv[1]\n"
        "data = bytearray(open(path, 'rb').read())\n"
        "data[0] ^= 1\n"
        "open(path, 'wb').write(data)\n"
        "os.utime(path, ns=(os.stat(path).st_atime_ns, second * 1_000_000_000))\n"
        "seen = os.stat(path).st_mtime_ns // 1_000_000_000\n"
        "if seen != second or len(data) != os.path.getsize(path):\n"
        "    raise SystemExit(2)\n",
        encoding="utf-8",
    )
    bindir = tmp_path / "bin"
    bindir.mkdir()
    _fake_cp(bindir, helper)
    failed = run_refresh(source, dest_dir, extra_path=bindir)
    assert failed.returncode != 0, failed.stderr
    assert "değişti" in failed.stderr
    assert dest.read_bytes() == original
    assert dest.stat().st_ino == inode
    assert source.stat().st_mtime_ns // 1_000_000_000 == second
    assert source.read_bytes() != original
    assert not list(dest_dir.glob(".research-readonly.*"))


def test_concurrent_duckdb_checkpoint_keeps_previous_snapshot(tmp_path):
    """Kopya sırasında gerçek DuckDB yazma/checkpoint eski görüntüyü değiştirmez."""
    source = tmp_path / "research.duckdb"
    make_archive(source)
    dest_dir = tmp_path / "snapshot"
    assert run_refresh(source, dest_dir).returncode == 0
    dest = dest_dir / "research-readonly.duckdb"
    original = dest.read_bytes()
    inode = dest.stat().st_ino
    helper = tmp_path / "checkpoint.py"
    helper.write_text(
        "import duckdb, sys\n"
        "path = sys.argv[1]\n"
        "con = duckdb.connect(path)\n"
        "con.execute(\"INSERT INTO run_ledger VALUES ('race', current_timestamp, '{}', '[]')\")\n"
        "con.execute('CHECKPOINT')\n"
        "con.close()\n"
        "open(path + '.wal', 'ab').write(b'checkpoint-wal')\n",
        encoding="utf-8",
    )
    bindir = tmp_path / "bin"
    bindir.mkdir()
    _fake_cp(bindir, helper)
    failed = run_refresh(source, dest_dir, extra_path=bindir)
    assert failed.returncode != 0, failed.stderr
    assert "değişti" in failed.stderr or "WAL" in failed.stderr
    assert dest.read_bytes() == original
    assert dest.stat().st_ino == inode
    kept = duckdb.connect(str(dest), read_only=True)
    assert kept.execute("SELECT count(*) FROM run_ledger").fetchone()[0] == 1
    kept.close()
    assert not list(dest_dir.glob(".research-readonly.*"))
    script = SCRIPT.read_text(encoding="utf-8")
    assert "st_mtime_ns" in script and "st_ctime_ns" in script and "sha256sum" in script
    assert script.split("<<'PY'", 1)[1].count("duckdb.connect") == 1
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
    assert "options: [check, harden, disable-password, prune-ports, deploy, services, status, dispatch-token, ai-anahtar, stres-baslat, stres-durdur, stres-durum, bridge-setup, bridge-status, panel-setup, panel-status]" in WORKFLOW
    assert 'echo "$MZA_READ_TOKEN"' not in WORKFLOW and 'echo "$CF_TUNNEL_TOKEN"' not in WORKFLOW
    assert "mza_bridge_env.py read" in WORKFLOW and "mza_bridge_env.py tunnel" in WORKFLOW
    assert "chmod 600" in WORKFLOW
    assert "schedule:" not in WORKFLOW
    assert set(re.findall(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", BOOT + WORKFLOW)) <= {"127.0.0.1"}
    assert "[ -f /etc/cloudflared/config.yml ] && grep" not in BOOT
    assert "mza_tunnel_ingress.py" in bridge_fn("bridge_setup")


class _Yanit:
    def __init__(self, payload, status=None, ham=None):
        self.status = status
        self._payload = ham if ham is not None else json.dumps(payload).encode()

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _Ac:
    def __init__(self, payload):
        self.payload = payload
        self.url = ""
        self.auth = ""
        self.method = ""
        self.cagri = 0

    def __call__(self, istek, timeout=20):
        self.cagri += 1
        self.url = istek.full_url
        self.auth = istek.get_header("Authorization")
        self.method = istek.get_method()
        return _Yanit(self.payload)


def _ingress_mod():
    import importlib.util
    spec = importlib.util.spec_from_file_location("mza_tunnel_ingress", ROOT / "scripts/server/mza_tunnel_ingress.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_HESAP = "ab" * 16
_TUNEL = "12345678-1234-1234-1234-123456789abc"
_JETON = "T" * 40


def _uzak(servisler):
    return {"success": True, "result": {"config": {"ingress": [{"service": s} for s in servisler]}}}


def _uzak_ortam():
    return {"CLOUDFLARE_API_TOKEN": _JETON, "CF_ACCOUNT_ID": _HESAP, "CF_TUNNEL_ID": _TUNEL}


def test_local_ingress_accepts_only_loopback_8788(tmp_path):
    mod = _ingress_mod()
    yol = tmp_path / "config.yml"
    yol.write_text(
        "ingress:\n  - hostname: kopru.example\n    service: http://127.0.0.1:8788\n  - service: http_status:404\n",
        encoding="utf-8",
    )
    ac = _Ac(_uzak(["http://127.0.0.1:8788", "http_status:404"]))
    mod.denetle(yol, {}, ac, ortam_yolu=tmp_path / "yok.env")
    assert ac.cagri == 0
    for servis in ("http://127.0.0.1:8765", "http://127.0.0.1:8888", "https://127.0.0.1:8788"):
        yol.write_text(f"ingress:\n  - service: {servis}\n  - service: http_status:404\n", encoding="utf-8")
        with pytest.raises(SystemExit) as exc:
            mod.denetle(yol, {}, ac, ortam_yolu=tmp_path / "yok.env")
        assert exc.value.code != 0
        assert _JETON not in str(exc.value)


def test_remote_ingress_json_fail_closed(tmp_path):
    mod = _ingress_mod()
    yol = tmp_path / "yok.yml"
    gecerli = _Ac(_uzak(["http://127.0.0.1:8788", "http_status:404"]))
    mod.denetle(yol, _uzak_ortam(), gecerli, ortam_yolu=yol)
    assert gecerli.method == "GET"
    assert gecerli.url == (
        "https://api.cloudflare.com/client/v4/accounts/" + _HESAP + "/cfd_tunnel/" + _TUNEL + "/configurations"
    )
    assert gecerli.auth == "Bearer " + _JETON
    assert _JETON not in gecerli.url
    for servisler in (
        ["http://127.0.0.1:8765", "http_status:404"],
        ["http://127.0.0.1:8888", "http_status:404"],
        ["http://127.0.0.1:8788", "http_status:404", "http://127.0.0.1:80"],
        ["https://127.0.0.1:8788", "http_status:404"],
    ):
        with pytest.raises(SystemExit) as exc:
            mod.denetle(yol, _uzak_ortam(), _Ac(_uzak(servisler)), ortam_yolu=yol)
        assert exc.value.code != 0
        assert _JETON not in str(exc.value)


def test_missing_local_and_remote_ingress_fails_closed(tmp_path):
    mod = _ingress_mod()
    yol = tmp_path / "yok.yml"
    with pytest.raises(SystemExit) as exc:
        mod.denetle(yol, {}, _Ac({}), ortam_yolu=tmp_path / "yok.env")
    mesaj = str(exc.value)
    assert yol.name in mesaj
    for ad in ("CLOUDFLARE_API_TOKEN", "CF_ACCOUNT_ID", "CF_TUNNEL_ID"):
        assert ad in mesaj
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts/server/mza_tunnel_ingress.py")],
        env={
            "PATH": "/usr/bin:/bin",
            "MZA_CLOUDFLARED_CONFIG": str(yol),
            "MZA_INGRESS_ENV": str(tmp_path / "yok.env"),
        },
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode != 0
    assert "CLOUDFLARE_API_TOKEN" in proc.stderr
    assert "değer" not in proc.stdout


def _gizli_yok(gizli, *metinler):
    """Başarısız olursa gizli değeri test çıktısına yazmaz."""
    for metin in metinler:
        if gizli and gizli in (metin or ""):
            raise AssertionError("hata metni gizli değer içeriyor")


def test_remote_allowed_pair_passes(tmp_path):
    mod = _ingress_mod()
    ac = _Ac(_uzak(["http://127.0.0.1:8788", "http_status:404"]))
    mod.denetle(tmp_path / "yok.yml", _uzak_ortam(), ac, ortam_yolu=tmp_path / "yok.env")
    assert ac.cagri == 1


def test_remote_forbidden_routes_fail_closed(tmp_path):
    mod = _ingress_mod()
    yol = tmp_path / "yok.yml"
    ortam = tmp_path / "yok.env"
    yasaklar = (
        ["http://127.0.0.1:8765", "http_status:404"],
        ["http://127.0.0.1:8888", "http_status:404"],
        ["https://127.0.0.1:8788", "http_status:404"],
        ["http://127.0.0.1:8788", "http_status:404", "http://127.0.0.1:80"],
    )
    for servisler in yasaklar:
        with pytest.raises(SystemExit) as exc:
            mod.denetle(yol, _uzak_ortam(), _Ac(_uzak(servisler)), ortam_yolu=ortam)
        _gizli_yok(_JETON, str(exc.value))
        assert exc.value.code != 0


def test_remote_api_failures_fail_closed(tmp_path):
    """401/403/500, ağ hatası, timeout, bozuk JSON ve success:false fail-closed."""
    import urllib.error
    mod = _ingress_mod()
    yol = tmp_path / "yok.yml"
    jeton = "CfApiLeakMarker0123456789abcd"
    ortam = {"CLOUDFLARE_API_TOKEN": jeton, "CF_ACCOUNT_ID": _HESAP, "CF_TUNNEL_ID": _TUNEL}

    def bekle(ac):
        with pytest.raises(SystemExit) as exc:
            mod.uzak_oku(_HESAP, _TUNEL, jeton, ac)
        _gizli_yok(jeton, str(exc.value))
        assert exc.value.code != 0

    for kod in (401, 403, 500):
        def ac_durum(istek, timeout=20, kod=kod):
            return _Yanit({}, status=kod, ham=jeton.encode())
        bekle(ac_durum)

        def ac_hata(istek, timeout=20, kod=kod):
            raise urllib.error.HTTPError(istek.full_url, kod, "denied " + jeton, {}, None)
        bekle(ac_hata)

    def ac_ag(istek, timeout=20):
        raise urllib.error.URLError(jeton)
    bekle(ac_ag)

    def ac_zaman(istek, timeout=20):
        raise TimeoutError("timeout " + jeton)
    bekle(ac_zaman)

    def ac_json(istek, timeout=20):
        return _Yanit({}, status=200, ham=jeton.encode())
    bekle(ac_json)

    def ac_basarisiz(istek, timeout=20):
        return _Yanit({"success": False, "errors": [{"message": jeton}]})
    bekle(ac_basarisiz)
    with pytest.raises(SystemExit) as dis:
        mod.denetle(yol, ortam, ac_basarisiz, ortam_yolu=tmp_path / "yok.env")
    _gizli_yok(jeton, str(dis.value))


def test_ingress_evaluates_every_rule_including_later_pages(tmp_path):
    """Son kural yasaksa yakalanır. Çok sayfalı yanıtın tamamı okunur; kesik liste durur."""
    mod = _ingress_mod()
    uzun = ["http://127.0.0.1:8788"] * 40 + ["http://127.0.0.1:8765"]
    with pytest.raises(SystemExit) as exc:
        mod.kurallari_denetle([{"service": s} for s in uzun])
    assert "8765" in str(exc.value)

    sayfa1 = {
        "success": True,
        "result_info": {"page": 1, "count": 2, "total_count": 3, "total_pages": 2},
        "result": {"config": {"ingress": [
            {"service": "http://127.0.0.1:8788"},
            {"service": "http_status:404"},
        ]}},
    }
    sayfa2 = {
        "success": True,
        "result_info": {"page": 2, "count": 1, "total_count": 3, "total_pages": 2},
        "result": {"config": {"ingress": [{"service": "http://127.0.0.1:8765"}]}},
    }
    adresler = []

    def ac(istek, timeout=20):
        adresler.append(istek.full_url)
        govde = sayfa1 if "page=" not in istek.full_url else sayfa2
        return _Yanit(govde)

    with pytest.raises(SystemExit) as sayfa_exc:
        mod.denetle(tmp_path / "yok.yml", _uzak_ortam(), ac, ortam_yolu=tmp_path / "yok.env")
    assert "8765" in str(sayfa_exc.value)
    assert any("page=2" in adres for adres in adresler)
    assert _JETON not in " ".join(adresler)

    def ac_kesik(istek, timeout=20):
        return _Yanit({
            "success": True,
            "result_info": {"page": 1, "count": 2, "total_count": 5, "total_pages": 1},
            "result": {"config": {"ingress": [
                {"service": "http://127.0.0.1:8788"},
                {"service": "http_status:404"},
            ]}},
        })

    with pytest.raises(SystemExit, match="eksik"):
        mod.denetle(tmp_path / "yok.yml", _uzak_ortam(), ac_kesik, ortam_yolu=tmp_path / "yok.env")

    def ac_imlec(istek, timeout=20):
        return _Yanit({
            "success": True,
            "result_info": {"cursors": {"after": "sonraki-sayfa"}},
            "result": {"config": {"ingress": [
                {"service": "http://127.0.0.1:8788"},
                {"service": "http_status:404"},
            ]}},
        })

    with pytest.raises(SystemExit, match="eksik"):
        mod.denetle(tmp_path / "yok.yml", _uzak_ortam(), ac_imlec, ortam_yolu=tmp_path / "yok.env")


def test_tokens_do_not_leak_on_error(tmp_path):
    """Hata metni, stdout ve stderr jeton taşımaz."""
    import urllib.error
    oku = _ingress_mod()
    kopru_spec = __import__("importlib.util", fromlist=["spec_from_file_location"])
    spec = kopru_spec.spec_from_file_location("mza_bridge_env_sizinti", ROOT / "scripts/server/mza_bridge_env.py")
    kopru = kopru_spec.module_from_spec(spec)
    spec.loader.exec_module(kopru)
    cf = "CfLeakMarker0123456789abcdef"
    mza = "MzaReadLeakMarker0123456789abcdefEXTRA"
    tunel = "CfTunnelLeakMarker0123456789abcd"

    with pytest.raises(SystemExit) as cf_exc:
        oku.uzak_oku(_HESAP, _TUNEL, cf, lambda istek, timeout=20: (_ for _ in ()).throw(
            urllib.error.HTTPError(istek.full_url, 401, "denied " + cf, {}, None)))
    _gizli_yok(cf, str(cf_exc.value))

    with pytest.raises(SystemExit) as mza_exc:
        kopru.okuma_satirlari(mza + " bozuldu", "/tmp/../etc")
    _gizli_yok(mza, str(mza_exc.value))
    with pytest.raises(SystemExit) as tunel_exc:
        kopru.tunel_satirlari(tunel + "\n" + cf)
    _gizli_yok(tunel, cf, str(tunel_exc.value))

    ortam = {
        "PATH": "/usr/bin:/bin",
        "CLOUDFLARE_API_TOKEN": cf,
        "CF_ACCOUNT_ID": "kisa",
        "CF_TUNNEL_ID": _TUNEL,
        "MZA_READ_TOKEN": mza + " bozuldu",
        "CF_TUNNEL_TOKEN": tunel + " ek",
    }
    for komut in (
        [sys.executable, str(ROOT / "scripts/server/mza_tunnel_ingress.py"), "ortam"],
        [sys.executable, str(ROOT / "scripts/server/mza_bridge_env.py"), "read"],
        [sys.executable, str(ROOT / "scripts/server/mza_bridge_env.py"), "tunnel"],
    ):
        proc = subprocess.run(komut, env=ortam, capture_output=True, text=True, check=False)
        assert proc.returncode != 0
        _gizli_yok(cf, mza, tunel, proc.stdout, proc.stderr)
