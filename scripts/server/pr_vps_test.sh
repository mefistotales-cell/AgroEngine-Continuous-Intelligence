#!/bin/bash
# Yalıtılmış PR denemesi. Üretim koduna ve üretim verisine yazmaz.
# agroengine-cycle, izleme zamanlayıcıları, SearXNG ve agroengine-stres durdurulmaz.
# Eski deneme dizinleri silinmez. publish_enabled bu betikte açılmaz.
set -euo pipefail

APP=/opt/agroengine-test
STATE=/var/lib/agroengine-test
PROD_APP=/opt/agroengine/app
PROD_STATE=/var/lib/agroengine

if [ "$APP" = "$PROD_APP" ] || [ "$STATE" = "$PROD_STATE" ]; then
  echo "uretim yolu secilemez" >&2
  exit 2
fi

: "${REF:?REF yok}"
: "${SENARYO:?SENARYO yok}"
: "${REPO_URL:?REPO_URL yok}"

install -d -m 755 "$APP"
install -d -m 750 "$STATE" "$STATE/runs"
if ! id agroengine-test >/dev/null 2>&1; then
  useradd --system --home-dir "$STATE" --shell /usr/sbin/nologin agroengine-test
fi
chown agroengine-test:agroengine-test "$STATE" "$STATE/runs"


SRC="$APP/src"
VENV="$APP/venv"
TU=agroengine-test
# Test deposundaki git ve python işleri agroengine-test kullanıcısıyla yürür; root git yalnız
# üretim SHA'sını okur ve orada safe.directory istisnası kullanılmaz.
as_test() { runuser -u "$TU" -- env HOME="$STATE" GIT_TERMINAL_PROMPT=0 "$@"; }

TS="$(date -u +%Y%m%dT%H%M%SZ)"
RUN="$STATE/runs/${TS}-hazirlik"
if [ -e "$RUN" ]; then
  echo "kosu dizini zaten var, silinmedi: $RUN" >&2
  exit 2
fi
install -d -o "$TU" -g "$TU" -m 750 "$RUN"

# Hata olursa koşu dizini, günlükler ve vps-test.json kalır; iş akışı raporu yine alır.
basarisiz() {
  local asama="$1" neden="$2"
  printf '{"durum":"basarisiz","asama":"%s","neden":"%s","publish_enabled":false}\n' "$asama" "$neden" >"$RUN/vps-test.json"
  uretim_fotograf sonra
  printf 'kosu=%s\n' "$RUN"
  printf 'silinen=0\n'
  exit 1
}

uretim_sha() {
  # Üretim deposu yalnız okunur. git başarısızsa .git dosyalarından okunur; sahiplik değiştirilmez.
  if [ ! -d "$PROD_APP/.git" ]; then echo olculemedi; return; fi
  if git -C "$PROD_APP" rev-parse HEAD 2>/dev/null; then return; fi
  local head ref
  head="$(cat "$PROD_APP/.git/HEAD" 2>/dev/null || true)"
  case "$head" in
    "ref: "*)
      ref="${head#ref: }"
      if [ -f "$PROD_APP/.git/$ref" ]; then cat "$PROD_APP/.git/$ref"
      else awk -v r="$ref" '$2==r{print $1}' "$PROD_APP/.git/packed-refs" 2>/dev/null | head -1; fi ;;
    "") echo olculemedi ;;
    *) echo "$head" ;;
  esac
}

uretim_fotograf() {
  local ek="$1" f="$RUN/uretim-$1.txt"
  {
    echo "zaman=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "uretim_sha=$(uretim_sha)"
    echo "uretim_kod_sahip=$(stat -c '%U:%G %a' "$PROD_APP" 2>/dev/null || echo yok)"
    echo "uretim_veri_sahip=$(stat -c '%U:%G %a' "$PROD_STATE" 2>/dev/null || echo yok)"
    echo "--- servisler"
    systemctl list-units 'agroengine*' --all --no-legend --plain 2>/dev/null | awk '{print $1, $3, $4}' | sort
    echo "--- yuk"
    cat /proc/loadavg
    free -m | awk 'NR==2{print "ram_kullanilan_mb=" $3, "ram_toplam_mb=" $2}'
  } >"$f" 2>&1 || true
  [ "$ek" = once ] || true
}

uretim_fotograf once

sahiplik() {
  {
    echo "--- $1"
    stat -c '%U:%G %a %n' "$APP" "$SRC" "$SRC/.git" "$VENV" "$STATE" 2>&1 || true
  } >>"$RUN/git-sahiplik.txt"
}
sahiplik "once"

# Önceki koşulardan kalan sahiplik: kaynak dizini test kullanıcısına ait değilse yalnız bu dizin düzeltilir.
if [ -d "$SRC" ] && [ "$(stat -c %U "$SRC")" != "$TU" ]; then
  echo "duzeltme: $SRC sahibi $(stat -c %U "$SRC") idi, $TU yapildi" >>"$RUN/git-sahiplik.txt"
  chown -R "$TU:$TU" "$SRC"
fi
if [ ! -d "$SRC/.git" ]; then
  install -d -o "$TU" -g "$TU" -m 755 "$SRC"
  as_test git clone --quiet "$REPO_URL" "$SRC" >>"$RUN/git.log" 2>&1 || basarisiz git "clone basarisiz; git.log"
fi
{
  as_test git -C "$SRC" remote set-url origin "$REPO_URL" &&
  as_test git -C "$SRC" fetch --quiet origin "$REF" &&
  as_test git -C "$SRC" checkout --quiet --force FETCH_HEAD
} >>"$RUN/git.log" 2>&1 || basarisiz git "remote/fetch/checkout basarisiz; git.log"
TEST_SHA="$(as_test git -C "$SRC" rev-parse HEAD 2>>"$RUN/git.log")" || basarisiz git "rev-parse basarisiz; git.log"
SHA7="${TEST_SHA:0:7}"
sahiplik "git sonrasi"
PROD_SHA="$(uretim_sha)"
printf 'test_sha=%s\n' "$TEST_SHA"
printf 'uretim_sha=%s\n' "$PROD_SHA"

HEDEF="$STATE/runs/${TS}-${SHA7}"
if [ -e "$HEDEF" ]; then
  basarisiz hazirlik "kosu dizini zaten var: $HEDEF"
fi
mv "$RUN" "$HEDEF"
RUN="$HEDEF"
printf '%s\n' "$TEST_SHA" >"$RUN/TEST_SHA"
printf '%s\n' "$PROD_SHA" >"$RUN/URETIM_SHA"

if [ ! -x "$VENV/bin/python" ]; then
  install -d -o "$TU" -g "$TU" -m 755 "$VENV"
  { as_test python3 -m venv "$VENV" && as_test "$VENV/bin/pip" install -q -r "$SRC/requirements.txt"; } \
    >>"$RUN/python-kurulum.log" 2>&1 || basarisiz python "venv kurulamadi; python-kurulum.log"
fi

# İçe aktarma denetimi asıl koşuyla aynı koşulda: kaynak dizininde, PYTHONPATH ile, test kullanıcısıyla.
if ! (cd "$SRC" && as_test PYTHONPATH="$SRC" "$VENV/bin/python" -c 'import app.vps_pr_test') >"$RUN/python-import.log" 2>&1; then
  if [ -f "$SRC/app/vps_pr_test.py" ]; then
    basarisiz python-import "app.vps_pr_test ice aktarilamadi; python-import.log"
  fi
  basarisiz python-import "bu ref icinde app.vps_pr_test yok"
fi
echo "import=tamam" >>"$RUN/python-import.log"

# Sınıflandırma senaryosu: üretim hazinesi yalnız kopyalanır (açılmaz, kilitlenmez); kopya koşu dizininde kalır.
EK_ORTAM=()
if [ "$SENARYO" = "siniflandirma" ]; then
  if [ -f "$PROD_STATE/research.duckdb" ]; then
    cp "$PROD_STATE/research.duckdb" "$RUN/hazine_kopya.duckdb"
    [ -f "$PROD_STATE/research.duckdb.wal" ] && cp "$PROD_STATE/research.duckdb.wal" "$RUN/hazine_kopya.duckdb.wal"
    chown "$TU:$TU" "$RUN"/hazine_kopya.duckdb*
    ls -la "$RUN"/hazine_kopya.duckdb* >"$RUN/hazine-kopya.txt"
    EK_ORTAM+=(--setenv=HAZINE_KOPYA="$RUN/hazine_kopya.duckdb")
  else
    echo "uretim hazinesi yok: $PROD_STATE/research.duckdb" >"$RUN/hazine-kopya.txt"
  fi
  if [ -d "$PROD_STATE/pc_import" ]; then
    EK_ORTAM+=(--setenv=HAZINE_JSONL_DIZIN="$PROD_STATE/pc_import")
  fi
fi

UNIT="agroengine-pr-test-${TS}"
# Bellek, systemd özetinden bağımsız olarak koşu boyunca örneklenir: MemoryCurrent ve cgroup memory.peak.
bellek_ornekle() {
  local cg="/sys/fs/cgroup/system.slice/${UNIT}.service"
  echo "zaman memory_current_bayt cgroup_memory_peak_bayt" >"$RUN/bellek-ornek.txt"
  while :; do
    printf '%s %s %s\n' "$(date -u +%H:%M:%S)" \
      "$(systemctl show -p MemoryCurrent --value "${UNIT}.service" 2>/dev/null || echo -)" \
      "$(cat "$cg/memory.peak" 2>/dev/null || echo -)" >>"$RUN/bellek-ornek.txt"
    sleep 2
  done
}
bellek_ornekle &
ORNEKLEYICI=$!
# Betik nasıl biterse bitsin (hata, sinyal) örnekleyici arka planda kalmaz.
ornekleyici_durdur() {
  if [ -n "${ORNEKLEYICI:-}" ]; then
    pkill -P "$ORNEKLEYICI" 2>/dev/null || true
    kill "$ORNEKLEYICI" 2>/dev/null || true
    wait "$ORNEKLEYICI" 2>/dev/null || true
    ORNEKLEYICI=""
  fi
}
trap ornekleyici_durdur EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

set +e
systemd-run --collect --wait --pipe --uid="$TU" \
  --unit="$UNIT" \
  --property=CPUQuota=50% \
  --property=MemoryMax=4G \
  --property=CPUWeight=20 \
  --working-directory="$SRC" \
  --setenv=HF_HUB_OFFLINE=1 \
  --setenv=TRANSFORMERS_OFFLINE=1 \
  --setenv=PYTHONPATH="$SRC" \
  "${EK_ORTAM[@]}" \
  "$VENV/bin/python" -m app.vps_pr_test --senaryo "$SENARYO" --cikti "$RUN" --run-id "${TS}-${SHA7}" \
  >"$RUN/python.log" 2>"$RUN/systemd-run.log"
KOD=$?
set -e
ornekleyici_durdur
cat "$RUN/python.log"
# systemd-run --wait sonunda CPU süresi ve bellek tepesini yazar; ölçüm buradan okunur.
grep -E 'CPU time consumed|Memory peak|Service runtime|Finished with result' "$RUN/systemd-run.log" >"$RUN/kaynak-olcum.txt" || echo "olculemedi: systemd-run ozeti yok" >"$RUN/kaynak-olcum.txt"
awk 'NR>1 && $2 ~ /^[0-9]+$/ {if ($2>c) c=$2} NR>1 && $3 ~ /^[0-9]+$/ {if ($3>p) p=$3} NR>1 {n++}
     END {print "ornek_sayisi=" n+0;
          print "ornek_memory_current_tepe_mb=" (c ? sprintf("%.1f", c/1048576) : "olculemedi");
          print "ornek_cgroup_peak_mb=" (p ? sprintf("%.1f", p/1048576) : "olculemedi")}' \
  "$RUN/bellek-ornek.txt" >>"$RUN/kaynak-olcum.txt"
uretim_fotograf sonra
if [ "$KOD" -ne 0 ] && [ ! -s "$RUN/vps-test.json" ]; then
  basarisiz calisma "python cikis kodu $KOD; python.log ve systemd-run.log"
fi
printf 'cikis_kodu=%s\n' "$KOD"
printf 'kosu=%s\n' "$RUN"
printf 'silinen=0\n'
