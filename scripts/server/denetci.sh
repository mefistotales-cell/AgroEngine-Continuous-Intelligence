#!/usr/bin/env bash
# AgroEngine Üst-Denetçi (Supervisor) betiği.
# cycle.sh'tan bağımsız olarak cron veya systemd timer ile çalışır; cycle.sh takılsa bile
# durumu yakalar, güvenli Seviye-1/2 onarım uygular ve sıfır-PII sağlık raporu üretir.
# Veri silme, git rollback, sır/sunucu ayarı değişikliği ve yayınlama (publish_enabled=false) YOKTUR.
set -euo pipefail

APP="${AGROENGINE_APP:-/opt/agroengine/app}"
STATE="${AGROENGINE_STATE:-/var/lib/agroengine}"
PY="${AGROENGINE_PY:-/opt/agroengine/venv/bin/python}"
MODE="${DENETCI_MODE:---heal}"

LOCK_DIR="$STATE/locks"
LOCK_FILE="$LOCK_DIR/denetci.lock"
REPORT_JSON="${DENETCI_REPORT_JSON:-$STATE/sistem_denetci_raporu.json}"
REPORT_MD="${DENETCI_REPORT_MD:-$STATE/sistem_denetci_raporu.md}"
LOG_FILE="$STATE/denetci.log"

mkdir -p "$LOCK_DIR"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  printf '%s denetci: başka bir denetçi örneği çalışıyor, atlandı\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >>"$LOG_FILE"
  exit 0
fi

printf '%s\n' "$$" >"$LOCK_FILE"
cd "$APP"

case "$MODE" in
  --check|--heal) ;;
  *)
    printf '%s denetci: geçersiz DENETCI_MODE=%s (yalnızca --check veya --heal)\n' \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$MODE" >>"$LOG_FILE"
    exit 2
    ;;
esac

if "$PY" -m app.sistem_denetci "$MODE" \
  --state "$STATE" \
  --app-dir "$APP" \
  --out "$REPORT_JSON" \
  --md-out "$REPORT_MD" >>"$LOG_FILE" 2>&1; then
  printf '%s denetci: tamamlandı (%s)\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$MODE" >>"$LOG_FILE"
else
  rc=$?
  printf '%s denetci: çıkış=%s (%s)\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$rc" "$MODE" >>"$LOG_FILE"
  exit "$rc"
fi
