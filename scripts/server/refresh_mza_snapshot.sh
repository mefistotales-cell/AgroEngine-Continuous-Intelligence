#!/usr/bin/env bash
# Canlı AgroEngine DuckDB arşivinin salt okunur anlık görüntüsü.
# Kaynak dosya duckdb ile açılmaz; okuyucu kilit almaz. Kopya doğrulanır, 0640 yapılır
# ve aynı dosya sisteminde atomik olarak research-readonly.duckdb adıyla değiştirilir.
# Başarısızlıkta önceki anlık görüntü durur. Yayın yok.
set -euo pipefail

SOURCE="${MZA_ARCHIVE_SOURCE:-/var/lib/agroengine/research.duckdb}"
DEST_DIR="${MZA_SNAPSHOT_DIR:-/var/lib/agroengine/snapshot}"
DEST_NAME="${MZA_SNAPSHOT_NAME:-research-readonly.duckdb}"
if [ -n "${MZA_PYTHON:-}" ]; then
  PY="$MZA_PYTHON"
elif [ -x /opt/agroengine/venv/bin/python ]; then
  PY=/opt/agroengine/venv/bin/python
else
  PY=python3
fi

if [ -L "$SOURCE" ] || [ ! -f "$SOURCE" ]; then
  echo "HATA: kaynak arşiv yok" >&2
  exit 1
fi
if [ -e "${SOURCE}.wal" ]; then
  echo "HATA: kaynakta bekleyen WAL var; anlık görüntü alınmadı" >&2
  exit 1
fi

mkdir -p "$DEST_DIR"
dest="${DEST_DIR%/}/${DEST_NAME}"
if [ "$(realpath "$SOURCE")" = "$(realpath -m "$dest")" ]; then
  echo "HATA: kaynak ve hedef aynı dosya" >&2
  exit 1
fi

umask 077
tmp=$(mktemp "${DEST_DIR%/}/.research-readonly.XXXXXXXX")
trap 'rm -f "$tmp"' EXIT

# Kopya sırasında kaynak değişirse (boyut, zaman, düğüm) yarım dosya yayınlanmaz.
read -r size1 mtime1 ino1 < <(stat -c '%s %Y %i' "$SOURCE")
cp -- "$SOURCE" "$tmp"
read -r size2 mtime2 ino2 < <(stat -c '%s %Y %i' "$SOURCE")
if [ "$size1 $mtime1 $ino1" != "$size2 $mtime2 $ino2" ]; then
  echo "HATA: kopya sırasında kaynak değişti" >&2
  exit 1
fi
if [ -e "${SOURCE}.wal" ]; then
  echo "HATA: kopya sırasında WAL belirdi" >&2
  exit 1
fi

# Doğrulama yalnız geçici kopyada. Canlı arşiv açılmaz.
"$PY" - "$tmp" <<'PY'
import sys
import duckdb

path = sys.argv[1]
required = {"knowledge_entries", "run_ledger"}
try:
    con = duckdb.connect(path, read_only=True, config={"threads": "1", "memory_limit": "256MB"})
except duckdb.Error:
    sys.stderr.write("HATA: kopya açılmadı\n")
    raise SystemExit(1)
try:
    names = {row[0] for row in con.execute("SHOW TABLES").fetchall()}
    if not required <= names:
        sys.stderr.write("HATA: gerekli tablolar yok\n")
        raise SystemExit(1)
    con.execute(
        "SELECT kind, key, digest, payload, sources, origin, recorded FROM knowledge_entries LIMIT 1"
    ).fetchall()
    con.execute("SELECT run_id, ts, summary FROM run_ledger LIMIT 1").fetchall()
finally:
    con.close()
PY

chmod 0640 "$tmp"
sync -f "$tmp"
mv -f "$tmp" "$dest"
trap - EXIT
rm -f "${dest}.wal"
sync -f "$dest"
echo "anlık görüntü güncellendi"
