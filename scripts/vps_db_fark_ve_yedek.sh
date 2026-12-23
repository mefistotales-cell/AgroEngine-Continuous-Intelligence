#!/usr/bin/env bash
set -euo pipefail

# AgroEngine VPS salt okunur envanter (Mod 1), döngü sonrası salt okunur DB okuma (Mod 2) ve ayrı onay kapılı
# /tmp geçici geri yükleme provası (Mod 3).
# - agroengine-cycle.service / agroengine-cycle.timer yalnız "systemctl show" ile OKUNUR; hiçbir zaman durdurulmaz,
#   başlatılmaz, devre dışı bırakılmaz veya değiştirilmez.
# - /var/lib/agroengine dizinine hiçbir zaman yazılmaz.
# - GÜVENLİK NOTU (dürüstlük beyanı): Bu kontroller yazıcı yarışı riskini AZALTIR ve işlem sırasındaki değişikliği
#   TESPİT EDER; timer'ın işlem sırasında tetiklenmesini MUTLAK OLARAK ENGELLEMEZ. Güvenli okuma garanti
#   edilemiyorsa Mod 2/3 çalışmayı reddeder (exit 42) veya sonucu geçersiz sayar (exit 44).
# - Mod 3 KALICI ÜRETİM YEDEĞİ OLUŞTURMAZ; yalnız /tmp altında geçici kopya ile geri yükleme provası yapar ve siler.

MOD="${MOD:-baglanti-ve-envanter}"
YEDEK_ONAYI="${YEDEK_ONAYI:-}"
RUN_ID="${RUN_ID:-manual-$(date -u +%Y%m%dT%H%M%SZ)}"
DB_PATH="${DB_PATH:-/var/lib/agroengine/research.duckdb}"
WAL_PATH="${WAL_PATH:-${DB_PATH}.wal}"
CONFIG_PATH="${CONFIG_PATH:-/opt/agroengine/app/config/research.json}"
PYTHON_BIN="${PYTHON_BIN:-/opt/agroengine/venv/bin/python}"
PROVA_ROOT="${PROVA_ROOT:-/tmp}"
SYSTEMCTL_BIN="${SYSTEMCTL_BIN:-systemctl}"
if [ ! -x "$PYTHON_BIN" ]; then PYTHON_BIN="$(command -v python3)"; fi

export JS_MODE="$MOD"
export JS_GUVENLIK_NOTU="Bu kontroller yazici yarisi riskini azaltir ve islem sirasindaki degisikligi tespit eder; agroengine-cycle.timer'in islem sirasinda tetiklenmesini mutlak olarak engellemez. Guvenli okuma garanti edilemiyorsa Mod 2/3 calismayi reddeder veya sonucu gecersiz sayar."

finish() {
  local status="$1" rc="$2"
  JS_STATUS="$status" "$PYTHON_BIN" - <<'PY'
import datetime, json, os
out = {}
for k, v in sorted(os.environ.items()):
    if k.startswith("JS_"):
        out[k[3:].lower()] = v
    elif k.startswith("JJ_"):
        out[k[3:].lower()] = json.loads(v)
out["race_guarantee_disclaimer"] = out["guvenlik_notu"]
now = datetime.datetime.now(datetime.timezone.utc)
out["checked_at_utc"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
out["checked_at_tsi"] = (now + datetime.timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S TSİ")
print("===AGROENGINE_JSON_BEGIN===")
print(json.dumps(out, ensure_ascii=False))
print("===AGROENGINE_JSON_END===")
PY
  exit "$rc"
}

# awk erken çıkmaz: printf satırları tek tek yazar, okuyan kapanırsa SIGPIPE + pipefail betiği sessizce bitirir (kod 141).
prop() { printf '%s\n' "$1" | awk -F= -v k="$2" '$1 == k && !n++ {sub(/^[^=]*=/, ""); print}'; }
sha_of() { if [ -f "$1" ]; then sha256sum "$1" | awk '{print $1}'; else printf ''; fi; }
size_of() { if [ -f "$1" ]; then stat -c '%s' "$1"; else printf '0'; fi; }
inode_of() { if [ -f "$1" ]; then stat -c '%i' "$1"; else printf ''; fi; }
mtime_of() { if [ -f "$1" ]; then date -u -d "@$(stat -c '%Y' "$1")" '+%Y-%m-%dT%H:%M:%SZ'; else printf ''; fi; }
json_list() { "$PYTHON_BIN" -c 'import json,sys; print(json.dumps([l for l in sys.stdin.read().splitlines() if l]))'; }

svc_show() {
  "$SYSTEMCTL_BIN" show agroengine-cycle.service -p ActiveState -p SubState \
    -p ExecMainStartTimestamp -p ExecMainExitTimestamp --no-pager 2>/dev/null || true
}
timer_show() {
  "$SYSTEMCTL_BIN" show agroengine-cycle.timer -p ActiveState -p SubState -p UnitFileState \
    -p LastTriggerUSec -p NextElapseUSecRealtime --no-pager 2>/dev/null || true
}

# Servis + WAL durumunu okur: W_ACTIVE, W_SUB, W_WAL, W_JSON
collect_writer_state() {
  local blob wal_size="0"
  blob="$(svc_show)"
  W_ACTIVE="$(prop "$blob" ActiveState)"
  W_SUB="$(prop "$blob" SubState)"
  W_START="$(prop "$blob" ExecMainStartTimestamp)"
  W_EXIT="$(prop "$blob" ExecMainExitTimestamp)"
  if [ -e "$WAL_PATH" ]; then W_WAL="true"; wal_size="$(size_of "$WAL_PATH")"; else W_WAL="false"; fi
  W_JSON="$("$PYTHON_BIN" -c 'import json,sys; a=sys.argv[1:]; print(json.dumps({"service_active_state":a[0],"service_sub_state":a[1],"exec_main_start":a[2],"exec_main_exit":a[3],"wal_exists":a[4]=="true","wal_size_bytes":int(a[5])}))' "$W_ACTIVE" "$W_SUB" "$W_START" "$W_EXIT" "$W_WAL" "$wal_size")"
}
writer_idle() { [ "$W_ACTIVE" = "inactive" ] && [ "$W_SUB" = "dead" ] && [ "$W_WAL" = "false" ]; }

# Salt okunur timer pencere kontrolü: required_window_s = expected_max_duration_s + safety_margin_s
# Sonuç: TIMER_VERDICT (ok | not_scheduled | too_close | unverifiable), TIMER_JSON. Ayrıştırılamazsa fail-closed.
check_timer_window() {
  local blob out
  blob="$(timer_show)"
  out="$(T_ACTIVE="$(prop "$blob" ActiveState)" T_SUB="$(prop "$blob" SubState)" \
    T_UNITFILE="$(prop "$blob" UnitFileState)" T_LAST="$(prop "$blob" LastTriggerUSec)" \
    T_NEXT="$(prop "$blob" NextElapseUSecRealtime)" T_EXP="$1" T_MARGIN="$2" "$PYTHON_BIN" - <<'PY'
import json, os, subprocess, time
a = os.environ["T_ACTIVE"]; nxt = os.environ["T_NEXT"].strip()
exp = int(os.environ["T_EXP"]); mg = int(os.environ["T_MARGIN"]); req = exp + mg
next_epoch = None; rem = None
if a == "active":
    if nxt.isdigit() and int(nxt) > 0:
        next_epoch = int(nxt) / 1_000_000
    elif nxt and nxt not in ("n/a", "0"):
        r = subprocess.run(["date", "-u", "-d", nxt, "+%s"], capture_output=True, text=True)
        s = r.stdout.strip()
        if r.returncode == 0 and s.lstrip("-").isdigit():
            next_epoch = int(s)
    if next_epoch is None:
        verdict = "unverifiable"
    else:
        rem = int(next_epoch - time.time())
        verdict = "ok" if rem >= req else "too_close"
elif a == "inactive":
    verdict = "not_scheduled"
else:
    verdict = "unverifiable"
print(verdict)
print(json.dumps({"timer_active_state": a, "timer_sub_state": os.environ["T_SUB"],
                  "unit_file_state": os.environ["T_UNITFILE"], "last_trigger": os.environ["T_LAST"],
                  "next_elapse_raw": nxt, "remaining_seconds": rem, "expected_max_duration_s": exp,
                  "safety_margin_s": mg, "required_window_s": req, "verdict": verdict,
                  "timer_not_scheduled": verdict == "not_scheduled"}))
PY
)"
  TIMER_VERDICT="${out%%$'\n'*}"
  TIMER_JSON="${out#*$'\n'}"
}

# Mod 2/3 ön kapıları: servis+WAL, ardından timer penceresi. Başarısızsa DB'ye dokunmadan exit 42.
pre_guard() {
  collect_writer_state
  export JJ_WRITER_STATE_BEFORE="$W_JSON"
  export JJ_DB_OPENED=false JJ_DB_COPIED=false
  if ! writer_idle; then
    export JS_MESSAGE="ERTELEYIN: aktif yazici tespit edildi"
    finish deferred_active_writer 42
  fi
  check_timer_window "$1" "$2"
  export JJ_TIMER_WINDOW="$TIMER_JSON"
  case "$TIMER_VERDICT" in
    ok|not_scheduled) ;;
    too_close)
      export JS_MESSAGE="ERTELEYIN: agroengine-cycle.timer tetiklenmesine kalan sure gereken guvenli pencereden kisa"
      finish deferred_timer_window_too_close 42 ;;
    *)
      export JS_MESSAGE="ERTELEYIN: agroengine-cycle.timer sonraki tetikleme zamani dogrulanamadi (fail-closed)"
      finish deferred_timer_unverifiable 42 ;;
  esac
}

# İşlem sonrası servis+WAL yeniden kontrolü; REASONS dizisine ekler.
post_writer_check() {
  collect_writer_state
  export JJ_WRITER_STATE_AFTER="$W_JSON"
  if [ "$W_ACTIVE" != "inactive" ] || [ "$W_SUB" != "dead" ]; then REASONS+=("writer_started_during_operation"); fi
  if [ "$W_WAL" = "true" ]; then REASONS+=("wal_appeared_during_operation"); fi
}

reasons_json() { if [ "${#REASONS[@]}" -gt 0 ]; then printf '%s\n' "${REASONS[@]}" | json_list; else printf '[]'; fi; }

run_mode_1() {
  collect_writer_state
  check_timer_window "${EXPECTED_MAX_DURATION_S:-180}" "${SAFETY_MARGIN_S:-180}"
  export JJ_WRITER_STATE="$W_JSON" JJ_TIMER_WINDOW="$TIMER_JSON" JJ_DB_OPENED=false JJ_DB_COPIED=false
  if writer_idle; then export JJ_SAFE_FOR_POST_CYCLE_READ=true; else export JJ_SAFE_FOR_POST_CYCLE_READ=false; fi
  local pub="null"
  if [ -f "$CONFIG_PATH" ]; then
    pub="$("$PYTHON_BIN" -c 'import json,sys
try: print(json.dumps(json.load(open(sys.argv[1], encoding="utf-8")).get("publish_enabled")))
except Exception: print("null")' "$CONFIG_PATH")"
  fi
  export JJ_PUBLISH_ENABLED="$pub"
  local exists=false
  [ -f "$DB_PATH" ] && exists=true
  JJ_DB_FILE="$("$PYTHON_BIN" -c 'import json,sys; a=sys.argv[1:]; print(json.dumps({"path":a[0],"exists":a[1]=="true","size_bytes":int(a[2]),"inode":a[3],"mtime_utc":a[4],"sha256":a[5],"wal_exists":a[6]=="true"}))' \
    "$DB_PATH" "$exists" "$(size_of "$DB_PATH")" "$(inode_of "$DB_PATH")" "$(mtime_of "$DB_PATH")" "$(sha_of "$DB_PATH")" "$W_WAL")"
  export JJ_DB_FILE
  local mem disk oom
  mem="$(free -m 2>/dev/null | awk '/^Mem:/ {print $2" "$3" "$7}' || true)"
  disk="$(df -B1 "$(dirname "$DB_PATH")" 2>/dev/null | awk 'NR==2 {print $2" "$3" "$4" "$5}' || true)"
  oom="$( (journalctl -k --no-pager 2>/dev/null | grep -ciE 'out of memory|killed process') || true)"
  JJ_SYSTEM="$("$PYTHON_BIN" -c 'import json,sys; m=(sys.argv[1].split()+["0"]*3)[:3]; d=(sys.argv[2].split()+["0","0","0","0%"])[:4]; o=sys.argv[3].strip()
print(json.dumps({"mem_total_mib":int(m[0]),"mem_used_mib":int(m[1]),"mem_available_mib":int(m[2]),"disk_total_bytes":int(d[0]),"disk_used_bytes":int(d[1]),"disk_avail_bytes":int(d[2]),"disk_use_pct":d[3],"oom_event_count":int(o) if o.isdigit() else 0}))' "$mem" "$disk" "$oom")"
  JS_HOST="$(hostname -s 2>/dev/null || echo unknown)"
  export JJ_SYSTEM JS_HOST
  finish ok 0
}

INVENTORY_PY='
import json, sys, duckdb
con = duckdb.connect(sys.argv[1], read_only=True)
try:
    rows = con.execute("SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema NOT IN (?, ?) AND table_type = ? ORDER BY 1, 2", ["information_schema", "pg_catalog", "BASE TABLE"]).fetchall()
    pragma = len(con.execute("PRAGMA database_list").fetchall())
    tables, summaries = [], {}
    for schema, name in rows:
        qs, qn = schema.replace("\"", "\"\""), name.replace("\"", "\"\"")
        cnt = int(con.execute(f"SELECT COUNT(*) FROM \"{qs}\".\"{qn}\"").fetchone()[0])
        key = name if schema == "main" else f"{schema}.{name}"
        tables.append({"schema": schema, "table": name, "qualified": key, "rows": cnt})
        if name in ("livestock_versions", "news"):
            cols = [r[0] for r in con.execute("SELECT column_name FROM information_schema.columns WHERE table_schema = ? AND table_name = ? ORDER BY ordinal_position", [schema, name]).fetchall()]
            summaries[key] = {"rows": cnt, "columns": cols}
    print(json.dumps({"tables": tables, "summaries": summaries, "pragma_database_count": pragma}))
finally:
    con.close()
'

run_mode_2() {
  pre_guard "${EXPECTED_MAX_DURATION_S:-180}" "${SAFETY_MARGIN_S:-180}"
  [ -f "$DB_PATH" ] || { export JS_MESSAGE="Canli DB bulunamadi"; finish error_db_missing 1; }
  local s_b i_b h_b m_b inv s_a i_a h_a
  s_b="$(size_of "$DB_PATH")"; i_b="$(inode_of "$DB_PATH")"; h_b="$(sha_of "$DB_PATH")"; m_b="$(mtime_of "$DB_PATH")"
  export JJ_DB_OPENED=true JJ_DB_OPENED_READ_ONLY=true
  inv="$("$PYTHON_BIN" -c "$INVENTORY_PY" "$DB_PATH")"
  REASONS=()
  post_writer_check
  s_a="$(size_of "$DB_PATH")"; i_a="$(inode_of "$DB_PATH")"; h_a="$(sha_of "$DB_PATH")"
  [ "$h_b" = "$h_a" ] || REASONS+=("sha256_changed_during_operation")
  [ "$s_b" = "$s_a" ] || REASONS+=("size_changed_during_operation")
  [ "$i_b" = "$i_a" ] || REASONS+=("inode_changed_during_operation")
  JJ_INVALIDATION_REASONS="$(reasons_json)"
  JJ_TABLES="$(printf '%s' "$inv" | "$PYTHON_BIN" -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["tables"]))')"
  JJ_SUMMARIES="$(printf '%s' "$inv" | "$PYTHON_BIN" -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["summaries"]))')"
  JJ_DB_FILE="$("$PYTHON_BIN" -c 'import json,sys; a=sys.argv[1:]; print(json.dumps({"path":a[0],"size_bytes":int(a[1]),"size_after_bytes":int(a[2]),"inode":a[3],"inode_after":a[4],"mtime_utc":a[5],"sha256":a[6],"sha256_after":a[7]}))' "$DB_PATH" "$s_b" "$s_a" "$i_b" "$i_a" "$m_b" "$h_b" "$h_a")"
  export JJ_INVALIDATION_REASONS JJ_TABLES JJ_SUMMARIES JJ_DB_FILE
  if [ "${#REASONS[@]}" -gt 0 ]; then
    export JJ_IMMUTABLE_DURING_READ=false JS_MESSAGE="GECERSIZ: islem sirasinda yazici/WAL/dosya degisikligi tespit edildi"
    finish invalidated_mutation_detected 44
  fi
  export JJ_IMMUTABLE_DURING_READ=true
  finish ok 0
}

KALICI_JSON='{"olusturuldu": false, "aciklama": "Bu mod yalnızca /tmp altında geçici geri yükleme provası yapar ve prova sonunda kopyayı siler; kalıcı ve güncel üretim yedeği oluşturmaz. Kalıcı yedek hedefi ve saklama politikası bu çalışmanın dışındadır."}'

run_mode_3() {
  export JJ_KALICI_URETIM_YEDEGI="$KALICI_JSON"
  if [ "$YEDEK_ONAYI" != "EVET-YEDEK-PROVA" ]; then
    export JS_MESSAGE="EVET-YEDEK-PROVA onayi eksik; gecici geri yukleme provasi engellendi"
    finish blocked_missing_approval 43
  fi
  pre_guard "${EXPECTED_MAX_DURATION_S:-300}" "${SAFETY_MARGIN_S:-180}"
  [ -f "$DB_PATH" ] || { export JS_MESSAGE="Canli DB bulunamadi"; finish error_db_missing 1; }
  local dir="${PROVA_ROOT}/agroengine-gecici-prova-${RUN_ID}"
  local copy="$dir/research.duckdb" rdir="$dir/restore_drill"
  local s_b i_b h_b s_a i_a h_a h_c h_r="" drill='{}' ok=false
  s_b="$(size_of "$DB_PATH")"; i_b="$(inode_of "$DB_PATH")"; h_b="$(sha_of "$DB_PATH")"
  mkdir -p "$dir"; chmod 700 "$dir"
  export JJ_DB_COPIED=true
  cp --preserve=timestamps "$DB_PATH" "$copy"
  REASONS=()
  post_writer_check
  s_a="$(size_of "$DB_PATH")"; i_a="$(inode_of "$DB_PATH")"; h_a="$(sha_of "$DB_PATH")"; h_c="$(sha_of "$copy")"
  [ "$h_b" = "$h_a" ] || REASONS+=("sha256_changed_during_operation")
  [ "$h_b" = "$h_c" ] || REASONS+=("copy_sha256_mismatch")
  [ "$s_b" = "$s_a" ] || REASONS+=("size_changed_during_operation")
  [ "$i_b" = "$i_a" ] || REASONS+=("inode_changed_during_operation")
  if [ "${#REASONS[@]}" -eq 0 ]; then
    mkdir -p "$rdir"; chmod 700 "$rdir"
    cp --preserve=timestamps "$copy" "$rdir/research.duckdb"
    h_r="$(sha_of "$rdir/research.duckdb")"
    [ "$h_r" = "$h_c" ] || REASONS+=("restore_sha256_mismatch")
    if drill="$("$PYTHON_BIN" -c "$INVENTORY_PY" "$rdir/research.duckdb")"; then ok=true; else drill='{}'; REASONS+=("restore_duckdb_open_failed"); fi
  fi
  rm -rf "$dir"
  local kalinti=true; [ -e "$dir" ] && kalinti=false
  JJ_INVALIDATION_REASONS="$(reasons_json)"
  JJ_GECICI_GERI_YUKLEME_PROVASI="$(G_DIR="$dir" G_COPY="$copy" G_HB="$h_b" G_HA="$h_a" G_HC="$h_c" G_HR="$h_r" G_IB="$i_b" G_IA="$i_a" G_SB="$s_b" G_SA="$s_a" G_OK="$ok" G_DRILL="$drill" G_KALINTI="$kalinti" G_NREASON="${#REASONS[@]}" "$PYTHON_BIN" -c '
import json, os
e = os.environ; d = json.loads(e["G_DRILL"]); t = d.get("tables", [])
print(json.dumps({
    "gecici_dizin": e["G_DIR"], "gecici_kopya_yolu": e["G_COPY"],
    "kaynak": {"sha256_once": e["G_HB"], "sha256_sonra": e["G_HA"], "inode_once": e["G_IB"], "inode_sonra": e["G_IA"],
               "boyut_once": int(e["G_SB"]), "boyut_sonra": int(e["G_SA"])},
    "sha256_gecici_kopya": e["G_HC"], "sha256_geri_yukleme": e["G_HR"],
    "sha256_dogrulandi": bool(e["G_HR"]) and e["G_HB"] == e["G_HA"] == e["G_HC"] == e["G_HR"],
    "duckdb_salt_okunur_dogrulama": {"basarili": e["G_OK"] == "true" and e["G_NREASON"] == "0",
        "pragma_database_count": d.get("pragma_database_count"), "table_count": len(t),
        "total_rows": sum(x["rows"] for x in t), "tables": t},
    "temizlendi": e["G_KALINTI"] == "true", "kalinti_yok": e["G_KALINTI"] == "true"}))')"
  export JJ_INVALIDATION_REASONS JJ_GECICI_GERI_YUKLEME_PROVASI
  if [ "${#REASONS[@]}" -gt 0 ]; then
    export JS_MESSAGE="GECERSIZ: islem sirasinda yazici/WAL/SHA/inode/boyut degisikligi tespit edildi; gecici kopya silindi"
    finish invalidated_mutation_detected 44
  fi
  finish ok 0
}

case "$MOD" in
  baglanti-ve-envanter) run_mode_1 ;;
  tablo-fark-raporu) run_mode_2 ;;
  yedek-ve-geri-yukleme-provasi) run_mode_3 ;;
  *) export JS_MESSAGE="Gecersiz mod"; finish error_invalid_mode 2 ;;
esac
