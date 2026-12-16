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
# Kaynak dizini agroengine-test kullanıcısına aittir; root git için yalnız bu dizine güven verilir.
GIT=(git -c "safe.directory=$SRC")
if [ ! -d "$SRC/.git" ]; then
  "${GIT[@]}" clone --quiet "$REPO_URL" "$SRC"
fi
"${GIT[@]}" -C "$SRC" remote set-url origin "$REPO_URL"
"${GIT[@]}" -C "$SRC" fetch --quiet origin "$REF"
"${GIT[@]}" -C "$SRC" checkout --quiet --force FETCH_HEAD
TEST_SHA="$("${GIT[@]}" -C "$SRC" rev-parse HEAD)"
SHA7="$("${GIT[@]}" -C "$SRC" rev-parse --short=7 HEAD)"
if [ -d "$PROD_APP/.git" ]; then
  PROD_SHA="$(git -c "safe.directory=$PROD_APP" -C "$PROD_APP" rev-parse HEAD)"
else
  PROD_SHA="olculemedi"
fi
printf 'test_sha=%s\n' "$TEST_SHA"
printf 'uretim_sha=%s\n' "$PROD_SHA"

TS="$(date -u +%Y%m%dT%H%M%SZ)"
RUN="$STATE/runs/${TS}-${SHA7}"
if [ -e "$RUN" ]; then
  echo "kosu dizini zaten var, silinmedi: $RUN" >&2
  exit 2
fi
mkdir -p "$RUN"
printf '%s\n' "$TEST_SHA" >"$RUN/TEST_SHA"
printf '%s\n' "$PROD_SHA" >"$RUN/URETIM_SHA"
chown -R agroengine-test:agroengine-test "$SRC" "$RUN" "$APP"

VENV="$APP/venv"
if [ ! -x "$VENV/bin/python" ]; then
  runuser -u agroengine-test -- python3 -m venv "$VENV"
  runuser -u agroengine-test -- "$VENV/bin/pip" install -q -r "$SRC/requirements.txt"
fi

# Ön denetim kaynak dizininde ve PYTHONPATH ile yapılır; asıl koşuyla aynı koşul.
IMPORT_HATA="$RUN/import-hatasi.txt"
if ! (cd "$SRC" && runuser -u agroengine-test -- env PYTHONPATH="$SRC" "$VENV/bin/python" -c 'import app.vps_pr_test') >/dev/null 2>"$IMPORT_HATA"; then
  if [ -f "$SRC/app/vps_pr_test.py" ]; then NEDEN="app.vps_pr_test ice aktarilamadi; ayrinti import-hatasi.txt"; else NEDEN="bu ref icinde app.vps_pr_test yok"; fi
  printf '{"durum":"olculemedi","neden":"%s","publish_enabled":false}\n' "$NEDEN" >"$RUN/vps-test.json"
  printf 'kosu=%s\n' "$RUN"
  printf 'silinen=0\n'
  exit 0
fi

systemd-run --collect --wait --pipe --uid=agroengine-test \
  --unit="agroengine-pr-test-${TS}" \
  --property=CPUQuota=50% \
  --property=MemoryMax=4G \
  --property=CPUWeight=20 \
  --working-directory="$SRC" \
  --setenv=HF_HUB_OFFLINE=1 \
  --setenv=TRANSFORMERS_OFFLINE=1 \
  --setenv=PYTHONPATH="$SRC" \
  "$VENV/bin/python" -m app.vps_pr_test --senaryo "$SENARYO" --cikti "$RUN" --run-id "${TS}-${SHA7}"

printf 'kosu=%s\n' "$RUN"
printf 'silinen=0\n'
