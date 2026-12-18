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

# Sınıflandırma senaryosu: üretim hazinesi açılmaz/kilitlenmez; önce/sonra kimlik+SHA-256 doğrulamalı tutarlı kopya alınır.
# Doğrulama ve olası WAL birleştirme yalnız koşu dizinindeki kopyada yapılır; pc_import da kopyadan okunur.
dosya_kimlik() {
  "$VENV/bin/python" -c 'import os,sys; s=os.stat(sys.argv[1], follow_symlinks=False); print("%d %d %d %d" % (s.st_size, s.st_ino, s.st_mtime_ns, s.st_ctime_ns))' "$1"
}
dosya_ozet() {
  sha256sum -- "$1" | awk 'NR==1 { print $1 }'
}
hazine_tutarli_kopyala() {
  local kaynak="$PROD_STATE/research.duckdb"
  local hedef="$RUN/hazine_kopya.duckdb"
  local tmp_db="$RUN/.hazine_kopya.duckdb.tmp"
  local tmp_wal="$RUN/.hazine_kopya.duckdb.tmp.wal"
  local deneme id1 sum1 id2 sum2 sumtmp wal_var wal_id1 wal_sum1 wal_id2 wal_sum2 wal_sumtmp
  if [ -L "$kaynak" ] || [ ! -f "$kaynak" ]; then
    echo "uretim hazinesi yok: $kaynak" >"$RUN/hazine-kopya.txt"
    return 1
  fi
  for deneme in 1 2 3; do
    rm -f "$tmp_db" "$tmp_wal"
    wal_var=0
    [ -f "${kaynak}.wal" ] && wal_var=1
    id1=$(dosya_kimlik "$kaynak") || continue
    sum1=$(dosya_ozet "$kaynak") || continue
    if [ "$wal_var" -eq 1 ]; then
      wal_id1=$(dosya_kimlik "${kaynak}.wal") || continue
      wal_sum1=$(dosya_ozet "${kaynak}.wal") || continue
    fi
    cp -- "$kaynak" "$tmp_db" || continue
    if [ "$wal_var" -eq 1 ]; then
      cp -- "${kaynak}.wal" "$tmp_wal" || continue
    fi
    # Kopya sırasında WAL belirmiş ya da kaybolmuşsa tutarsız sayılır.
    if [ "$wal_var" -eq 0 ] && [ -e "${kaynak}.wal" ]; then
      sleep 1
      continue
    fi
    if [ "$wal_var" -eq 1 ] && [ ! -f "${kaynak}.wal" ]; then
      sleep 1
      continue
    fi
    id2=$(dosya_kimlik "$kaynak") || continue
    sum2=$(dosya_ozet "$kaynak") || continue
    sumtmp=$(dosya_ozet "$tmp_db") || continue
    if [ "$id1" != "$id2" ] || [ "$sum1" != "$sum2" ] || [ "$sumtmp" != "$sum2" ]; then
      sleep 1
      continue
    fi
    if [ "$wal_var" -eq 1 ]; then
      wal_id2=$(dosya_kimlik "${kaynak}.wal") || continue
      wal_sum2=$(dosya_ozet "${kaynak}.wal") || continue
      wal_sumtmp=$(dosya_ozet "$tmp_wal") || continue
      if [ "$wal_id1" != "$wal_id2" ] || [ "$wal_sum1" != "$wal_sum2" ] || [ "$wal_sumtmp" != "$wal_sum2" ]; then
        sleep 1
        continue
      fi
    fi
    # Doğrulama (ve varsa WAL checkpoint) yalnız geçici kopyada yapılır; canlı arşiv açılmaz.
    if "$VENV/bin/python" - "$tmp_db" "$wal_var" <<'PY'
import sys, duckdb
yol, wal_var = sys.argv[1], sys.argv[2] == "1"
if wal_var:
    con = duckdb.connect(yol, config={"threads": "1", "memory_limit": "256MB"})
    try:
        con.execute("CHECKPOINT")
    finally:
        con.close()
con = duckdb.connect(yol, read_only=True, config={"threads": "1", "memory_limit": "256MB"})
try:
    tablolar = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
    if not tablolar:
        raise SystemExit(1)
finally:
    con.close()
PY
    then
      rm -f "$tmp_wal"
      mv -f "$tmp_db" "$hedef"
      chown "$TU:$TU" "$hedef"
      chmod 640 "$hedef"
      {
        echo "kopya_durum=tamam deneme=$deneme wal=$wal_var sha256=$sumtmp"
        ls -la "$hedef"
      } >"$RUN/hazine-kopya.txt"
      return 0
    fi
    sleep 1
  done
  rm -f "$tmp_db" "$tmp_wal"
  echo "hazine tutarli kopyalanamadi (3 deneme basarisiz)" >"$RUN/hazine-kopya.txt"
  return 1
}

# kimlik-v2: üretim veritabanı ve varsa WAL için SHA-256 + dosya kimliği (boyut, inode, mtime, ctime).
# Yalnız dosya baytları okunur; DuckDB açılmaz, kilitlenmez, WAL birleştirilmez.
uretim_db_kayit() {
  local ek="$1" db="$PROD_STATE/research.duckdb" wal="$PROD_STATE/research.duckdb.wal"
  "$VENV/bin/python" - "$ek" "$db" "$wal" >"$RUN/uretim-db-$ek.json" <<'PY' || echo '{"db_sha256":"olculemedi"}' >"$RUN/uretim-db-$ek.json"
import datetime, hashlib, json, os, sys
ek, db, wal = sys.argv[1:4]
def ozet(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()
def kimlik(yol):
    s = os.stat(yol, follow_symlinks=False)
    return f"{s.st_size} {s.st_ino} {s.st_mtime_ns} {s.st_ctime_ns}"
r = {"asama": ek, "zaman": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "db": db}
if os.path.isfile(db) and not os.path.islink(db):
    r["db_sha256"], r["db_kimlik"] = ozet(db), kimlik(db)
else:
    r["db_sha256"], r["db_kimlik"] = "olculemedi", "yok"
r["wal_var"] = os.path.isfile(wal)
r["wal_sha256"] = ozet(wal) if r["wal_var"] else None
r["wal_kimlik"] = kimlik(wal) if r["wal_var"] else None
print(json.dumps(r, ensure_ascii=False))
PY
}

EK_ORTAM=()
if [ "$SENARYO" = "kimlik-v2" ]; then
  uretim_db_kayit once
fi
if [ "$SENARYO" = "siniflandirma" ] || [ "$SENARYO" = "eksik" ] || [ "$SENARYO" = "kimlik-v2" ]; then
  if hazine_tutarli_kopyala; then
    EK_ORTAM+=(--setenv=HAZINE_KOPYA="$RUN/hazine_kopya.duckdb")
  fi
  if [ -d "$PROD_STATE/pc_import" ]; then
    PC_KOPYA="$RUN/pc_import_kopya"
    install -d -m 750 "$PC_KOPYA"
    if find "$PROD_STATE/pc_import" -maxdepth 1 -type f -name '*.jsonl' -exec cp -- {} "$PC_KOPYA/" +; then
      chown -R "$TU:$TU" "$PC_KOPYA"
      chmod 640 "$PC_KOPYA"/*.jsonl 2>/dev/null || true
      EK_ORTAM+=(--setenv=HAZINE_JSONL_DIZIN="$PC_KOPYA")
    else
      echo "pc_import kopyalanamadi: $PROD_STATE/pc_import" >>"$RUN/hazine-kopya.txt"
      EK_ORTAM+=(--setenv=HAZINE_JSONL_HATA="pc_import kopyalanamadi")
    fi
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
if [ "$SENARYO" = "kimlik-v2" ]; then
  uretim_db_kayit sonra
  # Karşılaştırma: SHA-256 veya dosya kimliği farklıysa ya da ölçülemediyse koşu başarısız.
  if "$VENV/bin/python" - "$RUN" >>"$RUN/uretim-db-karsilastirma.txt" 2>&1 <<'PY'
import json, sys
from pathlib import Path
k = Path(sys.argv[1])
once = json.loads((k / "uretim-db-once.json").read_text())
sonra = json.loads((k / "uretim-db-sonra.json").read_text())
alanlar = ("db_sha256", "db_kimlik", "wal_var", "wal_sha256", "wal_kimlik")
fark = [a for a in alanlar if once.get(a) != sonra.get(a)]
print("uretim_db_once=" + json.dumps(once, ensure_ascii=False))
print("uretim_db_sonra=" + json.dumps(sonra, ensure_ascii=False))
if "olculemedi" in (once.get("db_sha256"), sonra.get("db_sha256")):
    print("uretim_db_karsilastirma=olculemedi")
    raise SystemExit(1)
print("uretim_db_karsilastirma=" + ("degismedi" if not fark else "degisti:" + ",".join(fark)))
raise SystemExit(0 if not fark else 1)
PY
  then :; else
    echo "uretim DB once/sonra karsilastirmasi basarisiz" >&2
    [ "$KOD" -eq 0 ] && KOD=1
  fi
  cat "$RUN/uretim-db-karsilastirma.txt"
fi
if [ "$KOD" -ne 0 ] && [ ! -s "$RUN/vps-test.json" ]; then
  basarisiz calisma "python cikis kodu $KOD; python.log ve systemd-run.log"
fi
printf 'cikis_kodu=%s\n' "$KOD"
printf 'kosu=%s\n' "$RUN"
printf 'silinen=0\n'
