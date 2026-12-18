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

# durum-kontrol: üretim verisine ve servislerine müdahale etmeyen salt okunur durum incelemesi; yalnız /tmp altında
# geçici dizin oluşturur. Dizin oluşturma, kullanıcı ekleme ve chown'dan ÖNCE çalışır ve çıkar.
# Hiçbir şeyi silmez, durdurmaz, değiştirmez. Çıktılar yalnız mktemp ile açılan geçici dizine yazılır; iş akışı bu dizini
# yapıt olarak alır. Tüm metinler maskelenir, sonra ikinci kez taranır; eşleşme kalırsa ham çıktı verilmez.
if [ "$SENARYO" = "durum-kontrol" ]; then
  # Ölçüm komutları (inactive/failed birimde systemctl status=3, bitmiş süreçte readlink=1, yetkisiz journalctl=1)
  # sıfırdan farklı dönebilir; bu dal hata yüzünden yarıda kesilmemeli, kosu= her durumda basılmalı.
  set +e
  set +o pipefail
  DK_STATE=${DK_STATE:-/var/lib/agroengine-test}
  DK_PROD_STATE=${DK_PROD_STATE:-/var/lib/agroengine}
  DK_PROD_APP=${DK_PROD_APP:-/opt/agroengine/app}
  DK_CGROUP_KOK=${DK_CGROUP_KOK:-/sys/fs/cgroup}
  DK_PROC_KOK=${DK_PROC_KOK:-/proc}
  DK_SHA7=88032ff
  DK_TMP=$(mktemp -d "${TMPDIR:-/tmp}/agroengine-durum-kontrol.XXXXXXXX") || exit 2
  DK_HAM="$DK_TMP/.ham"
  mkdir -p "$DK_HAM" "$DK_TMP/cikti"
  # Ölçülemeyen alanlar: eksik bilgi başarılı ölçüm gibi görünmesin. Her kayıt "alan<TAB>neden".
  DK_OLCUM="$DK_HAM/02-olculemeyen.txt"
  : > "$DK_OLCUM"
  dk_olculemedi() { printf '%s\t%s\n' "$1" "$2" >> "$DK_OLCUM"; }
  # dk_arac <komut>: 0 varsa; yoksa nedeni yazar ve 1 döner.
  dk_arac() { command -v "$1" >/dev/null 2>&1 && return 0; DK_ARAC_NEDEN="$1 komutu PATH icinde yok"; return 1; }
  # dk_neden <rc> <cikti>: sıfırdan farklı çıkışın nedeni.
  dk_neden() {
    if printf '%s' "$2" | grep -iE 'access denied|permission denied|insufficient permissions|yetki' >/dev/null; then
      DK_NEDEN="erisim reddedildi (cikis $1)"
    elif [ "$1" -eq 127 ]; then
      DK_NEDEN="komut bulunamadi (cikis 127)"
    else
      DK_NEDEN="komut cikis $1 ile basarisiz"
    fi
  }

  {
    echo "durum_kontrol_zaman=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "tanim=uretim verisine ve servislerine mudahale etmeyen salt okunur durum incelemesi; yalniz /tmp altinda gecici dizin olusturur"
    echo "uretim_mudahalesi=yok (tasarim geregi; kanit degildir)"
    echo "gecici_yazma=$DK_TMP (/tmp altinda gecici dizin; uretim yollarina yazilmaz)"
  } > "$DK_HAM/00-ozet.txt"

  # publish_enabled: üretimin gerçek yapılandırmasından salt okunur (yalnız dosya okuma). Kaynak: app/core.py
  # CONFIG = <depo kökü>/config/research.json; üretimde /opt/agroengine/app/config/research.json.
  python3 - "$DK_PROD_APP/config/research.json" "$DK_HAM/01-publish-enabled.txt" <<'PY' || echo "publish_enabled=olculemedi kaynak=$DK_PROD_APP/config/research.json neden=python hatasi" > "$DK_HAM/01-publish-enabled.txt"
import json, sys
kaynak, hedef = sys.argv[1:3]
try:
    with open(kaynak, encoding="utf-8") as f:
        veri = json.load(f)
    if not isinstance(veri, dict) or "publish_enabled" not in veri:
        deger, neden = "olculemedi", "ayristirilamadi: publish_enabled alani yok"
    else:
        v = veri["publish_enabled"]
        deger, neden = (json.dumps(v) if isinstance(v, bool) else "olculemedi"), ("" if isinstance(v, bool) else "ayristirilamadi: publish_enabled mantiksal deger degil")
except FileNotFoundError:
    deger, neden = "olculemedi", "dosya yok"
except PermissionError:
    deger, neden = "olculemedi", "izin yok"
except (OSError, ValueError) as e:
    deger, neden = "olculemedi", ("ayristirilamadi: JSON okunamadi" if isinstance(e, ValueError) else f"okunamadi ({type(e).__name__})")
satir = f"publish_enabled={deger} kaynak={kaynak}" + (f" neden={neden}" if neden else "")
with open(hedef, "w", encoding="utf-8") as f:
    f.write(satir + "\n")
PY
  [ -s "$DK_HAM/01-publish-enabled.txt" ] || echo "publish_enabled=olculemedi kaynak=$DK_PROD_APP/config/research.json neden=kayit yok" > "$DK_HAM/01-publish-enabled.txt"

  # 1. pr-test birimleri
  DK_BIRIMLER=""
  if ! dk_arac systemctl; then
    echo "olculemedi: pr-test birim listesi; neden=$DK_ARAC_NEDEN" > "$DK_HAM/10-birimler.txt"
    dk_olculemedi "systemctl" "$DK_ARAC_NEDEN"
    dk_olculemedi "pr_test_birimleri" "$DK_ARAC_NEDEN"
  else
    dk_cikti=$(systemctl list-units 'agroengine-pr-test-*' --all --no-legend --plain 2>&1); dk_rc=$?
    if [ "$dk_rc" -ne 0 ]; then
      dk_neden "$dk_rc" "$dk_cikti"
      { printf '%s\n' "$dk_cikti"; echo "olculemedi: pr-test birim listesi; neden=$DK_NEDEN"; } > "$DK_HAM/10-birimler.txt"
      dk_olculemedi "systemctl" "$DK_NEDEN"
      dk_olculemedi "pr_test_birimleri" "$DK_NEDEN"
    else
      printf '%s\n' "$dk_cikti" > "$DK_HAM/10-birimler.txt"
      DK_BIRIMLER=$(printf '%s\n' "$dk_cikti" | awk '{print $1}' | grep -E '^agroengine-pr-test-' )
      [ -n "$DK_BIRIMLER" ] || echo "agroengine-pr-test-* birimi listelenmedi (systemctl basarili, eslesen birim yok)" >> "$DK_HAM/10-birimler.txt"
    fi
  fi
  : > "$DK_HAM/11-birim-ayrinti.txt"
  for u in $DK_BIRIMLER; do
    {
      echo "=== $u"
      dk_cikti=$(systemctl show "$u" -p Id -p ActiveState -p SubState -p Result -p ExecMainPID -p ExecMainStartTimestamp \
        -p ExecMainExitTimestamp -p CPUUsageNSec -p MemoryCurrent -p MemoryPeak -p MemorySwapCurrent \
        -p MemorySwapPeak -p TasksCurrent -p CPUQuotaPerSecUSec -p MemoryMax -p KillMode -p WorkingDirectory \
        -p ControlGroup 2>&1); dk_rc=$?
      printf '%s\n' "$dk_cikti"
      if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: systemctl show $u; neden=$DK_NEDEN"; dk_olculemedi "birim_ozellikleri:$u" "$DK_NEDEN"; fi
      echo "--- status"
      # inactive/failed birimde systemctl status 3 döner; bu bir hata değildir, çıktı yine yazılır.
      systemctl status "$u" --no-pager --full 2>&1 | head -40
      echo "--- surecler"
      if ! dk_arac systemd-cgls; then
        echo "olculemedi: systemd-cgls; neden=$DK_ARAC_NEDEN"; dk_olculemedi "cgls:$u" "$DK_ARAC_NEDEN"
      else
        dk_cikti=$(systemd-cgls --no-pager -u "$u" 2>&1); dk_rc=$?
        printf '%s\n' "$dk_cikti"
        if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: systemd-cgls $u; neden=$DK_NEDEN"; dk_olculemedi "cgls:$u" "$DK_NEDEN"; fi
      fi
      cg=$(systemctl show -p ControlGroup --value "$u" 2>/dev/null)
      if [ -z "$cg" ]; then
        echo "olculemedi: cgroup surecleri; neden=ControlGroup okunamadi"; dk_olculemedi "cgroup_surecleri:$u" "ControlGroup okunamadi"
      elif [ ! -r "$DK_CGROUP_KOK$cg/cgroup.procs" ]; then
        echo "olculemedi: cgroup surecleri; neden=cgroup.procs okunamiyor ($DK_CGROUP_KOK$cg)"; dk_olculemedi "cgroup_surecleri:$u" "cgroup.procs okunamiyor"
      else
        while read -r p; do
          [ -n "$p" ] || continue
          if dk_arac ps; then
            dk_cikti=$(ps -o pid,ppid,user,etimes,pcpu,rss,stat,args -p "$p" --no-headers 2>/dev/null)
            if [ -n "$dk_cikti" ]; then printf '%s\n' "$dk_cikti"; else echo "olculemedi: ps pid $p; neden=surec olcum sirasinda bitmis olabilir"; dk_olculemedi "surec:$u:$p" "ps ciktisi yok; surec olcum sirasinda bitmis olabilir"; fi
          else
            echo "olculemedi: ps pid $p; neden=$DK_ARAC_NEDEN"; dk_olculemedi "surec:$u:$p" "$DK_ARAC_NEDEN"
          fi
          printf 'calisma_dizini='
          dk_cwd=$(readlink "$DK_PROC_KOK/$p/cwd" 2>/dev/null)
          if [ -n "$dk_cwd" ]; then printf '%s\n' "$dk_cwd"; else echo "olculemedi (surec olcum sirasinda bitmis olabilir)"; dk_olculemedi "calisma_dizini:$u:$p" "surec olcum sirasinda bitmis olabilir"; fi
        done < "$DK_CGROUP_KOK$cg/cgroup.procs"
      fi
      echo "--- journal (son 200)"
      if ! dk_arac journalctl; then
        echo "olculemedi: journal $u; neden=$DK_ARAC_NEDEN"; dk_olculemedi "journal:$u" "$DK_ARAC_NEDEN"
      else
        dk_cikti=$(journalctl -u "$u" --no-pager -n 200 -o short-iso 2>&1); dk_rc=$?
        printf '%s\n' "$dk_cikti"
        if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: journal $u; neden=$DK_NEDEN"; dk_olculemedi "journal:$u" "$DK_NEDEN"
        elif printf '%s' "$dk_cikti" | grep -iE 'insufficient permissions|not seeing messages from other users' >/dev/null; then
          echo "olculemedi: journal $u; neden=erisim reddedildi (yetki)"; dk_olculemedi "journal:$u" "erisim reddedildi (yetki)"
        fi
      fi
    } >> "$DK_HAM/11-birim-ayrinti.txt" 2>&1
  done
  [ -n "$DK_BIRIMLER" ] || echo "birim ayrintisi yok: birim listesi olculemedi ya da eslesen birim yok" > "$DK_HAM/11-birim-ayrinti.txt"
  {
    echo "--- pr-test surecleri (ps)"
    if ! dk_arac ps; then
      echo "olculemedi: ps; neden=$DK_ARAC_NEDEN"; dk_olculemedi "ps_surecleri" "$DK_ARAC_NEDEN"
    else
      dk_cikti=$(ps -eo pid,ppid,user,etimes,pcpu,rss,stat,args 2>&1); dk_rc=$?
      if [ "$dk_rc" -ne 0 ]; then
        dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: ps; neden=$DK_NEDEN"; dk_olculemedi "ps_surecleri" "$DK_NEDEN"
      else
        printf '%s\n' "$dk_cikti" | grep -E 'agroengine-test|app\.vps_pr_test|tekrar_anahtar_dogrula|systemd-run' | grep -v ' grep ' || echo "eslesen surec yok"
      fi
    fi
  } > "$DK_HAM/12-surecler.txt" 2>&1

  # 2. koşu dizinleri
  {
    if [ -d "$DK_STATE/runs" ]; then
      for d in "$DK_STATE"/runs/*/; do
        [ -d "$d" ] || continue
        printf '%s boyut=%s mtime=%s\n' "$d" "$(du -sh "$d" 2>/dev/null | awk '{print $1}')" "$(stat -c %y "$d" 2>/dev/null)"
      done
    else
      echo "kosu dizini yok: $DK_STATE/runs"
    fi
  } > "$DK_HAM/20-kosu-dizinleri.txt" 2>&1
  : > "$DK_HAM/21-kosu-88032ff.txt"
  DK_ONCE_DOSYALARI=()
  for d in "$DK_STATE"/runs/*"$DK_SHA7"*/; do
    [ -d "$d" ] || continue
    {
      echo "=== $d"
      ls -la --time-style=full-iso "$d" 2>&1
      [ -d "$d/kimlik-v2" ] && ls -la --time-style=full-iso "$d/kimlik-v2" 2>&1
      for f in uretim-db-once.json uretim-db-sonra.json uretim-db-karsilastirma.txt hazine-kopya.txt TEST_SHA URETIM_SHA; do
        if [ -f "$d$f" ]; then echo "--- $f"; cat "$d$f"; else echo "--- $f: yok"; fi
      done
      for f in systemd-run.log python.log; do
        if [ -f "$d$f" ]; then echo "--- $f (son 60 satir)"; tail -n 60 "$d$f"; else echo "--- $f: yok"; fi
      done
    } >> "$DK_HAM/21-kosu-88032ff.txt" 2>&1
    [ -f "$d/uretim-db-once.json" ] && DK_ONCE_DOSYALARI+=("$d/uretim-db-once.json")
  done
  [ -s "$DK_HAM/21-kosu-88032ff.txt" ] || echo "88032ff kosu dizini bulunamadi" > "$DK_HAM/21-kosu-88032ff.txt"

  # 3-4. üretim DB ve WAL: SHA-256 + stat, önce kaydıyla ayrı ayrı karşılaştırma
  python3 - "$DK_PROD_STATE/research.duckdb" "$DK_PROD_STATE/research.duckdb.wal" "$DK_HAM/30-uretim-db.json" \
      "$DK_HAM/31-uretim-db-karsilastirma.txt" "${DK_ONCE_DOSYALARI[@]}" <<'PY' || echo "okunamadi: uretim DB karsilastirmasi (python hatasi)" > "$DK_HAM/31-uretim-db-karsilastirma.txt"
import datetime, hashlib, json, os, sys
db, wal, simdi_yol, kars_yol = sys.argv[1:5]
once_yollari = sys.argv[5:]

def ozet(y):
    h = hashlib.sha256()
    with open(y, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()

def stat_bilgi(y):
    s = os.stat(y, follow_symlinks=False)
    return {"boyut": s.st_size, "dev": s.st_dev, "inode": s.st_ino, "mtime_ns": s.st_mtime_ns, "ctime_ns": s.st_ctime_ns}

def dosya(y):
    if os.path.isfile(y) and not os.path.islink(y):
        return {"var": True, "sha256": ozet(y), "stat": stat_bilgi(y)}
    return {"var": False, "sha256": None, "stat": None}

simdi = {"zaman": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
         "db": dict(dosya(db), yol=db), "wal": dict(dosya(wal), yol=wal)}
with open(simdi_yol, "w", encoding="utf-8") as f:
    json.dump(simdi, f, ensure_ascii=False, indent=1)

def once_kimlik(metin):
    # betik kaydı: "boyut inode mtime_ns ctime_ns" (dev yok)
    p = str(metin).split()
    if len(p) != 4:
        return None
    try:
        return dict(zip(("boyut", "inode", "mtime_ns", "ctime_ns"), map(int, p)))
    except ValueError:
        return None

def karsilastir(once, simdi_dosya, wal_mi):
    if once is None:
        return {"sonuc": "karsilastirilamadi", "neden": "once kaydi yok"}
    if wal_mi:
        once_var = bool(once.get("wal_var"))
        if not once_var and not simdi_dosya["var"]:
            return {"sonuc": "wal_yok", "neden": "WAL once de simdi de yok"}
        if once_var != simdi_dosya["var"]:
            return {"sonuc": "farkli", "farkli_alanlar": ["wal_var"]}
        once_sha, once_k = once.get("wal_sha256"), once_kimlik(once.get("wal_kimlik"))
    else:
        once_sha, once_k = once.get("db_sha256"), once_kimlik(once.get("db_kimlik"))
        if not simdi_dosya["var"]:
            return {"sonuc": "farkli", "farkli_alanlar": ["db_var"]}
    if once_sha in (None, "olculemedi") or once_k is None:
        return {"sonuc": "karsilastirilamadi", "neden": "once kaydi olculemedi ya da okunamadi"}
    fark = []
    if once_sha != simdi_dosya["sha256"]:
        fark.append("sha256")
    for alan in ("boyut", "inode", "mtime_ns", "ctime_ns"):
        if once_k[alan] != simdi_dosya["stat"][alan]:
            fark.append(alan)
    return {"sonuc": "farkli" if fark else "esit", "farkli_alanlar": fark}

satirlar = []
if not once_yollari:
    satirlar.append("once_kaydi=yok")
for yol in once_yollari or [None]:
    once = None
    if yol:
        try:
            with open(yol, encoding="utf-8") as f:
                once = json.load(f)
        except (OSError, ValueError):
            once = None
        satirlar.append(f"once_kaydi={yol} zaman={once.get('zaman') if isinstance(once, dict) else 'okunamadi'}")
    if not isinstance(once, dict):
        once = None
    for ad, wal_mi in (("db", False), ("wal", True)):
        r = karsilastir(once, simdi[ad], wal_mi)
        satirlar.append(f"{ad}_karsilastirma=" + json.dumps(r, ensure_ascii=False))
        if r["sonuc"] == "farkli":
            satirlar.append(f"not: {ad} farki kesin hukum degildir; once kaydindan sonra uretim yazicilari "
                            "(agroengine-cycle / timer) calismis olabilir. Uretim servislerinin son calisma zamanlarina bakin.")
satirlar.append("not: simdi alinan SHA tek basina 'degismedi' kaniti degildir; yalniz once kaydiyla karsilastirma anlamlidir.")
satirlar.append("not: once kaydindaki dosya kimligi dev icermez; boyut, inode, mtime_ns, ctime_ns karsilastirildi. dev simdi kaydinda var.")
with open(kars_yol, "w", encoding="utf-8") as f:
    f.write("\n".join(satirlar) + "\n")
PY

  # 5. üretim servisleri ve timer'lar
  {
    if ! dk_arac systemctl; then
      echo "olculemedi: uretim servisleri; neden=$DK_ARAC_NEDEN"; dk_olculemedi "uretim_servisleri" "$DK_ARAC_NEDEN"
    else
      dk_cikti=$(systemctl list-units 'agroengine*' --all --no-legend --plain 2>&1); dk_rc=$?
      printf '%s\n' "$dk_cikti"
      if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: uretim servisleri; neden=$DK_NEDEN"; dk_olculemedi "uretim_servisleri" "$DK_NEDEN"; fi
    fi
    echo "--- timerlar"
    if ! dk_arac systemctl; then
      echo "olculemedi: timerlar; neden=$DK_ARAC_NEDEN"; dk_olculemedi "timerlar" "$DK_ARAC_NEDEN"
    else
      dk_cikti=$(systemctl list-timers 'agroengine*' --all --no-pager 2>&1); dk_rc=$?
      printf '%s\n' "$dk_cikti"
      if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: timerlar; neden=$DK_NEDEN"; dk_olculemedi "timerlar" "$DK_NEDEN"; fi
    fi
    echo "--- is-active"
    for s in agroengine-cycle.service agroengine-cycle.timer agroengine-watch.service agroengine-watch.timer \
             agroengine-stres.service agroengine-stres.timer; do
      if dk_arac systemctl; then dk_aktif=$(systemctl is-active "$s" 2>/dev/null); else dk_aktif=""; fi
      printf '%s is-active=%s ' "$s" "${dk_aktif:-olculemedi}"
      systemctl show "$s" -p ActiveState -p SubState -p ExecMainStartTimestamp -p ExecMainExitTimestamp \
        -p LastTriggerUSec -p NextElapseUSecRealtime 2>/dev/null | tr '\n' ' ' || echo "show okunamadi"
      echo
    done
    echo "--- uretim servislerinin son journal kayitlari (son 20)"
    for s in agroengine-cycle.service agroengine-watch.service agroengine-stres.service; do
      echo "--- $s"
      if ! dk_arac journalctl; then
        echo "olculemedi: journal $s; neden=$DK_ARAC_NEDEN"; dk_olculemedi "journal:$s" "$DK_ARAC_NEDEN"
      else
        dk_cikti=$(journalctl -u "$s" --no-pager -n 20 -o short-iso 2>&1); dk_rc=$?
        printf '%s\n' "$dk_cikti"
        if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: journal $s; neden=$DK_NEDEN"; dk_olculemedi "journal:$s" "$DK_NEDEN"
        elif printf '%s' "$dk_cikti" | grep -iE 'insufficient permissions|not seeing messages from other users' >/dev/null; then
          echo "olculemedi: journal $s; neden=erisim reddedildi (yetki)"; dk_olculemedi "journal:$s" "erisim reddedildi (yetki)"
        fi
      fi
    done
  } > "$DK_HAM/40-servisler.txt" 2>&1

  # 6. bellek, swap, disk, yük, OOM
  {
    for dk_k in free swapon df uptime nproc; do
      [ "$dk_k" = free ] || echo "--- $dk_k"
      if ! dk_arac "$dk_k"; then
        echo "olculemedi: $dk_k; neden=$DK_ARAC_NEDEN"; dk_olculemedi "$dk_k" "$DK_ARAC_NEDEN"; continue
      fi
      case "$dk_k" in
        free) dk_cikti=$(free -m 2>&1);;
        swapon) dk_cikti=$(swapon --show 2>&1);;
        df) dk_cikti=$(df -h / /var/lib 2>&1);;
        uptime) dk_cikti=$(uptime 2>&1);;
        nproc) dk_cikti=$(nproc 2>&1);;
      esac
      dk_rc=$?
      printf '%s\n' "$dk_cikti"
      if [ "$dk_rc" -ne 0 ]; then dk_neden "$dk_rc" "$dk_cikti"; echo "olculemedi: $dk_k; neden=$DK_NEDEN"; dk_olculemedi "$dk_k" "$DK_NEDEN"; fi
    done
  } > "$DK_HAM/50-kaynaklar.txt" 2>&1
  {
    dk_oom_ok=0
    if dk_arac journalctl; then
      journalctl -k --since "-24h" --no-pager -o short-iso > "$DK_TMP/.cekirdek" 2>&1; dk_rc=$?
      if [ "$dk_rc" -eq 0 ] && [ -s "$DK_TMP/.cekirdek" ] && ! grep -iE 'insufficient permissions|no journal files were opened' "$DK_TMP/.cekirdek" >/dev/null; then dk_oom_ok=1; fi
    fi
    if [ "$dk_oom_ok" -eq 0 ] && dk_arac dmesg; then
      dmesg > "$DK_TMP/.cekirdek" 2>&1 && dk_oom_ok=1
    fi
    if [ "$dk_oom_ok" -eq 1 ]; then
      # pipefail kapali oldugu icin grep sonucu ayrica denetlenir; bos cikti yerine acik ifade yazilir.
      dk_oom=$(grep -iE 'oom|out of memory|killed process' "$DK_TMP/.cekirdek")
      if [ -n "$dk_oom" ]; then printf '%s\n' "$dk_oom" | tail -n 100; else echo "OOM kaydi bulunamadi (cekirdek gunlugu okundu)"; fi
    else
      echo "olculemedi: OOM kayitlari; neden=cekirdek gunlugu okunamadi (journalctl -k ve dmesg)"; dk_olculemedi "oom_kayitlari" "cekirdek gunlugu okunamadi"
    fi
  } > "$DK_HAM/51-oom.txt" 2>&1

  # 7. maskeleme + ikinci tarama
  python3 - "$DK_TMP" <<'PY'
import json, os, re, sys
kok = sys.argv[1]
ham, cikti = os.path.join(kok, ".ham"), os.path.join(kok, "cikti")
KALIPLAR = [
    ("ozel_anahtar", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----")),
    ("baglanti_dizgesi", re.compile(r"\b[a-zA-Z][\w+.-]*://[^\s/:@]+:[^\s/@]+@")),
    ("bearer", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}")),
    ("anahtar_oneki", re.compile(r"\b(?:gsk_|sk-|ghp_|gho_|github_pat_|xox[abprs]-|AIza)[A-Za-z0-9_-]{8,}")),
    ("aws", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("atama", re.compile(r"(?i)\b([A-Z0-9_]*(?:API_KEY|TOKEN|SECRET|PASSWORD|PASSWD|KEY)[A-Z0-9_]*)(\s*[=:]\s*)(\"[^\"]*\"|'[^']*'|[^\s,;]+)")),
    ("ip_port", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}:\d{1,5}\b")),
]
IKINCI = [k for _, k in KALIPLAR]

def maskele(metin):
    sayi = 0
    for ad, kalip in KALIPLAR:
        if ad == "atama":
            def d(m):
                nonlocal sayi
                if m.group(3) in ("***",):
                    return m.group(0)
                sayi += 1
                return f"{m.group(1)}{m.group(2)}***"
        elif ad == "baglanti_dizgesi":
            def d(m):
                nonlocal sayi
                sayi += 1
                return m.group(0).split("://")[0] + "://***:***@"
        else:
            def d(m, ad=ad):
                nonlocal sayi
                sayi += 1
                return f"***{ad}***"
        metin = kalip.sub(d, metin)
    return metin, sayi

def oku(yol):
    try:
        with open(yol, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""

pub_satir = oku(os.path.join(ham, "01-publish-enabled.txt")).strip()
pub_deger, pub_kaynak, pub_neden = "olculemedi", None, None
if pub_satir.startswith("publish_enabled="):
    parcalar = pub_satir.split()
    ham_deger = parcalar[0].split("=", 1)[1]
    pub_deger = {"true": True, "false": False}.get(ham_deger, "olculemedi")
    for x in parcalar[1:]:
        if x.startswith("kaynak="):
            pub_kaynak = x.split("=", 1)[1]
    if " neden=" in pub_satir:
        pub_neden = pub_satir.split(" neden=", 1)[1]
kars = {}
for satir in oku(os.path.join(ham, "31-uretim-db-karsilastirma.txt")).splitlines():
    for ad in ("db", "wal"):
        if satir.startswith(f"{ad}_karsilastirma="):
            try:
                kars.setdefault(ad, []).append(json.loads(satir.split("=", 1)[1]).get("sonuc", "karsilastirilamadi"))
            except ValueError:
                kars.setdefault(ad, []).append("karsilastirilamadi")
def kars_ozet(ad):
    degerler = kars.get(ad)
    if not degerler:
        return "karsilastirilamadi"
    return degerler[0] if len(set(degerler)) == 1 else ",".join(degerler)
KARS = {"db": kars_ozet("db"), "wal": kars_ozet("wal")}
OLCULEMEYEN = []
for satir in oku(os.path.join(ham, "02-olculemeyen.txt")).splitlines():
    if not satir.strip():
        continue
    alan, _, neden = satir.partition("\t")
    OLCULEMEYEN.append({"alan": alan, "neden": neden or "neden belirtilmedi"})
if pub_deger == "olculemedi":
    OLCULEMEYEN.append({"alan": "publish_enabled", "neden": pub_neden or "neden belirtilmedi"})
for ad in ("db", "wal"):
    if KARS[ad] == "karsilastirilamadi":
        OLCULEMEYEN.append({"alan": f"{ad}_karsilastirma", "neden": "once kaydi yok ya da okunamadi"})
KIMLIK_SINIRI = "once kaydinda dev yok; boyut/inode/mtime_ns/ctime_ns karsilastirildi"
with open(os.path.join(ham, "00-ozet.txt"), "a", encoding="utf-8") as f:
    f.write((pub_satir or "publish_enabled=olculemedi") + "\n")
    f.write(f"db_karsilastirma={KARS['db']}\nwal_karsilastirma={KARS['wal']}\n")
    f.write(f"dosya_kimligi_siniri: \"{KIMLIK_SINIRI}\"\n")
    f.write(f"olculemeyen_alan_sayisi={len(OLCULEMEYEN)}\n")
    for x in OLCULEMEYEN:
        f.write(f"olculemeyen: {x['alan']} neden={x['neden']}\n")

toplam, kalan, dosyalar = 0, [], []
for kok_dizin in (ham, kok):
    for dosya_adi in sorted(os.listdir(kok_dizin)):
        yol = os.path.join(kok_dizin, dosya_adi)
        if not os.path.isfile(yol) or (kok_dizin == kok and dosya_adi.startswith(".")):
            continue
        with open(yol, encoding="utf-8", errors="replace") as f:
            metin = f.read()
        m, n = maskele(metin)
        toplam += n
        bulunan = []
        for ad, k in KALIPLAR:
            for x in k.finditer(m):
                # maskelenmis yer tutucular eslesme sayilmaz
                if ad == "atama" and x.group(3) == "***":
                    continue
                if ad == "baglanti_dizgesi" and x.group(0).endswith("://***:***@"):
                    continue
                bulunan.append(ad)
        if bulunan:
            kalan.append({"dosya": dosya_adi, "kaliplar": bulunan})
        dosyalar.append((dosya_adi, m))
if kalan:
    with open(os.path.join(cikti, "MASKELEME_BASARISIZ.txt"), "w", encoding="utf-8") as f:
        f.write("maskeleme basarisiz: ikinci taramada eslesme kaldi; ham cikti yuklenmedi\n")
        f.write(json.dumps({"kalan": [{"dosya": x["dosya"], "kalip_sayisi": len(x["kaliplar"])} for x in kalan]},
                           ensure_ascii=False) + "\n")
    durum = "basarisiz"
else:
    for ad, m in dosyalar:
        with open(os.path.join(cikti, ad), "w", encoding="utf-8") as f:
            f.write(m)
    durum = "olculdu"
with open(os.path.join(cikti, "maskeleme.txt"), "w", encoding="utf-8") as f:
    f.write(f"maskelenen_oge_sayisi={toplam}\nikinci_tarama_kalan={len(kalan)}\nmaskeleme_durumu={'basarisiz' if kalan else 'tamam'}\n")
with open(os.path.join(cikti, "vps-test.json"), "w", encoding="utf-8") as f:
    json.dump({"tur": "pr_vps_durum_kontrol", "senaryo": "durum-kontrol", "durum": durum,
               "neden": "maskeleme basarisiz" if kalan else None, "tutar": not kalan, "giren": 1,
               "islenen": 0 if kalan else 1, "atlanan_sayi": 1 if kalan else 0,
               "maskelenen_oge_sayisi": toplam, "publish_enabled": pub_deger,
               "publish_enabled_kaynak": pub_kaynak, "publish_enabled_neden": pub_neden,
               "uretim_mudahalesi": "yok (tasarım gereği; kanıt değildir)", "gecici_yazma": kok,
               "db_wal_karsilastirma": KARS, "dosya_kimligi_siniri": KIMLIK_SINIRI,
               "gecici_yazma_aciklama": "/tmp altinda gecici dizin; uretim yollarina yazilmaz",
               "olculemeyen_alanlar": OLCULEMEYEN},
              f, ensure_ascii=False, indent=1)
PY
  dk_maske_rc=$?
  if [ "$dk_maske_rc" -ne 0 ] || [ ! -f "$DK_TMP/cikti/vps-test.json" ]; then
    # Yedek: maskeleme/özet Python'u başarısızsa ham çıktı yüklenmez; yalnız başarısız kaydı yazılır ve kosu= basılır.
    printf 'maskeleme veya ozet uretilemedi (python cikis %s); ham cikti yuklenmedi\n' "$dk_maske_rc" > "$DK_TMP/cikti/MASKELEME_BASARISIZ.txt"
    printf '{"tur":"pr_vps_durum_kontrol","senaryo":"durum-kontrol","durum":"basarisiz","neden":"maskeleme veya ozet uretilemedi","tutar":false,"giren":1,"islenen":0,"atlanan_sayi":1,"publish_enabled":"olculemedi","uretim_mudahalesi":"yok (tasarım gereği; kanıt değildir)","gecici_yazma":"%s"}\n' "$DK_TMP" > "$DK_TMP/cikti/vps-test.json"
  fi
  cat "$DK_TMP/cikti/maskeleme.txt" 2>/dev/null || echo "maskeleme.txt yok"
  printf 'kosu=%s\n' "$DK_TMP/cikti"
  printf 'cikis_kodu=0\n'
  printf 'silinen=0\n'
  exit 0
fi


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
