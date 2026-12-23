"""VPS DB fark ve geçici geri yükleme provası: iş akışı sözleşmesi, yazıcı yarışı kapıları ve tablo farkı testleri.

Testler canlı VPS'e bağlanmaz; systemctl sahte bir betikle taklit edilir.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import duckdb
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
WF_PATH = ROOT / ".github/workflows/vps-db-fark-ve-yedek.yml"
SCRIPT_PATH = ROOT / "scripts/vps_db_fark_ve_yedek.sh"
COMPARE_PATH = ROOT / "scripts/compare_duckdb_inventory.py"
PR_PATHS = [
    ".github/workflows/vps-db-fark-ve-yedek.yml",
    "scripts/vps_db_fark_ve_yedek.sh",
    "scripts/compare_duckdb_inventory.py",
    "tests/test_vps_db_fark_ve_yedek.py",
]
FORBIDDEN_SYSTEMCTL = re.compile(r"systemctl\s+(stop|restart|start|disable|enable)\b")

FAKE = r'''#!/usr/bin/env bash
d="$(dirname "$0")"
if [ "$2" = "agroengine-cycle.timer" ]; then cat "$d/timer_props"; exit 0; fi
n=$(( $(cat "$d/svc_count" 2>/dev/null || echo 0) + 1 ))
echo "$n" > "$d/svc_count"
state="$FAKE_BEFORE"
if [ "$n" -ge "${FAKE_SWITCH_AT:-999}" ]; then
  state="${FAKE_AFTER:-$FAKE_BEFORE}"
  if [ -n "${FAKE_SIDE_EFFECT:-}" ] && [ ! -e "$d/side_done" ]; then touch "$d/side_done"; bash -c "$FAKE_SIDE_EFFECT"; fi
fi
set -- $state
echo "ActiveState=$1"
echo "SubState=$2"
echo "ExecMainStartTimestamp=Mon 2026-12-21 02:06:18 +03"
echo "ExecMainExitTimestamp=Mon 2026-12-21 01:49:38 +03"
'''


def _timer_props(next_value: str, active: str = "active") -> str:
    return (f"ActiveState={active}\nSubState={'waiting' if active == 'active' else 'dead'}\n"
            f"UnitFileState={'enabled' if active == 'active' else 'disabled'}\n"
            f"LastTriggerUSec=Mon 2026-12-21 02:06:18 +03\nNextElapseUSecRealtime={next_value}\n")


def _next_in(seconds: int) -> str:
    t = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=seconds)
    return t.strftime("%a %Y-%m-%d %H:%M:%S UTC")


def _setup(tmp_path: Path, *, before="inactive dead", timer=None):
    fdir = tmp_path / "fake"
    fdir.mkdir()
    fake = fdir / "systemctl"
    fake.write_text(FAKE, encoding="utf-8")
    fake.chmod(0o755)
    (fdir / "timer_props").write_text(timer if timer is not None else _timer_props(_next_in(3600)), encoding="utf-8")
    db = tmp_path / "research.duckdb"
    _create_sample_db(db)
    root = tmp_path / "prova"
    root.mkdir()
    env = {**os.environ, "DB_PATH": str(db), "PYTHON_BIN": sys.executable, "SYSTEMCTL_BIN": str(fake),
           "PROVA_ROOT": str(root), "FAKE_BEFORE": before, "RUN_ID": "t"}
    for k in ("EXPECTED_MAX_DURATION_S", "SAFETY_MARGIN_S", "WAL_PATH"):
        env.pop(k, None)
    return db, root, env


def _run(env: dict, mod: str, **extra):
    res = subprocess.run(["bash", str(SCRIPT_PATH)], env={**env, "MOD": mod, **extra}, capture_output=True, text=True)
    return res.returncode, _extract_json(res.stdout), res


def _extract_json(stdout: str) -> dict:
    b, e = "===AGROENGINE_JSON_BEGIN===", "===AGROENGINE_JSON_END==="
    assert b in stdout and e in stdout, stdout
    return json.loads(stdout.split(b, 1)[1].split(e, 1)[0].strip())


def _create_sample_db(db_path: Path, *, livestock_rows: int = 3, news_rows: int = 2, extra_table: str | None = None) -> None:
    con = duckdb.connect(str(db_path))
    try:
        con.execute("CREATE TABLE livestock_versions (id INTEGER, observed_date DATE)")
        for i in range(livestock_rows):
            con.execute("INSERT INTO livestock_versions VALUES (?, '2026-12-20')", [i])
        con.execute("CREATE TABLE news (id INTEGER, published_at VARCHAR)")
        for i in range(news_rows):
            con.execute("INSERT INTO news VALUES (?, '2026-12-21T00:00:00Z')", [i])
        if extra_table:
            con.execute(f"CREATE TABLE {extra_table} (k INTEGER)")
            con.execute(f"INSERT INTO {extra_table} VALUES (1)")
    finally:
        con.close()


# --- İş akışı sözleşmesi ---

def test_workflow_contract_and_pinned_shas():
    wf = yaml.safe_load(WF_PATH.read_text(encoding="utf-8"))
    on_block = wf.get("on", wf.get(True))
    assert set(on_block.keys()) == {"workflow_dispatch", "pull_request"}
    assert on_block["pull_request"]["paths"] == PR_PATHS
    assert set(on_block["pull_request"]) == {"paths"}
    inputs = on_block["workflow_dispatch"]["inputs"]
    assert inputs["mod"]["default"] == "baglanti-ve-envanter"
    assert inputs["mod"]["options"] == ["baglanti-ve-envanter", "tablo-fark-raporu", "yedek-ve-geri-yukleme-provasi"]
    assert inputs["yedek_onayi"]["default"] == ""
    assert wf["permissions"] == {"contents": "read"}
    assert wf["concurrency"]["cancel-in-progress"] is False
    sha_re = re.compile(r"^[^@]+@[0-9a-f]{40}$")
    saw_key_cleanup = False
    for job_id, job in wf["jobs"].items():
        assert job.get("name", job_id) not in {"lint", "tests", "intake", "gate"}
        assert job.get("permissions") == {"contents": "read"}
        assert isinstance(job.get("timeout-minutes"), int) and job["timeout-minutes"] <= 15
        for step in job["steps"]:
            uses = step.get("uses")
            if uses:
                assert sha_re.match(uses), uses
                if uses.startswith("actions/checkout@"):
                    assert step.get("with", {}).get("persist-credentials") is False
            assert "git push" not in step.get("run", "")
            if "rm -f ~/.ssh/id_deploy" in step.get("run", "") and step.get("if") == "always()":
                saw_key_cleanup = True
    assert saw_key_cleanup
    names = [s.get("name", "") for s in wf["jobs"]["vps-db-calistir"]["steps"]]
    assert names.index("Yedek onay kapısı") < names.index("Anahtarı ve sunucu kimliğini hazırla")


def test_no_production_systemctl_mutation_and_disclaimer_present():
    script = SCRIPT_PATH.read_text(encoding="utf-8")
    wf_text = WF_PATH.read_text(encoding="utf-8")
    assert not FORBIDDEN_SYSTEMCTL.search(script)
    run_text = "\n".join(s.get("run", "") for j in yaml.safe_load(wf_text)["jobs"].values() for s in j["steps"]
                         if "grep -E" not in s.get("run", ""))
    assert not FORBIDDEN_SYSTEMCTL.search(run_text)
    assert "MUTLAK OLARAK ENGELLEMEZ" in script
    assert "mutlak olarak engellemez" in wf_text.lower()
    assert "kalici_uretim_yedegi" in wf_text and "gecici_geri_yukleme_provasi" in wf_text


# --- Mod 1 ---

def test_mode1_safe_while_writer_active(tmp_path: Path):
    db, root, env = _setup(tmp_path, before="active running")
    cfg = tmp_path / "research.json"
    cfg.write_text('{"publish_enabled": false}\n', encoding="utf-8")
    rc, d, res = _run(env, "baglanti-ve-envanter", CONFIG_PATH=str(cfg))
    assert rc == 0, res.stderr
    assert d["status"] == "ok" and d["db_opened"] is False and d["db_copied"] is False
    assert d["publish_enabled"] is False and d["safe_for_post_cycle_read"] is False
    assert d["db_file"]["exists"] is True and d["timer_window"]["verdict"] == "ok"
    assert d["race_guarantee_disclaimer"]


# --- Ön kapılar (Mod 2 ve Mod 3) ---

@pytest.mark.parametrize("mod", ["tablo-fark-raporu", "yedek-ve-geri-yukleme-provasi"])
def test_active_writer_defers(tmp_path: Path, mod):
    db, root, env = _setup(tmp_path, before="active running")
    rc, d, _ = _run(env, mod, YEDEK_ONAYI="EVET-YEDEK-PROVA")
    assert rc == 42 and d["status"] == "deferred_active_writer" and "ERTELEYIN" in d["message"]
    assert d["db_opened"] is False and d["db_copied"] is False and list(root.iterdir()) == []


@pytest.mark.parametrize("mod", ["tablo-fark-raporu", "yedek-ve-geri-yukleme-provasi"])
def test_existing_wal_defers(tmp_path: Path, mod):
    db, root, env = _setup(tmp_path)
    Path(str(db) + ".wal").write_bytes(b"wal")
    rc, d, _ = _run(env, mod, YEDEK_ONAYI="EVET-YEDEK-PROVA")
    assert rc == 42 and d["status"] == "deferred_active_writer"
    assert d["writer_state_before"]["wal_exists"] is True and list(root.iterdir()) == []


@pytest.mark.parametrize("mod,remaining,required", [
    ("tablo-fark-raporu", 300, 360),              # 180 + 180
    ("yedek-ve-geri-yukleme-provasi", 420, 480),  # 300 + 180
])
def test_timer_approaching_defers(tmp_path: Path, mod, remaining, required):
    db, root, env = _setup(tmp_path, timer=_timer_props(_next_in(remaining)))
    rc, d, _ = _run(env, mod, YEDEK_ONAYI="EVET-YEDEK-PROVA")
    assert rc == 42 and d["status"] == "deferred_timer_window_too_close"
    tw = d["timer_window"]
    assert tw["required_window_s"] == required == tw["expected_max_duration_s"] + tw["safety_margin_s"]
    assert 0 < tw["remaining_seconds"] < required
    assert d["db_opened"] is False and d["db_copied"] is False and list(root.iterdir()) == []


def test_timer_window_env_override_and_epoch_usec(tmp_path: Path):
    usec = int((time.time() + 100) * 1_000_000)
    db, root, env = _setup(tmp_path, timer=_timer_props(str(usec)))
    rc, d, _ = _run(env, "tablo-fark-raporu", EXPECTED_MAX_DURATION_S="30", SAFETY_MARGIN_S="30")
    assert rc == 0 and d["status"] == "ok" and d["timer_window"]["required_window_s"] == 60


@pytest.mark.parametrize("mod", ["tablo-fark-raporu", "yedek-ve-geri-yukleme-provasi"])
@pytest.mark.parametrize("raw", ["", "n/a", "bozuk-zaman-damgasi"])
def test_unparseable_timer_fails_closed(tmp_path: Path, mod, raw):
    db, root, env = _setup(tmp_path, timer=_timer_props(raw))
    rc, d, _ = _run(env, mod, YEDEK_ONAYI="EVET-YEDEK-PROVA")
    assert rc == 42 and d["status"] == "deferred_timer_unverifiable"
    assert d["db_opened"] is False and list(root.iterdir()) == []


def test_timer_disabled_recorded_but_service_checks_still_enforced(tmp_path: Path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    _, _, env = _setup(a, timer=_timer_props("", active="inactive"))
    rc, d, _ = _run(env, "tablo-fark-raporu")
    assert rc == 0 and d["timer_window"]["timer_not_scheduled"] is True
    _, _, env2 = _setup(b, before="active running", timer=_timer_props("", active="inactive"))
    rc2, d2, _ = _run(env2, "tablo-fark-raporu")
    assert rc2 == 42 and d2["status"] == "deferred_active_writer"


# --- Mod 2 başarılı okuma ---

def test_mode2_readonly_inventory_when_idle(tmp_path: Path):
    db, root, env = _setup(tmp_path)
    rc, d, res = _run(env, "tablo-fark-raporu")
    assert rc == 0, res.stderr
    assert d["status"] == "ok" and d["db_opened_read_only"] is True and d["db_copied"] is False
    assert d["immutable_during_read"] is True and d["invalidation_reasons"] == []
    assert d["writer_state_before"]["service_active_state"] == "inactive"
    assert d["writer_state_after"]["service_sub_state"] == "dead"
    assert {t["table"]: t["rows"] for t in d["tables"]} == {"livestock_versions": 3, "news": 2}


def test_prop_okuyucusu_erken_cikmaz():
    """23 Aralık 2026: awk ilk eşleşmede çıkınca printf SIGPIPE aldı, betik çıktısız bitti. Büyük girdi yarışı kesinleştirir."""
    satir = next(x for x in SCRIPT_PATH.read_text(encoding="utf-8").splitlines() if x.startswith("prop() {"))
    betik = f'set -euo pipefail\n{satir}\nblob="$(printf "A=x=y\\nA=2\\n"; seq 60000)"\nv="$(prop "$blob" A)"\necho "$v"\n'
    res = subprocess.run(["bash", "-c", betik], capture_output=True, text=True)
    assert (res.returncode, res.stdout) == (0, "x=y\n"), res.stderr


# --- İşlem ortası değişiklik (Mod 2 ve Mod 3) ---

MIDOP = [
    ("service_start", {"FAKE_AFTER": "activating start"}, "writer_started_during_operation"),
    ("service_running", {"FAKE_AFTER": "active running"}, "writer_started_during_operation"),
    ("wal_appears", {"FAKE_SIDE_EFFECT": 'touch "$DB_PATH.wal"'}, "wal_appeared_during_operation"),
    ("inode_change", {"FAKE_SIDE_EFFECT": 'cp "$DB_PATH" "$DB_PATH.tmp" && mv "$DB_PATH.tmp" "$DB_PATH"'},
     "inode_changed_during_operation"),
    ("size_change", {"FAKE_SIDE_EFFECT": 'printf xxxx >> "$DB_PATH"'}, "size_changed_during_operation"),
]


@pytest.mark.parametrize("mod", ["tablo-fark-raporu", "yedek-ve-geri-yukleme-provasi"])
@pytest.mark.parametrize("case,extra,reason", MIDOP, ids=[m[0] for m in MIDOP])
def test_mid_operation_mutation_invalidates(tmp_path: Path, mod, case, extra, reason):
    db, root, env = _setup(tmp_path)
    rc, d, res = _run(env, mod, YEDEK_ONAYI="EVET-YEDEK-PROVA", FAKE_SWITCH_AT="2", **extra)
    assert rc == 44, res.stdout + res.stderr
    assert d["status"] == "invalidated_mutation_detected" and "GECERSIZ" in d["message"]
    assert reason in d["invalidation_reasons"]
    assert "writer_state_before" in d and "writer_state_after" in d
    assert list(root.iterdir()) == []  # geçici dizin temizlendi / hiç oluşmadı
    if mod == "yedek-ve-geri-yukleme-provasi":
        g = d["gecici_geri_yukleme_provasi"]
        assert g["temizlendi"] is True and g["kalinti_yok"] is True
        assert g["duckdb_salt_okunur_dogrulama"]["basarili"] is False
        assert d["kalici_uretim_yedegi"]["olusturuldu"] is False


# --- Mod 3 onay kapısı ve prova/yedek ayrımı ---

def test_mode3_requires_exact_approval(tmp_path: Path):
    db, root, env = _setup(tmp_path)
    for val in ("", "evet", "EVET-YEDEK"):
        rc, d, _ = _run(env, "yedek-ve-geri-yukleme-provasi", YEDEK_ONAYI=val)
        assert rc == 43 and d["status"] == "blocked_missing_approval"
    assert list(root.iterdir()) == [] and not (tmp_path / "fake/svc_count").exists()


def test_mode3_restore_drill_contract(tmp_path: Path):
    db, root, env = _setup(tmp_path)
    rc, d, res = _run(env, "yedek-ve-geri-yukleme-provasi", YEDEK_ONAYI="EVET-YEDEK-PROVA")
    assert rc == 0, res.stderr
    assert d["status"] == "ok" and "backup" not in d
    g = d["gecici_geri_yukleme_provasi"]
    assert g["gecici_dizin"].startswith(str(root)) and g["gecici_kopya_yolu"].endswith("research.duckdb")
    assert g["sha256_dogrulandi"] is True
    k = g["kaynak"]
    assert k["inode_once"] == k["inode_sonra"] and k["boyut_once"] == k["boyut_sonra"]
    assert k["sha256_once"] == k["sha256_sonra"] == g["sha256_gecici_kopya"] == g["sha256_geri_yukleme"]
    v = g["duckdb_salt_okunur_dogrulama"]
    assert v["basarili"] is True and v["table_count"] == 2 and v["total_rows"] == 5 and v["pragma_database_count"] >= 1
    assert g["temizlendi"] is True and g["kalinti_yok"] is True and list(root.iterdir()) == []
    kal = d["kalici_uretim_yedegi"]
    assert kal["olusturuldu"] is False and "kalıcı ve güncel üretim yedeği oluşturmaz" in kal["aciklama"]
    assert "mutlak olarak engellemez" in d["race_guarantee_disclaimer"]
    assert d["guvenlik_notu"] == d["race_guarantee_disclaimer"]
    assert d["writer_state_after"]["wal_exists"] is False


# --- Tablo farkı ---

def test_compare_duckdb_inventory_cli_and_diff(tmp_path: Path):
    db, root, env = _setup(tmp_path)
    live_db = tmp_path / "live.duckdb"
    git_db = tmp_path / "git.duckdb"
    _create_sample_db(live_db, livestock_rows=10, news_rows=4, extra_table="live_only_tbl")
    _create_sample_db(git_db, livestock_rows=7, news_rows=4, extra_table="git_only_tbl")
    rc, d, res = _run({**env, "DB_PATH": str(live_db)}, "tablo-fark-raporu")
    assert rc == 0, res.stderr
    live_json = tmp_path / "live.json"
    live_json.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    out_json, out_md = tmp_path / "diff.json", tmp_path / "diff.md"
    cmp = subprocess.run([sys.executable, str(COMPARE_PATH), "--live-json", str(live_json), "--git-db", str(git_db),
                          "--out-json", str(out_json), "--out-md", str(out_md)], capture_output=True, text=True)
    assert cmp.returncode == 0, cmp.stderr
    diff = json.loads(out_json.read_text(encoding="utf-8"))
    assert diff["summary"]["only_in_live"] == ["live_only_tbl"]
    assert diff["summary"]["only_in_git_data"] == ["git_only_tbl"]
    assert diff["summary"]["changed_tables"] == ["livestock_versions"]
    by = {r["table"]: r for r in diff["tables"]}
    assert by["livestock_versions"]["delta"] == 3 and by["news"]["status"] == "same"
    md = out_md.read_text(encoding="utf-8")
    assert "Canlı VPS vs" in md and "live_only_tbl" in md and "git_only_tbl" in md
    assert "mutlak olarak engellemez" in md


def test_pr_lint_job_runs_shellcheck_without_secrets_or_ssh():
    wf = yaml.safe_load(WF_PATH.read_text(encoding="utf-8"))
    job = wf["jobs"]["vps-db-betik-denetimi"]
    assert "if" not in job  # hem pull_request hem workflow_dispatch'te çalışır
    assert job["permissions"] == {"contents": "read"}
    dumped = yaml.safe_dump(job)
    assert "secrets." not in dumped and "ssh" not in dumped.lower().replace("shellcheck", "")
    run = "\n".join(s.get("run", "") for s in job["steps"])
    assert "bash -n scripts/vps_db_fark_ve_yedek.sh" in run
    assert "shellcheck -S warning scripts/vps_db_fark_ve_yedek.sh" in run
    assert "systemctl (stop|restart|start|disable|enable)" in run and "/var/lib/agroengine" in run


def test_vps_job_only_on_workflow_dispatch():
    wf = yaml.safe_load(WF_PATH.read_text(encoding="utf-8"))
    job = wf["jobs"]["vps-db-calistir"]
    assert job["if"] == "github.event_name == 'workflow_dispatch'"
    assert job["needs"] == ["vps-db-betik-denetimi"]
    # SSH/sır kullanan tüm işler yalnız elle tetiklemede çalışır
    for job_id, j in wf["jobs"].items():
        if "secrets." in yaml.safe_dump(j):
            assert j.get("if") == "github.event_name == 'workflow_dispatch'", job_id
    assert "github.event_name" in wf["concurrency"]["group"] and wf["concurrency"]["cancel-in-progress"] is False
